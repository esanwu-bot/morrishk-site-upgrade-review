import hashlib
import uuid
from datetime import date, datetime
from pathlib import Path

from fastapi import APIRouter, Depends, File, Form, HTTPException, UploadFile
from fastapi.responses import FileResponse
from sqlalchemy import or_
from sqlalchemy.orm import Session

from ..config import settings
from ..constants import (
    PRIORITIES,
    WORK_ORDER_STATUSES,
    WORK_ORDER_TYPES,
)
from ..database import get_db
from ..deps import get_current_user, require_admin, require_contributor
from ..models import (
    FunctionPoint,
    Project,
    ProjectModule,
    SysUser,
    WorkOrder,
    WorkOrderAttachment,
    WorkOrderFunction,
    WorkOrderLog,
    WorkOrderReviewHistory,
    WorkOrderReviewRecord,
)
from ..schemas import WorkOrderCreate, WorkOrderLogCreate, WorkOrderUpdate
from ..services import (
    add_work_order_log,
    attachment_dict,
    generate_work_order_no,
    get_owner_review_legacy_cutoff,
    log_dict,
    validate_choice,
    validate_function_ids,
    work_order_detail,
    work_order_summary,
)

router = APIRouter(prefix="/api", tags=["work-orders"])

FORBIDDEN_OWNER_REVIEW_FIELDS = (
    "owner_acceptance_status",
    "owner_acceptance_note",
    "owner_accepted_at",
    "reviewer_result",
)


def _reject_owner_review_fields(payload):
    supplied = set(getattr(payload, "model_fields_set", set()))
    forbidden = sorted(supplied.intersection(FORBIDDEN_OWNER_REVIEW_FIELDS))
    if forbidden:
        raise HTTPException(
            status_code=400,
            detail="Owner/Reviewer 字段禁止通过通用工单接口写入，请使用专用 Owner 审核接口",
        )


def _get_work_order_or_404(db: Session, work_order_id: int) -> WorkOrder:
    row = db.get(WorkOrder, work_order_id)
    if not row:
        raise HTTPException(status_code=404, detail="工单不存在")
    return row


@router.get("/work-orders")
def list_work_orders(
    project_id: int | None = None,
    module_id: int | None = None,
    status: str | None = None,
    type: str | None = None,
    priority: str | None = None,
    owner_acceptance_status: str | None = None,
    function_id: int | None = None,
    keyword: str | None = None,
    limit: int = 100,
    offset: int = 0,
    user: SysUser = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    query = db.query(WorkOrder)
    if project_id is not None:
        query = query.filter(WorkOrder.project_id == project_id)
    if module_id is not None:
        query = query.filter(WorkOrder.module_id == module_id)
    if status:
        query = query.filter(WorkOrder.status == status)
    if type:
        query = query.filter(WorkOrder.type == type)
    if priority:
        query = query.filter(WorkOrder.priority == priority)
    if owner_acceptance_status:
        query = query.filter(WorkOrder.owner_acceptance_status == owner_acceptance_status)
    if function_id is not None:
        query = query.join(WorkOrderFunction, WorkOrderFunction.work_order_id == WorkOrder.id).filter(
            WorkOrderFunction.function_point_id == function_id
        )
    if keyword:
        kw = f"%{keyword.strip()}%"
        query = query.filter(
            or_(
                WorkOrder.work_order_no.like(kw),
                WorkOrder.title.like(kw),
                WorkOrder.description.like(kw),
                WorkOrder.executor_agent.like(kw),
                WorkOrder.commit_sha.like(kw),
            )
        )
    total = query.count()
    limit = max(1, min(int(limit), 500))
    offset = max(0, int(offset))
    rows = query.order_by(WorkOrder.updated_at.desc(), WorkOrder.id.desc()).offset(offset).limit(limit).all()
    legacy_cutoff = get_owner_review_legacy_cutoff(db)
    return {
        "items": [work_order_summary(row, legacy_cutoff) for row in rows],
        "total": total,
        "limit": limit,
        "offset": offset,
    }


@router.post("/work-orders")
def create_work_order(
    payload: WorkOrderCreate,
    user: SysUser = Depends(require_contributor),
    db: Session = Depends(get_db),
):
    project = db.get(Project, payload.project_id)
    if not project:
        raise HTTPException(status_code=404, detail="项目不存在")
    if payload.module_id is not None:
        module = db.get(ProjectModule, payload.module_id)
        if not module or module.project_id != project.id:
            raise HTTPException(status_code=400, detail="模块不存在或不属于该项目")
    _reject_owner_review_fields(payload)
    validate_choice(payload.type, WORK_ORDER_TYPES, "工单类型")
    validate_choice(payload.priority, PRIORITIES, "优先级")
    validate_choice(payload.status, WORK_ORDER_STATUSES, "工单状态")
    if not payload.title or not payload.title.strip():
        raise HTTPException(status_code=400, detail="工单标题不能为空")
    if payload.owner_id and not db.get(SysUser, payload.owner_id):
        raise HTTPException(status_code=400, detail="工单负责人不存在")
    functions = validate_function_ids(db, project.id, payload.function_ids)
    wo = WorkOrder(
        work_order_no=generate_work_order_no(db),
        project_id=project.id,
        module_id=payload.module_id,
        title=payload.title.strip(),
        description=payload.description,
        type=payload.type,
        priority=payload.priority,
        executor_agent=payload.executor_agent,
        owner_id=payload.owner_id,
        status=payload.status,
        plan_start_date=payload.plan_start_date,
        plan_end_date=payload.plan_end_date,
        actual_end_date=payload.actual_end_date,
        implementation_branch=payload.implementation_branch,
        commit_sha=payload.commit_sha,
        test_result=payload.test_result,
        reviewer_result=None,
        owner_acceptance_status="NOT_SUBMITTED",
        owner_acceptance_note=None,
        owner_accepted_at=None,
        created_by=user.id,
    )
    db.add(wo)
    db.flush()
    for fp in functions:
        db.add(WorkOrderFunction(work_order_id=wo.id, function_point_id=fp.id))
    add_work_order_log(
        db,
        wo.id,
        user,
        "created",
        note=f"创建工单并关联 {len(functions)} 个功能点",
        to_status=wo.status,
    )
    db.commit()
    db.refresh(wo)
    return work_order_detail(db, wo, user)


@router.get("/work-orders/{work_order_id}")
def get_work_order(work_order_id: int, user: SysUser = Depends(get_current_user), db: Session = Depends(get_db)):
    wo = _get_work_order_or_404(db, work_order_id)
    return work_order_detail(db, wo, user)


@router.patch("/work-orders/{work_order_id}")
def update_work_order(
    work_order_id: int,
    payload: WorkOrderUpdate,
    user: SysUser = Depends(require_contributor),
    db: Session = Depends(get_db),
):
    _reject_owner_review_fields(payload)
    wo = _get_work_order_or_404(db, work_order_id)
    data = payload.model_dump(exclude_unset=True)
    function_ids = data.pop("function_ids", None)

    if "module_id" in data and data["module_id"] is not None:
        module = db.get(ProjectModule, data["module_id"])
        if not module or module.project_id != wo.project_id:
            raise HTTPException(status_code=400, detail="模块不存在或不属于该项目")
    if "title" in data:
        if not data["title"] or not str(data["title"]).strip():
            raise HTTPException(status_code=400, detail="工单标题不能为空")
        data["title"] = str(data["title"]).strip()
    for required_field, field_label in (
        ("type", "工单类型"),
        ("priority", "优先级"),
        ("status", "工单状态"),
    ):
        if required_field in data and not data[required_field]:
            raise HTTPException(status_code=400, detail=f"{field_label}不能为空")
    if "type" in data and data["type"] is not None:
        validate_choice(data["type"], WORK_ORDER_TYPES, "工单类型")
    if "priority" in data and data["priority"] is not None:
        validate_choice(data["priority"], PRIORITIES, "优先级")
    if "status" in data and data["status"] is not None:
        validate_choice(data["status"], WORK_ORDER_STATUSES, "工单状态")
    if "owner_id" in data and data["owner_id"] is not None and not db.get(SysUser, data["owner_id"]):
        raise HTTPException(status_code=400, detail="工单负责人不存在")

    old_status = wo.status
    old_values = {key: getattr(wo, key) for key in data.keys()}

    for key, value in data.items():
        setattr(wo, key, value)

    changed = [key for key, old in old_values.items() if getattr(wo, key) != old]

    if wo.status != old_status:
        add_work_order_log(
            db,
            wo.id,
            user,
            "status_changed",
            note=f"状态由「{old_status}」变更为「{wo.status}」",
            from_status=old_status,
            to_status=wo.status,
        )
        if wo.status == "已完成" and not wo.actual_end_date:
            wo.actual_end_date = date.today()

    other_changed = [key for key in changed if key != "status"]
    if other_changed:
        add_work_order_log(
            db,
            wo.id,
            user,
            "updated",
            note="更新字段：" + ", ".join(sorted(other_changed)),
        )

    if function_ids is not None:
        functions = validate_function_ids(db, wo.project_id, function_ids)
        db.query(WorkOrderFunction).filter(WorkOrderFunction.work_order_id == wo.id).delete(synchronize_session=False)
        db.flush()
        for fp in functions:
            db.add(WorkOrderFunction(work_order_id=wo.id, function_point_id=fp.id))
        add_work_order_log(
            db,
            wo.id,
            user,
            "functions_linked",
            note="更新关联功能点：" + (", ".join(fp.function_code for fp in functions) if functions else "无"),
        )

    db.commit()
    db.refresh(wo)
    return work_order_detail(db, wo, user)


@router.delete("/work-orders/{work_order_id}")
def delete_work_order(
    work_order_id: int,
    user: SysUser = Depends(require_admin),
    db: Session = Depends(get_db),
):
    wo = _get_work_order_or_404(db, work_order_id)
    has_review_record = (
        db.query(WorkOrderReviewRecord.id)
        .filter(WorkOrderReviewRecord.work_order_id == wo.id)
        .first()
        is not None
    )
    has_review_history = (
        db.query(WorkOrderReviewHistory.id)
        .filter(WorkOrderReviewHistory.work_order_id == wo.id)
        .first()
        is not None
    )
    if has_review_record or has_review_history:
        raise HTTPException(
            status_code=409,
            detail="工单存在审核记录或审核历史，审核流水只追加不可删除，禁止删除该工单",
        )
    upload_root = settings.upload_dir.resolve()
    for attachment in list(wo.attachments):
        target = (settings.upload_dir / attachment.storage_path).resolve()
        if target == upload_root or upload_root in target.parents:
            try:
                if target.exists():
                    target.unlink()
            except OSError:
                pass
    db.delete(wo)
    db.commit()
    return {"ok": True}


@router.post("/work-orders/{work_order_id}/logs")
def add_log(
    work_order_id: int,
    payload: WorkOrderLogCreate,
    user: SysUser = Depends(require_contributor),
    db: Session = Depends(get_db),
):
    wo = _get_work_order_or_404(db, work_order_id)
    row = WorkOrderLog(
        work_order_id=wo.id,
        action=payload.action.strip() or "comment",
        operator_id=user.id,
        operator_name=user.display_name,
        note=payload.note.strip(),
    )
    db.add(row)
    db.commit()
    db.refresh(row)
    return log_dict(row)


@router.post("/work-orders/{work_order_id}/attachments")
async def upload_attachment(
    work_order_id: int,
    file: UploadFile = File(...),
    category: str = Form("交付附件"),
    description: str = Form(""),
    user: SysUser = Depends(require_contributor),
    db: Session = Depends(get_db),
):
    wo = _get_work_order_or_404(db, work_order_id)
    contents = await file.read(settings.max_upload_bytes + 1)
    if len(contents) > settings.max_upload_bytes:
        raise HTTPException(status_code=413, detail=f"附件超过大小限制（{settings.max_upload_bytes} 字节）")
    original_name = Path(file.filename or "attachment.bin").name
    if not original_name or original_name in (".", ".."):
        original_name = "attachment.bin"
    suffix = Path(original_name).suffix[:16]
    stored_name = f"{uuid.uuid4().hex}{suffix}"
    relative_path = f"{wo.id}/{stored_name}"
    target = settings.upload_dir / str(wo.id) / stored_name
    target.parent.mkdir(parents=True, exist_ok=True)
    target.write_bytes(contents)
    row = WorkOrderAttachment(
        work_order_id=wo.id,
        filename=original_name,
        storage_path=relative_path,
        content_type=file.content_type or "application/octet-stream",
        size_bytes=len(contents),
        sha256=hashlib.sha256(contents).hexdigest(),
        category=(category or "交付附件").strip()[:64],
        description=(description or "").strip() or None,
        uploaded_by=user.id,
    )
    db.add(row)
    db.flush()
    add_work_order_log(db, wo.id, user, "attachment_added", note=f"上传附件：{original_name}")
    db.commit()
    db.refresh(row)
    return attachment_dict(row)


@router.get("/work-orders/{work_order_id}/attachments")
def list_attachments(work_order_id: int, user: SysUser = Depends(get_current_user), db: Session = Depends(get_db)):
    wo = _get_work_order_or_404(db, work_order_id)
    return {"items": [attachment_dict(row) for row in wo.attachments]}


@router.get("/attachments/{attachment_id}/download")
def download_attachment(
    attachment_id: int,
    user: SysUser = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    row = db.get(WorkOrderAttachment, attachment_id)
    if not row:
        raise HTTPException(status_code=404, detail="附件不存在")
    target = (settings.upload_dir / row.storage_path).resolve()
    upload_root = settings.upload_dir.resolve()
    if upload_root not in target.parents and target != upload_root:
        raise HTTPException(status_code=400, detail="非法附件路径")
    if not target.exists():
        raise HTTPException(status_code=404, detail="附件文件不存在")
    return FileResponse(path=target, filename=row.filename, media_type=row.content_type or "application/octet-stream")