from typing import Optional

from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session

from ..database import get_db
from ..deps import get_current_user, require_contributor, require_reviewer
from ..models import SysUser
from ..schemas import OwnerReviewCreate, OwnerReviewDecisionCreate, OwnerReviewSubmit
from ..services import (
    create_owner_review_decision,
    create_owner_review_result,
    submit_owner_review_delivery,
    work_order_detail,
)

router = APIRouter(prefix="/api", tags=["owner-review"])


@router.post("/work-orders/{work_order_id}/owner-review/submit")
def submit_owner_review_delivery_api(
    work_order_id: int,
    payload: Optional[OwnerReviewSubmit] = None,
    user: SysUser = Depends(require_contributor),
    db: Session = Depends(get_db),
):
    wo = submit_owner_review_delivery(db, work_order_id, user, payload)
    return work_order_detail(db, wo, user)


@router.post("/work-orders/{work_order_id}/owner-review/reviews")
def create_owner_review_result_api(
    work_order_id: int,
    payload: OwnerReviewCreate,
    user: SysUser = Depends(require_reviewer),
    db: Session = Depends(get_db),
):
    wo = create_owner_review_result(db, work_order_id, user, payload)
    return work_order_detail(db, wo, user)


@router.post("/work-orders/{work_order_id}/owner-review/decisions")
def create_owner_review_decision_api(
    work_order_id: int,
    payload: OwnerReviewDecisionCreate,
    user: SysUser = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    wo = create_owner_review_decision(db, work_order_id, user, payload)
    return work_order_detail(db, wo, user)