"""Error types for candidate-v1 experimental local Provider.

`PublicApiError` is the ONLY error surface meant to cross into public site HTTP
responses: strictly `404/40401` or `503/50301` (per OD-WPA-10 E1). It carries no
upstream headers, request_id, correlation_id, body message or stack details.

`AdapterCompatibilityError` is an explicit internal adaptation error raised when
cross-version shapes cannot be mapped without inventing rules (e.g. v4 free-text
`document_id` vs candidate `doc_<26 Crockford base32>`). It is never converted into
a fabricated identifier.
"""

from typing import Optional


class PublicApiError(Exception):
    """Anti-enumeration public error (404/40401 or fail-closed 503/50301)."""

    __slots__ = ("http_status", "public_code", "public_message")

    def __init__(self, http_status: int, public_code: int, public_message: str) -> None:
        self.http_status = http_status
        self.public_code = public_code
        self.public_message = public_message
        super().__init__(f"{http_status}/{public_code}: {public_message}")


class AdapterCompatibilityError(Exception):
    """Explicit cross-version adaptation blocker (no conversion rules guessed)."""

    def __init__(self, code: str, detail: str, *, context_id: Optional[str] = None) -> None:
        self.code = code
        self.detail = detail
        self.context_id = context_id
        msg = f"{code}: {detail}"
        if context_id is not None:
            msg = f"{msg} (context={context_id})"
        super().__init__(msg)


class UpstreamContractViolationError(Exception):
    """Internal signal: upstream 200 body violates expected envelope shape."""


class InvalidBusinessKeyError(ValueError):
    """Internal signal: caller-supplied business key is malformed (never a uid)."""
