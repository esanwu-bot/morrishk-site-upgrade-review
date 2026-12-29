from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy import or_
from sqlalchemy.orm import Session

from ..constants import FUNCTION_STATUSES, PRIORITIES
from ..database import get_db
from ..deps import get_current_user, require_manager
from ..models import FunctionPoint, Project, ProjectModule, SysUser, WorkOrderFunction
from ..schemas import FunctionPointCreate, FunctionPointUpdate
from ..services import (
    function_dict,
    get_function_linked_counts,
    recalculate_project_progress,
    validate_choice,
)

router = APIRouter(prefix="/api", tags=["function-points"])


def _get_function_or_404(db: Session, function_id: int) -> FunctionPoint:
    row = db.get(FunctionPoint, function_id)
    if not row:
        raise HTTPException(status_code=404, detail="功能点不存在")
    return row


@router.get("/function-points")
def list_function_points(
    project_id: int | None = None,
    module_id: int | None = None,
    status: str | None = None,
    priority: str | None = None,
    in_contract: str | None = None,
    keyword: str | None = None,
    limit: int = 500,
    offset: int = 0,
    user: SysUser = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    query = db.query(FunctionPoint)
    if project_id is not None:
        query = query.filter(FunctionPoint.project_id == project_id)
    if module_id is not None:
        query = query.filter(FunctionPoint.module_id == module_id)
    if status:
        query = query.filter(FunctionPoint.status == status)
    if priority:
        query = query.filter(FunctionPoint.priority == priority)
    if in_contract in ("true", "false", "unknown"):
        if in_contract == "true":
            query = query.filter(FunctionPoint.in_contract.is_(True))
        elif in_contract == "false":
            query = query.filter(FunctionPoint.in_contract.is_(False))
        else:
            query = query.filter(FunctionPoint.in_contract.is_(None))
    if keyword:
        kw = f"%{keyword.strip()}%"
        query = query.filter(
            or_(
                FunctionPoint.function_code.like(kw),
                FunctionPoint.name.like(kw),
                FunctionPoint.description.like(kw),
                FunctionPoint.acceptance_criteria.like(kw),
                FunctionPoint.source_status.like(kw),
            )
        )
    total = query.count()
    limit = max(1, min(int(limit), 1000))
    offset = max(0, int(offset))
    rows = (
        query.order_by(FunctionPoint.project_id, FunctionPoint.module_id, FunctionPoint.sort_order, FunctionPoint.id)
        .offset(offset)
        .limit(limit)
        .all()
    )
    counts = get_function_linked_counts(db, [r.id for r in rows])
    return {
        "items": [function_dict(db, row, linked_count=counts.get(row.id, 0)) for row in rows],
        "total": total,
        "limit": limit,
        "offset": offset,
    }


@router.get("/function-points/{function_id}")
def get_function_point(function_id: int, user: SysUser = Depends(get_current_user), db: Session = Depends(get_db)):
    row = _get_function_or_404(db, function_id)
    return function_dict(db, row, include_work_orders=True)


@router.post("/function-points")
def create_function_point(
    payload: FunctionPointCreate,
    user: SysUser = Depends(require_manager),
    db: Session = Depends(get_db),
):
    project = db.get(Project, payload.project_id)
    if not project:
        raise HTTPException(status_code=404, detail="项目不存在")
    module = db.get(ProjectModule, payload.module_id)
    if not module or module.project_id != project.id:
        raise HTTPException(status_code=400, detail="模块不存在或不属于该项目")
    validate_choice(payload.status, FUNCTION_STATUSES, "功能点状态")
    validate_choice(payload.priority, PRIORITIES, "优先级")
    code = payload.function_code.strip()
    if not code:
        raise HTTPException(status_code=400, detail="功能编号不能为空")
    if not payload.name or not payload.name.strip():
        raise HTTPException(status_code=400, detail="功能名称不能为空")
    if db.query(FunctionPoint).filter(FunctionPoint.project_id == project.id, FunctionPoint.function_code == code).first():
        raise HTTPException(status_code=409, detail=f"功能编号已存在：{code}")
    row = FunctionPoint(
        project_id=project.id,
        module_id=module.id,
        function_code=code,
        name=payload.name.strip(),
        description=payload.description,
        priority=payload.priority,
        status=payload.status,
        in_contract=payload.in_contract,
        acceptance_criteria=payload.acceptance_criteria,
        current_version=payload.current_version,
        remarks=payload.remarks,
        owner_confirmed=payload.owner_confirmed,
    )
    db.add(row)
    db.flush()
    recalculate_project_progress(db, project.id)
    db.commit()
    db.refresh(row)
    return function_dict(db, row, include_work_orders=True)


@router.patch("/function-points/{function_id}")
def update_function_point(
    function_id: int,
    payload: FunctionPointUpdate,
    user: SysUser = Depends(require_manager),
    db: Session = Depends(get_db),
):
    row = _get_function_or_404(db, function_id)
    old_project_id = row.project_id
    data = payload.model_dump(exclude_unset=True)
    if "project_id" in data and data["project_id"] is not None:
        project = db.get(Project, data["project_id"])
        if not project:
            raise HTTPException(status_code=404, detail="项目不存在")
    else:
        data.pop("project_id", None)
    if "module_id" in data and data["module_id"] is not None:
        module = db.get(ProjectModule, data["module_id"])
        target_project_id = data.get("project_id", row.project_id)
        if not module or module.project_id != target_project_id:
            raise HTTPException(status_code=400, detail="模块不存在或不属于该项目")
    if "status" in data and data["status"] is not None:
        validate_choice(data["status"], FUNCTION_STATUSES, "功能点状态")
    if "priority" in data and data["priority"] is not None:
        validate_choice(data["priority"], PRIORITIES, "优先级")
    if "name" in data:
        if not data["name"] or not str(data["name"]).strip():
            raise HTTPException(status_code=400, detail="功能名称不能为空")
        data["name"] = str(data["name"]).strip()
    for key, value in data.items():
        setattr(row, key, value)
    db.flush()
    recalculate_project_progress(db, old_project_id)
    if row.project_id != old_project_id:
        recalculate_project_progress(db, row.project_id)
    db.commit()
    db.refresh(row)
    return function_dict(db, row, include_work_orders=True)


@router.delete("/function-points/{function_id}")
def delete_function_point(function_id: int, user: SysUser = Depends(require_manager), db: Session = Depends(get_db)):
    row = _get_function_or_404(db, function_id)
    linked = db.query(WorkOrderFunction).filter(WorkOrderFunction.function_point_id == function_id).count()
    if linked:
        raise HTTPException(status_code=409, detail="该功能点已关联工单，不能删除")
    project_id = row.project_id
    db.delete(row)
    db.flush()
    recalculate_project_progress(db, project_id)
    db.commit()
    return {"ok": True}