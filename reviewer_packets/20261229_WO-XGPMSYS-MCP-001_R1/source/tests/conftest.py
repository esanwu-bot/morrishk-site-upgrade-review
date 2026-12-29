import os
import shutil
import sys
from pathlib import Path

import pytest
from fastapi.testclient import TestClient

ROOT = Path(__file__).resolve().parent.parent
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

TEST_UPLOAD_DIR = ROOT / "tests" / "_uploads"
os.environ["XGPMS_DATABASE_URL"] = "mysql+pymysql://root:root@127.0.0.1:3306/xgpmsys_test?charset=utf8mb4"
os.environ["XGPMS_UPLOAD_DIR"] = str(TEST_UPLOAD_DIR)
os.environ["XGPMS_DEFAULT_PASSWORD"] = "XgPm@2026"
os.environ["XGPMS_MCP_READER_PASSWORD"] = "test-mcp-reader-pw"
os.environ["XGPMS_MCP_WRITER_PASSWORD"] = "test-mcp-writer-pw"

from sqlalchemy import text  # noqa: E402

from app.database import Base, SessionLocal, engine  # noqa: E402
from app.main import app  # noqa: E402
from app.models import FunctionPoint, Project, ProjectModule, SysUser, SystemConfig  # noqa: E402
from scripts.init_db import ensure_database, seed_rbac_and_config  # noqa: E402


@pytest.fixture(scope="session", autouse=True)
def ensure_test_database():
    ensure_database()
    TEST_UPLOAD_DIR.mkdir(parents=True, exist_ok=True)
    yield
    shutil.rmtree(TEST_UPLOAD_DIR, ignore_errors=True)


@pytest.fixture(autouse=True)
def reset_database():
    with engine.begin() as conn:
        conn.execute(text("SET FOREIGN_KEY_CHECKS=0"))
        Base.metadata.drop_all(bind=conn)
        Base.metadata.create_all(bind=conn)
        conn.execute(text("SET FOREIGN_KEY_CHECKS=1"))
    seed_rbac_and_config()
    db = SessionLocal()
    try:
        cfg = db.query(SystemConfig).filter(SystemConfig.config_key == "mcp_sync_enabled").first()
        cfg.config_value = "true"
        db.commit()
        admin = db.query(SysUser).filter(SysUser.username == "admin").first()
        project = Project(code="TEST_PROJECT", name="测试项目", owner_id=admin.id, status="进行中", progress=0)
        db.add(project)
        db.flush()
        mod1 = ProjectModule(project_id=project.id, code="MOD_A", name="模块 A", sort_order=1, status="启用")
        mod2 = ProjectModule(project_id=project.id, code="MOD_EMPTY", name="空模块", sort_order=2, status="启用")
        db.add_all([mod1, mod2])
        db.flush()
        db.add_all(
            [
                FunctionPoint(
                    project_id=project.id,
                    module_id=mod1.id,
                    function_code="T-001",
                    name="测试功能一",
                    priority="P1",
                    status="未实现",
                    in_contract=True,
                    acceptance_criteria="验收要点一",
                    source_status="原始状态一",
                    source_file="test.md",
                    source_section="A. 测试",
                    sort_order=1,
                ),
                FunctionPoint(
                    project_id=project.id,
                    module_id=mod1.id,
                    function_code="T-002",
                    name="测试功能二",
                    priority="P2",
                    status="开发中",
                    in_contract=None,
                    acceptance_criteria="验收要点二",
                    source_status="原始状态二",
                    source_file="test.md",
                    source_section="A. 测试",
                    sort_order=2,
                ),
            ]
        )
        db.commit()
    finally:
        db.close()
    yield
    with engine.begin() as conn:
        conn.execute(text("SET FOREIGN_KEY_CHECKS=0"))
        Base.metadata.drop_all(bind=conn)
        conn.execute(text("SET FOREIGN_KEY_CHECKS=1"))


@pytest.fixture()
def client():
    with TestClient(app) as c:
        yield c


def login(client: TestClient, username: str, password: str = "XgPm@2026"):
    r = client.post("/api/auth/login", json={"username": username, "password": password})
    assert r.status_code == 200, r.text
    return r.json()