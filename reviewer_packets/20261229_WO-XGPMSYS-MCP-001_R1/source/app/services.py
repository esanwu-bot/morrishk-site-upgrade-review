from datetime import date, datetime
from decimal import Decimal

from fastapi import HTTPException
from sqlalchemy import func, or_
from sqlalchemy.orm import Session

from .constants import (
    FUNCTION_STATUS_WEIGHTS,
    FUNCTION_STATUSES,
    MODULE_STATUSES,
    OWNER_ACCEPTANCE_LABELS,
    OWNER_ACCEPTANCE_STATUSES,
    PRIORITIES,
    PROJECT_STATUSES,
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
    WorkOrder,
    WorkOrderAttachment,
    WorkOrderFunction,
    WorkOrderLog,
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


def work_order_summary(wo: WorkOrder) -> dict:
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
        "owner_acceptance_label": OWNER_ACCEPTANCE_LABELS.get(wo.owner_acceptance_status, wo.owner_acceptance_status),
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


def work_order_detail(db: Session, wo: WorkOrder) -> dict:
    data = work_order_summary(wo)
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