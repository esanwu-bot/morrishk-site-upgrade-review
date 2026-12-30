from typing import Optional

from fastapi import Depends, HTTPException, Request, status
from fastapi.security import HTTPAuthorizationCredentials, HTTPBearer
from sqlalchemy.orm import Session

from .config import settings
from .database import get_db
from .models import SysRole, SysUser, SysUserRole
from .security import decode_access_token

bearer_scheme = HTTPBearer(auto_error=False)


def get_user_role_codes(db: Session, user_id: int) -> list[str]:
    rows = (
        db.query(SysRole.code)
        .join(SysUserRole, SysUserRole.role_id == SysRole.id)
        .filter(SysUserRole.user_id == user_id)
        .all()
    )
    return [r[0] for r in rows]


def get_current_user(
    request: Request,
    credentials: Optional[HTTPAuthorizationCredentials] = Depends(bearer_scheme),
    db: Session = Depends(get_db),
) -> SysUser:
    token = request.cookies.get(settings.cookie_name)
    if not token and credentials and credentials.scheme.lower() == "bearer":
        token = credentials.credentials
    if not token:
        raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail="未登录或登录已过期")
    user_id = decode_access_token(token)
    if not user_id:
        raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail="未登录或登录已过期")
    user = db.get(SysUser, user_id)
    if not user or int(user.status) != 1:
        raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail="账号不存在或已禁用")
    return user


def require_roles(*allowed_roles: str):
    def dependency(user: SysUser = Depends(get_current_user), db: Session = Depends(get_db)) -> SysUser:
        roles = set(get_user_role_codes(db, user.id))
        if "admin" in roles or roles.intersection(allowed_roles):
            return user
        raise HTTPException(status_code=status.HTTP_403_FORBIDDEN, detail="当前账号无权限执行该操作")

    return dependency


def require_reviewer(user: SysUser = Depends(get_current_user), db: Session = Depends(get_db)) -> SysUser:
    """仅明确拥有 reviewer 角色的账号可登记审核结果；admin 不自动放行。

    MCP 服务账号（mcp_reader / mcp_writer）即使同时被分配 reviewer 角色也禁止审核。
    """
    roles = set(get_user_role_codes(db, user.id))
    if roles.intersection({"mcp_reader", "mcp_writer"}):
        raise HTTPException(status_code=status.HTTP_403_FORBIDDEN, detail="MCP 服务账号不能登记审核结果")
    if "reviewer" not in roles:
        raise HTTPException(status_code=status.HTTP_403_FORBIDDEN, detail="仅已授权的 Reviewer 账号可登记审核结果")
    return user


require_manager = require_roles("manager")
require_contributor = require_roles("manager", "developer")
require_admin = require_roles("admin")