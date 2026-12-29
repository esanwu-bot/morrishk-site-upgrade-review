"""MCP Server -> xgPmSys REST API 客户端（只读/写入凭据分离）。"""
from __future__ import annotations

import json
from dataclasses import dataclass, field
from typing import Any

import httpx

from .config import McpSettings


class PermissionDenied(PermissionError):
    """MCP 工具或 REST API 权限拒绝。"""


class XgPmApiError(RuntimeError):
    """REST API 返回业务错误。"""


@dataclass
class _Session:
    kind: str
    username: str
    password: str
    token: str | None = None
    roles: list[str] = field(default_factory=list)


class XgPmApiClient:
    def __init__(self, settings: McpSettings):
        self.settings = settings
        # 读写使用独立 httpx 客户端与 Cookie 容器，避免登录 Cookie 覆盖 Bearer 身份
        self._http = {
            "read": httpx.Client(base_url=settings.api_base_url, timeout=settings.http_timeout),
            "write": httpx.Client(base_url=settings.api_base_url, timeout=settings.http_timeout),
        }
        self._sessions = {
            "read": _Session("read", settings.read_username, settings.read_password),
            "write": _Session("write", settings.write_username, settings.write_password),
        }

    def close(self) -> None:
        for client in self._http.values():
            client.close()

    @staticmethod
    def _detail(resp: httpx.Response) -> str:
        try:
            data = resp.json()
            if isinstance(data, dict) and "detail" in data:
                detail = data["detail"]
                text = detail if isinstance(detail, str) else json.dumps(detail, ensure_ascii=False)
                return text[:800]
            return json.dumps(data, ensure_ascii=False)[:800]
        except Exception:
            return (resp.text or "").strip()[:800] or resp.reason_phrase

    def _login(self, kind: str) -> None:
        session = self._sessions[kind]
        label = "只读" if kind == "read" else "写入"
        if kind == "write":
            self._preflight_write()
        if not session.username or not session.password:
            raise PermissionDenied(f"MCP {label}服务账号未配置：请设置用户名与密码环境变量")
        http = self._http[kind]
        resp = http.post(
            "/api/auth/login",
            json={"username": session.username, "password": session.password},
        )
        # 登录响应会下发 HttpOnly Cookie；MCP 统一使用 Bearer Token，显式清空 Cookie
        http.cookies.clear()
        if resp.status_code in (401, 403):
            raise PermissionDenied(f"MCP {label}身份认证失败（HTTP {resp.status_code}）：{self._detail(resp)}")
        if resp.status_code >= 400:
            raise XgPmApiError(f"REST API 登录失败（HTTP {resp.status_code}）：{self._detail(resp)}")
        try:
            data = resp.json()
            token = data["access_token"]
            roles = list(data.get("user", {}).get("roles") or [])
        except Exception as exc:
            raise XgPmApiError(f"REST API 登录响应格式异常：{exc}") from exc
        session.token = token
        session.roles = roles
        if kind == "write" and not ({"mcp_writer", "admin"} & set(roles)):
            session.token = None
            raise PermissionDenied(f"MCP 写入账号缺少 mcp_writer 权限（当前角色：{roles}）")

    def _preflight_write(self) -> None:
        if not self.settings.enable_write:
            raise PermissionDenied("MCP 写入工具未授权：XGPMS_MCP_ENABLE_WRITE 未启用")
        if not self.settings.write_username or not self.settings.write_password:
            raise PermissionDenied("MCP 写入服务账号未配置：请设置 XGPMS_MCP_WRITE_USERNAME / XGPMS_MCP_WRITE_PASSWORD")
        if self.settings.write_username == self.settings.read_username:
            raise PermissionDenied("MCP 读写凭据未分离：写入账号不能与只读账号相同")

    def request(
        self,
        kind: str,
        method: str,
        path: str,
        *,
        params: dict[str, Any] | None = None,
        json_body: dict[str, Any] | None = None,
        tool: str | None = None,
    ) -> Any:
        if kind not in ("read", "write"):
            raise ValueError(f"未知 credentials kind: {kind}")
        if kind == "write":
            self._preflight_write()
        http = self._http[kind]
        session = self._sessions[kind]
        if not session.token:
            self._login(kind)

        def do_request() -> httpx.Response:
            headers = {
                "Authorization": f"Bearer {session.token}",
                "X-MCP-Client-Id": self.settings.client_id,
            }
            if tool:
                headers["X-MCP-Tool"] = tool
            return http.request(method, path, params=params, json=json_body, headers=headers)

        resp = do_request()
        if resp.status_code == 401:
            session.token = None
            self._login(kind)
            resp = do_request()
        if resp.status_code == 403:
            raise PermissionDenied(f"REST API 拒绝访问（HTTP 403）：{self._detail(resp)}")
        if resp.status_code >= 400:
            raise XgPmApiError(f"REST API 返回错误（HTTP {resp.status_code}）：{self._detail(resp)}")
        if not resp.content:
            return None
        try:
            return resp.json()
        except Exception as exc:
            raise XgPmApiError(f"REST API 响应不是合法 JSON：{exc}") from exc