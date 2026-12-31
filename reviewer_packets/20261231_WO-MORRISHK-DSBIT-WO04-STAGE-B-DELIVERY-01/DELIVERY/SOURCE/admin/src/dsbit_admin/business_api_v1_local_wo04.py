"""WO-04 local-only HTTP adapter for API-05, API-06 and ParserRun history.

Builds on the accepted S2 local app factory and reuses its local synthetic
authentication, query validation, error envelope and cache-header middleware.
It does not mount the production ``app.py`` entry point, open a database or
modify the accepted S2 route implementations.
"""

from __future__ import annotations

from fastapi import FastAPI, Request

from .business_api_v1_local import (
    _authenticate_caller,
    _ctx,
    _ok,
    _parse_cursor,
    _parse_limit,
    _query_params,
    create_business_read_app,
)
from .business_api_v1_local_auth import TokenVerifier
from .business_read.config import BusinessReadSettings
from .business_read.wo04_service import ParserRunArtifactReadService


def create_wo04_local_app(
    *,
    service: ParserRunArtifactReadService,
    settings: BusinessReadSettings,
    token_verifier: TokenVerifier,
) -> FastAPI:
    """Return the S2 local app with WO-04 read routes appended."""

    app = create_business_read_app(
        service=service,
        settings=settings,
        token_verifier=token_verifier,
    )

    def caller_for(request: Request):
        return _authenticate_caller(
            request,
            settings=settings,
            token_verifier=token_verifier,
        )

    @app.get("/parser-runs/{parser_run_id}")
    def get_parser_run(request: Request, parser_run_id: str):
        caller = caller_for(request)
        _query_params(request, allowed=set())
        result = service.get_parser_run(
            caller,
            parser_run_id,
            ctx=_ctx(request),
        )
        return _ok(request, result)

    @app.get("/parser-runs/{parser_run_id}/artifacts")
    def list_parser_run_artifacts(request: Request, parser_run_id: str):
        caller = caller_for(request)
        values = _query_params(request, allowed={"artifact_type", "limit", "cursor"})
        result = service.list_parser_run_artifacts(
            caller,
            parser_run_id,
            artifact_type=values.get("artifact_type"),
            limit=_parse_limit(request, values),
            cursor=_parse_cursor(values),
            ctx=_ctx(request),
        )
        return _ok(request, result)

    @app.get("/document-versions/{version_id}/parser-runs")
    def list_parser_runs_for_version(request: Request, version_id: str):
        caller = caller_for(request)
        values = _query_params(request, allowed={"limit", "cursor", "run_status"})
        result = service.list_parser_runs_for_version(
            caller,
            version_id,
            run_status=values.get("run_status"),
            limit=_parse_limit(request, values),
            cursor=_parse_cursor(values),
            ctx=_ctx(request),
        )
        return _ok(request, result)

    return app
