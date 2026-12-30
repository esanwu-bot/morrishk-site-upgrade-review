"""Initialize MySQL 5.7 database xgpmsys, tables, roles/users/config.

Run from project root:
    .venv\\Scripts\\python.exe scripts\\init_db.py
"""
import sys
from datetime import datetime
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from sqlalchemy import create_engine, inspect, text
from sqlalchemy.engine import make_url

from app.config import settings
from app.constants import OWNER_REVIEW_LEGACY_CUTOFF_KEY, ROLE_DEFINITIONS
from app.database import Base, SessionLocal, engine
from app.models import SysRole, SysUser, SysUserRole, SystemConfig
from app.security import hash_password


def ensure_database():
    url = make_url(settings.database_url)
    db_name = url.database
    if not db_name:
        raise RuntimeError("XGPMS_DATABASE_URL 必须包含数据库名")
    server_url = url.set(database="")
    server_engine = create_engine(server_url, future=True)
    with server_engine.connect() as conn:
        conn.execute(
            text(
                f"CREATE DATABASE IF NOT EXISTS `{db_name}` "
                "CHARACTER SET utf8mb4 COLLATE utf8mb4_unicode_ci"
            )
        )
        conn.commit()
    server_engine.dispose()
    return db_name


def _validate_mcp_service_passwords():
    """MCP 服务账号必须显式配置强密码，禁止空值或模板占位符。"""
    reader_pw = (settings.mcp_reader_password or "").strip()
    writer_pw = (settings.mcp_writer_password or "").strip()
    placeholders = {"change_me_mcp_reader_password", "change_me_mcp_writer_password"}
    for name, env_name, value in (
        ("mcp_reader", "XGPMS_MCP_READER_PASSWORD", reader_pw),
        ("mcp_writer", "XGPMS_MCP_WRITER_PASSWORD", writer_pw),
    ):
        if not value or value.lower() in placeholders or value.lower().startswith("change-me"):
            raise RuntimeError(
                f"MCP 服务账号 {name} 密码未配置或仍为占位符：请在 .env 设置 {env_name}（不能为空或模板值）"
            )
    if reader_pw == writer_pw:
        raise RuntimeError("MCP 服务账号密码必须分离：XGPMS_MCP_READER_PASSWORD 不能等于 XGPMS_MCP_WRITER_PASSWORD")


def seed_rbac_and_config(include_reviewer: bool = False):
    _validate_mcp_service_passwords()
    db = SessionLocal()
    try:
        roles_by_code = {r.code: r for r in db.query(SysRole).all()}
        for code, name in ROLE_DEFINITIONS.items():
            # 已有数据库的普通启动初始化不写入本工作单新增的 reviewer 角色；
            # reviewer 角色仅由全新空库初始化或显式迁移脚本创建。
            if code == "reviewer" and not include_reviewer:
                continue
            if code not in roles_by_code:
                role = SysRole(code=code, name=name, description=f"系统内置角色：{name}")
                db.add(role)
                db.flush()
                roles_by_code[code] = role

        default_users = [
            ("admin", "系统管理员", "admin@xgpmsys.local", ["admin"], settings.default_password),
            ("manager", "项目经理", "manager@xgpmsys.local", ["manager"], settings.default_password),
            ("developer", "开发工程师", "developer@xgpmsys.local", ["developer"], settings.default_password),
            ("viewer", "只读成员", "viewer@xgpmsys.local", ["viewer"], settings.default_password),
            ("mcp_reader", "MCP 只读服务账号", "mcp_reader@xgpmsys.local", ["mcp_reader"], settings.mcp_reader_password),
            ("mcp_writer", "MCP 同步写入账号", "mcp_writer@xgpmsys.local", ["mcp_writer"], settings.mcp_writer_password),
        ]
        for username, display_name, email, role_codes, password in default_users:
            user = db.query(SysUser).filter(SysUser.username == username).first()
            if not user:
                user = SysUser(
                    username=username,
                    password_hash=hash_password(password),
                    display_name=display_name,
                    email=email,
                    status=1,
                )
                db.add(user)
                db.flush()
            existing_role_ids = {r[0] for r in db.query(SysUserRole.role_id).filter(SysUserRole.user_id == user.id).all()}
            for code in role_codes:
                role = roles_by_code[code]
                if role.id not in existing_role_ids:
                    db.add(SysUserRole(user_id=user.id, role_id=role.id))

        configs = {
            "app_name": ("xgPmSys 贤戈项目管理系统", "系统名称"),
            "schema_version": ("1.0.0", "数据库结构版本"),
            "seed_project_code": ("MORRISHK_DSBIT", "初始项目编号"),
            "owner_acceptance_separated": ("true", "Owner 验收状态与 Agent 开发状态分离"),
            "mcp_sync_enabled": ("false", "MCP 同步写入后端开关（默认关闭，需显式开启）"),
        }
        for key, (value, description) in configs.items():
            row = db.query(SystemConfig).filter(SystemConfig.config_key == key).first()
            if not row:
                db.add(SystemConfig(config_key=key, config_value=value, description=description))
        db.commit()
    finally:
        db.close()


def main():
    db_name = ensure_database()
    with engine.connect() as conn:
        existing_tables = set(inspect(conn).get_table_names())
    is_fresh_empty_db = len(existing_tables) == 0
    if is_fresh_empty_db:
        # 全新空库可一次性初始化全部表（含 Owner 审核两张表）、角色与 cutoff=0
        Base.metadata.create_all(bind=engine)
        seed_rbac_and_config(include_reviewer=True)
        db = SessionLocal()
        try:
            cutoff = db.query(SystemConfig).filter(SystemConfig.config_key == OWNER_REVIEW_LEGACY_CUTOFF_KEY).first()
            if cutoff is None:
                db.add(
                    SystemConfig(
                        config_key=OWNER_REVIEW_LEGACY_CUTOFF_KEY,
                        config_value="0",
                        description="Owner 审核流程历史工单只读边界：全新空库为 0；已有旧库须由迁移脚本固定 MAX(work_order.id)",
                    )
                )
                db.commit()
        finally:
            db.close()
        print(f"[ok] database={db_name} fresh_empty_init tables={len(Base.metadata.tables)}")
    else:
        # 已有数据库普通启动：禁止 Base.metadata.create_all 隐式创建新审核表，
        # 禁止写入 reviewer 角色或 cutoff；新表/角色/cutoff 只能由显式迁移脚本创建。
        seed_rbac_and_config(include_reviewer=False)
        print(
            f"[ok] database={db_name} existing_tables={len(existing_tables)} "
            "skip_create_all=1 skip_reviewer_role=1 (Owner 审核迁移需显式执行 scripts/migrate_owner_review_workflow.py)"
        )
    print("[ok] roles=" + ",".join(c for c in ROLE_DEFINITIONS.keys() if c != "reviewer") + " (reviewer only on fresh/migration)")
    print("[ok] users=admin,manager,developer,viewer,mcp_reader,mcp_writer (passwords from .env)")


if __name__ == "__main__":
    main()