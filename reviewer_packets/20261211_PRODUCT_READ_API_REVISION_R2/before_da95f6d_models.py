"""Pydantic models for the product.read HTTP contract.

Field structure follows the frozen contract v3 exactly (review repo
commit `cd120ef`, frozen by commit `f1626dc`). Do not add fields such as
`lifecycle_status` that are not in the frozen contract — the contract
explicitly excludes it pending an authoritative enum definition (see
contract v3 §2.1 note and §6.4).

`identity_status` is an object with two independent fields
(`brand_status`, `mpn_status`) — contract v3 §2.1, Owner decision
"identity_status Object Structure" (2026-12-03). It must never be
collapsed into a single merged enum.
"""

from __future__ import annotations

from enum import Enum

from pydantic import BaseModel, ConfigDict, Field, model_validator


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

    model_config = ConfigDict(extra="forbid")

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

    model_config = ConfigDict(extra="forbid")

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
    Minimal Structure" (2026-12-03). Fixed minimal structure only — do not
    add fields (e.g. no resource existence hints, no internal authorization
    detail). code is a fixed string per the frozen contract example
    ("FORBIDDEN"); this handler does not introduce new error codes.
    """

    model_config = ConfigDict(extra="forbid")

    code: str = Field(default="FORBIDDEN")
    message: str
    correlation_id: str


class ErrorResponse(BaseModel):
    model_config = ConfigDict(extra="forbid")

    error: ErrorDetail
