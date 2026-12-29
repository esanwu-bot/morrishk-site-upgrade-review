from datetime import datetime

from fastapi import APIRouter, Depends, HTTPException, Response
from sqlalchemy.orm import Session

from ..config import settings
from ..database import get_db
from ..deps import get_current_user
from ..models import SysUser
from ..schemas import LoginRequest
from ..security import create_access_token, verify_password
from ..services import user_dict

router = APIRouter(prefix="/api/auth", tags=["auth"])


@router.post("/login")
def login(payload: LoginRequest, response: Response, db: Session = Depends(get_db)):
    user = db.query(SysUser).filter(SysUser.username == payload.username.strip()).first()
    if not user or int(user.status) != 1 or not verify_password(payload.password, user.password_hash):
        raise HTTPException(status_code=401, detail="用户名或密码错误，或账号已禁用")
    user.last_login_at = datetime.now()
    db.commit()
    token = create_access_token(user.id)
    response.set_cookie(
        key=settings.cookie_name,
        value=token,
        max_age=settings.token_expire_minutes * 60,
        httponly=True,
        samesite="lax",
        path="/",
    )
    return {"access_token": token, "token_type": "bearer", "user": user_dict(db, user)}


@router.post("/logout")
def logout(response: Response):
    response.delete_cookie(settings.cookie_name, path="/")
    return {"ok": True}


@router.get("/me")
def me(user: SysUser = Depends(get_current_user), db: Session = Depends(get_db)):
    return {"user": user_dict(db, user)}