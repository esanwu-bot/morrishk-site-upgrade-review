"""WP-A local Provider adapter skeleton (candidate-v1 experimental).

Pure local reference implementation for internal Review -> Owner confirmation -> PASS.
NOT a production Provider. Never claims formal upstream integration readiness.
"""

from .domain import CONTRACT_STATUS, EXPERIMENTAL, ProductSnapshot, SearchPage, SearchRequest
from .errors import AdapterCompatibilityError, PublicApiError
from .adapter import CandidateV1ExperimentalProvider
from .ports import BrandCandidateSource, ProductProvider, Transport

__all__ = [
    "CONTRACT_STATUS",
    "EXPERIMENTAL",
    "AdapterCompatibilityError",
    "BrandCandidateSource",
    "CandidateV1ExperimentalProvider",
    "ProductProvider",
    "ProductSnapshot",
    "PublicApiError",
    "SearchPage",
    "SearchRequest",
    "Transport",
]
