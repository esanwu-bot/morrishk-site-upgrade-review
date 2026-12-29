from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session

from ..database import get_db
from ..deps import get_current_user, require_admin
from ..models import SysRole, SysUser, SysUserRole
from ..schemas import UserCreate, UserUpdate
from ..security import hash_password
from ..services import role_list, user_dict

router = APIRouter(prefix="/api", tags=["users"])


def _assign_roles(db: Session, user_id: int, role_codes: list[str]):
    codes = list(dict.fromkeys([code.strip() for code in role_codes if code.strip()]))
    if not codes:
        raise HTTPException(status_code=400, detail="至少需要选择一个角色")
    roles = db.query(SysRole).filter(SysRole.code.in_(codes)).all()
    found_codes = {role.code for role in roles}
    missing = [code for code in codes if code not in found_codes]
    if missing:
        raise HTTPException(status_code=400, detail=f"角色不存在：{', '.join(missing)}")
    db.query(SysUserRole).filter(SysUserRole.user_id == user_id).delete(synchronize_session=False)
    for role in roles:
        db.add(SysUserRole(user_id=user_id, role_id=role.id))


@router.get("/users")
def list_users(user: SysUser = Depends(get_current_user), db: Session = Depends(get_db)):
    rows = db.query(SysUser).order_by(SysUser.id).all()
    return {"items": [user_dict(db, row) for row in rows], "total": len(rows)}


@router.get("/roles")
def list_roles(user: SysUser = Depends(get_current_user), db: Session = Depends(get_db)):
    return {"items": role_list(db)}


@router.post("/users")
def create_user(payload: UserCreate, user: SysUser = Depends(require_admin), db: Session = Depends(get_db)):
    username = payload.username.strip()
    if db.query(SysUser).filter(SysUser.username == username).first():
        raise HTTPException(status_code=409, detail=f"用户名已存在：{username}")
    row = SysUser(
        username=username,
        password_hash=hash_password(payload.password),
        display_name=payload.display_name.strip(),
        email=payload.email,
        phone=payload.phone,
        status=1,
    )
    db.add(row)
    db.flush()
    _assign_roles(db, row.id, payload.role_codes)
    db.commit()
    db.refresh(row)
    return user_dict(db, row)


@router.patch("/users/{user_id}")
def update_user(
    user_id: int,
    payload: UserUpdate,
    user: SysUser = Depends(require_admin),
    db: Session = Depends(get_db),
):
    row = db.get(SysUser, user_id)
    if not row:
        raise HTTPException(status_code=404, detail="用户不存在")
    data = payload.model_dump(exclude_unset=True)
    if "password" in data and data["password"]:
        row.password_hash = hash_password(data["password"])
    for key in ("display_name", "email", "phone", "status"):
        if key in data:
            setattr(row, key, data[key])
    if "role_codes" in data and data["role_codes"] is not None:
        _assign_roles(db, row.id, data["role_codes"])
    db.commit()
    db.refresh(row)
    return user_dict(db, row)