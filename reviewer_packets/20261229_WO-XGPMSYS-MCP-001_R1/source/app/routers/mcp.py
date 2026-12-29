from fastapi import APIRouter, Depends, Request
from sqlalchemy.orm import Session

from ..database import get_db
from ..deps import require_roles
from ..mcp_sync import ensure_mcp_sync_enabled, import_sync, plan_sync, public_plan
from ..models import SysUser
from ..schemas import McpSyncRequest

router = APIRouter(prefix="/api/mcp", tags=["mcp"])

require_mcp_preview = require_roles("mcp_reader", "mcp_writer", "manager")
require_mcp_import = require_roles("mcp_writer")


@router.post("/sync/preview")
def preview_sync(
    payload: McpSyncRequest,
    user: SysUser = Depends(require_mcp_preview),
    db: Session = Depends(get_db),
):
    """只读预览同步结果，不写入业务数据、同步批次或证据明细。"""
    plan = plan_sync(db, payload)
    return public_plan(plan)


@router.post("/sync/import")
def import_sync_endpoint(
    payload: McpSyncRequest,
    request: Request,
    user: SysUser = Depends(require_mcp_import),
    db: Session = Depends(get_db),
):
    """幂等导入同步数据；仅 admin / mcp_writer 可调用，且后端 mcp_sync_enabled 必须开启；冲突时完整回滚。"""
    ensure_mcp_sync_enabled(db)
    client_id = (request.headers.get("X-MCP-Client-Id") or "").strip()[:128] or None
    return import_sync(db, payload, user=user, client_id=client_id)