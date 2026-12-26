"""Explicit v4 -> domain compatibility boundary (candidate-v1 experimental).

This module isolates the known incompatibility between:
- v4 `ProductReadResponse.document_id`: arbitrary non-empty text (SQL text),
  `pbk1`: nullable (`None` unless both identity dimensions CONFIRMED),
  `document_version`: `str | None` without reliable cross-document ordering;
- candidate v1 `DocumentRef.document_id`: `^doc_[0-9A-HJKMNP-TV-Z]{26}$`,
  `Product.product_business_key`: `^pbk1_[0-9a-f]{64}$`.

NO conversion rules are invented here:
- Never hash / encode / truncate v4 `document_id` into a fake `doc_...`.
- Never compute `pbk1` from mpn/brand or substitute `uid` for `pbk1`.
When v4 fields do not already satisfy candidate shapes, raise explicit
`AdapterCompatibilityError` so callers block cleanly instead of guessing.
"""

from typing import Any, Mapping

from .domain import ProductSnapshot
from .errors import AdapterCompatibilityError
from .mapping import DOC_ID_PATTERN, PBK_PATTERN


def adapt_v4_product_record(record: Mapping[str, Any]) -> ProductSnapshot:
    """Adapt a v4-like record dict only when it already carries candidate formats.

    Otherwise raises AdapterCompatibilityError with a specific blocker code.
    """
    if not isinstance(record, Mapping):
        raise AdapterCompatibilityError(
            "V4_RECORD_TYPE_UNSUPPORTED", "Expected mapping of v4 ProductReadResponse fields"
        )

    document_id = record.get("document_id")
    if not isinstance(document_id, str) or not DOC_ID_PATTERN.fullmatch(document_id):
        raise AdapterCompatibilityError(
            "V4_DOCUMENT_ID_UNMAPPED",
            "v4 document_id is free-form text and is not a candidate v1 "
            "doc_<26 Crockford base32> id; upstream-issued mapping is required",
        )

    pbk1 = record.get("pbk1")
    if pbk1 is None:
        raise AdapterCompatibilityError(
            "V4_BUSINESS_KEY_UNAVAILABLE",
            "v4 pbk1 is null (identity not fully CONFIRMED); refusing to derive pbk locally",
        )
    if not isinstance(pbk1, str) or not PBK_PATTERN.fullmatch(pbk1):
        raise AdapterCompatibilityError(
            "V4_BUSINESS_KEY_INVALID_SHAPE",
            "v4 pbk1 does not match candidate pbk1_<64hex> shape; refusing pass-through",
        )

    mpn = record.get("mpn")
    brand = record.get("brand")
    if not isinstance(mpn, str) or not isinstance(brand, str):
        raise AdapterCompatibilityError(
            "V4_IDENTITY_INCOMPLETE", "v4 mpn/brand must be strings"
        )

    # v4 `document_version` is `str | None` (text NULL) and has no authoritative
    # cross-document ordering semantics -> never auto-select primary document.
    return ProductSnapshot(
        key=pbk1,
        mpn_label=mpn,
        brand_label=brand,
        document_ids=(document_id,),
        primary_document_id=None,
    )
