from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session

from ..constants import MODULE_STATUSES
from ..database import get_db
from ..deps import get_current_user, require_manager
from ..models import FunctionPoint, Project, ProjectModule, SysUser
from ..schemas import ModuleCreate, ModuleUpdate
from ..services import module_dict, validate_choice

router = APIRouter(prefix="/api", tags=["modules"])


@router.get("/projects/{project_id}/modules")
def list_modules(project_id: int, user: SysUser = Depends(get_current_user), db: Session = Depends(get_db)):
    project = db.get(Project, project_id)
    if not project:
        raise HTTPException(status_code=404, detail="项目不存在")
    rows = (
        db.query(ProjectModule)
        .filter(ProjectModule.project_id == project_id)
        .order_by(ProjectModule.sort_order, ProjectModule.id)
        .all()
    )
    return {"items": [module_dict(db, row) for row in rows], "total": len(rows)}


@router.post("/projects/{project_id}/modules")
def create_module(
    project_id: int,
    payload: ModuleCreate,
    user: SysUser = Depends(require_manager),
    db: Session = Depends(get_db),
):
    project = db.get(Project, project_id)
    if not project:
        raise HTTPException(status_code=404, detail="项目不存在")
    code = payload.code.strip().upper()
    if not code:
        raise HTTPException(status_code=400, detail="模块编号不能为空")
    if not payload.name or not payload.name.strip():
        raise HTTPException(status_code=400, detail="模块名称不能为空")
    if db.query(ProjectModule).filter(ProjectModule.project_id == project_id, ProjectModule.code == code).first():
        raise HTTPException(status_code=409, detail=f"模块编号已存在：{code}")
    validate_choice(payload.status, MODULE_STATUSES, "模块状态")
    module = ProjectModule(
        project_id=project_id,
        code=code,
        name=payload.name.strip(),
        description=payload.description,
        sort_order=payload.sort_order,
        status=payload.status,
    )
    db.add(module)
    db.commit()
    db.refresh(module)
    return module_dict(db, module)


@router.patch("/modules/{module_id}")
def update_module(
    module_id: int,
    payload: ModuleUpdate,
    user: SysUser = Depends(require_manager),
    db: Session = Depends(get_db),
):
    module = db.get(ProjectModule, module_id)
    if not module:
        raise HTTPException(status_code=404, detail="模块不存在")
    data = payload.model_dump(exclude_unset=True)
    if "status" in data and data["status"] is not None:
        validate_choice(data["status"], MODULE_STATUSES, "模块状态")
    for key, value in data.items():
        setattr(module, key, value)
    db.commit()
    db.refresh(module)
    return module_dict(db, module)


@router.delete("/modules/{module_id}")
def delete_module(module_id: int, user: SysUser = Depends(require_manager), db: Session = Depends(get_db)):
    module = db.get(ProjectModule, module_id)
    if not module:
        raise HTTPException(status_code=404, detail="模块不存在")
    function_count = db.query(FunctionPoint).filter(FunctionPoint.module_id == module_id).count()
    if function_count > 0:
        raise HTTPException(status_code=409, detail="模块下仍有功能点，不能删除")
    db.delete(module)
    db.commit()
    return {"ok": True}