from fastapi import APIRouter, Depends
from sqlalchemy import func, text
from sqlalchemy.orm import Session

from ..constants import (
    FUNCTION_STATUSES,
    MODULE_STATUSES,
    OWNER_ACCEPTANCE_LABELS,
    OWNER_ACCEPTANCE_STATUSES,
    PRIORITIES,
    PROJECT_STATUSES,
    ROLE_DEFINITIONS,
    ROLE_PERMISSIONS,
    WORK_ORDER_STATUSES,
    WORK_ORDER_TYPES,
)
from ..database import get_db
from ..deps import get_current_user, get_user_role_codes
from ..models import FunctionPoint, Project, ProjectModule, SysUser, WorkOrder
from ..services import module_dict, project_summary, work_order_summary

router = APIRouter(prefix="/api", tags=["meta"])


@router.get("/health")
def health(db: Session = Depends(get_db)):
    version = db.execute(text("SELECT VERSION()")).scalar()
    return {"status": "ok", "app": "xgPmSys", "database": "ok", "mysql_version": version}


@router.get("/meta/options")
def meta_options(user: SysUser = Depends(get_current_user), db: Session = Depends(get_db)):
    roles = get_user_role_codes(db, user.id)
    return {
        "function_statuses": FUNCTION_STATUSES,
        "priorities": PRIORITIES,
        "project_statuses": PROJECT_STATUSES,
        "module_statuses": MODULE_STATUSES,
        "work_order_types": WORK_ORDER_TYPES,
        "work_order_statuses": WORK_ORDER_STATUSES,
        "owner_acceptance_statuses": OWNER_ACCEPTANCE_STATUSES,
        "owner_acceptance_labels": OWNER_ACCEPTANCE_LABELS,
        "role_definitions": ROLE_DEFINITIONS,
        "role_permissions": ROLE_PERMISSIONS,
        "current_roles": roles,
    }


@router.get("/dashboard")
def dashboard(user: SysUser = Depends(get_current_user), db: Session = Depends(get_db)):
    project_count = db.query(func.count(Project.id)).scalar() or 0
    module_count = db.query(func.count(ProjectModule.id)).scalar() or 0
    function_count = db.query(func.count(FunctionPoint.id)).scalar() or 0
    work_order_count = db.query(func.count(WorkOrder.id)).scalar() or 0

    function_status_rows = (
        db.query(FunctionPoint.status, func.count(FunctionPoint.id)).group_by(FunctionPoint.status).all()
    )
    work_order_status_rows = (
        db.query(WorkOrder.status, func.count(WorkOrder.id)).group_by(WorkOrder.status).all()
    )
    owner_rows = (
        db.query(WorkOrder.owner_acceptance_status, func.count(WorkOrder.id))
        .group_by(WorkOrder.owner_acceptance_status)
        .all()
    )
    projects = db.query(Project).order_by(Project.id).all()
    modules = db.query(ProjectModule).order_by(ProjectModule.project_id, ProjectModule.sort_order, ProjectModule.id).all()
    recent = db.query(WorkOrder).order_by(WorkOrder.updated_at.desc(), WorkOrder.id.desc()).limit(8).all()
    return {
        "stats": {
            "project_count": int(project_count),
            "module_count": int(module_count),
            "function_count": int(function_count),
            "work_order_count": int(work_order_count),
            "function_status_counts": {status: int(count) for status, count in function_status_rows},
            "work_order_status_counts": {status: int(count) for status, count in work_order_status_rows},
            "owner_acceptance_counts": {
                status: int(count) for status, count in owner_rows
            },
        },
        "owner_acceptance_labels": OWNER_ACCEPTANCE_LABELS,
        "projects": [project_summary(db, row) for row in projects],
        "modules": [module_dict(db, row) for row in modules],
        "recent_work_orders": [work_order_summary(row) for row in recent],
    }