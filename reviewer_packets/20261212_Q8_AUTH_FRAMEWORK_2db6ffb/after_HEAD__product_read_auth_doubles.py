"""Test doubles for the product.read RS-side authentication framework.

Everything here lives under `tests/` on purpose: `src/` must contain no
`TokenVerifier` implementation at all, and definitely no permissive one
(see `icpdf/api/auth.py` and Owner decision D2).

These doubles are deliberately dumb:

  - `SyntheticFixedTokenVerifier` compares a fixed synthetic token LITERAL
    and returns a fixed scope set. It does not parse the token, does not
    look at its structure, and performs no signature, key or JWKS work of
    any kind — the token is treated as an opaque string.
  - There is no "accept everything" verifier exported from this module.
    A test that needs authentication to succeed must name the token it
    expects, so an accidental pass-through cannot be configured by omission.
"""

from __future__ import annotations

from typing import Any

from icpdf.api.auth import PRODUCT_READ_SCOPE, TokenInvalidError, VerifiedCaller
from icpdf.api.repository import ProductNotFoundError, ProductReadRepository

# Fixed synthetic token literals. They are not credentials, are not derived
# from anything, and are compared literally by the doubles below.
TEST_TOKEN = "synthetic-test-token-0000000001"
OTHER_TEST_TOKEN = "synthetic-test-token-0000000002"
TEST_CLIENT_ID = "synthetic-test-client-01"

# Canonical prepared request headers for the "authenticated caller" case.
AUTH_HEADERS: dict[str, str] = {"Authorization": f"Bearer {TEST_TOKEN}"}


def bearer_headers(token: str = TEST_TOKEN) -> dict[str, str]:
    """Authorization header carrying `token` as a Bearer credential."""

    return {"Authorization": f"Bearer {token}"}


def repeated_authorization_headers(*tokens: str) -> list[tuple[str, str]]:
    """Several `Authorization` fields in one request (§2.6 / AC-10)."""

    return [("Authorization", f"Bearer {token}") for token in tokens]


class SyntheticFixedTokenVerifier:
    """Accepts exactly one fixed token literal, with a fixed scope set.

    Default construction grants `product.read`, which is what the
    pre-existing 200 / 403(b) tests need in order to reach L3. Construct
    with `scopes=frozenset()` for the 403(a) scope-insufficiency path.
    """

    def __init__(
        self,
        *,
        token: str = TEST_TOKEN,
        client_id: str = TEST_CLIENT_ID,
        scopes: frozenset[str] = frozenset({PRODUCT_READ_SCOPE}),
    ) -> None:
        self._token = token
        self._client_id = client_id
        self._scopes = scopes

    def verify(self, token: str, /) -> VerifiedCaller:
        if token != self._token:
            raise TokenInvalidError()
        return VerifiedCaller(client_id=self._client_id, scopes=self._scopes)


class SyntheticExplodingTokenVerifier:
    """Raises one pre-built exception from `verify` verbatim.

    Used to pin the rule that a verifier implementation failure must become
    an empty-body 500 and must never be downgraded to "authenticated".
    """

    def __init__(self, exc: BaseException) -> None:
        self._exc = exc

    def verify(self, token: str, /) -> VerifiedCaller:
        raise self._exc


class CountingProductReadRepository(ProductReadRepository):
    """Repository double that counts how many times it was actually called.

    AC-5(i) requires the repository NOT to be touched when L1 or L2 fails,
    so the count has to be observable from the test.
    """

    def __init__(self, records: dict[str, Any] | None = None) -> None:
        self._records = dict(records or {})
        self.call_count = 0
        self.seen_document_ids: list[str] = []

    def get_by_document_id(self, document_id: str) -> Any:
        self.call_count += 1
        self.seen_document_ids.append(document_id)
        try:
            return self._records[document_id]
        except KeyError as exc:
            raise ProductNotFoundError(document_id) from exc
