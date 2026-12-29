from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session

from ..constants import PROJECT_STATUSES
from ..database import get_db
from ..deps import get_current_user, require_manager
from ..models import Project, ProjectMember, SysUser
from ..schemas import ProjectCreate, ProjectMemberCreate, ProjectMemberUpdate, ProjectUpdate
from ..services import module_dict, project_member_dict, project_summary, validate_choice

router = APIRouter(prefix="/api", tags=["projects"])


@router.get("/projects")
def list_projects(user: SysUser = Depends(get_current_user), db: Session = Depends(get_db)):
    rows = db.query(Project).order_by(Project.id).all()
    return {"items": [project_summary(db, row) for row in rows], "total": len(rows)}


@router.post("/projects")
def create_project(payload: ProjectCreate, user: SysUser = Depends(require_manager), db: Session = Depends(get_db)):
    code = payload.code.strip().upper()
    if not code:
        raise HTTPException(status_code=400, detail="项目编号不能为空")
    if not payload.name or not payload.name.strip():
        raise HTTPException(status_code=400, detail="项目名称不能为空")
    if db.query(Project).filter(Project.code == code).first():
        raise HTTPException(status_code=409, detail=f"项目编号已存在：{code}")
    validate_choice(payload.status, PROJECT_STATUSES, "项目状态")
    if payload.owner_id and not db.get(SysUser, payload.owner_id):
        raise HTTPException(status_code=400, detail="项目负责人不存在")
    project = Project(
        code=code,
        name=payload.name.strip(),
        description=payload.description,
        owner_id=payload.owner_id,
        status=payload.status,
        start_date=payload.start_date,
        end_date=payload.end_date,
        progress=0,
    )
    db.add(project)
    db.flush()
    if payload.owner_id:
        existing = (
            db.query(ProjectMember)
            .filter(ProjectMember.project_id == project.id, ProjectMember.user_id == payload.owner_id)
            .first()
        )
        if not existing:
            db.add(ProjectMember(project_id=project.id, user_id=payload.owner_id, project_role="项目负责人"))
    db.commit()
    db.refresh(project)
    return project_summary(db, project, include_modules=True)


@router.get("/projects/{project_id}")
def get_project(project_id: int, user: SysUser = Depends(get_current_user), db: Session = Depends(get_db)):
    project = db.get(Project, project_id)
    if not project:
        raise HTTPException(status_code=404, detail="项目不存在")
    data = project_summary(db, project, include_modules=True)
    members = db.query(ProjectMember).filter(ProjectMember.project_id == project_id).order_by(ProjectMember.id).all()
    data["members"] = [project_member_dict(row) for row in members]
    return data


@router.patch("/projects/{project_id}")
def update_project(
    project_id: int,
    payload: ProjectUpdate,
    user: SysUser = Depends(require_manager),
    db: Session = Depends(get_db),
):
    project = db.get(Project, project_id)
    if not project:
        raise HTTPException(status_code=404, detail="项目不存在")
    data = payload.model_dump(exclude_unset=True)
    if "status" in data and data["status"] is not None:
        validate_choice(data["status"], PROJECT_STATUSES, "项目状态")
    if "owner_id" in data and data["owner_id"] and not db.get(SysUser, data["owner_id"]):
        raise HTTPException(status_code=400, detail="项目负责人不存在")
    for key, value in data.items():
        setattr(project, key, value)
    db.commit()
    db.refresh(project)
    return project_summary(db, project, include_modules=True)


@router.post("/projects/{project_id}/members")
def add_project_member(
    project_id: int,
    payload: ProjectMemberCreate,
    user: SysUser = Depends(require_manager),
    db: Session = Depends(get_db),
):
    project = db.get(Project, project_id)
    if not project:
        raise HTTPException(status_code=404, detail="项目不存在")
    member_user = db.get(SysUser, payload.user_id)
    if not member_user:
        raise HTTPException(status_code=400, detail="用户不存在")
    existing = (
        db.query(ProjectMember)
        .filter(ProjectMember.project_id == project_id, ProjectMember.user_id == payload.user_id)
        .first()
    )
    if existing:
        existing.project_role = payload.project_role
    else:
        existing = ProjectMember(project_id=project_id, user_id=payload.user_id, project_role=payload.project_role)
        db.add(existing)
    db.commit()
    db.refresh(existing)
    return project_member_dict(existing)


@router.patch("/project-members/{member_id}")
def update_project_member(
    member_id: int,
    payload: ProjectMemberUpdate,
    user: SysUser = Depends(require_manager),
    db: Session = Depends(get_db),
):
    member = db.get(ProjectMember, member_id)
    if not member:
        raise HTTPException(status_code=404, detail="项目成员不存在")
    member.project_role = payload.project_role
    db.commit()
    return project_member_dict(member)


@router.delete("/project-members/{member_id}")
def delete_project_member(
    member_id: int,
    user: SysUser = Depends(require_manager),
    db: Session = Depends(get_db),
):
    member = db.get(ProjectMember, member_id)
    if not member:
        raise HTTPException(status_code=404, detail="项目成员不存在")
    db.delete(member)
    db.commit()
    return {"ok": True}