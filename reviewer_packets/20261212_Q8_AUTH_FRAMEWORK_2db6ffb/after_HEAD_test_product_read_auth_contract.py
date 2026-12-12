"""RS-side authentication framework tests for product.read.

Covers the parts of contract v4 §4 (AC-1 ～ AC-12) that a test double can
verify, plus the two Owner decisions that shape the wiring:

  - D2: no verifier injected -> empty-body 500, repository never called,
    in both debug modes.
  - the phase-2 rule that a verifier implementation error (or a classifier
    failure) is also an empty-body 500 and is NEVER downgraded to
    "authenticated".

AC-8 ("the 200 body and the identity-constraint tests keep passing") is
covered by the pre-existing suites, which are re-run unchanged in assertion
terms — see test_product_read_api_contract.py and
test_product_read_output_boundary.py.

Everything here is synthetic: the verifier double compares a fixed token
literal and performs no token parsing, signature or key work. No database,
no audit, no AS.
"""

from __future__ import annotations

from typing import Any

import pytest
from fastapi.testclient import TestClient

from _product_read_auth_doubles import (
    AUTH_HEADERS,
    OTHER_TEST_TOKEN,
    TEST_CLIENT_ID,
    TEST_TOKEN,
    CountingProductReadRepository,
    SyntheticExplodingTokenVerifier,
    SyntheticFixedTokenVerifier,
    bearer_headers,
    repeated_authorization_headers,
)
from _www_authenticate_parser import parse_www_authenticate

from icpdf.api.app import create_app
from icpdf.api.auth import (
    CHALLENGE_INSUFFICIENT_SCOPE,
    CHALLENGE_INVALID_REQUEST,
    CHALLENGE_INVALID_TOKEN,
    CHALLENGE_MISSING_CREDENTIALS,
    MESSAGE_FORBIDDEN,
    MESSAGE_INVALID_REQUEST,
    MESSAGE_INVALID_TOKEN,
    MESSAGE_MISSING_CREDENTIALS,
    PRODUCT_READ_SCOPE,
    TokenInvalidError,
    VerifiedCaller,
)
from icpdf.api.models import (
    BrandStatus,
    IdentityStatus,
    MpnStatus,
    ProductReadResponse,
)
from icpdf.api.repository import ProductNotFoundError, ProductReadRepository

PRESENT_DOC_ID = "doc-synthetic-auth-present-001"
ABSENT_DOC_ID = "doc-synthetic-auth-absent-001"
DEBUG_MODES = pytest.mark.parametrize(
    "debug", [False, True], ids=["debug-off", "debug-on"]
)

LEAK_MARKER = "synthetic-verifier-internal-must-not-leak"

_FORM_CONTENT_TYPE = {"Content-Type": "application/x-www-form-urlencoded"}


def _legal_record(document_id: str) -> ProductReadResponse:
    return ProductReadResponse(
        uid=None,
        pbk1=None,
        brand="unbranded-raw-text-synthetic",
        mpn="unknown-mpn-synthetic",
        identity_status=IdentityStatus(
            brand_status=BrandStatus.PENDING_BRAND,
            mpn_status=MpnStatus.PENDING,
        ),
        document_id=document_id,
        document_version=None,
        normalizer_version="b5-min-v0.2",
    )


def _seeded_repository() -> CountingProductReadRepository:
    return CountingProductReadRepository({PRESENT_DOC_ID: _legal_record(PRESENT_DOC_ID)})


def _client(
    *,
    verifier: Any = None,
    repository: ProductReadRepository | None = None,
    debug: bool = False,
) -> tuple[TestClient, CountingProductReadRepository]:
    repo = repository if repository is not None else _seeded_repository()
    app = create_app(repo, token_verifier=verifier)
    app.debug = debug
    return TestClient(app, raise_server_exceptions=False), repo  # type: ignore[arg-type]


def _scoped_client() -> tuple[TestClient, CountingProductReadRepository]:
    return _client(verifier=SyntheticFixedTokenVerifier())


def _surface(response: Any) -> tuple[int, Any, dict[str, str]]:
    """Status, body-without-correlation_id and relevant headers.

    This is the contract v4 "比较口径" (§4): status code, every application
    body field except `correlation_id`, and the `WWW-Authenticate` value.
    """

    body: Any = None
    if response.content:
        body = response.json()
        if isinstance(body, dict) and isinstance(body.get("error"), dict):
            body = {
                "error": {
                    key: value
                    for key, value in body["error"].items()
                    if key != "correlation_id"
                }
            }
    headers = {
        key.lower(): value
        for key, value in response.headers.items()
        if key.lower() in {"www-authenticate", "content-type"}
    }
    return response.status_code, body, headers


def _challenge(response: Any) -> str | None:
    return response.headers.get("www-authenticate")


def _assert_no_challenge(response: Any) -> None:
    assert "www-authenticate" not in response.headers, (
        f"403(b) must not carry a challenge, got {response.headers.get('www-authenticate')!r}"
    )


def _error_body(response: Any) -> dict[str, Any]:
    body = response.json()
    assert set(body.keys()) == {"error"}
    assert set(body["error"].keys()) == {"code", "message", "correlation_id"}
    return body["error"]


# --------------------------------------------------------------------------
# AC-1: no authentication information at all
# --------------------------------------------------------------------------


@DEBUG_MODES
def test_ac1_no_credentials_returns_401_missing_credentials(debug: bool) -> None:
    client, repo = _client(verifier=SyntheticFixedTokenVerifier(), debug=debug)

    response = client.get(f"/product/read/{PRESENT_DOC_ID}")

    assert response.status_code == 401
    error = _error_body(response)
    assert error["code"] == "MISSING_CREDENTIALS"
    assert error["message"] == MESSAGE_MISSING_CREDENTIALS
    assert error["correlation_id"]
    assert _challenge(response) == CHALLENGE_MISSING_CREDENTIALS
    # RFC 6750 §3.1: a request with no credentials carries no `error` param.
    assert "error=" not in (_challenge(response) or "")
    assert "error_description" not in (_challenge(response) or "")
    assert repo.call_count == 0, "L1 failure must not reach the repository"


def test_ac1_missing_credentials_challenge_is_exactly_realm_only() -> None:
    client, _ = _scoped_client()

    response = client.get(f"/product/read/{PRESENT_DOC_ID}")

    challenges = parse_www_authenticate(_challenge(response) or "")
    assert len(challenges) == 1
    assert challenges[0].scheme.lower() == "bearer"
    assert challenges[0].as_dict() == {"realm": "dsbit-business-api"}


# --------------------------------------------------------------------------
# AC-2: syntactically valid Bearer, unusable token value — one single mapping
# --------------------------------------------------------------------------


class _ReasonedInvalidVerifier:
    """Raises `TokenInvalidError` carrying an internal reason string.

    The double cannot know why a token is bad, so the reason is supplied by
    the test. What matters is that no reason ever reaches the wire and that
    every reason produces one identical response.
    """

    def __init__(self, reason: str) -> None:
        self._reason = reason

    def verify(self, token: str, /) -> VerifiedCaller:
        raise TokenInvalidError(self._reason)


@DEBUG_MODES
def test_ac2_invalid_token_returns_401_invalid_token(debug: bool) -> None:
    client, repo = _client(verifier=SyntheticFixedTokenVerifier(), debug=debug)

    response = client.get(
        f"/product/read/{PRESENT_DOC_ID}", headers=bearer_headers(OTHER_TEST_TOKEN)
    )

    assert response.status_code == 401
    error = _error_body(response)
    assert error["code"] == "INVALID_TOKEN"
    assert error["message"] == MESSAGE_INVALID_TOKEN
    assert _challenge(response) == CHALLENGE_INVALID_TOKEN
    assert repo.call_count == 0, "L1 failure must not reach the repository"


@pytest.mark.parametrize(
    "reason",
    [
        "unknown-token",
        "signature-mismatch",
        "expired",
        "revoked",
        "audience-mismatch",
        "issuer-mismatch",
        "client-disabled",
    ],
)
def test_ac2_every_invalid_reason_maps_to_one_identical_response(reason: str) -> None:
    client, repo = _client(verifier=_ReasonedInvalidVerifier(reason))

    response = client.get(
        f"/product/read/{PRESENT_DOC_ID}", headers=bearer_headers(OTHER_TEST_TOKEN)
    )

    assert response.status_code == 401
    error = _error_body(response)
    assert error["code"] == "INVALID_TOKEN"
    assert error["message"] == MESSAGE_INVALID_TOKEN
    assert _challenge(response) == CHALLENGE_INVALID_TOKEN
    assert reason not in response.text
    assert reason not in "".join(response.headers.values())
    assert repo.call_count == 0


def test_ac2_invalid_reason_variants_are_byte_identical_modulo_correlation_id() -> None:
    surfaces = []
    for reason in ("expired", "revoked", "signature-mismatch"):
        client, _ = _client(verifier=_ReasonedInvalidVerifier(reason))
        response = client.get(
            f"/product/read/{PRESENT_DOC_ID}", headers=bearer_headers(OTHER_TEST_TOKEN)
        )
        surfaces.append(_surface(response))

    assert surfaces[0] == surfaces[1] == surfaces[2]


# --------------------------------------------------------------------------
# AC-3: authenticated but lacking the route scope -> 403(a)
# --------------------------------------------------------------------------


@DEBUG_MODES
def test_ac3_missing_scope_returns_403_with_insufficient_scope_challenge(
    debug: bool,
) -> None:
    client, repo = _client(
        verifier=SyntheticFixedTokenVerifier(scopes=frozenset()),
        debug=debug,
    )

    response = client.get(f"/product/read/{PRESENT_DOC_ID}", headers=AUTH_HEADERS)

    assert response.status_code == 403
    error = _error_body(response)
    assert error["code"] == "FORBIDDEN"
    assert error["message"] == MESSAGE_FORBIDDEN
    assert _challenge(response) == CHALLENGE_INSUFFICIENT_SCOPE
    assert repo.call_count == 0, "L2 failure must not reach the repository"


def test_ac3_insufficient_scope_challenge_params() -> None:
    client, _ = _client(verifier=SyntheticFixedTokenVerifier(scopes=frozenset()))

    response = client.get(f"/product/read/{PRESENT_DOC_ID}", headers=AUTH_HEADERS)

    challenges = parse_www_authenticate(_challenge(response) or "")
    assert len(challenges) == 1
    assert challenges[0].as_dict() == {
        "realm": "dsbit-business-api",
        "error": "insufficient_scope",
        "error_description": "The access token lacks the required scope.",
        "scope": PRODUCT_READ_SCOPE,
    }


# --------------------------------------------------------------------------
# AC-4: authenticated + scoped, rejected at the resource layer -> 403(b)
# --------------------------------------------------------------------------


class _ResourceDenyingRepository(ProductReadRepository):
    """Returns a record for one id and denies every other id at L3."""

    def __init__(self) -> None:
        self.call_count = 0

    def get_by_document_id(self, document_id: str) -> ProductReadResponse:
        self.call_count += 1
        raise ProductNotFoundError(document_id)


@DEBUG_MODES
def test_ac4_resource_layer_rejection_returns_403_without_challenge(debug: bool) -> None:
    repo = _ResourceDenyingRepository()
    client, _ = _client(verifier=SyntheticFixedTokenVerifier(), repository=repo, debug=debug)

    response = client.get(f"/product/read/{PRESENT_DOC_ID}", headers=AUTH_HEADERS)

    assert response.status_code == 403
    error = _error_body(response)
    assert error["code"] == "FORBIDDEN"
    assert error["message"] == MESSAGE_FORBIDDEN
    _assert_no_challenge(response)
    assert repo.call_count == 1, "L3 must actually be reached in the 403(b) case"


def test_ac4_not_found_and_resource_denial_are_indistinguishable() -> None:
    scoped, _ = _scoped_client()
    not_found = scoped.get(f"/product/read/{ABSENT_DOC_ID}", headers=AUTH_HEADERS)

    denying_repo = _ResourceDenyingRepository()
    denying_client, _ = _client(
        verifier=SyntheticFixedTokenVerifier(), repository=denying_repo
    )
    denied = denying_client.get(f"/product/read/{PRESENT_DOC_ID}", headers=AUTH_HEADERS)

    assert _surface(not_found) == _surface(denied)
    assert _challenge(not_found) is None
    assert _challenge(denied) is None


# --------------------------------------------------------------------------
# AC-5: anti-enumeration
# --------------------------------------------------------------------------


@pytest.mark.parametrize(
    "case_id,headers,expected_status",
    [
        ("no-credentials", {}, 401),
        ("invalid-token", bearer_headers(OTHER_TEST_TOKEN), 401),
    ],
)
def test_ac5i_response_does_not_depend_on_resource_existence(
    case_id: str, headers: dict[str, str], expected_status: int
) -> None:
    verifier = SyntheticFixedTokenVerifier()
    for document_id in (PRESENT_DOC_ID, ABSENT_DOC_ID):
        client, repo = _client(verifier=verifier)
        response = client.get(f"/product/read/{document_id}", headers=headers)
        assert response.status_code == expected_status, case_id
        assert repo.call_count == 0, f"{case_id}: repository must not be called"


def test_ac5i_scope_failure_does_not_depend_on_resource_existence() -> None:
    surfaces = []
    for document_id in (PRESENT_DOC_ID, ABSENT_DOC_ID):
        client, repo = _client(verifier=SyntheticFixedTokenVerifier(scopes=frozenset()))
        response = client.get(f"/product/read/{document_id}", headers=AUTH_HEADERS)
        assert repo.call_count == 0
        surfaces.append(_surface(response))

    assert surfaces[0] == surfaces[1]


def test_ac5ii_resource_denial_and_not_found_are_identical() -> None:
    # AC-5(ii) is the 403(b)-only version of AC-4's comparison.
    scoped, _ = _scoped_client()
    not_found = scoped.get(f"/product/read/{ABSENT_DOC_ID}", headers=AUTH_HEADERS)

    denying_client, _ = _client(
        verifier=SyntheticFixedTokenVerifier(), repository=_ResourceDenyingRepository()
    )
    denied = denying_client.get(f"/product/read/{PRESENT_DOC_ID}", headers=AUTH_HEADERS)

    assert _surface(not_found) == _surface(denied)


# --------------------------------------------------------------------------
# AC-6: no token / client_secret / client_id / reason text on the wire
# --------------------------------------------------------------------------


@DEBUG_MODES
@pytest.mark.parametrize(
    "headers",
    [{}, bearer_headers(OTHER_TEST_TOKEN)],
    ids=["missing", "invalid"],
)
def test_ac6_error_surfaces_carry_no_caller_identity(
    headers: dict[str, str], debug: bool
) -> None:
    client, _ = _client(verifier=SyntheticFixedTokenVerifier(), debug=debug)

    response = client.get(f"/product/read/{PRESENT_DOC_ID}", headers=headers)
    emitted = response.text + "".join(response.headers.values())

    assert TEST_TOKEN not in emitted
    assert OTHER_TEST_TOKEN not in emitted
    assert TEST_CLIENT_ID not in emitted


def test_ac6_scope_error_carries_no_caller_identity() -> None:
    client, _ = _client(verifier=SyntheticFixedTokenVerifier(scopes=frozenset()))

    response = client.get(f"/product/read/{PRESENT_DOC_ID}", headers=AUTH_HEADERS)

    assert TEST_CLIENT_ID not in response.text
    assert TEST_TOKEN not in (response.text + "".join(response.headers.values()))


# --------------------------------------------------------------------------
# AC-7: correlation_id presence and per-request generation
# --------------------------------------------------------------------------


@pytest.mark.parametrize("status", [400, 401, 403])
def test_ac7_correlation_id_is_present_on_every_contract_error(status: int) -> None:
    if status == 400:
        client, _ = _scoped_client()
        response = client.get(
            f"/product/read/{PRESENT_DOC_ID}", headers={"Authorization": "Bearer"}
        )
    elif status == 401:
        client, _ = _scoped_client()
        response = client.get(f"/product/read/{PRESENT_DOC_ID}")
    else:
        client, _ = _client(verifier=SyntheticFixedTokenVerifier(scopes=frozenset()))
        response = client.get(f"/product/read/{PRESENT_DOC_ID}", headers=AUTH_HEADERS)

    assert response.status_code == status
    correlation_id = _error_body(response)["correlation_id"]
    assert isinstance(correlation_id, str) and correlation_id


def test_ac7_consecutive_requests_do_not_reuse_a_correlation_id() -> None:
    client, _ = _scoped_client()

    seen = []
    for _ in range(10):
        response = client.get(f"/product/read/{PRESENT_DOC_ID}")
        seen.append(_error_body(response)["correlation_id"])

    assert len(set(seen)) == len(seen), "correlation_id must not be reused per request"
    assert all(value for value in seen)


# --------------------------------------------------------------------------
# AC-9: authentication scheme boundary
# --------------------------------------------------------------------------


@pytest.mark.parametrize(
    "raw_authorization",
    [None, "Basic dXNlcjpwYXNz"],
    ids=["no-header", "basic-scheme"],
)
def test_ac9_absent_or_non_bearer_scheme_is_401_missing_credentials(
    raw_authorization: str | None,
) -> None:
    client, repo = _scoped_client()
    headers = {} if raw_authorization is None else {"Authorization": raw_authorization}

    response = client.get(f"/product/read/{PRESENT_DOC_ID}", headers=headers)

    assert response.status_code == 401
    assert _error_body(response)["code"] == "MISSING_CREDENTIALS"
    assert _challenge(response) == CHALLENGE_MISSING_CREDENTIALS
    assert repo.call_count == 0


@pytest.mark.parametrize(
    "raw_authorization",
    ["Bearer", "Bearer ", "Bearer    ", "Bearer ab$c", "Bearer a b", "Bearer a, Bearer b"],
    ids=[
        "no-token",
        "one-space",
        "whitespace-only",
        "illegal-character",
        "two-tokens",
        "two-credentials",
    ],
)
def test_ac9_malformed_bearer_syntax_is_400_invalid_request(
    raw_authorization: str,
) -> None:
    client, repo = _scoped_client()

    response = client.get(
        f"/product/read/{PRESENT_DOC_ID}", headers={"Authorization": raw_authorization}
    )

    assert response.status_code == 400
    error = _error_body(response)
    assert error["code"] == "INVALID_REQUEST"
    assert error["message"] == MESSAGE_INVALID_REQUEST
    assert _challenge(response) == CHALLENGE_INVALID_REQUEST
    assert repo.call_count == 0


def test_ac9_extra_space_after_scheme_is_accepted() -> None:
    client, _ = _scoped_client()

    response = client.get(
        f"/product/read/{PRESENT_DOC_ID}", headers={"Authorization": f"Bearer   {TEST_TOKEN}"}
    )

    assert response.status_code == 200


# --------------------------------------------------------------------------
# AC-10: repeated / conflicting credentials
# --------------------------------------------------------------------------


def test_ac10_multiple_authorization_fields_are_rejected() -> None:
    client, repo = _scoped_client()

    response = client.get(
        f"/product/read/{PRESENT_DOC_ID}",
        headers=repeated_authorization_headers(TEST_TOKEN, OTHER_TEST_TOKEN),
    )

    assert response.status_code == 400
    assert _error_body(response)["code"] == "INVALID_REQUEST"
    assert repo.call_count == 0


def test_ac10_header_plus_query_parameter_is_rejected() -> None:
    client, repo = _scoped_client()

    response = client.get(
        f"/product/read/{PRESENT_DOC_ID}?access_token={OTHER_TEST_TOKEN}",
        headers=AUTH_HEADERS,
    )

    assert response.status_code == 400
    assert _error_body(response)["code"] == "INVALID_REQUEST"
    assert repo.call_count == 0


def test_ac10_query_parameter_only_is_rejected() -> None:
    client, repo = _scoped_client()

    response = client.get(f"/product/read/{PRESENT_DOC_ID}?access_token={TEST_TOKEN}")

    assert response.status_code == 400
    assert _error_body(response)["code"] == "INVALID_REQUEST"
    assert repo.call_count == 0


def test_ac10_repeated_query_parameter_is_rejected() -> None:
    client, repo = _scoped_client()

    response = client.get(
        f"/product/read/{PRESENT_DOC_ID}?access_token=a&access_token=b"
    )

    assert response.status_code == 400
    assert _error_body(response)["code"] == "INVALID_REQUEST"
    assert repo.call_count == 0


def test_ac10_form_body_only_is_rejected() -> None:
    client, repo = _scoped_client()

    response = client.request(
        "GET",
        f"/product/read/{PRESENT_DOC_ID}",
        content=f"access_token={TEST_TOKEN}".encode(),
        headers=_FORM_CONTENT_TYPE,
    )

    assert response.status_code == 400
    assert _error_body(response)["code"] == "INVALID_REQUEST"
    assert repo.call_count == 0


def test_ac10_header_plus_form_body_is_rejected() -> None:
    client, repo = _scoped_client()

    response = client.request(
        "GET",
        f"/product/read/{PRESENT_DOC_ID}",
        content=f"access_token={TEST_TOKEN}".encode(),
        headers={**_FORM_CONTENT_TYPE, **AUTH_HEADERS},
    )

    assert response.status_code == 400
    assert _error_body(response)["code"] == "INVALID_REQUEST"
    assert repo.call_count == 0


# --------------------------------------------------------------------------
# D3: a form body without a token is not itself an error
# --------------------------------------------------------------------------


def test_d3_form_body_without_token_is_not_treated_as_a_bad_request() -> None:
    client, _ = _scoped_client()

    response = client.request(
        "GET",
        f"/product/read/{PRESENT_DOC_ID}",
        content=b"unrelated=value",
        headers={**_FORM_CONTENT_TYPE, **AUTH_HEADERS},
    )

    assert response.status_code == 200


def test_d3_form_body_without_token_and_no_header_is_401_not_400() -> None:
    client, _ = _scoped_client()

    response = client.request(
        "GET",
        f"/product/read/{PRESENT_DOC_ID}",
        content=b"unrelated=value",
        headers=_FORM_CONTENT_TYPE,
    )

    assert response.status_code == 401
    assert _error_body(response)["code"] == "MISSING_CREDENTIALS"


def test_d3_non_urlencoded_body_is_ignored_by_the_classifier() -> None:
    client, _ = _scoped_client()

    response = client.request(
        "GET",
        f"/product/read/{PRESENT_DOC_ID}",
        content=b'{"access_token": "x"}',
        headers={"Content-Type": "application/json"},
    )

    # Not a transport §2.6 defines, so it carries no credentials -> 401,
    # never 400.
    assert response.status_code == 401
    assert _error_body(response)["code"] == "MISSING_CREDENTIALS"


# --------------------------------------------------------------------------
# AC-11: challenge header generated safely
# --------------------------------------------------------------------------


def _four_challenge_cases() -> list[tuple[str, Any]]:
    scoped, _ = _scoped_client()
    no_scope, _ = _client(verifier=SyntheticFixedTokenVerifier(scopes=frozenset()))
    return [
        (
            "400",
            scoped.get(
                f"/product/read/{PRESENT_DOC_ID}", headers={"Authorization": "Bearer"}
            ),
        ),
        ("401-missing", scoped.get(f"/product/read/{PRESENT_DOC_ID}")),
        (
            "401-invalid",
            scoped.get(
                f"/product/read/{PRESENT_DOC_ID}",
                headers=bearer_headers(OTHER_TEST_TOKEN),
            ),
        ),
        ("403a", no_scope.get(f"/product/read/{PRESENT_DOC_ID}", headers=AUTH_HEADERS)),
    ]


@pytest.mark.parametrize("case_id", ["400", "401-missing", "401-invalid", "403a"])
def test_ac11_challenge_parses_and_has_no_duplicate_or_control_characters(
    case_id: str,
) -> None:
    cases = {name: response for name, response in _four_challenge_cases()}
    response = cases[case_id]

    value = _challenge(response)
    assert value is not None
    assert "\r" not in value and "\n" not in value
    assert all(0x20 <= ord(char) <= 0x7E for char in value), "non printable ASCII"

    challenges = parse_www_authenticate(value)
    assert len(challenges) == 1, "exactly one Bearer challenge per response"
    assert challenges[0].scheme.lower() == "bearer"
    names = [name.lower() for name, _ in challenges[0].params]
    assert len(names) == len(set(names)), "duplicate parameter name"


@pytest.mark.parametrize(
    "document_id",
    [
        'doc"quoted',
        "doc,comma",
        "doc-with-crlf%0d%0a",
        "doc;param=1",
    ],
)
def test_ac11_request_input_never_reaches_the_challenge(document_id: str) -> None:
    client, _ = _scoped_client()

    response = client.get(f"/product/read/{document_id}")

    value = _challenge(response)
    assert value == CHALLENGE_MISSING_CREDENTIALS
    assert document_id not in value


# --------------------------------------------------------------------------
# AC-12: status / code / challenge matrix
# --------------------------------------------------------------------------


@pytest.mark.parametrize(
    "case_id,expected_status,expected_code,expected_challenge",
    [
        ("400", 400, "INVALID_REQUEST", CHALLENGE_INVALID_REQUEST),
        ("401-missing", 401, "MISSING_CREDENTIALS", CHALLENGE_MISSING_CREDENTIALS),
        ("401-invalid", 401, "INVALID_TOKEN", CHALLENGE_INVALID_TOKEN),
        ("403a", 403, "FORBIDDEN", CHALLENGE_INSUFFICIENT_SCOPE),
    ],
)
def test_ac12_status_code_and_challenge_matrix(
    case_id: str,
    expected_status: int,
    expected_code: str,
    expected_challenge: str,
) -> None:
    cases = {name: response for name, response in _four_challenge_cases()}
    response = cases[case_id]

    assert response.status_code == expected_status
    assert _error_body(response)["code"] == expected_code
    assert _challenge(response) == expected_challenge


def test_ac12_403b_has_no_challenge() -> None:
    client, _ = _scoped_client()

    response = client.get(f"/product/read/{ABSENT_DOC_ID}", headers=AUTH_HEADERS)

    assert response.status_code == 403
    assert _error_body(response)["code"] == "FORBIDDEN"
    _assert_no_challenge(response)


# --------------------------------------------------------------------------
# D2: unconfigured verifier is fail-closed (empty-body 500)
# --------------------------------------------------------------------------


@DEBUG_MODES
def test_d2_unconfigured_verifier_returns_empty_500_and_skips_repository(
    debug: bool,
) -> None:
    repo = _seeded_repository()
    app = create_app(repo)  # no verifier injected on purpose
    app.debug = debug
    client = TestClient(app, raise_server_exceptions=False)

    response = client.get(f"/product/read/{PRESENT_DOC_ID}", headers=AUTH_HEADERS)

    assert response.status_code == 500
    assert response.status_code != 401, "an unconfigured verifier is not a 401"
    assert response.status_code != 200
    assert response.text == ""
    assert response.content == b""
    assert repo.call_count == 0, "fail-closed must not consult the repository"


def test_d2_unconfigured_verifier_denies_even_without_credentials() -> None:
    repo = _seeded_repository()
    client = TestClient(create_app(repo), raise_server_exceptions=False)

    response = client.get(f"/product/read/{PRESENT_DOC_ID}")

    assert response.status_code == 500
    assert response.text == ""
    assert repo.call_count == 0


# --------------------------------------------------------------------------
# Verifier implementation failure is never a pass
# --------------------------------------------------------------------------


@DEBUG_MODES
@pytest.mark.parametrize(
    "exc",
    [
        RuntimeError(f"verifier failed: {LEAK_MARKER}"),
        KeyError(LEAK_MARKER),
        ValueError(f"bad verifier state: {LEAK_MARKER}"),
    ],
    ids=["runtime-error", "key-error", "value-error"],
)
def test_verifier_exception_returns_empty_500_never_200(exc: BaseException, debug: bool) -> None:
    verifier = SyntheticExplodingTokenVerifier(exc)
    client, repo = _client(verifier=verifier, debug=debug)

    response = client.get(f"/product/read/{PRESENT_DOC_ID}", headers=AUTH_HEADERS)

    assert response.status_code == 500
    assert response.status_code != 200, "a verifier failure must never authenticate"
    assert response.text == ""
    assert response.content == b""
    assert LEAK_MARKER not in response.text
    assert repo.call_count == 0


def test_verifier_exception_is_not_downgraded_to_401() -> None:
    verifier = SyntheticExplodingTokenVerifier(RuntimeError(LEAK_MARKER))
    client, _ = _client(verifier=verifier)

    response = client.get(f"/product/read/{PRESENT_DOC_ID}", headers=AUTH_HEADERS)

    assert response.status_code == 500
    assert "www-authenticate" not in response.headers


# --------------------------------------------------------------------------
# D3: the repository call must leave the event loop
# --------------------------------------------------------------------------


class _LoopProbeRepository(ProductReadRepository):
    """Records whether a running asyncio loop existed during the call."""

    def __init__(self) -> None:
        self.loop_was_running: bool | None = None

    def get_by_document_id(self, document_id: str) -> ProductReadResponse:
        import asyncio

        try:
            asyncio.get_running_loop()
        except RuntimeError:
            self.loop_was_running = False
        else:
            self.loop_was_running = True
        return _legal_record(document_id)


def test_d3_repository_runs_in_a_worker_thread_not_on_the_event_loop() -> None:
    repo = _LoopProbeRepository()
    app = create_app(repo, token_verifier=SyntheticFixedTokenVerifier())
    client = TestClient(app, raise_server_exceptions=False)

    response = client.get(f"/product/read/{PRESENT_DOC_ID}", headers=AUTH_HEADERS)

    assert response.status_code == 200
    # A threadpool worker has no running event loop; the route does.
    assert repo.loop_was_running is False


# --------------------------------------------------------------------------
# Authorization still reaches the 200 path unchanged
# --------------------------------------------------------------------------


def test_authenticated_and_scoped_request_still_returns_the_contract_200() -> None:
    client, repo = _scoped_client()

    response = client.get(f"/product/read/{PRESENT_DOC_ID}", headers=AUTH_HEADERS)

    assert response.status_code == 200
    assert repo.call_count == 1
    body = response.json()
    assert set(body.keys()) == {
        "uid",
        "pbk1",
        "brand",
        "mpn",
        "identity_status",
        "document_id",
        "document_version",
        "normalizer_version",
    }
    assert "www-authenticate" not in response.headers


# --------------------------------------------------------------------------
# M1 / M1': outer OWS is removed first; the separator itself must be 1*SP
# --------------------------------------------------------------------------
#
# RFC 6750 §2.1 is `credentials = "Bearer" 1*SP b64token`: the separator is
# SP only. RFC 9110 §5.5 puts SP/HTAB at the two ends of a field value
# OUTSIDE the field value, so those are removed before parsing (M1'); what is
# left is then read verbatim, and a HTAB separator is never repaired into a
# SP one.
#
# The values below reach the app exactly as written: `TestClient` goes through
# httpx's ASGI transport, which has no HTTP parser. Measured on real uvicorn,
# the parsers disagree at the trailing end (httptools keeps trailing OWS, h11
# strips it), so the test double is the stricter of the three and the
# classifier has to do the §5.5 removal itself.


@pytest.mark.parametrize(
    "raw_authorization",
    [
        f"Bearer\t{TEST_TOKEN}",
        f"Bearer \t{TEST_TOKEN}",
    ],
    ids=[
        "htab-separator",
        "sp-then-htab",
    ],
)
def test_m1_non_sp_separator_is_400(
    raw_authorization: str,
) -> None:
    client, repo = _scoped_client()

    response = client.get(
        f"/product/read/{PRESENT_DOC_ID}", headers={"Authorization": raw_authorization}
    )

    assert response.status_code == 400, (
        f"Authorization={raw_authorization!r} must not be repaired into a "
        f"well-formed credential; got {response.status_code}"
    )
    assert _error_body(response)["code"] == "INVALID_REQUEST"
    assert _challenge(response) == CHALLENGE_INVALID_REQUEST
    assert repo.call_count == 0


@pytest.mark.parametrize(
    "raw_authorization",
    [
        f" Bearer {TEST_TOKEN}",
        f"Bearer {TEST_TOKEN} ",
        f"Bearer {TEST_TOKEN}\t",
        f"\tBearer {TEST_TOKEN}",
        f"  Bearer {TEST_TOKEN}  ",
    ],
    ids=[
        "leading-sp",
        "trailing-sp",
        "trailing-htab",
        "leading-htab",
        "both-ends",
    ],
)
def test_m1_outer_ows_is_removed_before_parsing(raw_authorization: str) -> None:
    """M1': SP / HTAB at the two ends of the field value are not part of it.

    RFC 9110 §5.5 defines OWS around a field value; RFC 9112 §5.1 is why it
    may be present. Removing it must leave the credential untouched — so
    these authenticate normally (200, repository reached), and the only thing
    that changed is the OWS. Note that this is *not* a repair of the
    separator: the `Bearer\tTOKEN` cases above stay 400.
    """

    client, repo = _scoped_client()

    response = client.get(
        f"/product/read/{PRESENT_DOC_ID}", headers={"Authorization": raw_authorization}
    )

    assert response.status_code == 200, (
        f"Authorization={raw_authorization!r} carries outer OWS only and must "
        f"authenticate; got {response.status_code}"
    )
    assert repo.call_count == 1


def test_m1_scheme_and_token_without_any_separator_is_401_not_400() -> None:
    """`BearerTOKEN` has no separator to repair — but it is not `Bearer`.

    Per RFC 9110 the whole value is one `token`, so the auth-scheme is
    `BearerTOKEN...`, which simply is not the Bearer scheme: §2.6 treats a
    non-Bearer scheme as "no usable Bearer information" (401), exactly like
    `Basic ...`. The malformed case is the bare `Bearer` with no token at
    all, which is covered by the AC-9 syntax table.
    """

    client, repo = _scoped_client()

    response = client.get(
        f"/product/read/{PRESENT_DOC_ID}",
        headers={"Authorization": f"Bearer{TEST_TOKEN}"},
    )

    assert response.status_code == 401
    assert _error_body(response)["code"] == "MISSING_CREDENTIALS"
    assert _challenge(response) == CHALLENGE_MISSING_CREDENTIALS
    assert repo.call_count == 0


def test_m1_multiple_sp_after_scheme_is_still_accepted() -> None:
    client, repo = _scoped_client()

    response = client.get(
        f"/product/read/{PRESENT_DOC_ID}",
        headers={"Authorization": f"Bearer    {TEST_TOKEN}"},
    )

    assert response.status_code == 200
    assert repo.call_count == 1


def test_m1_non_bearer_scheme_stays_401_even_with_htab_separator() -> None:
    client, repo = _scoped_client()

    response = client.get(
        f"/product/read/{PRESENT_DOC_ID}",
        headers={"Authorization": f"Basic\t{TEST_TOKEN}"},
    )

    # A non-Bearer scheme is "no usable Bearer information" (§2.6), which is
    # a 401 — the separator rule never turns it into a 400.
    assert response.status_code == 401
    assert _error_body(response)["code"] == "MISSING_CREDENTIALS"
    assert repo.call_count == 0


# --------------------------------------------------------------------------
# M2 / M2': AC-5(i) over the 400 shapes covered here (a named list, not "all")
# --------------------------------------------------------------------------
#
# AC-5(i): the response must not vary with whether the target resource
# exists, and the repository must not be consulted on any rejection path.
# Each shape below is sent twice — once for an existing document id, once
# for an absent one — and the two surfaces must be identical except for
# `correlation_id`.
#
# This is NOT a claim of covering every 400 the contract can produce. The
# shapes enumerated here are:
#   1. htab-separator             Bearer + HTAB instead of SP
#   2. bearer-without-token       `Bearer` + separators, no credential
#   3. duplicate-authorization    two Authorization fields
#   4. invalid-character          `$` inside the credential
#   5. inner-second-token         a second token after the credential
#   6. comma-separated-credentials  several credentials inside ONE field
#   7. header-plus-query          Authorization + `access_token` query
#   8. query-only                 `access_token` query only
#   9. repeated-query             two `access_token` query parameters
#  10. form-only                  urlencoded `access_token` body only
#  11. header-plus-form           Authorization + urlencoded body
#  12. undecodable-form           urlencoded body that is not UTF-8 (G1)


def _request_shape_400_cases() -> list[tuple[str, Any]]:
    """One sender per covered 400 shape: `send(client, document_id)`."""

    def _htab_separator(client: TestClient, document_id: str) -> Any:
        return client.get(
            f"/product/read/{document_id}",
            headers={"Authorization": f"Bearer\t{TEST_TOKEN}"},
        )

    def _bearer_without_token(client: TestClient, document_id: str) -> Any:
        return client.get(
            f"/product/read/{document_id}", headers={"Authorization": "Bearer  "}
        )

    def _duplicate_authorization(client: TestClient, document_id: str) -> Any:
        return client.get(
            f"/product/read/{document_id}",
            headers=repeated_authorization_headers(TEST_TOKEN, OTHER_TEST_TOKEN),
        )

    def _invalid_character(client: TestClient, document_id: str) -> Any:
        # `$` is a token character but not a b64token character (RFC 6750
        # §2.1: ALPHA / DIGIT / "-" / "." / "_" / "~" / "+" / "/" / "=").
        return client.get(
            f"/product/read/{document_id}",
            headers={"Authorization": f"Bearer {TEST_TOKEN}$c"},
        )

    def _inner_second_token(client: TestClient, document_id: str) -> Any:
        return client.get(
            f"/product/read/{document_id}",
            headers={"Authorization": f"Bearer {TEST_TOKEN} b"},
        )

    def _comma_separated_credentials(
        client: TestClient, document_id: str
    ) -> Any:
        # Several credentials inside ONE field value — a different shape from
        # two Authorization fields, and it must reach the same 400.
        return client.get(
            f"/product/read/{document_id}",
            headers={
                "Authorization": f"Bearer {TEST_TOKEN}, Bearer {OTHER_TEST_TOKEN}"
            },
        )

    def _header_plus_query(client: TestClient, document_id: str) -> Any:
        return client.get(
            f"/product/read/{document_id}?access_token={OTHER_TEST_TOKEN}",
            headers=AUTH_HEADERS,
        )

    def _query_only(client: TestClient, document_id: str) -> Any:
        return client.get(f"/product/read/{document_id}?access_token={TEST_TOKEN}")

    def _repeated_query(client: TestClient, document_id: str) -> Any:
        return client.get(
            f"/product/read/{document_id}?access_token=a&access_token=b"
        )

    def _form_only(client: TestClient, document_id: str) -> Any:
        return client.request(
            "GET",
            f"/product/read/{document_id}",
            content=f"access_token={TEST_TOKEN}".encode(),
            headers=_FORM_CONTENT_TYPE,
        )

    def _header_plus_form(client: TestClient, document_id: str) -> Any:
        return client.request(
            "GET",
            f"/product/read/{document_id}",
            content=f"access_token={TEST_TOKEN}".encode(),
            headers={**_FORM_CONTENT_TYPE, **AUTH_HEADERS},
        )

    def _undecodable_form(client: TestClient, document_id: str) -> Any:
        # G1: urlencoded body that is not valid UTF-8. Sent with a valid
        # Bearer header on purpose — the body still cannot be shown to be
        # token-free, so the request is malformed either way.
        return client.request(
            "GET",
            f"/product/read/{document_id}",
            content=b"access_token=\xff\xfe\x80",
            headers={**_FORM_CONTENT_TYPE, **AUTH_HEADERS},
        )

    cases = [
        ("htab-separator", _htab_separator),
        ("bearer-without-token", _bearer_without_token),
        ("duplicate-authorization", _duplicate_authorization),
        ("invalid-character", _invalid_character),
        ("inner-second-token", _inner_second_token),
        ("comma-separated-credentials", _comma_separated_credentials),
        ("header-plus-query", _header_plus_query),
        ("query-only", _query_only),
        ("repeated-query", _repeated_query),
        ("form-only", _form_only),
        ("header-plus-form", _header_plus_form),
        ("undecodable-form", _undecodable_form),
    ]
    return cases


@pytest.mark.parametrize(
    "shape, send",
    _request_shape_400_cases(),
    ids=[shape for shape, _ in _request_shape_400_cases()],
)
@DEBUG_MODES
def test_m2_covered_400_shapes_are_identical_regardless_of_resource_existence(
    shape: str, send: Any, debug: bool
) -> None:
    """Each of the 12 shapes listed above, for present and absent resources."""

    client, repo = _client(verifier=SyntheticFixedTokenVerifier(), debug=debug)

    present = _surface(send(client, PRESENT_DOC_ID))
    absent = _surface(send(client, ABSENT_DOC_ID))

    assert present == absent, (
        f"{shape}: the 400 response depends on whether the resource exists "
        f"(present={present!r}, absent={absent!r})"
    )
    status, body, headers = present
    assert status == 400
    assert body == {
        "error": {
            "code": "INVALID_REQUEST",
            "message": MESSAGE_INVALID_REQUEST,
        }
    }
    assert headers["www-authenticate"] == CHALLENGE_INVALID_REQUEST
    assert repo.call_count == 0, (
        f"{shape}: the repository must not be consulted before the 400"
    )


# --------------------------------------------------------------------------
# M3: the form media type is matched exactly, never by prefix
# --------------------------------------------------------------------------


@pytest.mark.parametrize(
    "content_type",
    [
        "application/x-www-form-urlencoded-evil",
        "application/x-www-form-urlencodedx",
        "text/plain",
        "application/json",
    ],
    ids=["suffix-evil", "suffix-x", "text-plain", "json"],
)
def test_m3_non_matching_media_type_body_is_not_a_form_transport(
    content_type: str,
) -> None:
    client, repo = _scoped_client()

    response = client.request(
        "GET",
        f"/product/read/{PRESENT_DOC_ID}",
        content=f"access_token={OTHER_TEST_TOKEN}".encode(),
        headers={"Content-Type": content_type, **AUTH_HEADERS},
    )

    # The body is not an accepted transport, so it is ignored (D3) and the
    # valid Authorization header wins. A prefix match would have made this
    # a 400 "conflicting transports".
    assert response.status_code == 200
    assert repo.call_count == 1


@pytest.mark.parametrize(
    "content_type",
    [
        "application/x-www-form-urlencoded",
        "application/x-www-form-urlencoded; charset=utf-8",
        "Application/X-WWW-Form-URLEncoded",
        "  application/x-www-form-urlencoded  ",
    ],
    ids=["bare", "charset-param", "upper-case", "surrounding-space"],
)
def test_m3_exact_media_type_with_parameters_or_case_is_a_form_transport(
    content_type: str,
) -> None:
    client, repo = _scoped_client()

    response = client.request(
        "GET",
        f"/product/read/{PRESENT_DOC_ID}",
        content=f"access_token={OTHER_TEST_TOKEN}".encode(),
        headers={"Content-Type": content_type, **AUTH_HEADERS},
    )

    assert response.status_code == 400
    assert _error_body(response)["code"] == "INVALID_REQUEST"
    assert repo.call_count == 0


# --------------------------------------------------------------------------
# G1: an undecodable urlencoded body is a 400, not an internal error
# --------------------------------------------------------------------------


@DEBUG_MODES
@pytest.mark.parametrize(
    "with_header",
    [True, False],
    ids=["with-bearer-header", "without-header"],
)
def test_g1_non_utf8_urlencoded_body_is_400_not_500(
    with_header: bool, debug: bool
) -> None:
    client, repo = _client(verifier=SyntheticFixedTokenVerifier(), debug=debug)
    headers = dict(_FORM_CONTENT_TYPE)
    if with_header:
        headers.update(AUTH_HEADERS)

    response = client.request(
        "GET",
        f"/product/read/{PRESENT_DOC_ID}",
        content=b"access_token=\xff\xfe\x80",
        headers=headers,
    )

    assert response.status_code == 400, (
        "an undecodable urlencoded body is a malformed request (G1), "
        f"not an internal error; got {response.status_code}"
    )
    assert response.status_code != 500
    assert response.text != ""
    assert _error_body(response)["code"] == "INVALID_REQUEST"
    assert _challenge(response) == CHALLENGE_INVALID_REQUEST
    assert repo.call_count == 0


def test_g1_undecodable_body_does_not_leak_decoder_detail() -> None:
    client, _ = _scoped_client()

    response = client.request(
        "GET",
        f"/product/read/{PRESENT_DOC_ID}",
        content=b"access_token=\xff",
        headers={**_FORM_CONTENT_TYPE, **AUTH_HEADERS},
    )

    assert response.status_code == 400
    for fragment in ("codec", "utf-8", "UnicodeDecodeError", "Traceback", "0xff"):
        assert fragment not in response.text


# --------------------------------------------------------------------------
# G2: a 403 body-construction failure still yields the empty-body 500
# --------------------------------------------------------------------------
#
# 403(a) and 403(b) build their response INSIDE an `except` clause. An
# exception raised there is not caught by the sibling clauses, so without
# `_contract_error_or_internal` it would reach Starlette's error layer — a
# traceback body when `app.debug` is True. These tests fail loudly if that
# protection is removed.


@DEBUG_MODES
@pytest.mark.parametrize(
    "branch",
    ["scope-insufficient", "resource-not-found"],
    ids=["403a-scope", "403b-not-found"],
)
def test_g2_403_construction_failure_returns_empty_500(
    branch: str, debug: bool, monkeypatch: pytest.MonkeyPatch
) -> None:
    import icpdf.api.handlers as handlers_module

    def _explode(**kwargs: object) -> Any:
        raise RuntimeError(f"contract error construction failed: {LEAK_MARKER}")

    monkeypatch.setattr(handlers_module, "_contract_error_response", _explode)

    if branch == "scope-insufficient":
        verifier = SyntheticFixedTokenVerifier(scopes=frozenset())
        document_id = PRESENT_DOC_ID
    else:
        verifier = SyntheticFixedTokenVerifier(scopes=frozenset({PRODUCT_READ_SCOPE}))
        document_id = ABSENT_DOC_ID

    client, repo = _client(verifier=verifier, debug=debug)

    response = client.get(f"/product/read/{document_id}", headers=AUTH_HEADERS)

    assert response.status_code == 500
    assert response.content == b"", (
        f"{branch}: expected the empty-body 500 fallback, got {response.text!r}"
    )
    assert LEAK_MARKER not in response.text
    assert "Traceback" not in response.text
    assert "RuntimeError" not in response.text
    assert "www-authenticate" not in response.headers
    # 403(a) never reaches the repository; 403(b) is the repository's own
    # rejection, so it was consulted exactly once.
    assert repo.call_count == (0 if branch == "scope-insufficient" else 1)


@DEBUG_MODES
def test_g2_403_construction_is_used_on_the_happy_rejection_paths(
    debug: bool, monkeypatch: pytest.MonkeyPatch
) -> None:
    """Guard against the wrapper being bypassed: the normal 403s still carry
    the contract body, so the fallback above is a fallback and not a
    replacement."""

    import icpdf.api.handlers as handlers_module

    seen: list[dict[str, object]] = []
    original = handlers_module._contract_error_response

    def _recording(**kwargs: object) -> Any:
        seen.append(dict(kwargs))
        return original(**kwargs)  # type: ignore[arg-type]

    monkeypatch.setattr(handlers_module, "_contract_error_response", _recording)

    client, _ = _client(
        verifier=SyntheticFixedTokenVerifier(scopes=frozenset()), debug=debug
    )

    response = client.get(f"/product/read/{PRESENT_DOC_ID}", headers=AUTH_HEADERS)

    assert response.status_code == 403
    assert _error_body(response)["code"] == "FORBIDDEN"
    assert _challenge(response) == CHALLENGE_INSUFFICIENT_SCOPE
    assert [entry["status_code"] for entry in seen] == [403]
