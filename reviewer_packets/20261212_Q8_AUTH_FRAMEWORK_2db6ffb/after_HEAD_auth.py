"""RS-side authentication framework for product.read (contract v4).

What this module IS:

  - The abstract `TokenVerifier` port: the single boundary through which a
    caller's Bearer credential is turned into a `VerifiedCaller`.
  - The request-shape classifier of contract v4 §2.6 (Bearer syntax errors
    and unsupported transport methods).
  - The fixed challenge-header constants and fixed error messages of
    contract v4 §2.4 / §2.5 / §2.2 / §2.7.

What this module is NOT, and must not become without a separate Owner
authorization:

  - It does NOT verify tokens. There is no JWT parsing, no signature
    algorithm, no key material, no JWKS, no issuer configuration, and no
    credential storage anywhere in this repository. `Q10c` (issuer) and
    `Q10d` (token verification method) are still OPEN, so no real verifier
    can exist yet.
  - It does NOT ship an "allow everything" verifier. The only conforming
    implementations in this repository live under `tests/` and compare a
    fixed synthetic token literal; `src/` contains no permissive
    implementation, and `create_app` has no default verifier. Omitting the
    verifier is fail-closed (empty-body 500), see `handlers.py`.

Scope of the classifier: §2.6 is a *request shape* rule set — which
transport was used, whether the syntax is well formed, whether transports
were mixed. It inspects HTTP structure only; it never looks at what a
token means.
"""

from __future__ import annotations

import re
import urllib.parse
from dataclasses import dataclass
from enum import Enum
from typing import Final, Protocol

from fastapi import Request

# The scope this route requires. Contract v4 §2.4 also uses this literal in
# the `scope=` challenge parameter, so it is a fixed server-side constant
# (§2.5: never assembled from request input).
PRODUCT_READ_SCOPE: Final[str] = "product.read"

# `realm` is fixed by Owner decision Q10a = A (2026-12-12 11:05). All
# challenges use this one value; audience is the same string by Q10b = A,
# but that is a separate design decision, not a second parameter here.
REALM: Final[str] = "dsbit-business-api"

# --- Fixed messages (contract v4 §2.2 table, §2.7) -------------------------
MESSAGE_MISSING_CREDENTIALS: Final[str] = "Authentication credentials are required."
MESSAGE_INVALID_TOKEN: Final[str] = "The access token is invalid."
MESSAGE_INVALID_REQUEST: Final[str] = "The authentication request is malformed."
MESSAGE_FORBIDDEN: Final[str] = "The caller is not authorized to access this resource."

# --- Fixed challenge header values (contract v4 §2.4) ---------------------
# Byte-for-byte constants, never built from request input (§2.5). Values are
# printable ASCII excluding `"` and `\`, so no escaping is applied.
CHALLENGE_MISSING_CREDENTIALS: Final[str] = f'Bearer realm="{REALM}"'
CHALLENGE_INVALID_REQUEST: Final[str] = (
    f'Bearer realm="{REALM}", error="invalid_request", '
    'error_description="The authentication request is malformed."'
)
CHALLENGE_INVALID_TOKEN: Final[str] = (
    f'Bearer realm="{REALM}", error="invalid_token", '
    'error_description="The access token is invalid."'
)
CHALLENGE_INSUFFICIENT_SCOPE: Final[str] = (
    f'Bearer realm="{REALM}", error="insufficient_scope", '
    'error_description="The access token lacks the required scope.", '
    f'scope="{PRODUCT_READ_SCOPE}"'
)

# Request token transports this RS does NOT accept (§2.6) still name the
# parameter the same way RFC 6750 does, so their presence can be detected.
_ACCESS_TOKEN_PARAMETER: Final[str] = "access_token"

# The accepted form media type (§2.6). Matched EXACTLY against the parsed
# media type — a suffix such as `application/x-www-form-urlencoded-evil` is a
# different media type and must not be treated as a form body (M3).
_FORM_MEDIA_TYPE: Final[str] = "application/x-www-form-urlencoded"

# `auth-scheme` / token characters per RFC 9110 §5.6.2. Used to find the end
# of the scheme name in the Authorization field value.
_TOKEN_CHARS: Final[frozenset[str]] = frozenset(
    "!#$%&'*+-.^_`|~0123456789"
    "abcdefghijklmnopqrstuvwxyz"
    "ABCDEFGHIJKLMNOPQRSTUVWXYZ"
)

# b64token per RFC 6750 §2.1: one or more base64url/base64 characters,
# optionally followed by `=` padding. Used only to decide "this is a
# syntactically well-formed Bearer credential" — never to decode anything.
_B64TOKEN: Final[re.Pattern[str]] = re.compile(r"[A-Za-z0-9\-._~+/]+=*")


@dataclass(frozen=True)
class VerifiedCaller:
    """The result of a successful authentication.

    `client_id` is the only trustworthy caller identity (contract v4 §3-3).
    It is used for internal decisions only; it must never be echoed in a
    response body or header (§3-1, AC-6).
    """

    client_id: str
    scopes: frozenset[str]


class TokenInvalidError(Exception):
    """Internal signal: the Bearer credential is syntactically valid but the
    token value is not usable (unknown, signature failure, expired, revoked,
    audience/issuer mismatch, disabled client).

    AC-2 requires all of those reasons to reach the SAME outward mapping
    branch with the SAME response construction, so this exception carries no
    reason and is never serialized. Per-reason detail may only be recorded
    in the D-15 audit once that is authorized (contract v4 §3-4); nothing is
    logged or persisted here.
    """


class TokenVerifier(Protocol):
    """Port for turning a Bearer token into a `VerifiedCaller`.

    Implementations must raise `TokenInvalidError` for a token value that is
    not usable, and must not raise it for any other failure (an implementation
    error propagates and becomes an empty-body 500 — it is never downgraded
    to "authenticated", see `handlers.read_product`).

    There is no implementation of this protocol in `src/`: token
    verification is not authorized (Q10c/Q10d OPEN). Tests supply doubles.
    """

    def verify(self, token: str, /) -> VerifiedCaller:
        """Return the caller for `token`, or raise `TokenInvalidError`."""
        ...


class AuthRequestForm(Enum):
    """Outcome of the §2.6 request-shape classification."""

    BEARER = "bearer"
    MALFORMED = "malformed"
    NO_CREDENTIALS = "no_credentials"


@dataclass(frozen=True)
class AuthRequestClassification:
    """`form` decides the response; `token` is set only for `BEARER`."""

    form: AuthRequestForm
    token: str | None


class AuthRequestClassificationError(Exception):
    """Internal signal: the request could not be classified at all.

    Not a contract response. It exists so that "the classifier itself failed"
    is an explicit, non-serialized condition that `handlers.read_product`
    maps to the empty-body 500 — never to a 400, and never to a pass.
    """


@dataclass(frozen=True)
class _FormTokenState:
    """What a (possibly absent) form body contributes to the classification.

    `decode_failed` is a first-class outcome rather than an exception: an
    urlencoded body that is not valid UTF-8 is a malformed authentication
    request (400 `INVALID_REQUEST`, Owner decision G1), not an internal
    error.
    """

    values: tuple[str, ...] = ()
    decode_failed: bool = False


async def classify_auth_request(request: Request) -> AuthRequestClassification:
    """Classify a request per contract v4 §2.6.

    Only the Authorization header is an accepted transport. The precedence
    below is deliberate and does not depend on the target resource:

      1. Undecodable / repeated form parameter, or conflicting transports,
         or repeated Authorization fields -> MALFORMED (400).
      2. A single Authorization header that is not a Bearer scheme -> 401
         path (§2.6: "no usable Bearer authentication information").
      3. A Bearer credential with bad syntax -> MALFORMED (400).
      4. Otherwise the well-formed token is handed to L1.

    A form body is only inspected to see whether it carries a token; its
    mere presence is NOT an error (D3).

    Bearer separator (M1, RFC 6750 §2.1: `"Bearer" 1*SP b64token`):
    see the two paragraphs below — outer OWS is removed first, and what is
    left is checked verbatim.

    Outer OWS (M1', RFC 9110 §5.5 `OWS`, RFC 9112 §5.1): SP and HTAB at the
    TWO ENDS of the Authorization field value are not part of the field
    value, so they are removed before anything else is parsed
    (`value.strip(" \t")`). Everything after that removal is checked
    VERBATIM — the separator is never repaired:
      - `" Bearer TOKEN"`, `"Bearer TOKEN "` and `"Bearer TOKEN\t"` are normal
        Bearer credentials; only outer OWS was removed;
      - `"Bearer"` alone (scheme, no separator, no credential) is malformed;
      - the separator must be 1*SP (0x20) and nothing else, so
        `"Bearer\tTOKEN"` and `"Bearer \tTOKEN"` are malformed (400). HTAB is
        not a separator there and is never replaced by SP;
      - whitespace INSIDE the value stays significant: `"Bearer TOKEN x"`
        (a second token) and `"Bearer TOKEN, Bearer TOKEN"` (several
        credentials in one field) are malformed (400).

    Why the outer strip is ours to do, measured rather than assumed: the OWS
    immediately after the colon is consumed by the HTTP parser, and both
    parsers tried here drop it (uvicorn + httptools 0.9 / llhttp, and uvicorn
    + h11 0.16). They DISAGREE on the trailing end — httptools delivers
    `"Bearer TOKEN "` and `"Bearer TOKEN\t"` to the application unchanged,
    h11 strips them. The transport therefore cannot be relied on to satisfy
    §5.5, and Starlette copies the ASGI headers without touching the value.
    `TestClient` uses httpx's ASGI transport with no HTTP parser at all, so a
    test can send either leading or trailing OWS and it reaches this function
    verbatim; the `test_m1_outer_ows_*` cases and the phase-4 probe rely on
    exactly that.

    One consequence worth stating, because it is a 401 and not a 400:
    `"BearerTOKEN"` (no separator and no space anywhere) is a single
    `token` per RFC 9110, i.e. its auth-scheme is `BearerTOKEN`, which is
    not Bearer — so it takes the non-Bearer path below (401
    `MISSING_CREDENTIALS`), the same as `Basic ...`. It is not "repaired";
    there is simply no Bearer scheme to parse a separator for.
    """

    auth_values = list(request.headers.getlist("authorization"))
    query_values = request.query_params.getlist(_ACCESS_TOKEN_PARAMETER)
    form = await _form_token_state(request)

    # Owner decision G1: an urlencoded body that cannot be decoded is a
    # malformed authentication request. It is rejected even when a valid
    # Authorization header is also present, because the body cannot be shown
    # to be token-free.
    if form.decode_failed:
        return AuthRequestClassification(AuthRequestForm.MALFORMED, None)

    # Repeated parameters are invalid_request (§2.6 / P-4).
    if len(query_values) > 1 or len(form.values) > 1:
        return AuthRequestClassification(AuthRequestForm.MALFORMED, None)

    # Several Authorization fields: reject, never pick one (§2.6).
    if len(auth_values) > 1:
        return AuthRequestClassification(AuthRequestForm.MALFORMED, None)

    transported_out_of_band = bool(query_values) or bool(form.values)

    if not auth_values:
        if transported_out_of_band:
            # Token only via URI query or form body: unsupported transport.
            return AuthRequestClassification(AuthRequestForm.MALFORMED, None)
        return AuthRequestClassification(AuthRequestForm.NO_CREDENTIALS, None)

    # A header plus another transport at the same time: reject (§2.6).
    if transported_out_of_band:
        return AuthRequestClassification(AuthRequestForm.MALFORMED, None)

    # §5.5: OWS at the two ends of a field value is not part of the value,
    # so it is gone before any parsing (M1'). Only SP and HTAB, only at the
    # ends — nothing inside the value is touched here, which is why
    # `Bearer\tTOKEN` still fails below.
    split = _split_scheme(auth_values[0].strip(" \t"))
    if split is None:
        # No `auth-scheme` production at all: the value is empty once outer
        # OWS is removed, or its first character is not a `tchar`.
        return AuthRequestClassification(AuthRequestForm.MALFORMED, None)

    scheme, remainder = split
    if scheme.lower() != "bearer":
        # e.g. `Basic ...`: treated as "no usable Bearer information".
        return AuthRequestClassification(AuthRequestForm.NO_CREDENTIALS, None)

    if not remainder or remainder[0] != " ":
        # `Bearer` alone, `Bearer\tTOKEN`, `Bearer \tTOKEN`: the separator
        # must be 1*SP. HTAB is not accepted and is never replaced by a SP.
        return AuthRequestClassification(AuthRequestForm.MALFORMED, None)

    token = remainder.lstrip(" ")
    if not token:
        # `Bearer   ` — separators but no credential.
        return AuthRequestClassification(AuthRequestForm.MALFORMED, None)
    if _B64TOKEN.fullmatch(token) is None:
        # Includes trailing whitespace after the token, inner whitespace,
        # a second credential in the same field, and illegal characters.
        return AuthRequestClassification(AuthRequestForm.MALFORMED, None)

    return AuthRequestClassification(AuthRequestForm.BEARER, token)


def _split_scheme(value: str) -> tuple[str, str] | None:
    """Split a field value into `(scheme, rest)` at the end of the scheme.

    Returns `None` when the value does not start with a `token` (so there is
    no `auth-scheme` to compare). The input is already outer-OWS-free: the
    caller removes leading and trailing SP / HTAB first (§5.5, M1'). Nothing
    beyond that is trimmed here — no whitespace inside the value is skipped
    or removed, because doing so would repair separators that M1 requires to
    be rejected.
    """

    if not value or value[0] not in _TOKEN_CHARS:
        return None

    index = 0
    while index < len(value) and value[index] in _TOKEN_CHARS:
        index += 1
    return value[:index], value[index:]


def _is_form_media_type(content_type: str) -> bool:
    """True only for the exact accepted form media type (M3).

    The media type is parsed out of the field value (parameters such as
    `charset` are dropped, surrounding whitespace and case are normalised)
    and then compared for equality — never by prefix. `application/
    x-www-form-urlencoded-evil` is a different media type and must not be
    treated as a form body.
    """

    media_type = content_type.split(";", 1)[0].strip().lower()
    return media_type == _FORM_MEDIA_TYPE


async def _form_token_state(request: Request) -> _FormTokenState:
    """Collect the `access_token` fields a urlencoded form body carries.

    An absent body, a different media type, or a body without the parameter
    all yield the empty state: a request that merely has a body is not
    treated as an authentication request (D3).

    A body that is urlencoded but cannot be decoded as UTF-8 yields
    `decode_failed=True` (G1). `AuthRequestClassificationError` is reserved
    for genuinely unexpected parser failures, which stay internal errors.
    """

    if not _is_form_media_type(request.headers.get("content-type", "")):
        return _FormTokenState()

    raw = await request.body()
    if not raw:
        return _FormTokenState()

    try:
        text = raw.decode("utf-8")
    except UnicodeDecodeError:
        return _FormTokenState(decode_failed=True)

    try:
        parsed = urllib.parse.parse_qs(
            text, keep_blank_values=True, strict_parsing=False
        )
    except ValueError as exc:  # pragma: no cover - defensive
        raise AuthRequestClassificationError(
            "urlencoded form body could not be parsed"
        ) from exc

    return _FormTokenState(values=tuple(parsed.get(_ACCESS_TOKEN_PARAMETER, ())))
