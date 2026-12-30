"""WO-XGPMSYS-OWNER-REVIEW-WORKFLOW-001 增量迁移脚本。

用途：
- 新增 work_order_review_record / work_order_review_history 两张审核表；
- 补充独立 reviewer 角色（不创建、不授权任何用户账号）；
- 固定历史工单只读边界 owner_review_legacy_cutoff_id = 迁移时 MAX(work_order.id)；
- 不修改 work_order / work_order_log 历史数据，不依赖 Alembic/create_all。

脚本可重复执行，使用 --database-url 显式指定目标数据库（例如隔离测试库）。
"""
import argparse
import hashlib
import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from sqlalchemy import create_engine, text
from sqlalchemy.engine import make_url

from app.config import settings
from app.constants import OWNER_REVIEW_LEGACY_CUTOFF_KEY

REVIEW_RECORD_DDL = """
CREATE TABLE IF NOT EXISTS work_order_review_record (
  id bigint(20) NOT NULL AUTO_INCREMENT,
  work_order_id bigint(20) NOT NULL,
  reviewer_id bigint(20) DEFAULT NULL,
  reviewer_name varchar(128) COLLATE utf8mb4_unicode_ci NOT NULL,
  conclusion varchar(32) COLLATE utf8mb4_unicode_ci NOT NULL,
  comment text COLLATE utf8mb4_unicode_ci,
  evidence_refs_json text COLLATE utf8mb4_unicode_ci,
  created_at datetime NOT NULL,
  PRIMARY KEY (id),
  KEY ix_wo_review_record_work_order (work_order_id, created_at),
  KEY reviewer_id (reviewer_id),
  CONSTRAINT work_order_review_record_ibfk_1 FOREIGN KEY (work_order_id) REFERENCES work_order (id) ON DELETE CASCADE,
  CONSTRAINT work_order_review_record_ibfk_2 FOREIGN KEY (reviewer_id) REFERENCES sys_user (id) ON DELETE SET NULL
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci
"""

REVIEW_HISTORY_DDL = """
CREATE TABLE IF NOT EXISTS work_order_review_history (
  id bigint(20) NOT NULL AUTO_INCREMENT,
  work_order_id bigint(20) NOT NULL,
  action varchar(32) COLLATE utf8mb4_unicode_ci NOT NULL,
  from_status varchar(64) COLLATE utf8mb4_unicode_ci DEFAULT NULL,
  to_status varchar(64) COLLATE utf8mb4_unicode_ci DEFAULT NULL,
  actor_type varchar(16) COLLATE utf8mb4_unicode_ci NOT NULL,
  operator_id bigint(20) DEFAULT NULL,
  operator_name varchar(128) COLLATE utf8mb4_unicode_ci NOT NULL,
  reason text COLLATE utf8mb4_unicode_ci,
  evidence_refs_json text COLLATE utf8mb4_unicode_ci,
  created_at datetime NOT NULL,
  PRIMARY KEY (id),
  KEY ix_wo_review_history_work_order (work_order_id, created_at),
  KEY operator_id (operator_id),
  CONSTRAINT work_order_review_history_ibfk_1 FOREIGN KEY (work_order_id) REFERENCES work_order (id) ON DELETE CASCADE,
  CONSTRAINT work_order_review_history_ibfk_2 FOREIGN KEY (operator_id) REFERENCES sys_user (id) ON DELETE SET NULL
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci
"""


def _table_exists(conn, table_name: str) -> bool:
    row = conn.execute(
        text("SELECT COUNT(*) FROM information_schema.tables WHERE table_schema = DATABASE() AND table_name = :name"),
        {"name": table_name},
    ).scalar()
    return int(row or 0) > 0


def _legacy_fingerprint(conn) -> dict:
    wo_rows = conn.execute(
        text(
            "SELECT id, owner_acceptance_status, owner_acceptance_note, reviewer_result, owner_accepted_at "
            "FROM work_order ORDER BY id"
        )
    ).mappings().all()
    log_rows = conn.execute(
        text(
            "SELECT id, work_order_id, action, from_status, to_status, operator_id, operator_name, note, created_at "
            "FROM work_order_log ORDER BY id"
        )
    ).mappings().all()
    payload = {
        "work_orders": [dict(row) for row in wo_rows],
        "work_order_logs": [dict(row) for row in log_rows],
    }
    canonical = json.dumps(payload, ensure_ascii=False, sort_keys=True, default=str, separators=(",", ":"))
    return {
        "work_order_count": len(wo_rows),
        "work_order_log_count": len(log_rows),
        "sha256": hashlib.sha256(canonical.encode("utf-8")).hexdigest(),
    }


def _require_existing_schema(conn):
    for table_name in ("work_order", "work_order_log", "sys_role", "sys_user", "system_config"):
        if not _table_exists(conn, table_name):
            raise RuntimeError(f"目标数据库缺少必要基础表：{table_name}；请先完成现有初始化，再执行本增量迁移")


def migrate(database_url: str | None = None) -> dict:
    url = database_url or settings.database_url
    parsed = make_url(url)
    if not parsed.database:
        raise RuntimeError("XGPMS_DATABASE_URL / --database-url 必须包含数据库名")

    engine = create_engine(url, future=True)
    try:
        with engine.connect() as conn:
            _require_existing_schema(conn)
            before = _legacy_fingerprint(conn)
            cutoff_row = conn.execute(
                text("SELECT config_value FROM system_config WHERE config_key = :k"),
                {"k": OWNER_REVIEW_LEGACY_CUTOFF_KEY},
            ).first()

        with engine.begin() as conn:
            conn.execute(text(REVIEW_RECORD_DDL))
            conn.execute(text(REVIEW_HISTORY_DDL))
            role_result = conn.execute(
                text(
                    "INSERT IGNORE INTO sys_role (code, name, description, created_at, updated_at) "
                    "VALUES ('reviewer', '独立审核员', '系统内置角色：独立审核员（需显式分配，不自动授权现有账号）', NOW(), NOW())"
                )
            )
            reviewer_role_created = bool(role_result.rowcount and role_result.rowcount > 0)

            cutoff_created = False
            if cutoff_row is None:
                max_id = conn.execute(text("SELECT COALESCE(MAX(id), 0) FROM work_order")).scalar() or 0
                cutoff = int(max_id)
                conn.execute(
                    text(
                        "INSERT IGNORE INTO system_config (config_key, config_value, description, updated_at) "
                        "VALUES (:k, :v, :d, NOW())"
                    ),
                    {
                        "k": OWNER_REVIEW_LEGACY_CUTOFF_KEY,
                        "v": str(cutoff),
                        "d": "Owner 审核流程历史工单只读边界：迁移时 MAX(work_order.id)，之后不再移动",
                    },
                )
                cutoff_created = True
            else:
                try:
                    cutoff = max(0, int(str(cutoff_row[0]).strip()))
                except (TypeError, ValueError):
                    cutoff = 0

        with engine.connect() as conn:
            after = _legacy_fingerprint(conn)
            if before != after:
                raise RuntimeError("迁移前后历史工单/日志指纹不一致，已停止并转人工核查")
            legacy_count = int(
                conn.execute(
                    text("SELECT COUNT(*) FROM work_order WHERE id <= :cutoff"),
                    {"cutoff": cutoff},
                ).scalar()
                or 0
            )
            tables = sorted(
                row[0]
                for row in conn.execute(
                    text(
                        "SELECT table_name FROM information_schema.tables "
                        "WHERE table_schema = DATABASE() AND table_name IN ('work_order_review_record','work_order_review_history')"
                    )
                ).all()
            )

        return {
            "ok": True,
            "database": parsed.database,
            "review_tables": tables,
            "reviewer_role_created": reviewer_role_created,
            "legacy_cutoff_id": cutoff,
            "legacy_cutoff_created": cutoff_created,
            "legacy_work_order_count": legacy_count,
            "before": before,
            "after": after,
            "legacy_fingerprint_unchanged": before == after,
        }
    finally:
        engine.dispose()


def main():
    parser = argparse.ArgumentParser(description="xgPmSys Owner 审核状态机增量迁移（幂等）")
    parser.add_argument("--database-url", default=None, help="覆盖目标数据库 URL；默认使用 XGPMS_DATABASE_URL/.env")
    args = parser.parse_args()
    result = migrate(args.database_url)
    print(json.dumps(result, ensure_ascii=False, indent=2, default=str))


if __name__ == "__main__":
    main()