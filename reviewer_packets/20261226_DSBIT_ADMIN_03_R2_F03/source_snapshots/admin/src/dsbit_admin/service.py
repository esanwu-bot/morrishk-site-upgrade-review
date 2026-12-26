"""Domain service implementing W3-W8 business rules on top of storage & audit interfaces."""

from __future__ import annotations

from dataclasses import dataclass
import threading
import uuid
from typing import Any

from .audit import AuditSink
from .auth import Principal, SessionManager
from .business_api import LocalPublicProjection, PublishEffectPort, passes_triple_gate
from .config import AdminSettings
from .enums import (
    AuditEventCode,
    DocumentVersionState,
    IdentityState,
    LifecycleStage,
    RelationRole,
    RoleId,
    STAGE_LABELS,
    TaskStatus,
    WithdrawalKind,
)
from .errors import ConflictError, ForbiddenError, NotFoundError, ValidationRejectedError
from .models import (
    AdminUser,
    DocumentRecord,
    DocumentVersion,
    IntegrationTask,
    Product,
    ProductDocumentLink,
    ProductIdentity,
    PublicationRecord,
    ReviewRecord,
    StateTransition,
    utc_now,
)
from .normalizer import MpnNormalizer
from .permissions import (
    P_IDENTITY_ADJUDICATE,
    P_IDENTITY_CONFIRM,
    P_IDENTITY_READ,
    P_PRODUCT_ARCHIVE,
    P_PUBLISH_ACT,
    P_REVIEW_ACT,
    ensure_permission,
    public_permission_matrix,
    roles_have_permission,
    validate_role_assignment,
)
from .store import AdminStore


# Allowed D05 document version transitions
DOC_VERSION_TRANSITIONS: dict[DocumentVersionState, set[DocumentVersionState]] = {
    DocumentVersionState.REGISTERED: {DocumentVersionState.VALID, DocumentVersionState.INVALIDATED},
    DocumentVersionState.VALID: {
        DocumentVersionState.SUPERSEDED,
        DocumentVersionState.INVALIDATED,
        DocumentVersionState.WITHDRAWN,
    },
    DocumentVersionState.SUPERSEDED: {DocumentVersionState.WITHDRAWN},
    DocumentVersionState.WITHDRAWN: {DocumentVersionState.ARCHIVED},
    DocumentVersionState.INVALIDATED: {DocumentVersionState.ARCHIVED},
    DocumentVersionState.ARCHIVED: set(),
}


@dataclass(frozen=True)
class WorkflowSpec:
    action: str
    from_stages: frozenset[LifecycleStage]
    to_stage: LifecycleStage
    roles: frozenset[RoleId]
    reason_required: bool
    need_confirm: bool
    audit_event: AuditEventCode


WF_SPECS: dict[str, WorkflowSpec] = {
    "return_to_draft": WorkflowSpec(
        "return_to_draft", frozenset({LifecycleStage.L2}), LifecycleStage.L1,
        frozenset({RoleId.R2, RoleId.R3}), True, False, AuditEventCode.PRODUCT_CHANGE,
    ),
    "submit_review": WorkflowSpec(
        "submit_review", frozenset({LifecycleStage.L3}), LifecycleStage.L4,
        frozenset({RoleId.R2}), False, False, AuditEventCode.REVIEW_CHANGE,
    ),
    "reconfirm_identity": WorkflowSpec(
        "reconfirm_identity", frozenset({LifecycleStage.L3}), LifecycleStage.L2,
        frozenset({RoleId.R3}), True, False, AuditEventCode.IDENTITY_CHANGE,
    ),
    "review_approve": WorkflowSpec(
        "review_approve", frozenset({LifecycleStage.L4}), LifecycleStage.L5,
        frozenset({RoleId.R3}), False, False, AuditEventCode.REVIEW_CHANGE,
    ),
    "review_reject": WorkflowSpec(
        "review_reject", frozenset({LifecycleStage.L4}), LifecycleStage.L3,
        frozenset({RoleId.R3}), True, True, AuditEventCode.REVIEW_CHANGE,
    ),
    "publish": WorkflowSpec(
        "publish", frozenset({LifecycleStage.L5}), LifecycleStage.L6,
        frozenset({RoleId.R4}), True, True, AuditEventCode.PUBLISH_CHANGE,
    ),
    "pause": WorkflowSpec(
        "pause", frozenset({LifecycleStage.L6}), LifecycleStage.L7,
        frozenset({RoleId.R4}), True, True, AuditEventCode.PUBLISH_CHANGE,
    ),
    "revoke": WorkflowSpec(
        "revoke", frozenset({LifecycleStage.L6, LifecycleStage.L7}), LifecycleStage.L8,
        frozenset({RoleId.R4}), True, True, AuditEventCode.PUBLISH_CHANGE,
    ),
    "request_change_review": WorkflowSpec(
        "request_change_review", frozenset({LifecycleStage.L6}), LifecycleStage.L4,
        frozenset({RoleId.R2, RoleId.R3}), True, True, AuditEventCode.PUBLISH_CHANGE,
    ),
    "resume_publish": WorkflowSpec(
        "resume_publish", frozenset({LifecycleStage.L7}), LifecycleStage.L6,
        frozenset({RoleId.R4}), True, True, AuditEventCode.PUBLISH_CHANGE,
    ),
    "apply_restore_review": WorkflowSpec(
        "apply_restore_review", frozenset({LifecycleStage.L8}), LifecycleStage.L4,
        frozenset({RoleId.R2, RoleId.R4}), True, True, AuditEventCode.PUBLISH_CHANGE,
    ),
    "archive": WorkflowSpec(
        "archive", frozenset({LifecycleStage.L1, LifecycleStage.L2, LifecycleStage.L5, LifecycleStage.L7, LifecycleStage.L8}),
        LifecycleStage.L9, frozenset({RoleId.R1, RoleId.R2}), True, True, AuditEventCode.PRODUCT_CHANGE,
    ),
}


class AdminService:
    def __init__(
        self,
        settings: AdminSettings,
        store: AdminStore,
        audit: AuditSink,
        sessions: SessionManager,
        *,
        normalizer: MpnNormalizer | None = None,
        public_projection: PublishEffectPort | None = None,
    ) -> None:
        self.settings = settings
        self.store = store
        self.audit = audit
        self.sessions = sessions
        from .normalizer import LocalStubMpnNormalizer

        self.normalizer: MpnNormalizer = normalizer or LocalStubMpnNormalizer()
        self.projection: PublishEffectPort = public_projection or LocalPublicProjection()
        # F-03: bind live public read-path guard so residual projection items from failed
        # removals (L4/L7/L8 or MISMATCH) are never served by public search/detail reads.
        self.projection.set_read_guard(self._is_publicly_readable)
        self._idem_lock = threading.RLock()

    # ------------------------------------------------------------------
    # Helpers
    # ------------------------------------------------------------------

    @staticmethod
    def _uid(prefix: str) -> str:
        return f"{prefix}-{uuid.uuid4().hex[:12].upper()}"

    @staticmethod
    def _source_ip(principal: Principal, settings: AdminSettings) -> str | None:
        return principal.client_ip if settings.record_source_ip else None

    def _audit(
        self,
        principal: Principal,
        code: AuditEventCode,
        object_type: str,
        object_id: str,
        outcome: str,
        *,
        reason: str | None = None,
        before: dict[str, Any] | None = None,
        after: dict[str, Any] | None = None,
    ) -> None:
        self.audit.append(
            code,
            actor_id=principal.user_id,
            actor_name=principal.display_name,
            object_type=object_type,
            object_id=object_id,
            outcome=outcome,
            request_id=principal.request_id or self._uid("REQ"),
            reason=reason,
            before_values=before,
            after_values=after,
            source_ip=self._source_ip(principal, self.settings),
        )

    def _get_product_or_404(self, product_id: str) -> Product:
        p = self.store.get_product(product_id)
        if p is None:
            raise NotFoundError("产品不存在")
        return p

    def _current_identity(self, product: Product) -> ProductIdentity:
        if not product.current_identity_id:
            raise ConflictError("IDENTITY_MISSING", "产品当前身份记录缺失")
        ident = self.store.get_identity(product.current_identity_id)
        if ident is None:
            raise NotFoundError("身份记录不存在")
        return ident

    def _product_snapshot(self, p: Product) -> dict[str, Any]:
        return {
            "product_label": p.product_label,
            "description": p.description,
            "lifecycle_stage": p.lifecycle_stage.value,
            "withdrawal_kind": p.withdrawal_kind.value if p.withdrawal_kind else None,
        }

    def _touch(self, p: Product) -> None:
        p.row_version += 1
        p.updated_at = utc_now()

    def _can_read_identity(self, principal: Principal) -> bool:
        """D06 M03: identity data requires `identity.read` separately from product read."""
        return roles_have_permission(list(principal.roles), P_IDENTITY_READ)

    def _has_valid_doc(self, product_id: str) -> bool:
        """F-04: completeness checks the document's current version (current_version_id), not arbitrary old versions."""
        for link in self.store.list_links(product_id=product_id):
            doc = self.store.get_document(link.document_id)
            if doc is None or not doc.current_version_id:
                continue
            cur = next((v for v in doc.versions if v.version_id == doc.current_version_id), None)
            if cur is not None and cur.version_state == DocumentVersionState.VALID:
                return True
        return False

    def _check_review_materials(self, product: Product) -> None:
        if self.settings.require_valid_doc_for_review and not self._has_valid_doc(product.product_id):
            raise ConflictError(
                "REQUIRED_DOCUMENT_MISSING",
                "本地完整性规则：须至少关联一份当前版本（current_version_id 指向版本）为 VALID 的文档（正式资料清单待上游确认）",
            )

    def _record_transition(self, p: Product, before_stage: LifecycleStage, action: str, principal: Principal, reason: str | None) -> StateTransition:
        t = StateTransition(
            transition_id=self._uid("TR"),
            product_id=p.product_id,
            from_stage=before_stage,
            to_stage=p.lifecycle_stage,
            action=action,
            actor_id=principal.user_id,
            reason=reason,
            correlation_id=principal.request_id or self._uid("REQ"),
        )
        return self.store.append_transition(t)

    def _run_idempotent(self, principal: Principal, operation: str, idem_key: str | None, fn):
        if not idem_key:
            return fn()
        if len(idem_key) > 128 or any(ord(c) < 33 or ord(c) > 126 for c in idem_key):
            raise ValidationRejectedError("Idempotency-Key 仅允许 1..128 个可打印 ASCII 字符")
        scoped = f"{principal.user_id}:{operation}:{idem_key}"
        with self._idem_lock:
            existing = self.store.get_idempotent(scoped)
            if existing is not None:
                out = dict(existing)
                out["idempotent_replay"] = True
                return out
            result = fn()
            if isinstance(result, dict):
                result["idempotent_replay"] = False
            self.store.put_idempotent(scoped, dict(result))
            return dict(result)

    # ------------------------------------------------------------------
    # Meta / Dashboard / Users / Config
    # ------------------------------------------------------------------

    def meta(self) -> dict[str, Any]:
        return {
            "environment_label": self.settings.environment_label,
            "synthetic_data_only": True,
            "wp_a_admission": "BLOCKED (P0 1/15, G-07 not waived)",
            "single_tenant_assumption": True,
            "stages": [{"code": s.value, "label": STAGE_LABELS[s]} for s in LifecycleStage],
            "identity_states_internal": [s.value for s in IdentityState],
            "roles": [{"code": r.value, "label": lbl} for r, lbl in [
                (RoleId.R1, "系统管理员"), (RoleId.R2, "产品管理员"), (RoleId.R3, "产品审核员"),
                (RoleId.R4, "发布管理员"), (RoleId.R5, "只读人员")]],
            "permission_matrix": public_permission_matrix(),
            "normalizer_version": self.normalizer.version,
            "normalizer_is_local_stub": self.normalizer.version.startswith("LOCAL-STUB"),
            "product_business_key_encoding_status": "UNFROZEN_NOT_GENERATED",
            "audit_retention_days": self.settings.audit_retention_days,
            "record_source_ip": self.settings.record_source_ip,
            "excluded_features": ["分类树/分类筛选", "Package/Stock/Price 筛选", "/evidence", "低置信度自动评分"],
        }

    def dashboard(self, principal: Principal) -> dict[str, Any]:
        ensure_permission(list(principal.roles), "dashboard.read")
        products = self.store.list_products()
        return {
            "environment_label": self.settings.environment_label,
            "synthetic_data_only": True,
            "counts": {
                "total_products": len(products),
                "pending_identity_review": (
                    sum(1 for i in self.store.list_identities() if i.identity_state in (IdentityState.PENDING_REVIEW, IdentityState.PENDING_BRAND, IdentityState.PENDING_CONFLICT))
                    if self._can_read_identity(principal) else None
                ),
                "pending_review_L4": sum(1 for p in products if p.lifecycle_stage == LifecycleStage.L4),
                "approved_L5": sum(1 for p in products if p.lifecycle_stage == LifecycleStage.L5),
                "published_L6": sum(1 for p in products if p.lifecycle_stage == LifecycleStage.L6),
                "open_integration_tasks": sum(1 for t in self.store.list_tasks() if t.status in (TaskStatus.FAILED, TaskStatus.PENDING)),
            },
        }

    def create_user(self, principal: Principal, username: str, display_name: str, roles: list[RoleId], reason: str) -> dict[str, Any]:
        ensure_permission(list(principal.roles), "user.manage")
        clean_roles = validate_role_assignment(roles)
        if principal.user_id is None:
            raise ForbiddenError()
        user = AdminUser(
            user_id=self._uid("USR"),
            username=username,
            display_name=display_name,
            roles=clean_roles,
            active=True,
        )
        saved = self.store.create_user(user)
        self._audit(
            principal, AuditEventCode.USER_ROLE_CHANGE, "admin_user", saved.user_id, "SUCCESS",
            reason=reason, before={}, after={"username": saved.username, "roles": [r.value for r in saved.roles], "active": saved.active},
        )
        return saved.model_dump(mode="json")

    def list_users(self, principal: Principal) -> list[dict[str, Any]]:
        ensure_permission(list(principal.roles), "user.manage")
        return [u.model_dump(mode="json") for u in self.store.list_users()]

    def update_user_roles(self, principal: Principal, user_id: str, roles: list[RoleId], reason: str) -> dict[str, Any]:
        ensure_permission(list(principal.roles), "user.manage")
        if user_id == principal.user_id:
            raise ForbiddenError("禁止修改自身角色（防自我提权）")
        target = self.store.get_user(user_id)
        if target is None:
            raise NotFoundError("用户不存在")
        clean_roles = validate_role_assignment(roles)
        before_roles = [r.value for r in target.roles]
        target.roles = clean_roles
        self.store.save_user(target)
        # Revoke active sessions on role change for immediate enforcement
        self.sessions.revoke_all_for_user(user_id, "role_changed")
        self._audit(
            principal, AuditEventCode.USER_ROLE_CHANGE, "admin_user", user_id, "SUCCESS",
            reason=reason, before={"roles": before_roles}, after={"roles": [r.value for r in clean_roles]},
        )
        return target.model_dump(mode="json")

    def set_user_active(self, principal: Principal, user_id: str, active: bool, reason: str) -> dict[str, Any]:
        ensure_permission(list(principal.roles), "user.manage")
        if user_id == principal.user_id:
            raise ForbiddenError("禁止停用自己的当前账号")
        target = self.store.get_user(user_id)
        if target is None:
            raise NotFoundError("用户不存在")
        before_active = target.active
        target.active = active
        self.store.save_user(target)
        if not active:
            self.sessions.revoke_all_for_user(user_id, "account_disabled")
        self._audit(
            principal, AuditEventCode.USER_ROLE_CHANGE, "admin_user", user_id, "SUCCESS",
            reason=reason, before={"active": before_active}, after={"active": active},
        )
        return target.model_dump(mode="json")

    def update_config(self, principal: Principal, require_valid_doc: bool | None, reason: str) -> dict[str, Any]:
        ensure_permission(list(principal.roles), "config.manage")
        before = {"require_valid_doc_for_review": self.settings.require_valid_doc_for_review}
        if require_valid_doc is not None:
            self.settings.require_valid_doc_for_review = require_valid_doc
        after = {"require_valid_doc_for_review": self.settings.require_valid_doc_for_review}
        self._audit(
            principal, AuditEventCode.CONFIG_CHANGE, "admin_config", "local_policy", "SUCCESS",
            reason=reason, before=before, after=after,
        )
        return after

    # ------------------------------------------------------------------
    # W3 Product Master
    # ------------------------------------------------------------------

    def create_product(
        self,
        principal: Principal,
        mpn_raw: str,
        brand_raw: str | None,
        product_label: str,
        description: str | None,
        allow_similar_duplicate: bool,
        idem_key: str | None = None,
    ) -> dict[str, Any]:
        ensure_permission(list(principal.roles), "product.write")

        def _op() -> dict[str, Any]:
            # Duplicate hint: non-archived products with same normalized-ish raw MPN
            norm_raw = mpn_raw.strip().upper()
            similar = []
            for other in self.store.list_products():
                if other.lifecycle_stage == LifecycleStage.L9:
                    continue
                ident = self.store.get_identity(other.current_identity_id) if other.current_identity_id else None
                if ident and ident.mpn_raw.strip().upper() == norm_raw:
                    similar.append({"product_id": other.product_id, "product_label": other.product_label, "stage": other.lifecycle_stage.value})
            if similar and not allow_similar_duplicate:
                raise ConflictError(
                    "SIMILAR_PRODUCT_EXISTS",
                    "发现相同原始 MPN 的未归档产品，请核对是否重复（如确认是独立 Brand/记录请勾选确认重复）",
                    details={"similar_products": similar},
                )
            now = utc_now()
            product = Product(
                product_id=self._uid("PRD"),
                lifecycle_stage=LifecycleStage.L1,
                product_label=product_label,
                description=description,
                scope=self.settings.scope_placeholder,
                created_by=principal.user_id,
                created_at=now,
                updated_at=now,
            )
            identity = ProductIdentity(
                identity_id=self._uid("IDN"),
                product_id=product.product_id,
                mpn_raw=mpn_raw,  # verbatim raw value
                brand_raw=brand_raw,
                identity_state=IdentityState.RAW,
                created_at=now,
                updated_at=now,
            )
            product.current_identity_id = identity.identity_id
            sp, si = self.store.insert_product(product, identity)
            # Draft creation itself starts in L1 (no transition row needed until first state move)
            self._audit(
                principal, AuditEventCode.PRODUCT_CHANGE, "product", sp.product_id, "SUCCESS",
                reason="create_product_draft",
                before={},
                after={**self._product_snapshot(sp), "mpn_raw": si.mpn_raw, "brand_raw": si.brand_raw},
            )
            return {**self.product_detail(principal, sp.product_id, _audit_read=False), "similar_products": similar, "idempotent_replay": False}

        return self._run_idempotent(principal, "product.create", idem_key, _op)

    def list_products(
        self,
        principal: Principal,
        mpn: str | None = None,
        brand: str | None = None,
        stage: LifecycleStage | None = None,
        page: int = 1,
        page_size: int = 20,
    ) -> dict[str, Any]:
        ensure_permission(list(principal.roles), "product.read_admin")
        can_id = self._can_read_identity(principal)
        # F-01: without identity.read, MPN/Brand filter probing is forbidden too (prevents identity oracle).
        if not can_id and ((mpn is not None and mpn != "") or (brand is not None and brand != "")):
            raise ForbiddenError()
        if page < 1 or page_size < 1 or page_size > self.settings.max_page_size:
            raise ValidationRejectedError(f"分页参数非法（page>=1, 1<=page_size<={self.settings.max_page_size}）")
        rows = self.store.list_products()
        filtered = []
        for p in rows:
            if stage is not None and p.lifecycle_stage != stage:
                continue
            ident = self.store.get_identity(p.current_identity_id) if p.current_identity_id else None
            if mpn is not None and mpn != "":
                # Exact MPN match only (internal admin view exact query, no fuzzy/wildcard)
                if ident is None or ident.mpn_raw.strip().upper() != mpn.strip().upper():
                    continue
            if brand is not None and brand != "":
                if ident is None or (ident.brand_raw or "").strip() != brand.strip():
                    continue
            filtered.append((p, ident))
        total = len(filtered)
        chunk = filtered[(page - 1) * page_size : page * page_size]
        items = []
        for p, ident in chunk:
            row = {
                "product_id": p.product_id,
                "product_label": p.product_label,
                "lifecycle_stage": p.lifecycle_stage.value,
                "lifecycle_label": STAGE_LABELS[p.lifecycle_stage],
                "row_version": p.row_version,
                "last_publication_sync": p.last_publication_sync,
                "updated_at": p.updated_at.isoformat(),
            }
            if can_id:
                row.update({
                    "mpn_raw": ident.mpn_raw if ident else None,
                    "mpn_norm": ident.mpn_norm if ident else None,
                    "brand_raw": ident.brand_raw if ident else None,
                    "brand_norm": ident.brand_norm if ident else None,
                    "identity_state": ident.identity_state.value if ident else None,
                })
            items.append(row)
        return {
            "total": total,
            "page": page,
            "page_size": page_size,
            "items": items,
            "empty": total == 0,
            "identity_fields_included": can_id,
        }

    def product_detail(self, principal: Principal, product_id: str, *, _audit_read: bool = False) -> dict[str, Any]:
        ensure_permission(list(principal.roles), "product.read_admin")
        can_id = self._can_read_identity(principal)
        p = self._get_product_or_404(product_id)
        ident = self._current_identity(p)
        links = []
        for l in self.store.list_links(product_id=p.product_id):
            doc = self.store.get_document(l.document_id)
            links.append({**l.model_dump(mode="json"), "document": doc.model_dump(mode="json") if doc else None})

        if can_id:
            identity_payload = ident.model_dump(mode="json")
            transitions = self.store.list_transitions(p.product_id)
            transitions_payload = [t.model_dump(mode="json") for t in transitions]
            redacted_count = 0
            visibility = self.public_visibility_summary(p, ident)
        else:
            # F-01: R4 / callers without identity.read get NO identity object or identity internals.
            identity_payload = None
            raw_transitions = self.store.list_transitions(p.product_id)
            filtered_t = [t for t in raw_transitions if t.action not in ("submit_identity", "identity_confirmed")]
            redacted_count = len(raw_transitions) - len(filtered_t)
            transitions_payload = [t.model_dump(mode="json") for t in filtered_t]
            vis_full = self.public_visibility_summary(p, ident)
            visibility = {
                "internal_stage_is_L6": vis_full["internal_stage_is_L6"],
                "last_publication_sync": vis_full["last_publication_sync"],
                "present_in_local_public_projection": vis_full["present_in_local_public_projection"],
                "publicly_readable": vis_full["publicly_readable"],
                "note": vis_full["note"],
            }
        return {
            "product": p.model_dump(mode="json"),
            "identity": identity_payload,
            "identity_redacted": not can_id,
            "links": links,
            "transitions": transitions_payload,
            "transitions_redacted_count": redacted_count,
            "reviews": [r.model_dump(mode="json") for r in self.store.list_reviews(p.product_id)],
            "publications": [pub.model_dump(mode="json") for pub in self.store.list_publications(p.product_id)],
            "available_actions": self.available_actions_for(p, principal),
            "public_visibility": visibility,
        }

    def available_actions_for(self, p: Product, principal: Principal) -> list[str]:
        roles = set(principal.roles)
        out = []
        for name, spec in WF_SPECS.items():
            if p.lifecycle_stage in spec.from_stages and roles & spec.roles:
                if name == "archive":
                    if (RoleId.R1 in roles and p.lifecycle_stage in (LifecycleStage.L1, LifecycleStage.L8)) or (
                        RoleId.R2 in roles and p.lifecycle_stage in (LifecycleStage.L1, LifecycleStage.L2, LifecycleStage.L5, LifecycleStage.L7, LifecycleStage.L8)
                    ):
                        out.append(name)
                else:
                    out.append(name)
        return out

    def update_product(
        self,
        principal: Principal,
        product_id: str,
        product_label: str | None,
        description: str | None,
        expected_version: int | None,
    ) -> dict[str, Any]:
        ensure_permission(list(principal.roles), "product.write")
        p = self._get_product_or_404(product_id)
        if p.lifecycle_stage not in (LifecycleStage.L1, LifecycleStage.L3):
            raise ConflictError("PRODUCT_NOT_EDITABLE", "仅草稿（L1）或待资料完善（L3）可直接编辑基础字段；已发布内容须先发起变更重审")
        if expected_version is not None and p.row_version != expected_version:
            raise ConflictError("STALE_VERSION", "记录版本已变化，请刷新后重试", details={"current_version": p.row_version})
        before = self._product_snapshot(p)
        if product_label is not None:
            p.product_label = product_label
        if description is not None:
            p.description = description
        self._touch(p)
        self.store.save_product(p)
        self._audit(
            principal, AuditEventCode.PRODUCT_CHANGE, "product", p.product_id, "SUCCESS",
            reason="update_product_base",
            before=before,
            after=self._product_snapshot(p),
        )
        return self.product_detail(principal, product_id)

    # ------------------------------------------------------------------
    # W4 Identity Workflow
    # ------------------------------------------------------------------

    def submit_identity(self, principal: Principal, product_id: str, idem_key: str | None = None) -> dict[str, Any]:
        ensure_permission(list(principal.roles), "identity.submit")

        def _op() -> dict[str, Any]:
            p = self._get_product_or_404(product_id)
            if p.lifecycle_stage != LifecycleStage.L1:
                raise ConflictError("INVALID_STAGE_FOR_SUBMIT", f"仅 L1 草稿可提交身份确认（当前 {p.lifecycle_stage.value}）")
            ident = self._current_identity(p)
            before = ident.model_dump(mode="json")
            norm = self.normalizer.normalize(ident.mpn_raw, ident.brand_raw)
            ident.mpn_norm = norm.mpn_norm
            ident.brand_norm = norm.brand_norm
            ident.normalizer_version = norm.normalizer_version  # bound to version
            ident.conflict_note = None
            if not norm.valid_mpn:
                ident.identity_state = IdentityState.INVALID
            elif not norm.valid_brand:
                ident.identity_state = IdentityState.PENDING_BRAND
            elif self._find_confirmed_tuple_collision(norm.mpn_norm, norm.brand_norm, exclude_identity_id=ident.identity_id):
                ident.identity_state = IdentityState.PENDING_CONFLICT
                ident.conflict_note = "归一结果与既有已确认且有效的身份重合，进入人工冲突裁决（不自动合并）"
            else:
                # Never auto-confirm (OD-DSB-ADMIN-03): goes to internal manual review
                ident.identity_state = IdentityState.PENDING_REVIEW
            ident.updated_at = utc_now()
            ident.confirmed_by = None
            ident.confirmed_at = None
            p.lifecycle_stage = LifecycleStage.L2
            self._touch(p)
            self.store.save_identity(ident)
            self.store.save_product(p)
            self._record_transition(p, LifecycleStage.L1, "submit_identity", principal, None)
            self._audit(
                principal, AuditEventCode.IDENTITY_CHANGE, "product_identity", ident.identity_id, "SUCCESS",
                reason="submit_identity_normalization",
                before={"identity_state": before["identity_state"], "normalizer_version": before["normalizer_version"]},
                after={
                    "identity_state": ident.identity_state.value,
                    "normalizer_version": ident.normalizer_version,
                    "mpn_norm": ident.mpn_norm,
                    "brand_norm": ident.brand_norm,
                    "product_business_key": ident.product_business_key,
                },
            )
            return self.product_detail(principal, product_id)

        return self._run_idempotent(principal, f"identity.submit:{product_id}", idem_key, _op)

    def _find_confirmed_tuple_collision(
        self, mpn_norm: str | None, brand_norm: str | None, exclude_identity_id: str
    ) -> ProductIdentity | None:
        if mpn_norm is None or brand_norm is None:
            return None
        for other in self.store.list_identities():
            if other.identity_id == exclude_identity_id:
                continue
            # OD-DSB-ADMIN-03 item 3: uniqueness applies ONLY to CONFIRMED and active identities
            if other.identity_state == IdentityState.CONFIRMED and other.active and other.mpn_norm == mpn_norm and other.brand_norm == brand_norm:
                return other
        return None

    def list_identities(self, principal: Principal, state: IdentityState | None = None) -> dict[str, Any]:
        ensure_permission(list(principal.roles), P_IDENTITY_READ)
        items = []
        for ident in self.store.list_identities():
            if state is not None and ident.identity_state != state:
                continue
            p = self.store.get_product(ident.product_id)
            items.append({
                **ident.model_dump(mode="json"),
                "product_label": p.product_label if p else None,
                "lifecycle_stage": p.lifecycle_stage.value if p else None,
                # Explicit marker so internal PENDING_REVIEW is never mistaken for an external enum
                "state_scope": "internal_workflow_only" if ident.identity_state == IdentityState.PENDING_REVIEW else "identity_review_model",
            })
        return {"total": len(items), "items": items}

    def supplement_brand(self, principal: Principal, identity_id: str, brand_raw: str, reason: str) -> dict[str, Any]:
        ensure_permission(list(principal.roles), "identity.submit")
        ident = self.store.get_identity(identity_id)
        if ident is None:
            raise NotFoundError("身份记录不存在")
        if ident.identity_state != IdentityState.PENDING_BRAND:
            raise ConflictError("IDENTITY_NOT_PENDING_BRAND", "仅 PENDING_BRAND 状态可直接补充 Brand")
        before = ident.model_dump(mode="json")
        norm = self.normalizer.normalize(ident.mpn_raw, brand_raw)
        ident.brand_raw = brand_raw
        ident.mpn_norm = norm.mpn_norm
        ident.brand_norm = norm.brand_norm
        ident.normalizer_version = norm.normalizer_version
        if not norm.valid_mpn:
            ident.identity_state = IdentityState.INVALID
        elif not norm.valid_brand:
            ident.identity_state = IdentityState.PENDING_BRAND
        else:
            ident.identity_state = IdentityState.PENDING_REVIEW
        ident.change_reason = reason
        ident.updated_at = utc_now()
        self.store.save_identity(ident)
        self._audit(
            principal, AuditEventCode.IDENTITY_CHANGE, "product_identity", ident.identity_id, "SUCCESS",
            reason=reason,
            before={"brand_raw": before["brand_raw"], "identity_state": before["identity_state"]},
            after={"brand_raw": ident.brand_raw, "brand_norm": ident.brand_norm, "identity_state": ident.identity_state.value},
        )
        return self.product_detail(principal, ident.product_id)

    def confirm_identity(
        self, principal: Principal, identity_id: str, reason: str | None, confirm_flag: bool, idem_key: str | None = None
    ) -> dict[str, Any]:
        ensure_permission(list(principal.roles), P_IDENTITY_CONFIRM)

        def _op() -> dict[str, Any]:
            ident = self.store.get_identity(identity_id)
            if ident is None:
                raise NotFoundError("身份记录不存在")
            if ident.identity_state not in (IdentityState.PENDING_REVIEW, IdentityState.PENDING_CONFLICT):
                raise ConflictError("IDENTITY_NOT_CONFIRMABLE", f"当前身份状态 {ident.identity_state.value} 不可确认")
            if not ident.mpn_norm or not ident.brand_norm:
                raise ValidationRejectedError("MPN 与 Brand 规范化结果均非空才能确认身份")
            if not reason or not reason.strip():
                # Manual identity confirmation/adjudication requires explicit basis (D04/D09)
                raise ValidationRejectedError("人工确认身份必须填写依据/原因")
            if not confirm_flag:
                raise ValidationRejectedError("人工确认身份需二次确认（confirm=true）")
            collision = self._find_confirmed_tuple_collision(ident.mpn_norm, ident.brand_norm, exclude_identity_id=ident.identity_id)
            if collision is not None:
                # Never auto-merge; block duplicate CONFIRMED+active identity
                raise ConflictError(
                    "IDENTITY_UNIQUENESS_CONFLICT",
                    "已存在相同 (mpn_norm, brand_norm) 的 CONFIRMED 且 ACTIVE 身份，禁止重复确认或自动合并",
                    details={"conflicting_identity_id": collision.identity_id, "conflicting_product_id": collision.product_id},
                )
            before = ident.model_dump(mode="json")
            ident.identity_state = IdentityState.CONFIRMED
            ident.active = True
            ident.confirmed_by = principal.user_id
            ident.confirmed_at = utc_now()
            ident.change_reason = reason
            ident.conflict_note = None
            ident.product_business_key = None  # encoding UNFROZEN — never fabricate pbk1
            ident.updated_at = utc_now()
            self.store.save_identity(ident)

            p = self._get_product_or_404(ident.product_id)
            prev_stage = p.lifecycle_stage
            if p.lifecycle_stage == LifecycleStage.L2:
                # D03 L2 -> L3 by 产品审核员 身份确认通过
                p.lifecycle_stage = LifecycleStage.L3
                self._touch(p)
                self.store.save_product(p)
                self._record_transition(p, prev_stage, "identity_confirmed", principal, reason)
            self._audit(
                principal, AuditEventCode.IDENTITY_CHANGE, "product_identity", ident.identity_id, "SUCCESS",
                reason=reason,
                before={"identity_state": before["identity_state"], "confirmed_by": before["confirmed_by"]},
                after={"identity_state": "CONFIRMED", "confirmed_by": principal.user_id, "mpn_norm": ident.mpn_norm, "brand_norm": ident.brand_norm},
            )
            return self.product_detail(principal, p.product_id)

        return self._run_idempotent(principal, f"identity.confirm:{identity_id}", idem_key, _op)

    def reject_identity(self, principal: Principal, identity_id: str, reason: str | None, confirm_flag: bool) -> dict[str, Any]:
        ensure_permission(list(principal.roles), P_IDENTITY_CONFIRM)
        if not reason or not reason.strip():
            raise ValidationRejectedError("驳回身份必须填写原因")
        if not confirm_flag:
            raise ValidationRejectedError("驳回身份需二次确认（confirm=true）")
        ident = self.store.get_identity(identity_id)
        if ident is None:
            raise NotFoundError("身份记录不存在")
        if ident.identity_state == IdentityState.CONFIRMED:
            # CONFIRMED identity state change must be deliberate; disallow direct reject from CONFIRMED in local flow
            raise ConflictError("CONFIRMED_IDENTITY_NEEDS_ADJUDICATION", "已 CONFIRMED 身份不可直接驳回，请通过冲突裁决流程处理")
        before_state = ident.identity_state.value
        ident.identity_state = IdentityState.INVALID
        ident.active = False  # non-active identity never participates in uniqueness gate
        ident.confirmed_by = None
        ident.confirmed_at = None
        ident.change_reason = reason
        ident.product_business_key = None
        ident.updated_at = utc_now()
        self.store.save_identity(ident)
        p = self._get_product_or_404(ident.product_id)
        self._audit(
            principal, AuditEventCode.IDENTITY_CHANGE, "product_identity", ident.identity_id, "SUCCESS",
            reason=reason, before={"identity_state": before_state}, after={"identity_state": "INVALID", "active": False},
        )
        return self.product_detail(principal, p.product_id)

    def flag_identity_conflict(self, principal: Principal, identity_id: str, reason: str) -> dict[str, Any]:
        ensure_permission(list(principal.roles), "identity.conflict_flag")
        ident = self.store.get_identity(identity_id)
        if ident is None:
            raise NotFoundError("身份记录不存在")
        if ident.identity_state in (IdentityState.INVALID, IdentityState.PENDING_CONFLICT):
            raise ConflictError("CONFLICT_FLAG_NOT_ALLOWED", "当前身份状态无需重复标记冲突")
        before_state = ident.identity_state.value
        ident.identity_state = IdentityState.PENDING_CONFLICT
        ident.conflict_note = reason
        ident.change_reason = reason
        ident.updated_at = utc_now()
        self.store.save_identity(ident)
        self._audit(
            principal, AuditEventCode.IDENTITY_CHANGE, "product_identity", ident.identity_id, "SUCCESS",
            reason=reason, before={"identity_state": before_state}, after={"identity_state": "PENDING_CONFLICT"},
        )
        return self.product_detail(principal, ident.product_id)

    def adjudicate_identity(
        self,
        principal: Principal,
        identity_id: str,
        decision: str,  # "CONFIRM" or "INVALIDATE"
        reason: str | None,
        confirm_flag: bool,
        idem_key: str | None = None,
    ) -> dict[str, Any]:
        ensure_permission(list(principal.roles), P_IDENTITY_ADJUDICATE)

        def _op() -> dict[str, Any]:
            ident = self.store.get_identity(identity_id)
            if ident is None:
                raise NotFoundError("身份记录不存在")
            if ident.identity_state != IdentityState.PENDING_CONFLICT:
                raise ConflictError("NOT_IN_CONFLICT", "仅 PENDING_CONFLICT 状态可执行冲突裁决")
            if not reason or not reason.strip():
                raise ValidationRejectedError("冲突裁决必须填写裁决原因")
            if not confirm_flag:
                raise ValidationRejectedError("冲突裁决需二次确认（confirm=true）")
            if decision == "CONFIRM":
                return self.confirm_identity(principal, identity_id, reason, confirm_flag=True, idem_key=None)
            if decision == "INVALIDATE":
                before_state = ident.identity_state.value
                ident.identity_state = IdentityState.INVALID
                ident.active = False
                ident.product_business_key = None
                ident.change_reason = reason
                ident.updated_at = utc_now()
                self.store.save_identity(ident)
                self._audit(
                    principal, AuditEventCode.IDENTITY_CHANGE, "product_identity", ident.identity_id, "SUCCESS",
                    reason=reason, before={"identity_state": before_state}, after={"identity_state": "INVALID", "active": False},
                )
                return self.product_detail(principal, ident.product_id)
            raise ValidationRejectedError("decision 仅支持 CONFIRM 或 INVALIDATE")

        return self._run_idempotent(principal, f"identity.adjudicate:{identity_id}", idem_key, _op)

    # ------------------------------------------------------------------
    # W5 Documents & Association (NO /evidence)
    # ------------------------------------------------------------------

    def register_document(
        self, principal: Principal, document_id: str, title: str, source_type: str,
        document_version: str, file_sha256: str, note: str | None, make_valid: bool,
    ) -> dict[str, Any]:
        ensure_permission(list(principal.roles), "doc.manage")
        # Fingerprint duplicate warning across documents
        same_fp = [
            d.document_id for d in self.store.list_documents()
            for v in d.versions if v.file_sha256 == file_sha256
        ]
        vstate = DocumentVersionState.VALID if make_valid else DocumentVersionState.REGISTERED
        ver = DocumentVersion(
            version_id=self._uid("VER"),
            document_version=document_version,
            file_sha256=file_sha256,
            version_state=vstate,
            note=note,
            changed_by=principal.user_id,
        )
        doc = DocumentRecord(
            document_id=document_id,
            title=title,
            source_type=source_type,
            versions=[ver],
            current_version_id=ver.version_id,
            created_by=principal.user_id,
        )
        saved = self.store.insert_document(doc)
        self._audit(
            principal, AuditEventCode.DOCUMENT_CHANGE, "document", document_id, "SUCCESS",
            reason="register_document",
            before={}, after={"title": title, "document_version": document_version, "version_state": vstate.value, "file_sha256": file_sha256},
        )
        return {**saved.model_dump(mode="json"), "duplicate_fingerprint_documents": same_fp}

    def list_documents(self, principal: Principal) -> dict[str, Any]:
        ensure_permission(list(principal.roles), "doc.read")
        docs = [d.model_dump(mode="json") for d in self.store.list_documents()]
        return {"total": len(docs), "items": docs}

    def add_document_version(
        self, principal: Principal, document_id: str, document_version: str, file_sha256: str,
        note: str | None, make_valid: bool, supersede_previous: bool,
    ) -> dict[str, Any]:
        ensure_permission(list(principal.roles), "doc.manage")
        doc = self.store.get_document(document_id)
        if doc is None:
            raise NotFoundError("文档不存在")
        if any(v.document_version == document_version for v in doc.versions):
            raise ConflictError("DUPLICATE_DOCUMENT_VERSION", "相同 document_version 已存在")
        vstate = DocumentVersionState.VALID if make_valid else DocumentVersionState.REGISTERED
        ver = DocumentVersion(
            version_id=self._uid("VER"), document_version=document_version,
            file_sha256=file_sha256, version_state=vstate, note=note, changed_by=principal.user_id,
        )
        if make_valid and supersede_previous:
            for old in doc.versions:
                if old.version_state == DocumentVersionState.VALID:
                    old.version_state = DocumentVersionState.SUPERSEDED
                    old.changed_at = utc_now()
                    old.changed_by = principal.user_id
        doc.versions.append(ver)
        doc.current_version_id = ver.version_id
        doc.updated_at = utc_now()
        self.store.save_document(doc)
        self._audit(
            principal, AuditEventCode.DOCUMENT_CHANGE, "document", document_id, "SUCCESS",
            reason="add_document_version",
            before={}, after={"document_version": document_version, "version_state": vstate.value, "file_sha256": file_sha256},
        )
        if supersede_previous:
            self._reevaluate_products_for_document(document_id, principal)
        return doc.model_dump(mode="json")

    def change_document_version_state(
        self, principal: Principal, document_id: str, version_id: str,
        target_state: DocumentVersionState, reason: str | None,
    ) -> dict[str, Any]:
        ensure_permission(list(principal.roles), "doc.manage" if target_state != DocumentVersionState.WITHDRAWN else "doc.withdraw_mark")
        # D06 M04: 文档失效/撤回标记 R2 U（受限）, R4 A（撤回联动） -> R2 or R4 for WITHDRAWN
        if target_state == DocumentVersionState.WITHDRAWN and not (set(principal.roles) & {RoleId.R2, RoleId.R4}):
            raise ForbiddenError()
        doc = self.store.get_document(document_id)
        if doc is None:
            raise NotFoundError("文档不存在")
        target = next((v for v in doc.versions if v.version_id == version_id), None)
        if target is None:
            raise NotFoundError("文档版本不存在")
        if target_state not in DOC_VERSION_TRANSITIONS[target.version_state]:
            raise ConflictError(
                "INVALID_VERSION_TRANSITION",
                f"文档版本状态不允许从 {target.version_state.value} 转为 {target_state.value}",
            )
        if target_state in (DocumentVersionState.INVALIDATED, DocumentVersionState.WITHDRAWN) and not (reason and reason.strip()):
            raise ValidationRejectedError("标记失效或撤回必须填写原因")
        before_state = target.version_state.value
        target.version_state = target_state
        target.changed_at = utc_now()
        target.changed_by = principal.user_id
        doc.updated_at = utc_now()
        self.store.save_document(doc)
        self._audit(
            principal, AuditEventCode.DOCUMENT_CHANGE, "document", document_id, "SUCCESS",
            reason=reason, before={"version_state": before_state, "document_version": target.document_version},
            after={"version_state": target_state.value},
        )
        # Visibility re-evaluation when effective document availability changes
        affected_products: list[str] = []
        if target_state in (DocumentVersionState.WITHDRAWN, DocumentVersionState.INVALIDATED, DocumentVersionState.SUPERSEDED):
            affected_products = self._reevaluate_products_for_document(document_id, principal)
        return {**doc.model_dump(mode="json"), "re_evaluated_product_ids": affected_products}

    def _reevaluate_products_for_document(self, document_id: str, principal: Principal) -> list[str]:
        affected: list[str] = []
        for link in self.store.list_links(document_id=document_id):
            p = self.store.get_product(link.product_id)
            if p is None:
                continue
            affected.append(p.product_id)
            task = IntegrationTask(
                task_id=self._uid("TSK"), task_type="REEVALUATE_DOC", product_id=p.product_id,
                status=TaskStatus.PENDING, correlation_id=principal.request_id or self._uid("REQ"),
            )
            if p.lifecycle_stage == LifecycleStage.L6 and self.settings.require_valid_doc_for_review and not self._has_valid_doc(p.product_id):
                # Public availability revoked locally (fail-safe), internal stage NOT silently changed.
                try:
                    self.projection.apply_effect("doc_visibility_reevaluation", p, None, task.correlation_id)
                except Exception:
                    pass
                p.last_publication_sync = "MISMATCH"
                self.store.save_product(p)
                task.status = TaskStatus.FAILED
                task.last_error = "关联有效文档撤回/失效后已停止本地公开投影，待人工核对生命周期"
                self._audit(
                    principal, AuditEventCode.DOCUMENT_CHANGE, "product", p.product_id, "PUBLIC_PROJECTION_SUSPENDED",
                    reason="document_availability_changed", before={"lifecycle_stage": p.lifecycle_stage.value},
                    after={"lifecycle_stage": p.lifecycle_stage.value, "last_publication_sync": "MISMATCH"},
                )
            task.updated_at = utc_now()
            self.store.insert_task(task)
        return affected

    def link_document(
        self, principal: Principal, product_id: str, document_id: str,
        relation_role: RelationRole, reason: str | None, idem_key: str | None = None,
    ) -> dict[str, Any]:
        ensure_permission(list(principal.roles), "doc.manage")

        def _op() -> dict[str, Any]:
            p = self._get_product_or_404(product_id)
            if p.lifecycle_stage == LifecycleStage.L9:
                raise ConflictError("ARCHIVED_READONLY", "已归档产品只读，不可变更文档关联")
            if self.store.get_document(document_id) is None:
                raise NotFoundError("文档不存在")
            # OD-WPA-07: NEVER auto-select a primary document. Explicit PRIMARY requires manual reason.
            if relation_role == RelationRole.PRIMARY and not (reason and reason.strip()):
                raise ValidationRejectedError("手动指定 PRIMARY 角色必须填写依据原因（系统不会自动选主文档）")
            link = ProductDocumentLink(
                link_id=self._uid("LNK"), product_id=product_id, document_id=document_id,
                relation_role=relation_role, linked_by=principal.user_id, reason=reason,
            )
            saved = self.store.insert_link(link)
            self._audit(
                principal, AuditEventCode.DOCUMENT_CHANGE, "product_document", saved.link_id, "SUCCESS",
                reason=reason, before={}, after={"product_id": product_id, "document_id": document_id, "relation_role": relation_role.value},
            )
            return self.product_detail(principal, product_id)

        return self._run_idempotent(principal, f"doc.link:{product_id}", idem_key, _op)

    def unlink_document(self, principal: Principal, product_id: str, relation_role: RelationRole, document_id: str, reason: str | None) -> dict[str, Any]:
        ensure_permission(list(principal.roles), "doc.manage")
        p = self._get_product_or_404(product_id)
        if p.lifecycle_stage == LifecycleStage.L9:
            raise ConflictError("ARCHIVED_READONLY", "已归档产品只读")
        match = next(
            (l for l in self.store.list_links(product_id=product_id)
             if l.document_id == document_id and l.relation_role == relation_role),
            None,
        )
        if match is None:
            raise NotFoundError("关联记录不存在")
        if relation_role == RelationRole.PRIMARY and not (reason and reason.strip()):
            raise ValidationRejectedError("解除 PRIMARY 文档关联须填写原因")
        self.store.delete_link(match.link_id)
        self._audit(
            principal, AuditEventCode.DOCUMENT_CHANGE, "product_document", match.link_id, "SUCCESS",
            reason=reason, before={"product_id": product_id, "document_id": document_id, "relation_role": relation_role.value},
            after={"unlinked": True},
        )
        self._reevaluate_products_for_document(document_id, principal)
        return self.product_detail(principal, product_id)

    # ------------------------------------------------------------------
    # W6 Lifecycle Workflow
    # ------------------------------------------------------------------

    def execute_action(
        self, principal: Principal, product_id: str, action: str,
        reason: str | None, confirm: bool, confirm_impact: bool,
        withdrawal_kind: WithdrawalKind | None, expected_version: int | None,
        idem_key: str | None = None,
    ) -> dict[str, Any]:
        spec = WF_SPECS.get(action)
        if spec is None:
            raise NotFoundError("未知的生命周期操作")
        # Permission checked FIRST so unauthorized caller gets identical 403 regardless of stage/existence.
        if action == "archive":
            ensure_permission(list(principal.roles), P_PRODUCT_ARCHIVE)
        elif action in ("review_approve", "review_reject", "submit_review"):
            if action == "submit_review":
                ensure_permission(list(principal.roles), "product.write")
            else:
                ensure_permission(list(principal.roles), P_REVIEW_ACT)
        elif action in ("publish", "pause", "revoke", "resume_publish"):
            ensure_permission(list(principal.roles), P_PUBLISH_ACT)
        elif action == "apply_restore_review":
            if not (set(principal.roles) & {RoleId.R2, RoleId.R4}):
                raise ForbiddenError()
        else:
            # return_to_draft (R2/R3), reconfirm_identity (R3), request_change_review (R2/R3)
            if not (set(principal.roles) & spec.roles):
                raise ForbiddenError()

        def _op() -> dict[str, Any]:
            p = self._get_product_or_404(product_id)
            if expected_version is not None and p.row_version != expected_version:
                raise ConflictError("STALE_VERSION", "产品版本已变化，请刷新后重试", details={"current_version": p.row_version})
            if action == "archive":
                # D03 §2.1 exact role-vs-stage matrix
                r1_ok = RoleId.R1 in principal.roles and p.lifecycle_stage in (LifecycleStage.L1, LifecycleStage.L8)
                r2_ok = RoleId.R2 in principal.roles and p.lifecycle_stage in (
                    LifecycleStage.L1, LifecycleStage.L2, LifecycleStage.L5, LifecycleStage.L7, LifecycleStage.L8
                )
                if not (r1_ok or r2_ok) or p.lifecycle_stage not in spec.from_stages:
                    if p.lifecycle_stage in spec.from_stages:
                        raise ForbiddenError()  # right state, wrong role -> 403
                    raise ConflictError("INVALID_TRANSITION", f"阶段 {p.lifecycle_stage.value} 不允许归档")
            elif p.lifecycle_stage not in spec.from_stages:
                raise ConflictError(
                    "INVALID_TRANSITION",
                    f"阶段 {p.lifecycle_stage.value} 不允许执行操作 {action}",
                    details={"from_stage": p.lifecycle_stage.value, "action": action},
                )
            if spec.reason_required and not (reason and reason.strip()):
                raise ValidationRejectedError("该操作必须填写原因")
            if spec.need_confirm and not confirm:
                raise ValidationRejectedError("该敏感操作需二次确认（confirm=true）")
            if action == "revoke" and not confirm_impact:
                raise ValidationRejectedError("撤回操作必须确认影响（confirm_impact=true）")

            before = self._product_snapshot(p)
            before_stage = p.lifecycle_stage

            # Domain guards before mutation
            if action in ("submit_review",):
                self._check_review_materials(p)
            if action in ("review_approve",):
                ident = self._current_identity(p)
                if ident.identity_state != IdentityState.CONFIRMED or not ident.active:
                    raise ConflictError("IDENTITY_NOT_CONFIRMED", "身份未确认或已停用，审核不能通过")
                open_conflict = [
                    i for i in self.store.list_identities(product_id=p.product_id)
                    if i.active and i.identity_state == IdentityState.PENDING_CONFLICT
                ]
                if open_conflict:
                    raise ConflictError("OPEN_IDENTITY_CONFLICT", "存在未裁决的身份冲突，审核不能通过")
            if action in ("publish", "resume_publish"):
                ident = self._current_identity(p)
                if not passes_triple_gate(LifecycleStage.L6, ident):
                    raise ConflictError("PUBLISH_GATE_IDENTITY_FAILED", "公开闸门未通过：身份非 CONFIRMED 或不可用")
                self._check_review_materials(p)

            if action == "review_approve":
                p.lifecycle_stage = spec.to_stage
                self.store.append_review(ReviewRecord(
                    review_id=self._uid("REV"), product_id=p.product_id,
                    review_result="APPROVED", reviewer_id=principal.user_id, reason=reason,
                ))
            elif action == "review_reject":
                p.lifecycle_stage = spec.to_stage
                self.store.append_review(ReviewRecord(
                    review_id=self._uid("REV"), product_id=p.product_id,
                    review_result="REJECTED", reviewer_id=principal.user_id, reason=reason,
                ))
            elif action == "submit_review":
                p.lifecycle_stage = spec.to_stage
                self.store.append_review(ReviewRecord(
                    review_id=self._uid("REV"), product_id=p.product_id,
                    review_result="SUBMITTED", reviewer_id=principal.user_id, reason=reason,
                ))
            elif action == "reconfirm_identity":
                # Return to L2 and reopen current identity for review
                ident = self._current_identity(p)
                if ident.identity_state == IdentityState.CONFIRMED:
                    # Identity is no longer trusted as confirmed for the pending re-check
                    ident.identity_state = IdentityState.PENDING_REVIEW
                    ident.confirmed_by = None
                    ident.confirmed_at = None
                    ident.change_reason = reason
                    ident.updated_at = utc_now()
                    self.store.save_identity(ident)
                p.lifecycle_stage = spec.to_stage
            elif action == "revoke":
                p.withdrawal_kind = withdrawal_kind or WithdrawalKind.OPERATOR_HOLD
                p.allow_withdrawn_restore = p.withdrawal_kind == WithdrawalKind.OPERATOR_HOLD
                p.lifecycle_stage = spec.to_stage
            elif action == "apply_restore_review":
                if p.withdrawal_kind == WithdrawalKind.PERMANENT_RECALL or not (
                    p.allow_withdrawn_restore or p.withdrawal_kind == WithdrawalKind.OPERATOR_HOLD
                ):
                    raise ConflictError("RESTORE_NOT_ALLOWED", "该撤回类型不允许申请恢复公开")
                p.lifecycle_stage = spec.to_stage
            else:
                p.lifecycle_stage = spec.to_stage

            self._touch(p)
            self.store.save_product(p)
            t = self._record_transition(p, before_stage, action, principal, reason)

            # Publication / integration effects & reconciliation tasks
            if action in ("publish", "resume_publish", "pause", "revoke", "request_change_review"):
                self._run_publication_effect(action, p, principal, reason, before_stage)

            self._audit(
                principal, spec.audit_event, "product", p.product_id, "SUCCESS",
                reason=reason, before=before,
                after={**self._product_snapshot(p), "transition_id": t.transition_id},
            )
            return {**self.product_detail(principal, p.product_id), "transition_id": t.transition_id}

        return self._run_idempotent(principal, f"lifecycle:{product_id}:{action}", idem_key, _op)

    def _public_item_for(self, p: Product, ident: ProductIdentity) -> dict[str, Any] | None:
        if not passes_triple_gate(p.lifecycle_stage, ident):
            return None
        return {
            "product_id": p.product_id,
            "mpn_norm": ident.mpn_norm,
            "brand_norm": ident.brand_norm,
            "product_label": p.product_label,
            "public_gate": "CONFIRMED_PUBLISHED",
            "product_business_key_status": "UNFROZEN",
        }

    def _run_publication_effect(
        self, action: str, p: Product, principal: Principal, reason: str, before_stage: LifecycleStage
    ) -> None:
        ident = self._current_identity(p)
        task_type = {
            "publish": "PUBLISH_EFFECT",
            "resume_publish": "PUBLISH_EFFECT",
            "pause": "PAUSE_EFFECT",
            "revoke": "REVOKE_EFFECT",
            "request_change_review": "CHANGE_REVIEW_EFFECT",
        }[action]
        expected_visible = action in ("publish", "resume_publish")
        task = IntegrationTask(
            task_id=self._uid("TSK"),
            task_type=task_type,
            product_id=p.product_id,
            status=TaskStatus.RUNNING,
            correlation_id=principal.request_id or self._uid("REQ"),
        )
        self.store.insert_task(task)
        item = self._public_item_for(p, ident) if expected_visible else None
        try:
            self.projection.apply_effect(action, p, item, task.correlation_id)
            task.status = TaskStatus.SUCCESS
            task.attempt_count += 1
            p.last_publication_sync = "SYNCED"
        except Exception:
            # Fail honestly: keep internal stage unchanged, mark mismatch, never claim effective.
            task.status = TaskStatus.FAILED
            task.attempt_count += 1
            task.last_error = "公开生效同步失败，未确认上游生效（请查看发布对账）"
            p.last_publication_sync = "MISMATCH"
            if not expected_visible:
                # Fail-safe for suspension/withdrawal: ensure local public projection does not serve item
                try:
                    self.projection.apply_effect("pause", p, None, task.correlation_id)
                except Exception:
                    pass
        task.updated_at = utc_now()
        self.store.save_task(task)
        p.updated_at = utc_now()
        self.store.save_product(p)
        self.store.append_publication(PublicationRecord(
            publication_id=self._uid("PUB"),
            product_id=p.product_id,
            action=action,
            before_state=before_stage,
            after_state=p.lifecycle_stage,
            api_visibility_expectation=expected_visible,
            integration_task_id=task.task_id,
            reason=reason or "",
            actor_id=principal.user_id,
        ))

    def list_tasks(self, principal: Principal, status: str | None = None) -> dict[str, Any]:
        ensure_permission(list(principal.roles), "task.read")
        tasks = [t.model_dump(mode="json") for t in self.store.list_tasks(status=status)]
        return {
            "total": len(tasks),
            "items": tasks,
            "mismatches": [t for t in tasks if t["status"] in ("FAILED", "PENDING")],
        }

    def resolve_task(
        self, principal: Principal, task_id: str, resolution: str, reason: str, confirm: bool, idem_key: str | None = None
    ) -> dict[str, Any]:
        ensure_permission(list(principal.roles), "task.retry")

        def _op() -> dict[str, Any]:
            if not confirm:
                raise ValidationRejectedError("对账处理需二次确认（confirm=true）")
            task = self.store.get_task(task_id)
            if task is None:
                raise NotFoundError("衔接任务不存在")
            p = self._get_product_or_404(task.product_id)
            before_status = task.status.value
            if resolution == "retry":
                ident = self._current_identity(p)
                if task.task_type == "PUBLISH_EFFECT" and p.lifecycle_stage == LifecycleStage.L6:
                    effect_action = "publish"
                elif task.task_type == "CHANGE_REVIEW_EFFECT":
                    effect_action = "request_change_review"
                elif p.lifecycle_stage in (LifecycleStage.L7, LifecycleStage.L8) or task.task_type in ("PAUSE_EFFECT", "REVOKE_EFFECT"):
                    effect_action = "pause"
                else:
                    effect_action = "doc_visibility_reevaluation"
                item = self._public_item_for(p, ident) if effect_action == "publish" else None
                try:
                    if task.task_type == "REEVALUATE_DOC":
                        self.projection.apply_effect("doc_visibility_reevaluation", p, item, task.correlation_id)
                    else:
                        self.projection.apply_effect(effect_action, p, item, task.correlation_id)
                    # F-03: only mark SYNCED when projection actually matches expected visibility.
                    expect_in_public = effect_action == "publish"
                    if self.projection.contains_public(p.product_id) != expect_in_public:
                        raise RuntimeError("projection visibility does not match expected state")
                    task.status = TaskStatus.SUCCESS
                    task.attempt_count += 1
                    task.last_error = None
                    p.last_publication_sync = "SYNCED"
                    self.store.save_product(p)
                except Exception:
                    task.status = TaskStatus.FAILED
                    task.attempt_count += 1
                    task.last_error = "重试仍失败，保持不一致状态（MISMATCH）"
                    p.last_publication_sync = "MISMATCH"
                    self.store.save_product(p)
            elif resolution == "manual_resolved":
                task.status = TaskStatus.MANUAL_RESOLVED
                task.resolution_note = reason
            else:
                raise ValidationRejectedError("resolution 仅支持 retry 或 manual_resolved")
            task.updated_at = utc_now()
            self.store.save_task(task)
            self._audit(
                principal, AuditEventCode.PUBLISH_CHANGE, "integration_task", task.task_id, "SUCCESS",
                reason=reason,
                before={"status": before_status},
                after={"status": task.status.value, "resolution": resolution},
            )
            return task.model_dump(mode="json")

        return self._run_idempotent(principal, f"task.resolve:{task_id}", idem_key, _op)

    # ------------------------------------------------------------------
    # Public visibility summary & audit queries
    # ------------------------------------------------------------------

    def _is_publicly_readable(self, product_id: str) -> bool:
        """F-03 public read eligibility: must be L6, last publication SYNCED and pass triple gate.

        Evaluated live against current product/identity state on every public read so
        unremoved projection entries are blocked when internal stage/sync disagrees.
        """
        try:
            p = self.store.get_product(product_id)
            if p is None or p.lifecycle_stage != LifecycleStage.L6:
                return False
            if p.last_publication_sync != "SYNCED":
                return False
            ident = self._current_identity(p)
            return passes_triple_gate(p.lifecycle_stage, ident)
        except Exception:
            return False

    def public_visibility_summary(self, p: Product, ident: ProductIdentity) -> dict[str, Any]:
        gate_ok = passes_triple_gate(p.lifecycle_stage, ident)
        publicly_readable = self._is_publicly_readable(p.product_id)
        return {
            "triple_gate_passed": gate_ok,
            "internal_stage_is_L6": p.lifecycle_stage == LifecycleStage.L6,
            "identity_confirmed_active": ident.identity_state == IdentityState.CONFIRMED and ident.active,
            "last_publication_sync": p.last_publication_sync,
            "present_in_local_public_projection": self.projection.contains_public(p.product_id),
            "publicly_readable": publicly_readable,
            "note": "本地投影结果（present_in_local_public_projection 仅表示底层残留，publicly_readable 才表示公开读取可见），仅用于功能验证；不代表真实 Business API 已生效或 WP-A 准入通过",
        }

    def query_audit(
        self,
        principal: Principal,
        event_code: AuditEventCode | None = None,
        object_type: str | None = None,
        object_id: str | None = None,
        limit: int = 50,
        offset: int = 0,
    ) -> dict[str, Any]:
        roles = set(principal.roles)
        if roles & {RoleId.R1, RoleId.R5}:
            actor_filter = None
        elif roles & {RoleId.R2, RoleId.R3, RoleId.R4}:
            actor_filter = principal.user_id
        else:
            raise ForbiddenError()
        if limit < 1 or limit > 100 or offset < 0:
            raise ValidationRejectedError("审计查询分页参数非法")
        items, total = self.audit.query(
            event_code=event_code, object_type=object_type, object_id=object_id,
            actor_id=actor_filter, limit=limit, offset=offset,
        )
        # Record AUD-ADM-009 for audit access itself
        self._audit(
            principal, AuditEventCode.AUDIT_ACCESS, "operation_audit", "query", "SUCCESS",
            reason="audit_query",
            before={}, after={"filter_event_code": event_code.value if event_code else None, "returned_count": len(items)},
        )
        return {
            "total": total,
            "limit": limit,
            "offset": offset,
            "items": [i.model_dump(mode="json") for i in items],
            "access_scope": "all_roles_filtered" if actor_filter is None else "own_actions_only",
        }
