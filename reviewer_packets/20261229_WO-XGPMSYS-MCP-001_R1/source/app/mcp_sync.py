"""MCP 受控同步：预览与幂等导入功能点。

约束：
- 不直接更改工单的 Owner 验收状态（owner_acceptance_status / owner_accepted_at）；
- 不允许把功能点 evaluation_status 设置为“已验收”；
- 不修改 owner_confirmed；
- 仅操作已存在的项目与模块；项目/模块不存在时标记冲突；
- 相同请求指纹重复导入直接回放原批次，不重复写入业务数据和证据明细。
"""
from __future__ import annotations

import hashlib
import json
from datetime import datetime, timezone
from typing import Any

from fastapi import HTTPException
from sqlalchemy import func
from sqlalchemy.orm import Session

from .constants import FUNCTION_STATUSES, PRIORITIES
from .models import (
    FunctionPoint,
    McpSyncBatch,
    McpSyncItem,
    Project,
    ProjectModule,
    SysUser,
    SystemConfig,
)
from .schemas import McpSyncItem as McpSyncItemSchema
from .schemas import McpSyncRequest
from .services import iso, recalculate_project_progress

SYNC_FIELD_MAP = [
    ("name", "name"),
    ("description", "description"),
    ("priority", "priority"),
    ("evaluation_status", "status"),
    ("acceptance_criteria", "acceptance_criteria"),
    ("current_version", "current_version"),
    ("in_contract", "in_contract"),
    ("remarks", "remarks"),
    ("source_status", "source_status"),
    ("source_file", "source_file"),
    ("source_section", "source_section"),
]

SNAPSHOT_FIELDS = [
    "id",
    "project_id",
    "module_id",
    "function_code",
    "name",
    "description",
    "priority",
    "status",
    "in_contract",
    "acceptance_criteria",
    "current_version",
    "remarks",
    "source_status",
    "source_file",
    "source_section",
    "owner_confirmed",
    "sort_order",
]


def _iso_datetime(value: datetime | None) -> str | None:
    if value is None:
        return None
    return value.replace(tzinfo=None).isoformat()


def _naive_utc(value: datetime | None) -> datetime | None:
    if value is None:
        return None
    if value.tzinfo is not None:
        return value.astimezone(timezone.utc).replace(tzinfo=None)
    return value


def _evidence_dict(item: McpSyncItemSchema) -> dict[str, Any] | None:
    if not item.evidence:
        return None
    ev = item.evidence
    data: dict[str, Any] = {}
    if ev.url is not None:
        data["url"] = ev.url
    if ev.sha256 is not None:
        data["sha256"] = ev.sha256.lower()
    if ev.note is not None:
        data["note"] = ev.note
    if ev.captured_at is not None:
        data["captured_at"] = _iso_datetime(_naive_utc(ev.captured_at))
    return data or None


def _normalized_item(item: McpSyncItemSchema) -> dict[str, Any]:
    data = item.model_dump(mode="json", exclude_unset=True)
    data["entity"] = item.entity
    data["project_code"] = item.project_code.strip().upper()
    data["module_code"] = item.module_code.strip().upper()
    data["function_code"] = item.function_code.strip()
    if "evidence" in data and data["evidence"] is not None:
        ev = data["evidence"]
        data["evidence"] = ev
    return data


def ensure_mcp_sync_enabled(db: Session) -> None:
    """后端独立写入门禁：读取 system_config.mcp_sync_enabled，缺失/非法值按关闭处理。"""
    row = db.query(SystemConfig).filter(SystemConfig.config_key == "mcp_sync_enabled").first()
    value = (row.config_value or "").strip().lower() if row else ""
    if value not in ("1", "true", "yes", "on"):
        raise HTTPException(
            status_code=403,
            detail="MCP 同步写入未启用：system_config.mcp_sync_enabled 未开启",
        )


def compute_idempotency_key(payload: McpSyncRequest) -> tuple[str, str]:
    """返回 (idempotency_key, canonical_json)。顺序无关地规范化 items。"""
    source = payload.source.strip()
    if not source:
        raise HTTPException(status_code=400, detail="source 不能为空")
    agent = payload.agent.strip() if payload.agent else None
    normalized_items = [_normalized_item(item) for item in payload.items]
    normalized_items.sort(
        key=lambda x: (
            x.get("project_code", ""),
            x.get("module_code", ""),
            x.get("function_code", ""),
            json.dumps(x, ensure_ascii=False, sort_keys=True, separators=(",", ":")),
        )
    )
    canonical = json.dumps(
        {"source": source, "agent": agent, "items": normalized_items},
        ensure_ascii=False,
        sort_keys=True,
        separators=(",", ":"),
    )
    return hashlib.sha256(canonical.encode("utf-8")).hexdigest(), canonical


def _snapshot(fp: FunctionPoint | None, *, synthetic: dict[str, Any] | None = None) -> dict[str, Any] | None:
    if fp is None:
        return synthetic
    return {field: getattr(fp, field) for field in SNAPSHOT_FIELDS if hasattr(fp, field)}


def _public_item(item: dict[str, Any]) -> dict[str, Any]:
    return {k: v for k, v in item.items() if not k.startswith("_")}


def _evidence_from_item_row(row: McpSyncItem) -> dict[str, Any] | None:
    data: dict[str, Any] = {}
    if row.evidence_url is not None:
        data["url"] = row.evidence_url
    if row.evidence_sha256 is not None:
        data["sha256"] = row.evidence_sha256
    if row.evidence_note is not None:
        data["note"] = row.evidence_note
    if row.evidence_captured_at is not None:
        data["captured_at"] = _iso_datetime(row.evidence_captured_at)
    return data or None


def _store_evidence_fields(row: McpSyncItem, item_schema: McpSyncItemSchema, source: str):
    row.source = source
    row.source_status = item_schema.source_status
    row.evaluation_status = item_schema.evaluation_status
    ev = _evidence_dict(item_schema)
    if ev:
        row.evidence_url = ev.get("url")
        row.evidence_sha256 = ev.get("sha256")
        row.evidence_note = ev.get("note")
        if ev.get("captured_at"):
            row.evidence_captured_at = datetime.fromisoformat(ev["captured_at"])


def _lookup_project(db: Session, code: str) -> Project | None:
    return db.query(Project).filter(Project.code == code).first()


def _lookup_module(db: Session, project_id: int, code: str) -> ProjectModule | None:
    return (
        db.query(ProjectModule)
        .filter(ProjectModule.project_id == project_id, ProjectModule.code == code)
        .first()
    )


def plan_sync(db: Session, payload: McpSyncRequest) -> dict[str, Any]:
    """只读生成同步计划；不写入数据库。"""
    idempotency_key, _ = compute_idempotency_key(payload)
    source = payload.source.strip()
    agent = payload.agent.strip() if payload.agent else None

    normalized = [_normalized_item(item) for item in payload.items]
    key_counts: dict[tuple[str, str], int] = {}
    for data in normalized:
        key = (data["project_code"], data["function_code"])
        key_counts[key] = key_counts.get(key, 0) + 1

    project_cache: dict[str, Project | None] = {}
    module_cache: dict[tuple[int, str], ProjectModule | None] = {}
    next_sort_cache: dict[int, int] = {}

    public_items: list[dict[str, Any]] = []
    internal_items: list[dict[str, Any]] = []
    summary = {"total": len(payload.items), "insert": 0, "update": 0, "skip": 0, "conflict": 0}

    def add_public(idx: int, data: dict[str, Any], action: str, fp_id: int | None,
                   changes: dict[str, Any] | None = None, conflict_reason: str | None = None):
        public_items.append(
            {
                "index": idx,
                "entity": "function_point",
                "project_code": data["project_code"],
                "module_code": data["module_code"],
                "function_code": data["function_code"],
                "action": action,
                "function_point_id": fp_id,
                "changes": changes or {},
                "conflict_reason": conflict_reason,
                "evidence": data.get("evidence"),
            }
        )

    for idx, (item, data) in enumerate(zip(payload.items, normalized)):
        project_code = data["project_code"]
        module_code = data["module_code"]
        function_code = data["function_code"]
        evidence = data.get("evidence")

        def conflict(reason: str, fp_id: int | None = None):
            summary["conflict"] += 1
            add_public(idx, data, "conflict", fp_id, conflict_reason=reason)
            internal_items.append({"action": "conflict", "reason": reason, "function_point_id": fp_id})

        if not project_code or not module_code or not function_code:
            conflict("project_code、module_code、function_code 均不能为空")
            continue
        if key_counts.get((project_code, function_code), 0) > 1:
            conflict("同一请求内存在重复的 project_code + function_code")
            continue

        if project_code not in project_cache:
            project_cache[project_code] = _lookup_project(db, project_code)
        project = project_cache[project_code]
        if not project:
            conflict(f"项目编号不存在：{project_code}")
            continue

        mkey = (project.id, module_code)
        if mkey not in module_cache:
            module_cache[mkey] = _lookup_module(db, project.id, module_code)
        module = module_cache[mkey]
        if not module:
            conflict(f"模块编号不存在或不属于项目 {project_code}：{module_code}")
            continue

        fp = (
            db.query(FunctionPoint)
            .filter(FunctionPoint.project_id == project.id, FunctionPoint.function_code == function_code)
            .first()
        )

        # 评估状态与优先级校验（同步禁止自动设置“已验收”）
        if "evaluation_status" in item.model_fields_set and item.evaluation_status is not None:
            if item.evaluation_status == "已验收":
                conflict("不允许通过同步将功能点置为已验收（Owner 验收只能由 Owner 决定）", fp.id if fp else None)
                continue
            if item.evaluation_status not in FUNCTION_STATUSES:
                conflict(f"evaluation_status 非法：{item.evaluation_status}", fp.id if fp else None)
                continue
        elif "evaluation_status" in item.model_fields_set and item.evaluation_status is None:
            conflict("evaluation_status 显式提供时不能为 null", fp.id if fp else None)
            continue

        if "priority" in item.model_fields_set and item.priority is not None:
            if item.priority not in PRIORITIES:
                conflict(f"priority 非法：{item.priority}", fp.id if fp else None)
                continue
        elif "priority" in item.model_fields_set and item.priority is None:
            conflict("priority 显式提供时不能为 null", fp.id if fp else None)
            continue

        if fp is None:
            # 新增
            name = item.name.strip() if item.name else ""
            if not name:
                conflict("新增功能点必须提供非空 name")
                continue
            sort_order = next_sort_cache.get(module.id)
            if sort_order is None:
                max_sort = (
                    db.query(func.max(FunctionPoint.sort_order))
                    .filter(FunctionPoint.module_id == module.id)
                    .scalar()
                )
                sort_order = int(max_sort or 0) + 1
            next_sort_cache[module.id] = sort_order + 1
            insert_data = {
                "project_id": project.id,
                "module_id": module.id,
                "function_code": function_code,
                "name": name,
                "description": item.description,
                "priority": item.priority or "P2",
                "status": item.evaluation_status or "未实现",
                "in_contract": item.in_contract,
                "acceptance_criteria": item.acceptance_criteria,
                "current_version": item.current_version,
                "remarks": item.remarks,
                "source_status": item.source_status,
                "source_file": item.source_file,
                "source_section": item.source_section,
                "owner_confirmed": False,
                "sort_order": sort_order,
            }
            after_synthetic = _snapshot(None, synthetic=insert_data)
            summary["insert"] += 1
            add_public(idx, data, "insert", None, changes={k: {"before": None, "after": v} for k, v in insert_data.items() if k not in ("project_id", "module_id", "function_code", "owner_confirmed", "sort_order")})
            internal_items.append(
                {
                    "action": "insert",
                    "item_schema": item,
                    "item_index": idx,
                    "project_code": project_code,
                    "module_code": module_code,
                    "function_code": function_code,
                    "project_id": project.id,
                    "module_id": module.id,
                    "insert_data": insert_data,
                    "before": None,
                    "after": after_synthetic,
                }
            )
            continue

        # 更新：仅处理请求中显式提供的字段；不触碰 owner_confirmed
        update_map: dict[str, Any] = {}
        changes: dict[str, Any] = {}
        conflict_reason: str | None = None
        before = _snapshot(fp)
        for input_name, attr_name in SYNC_FIELD_MAP:
            if input_name not in item.model_fields_set:
                continue
            raw_value = getattr(item, input_name)
            if input_name == "name":
                new_value = raw_value.strip() if isinstance(raw_value, str) else ""
                if not new_value:
                    conflict_reason = "name 显式提供时不能为空"
                    break
            elif input_name == "priority":
                new_value = raw_value
                if new_value not in PRIORITIES:
                    conflict_reason = f"priority 非法：{new_value}"
                    break
            elif input_name == "evaluation_status":
                new_value = raw_value
                if new_value == "已验收":
                    conflict_reason = "不允许通过同步将功能点置为已验收（Owner 验收只能由 Owner 决定）"
                    break
                if new_value not in FUNCTION_STATUSES:
                    conflict_reason = f"evaluation_status 非法：{new_value}"
                    break
            else:
                new_value = raw_value
            old_value = getattr(fp, attr_name)
            if old_value != new_value:
                update_map[attr_name] = new_value
                changes[input_name] = {"before": iso(old_value) if hasattr(old_value, "isoformat") else old_value, "after": new_value}

        if conflict_reason:
            conflict(conflict_reason, fp.id)
            continue

        if not update_map:
            summary["skip"] += 1
            add_public(idx, data, "skip", fp.id, changes={})
            internal_items.append(
                {
                    "action": "skip",
                    "item_schema": item,
                    "item_index": idx,
                    "project_code": project_code,
                    "module_code": module_code,
                    "function_code": function_code,
                    "function_point_id": fp.id,
                    "project_id": project.id,
                    "before": before,
                    "after": before,
                }
            )
            continue

        after_synthetic = dict(before or {})
        after_synthetic.update(update_map)
        summary["update"] += 1
        add_public(idx, data, "update", fp.id, changes=changes)
        internal_items.append(
            {
                "action": "update",
                "item_schema": item,
                "item_index": idx,
                "project_code": project_code,
                "module_code": module_code,
                "function_code": function_code,
                "function_point_id": fp.id,
                "project_id": project.id,
                "update_map": update_map,
                "before": before,
                "after": after_synthetic,
            }
        )

    return {
        "preview": True,
        "source": source,
        "agent": agent,
        "idempotency_key": idempotency_key,
        "summary": summary,
        "items": public_items,
        "_internal_items": internal_items,
    }


def public_plan(plan: dict[str, Any]) -> dict[str, Any]:
    return {k: (v if k != "items" else [_public_item(i) for i in v]) for k, v in plan.items() if not k.startswith("_")}


def _generate_batch_no(db: Session) -> str:
    prefix = f"SYNC-{datetime.now().strftime('%Y%m%d')}-"
    last = (
        db.query(McpSyncBatch.batch_no)
        .filter(McpSyncBatch.batch_no.like(prefix + "%"))
        .order_by(McpSyncBatch.batch_no.desc())
        .first()
    )
    seq = 1
    if last:
        try:
            seq = int(str(last[0]).rsplit("-", 1)[1]) + 1
        except Exception:
            seq = int(db.query(func.count(McpSyncBatch.id)).filter(McpSyncBatch.batch_no.like(prefix + "%")).scalar() or 0) + 1
    return f"{prefix}{seq:04d}"


def batch_to_dict(db: Session, batch: McpSyncBatch, *, replayed: bool) -> dict[str, Any]:
    rows = (
        db.query(McpSyncItem)
        .filter(McpSyncItem.batch_id == batch.id)
        .order_by(McpSyncItem.item_index, McpSyncItem.id)
        .all()
    )
    items = []
    for row in rows:
        try:
            changes = json.loads(row.changed_fields_json) if row.changed_fields_json else {}
        except Exception:
            changes = {}
        items.append(
            {
                "index": row.item_index,
                "entity": row.entity_type,
                "project_code": row.project_code,
                "module_code": row.module_code,
                "function_code": row.function_code,
                "action": row.action,
                "function_point_id": row.function_point_id,
                "changes": changes,
                "conflict_reason": None if row.action != "conflict" else (row.evidence_note or "同步冲突"),
                "evidence": _evidence_from_item_row(row),
            }
        )
    return {
        "preview": False,
        "batch_no": batch.batch_no,
        "idempotency_key": batch.idempotency_key,
        "source": batch.source,
        "agent": batch.agent,
        "client_id": batch.client_id,
        "operator_name": batch.operator_name,
        "replayed": replayed,
        "summary": {
            "total": batch.item_count,
            "insert": batch.inserted_count,
            "update": batch.updated_count,
            "skip": batch.skipped_count,
            "conflict": batch.conflict_count,
        },
        "items": items,
        "created_at": iso(batch.created_at),
    }


def import_sync(
    db: Session,
    payload: McpSyncRequest,
    user: SysUser,
    client_id: str | None = None,
) -> dict[str, Any]:
    """受控幂等导入；冲突或异常时完整回滚。"""
    idempotency_key, canonical = compute_idempotency_key(payload)
    source = payload.source.strip()
    agent = payload.agent.strip() if payload.agent else None

    existing = db.query(McpSyncBatch).filter(McpSyncBatch.idempotency_key == idempotency_key).first()
    if existing:
        return batch_to_dict(db, existing, replayed=True)

    plan = plan_sync(db, payload)
    if plan["summary"]["conflict"] > 0:
        conflicts = [i for i in plan["items"] if i["action"] == "conflict"]
        raise HTTPException(
            status_code=409,
            detail={
                "message": "同步存在冲突或校验失败，未写入任何数据",
                "summary": plan["summary"],
                "conflicts": conflicts,
            },
        )

    try:
        batch_no = _generate_batch_no(db)
        batch = McpSyncBatch(
            batch_no=batch_no,
            idempotency_key=idempotency_key,
            source=source,
            agent=agent,
            client_id=client_id,
            operator_id=user.id,
            operator_name=user.display_name,
            item_count=plan["summary"]["total"],
            inserted_count=plan["summary"]["insert"],
            updated_count=plan["summary"]["update"],
            skipped_count=plan["summary"]["skip"],
            conflict_count=0,
            request_sha256=idempotency_key,
            summary_json=json.dumps(
                {"summary": plan["summary"], "source": source, "agent": agent},
                ensure_ascii=False,
            ),
        )
        db.add(batch)
        db.flush()

        affected_projects: set[int] = set()
        item_rows: list[McpSyncItem] = []

        for internal in plan["_internal_items"]:
            item_schema: McpSyncItemSchema = internal["item_schema"]
            action = internal["action"]
            fp_id: int | None = internal.get("function_point_id")
            before = internal.get("before")
            after = internal.get("after")

            if action == "insert":
                insert_data = internal["insert_data"]
                fp = FunctionPoint(**insert_data)
                db.add(fp)
                db.flush()
                fp_id = fp.id
                affected_projects.add(fp.project_id)
                after = _snapshot(fp)
            elif action == "update":
                fp = db.get(FunctionPoint, internal["function_point_id"])
                if not fp:
                    raise HTTPException(status_code=409, detail=f"功能点已不存在：{internal['function_point_id']}")
                before = _snapshot(fp)
                for attr, value in internal["update_map"].items():
                    setattr(fp, attr, value)
                db.flush()
                after = _snapshot(fp)
                affected_projects.add(fp.project_id)
            else:
                fp = db.get(FunctionPoint, fp_id) if fp_id else None
                before = _snapshot(fp)
                after = before

            row = McpSyncItem(
                batch_id=batch.id,
                item_index=internal["item_index"],
                entity_type="function_point",
                project_code=internal["project_code"],
                module_code=internal["module_code"],
                function_code=internal["function_code"],
                function_point_id=fp_id,
                action=action,
                changed_fields_json=json.dumps(
                    _public_item_by_action(internal, action), ensure_ascii=False
                ),
                before_json=json.dumps(before, ensure_ascii=False) if before is not None else None,
                after_json=json.dumps(after, ensure_ascii=False) if after is not None else None,
            )
            _store_evidence_fields(row, item_schema, source)
            db.add(row)
            item_rows.append(row)

        for project_id in affected_projects:
            recalculate_project_progress(db, project_id)

        db.commit()
        db.refresh(batch)
        return batch_to_dict(db, batch, replayed=False)
    except HTTPException:
        db.rollback()
        raise
    except Exception:
        db.rollback()
        raise


def _public_item_by_action(internal: dict[str, Any], action: str) -> dict[str, Any]:
    item_schema: McpSyncItemSchema = internal["item_schema"]
    if action == "insert":
        insert_data = internal["insert_data"]
        return {
            k: {"before": None, "after": v}
            for k, v in insert_data.items()
            if k not in ("project_id", "module_id", "function_code", "owner_confirmed", "sort_order")
        }
    if action == "update":
        changes: dict[str, Any] = {}
        for input_name, attr_name in SYNC_FIELD_MAP:
            if attr_name in internal["update_map"]:
                changes[input_name] = {
                    "before": (internal.get("before") or {}).get(attr_name),
                    "after": internal["update_map"][attr_name],
                }
        return changes
    return {}