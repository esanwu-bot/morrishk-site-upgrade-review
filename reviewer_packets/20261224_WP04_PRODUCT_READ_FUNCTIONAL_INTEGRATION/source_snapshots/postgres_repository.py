"""Real PostgreSQL read-only repository for product.read.

The repository reads the minimal Stage A-aligned schema in
`migrations/001_product_read_schema.sql`. Every request runs in a READ ONLY
transaction so the product.read path cannot write. All tests and local
verification use a dedicated, synthetic-only database on 127.0.0.1.
"""

from __future__ import annotations

from typing import Any

import psycopg
from psycopg.conninfo import conninfo_to_dict

from icpdf.api.models import IdentityStatus, ProductReadResponse
from icpdf.api.repository import (
    ProductNotFoundError,
    ProductReadAmbiguityError,
    ProductReadRepository,
)

_LOCAL_TEST_DATABASE_NAME = "icpdf_wp02_test"
_LOOPBACK_HOSTS = frozenset({"127.0.0.1", "localhost", "::1"})
_LOOPBACK_HOSTADDRS = frozenset({"127.0.0.1", "::1"})

_READ_QUERY = """
SELECT d.document_id,
       i.product_uid,
       i.pbk1,
       i.brand_norm,
       i.mpn_norm,
       i.brand_status,
       i.mpn_status,
       d.document_version,
       d.normalizer_version
FROM product_read.product_documents AS d
JOIN product_read.product_identities AS i
  ON i.product_uid = d.product_uid
WHERE d.document_id = %s
UNION ALL
SELECT p.source_document_id,
       NULL AS product_uid,
       NULL AS pbk1,
       p.brand,
       p.mpn,
       p.brand_status,
       p.mpn_status,
       p.document_version,
       p.normalizer_version
FROM product_read.pending_product_records AS p
WHERE p.source_document_id = %s
LIMIT 2
"""


def _is_all_loopback(value: str, allowed: frozenset[str]) -> bool:
    parts = [part.strip().lower() for part in value.split(",")]
    return bool(parts) and all(part in allowed for part in parts)


def validate_database_url(database_url: str) -> None:
    """Enforce the WP-02 local-only PostgreSQL connection boundary.

    The standalone service is authorized only against the isolated synthetic
    database on the local loopback interface. Prefix checks alone are not
    enough: libpq also accepts host/hostaddr/service parameters in the URL
    query string, so the parsed connection parameters are validated too.
    Error messages are deliberately fixed strings and never include the URL,
    which may contain credentials.
    """

    if not isinstance(database_url, str) or not database_url.strip():
        raise ValueError("database URL must be a non-empty string")
    if not (
        database_url.startswith("postgresql://")
        or database_url.startswith("postgres://")
    ):
        raise ValueError("database URL must use the postgresql:// scheme")

    try:
        params = conninfo_to_dict(database_url)
    except Exception:
        raise ValueError("database URL is not a valid PostgreSQL connection URI") from None

    if "service" in params:
        raise ValueError("database URL must not use the service parameter")

    host = params.get("host")
    hostaddr = params.get("hostaddr")
    if host is None and hostaddr is None:
        raise ValueError("database URL must specify a loopback host")
    if host is not None and not _is_all_loopback(host, _LOOPBACK_HOSTS):
        raise ValueError("database host must be a loopback address")
    if hostaddr is not None and not _is_all_loopback(hostaddr, _LOOPBACK_HOSTADDRS):
        raise ValueError("database hostaddr must be a loopback address")
    if params.get("dbname") != _LOCAL_TEST_DATABASE_NAME:
        raise ValueError(
            f"database name must be the isolated local test database {_LOCAL_TEST_DATABASE_NAME}"
        )


class PostgresProductReadRepository(ProductReadRepository):
    """Read `ProductReadResponse` rows from the isolated PostgreSQL schema."""

    def __init__(self, database_url: str, *, connect_timeout: int = 5) -> None:
        validate_database_url(database_url)
        self._database_url = database_url
        self._connect_timeout = int(connect_timeout)

    def get_by_document_id(self, document_id: str) -> ProductReadResponse:
        with psycopg.connect(
            self._database_url,
            connect_timeout=self._connect_timeout,
        ) as connection:
            with connection.transaction():
                connection.execute("SET TRANSACTION READ ONLY")
                rows = connection.execute(
                    _READ_QUERY, (document_id, document_id)
                ).fetchall()
        if not rows:
            raise ProductNotFoundError(document_id)
        if len(rows) > 1:
            # WP-04: a document_id present in both storage paths is ambiguous.
            # Never pick an arbitrary row or expose either product identity.
            raise ProductReadAmbiguityError(
                "multiple product.read records match the requested document"
            )
        return self._row_to_response(rows[0])

    @staticmethod
    def _row_to_response(row: tuple[Any, ...]) -> ProductReadResponse:
        (
            document_id,
            uid,
            pbk1,
            brand,
            mpn,
            brand_status,
            mpn_status,
            document_version,
            normalizer_version,
        ) = row
        return ProductReadResponse(
            uid=uid,
            pbk1=pbk1,
            brand=brand,
            mpn=mpn,
            identity_status=IdentityStatus(
                brand_status=brand_status,
                mpn_status=mpn_status,
            ),
            document_id=document_id,
            document_version=document_version,
            normalizer_version=normalizer_version,
        )