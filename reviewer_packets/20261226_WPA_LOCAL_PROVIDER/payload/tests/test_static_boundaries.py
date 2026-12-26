"""Static boundary checks over the implementation package AST and source files."""

import ast
from pathlib import Path

import pytest

import wp_a_provider
from wp_a_provider.domain import SearchRequest


PKG_DIR = Path(wp_a_provider.__file__).resolve().parent

FORBIDDEN_IMPORT_ROOTS = {
    "socket",
    "http",
    "httpx",
    "requests",
    "aiohttp",
    "urllib3",
    "psycopg",
    "psycopg2",
    "asyncpg",
    "sqlalchemy",
    "sqlite3",
    "django",
    "jwt",
    "keycloak",
    "authlib",
    "hashlib",
}

ALLOWED_URLLIB_ONLY_PARSE = "urllib.parse"


def _all_py_files():
    files = sorted(PKG_DIR.glob("*.py"))
    assert len(files) >= 8
    return files


def test_no_network_db_keycloak_or_hashlib_imports_in_package():
    for path in _all_py_files():
        tree = ast.parse(path.read_text(encoding="utf-8"), filename=str(path))
        for node in ast.walk(tree):
            if isinstance(node, ast.Import):
                for alias in node.names:
                    root = alias.name.split(".")[0]
                    assert root not in FORBIDDEN_IMPORT_ROOTS, f"{path.name} imports {alias.name}"
                    if alias.name.startswith("urllib"):
                        assert alias.name == ALLOWED_URLLIB_ONLY_PARSE
            elif isinstance(node, ast.ImportFrom):
                mod = (node.module or "")
                root = mod.split(".")[0]
                assert root not in FORBIDDEN_IMPORT_ROOTS, f"{path.name} imports from {mod}"
                if root == "urllib":
                    assert mod == ALLOWED_URLLIB_ONLY_PARSE


def test_no_local_key_hashing_calls_and_no_urlopen_subprocess():
    for path in _all_py_files():
        source = path.read_text(encoding="utf-8")
        tree = ast.parse(source, filename=str(path))
        for node in ast.walk(tree):
            if isinstance(node, ast.Attribute) and node.attr in {
                "sha256",
                "md5",
                "blake2b",
                "sha1",
                "urlopen",
                "create_connection",
                "Popen",
            }:
                raise AssertionError(f"Forbidden attribute {node.attr} in {path.name}")
            if isinstance(node, ast.Call):
                fn_name = ""
                if isinstance(node.func, ast.Name):
                    fn_name = node.func.id
                elif isinstance(node.func, ast.Attribute):
                    fn_name = node.func.attr
                assert fn_name not in {
                    "sha256",
                    "md5",
                    "blake2b",
                    "sha1",
                    "urlopen",
                    "create_connection",
                    "connect",
                    "Popen",
                    "run",
                }, f"Forbidden call {fn_name} in {path.name}"


def test_all_package_modules_declare_experimental_docstring_or_constant():
    import wp_a_provider as pkg

    assert pkg.CONTRACT_STATUS == "candidate-v1 experimental"
    assert pkg.EXPERIMENTAL is True
    for path in _all_py_files():
        text = path.read_text(encoding="utf-8")
        assert "candidate-v1 experimental" in text, f"{path.name} lacks experimental marker"


def test_search_plan_uses_minimal_scope_and_no_client_normalization():
    from wp_a_provider.mapping import build_search_plan

    plan = build_search_plan("  AbC-123/x  ", brand_key="ti", brand_key_map={"ti": "Texas Instruments"})
    assert plan.scope == "product.read"
    assert plan.params["mpn"] == "  AbC-123/x  "  # raw verbatim, never pre-normalized
    assert set(plan.params).issubset({"mpn", "mpn_match", "brand", "limit", "cursor"})


@pytest.mark.parametrize(
    "bad_q",
    ["", "   ", "a" * 201, "TPS\n5430", "TPS\t5430", "TPS\r5430"],
)
def test_invalid_query_inputs_rejected_before_transport(bad_q):
    from wp_a_provider.mapping import build_search_plan

    with pytest.raises(ValueError):
        build_search_plan(bad_q, brand_key="ti", brand_key_map={"ti": "Texas Instruments"})
