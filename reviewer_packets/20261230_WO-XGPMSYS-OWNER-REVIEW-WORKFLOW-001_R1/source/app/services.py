import json
from datetime import date, datetime
from decimal import Decimal

from fastapi import HTTPException
from sqlalchemy import func, or_
from sqlalchemy.orm import Session

from .constants import (
    FUNCTION_STATUS_WEIGHTS,
    FUNCTION_STATUSES,
    LEGACY_OWNER_REVIEW_STATUSES,
    MODULE_STATUSES,
    OWNER_ACCEPTANCE_LABELS,
    OWNER_ACCEPTANCE_STATUSES,
    OWNER_DECISION_TO_STATUS,
    OWNER_REVIEW_LEGACY_CUTOFF_KEY,
    OWNER_REVIEW_STATUSES,
    PRIORITIES,
    PROJECT_STATUSES,
    REVIEWER_CONCLUSION_TO_OWNER_STATUS,
    REVIEWER_CONCLUSIONS,
    WORK_ORDER_STATUSES,
    WORK_ORDER_TYPES,
)
from .deps import get_user_role_codes
from .models import (
    FunctionPoint,
    Project,
    ProjectMember,
    ProjectModule,
    SysRole,
    SysUser,
    SysUserRole,
    SystemConfig,
    WorkOrder,
    WorkOrderAttachment,
    WorkOrderFunction,
    WorkOrderLog,
    WorkOrderReviewHistory,
    WorkOrderReviewRecord,
)


def validate_choice(value: str, allowed: list[str], label: str):
    if value not in allowed:
        raise HTTPException(status_code=400, detail=f"{label}非法：{value}，可选值：{', '.join(allowed)}")


def iso(dt):
    if isinstance(dt, (datetime, date)):
        return dt.isoformat()
    return dt


def user_dict(db: Session, user: SysUser) -> dict:
    return {
        "id": user.id,
        "username": user.username,
        "display_name": user.display_name,
        "email": user.email,
        "phone": user.phone,
        "status": user.status,
        "last_login_at": iso(user.last_login_at),
        "roles": get_user_role_codes(db, user.id),
        "created_at": iso(user.created_at),
    }


def compute_progress(statuses: list[str]) -> float:
    if not statuses:
        return 0.0
    total = sum(FUNCTION_STATUS_WEIGHTS.get(status, 0) for status in statuses)
    return round(total / len(statuses), 2)


def recalculate_project_progress(db: Session, project_id: int):
    project = db.get(Project, project_id)
    if not project:
        return
    statuses = [row[0] for row in db.query(FunctionPoint.status).filter(FunctionPoint.project_id == project_id).all()]
    project.progress = Decimal(str(compute_progress(statuses)))


def module_stats(db: Session, module_id: int) -> dict:
    rows = (
        db.query(FunctionPoint.status, func.count(FunctionPoint.id))
        .filter(FunctionPoint.module_id == module_id)
        .group_by(FunctionPoint.status)
        .all()
    )
    counts = {status: int(count) for status, count in rows}
    total = sum(counts.values())
    progress = compute_progress([status for status, count in counts.items() for _ in range(count)])
    return {"function_count": total, "status_counts": counts, "progress": progress}


def project_summary(db: Session, project: Project, include_modules: bool = False) -> dict:
    modules_count = db.query(func.count(ProjectModule.id)).filter(ProjectModule.project_id == project.id).scalar() or 0
    functions_count = db.query(func.count(FunctionPoint.id)).filter(FunctionPoint.project_id == project.id).scalar() or 0
    rows = (
        db.query(FunctionPoint.status, func.count(FunctionPoint.id))
        .filter(FunctionPoint.project_id == project.id)
        .group_by(FunctionPoint.status)
        .all()
    )
    status_counts = {status: int(count) for status, count in rows}
    progress = compute_progress([status for status, count in status_counts.items() for _ in range(count)])
    work_orders_count = db.query(func.count(WorkOrder.id)).filter(WorkOrder.project_id == project.id).scalar() or 0
    data = {
        "id": project.id,
        "code": project.code,
        "name": project.name,
        "description": project.description,
        "owner_id": project.owner_id,
        "owner_name": project.owner.display_name if project.owner else None,
        "status": project.status,
        "progress": progress,
        "start_date": iso(project.start_date),
        "end_date": iso(project.end_date),
        "module_count": int(modules_count),
        "function_count": int(functions_count),
        "function_status_counts": status_counts,
        "work_order_count": int(work_orders_count),
        "created_at": iso(project.created_at),
        "updated_at": iso(project.updated_at),
    }
    if include_modules:
        data["modules"] = [module_dict(db, module) for module in project.modules]
    return data


def module_dict(db: Session, module: ProjectModule) -> dict:
    stats = module_stats(db, module.id)
    return {
        "id": module.id,
        "project_id": module.project_id,
        "project_name": module.project.name if module.project else None,
        "code": module.code,
        "name": module.name,
        "description": module.description,
        "sort_order": module.sort_order,
        "status": module.status,
        "function_count": stats["function_count"],
        "function_status_counts": stats["status_counts"],
        "progress": stats["progress"],
        "created_at": iso(module.created_at),
        "updated_at": iso(module.updated_at),
    }


def function_dict(db: Session, fp: FunctionPoint, include_work_orders: bool = False, linked_count: int | None = None) -> dict:
    data = {
        "id": fp.id,
        "project_id": fp.project_id,
        "project_name": fp.project.name if fp.project else None,
        "module_id": fp.module_id,
        "module_name": fp.module.name if fp.module else None,
        "function_code": fp.function_code,
        "name": fp.name,
        "description": fp.description,
        "priority": fp.priority,
        "status": fp.status,
        "in_contract": fp.in_contract,
        "acceptance_criteria": fp.acceptance_criteria,
        "current_version": fp.current_version,
        "remarks": fp.remarks,
        "source_status": fp.source_status,
        "source_file": fp.source_file,
        "source_section": fp.source_section,
        "owner_confirmed": bool(fp.owner_confirmed),
        "sort_order": fp.sort_order,
        "created_at": iso(fp.created_at),
        "updated_at": iso(fp.updated_at),
    }
    if linked_count is not None:
        data["linked_work_order_count"] = int(linked_count)
    if include_work_orders:
        rows = (
            db.query(WorkOrder)
            .join(WorkOrderFunction, WorkOrderFunction.work_order_id == WorkOrder.id)
            .filter(WorkOrderFunction.function_point_id == fp.id)
            .order_by(WorkOrder.id.desc())
            .all()
        )
        data["linked_work_orders"] = [
            {
                "id": wo.id,
                "work_order_no": wo.work_order_no,
                "title": wo.title,
                "type": wo.type,
                "status": wo.status,
                "owner_acceptance_status": wo.owner_acceptance_status,
                "owner_acceptance_label": OWNER_ACCEPTANCE_LABELS.get(wo.owner_acceptance_status, wo.owner_acceptance_status),
            }
            for wo in rows
        ]
        data["linked_work_order_count"] = len(rows)
    return data


def work_order_function_brief(wo: WorkOrder) -> list[dict]:
    links = sorted(wo.function_links, key=lambda x: (x.function_point.function_code if x.function_point else ""))
    return [
        {
            "id": link.function_point.id,
            "function_code": link.function_point.function_code,
            "name": link.function_point.name,
            "module_id": link.function_point.module_id,
            "module_name": link.function_point.module.name if link.function_point.module else None,
            "status": link.function_point.status,
        }
        for link in links
        if link.function_point
    ]


def get_owner_review_legacy_cutoff(db: Session) -> int:
    """读取固定的历史工单边界（fail-closed）。

    - 配置存在且为非负整数：返回配置值（0 表示全新空库，>0 表示固定 MAX(id) 边界）。
    - 配置缺失且库内没有工单：返回 0，允许全新库直接使用新流程。
    - 配置缺失但库内已有工单，或配置为空值/负数/非法字符串：返回 -1，
      fail-closed，所有工单均按历史只读隔离，直到修正配置或执行迁移。
    """
    row = db.query(SystemConfig).filter(SystemConfig.config_key == OWNER_REVIEW_LEGACY_CUTOFF_KEY).first()
    if not row or row.config_value is None:
        existing = db.query(func.count(WorkOrder.id)).scalar() or 0
        return -1 if int(existing) > 0 else 0
    raw = str(row.config_value).strip()
    if not raw:
        return -1
    try:
        value = int(raw)
    except (TypeError, ValueError):
        return -1
    return -1 if value < 0 else value


def is_owner_review_legacy(work_order_id: int, legacy_cutoff: int) -> bool:
    if legacy_cutoff < 0:
        return True
    return legacy_cutoff > 0 and int(work_order_id) <= int(legacy_cutoff)


def normalize_evidence_refs(refs: list | None) -> str | None:
    if not refs:
        return None
    return json.dumps(refs, ensure_ascii=False, separators=(",", ":"))


def parse_evidence_refs(raw: str | None) -> list:
    if not raw:
        return []
    try:
        value = json.loads(raw)
    except (TypeError, ValueError):
        return []
    return value if isinstance(value, list) else []


def review_record_dict(row: WorkOrderReviewRecord) -> dict:
    return {
        "id": row.id,
        "work_order_id": row.work_order_id,
        "reviewer_id": row.reviewer_id,
        "reviewer_name": row.reviewer_name,
        "conclusion": row.conclusion,
        "comment": row.comment,
        "evidence_refs": parse_evidence_refs(row.evidence_refs_json),
        "created_at": iso(row.created_at),
    }


def review_history_dict(row: WorkOrderReviewHistory) -> dict:
    return {
        "id": row.id,
        "work_order_id": row.work_order_id,
        "action": row.action,
        "from_status": row.from_status,
        "to_status": row.to_status,
        "actor_type": row.actor_type,
        "operator_id": row.operator_id,
        "operator_name": row.operator_name,
        "reason": row.reason,
        "evidence_refs": parse_evidence_refs(row.evidence_refs_json),
        "created_at": iso(row.created_at),
    }


def add_owner_review_history(
    db: Session,
    work_order_id: int,
    *,
    action: str,
    from_status: str | None,
    to_status: str,
    actor_type: str,
    operator: SysUser | None,
    reason: str | None = None,
    evidence_refs: list | None = None,
) -> WorkOrderReviewHistory:
    row = WorkOrderReviewHistory(
        work_order_id=work_order_id,
        action=action,
        from_status=from_status,
        to_status=to_status,
        actor_type=actor_type,
        operator_id=operator.id if operator else None,
        operator_name=operator.display_name if operator else "system",
        reason=reason,
        evidence_refs_json=normalize_evidence_refs(evidence_refs),
        created_at=datetime.now(),
    )
    db.add(row)
    return row


def owner_roles(db: Session, user: SysUser | None) -> set[str]:
    if user is None:
        return set()
    return set(get_user_role_codes(db, user.id))


def can_submit_delivery(db: Session, wo: WorkOrder, user: SysUser | None, legacy_cutoff: int) -> bool:
    if user is None or is_owner_review_legacy(wo.id, legacy_cutoff):
        return False
    roles = owner_roles(db, user)
    if roles.intersection({"mcp_reader", "mcp_writer"}):
        return False
    if not roles.intersection({"admin", "manager", "developer"}):
        return False
    return wo.owner_acceptance_status in ("NOT_SUBMITTED", "REVIEW_CHANGES_REQUIRED")


def can_review_work_order(db: Session, wo: WorkOrder, user: SysUser | None, legacy_cutoff: int) -> bool:
    if user is None or is_owner_review_legacy(wo.id, legacy_cutoff):
        return False
    if wo.owner_acceptance_status != "PENDING_REVIEW":
        return False
    roles = owner_roles(db, user)
    if roles.intersection({"mcp_reader", "mcp_writer"}):
        return False
    return "reviewer" in roles


def assert_owner_can_decide(db: Session, wo: WorkOrder, user: SysUser | None) -> SysUser:
    """Owner 唯一身份依据：当前项目 project.owner_id 对应的启用用户。admin 角色本身不放行。"""
    if user is None:
        raise HTTPException(status_code=403, detail="未登录，不能执行 Owner 决策")
    roles = owner_roles(db, user)
    if roles.intersection({"mcp_reader", "mcp_writer"}):
        raise HTTPException(status_code=403, detail="MCP 服务账号不能执行 Owner 决策")
    project = db.get(Project, wo.project_id)
    if not project or project.owner_id is None:
        raise HTTPException(status_code=403, detail="项目 Owner 未配置，不能执行 Owner 决策")
    owner = db.get(SysUser, project.owner_id)
    if not owner or int(owner.status) != 1:
        raise HTTPException(status_code=403, detail="项目 Owner 不存在或已停用，不能执行 Owner 决策")
    if int(user.id) != int(project.owner_id):
        raise HTTPException(status_code=403, detail="仅当前项目 Owner 可执行 Owner 决策")
    return owner


def can_owner_decide(db: Session, wo: WorkOrder, user: SysUser | None, legacy_cutoff: int) -> bool:
    if user is None or is_owner_review_legacy(wo.id, legacy_cutoff):
        return False
    if wo.owner_acceptance_status not in ("PENDING_OWNER_DECISION", "OWNER_DEFERRED"):
        return False
    try:
        assert_owner_can_decide(db, wo, user)
    except HTTPException:
        return False
    return True


def _assert_not_legacy(legacy_cutoff: int, wo: WorkOrder):
    if is_owner_review_legacy(wo.id, legacy_cutoff):
        raise HTTPException(status_code=409, detail="历史导入工单只读隔离，不进入新的 Owner 审核流程")


def _assert_owner_review_state(wo: WorkOrder, allowed: tuple[str, ...], message: str):
    if wo.owner_acceptance_status not in allowed:
        raise HTTPException(
            status_code=409,
            detail=f"{message}：当前 Owner 状态为 {wo.owner_acceptance_status}",
        )


def _load_locked_work_order(db: Session, work_order_id: int) -> WorkOrder:
    wo = db.query(WorkOrder).filter(WorkOrder.id == work_order_id).with_for_update().first()
    if not wo:
        raise HTTPException(status_code=404, detail="工单不存在")
    return wo


def _run_owner_review_transaction(db: Session, operation):
    try:
        result = operation()
        db.commit()
        return result
    except HTTPException:
        db.rollback()
        raise
    except Exception:
        db.rollback()
        raise HTTPException(status_code=500, detail="Owner 审核操作失败，事务已回滚")


def submit_owner_review_delivery(db: Session, work_order_id: int, user: SysUser, payload) -> WorkOrder:
    """提交/重新提交交付材料，并在同一事务内推进状态与写入历史。"""
    def operation():
        wo = _load_locked_work_order(db, work_order_id)
        legacy_cutoff = get_owner_review_legacy_cutoff(db)
        _assert_not_legacy(legacy_cutoff, wo)
        _assert_owner_review_state(
            wo,
            ("NOT_SUBMITTED", "REVIEW_CHANGES_REQUIRED"),
            "当前状态不允许提交交付",
        )
        old_status = wo.owner_acceptance_status
        if payload is not None:
            if payload.implementation_branch is not None:
                wo.implementation_branch = payload.implementation_branch
            if payload.commit_sha is not None:
                wo.commit_sha = payload.commit_sha
            if payload.test_result is not None:
                wo.test_result = payload.test_result
            note = (payload.note or "").strip() or "提交交付材料"
            evidence_refs = list(payload.evidence_refs or [])
        else:
            note = "提交交付材料"
            evidence_refs = []
        wo.owner_acceptance_status = "PENDING_REVIEW"
        wo.owner_accepted_at = None
        add_owner_review_history(
            db,
            wo.id,
            action="delivery_submitted",
            from_status=old_status,
            to_status="PENDING_REVIEW",
            actor_type="submitter",
            operator=user,
            reason=note,
            evidence_refs=evidence_refs,
        )
        return wo

    return _run_owner_review_transaction(db, operation)


def create_owner_review_result(db: Session, work_order_id: int, user: SysUser, payload) -> WorkOrder:
    """Reviewer 登记审核结论；结论只推进状态，不产生 Owner 接受结果。"""
    def operation():
        wo = _load_locked_work_order(db, work_order_id)
        legacy_cutoff = get_owner_review_legacy_cutoff(db)
        _assert_not_legacy(legacy_cutoff, wo)
        _assert_owner_review_state(wo, ("PENDING_REVIEW",), "当前状态不允许登记审核结论")
        conclusion = (payload.conclusion or "").strip().upper()
        validate_choice(conclusion, REVIEWER_CONCLUSIONS, "Reviewer 审核结论")
        old_status = wo.owner_acceptance_status
        new_status = REVIEWER_CONCLUSION_TO_OWNER_STATUS[conclusion]
        comment = (payload.comment or "").strip() or None
        evidence_refs = list(payload.evidence_refs or [])
        db.add(
            WorkOrderReviewRecord(
                work_order_id=wo.id,
                reviewer_id=user.id,
                reviewer_name=user.display_name,
                conclusion=conclusion,
                comment=comment,
                evidence_refs_json=normalize_evidence_refs(evidence_refs),
                created_at=datetime.now(),
            )
        )
        wo.owner_acceptance_status = new_status
        wo.owner_accepted_at = None
        add_owner_review_history(
            db,
            wo.id,
            action="reviewer_reviewed",
            from_status=old_status,
            to_status=new_status,
            actor_type="reviewer",
            operator=user,
            reason=comment or f"Reviewer 结论：{conclusion}",
            evidence_refs=evidence_refs,
        )
        return wo

    return _run_owner_review_transaction(db, operation)


def create_owner_review_decision(db: Session, work_order_id: int, user: SysUser, payload) -> WorkOrder:
    """Owner 作出决策，并在同一事务内更新状态与写入历史。"""
    def operation():
        wo = _load_locked_work_order(db, work_order_id)
        # 权限优先：非项目 Owner 一律 403，不暴露状态细节
        assert_owner_can_decide(db, wo, user)
        legacy_cutoff = get_owner_review_legacy_cutoff(db)
        _assert_not_legacy(legacy_cutoff, wo)
        _assert_owner_review_state(
            wo,
            ("PENDING_OWNER_DECISION", "OWNER_DEFERRED"),
            "当前状态不允许 Owner 决策",
        )
        raw_decision = (payload.decision or "").strip().upper()
        if raw_decision == "ACCEPTED":
            raw_decision = "ACCEPT"
        if raw_decision not in OWNER_DECISION_TO_STATUS:
            raise HTTPException(status_code=400, detail=f"Owner 决策非法：{payload.decision}")
        decision_key = raw_decision
        if decision_key.startswith("OWNER_"):
            decision_key = {
                "OWNER_ACCEPTED": "ACCEPT",
                "OWNER_ACCEPTED_WITH_DISCLOSURE": "ACCEPT_WITH_DISCLOSURE",
                "OWNER_REJECTED": "REJECT",
                "OWNER_DEFERRED": "DEFER",
            }[decision_key]
        new_status = OWNER_DECISION_TO_STATUS[raw_decision]
        reason = (payload.reason or "").strip()
        disclosure = (payload.disclosure or "").strip()
        note = (payload.note or "").strip()
        if decision_key == "ACCEPT_WITH_DISCLOSURE":
            if not (disclosure or reason or note):
                raise HTTPException(status_code=400, detail="附披露接受必须填写披露事项")
            note_text = disclosure or reason or note
            if reason and disclosure and reason != disclosure:
                note_text = f"{disclosure}；{reason}"
        elif decision_key in ("REJECT", "DEFER"):
            if not (reason or note):
                raise HTTPException(status_code=400, detail="拒绝或暂缓决定必须填写理由")
            note_text = reason or note
        else:
            note_text = reason or note or "Owner 接受交付"
        evidence_refs = list(payload.evidence_refs or [])
        old_status = wo.owner_acceptance_status
        wo.owner_acceptance_status = new_status
        wo.owner_acceptance_note = note_text[:512]
        wo.owner_accepted_at = datetime.now() if new_status in (
            "OWNER_ACCEPTED",
            "OWNER_ACCEPTED_WITH_DISCLOSURE",
            "OWNER_REJECTED",
        ) else None
        add_owner_review_history(
            db,
            wo.id,
            action="owner_decided",
            from_status=old_status,
            to_status=new_status,
            actor_type="owner",
            operator=user,
            reason=note_text,
            evidence_refs=evidence_refs,
        )
        return wo

    return _run_owner_review_transaction(db, operation)


def work_order_summary(wo: WorkOrder, legacy_cutoff: int = 0) -> dict:
    return {
        "id": wo.id,
        "work_order_no": wo.work_order_no,
        "project_id": wo.project_id,
        "project_name": wo.project.name if wo.project else None,
        "module_id": wo.module_id,
        "module_name": wo.module.name if wo.module else None,
        "title": wo.title,
        "type": wo.type,
        "priority": wo.priority,
        "executor_agent": wo.executor_agent,
        "owner_id": wo.owner_id,
        "owner_name": wo.owner.display_name if wo.owner else None,
        "status": wo.status,
        "owner_acceptance_status": wo.owner_acceptance_status,
        "owner_review_status": wo.owner_acceptance_status,
        "owner_acceptance_label": OWNER_ACCEPTANCE_LABELS.get(wo.owner_acceptance_status, wo.owner_acceptance_status),
        "owner_review_legacy": is_owner_review_legacy(wo.id, legacy_cutoff),
        "plan_start_date": iso(wo.plan_start_date),
        "plan_end_date": iso(wo.plan_end_date),
        "actual_end_date": iso(wo.actual_end_date),
        "commit_sha": wo.commit_sha,
        "function_count": len(wo.function_links),
        "functions": work_order_function_brief(wo),
        "created_at": iso(wo.created_at),
        "updated_at": iso(wo.updated_at),
    }


def log_dict(row: WorkOrderLog) -> dict:
    return {
        "id": row.id,
        "work_order_id": row.work_order_id,
        "action": row.action,
        "from_status": row.from_status,
        "to_status": row.to_status,
        "operator_id": row.operator_id,
        "operator_name": row.operator_name,
        "note": row.note,
        "created_at": iso(row.created_at),
    }


def attachment_dict(row: WorkOrderAttachment) -> dict:
    return {
        "id": row.id,
        "work_order_id": row.work_order_id,
        "filename": row.filename,
        "content_type": row.content_type,
        "size_bytes": row.size_bytes,
        "sha256": row.sha256,
        "category": row.category,
        "description": row.description,
        "uploaded_by": row.uploaded_by,
        "uploader_name": row.uploader.display_name if row.uploader else None,
        "download_url": f"/api/attachments/{row.id}/download",
        "created_at": iso(row.created_at),
    }


def work_order_detail(db: Session, wo: WorkOrder, user: SysUser | None = None) -> dict:
    legacy_cutoff = get_owner_review_legacy_cutoff(db)
    data = work_order_summary(wo, legacy_cutoff)
    reviews = (
        db.query(WorkOrderReviewRecord)
        .filter(WorkOrderReviewRecord.work_order_id == wo.id)
        .order_by(WorkOrderReviewRecord.id.asc())
        .all()
    )
    history = (
        db.query(WorkOrderReviewHistory)
        .filter(WorkOrderReviewHistory.work_order_id == wo.id)
        .order_by(WorkOrderReviewHistory.id.asc())
        .all()
    )
    review_list = [review_record_dict(row) for row in reviews]
    history_list = [review_history_dict(row) for row in history]
    permissions = {
        "can_submit_delivery": can_submit_delivery(db, wo, user, legacy_cutoff),
        "can_review": can_review_work_order(db, wo, user, legacy_cutoff),
        "can_owner_decide": can_owner_decide(db, wo, user, legacy_cutoff),
    }
    latest_owner_decision = next(
        (item for item in reversed(history_list) if item["action"] == "owner_decided"),
        None,
    )
    data.update(
        {
            "description": wo.description,
            "implementation_branch": wo.implementation_branch,
            "test_result": wo.test_result,
            "reviewer_result": wo.reviewer_result,
            "owner_acceptance_note": wo.owner_acceptance_note,
            "owner_accepted_at": iso(wo.owner_accepted_at),
            "created_by": wo.created_by,
            "creator_name": wo.creator.display_name if wo.creator else None,
            "logs": [log_dict(row) for row in wo.logs],
            "attachments": [attachment_dict(row) for row in wo.attachments],
            "reviews": review_list,
            "review_records": review_list,
            "review_history": history_list,
            "owner_review_history": history_list,
            "latest_owner_decision": latest_owner_decision,
            "owner_review_permissions": permissions,
            "can_submit_delivery": permissions["can_submit_delivery"],
            "can_review": permissions["can_review"],
            "can_owner_decide": permissions["can_owner_decide"],
        }
    )
    return data


def add_work_order_log(
    db: Session,
    work_order_id: int,
    operator: SysUser | None,
    action: str,
    note: str | None = None,
    from_status: str | None = None,
    to_status: str | None = None,
):
    db.add(
        WorkOrderLog(
            work_order_id=work_order_id,
            action=action,
            from_status=from_status,
            to_status=to_status,
            operator_id=operator.id if operator else None,
            operator_name=operator.display_name if operator else "system",
            note=note,
        )
    )


def generate_work_order_no(db: Session) -> str:
    prefix = f"WO-{datetime.now().strftime('%Y%m%d')}-"
    last = (
        db.query(WorkOrder.work_order_no)
        .filter(WorkOrder.work_order_no.like(prefix + "%"))
        .order_by(WorkOrder.work_order_no.desc())
        .first()
    )
    seq = 1
    if last:
        try:
            seq = int(str(last[0]).rsplit("-", 1)[1]) + 1
        except Exception:
            seq = db.query(func.count(WorkOrder.id)).filter(WorkOrder.work_order_no.like(prefix + "%")).scalar() + 1
    return f"{prefix}{seq:04d}"


def validate_function_ids(db: Session, project_id: int, function_ids: list[int]) -> list[FunctionPoint]:
    if not function_ids:
        return []
    unique_ids = list(dict.fromkeys(int(i) for i in function_ids))
    rows = db.query(FunctionPoint).filter(FunctionPoint.id.in_(unique_ids)).all()
    if len(rows) != len(unique_ids):
        found = {row.id for row in rows}
        missing = [i for i in unique_ids if i not in found]
        raise HTTPException(status_code=400, detail=f"关联功能点不存在：{missing}")
    wrong_project = [row.function_code for row in rows if row.project_id != project_id]
    if wrong_project:
        raise HTTPException(status_code=400, detail=f"功能点不属于工单所属项目：{', '.join(wrong_project)}")
    return rows


def get_function_linked_counts(db: Session, function_ids: list[int]) -> dict[int, int]:
    if not function_ids:
        return {}
    rows = (
        db.query(WorkOrderFunction.function_point_id, func.count(WorkOrderFunction.id))
        .filter(WorkOrderFunction.function_point_id.in_(function_ids))
        .group_by(WorkOrderFunction.function_point_id)
        .all()
    )
    return {int(fid): int(count) for fid, count in rows}


def role_list(db: Session) -> list[dict]:
    return [
        {"id": row.id, "code": row.code, "name": row.name, "description": row.description}
        for row in db.query(SysRole).order_by(SysRole.id).all()
    ]


def project_member_dict(member: ProjectMember) -> dict:
    return {
        "id": member.id,
        "project_id": member.project_id,
        "user_id": member.user_id,
        "username": member.user.username if member.user else None,
        "display_name": member.user.display_name if member.user else None,
        "project_role": member.project_role,
        "joined_at": iso(member.joined_at),
    }