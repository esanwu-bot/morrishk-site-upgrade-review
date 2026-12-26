"""FastAPI application factory for Ds Bit Admin (WO-DSB-ADMIN-03).

Mirrors the repository's existing `icpdf.api.app` factory style:
dependencies are injected; defaults fail closed and never touch real DB or network.
"""

from __future__ import annotations

import uuid
from pathlib import Path
from typing import Any, Callable

from fastapi import Depends, FastAPI, Header, Request
from pydantic import BaseModel, ConfigDict
from fastapi.exceptions import RequestValidationError
from fastapi.responses import FileResponse, JSONResponse
from fastapi.staticfiles import StaticFiles
from starlette.exceptions import HTTPException as StarletteHTTPException

from . import APP_DISPLAY_NAME, __version__
from .audit import AuditSink, InMemoryAuditSink
from .auth import AuthContext, Principal, get_principal
from .business_api import (
    FORBIDDEN_FILTER_KEYS,
    InMemoryVerifiedCache,
    ProductReadAdapter,
    ProductReadTransport,
    PublishEffectPort,
    UpstreamNotFoundError,
    validate_public_search_params,
)
from .config import AdminSettings
from .enums import AuditEventCode, IdentityState, LifecycleStage, RelationRole, RoleId
from .errors import AdminError, ForbiddenError, ValidationRejectedError
from .models import (
    ConfigUpdateRequest,
    DocumentLinkRequest,
    DocumentRegisterRequest,
    DocumentVersionCreateRequest,
    DocumentVersionStateRequest,
    IdentityConflictFlagRequest,
    IdentityReviewRequest,
    IdentitySupplementRequest,
    LifecycleActionRequest,
    LocalLoginRequest,
    OidcCallbackRequest,
    ProductCreateRequest,
    ProductUpdateRequest,
    TaskResolveRequest,
    UserActiveRequest,
    UserCreateRequest,
    UserRoleUpdateRequest,
)
from .permissions import public_permission_matrix
from .service import AdminService
from .store import AdminStore, InMemoryAdminStore

STATIC_DIR = Path(__file__).resolve().parent / "static"


class UnlinkBody(BaseModel):
    model_config = ConfigDict(extra="forbid")
    document_id: str
    relation_role: RelationRole
    reason: str | None = None


class AdjudicateModel(BaseModel):
    model_config = ConfigDict(extra="forbid")
    decision: str
    reason: str | None = None
    confirm: bool = False


class SimulateOidcCodeBody(BaseModel):
    model_config = ConfigDict(extra="forbid")
    username: str
    state: str


class _UnconfiguredTransport:
    """Default transport when no upstream is configured: fail closed."""

    def fetch_by_document_id(self, document_id: str) -> Any:
        raise RuntimeError("no product.read transport configured")


def seed_local_test_users(store: AdminStore) -> None:
    from .models import AdminUser

    seeds = [
        ("admin_sys", "系统管理员（测试）", [RoleId.R1]),
        ("prod_mgr", "产品管理员（测试）", [RoleId.R2]),
        ("prod_rev", "产品审核员（测试）", [RoleId.R3]),
        ("pub_mgr", "发布管理员（测试）", [RoleId.R4]),
        ("viewer", "只读人员（测试）", [RoleId.R5]),
    ]
    for username, display, roles in seeds:
        if store.get_user_by_username(username) is None:
            store.create_user(AdminUser(user_id=f"SEED-{username.upper()}", username=username, display_name=display, roles=roles))


def create_admin_app(
    settings: AdminSettings | None = None,
    *,
    store: AdminStore | None = None,
    audit_sink: AuditSink | None = None,
    normalizer=None,
    product_read_transport: ProductReadTransport | None = None,
    cache=None,
    cache_ttl_seconds: float = 0.0,
    projection: PublishEffectPort | None = None,
    clock: Callable[[], float] | None = None,
) -> FastAPI:
    settings = settings or AdminSettings()
    store = store or InMemoryAdminStore()
    audit_sink = audit_sink or InMemoryAuditSink()
    seed_local_test_users(store)

    auth_ctx_kwargs: dict[str, Any] = {}
    if clock is not None:
        auth_ctx_kwargs["clock"] = clock
    auth = AuthContext(settings, store, audit_sink, **auth_ctx_kwargs)

    svc_kwargs: dict[str, Any] = {}
    if normalizer is not None:
        svc_kwargs["normalizer"] = normalizer
    if projection is not None:
        svc_kwargs["public_projection"] = projection
    service = AdminService(settings, store, audit_sink, auth.sessions, **svc_kwargs)
    adapter = ProductReadAdapter(
        product_read_transport or _UnconfiguredTransport(),
        cache=cache or InMemoryVerifiedCache(),
        cache_ttl_seconds=cache_ttl_seconds,
    )

    app = FastAPI(title=APP_DISPLAY_NAME, version=__version__, docs_url="/api/docs", openapi_url="/api/openapi.json")
    app.state.settings = settings
    app.state.store = store
    app.state.audit = audit_sink
    app.state.auth = auth
    app.state.service = service
    app.state.product_read_adapter = adapter

    # ---------------- Middleware & error handlers ----------------

    @app.middleware("http")
    async def request_id_middleware(request: Request, call_next):
        request.state.request_id = "REQ-" + uuid.uuid4().hex[:16].upper()
        response = await call_next(request)
        response.headers["X-Request-Id"] = request.state.request_id
        response.headers["X-Content-Type-Options"] = "nosniff"
        response.headers["X-Frame-Options"] = "DENY"
        response.headers["Referrer-Policy"] = "no-referrer"
        return response

    @app.exception_handler(AdminError)
    async def admin_error_handler(request: Request, exc: AdminError):
        req_id = getattr(request.state, "request_id", "unknown")
        headers = {"WWW-Authenticate": "Bearer"} if exc.status_code == 401 else None
        return JSONResponse(status_code=exc.status_code, content=exc.to_envelope(req_id), headers=headers)

    @app.exception_handler(RequestValidationError)
    async def validation_error_handler(request: Request, exc: RequestValidationError):
        req_id = getattr(request.state, "request_id", "unknown")
        # Strip raw 'input' values to prevent echoing sensitive strings into error details.
        safe_details = [
            {k: v for k, v in err.items() if k in ("type", "loc", "msg")}
            for err in exc.errors()
        ]
        e = ValidationRejectedError("请求参数校验失败", details=safe_details)
        return JSONResponse(status_code=422, content=e.to_envelope(req_id))

    @app.exception_handler(StarletteHTTPException)
    async def http_exception_handler(request: Request, exc: StarletteHTTPException):
        req_id = getattr(request.state, "request_id", "unknown")
        code = "NOT_FOUND" if exc.status_code == 404 else f"HTTP_{exc.status_code}"
        msg = "接口或页面不存在" if exc.status_code == 404 else str(exc.detail)
        err = AdminError(exc.status_code, code, msg)
        return JSONResponse(status_code=exc.status_code, content=err.to_envelope(req_id))

    @app.exception_handler(Exception)
    async def unhandled_exception_handler(request: Request, exc: Exception):
        req_id = getattr(request.state, "request_id", "unknown")
        # Never leak tracebacks, paths or internal details; category=system signals unconfirmed state.
        err = AdminError(500, "INTERNAL_ERROR", "系统异常，操作结果状态未确认，请到发布对账查看", category="system")
        return JSONResponse(status_code=500, content=err.to_envelope(req_id))

    def idem_header(ik: str | None = Header(default=None, alias="Idempotency-Key", max_length=128)) -> str | None:
        return ik

    # ---------------- Health / Meta / Auth ----------------

    @app.get("/api/health")
    async def health():
        return {"status": "ok", "environment": "local-synthetic", "service": "dsbit-admin-local"}

    @app.get("/api/meta")
    async def meta():
        return service.meta()

    @app.get("/api/auth/local/test-users")
    async def local_test_users():
        if not settings.local_test_auth_enabled:
            raise ForbiddenError("本地测试身份列表未启用")
        return {
            "notice": "仅本地测试身份（OIDC 边界 + 受控模拟，无真实凭据、无密码存储）",
            "users": [
                {"username": u.username, "display_name": u.display_name, "roles": [r.value for r in u.roles], "active": u.active}
                for u in store.list_users() if u.username in ("admin_sys", "prod_mgr", "prod_rev", "pub_mgr", "viewer")
            ],
        }

    @app.post("/api/auth/local-login")
    async def local_login(body: LocalLoginRequest, request: Request):
        if not settings.local_test_auth_enabled:
            raise ForbiddenError("本地测试身份认证未启用")
        return auth.login_local_test(body.username, body.test_password, request.state.request_id)

    @app.get("/api/auth/oidc/login-url")
    async def oidc_login_url():
        import secrets

        state = secrets.token_urlsafe(16)
        return {
            "state": state,
            "login_url": auth.oidc.build_login_url(state),
            "issuer": settings.oidc.issuer,
            "client_id": settings.oidc.client_id,
            "scopes": list(settings.oidc.scopes),
            "mode": "local_simulated_oidc",
        }

    @app.post("/api/auth/local/simulate-oidc-code")
    async def simulate_oidc_code(body: SimulateOidcCodeBody):
        if not settings.local_test_auth_enabled:
            raise ForbiddenError("本地测试身份未启用")
        if len(body.state) < 8:
            raise ValidationRejectedError("state 参数非法")
        user = store.get_user_by_username(body.username)
        if user is None or not user.active:
            raise ValidationRejectedError("测试用户不存在或已停用")
        code = auth.oidc.issue_code(user, body.state)
        return {"code": code, "state": body.state}

    @app.post("/api/auth/oidc/callback")
    async def oidc_callback(body: OidcCallbackRequest, request: Request):
        return auth.login_oidc_code(body.code, body.state, request.state.request_id)

    @app.get("/api/auth/me")
    async def me(principal: Principal = Depends(get_principal)):
        perms = [k for k, roles in sorted(public_permission_matrix().items()) if any(r in roles for r in principal.roles)]
        return {
            "user_id": principal.user_id,
            "username": principal.username,
            "display_name": principal.display_name,
            "roles": [r.value for r in principal.roles],
            "permissions": perms,
            "session_id": principal.session_id,
        }

    @app.post("/api/auth/logout")
    async def logout(principal: Principal = Depends(get_principal)):
        auth.sessions.revoke_session(principal.session_id, "logout")
        audit_sink.append(
            AuditEventCode.LOGIN, actor_id=principal.user_id, actor_name=principal.display_name,
            object_type="admin_session", object_id=principal.session_id, outcome="LOGOUT",
            request_id=principal.request_id, source_ip=None,
        )
        return {"logged_out": True}

    @app.get("/api/auth/sessions")
    async def my_sessions(principal: Principal = Depends(get_principal)):
        return {"items": auth.sessions.list_user_sessions(principal.user_id)}

    # ---------------- Users & Config (R1) ----------------

    @app.get("/api/users")
    async def list_users(p: Principal = Depends(get_principal)):
        return {"items": service.list_users(p)}

    @app.post("/api/users", status_code=201)
    async def create_user(body: UserCreateRequest, p: Principal = Depends(get_principal)):
        return service.create_user(p, body.username, body.display_name, body.roles, body.reason)

    @app.put("/api/users/{user_id}/roles")
    async def update_roles(user_id: str, body: UserRoleUpdateRequest, p: Principal = Depends(get_principal)):
        return service.update_user_roles(p, user_id, body.roles, body.reason)

    @app.post("/api/users/{user_id}/active")
    async def set_active(user_id: str, body: UserActiveRequest, p: Principal = Depends(get_principal)):
        return service.set_user_active(p, user_id, body.active, body.reason)

    @app.post("/api/config")
    async def update_config(body: ConfigUpdateRequest, p: Principal = Depends(get_principal)):
        return service.update_config(p, body.require_valid_doc_for_review, body.reason)

    # ---------------- Dashboard & Products ----------------

    @app.get("/api/dashboard")
    async def dashboard(p: Principal = Depends(get_principal)):
        return service.dashboard(p)

    @app.get("/api/products")
    async def list_products(
        request: Request,
        mpn: str | None = None,
        brand: str | None = None,
        stage: LifecycleStage | None = None,
        page: int = 1,
        page_size: int = 20,
        p: Principal = Depends(get_principal),
    ):
        # Explicitly reject category/price/stock/package/facet filter parameters
        qparams = request.query_params
        for key in qparams.keys():
            if key.lower() in FORBIDDEN_FILTER_KEYS:
                raise AdminError(400, "UNSUPPORTED_FILTER", f"首期不提供分类/价格/库存/包装/分面筛选：{key}")
        if len(qparams.getlist("brand")) > 1 or len(qparams.getlist("mpn")) > 1:
            raise ValidationRejectedError("Brand 与 MPN 查询条件仅支持单值")
        return service.list_products(p, mpn=mpn, brand=brand, stage=stage, page=page, page_size=page_size)

    @app.post("/api/products", status_code=201)
    async def create_product(body: ProductCreateRequest, p: Principal = Depends(get_principal), ik: str | None = Depends(idem_header)):
        return service.create_product(
            p, body.mpn_raw, body.brand_raw, body.product_label, body.description,
            body.allow_similar_duplicate, ik,
        )

    @app.get("/api/products/{product_id}")
    async def get_product(product_id: str, p: Principal = Depends(get_principal)):
        return service.product_detail(p, product_id)

    @app.patch("/api/products/{product_id}")
    async def update_product(product_id: str, body: ProductUpdateRequest, p: Principal = Depends(get_principal)):
        return service.update_product(p, product_id, body.product_label, body.description, body.expected_version)

    @app.post("/api/products/{product_id}/actions/{action}")
    async def lifecycle_action(
        product_id: str, action: str, body: LifecycleActionRequest | None = None,
        p: Principal = Depends(get_principal), ik: str | None = Depends(idem_header),
    ):
        b = body or LifecycleActionRequest()
        return service.execute_action(
            p, product_id, action, b.reason,
            b.confirm, b.confirm_impact,
            b.withdrawal_kind, b.expected_version, ik,
        )

    # ---------------- Identity (W4) ----------------

    @app.get("/api/identities")
    async def list_identities(state: IdentityState | None = None, p: Principal = Depends(get_principal)):
        return service.list_identities(p, state=state)

    @app.post("/api/products/{product_id}/identity/submit")
    async def submit_identity(product_id: str, p: Principal = Depends(get_principal), ik: str | None = Depends(idem_header)):
        return service.submit_identity(p, product_id, ik)

    @app.post("/api/identities/{identity_id}/supplement-brand")
    async def supplement_brand(identity_id: str, body: IdentitySupplementRequest, p: Principal = Depends(get_principal)):
        return service.supplement_brand(p, identity_id, body.brand_raw, body.reason)

    @app.post("/api/identities/{identity_id}/confirm")
    async def confirm_identity(identity_id: str, body: IdentityReviewRequest, p: Principal = Depends(get_principal), ik: str | None = Depends(idem_header)):
        return service.confirm_identity(p, identity_id, body.reason, body.confirm, ik)

    @app.post("/api/identities/{identity_id}/reject")
    async def reject_identity(identity_id: str, body: IdentityReviewRequest, p: Principal = Depends(get_principal)):
        return service.reject_identity(p, identity_id, body.reason, body.confirm)

    @app.post("/api/identities/{identity_id}/flag-conflict")
    async def flag_conflict(identity_id: str, body: IdentityConflictFlagRequest, p: Principal = Depends(get_principal)):
        return service.flag_identity_conflict(p, identity_id, body.reason)


    @app.post("/api/identities/{identity_id}/adjudicate")
    async def adjudicate_identity(identity_id: str, body: AdjudicateModel, p: Principal = Depends(get_principal), ik: str | None = Depends(idem_header)):
        return service.adjudicate_identity(p, identity_id, body.decision, body.reason, body.confirm, ik)

    # ---------------- Documents (W5) ----------------

    @app.get("/api/documents")
    async def list_documents(p: Principal = Depends(get_principal)):
        return service.list_documents(p)

    @app.post("/api/documents", status_code=201)
    async def register_document(body: DocumentRegisterRequest, p: Principal = Depends(get_principal)):
        return service.register_document(
            p, body.document_id, body.title, body.source_type, body.document_version,
            body.file_sha256, body.note, body.make_valid,
        )

    @app.post("/api/documents/{document_id}/versions", status_code=201)
    async def add_version(document_id: str, body: DocumentVersionCreateRequest, p: Principal = Depends(get_principal)):
        return service.add_document_version(
            p, document_id, body.document_version, body.file_sha256, body.note, body.make_valid, body.supersede_previous,
        )

    @app.post("/api/documents/{document_id}/versions/{version_id}/state")
    async def version_state(document_id: str, version_id: str, body: DocumentVersionStateRequest, p: Principal = Depends(get_principal)):
        return service.change_document_version_state(p, document_id, version_id, body.target_state, body.reason)

    @app.post("/api/products/{product_id}/links", status_code=201)
    async def link_document(product_id: str, body: DocumentLinkRequest, p: Principal = Depends(get_principal), ik: str | None = Depends(idem_header)):
        return service.link_document(p, product_id, body.document_id, body.relation_role, body.reason, ik)

    @app.post("/api/products/{product_id}/unlink")
    async def unlink_document(product_id: str, body: UnlinkBody, p: Principal = Depends(get_principal)):
        return service.unlink_document(p, product_id, body.relation_role, body.document_id, body.reason)

    # ---------------- Reconciliation / Audit / Business API boundary ----------------

    @app.get("/api/reconciliation")
    async def reconciliation(status: str | None = None, p: Principal = Depends(get_principal)):
        return service.list_tasks(p, status=status)

    @app.post("/api/reconciliation/{task_id}/resolve")
    async def resolve_task(task_id: str, body: TaskResolveRequest, p: Principal = Depends(get_principal), ik: str | None = Depends(idem_header)):
        return service.resolve_task(p, task_id, body.resolution, body.reason, body.confirm, ik)

    @app.get("/api/audit")
    async def query_audit(
        event_code: AuditEventCode | None = None,
        object_type: str | None = None,
        object_id: str | None = None,
        limit: int = 50,
        offset: int = 0,
        p: Principal = Depends(get_principal),
    ):
        return service.query_audit(p, event_code, object_type, object_id, limit, offset)

    @app.get("/api/business-api/product-read/{document_id}")
    async def inspect_product_read(document_id: str, use_cache: bool = True, p: Principal = Depends(get_principal)):
        # W8 adapter inspection (local coordination boundary, not an external public API).
        res = adapter.get_by_document_id(document_id, allow_cache=use_cache)
        return {
            "data": res.data.model_dump(mode="json"),
            "from_cache": res.from_cache,
            "degraded": res.degraded,
            "note": "product.read 冻结 v4 契约适配（仅书面确认接口结构；不代表真实上游已联通）",
        }

    @app.get("/api/business-api/search-preview")
    async def search_preview(request: Request, p: Principal = Depends(get_principal)):
        validated = validate_public_search_params(request.query_params)
        rows = service.projection.search_public(validated.mpn, validated.brand)[: validated.limit]
        # Strip internal gate marker from public-facing item shape
        clean_items = [{k: v for k, v in r.items() if k != "public_gate"} for r in rows]
        return {
            "upstream_query_mapping": {
                "mpn": validated.mpn,
                "brand": validated.brand,
                "limit": validated.limit,
                "cursor": validated.cursor,
            },
            "local_public_projection_items": clean_items,
            "public_read_guard": "L6_AND_LAST_PUBLICATION_SYNCED_AND_TRIPLE_GATE",
            "local_only_notice": "本地投影预览；候选 v1 搜索契约未冻结，不代表真实 Business API 已联通",
        }

    # ---------------- Static SPA (same origin, no external assets) ----------------

    app.mount("/static", StaticFiles(directory=str(STATIC_DIR)), name="static")

    @app.get("/", include_in_schema=False)
    async def index():
        return FileResponse(str(STATIC_DIR / "index.html"))

    return app
