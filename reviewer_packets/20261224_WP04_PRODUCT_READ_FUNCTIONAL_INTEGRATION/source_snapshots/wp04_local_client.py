#!/usr/bin/env python3
"""Minimal local-only HTTP client for product.read (WP-04).

This client is for local synthetic integration verification only. It only
accepts loopback base URLs, never logs the Bearer token or document id,
and converts transport failures into sanitized errors.
"""

from __future__ import annotations

import logging
import time
from dataclasses import dataclass
from typing import Any
from urllib.parse import quote, urlsplit

import httpx

logger = logging.getLogger("icpdf.wp04.client")

_LOOPBACK_HOSTS = frozenset({"127.0.0.1", "localhost", "::1"})
_SUCCESS_KEYS = frozenset(
    {
        "uid",
        "pbk1",
        "brand",
        "mpn",
        "identity_status",
        "document_id",
        "document_version",
        "normalizer_version",
    }
)
_ERROR_KEYS = frozenset({"code", "message", "correlation_id"})


class ProductReadClientError(RuntimeError):
    """Base class for sanitized client failures."""


class ProductReadTransportError(ProductReadClientError):
    """Timeout or connection failure; message contains no URL/token/data."""


class ProductReadProtocolError(ProductReadClientError):
    """Unexpected HTTP body shape; message contains no response payload."""


@dataclass(frozen=True)
class ProductReadClientResponse:
    status_code: int
    body: dict[str, Any] | None
    error_code: str | None
    error_message: str | None
    correlation_id: str | None
    www_authenticate: str | None

    @property
    def ok(self) -> bool:
        return self.status_code == 200 and self.body is not None


class ProductReadClient:
    """Standard HTTP client for the local loopback product.read service."""

    def __init__(
        self,
        base_url: str,
        *,
        token: str | None = None,
        timeout: float = 5.0,
    ) -> None:
        self._base_url = _validate_loopback_base_url(base_url)
        if token is not None and not isinstance(token, str):
            raise ValueError("token must be a string or None")
        if token == "":
            raise ValueError("token must be non-empty when provided")
        self._token = token
        self._timeout = float(timeout)
        if self._timeout <= 0:
            raise ValueError("timeout must be positive")
        self._client = httpx.Client(
            base_url=self._base_url,
            timeout=self._timeout,
            trust_env=False,
            follow_redirects=False,
        )

    @property
    def base_url(self) -> str:
        return self._base_url

    def __repr__(self) -> str:
        token_state = "<redacted>" if self._token is not None else "<none>"
        return (
            f"ProductReadClient(base_url={self._base_url!r}, "
            f"token={token_state}, timeout={self._timeout})"
        )

    def close(self) -> None:
        self._client.close()

    def __enter__(self) -> "ProductReadClient":
        return self

    def __exit__(self, *_exc: object) -> None:
        self.close()

    def read_product(self, document_id: str) -> ProductReadClientResponse:
        if not isinstance(document_id, str) or not document_id:
            raise ValueError("document_id must be a non-empty string")
        headers = {}
        if self._token is not None:
            headers["Authorization"] = f"Bearer {self._token}"
        path = f"/product/read/{quote(document_id, safe='')}"
        started = time.monotonic()
        try:
            response = self._client.get(path, headers=headers)
        except httpx.TimeoutException:
            logger.warning(
                "product.read client request failed category=timeout elapsed_ms=%d",
                int((time.monotonic() - started) * 1000),
            )
            raise ProductReadTransportError("product.read request timed out") from None
        except httpx.HTTPError:
            logger.warning(
                "product.read client request failed category=connection elapsed_ms=%d",
                int((time.monotonic() - started) * 1000),
            )
            raise ProductReadTransportError(
                "product.read service unavailable"
            ) from None

        parsed = self._parse_response(response, requested_document_id=document_id)
        logger.info(
            "product.read client response status=%d correlation_id=%s",
            parsed.status_code,
            parsed.correlation_id or "-",
        )
        return parsed

    @staticmethod
    def _parse_response(
        response: httpx.Response, *, requested_document_id: str
    ) -> ProductReadClientResponse:
        status = response.status_code
        content_type = response.headers.get("content-type", "")
        data: Any = None
        if response.content:
            if "json" in content_type.lower():
                try:
                    data = response.json()
                except ValueError:
                    raise ProductReadProtocolError(
                        "product.read response was not valid JSON"
                    ) from None
            else:
                # Non-JSON bodies (for example framework 404 pages) are not
                # exposed in structured error fields.
                data = None

        if status == 200:
            if not isinstance(data, dict):
                raise ProductReadProtocolError(
                    "product.read 200 response was not a JSON object"
                )
            if set(data.keys()) != _SUCCESS_KEYS:
                raise ProductReadProtocolError(
                    "product.read 200 response did not match the frozen v3 field set"
                )
            identity = data.get("identity_status")
            if not isinstance(identity, dict) or set(identity.keys()) != {
                "brand_status",
                "mpn_status",
            }:
                raise ProductReadProtocolError(
                    "product.read 200 identity_status shape was invalid"
                )
            if data.get("document_id") != requested_document_id:
                raise ProductReadProtocolError(
                    "product.read 200 response document_id did not match request"
                )
            return ProductReadClientResponse(
                status_code=status,
                body=data,
                error_code=None,
                error_message=None,
                correlation_id=None,
                www_authenticate=response.headers.get("www-authenticate"),
            )

        error_code = None
        error_message = None
        correlation_id = None
        if status in {400, 401, 403}:
            if not isinstance(data, dict) or set(data.keys()) != {"error"}:
                raise ProductReadProtocolError(
                    "product.read contract error body was malformed"
                )
            error = data.get("error")
            if not isinstance(error, dict) or set(error.keys()) != _ERROR_KEYS:
                raise ProductReadProtocolError(
                    "product.read contract error detail was malformed"
                )
            if not all(
                isinstance(error.get(k), str) and error.get(k)
                for k in ("code", "message", "correlation_id")
            ):
                raise ProductReadProtocolError(
                    "product.read contract error fields were invalid"
                )
            error_code = error["code"]
            error_message = error["message"]
            correlation_id = error["correlation_id"]
        elif isinstance(data, dict):
            # Non-contract statuses (404 framework route mismatch, empty 500,
            # etc.) are returned as-is without inventing error fields.
            raw_error = data.get("error")
            if isinstance(raw_error, dict):
                code = raw_error.get("code")
                message = raw_error.get("message")
                corr = raw_error.get("correlation_id")
                if isinstance(code, str):
                    error_code = code
                if isinstance(message, str):
                    error_message = message
                if isinstance(corr, str):
                    correlation_id = corr

        return ProductReadClientResponse(
            status_code=status,
            body=data if isinstance(data, dict) else None,
            error_code=error_code,
            error_message=error_message,
            correlation_id=correlation_id,
            www_authenticate=response.headers.get("www-authenticate"),
        )


def _validate_loopback_base_url(base_url: str) -> str:
    if not isinstance(base_url, str) or not base_url.strip():
        raise ValueError("base_url must be a non-empty local loopback URL")
    parsed = urlsplit(base_url.strip())
    if parsed.scheme not in {"http", "https"}:
        raise ValueError("base_url must use http or https")
    if parsed.username is not None or parsed.password is not None:
        raise ValueError("base_url must not contain credentials")
    hostname = (parsed.hostname or "").lower()
    if hostname not in _LOOPBACK_HOSTS:
        raise ValueError("base_url host must be a loopback address")
    if parsed.port is None:
        raise ValueError("base_url must include an explicit port")
    if parsed.path not in {"", "/"} or parsed.query or parsed.fragment:
        raise ValueError("base_url must not include path, query, or fragment")
    return f"{parsed.scheme}://{parsed.netloc}"