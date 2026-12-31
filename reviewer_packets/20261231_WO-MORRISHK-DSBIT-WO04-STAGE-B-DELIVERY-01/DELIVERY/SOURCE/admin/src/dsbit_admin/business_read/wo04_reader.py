"""Read-only WO-04 data-access boundary and external ParserRun ID mapping.

The service layer depends only on explicit read methods.  No connection is
opened here, and no write method is exposed.  External ParserRun IDs are
``pr_`` plus 32 lowercase hexadecimal characters; the local synthetic mapping
is injected by callers and never stored in a database by this module.
"""

from __future__ import annotations

import re
from typing import Any, Mapping, Protocol

from ..models import (
    DocumentArtifact,
    DocumentRecord,
    ParserRunRecord,
    Product,
    ProductDocumentLink,
    ProductIdentity,
)

EXTERNAL_PARSER_RUN_ID_RE = re.compile(r"^pr_[0-9a-f]{32}$")


class ParserRunIdMapping:
    """Immutable in-memory external-to-internal ParserRun ID map.

    Keys are external opaque IDs (``pr_`` + 32 lowercase hex) and values are
    internal IDs used by the synthetic store.  Duplicate external or internal
    IDs fail construction so the mapping remains unambiguous.
    """

    def __init__(self, entries: Mapping[str, str] | None = None) -> None:
        to_internal: dict[str, str] = {}
        to_external: dict[str, str] = {}
        for external, internal in (entries or {}).items():
            if not isinstance(external, str) or not EXTERNAL_PARSER_RUN_ID_RE.fullmatch(external):
                raise ValueError("INVALID_EXTERNAL_PARSER_RUN_ID")
            if not isinstance(internal, str) or not internal.strip():
                raise ValueError("INVALID_INTERNAL_PARSER_RUN_ID")
            if external in to_internal:
                raise ValueError("DUPLICATE_EXTERNAL_PARSER_RUN_ID")
            if internal in to_external:
                raise ValueError("DUPLICATE_INTERNAL_PARSER_RUN_ID")
            to_internal[external] = internal
            to_external[internal] = external
        self._to_internal = to_internal
        self._to_external = to_external

    def to_internal(self, external_id: str) -> str | None:
        return self._to_internal.get(external_id)

    def to_external(self, internal_id: str) -> str | None:
        return self._to_external.get(internal_id)

    def __len__(self) -> int:
        return len(self._to_internal)


class Wo04ReaderProtocol(Protocol):
    def list_products(self) -> list[Product]: ...
    def list_identities(self, product_id: str | None = None) -> list[ProductIdentity]: ...
    def list_links(
        self, product_id: str | None = None, document_id: str | None = None
    ) -> list[ProductDocumentLink]: ...
    def get_document(self, document_id: str) -> DocumentRecord | None: ...
    def list_documents(self) -> list[DocumentRecord]: ...
    def get_parser_run(self, parser_run_id: str) -> ParserRunRecord | None: ...
    def list_parser_runs(self, version_id: str | None = None) -> list[ParserRunRecord]: ...
    def list_artifacts(
        self,
        document_id: str | None = None,
        version_id: str | None = None,
        parser_run_id: str | None = None,
    ) -> list[DocumentArtifact]: ...


class StoreWo04Reader:
    """Adapter exposing only read APIs of an injected store or reader."""

    def __init__(self, store_or_reader: Any) -> None:
        backend = store_or_reader
        required = (
            "list_products",
            "list_identities",
            "list_links",
            "get_document",
            "list_documents",
            "get_parser_run",
            "list_parser_runs",
            "list_artifacts",
        )
        if not all(callable(getattr(backend, name, None)) for name in required):
            candidate = getattr(backend, "_store", None)
            if candidate is not None and all(callable(getattr(candidate, name, None)) for name in required):
                backend = candidate
        missing = [name for name in required if not callable(getattr(backend, name, None))]
        if missing:
            raise TypeError("WO04_READER_MISSING_READ_METHODS:" + ",".join(missing))
        # Deliberately do not use the attribute name ``_store``: the accepted
        # S2 base constructor treats a reader carrying that attribute as a raw
        # store and would wrap it with the narrower S2 adapter.
        self._backend = backend

    def list_products(self) -> list[Product]:
        return self._backend.list_products()

    def list_identities(self, product_id: str | None = None) -> list[ProductIdentity]:
        return self._backend.list_identities(product_id=product_id)

    def list_links(
        self, product_id: str | None = None, document_id: str | None = None
    ) -> list[ProductDocumentLink]:
        return self._backend.list_links(product_id=product_id, document_id=document_id)

    def get_document(self, document_id: str) -> DocumentRecord | None:
        return self._backend.get_document(document_id)

    def list_documents(self) -> list[DocumentRecord]:
        return self._backend.list_documents()

    def get_parser_run(self, parser_run_id: str) -> ParserRunRecord | None:
        return self._backend.get_parser_run(parser_run_id)

    def list_parser_runs(self, version_id: str | None = None) -> list[ParserRunRecord]:
        return self._backend.list_parser_runs(version_id=version_id)

    def list_artifacts(
        self,
        document_id: str | None = None,
        version_id: str | None = None,
        parser_run_id: str | None = None,
    ) -> list[DocumentArtifact]:
        return self._backend.list_artifacts(
            document_id=document_id,
            version_id=version_id,
            parser_run_id=parser_run_id,
        )
