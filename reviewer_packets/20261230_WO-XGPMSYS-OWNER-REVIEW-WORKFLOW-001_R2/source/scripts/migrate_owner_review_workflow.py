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
  CONSTRAINT work_order_review_record_ibfk_1 FOREIGN KEY (work_order_id) REFERENCES work_order (id) ON DELETE RESTRICT,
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
  CONSTRAINT work_order_review_history_ibfk_1 FOREIGN KEY (work_order_id) REFERENCES work_order (id) ON DELETE RESTRICT,
  CONSTRAINT work_order_review_history_ibfk_2 FOREIGN KEY (operator_id) REFERENCES sys_user (id) ON DELETE SET NULL
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci
"""


def _table_exists(conn, table_name: str) -> bool:
    row = conn.execute(
        text("SELECT COUNT(*) FROM information_schema.tables WHERE table_schema = DATABASE() AND table_name = :name"),
        {"name": table_name},
    ).scalar()
    return int(row or 0) > 0


EXPECTED_COLUMNS = {
    "work_order_review_record": {
        "id",
        "work_order_id",
        "reviewer_id",
        "reviewer_name",
        "conclusion",
        "comment",
        "evidence_refs_json",
        "created_at",
    },
    "work_order_review_history": {
        "id",
        "work_order_id",
        "action",
        "from_status",
        "to_status",
        "actor_type",
        "operator_id",
        "operator_name",
        "reason",
        "evidence_refs_json",
        "created_at",
    },
}
EXPECTED_INDEXES = {
    "work_order_review_record": {("ix_wo_review_record_work_order", "work_order_id,created_at")},
    "work_order_review_history": {("ix_wo_review_history_work_order", "work_order_id,created_at")},
}
EXPECTED_PRIMARY_KEYS = {
    "work_order_review_record": "id",
    "work_order_review_history": "id",
}
EXPECTED_FKS = {
    "work_order_review_record": {
        ("work_order_id", "work_order", "id", ("RESTRICT", "NO ACTION")),
        ("reviewer_id", "sys_user", "id", ("SET NULL",)),
    },
    "work_order_review_history": {
        ("work_order_id", "work_order", "id", ("RESTRICT", "NO ACTION")),
        ("operator_id", "sys_user", "id", ("SET NULL",)),
    },
}


def _parse_cutoff_value(raw) -> int:
    """解析并校验 cutoff 配置；负数/空值/非法字符串一律报错，禁止退化为 0。"""
    if raw is None:
        raise RuntimeError("owner_review_legacy_cutoff_id 为空值，拒绝迁移")
    text_value = str(raw).strip()
    if not text_value:
        raise RuntimeError("owner_review_legacy_cutoff_id 为空字符串，拒绝迁移")
    try:
        value = int(text_value)
    except (TypeError, ValueError):
        raise RuntimeError(f"owner_review_legacy_cutoff_id 非法（无法解析为整数）：{raw!r}，拒绝迁移")
    if value < 0:
        raise RuntimeError(f"owner_review_legacy_cutoff_id 非法（负数）：{value}，拒绝迁移")
    return value


def _validate_review_schema(conn, table_names=None):
    """校验审核表真实列、主键、必要索引与外键（含删除规则，且不允许额外外键）。"""
    names = list(EXPECTED_COLUMNS) if table_names is None else list(table_names)
    for table_name in names:
        expected_columns = EXPECTED_COLUMNS[table_name]
        if not _table_exists(conn, table_name):
            raise RuntimeError(f"审核表 {table_name} 不存在，结构校验失败")
        columns = {
            row[0]
            for row in conn.execute(
                text(
                    "SELECT column_name FROM information_schema.columns "
                    "WHERE table_schema = DATABASE() AND table_name = :t"
                ),
                {"t": table_name},
            ).all()
        }
        if columns != expected_columns:
            raise RuntimeError(
                f"审核表 {table_name} 列结构不符合预期：实际={sorted(columns)} 预期={sorted(expected_columns)}"
            )

        stats_rows = conn.execute(
            text(
                "SELECT index_name, GROUP_CONCAT(column_name ORDER BY seq_in_index) "
                "FROM information_schema.statistics "
                "WHERE table_schema = DATABASE() AND table_name = :t GROUP BY index_name"
            ),
            {"t": table_name},
        ).all()
        indexes = {(row[0], row[1]) for row in stats_rows}
        primary_key = {cols for name, cols in indexes if name == "PRIMARY"}
        if primary_key != {EXPECTED_PRIMARY_KEYS[table_name]}:
            raise RuntimeError(
                f"审核表 {table_name} 主键不符合预期：需为 PRIMARY({EXPECTED_PRIMARY_KEYS[table_name]})，"
                f"实际主键={sorted(primary_key)}"
            )
        missing_indexes = EXPECTED_INDEXES[table_name] - indexes
        if missing_indexes:
            raise RuntimeError(f"审核表 {table_name} 缺少预期索引：{sorted(missing_indexes)}")

        fks = {
            (row[0], row[1], row[2], str(row[3]).upper())
            for row in conn.execute(
                text(
                    "SELECT kcu.column_name, kcu.referenced_table_name, kcu.referenced_column_name, rc.delete_rule "
                    "FROM information_schema.key_column_usage kcu "
                    "JOIN information_schema.referential_constraints rc "
                    "ON rc.constraint_schema = kcu.constraint_schema AND rc.constraint_name = kcu.constraint_name "
                    "WHERE kcu.table_schema = DATABASE() AND kcu.table_name = :t AND kcu.referenced_table_name IS NOT NULL"
                ),
                {"t": table_name},
            ).all()
        }
        expected_fks = EXPECTED_FKS[table_name]
        expected_keys = {(column, ref_table, ref_column) for column, ref_table, ref_column, _ in expected_fks}
        actual_keys = {(c, rt, rc) for (c, rt, rc, _) in fks}
        if actual_keys != expected_keys or len(fks) != len(expected_fks):
            raise RuntimeError(
                f"审核表 {table_name} 外键集合不符合预期：实际={sorted(fks)} 预期={sorted(expected_keys)}"
            )
        for column, ref_table, ref_column, allowed_rules in expected_fks:
            matched = [
                rule
                for (c, rt, rc, rule) in fks
                if c == column and rt == ref_table and rc == ref_column and rule in allowed_rules
            ]
            if not matched:
                raise RuntimeError(
                    f"审核表 {table_name} 外键不满足预期：{column} -> {ref_table}.{ref_column} "
                    f"删除规则需为 {allowed_rules}，实际外键={sorted(fks)}"
                )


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
            # 已存在非法/负数 cutoff 必须在任何 DDL 之前拒绝迁移
            if cutoff_row is not None:
                _parse_cutoff_value(cutoff_row[0])
            # DDL 前预检：仅校验已存在的审核表；任何已有表不合格立即停止，不能先补建另一张缺失表
            existing_review_tables = [
                table_name for table_name in EXPECTED_COLUMNS if _table_exists(conn, table_name)
            ]
            if existing_review_tables:
                _validate_review_schema(conn, existing_review_tables)

        with engine.begin() as conn:
            conn.execute(text(REVIEW_RECORD_DDL))
            conn.execute(text(REVIEW_HISTORY_DDL))
            _validate_review_schema(conn)
            role_result = conn.execute(
                text(
                    "INSERT IGNORE INTO sys_role (code, name, description, created_at, updated_at) "
                    "VALUES ('reviewer', '独立审核员', '系统内置角色：独立审核员（需显式分配，不自动授权现有账号）', NOW(), NOW())"
                )
            )
            reviewer_role_created = bool(role_result.rowcount and role_result.rowcount > 0)

            if cutoff_row is None:
                max_id = conn.execute(text("SELECT COALESCE(MAX(id), 0) FROM work_order")).scalar() or 0
                insert_result = conn.execute(
                    text(
                        "INSERT IGNORE INTO system_config (config_key, config_value, description, updated_at) "
                        "VALUES (:k, :v, :d, NOW())"
                    ),
                    {
                        "k": OWNER_REVIEW_LEGACY_CUTOFF_KEY,
                        "v": str(int(max_id)),
                        "d": "Owner 审核流程历史工单只读边界：迁移时 MAX(work_order.id)，之后不再移动",
                    },
                )
                cutoff_created = bool(insert_result.rowcount and insert_result.rowcount > 0)
            else:
                cutoff_created = False

        with engine.connect() as conn:
            # 并发迁移保护：最终 cutoff 必须以数据库实际保存值为准，而不是本次执行预读/计算的局部值
            persisted_cutoff_row = conn.execute(
                text("SELECT config_value FROM system_config WHERE config_key = :k"),
                {"k": OWNER_REVIEW_LEGACY_CUTOFF_KEY},
            ).first()
            if persisted_cutoff_row is None:
                raise RuntimeError("迁移后未找到 owner_review_legacy_cutoff_id，停止并转人工核查")
            cutoff = _parse_cutoff_value(persisted_cutoff_row[0])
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