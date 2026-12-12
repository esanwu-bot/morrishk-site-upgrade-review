"""Pydantic models for the product.read HTTP contract.

Field structure follows the frozen contract v3 exactly (review repo
commit `cd120ef`, frozen by commit `f1626dc`) for the 200 body, and
contract v4 (`CONTRACT_FROZEN`, 2026-12-12 11:11) for the 400/401/403
error bodies. Do not add fields such as `lifecycle_status` that are not in
the frozen contract — the contract explicitly excludes it pending an
authoritative enum definition (see contract v3 §2.1 note and §6.4).

`identity_status` is an object with two independent fields
(`brand_status`, `mpn_status`) — contract v3 §2.1, Owner decision
"identity_status Object Structure" (2026-12-03). It must never be
collapsed into a single merged enum.
"""

from __future__ import annotations

from enum import Enum
from typing import Literal

from pydantic import BaseModel, ConfigDict, model_validator


class BrandStatus(str, Enum):
    """Per D-01 / D-12. Only these two values are defined by Owner decision."""

    CONFIRMED = "CONFIRMED"
    PENDING_BRAND = "PENDING_BRAND"


class MpnStatus(str, Enum):
    """Per D-20. Only these two values are defined by Owner decision."""

    CONFIRMED = "CONFIRMED"
    PENDING = "PENDING"


class IdentityStatus(BaseModel):
    """Two independent dimensions — never merge into one enum.

    Contract v3 §3: identity_status.brand_status / mpn_status are
    evaluated independently (D-01/D-12 for brand, D-20 for mpn).
    """

    # frozen=True is defense-in-depth only. It blocks ordinary attribute
    # assignment after construction, but it does NOT replace the HTTP
    # output-boundary revalidation performed in handlers.read_product().
    # Construction-time bypasses still exist (model_construct(),
    # object.__setattr__()), so the handler must revalidate the final
    # payload before emitting a 200 response.
    model_config = ConfigDict(extra="forbid", frozen=True)

    brand_status: BrandStatus
    mpn_status: MpnStatus


class ProductReadResponse(BaseModel):
    """200 response body. Field set and nullability fixed by contract v3 §2.1.

    `uid`/`pbk1` must be null unless both identity_status dimensions are
    CONFIRMED (contract v3 §3, D-08/D-20#4/D-22#2). This is enforced here,
    not left to callers: it is a structural constraint on the response
    shape itself (uid/pbk1 are a function of identity_status, nothing
    else), not storage or business logic, so it does not touch the
    STORAGE_AUTHORIZATION/B-1 boundary. Enforcing it in the model means
    no repository implementation (synthetic or, eventually, real) can
    bypass it by omission — see repository.py module docstring for why
    this placement was chosen over the handler or repository layer.

    `document_version` is always present; it is `null` when there is no
    reliable version basis (contract v3 §3, D-11#4/#5; Owner decision
    "document_version Returns null, Not Omitted", 2026-12-03). It must
    never be omitted from the response.

    No `lifecycle_status` field — deliberately excluded, see module
    docstring.
    """

    # frozen=True is defense-in-depth only. It blocks ordinary attribute
    # assignment after construction (including reassigning the nested
    # identity_status object), but it does NOT replace the HTTP
    # output-boundary revalidation performed in handlers.read_product().
    # Construction-time bypasses still exist (model_construct(),
    # object.__setattr__()), so the handler must revalidate the final
    # payload before emitting a 200 response.
    model_config = ConfigDict(extra="forbid", frozen=True)

    uid: str | None
    pbk1: str | None
    brand: str
    mpn: str
    identity_status: IdentityStatus
    document_id: str
    document_version: str | None
    normalizer_version: str

    @model_validator(mode="after")
    def _enforce_uid_pbk1_null_unless_fully_confirmed(self) -> "ProductReadResponse":
        fully_confirmed = (
            self.identity_status.brand_status == BrandStatus.CONFIRMED
            and self.identity_status.mpn_status == MpnStatus.CONFIRMED
        )
        if not fully_confirmed and (self.uid is not None or self.pbk1 is not None):
            raise ValueError(
                "uid/pbk1 must be null unless both identity_status.brand_status "
                "and identity_status.mpn_status are CONFIRMED (contract v3 §3, "
                "D-08/D-20#4/D-22#2)"
            )
        return self


class ErrorDetail(BaseModel):
    """Per contract v3 §2.2 / Owner decision "403 Response Body Fixed
    Minimal Structure" (2026-12-03), extended by contract v4 (400 / 401 /
    403 share the same minimal structure, §2.2 §2.3 §2.7).

    `code` is a closed literal of exactly the four codes contract v4
    defines: `FORBIDDEN` (403), `MISSING_CREDENTIALS` (401), `INVALID_TOKEN`
    (401) and `INVALID_REQUEST` (400). Owner decision D1 (2026-12-12 14:31)
    widened the v3 single-valued pin to this set. It stays closed — a value
    outside the set cannot be constructed, so no code path can carry an
    out-of-contract error code. In particular, internal errors are NOT
    modelled here: they are not a contract response and carry no `code`
    (see handlers.py), and no `INTERNAL_ERROR` code may be added.

    frozen=True is defense-in-depth: an assembled error body cannot be
    mutated after construction, matching the response models above.
    """

    model_config = ConfigDict(extra="forbid", frozen=True)

    code: Literal[
        "FORBIDDEN",
        "MISSING_CREDENTIALS",
        "INVALID_TOKEN",
        "INVALID_REQUEST",
    ] = "FORBIDDEN"
    message: str
    correlation_id: str


class ErrorResponse(BaseModel):
    """400 / 401 / 403 wrapper. Frozen for the same reason as `ErrorDetail`."""

    model_config = ConfigDict(extra="forbid", frozen=True)

    error: ErrorDetail
