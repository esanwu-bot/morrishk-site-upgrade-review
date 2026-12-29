import json
import threading

import pytest
from fastapi.testclient import TestClient
from sqlalchemy import func

from app import mcp_sync as mcp_sync_module
from app.database import SessionLocal
from app.main import app
from app.models import FunctionPoint, McpSyncBatch, McpSyncItem, SystemConfig, WorkOrder

from .conftest import login

READER_PW = "test-mcp-reader-pw"
WRITER_PW = "test-mcp-writer-pw"


def _sync_payload(**overrides):
    item = {
        "project_code": "TEST_PROJECT",
        "module_code": "MOD_A",
        "function_code": "T-002",
        "evaluation_status": "已实现",
        "source_status": "评估：Stage 2-C R5 已实现",
        "evidence": {
            "url": "https://example.invalid/evidence/report.md?token=secret#section",
            "sha256": "a" * 64,
            "note": "独立评估证据",
            "captured_at": "2026-12-29T10:00:00+08:00",
        },
    }
    item.update(overrides)
    return {"source": "mcp-test-source", "agent": "pytest-agent", "items": [item]}


def test_mcp_service_accounts_seeded(client):
    r = client.post("/api/auth/login", json={"username": "mcp_reader", "password": READER_PW})
    assert r.status_code == 200, r.text
    assert r.json()["user"]["roles"] == ["mcp_reader"]
    client.cookies.clear()
    r = client.post("/api/auth/login", json={"username": "mcp_writer", "password": WRITER_PW})
    assert r.status_code == 200, r.text
    assert r.json()["user"]["roles"] == ["mcp_writer"]


def test_sync_preview_is_readonly_and_import_is_idempotent(client):
    login(client, "mcp_reader", READER_PW)
    payload = _sync_payload()
    r = client.post("/api/mcp/sync/preview", json=payload)
    assert r.status_code == 200, r.text
    preview = r.json()
    assert preview["preview"] is True
    assert "_internal_items" not in preview
    assert preview["summary"] == {"total": 1, "insert": 0, "update": 1, "skip": 0, "conflict": 0}
    item = preview["items"][0]
    assert item["action"] == "update"
    assert item["function_point_id"] == 2
    assert item["changes"]["evaluation_status"] == {"before": "开发中", "after": "已实现"}
    assert item["evidence"]["sha256"] == "a" * 64

    db = SessionLocal()
    try:
        assert db.get(FunctionPoint, 2).status == "开发中"
        assert db.query(McpSyncBatch).count() == 0
        assert db.query(McpSyncItem).count() == 0
    finally:
        db.close()

    # 只读预览角色不能写入
    assert client.post("/api/mcp/sync/import", json=payload).status_code == 403

    client.cookies.clear()
    login(client, "mcp_writer", WRITER_PW)
    r = client.post("/api/mcp/sync/import", json=payload, headers={"X-MCP-Client-Id": "pytest-client"})
    assert r.status_code == 200, r.text
    imported = r.json()
    assert imported["replayed"] is False
    assert imported["batch_no"].startswith("SYNC-")
    assert imported["client_id"] == "pytest-client"
    assert imported["summary"] == {"total": 1, "insert": 0, "update": 1, "skip": 0, "conflict": 0}
    assert imported["items"][0]["action"] == "update"

    db = SessionLocal()
    try:
        fp = db.get(FunctionPoint, 2)
        assert fp.status == "已实现"
        assert fp.source_status == "评估：Stage 2-C R5 已实现"
        assert fp.owner_confirmed is False
        batch = db.query(McpSyncBatch).one()
        assert batch.idempotency_key == preview["idempotency_key"]
        assert batch.request_sha256 == preview["idempotency_key"]
        item_row = db.query(McpSyncItem).one()
        assert item_row.action == "update"
        assert item_row.evidence_url.startswith("https://example.invalid/")
        assert item_row.evidence_sha256 == "a" * 64
        assert item_row.evaluation_status == "已实现"
        assert item_row.source_status == "评估：Stage 2-C R5 已实现"
        before = json.loads(item_row.before_json)
        after = json.loads(item_row.after_json)
        assert before["status"] == "开发中" and after["status"] == "已实现"
    finally:
        db.close()

    # 完全相同请求重复导入：回放原批次，不新增批次/明细，也不重复写入
    r2 = client.post("/api/mcp/sync/import", json=payload)
    assert r2.status_code == 200, r2.text
    replay = r2.json()
    assert replay["replayed"] is True
    assert replay["batch_no"] == imported["batch_no"]
    assert replay["summary"]["update"] == 1
    db = SessionLocal()
    try:
        assert db.query(McpSyncBatch).count() == 1
        assert db.query(McpSyncItem).count() == 1
    finally:
        db.close()

    # 新 source 但内容未变：幂等键不同，计划为 skip，不重复写业务数据
    payload_skip = dict(payload)
    payload_skip["source"] = "mcp-test-source-2"
    r3 = client.post("/api/mcp/sync/import", json=payload_skip)
    assert r3.status_code == 200, r3.text
    skip_result = r3.json()
    assert skip_result["replayed"] is False
    assert skip_result["summary"]["skip"] == 1
    assert skip_result["items"][0]["action"] == "skip"
    db = SessionLocal()
    try:
        assert db.query(FunctionPoint).filter(FunctionPoint.function_code == "T-002").count() == 1
        assert db.query(McpSyncBatch).count() == 2
    finally:
        db.close()


def test_sync_insert_and_replay_no_duplicates(client):
    login(client, "mcp_writer", WRITER_PW)
    payload = {
        "source": "mcp-test-insert",
        "agent": "pytest-agent",
        "items": [
            {
                "project_code": "TEST_PROJECT",
                "module_code": "MOD_A",
                "function_code": "SYNC-NEW-001",
                "name": "同步新增功能",
                "description": "通过 MCP 受控同步新增",
                "priority": "P1",
                "evaluation_status": "待测试",
                "acceptance_criteria": "同步后可查询且幂等",
                "in_contract": True,
                "evidence": {"url": "https://example.invalid/e/1", "note": "首次评估"},
            }
        ],
    }
    r = client.post("/api/mcp/sync/preview", json=payload)
    assert r.status_code == 200
    assert r.json()["summary"]["insert"] == 1
    assert r.json()["items"][0]["function_point_id"] is None

    r = client.post("/api/mcp/sync/import", json=payload)
    assert r.status_code == 200, r.text
    created = r.json()
    assert created["summary"]["insert"] == 1
    new_id = created["items"][0]["function_point_id"]
    assert new_id

    r2 = client.post("/api/mcp/sync/import", json=payload)
    assert r2.status_code == 200
    assert r2.json()["replayed"] is True
    assert r2.json()["batch_no"] == created["batch_no"]

    db = SessionLocal()
    try:
        rows = db.query(FunctionPoint).filter(FunctionPoint.function_code == "SYNC-NEW-001").all()
        assert len(rows) == 1
        fp = rows[0]
        assert fp.id == new_id
        assert fp.status == "待测试"
        assert fp.owner_confirmed is False
        assert fp.source_file is None
        assert db.query(McpSyncBatch).filter(McpSyncBatch.source == "mcp-test-insert").count() == 1
    finally:
        db.close()


def test_sync_permissions_conflicts_and_owner_acceptance_untouched(client):
    payload = _sync_payload()

    # viewer 无预览权限
    login(client, "viewer")
    assert client.post("/api/mcp/sync/preview", json=payload).status_code == 403

    # manager 可预览但不可 sync_import（写入仅 admin / mcp_writer）
    client.cookies.clear()
    login(client, "manager")
    assert client.post("/api/mcp/sync/preview", json=payload).status_code == 200
    # 先创建工单并设置 Owner 待验收，后续同步不得改变
    r = client.post(
        "/api/work-orders",
        json={
            "project_id": 1,
            "module_id": 1,
            "title": "Owner 验收隔离测试工单",
            "function_ids": [1],
            "status": "待验收",
            "owner_acceptance_status": "PENDING",
        },
    )
    assert r.status_code == 200, r.text
    work_order_id = r.json()["id"]
    assert client.post("/api/mcp/sync/import", json=payload).status_code == 403
    client.cookies.clear()

    # 未授权写入被拒绝：mcp_writer 关闭/未启用由 MCP Server 负责；API 层用 viewer 明确拒绝
    login(client, "viewer")
    assert client.post("/api/mcp/sync/import", json=payload).status_code == 403
    client.cookies.clear()

    login(client, "mcp_writer", WRITER_PW)
    # extra 字段（Owner 验收字段）被 schema 拒绝
    bad_extra = _sync_payload(owner_acceptance_status="OWNER_ACCEPTED")
    assert client.post("/api/mcp/sync/preview", json=bad_extra).status_code == 422
    assert client.post("/api/mcp/sync/import", json=bad_extra).status_code == 422

    # 禁止自动设为已验收：预览 conflict，导入 409 且不写入任何数据
    accepted_payload = _sync_payload(evaluation_status="已验收")
    r = client.post("/api/mcp/sync/preview", json=accepted_payload)
    assert r.status_code == 200
    assert r.json()["summary"]["conflict"] == 1
    assert "已验收" in r.json()["items"][0]["conflict_reason"]
    r = client.post("/api/mcp/sync/import", json=accepted_payload)
    assert r.status_code == 409
    assert r.json()["detail"]["summary"]["conflict"] == 1

    # 混合批次：一个可插入 + 一个冲突 -> 整批 409，不得部分写入
    mixed = {
        "source": "mcp-test-mixed",
        "agent": "pytest-agent",
        "items": [
            {
                "project_code": "TEST_PROJECT",
                "module_code": "MOD_A",
                "function_code": "MIX-SHOULD-NOT-INSERT",
                "name": "不应写入",
            },
            {
                "project_code": "TEST_PROJECT",
                "module_code": "MOD_A",
                "function_code": "T-001",
                "evaluation_status": "已验收",
            },
        ],
    }
    assert client.post("/api/mcp/sync/import", json=mixed).status_code == 409
    db = SessionLocal()
    try:
        assert db.query(FunctionPoint).filter(FunctionPoint.function_code == "MIX-SHOULD-NOT-INSERT").count() == 0
        assert db.get(FunctionPoint, 1).status == "未实现"
        assert db.query(McpSyncBatch).filter(McpSyncBatch.source == "mcp-test-mixed").count() == 0
    finally:
        db.close()

    # 未知项目 / 模块 -> conflict，导入 409
    unknown = {
        "source": "mcp-test-unknown",
        "items": [
            {
                "project_code": "NO_SUCH_PROJECT",
                "module_code": "MOD_A",
                "function_code": "X-1",
                "name": "x",
            }
        ],
    }
    r = client.post("/api/mcp/sync/preview", json=unknown)
    assert r.status_code == 200 and r.json()["summary"]["conflict"] == 1
    assert client.post("/api/mcp/sync/import", json=unknown).status_code == 409

    # 正常同步更新功能点后，工单 Owner 验收状态保持不变
    r = client.post("/api/mcp/sync/import", json=_sync_payload())
    assert r.status_code == 200, r.text
    db = SessionLocal()
    try:
        wo = db.get(WorkOrder, work_order_id)
        assert wo.owner_acceptance_status == "PENDING"
        assert wo.status == "待验收"
        assert db.get(FunctionPoint, 2).status == "已实现"
        assert db.get(FunctionPoint, 2).owner_confirmed is False
        assert db.query(func.count(McpSyncBatch.id)).scalar() >= 1
    finally:
        db.close()


def _set_sync_enabled(value):
    db = SessionLocal()
    try:
        row = db.query(SystemConfig).filter(SystemConfig.config_key == "mcp_sync_enabled").first()
        if value is None:
            if row:
                db.delete(row)
        elif row:
            row.config_value = value
        else:
            db.add(SystemConfig(config_key="mcp_sync_enabled", config_value=value, description="MCP 同步写入启用开关"))
        db.commit()
    finally:
        db.close()


def test_sync_import_blocked_by_backend_flag_when_disabled(client):
    """F-01：持有有效 mcp_writer/admin 凭据也不能绕过 REST 后端启用开关。"""
    payload = _sync_payload()
    payload["source"] = "mcp-test-backend-disabled"
    _set_sync_enabled("false")

    login(client, "mcp_writer", WRITER_PW)
    r = client.post("/api/mcp/sync/preview", json=payload)
    assert r.status_code == 200, r.text
    r = client.post("/api/mcp/sync/import", json=payload)
    assert r.status_code == 403
    assert "MCP 同步写入未启用" in r.json()["detail"]

    client.cookies.clear()
    login(client, "admin")
    r = client.post("/api/mcp/sync/import", json=payload)
    assert r.status_code == 403
    assert "MCP 同步写入未启用" in r.json()["detail"]

    db = SessionLocal()
    try:
        assert db.query(McpSyncBatch).count() == 0
        assert db.get(FunctionPoint, 2).status == "开发中"
    finally:
        db.close()

    # 配置缺失按 fail-closed 处理
    _set_sync_enabled(None)


def test_sync_import_fails_closed_when_config_missing(client):
    _set_sync_enabled(None)
    login(client, "mcp_writer", WRITER_PW)
    payload = _sync_payload()
    payload["source"] = "mcp-test-backend-missing"
    r = client.post("/api/mcp/sync/import", json=payload)
    assert r.status_code == 403
    assert "MCP 同步写入未启用" in r.json()["detail"]
    db = SessionLocal()
    try:
        assert db.query(McpSyncBatch).count() == 0
    finally:
        db.close()


def test_concurrent_duplicate_import_one_batch_and_conflict_409(client, monkeypatch):
    """F-03：并发相同幂等键只有一个批次成功，竞争失败方得到 409；不产生重复数据，不错误返回 500。"""
    original_plan_sync = mcp_sync_module.plan_sync
    barrier = threading.Barrier(2)

    def synchronized_plan_sync(db, payload):
        barrier.wait(timeout=15)
        return original_plan_sync(db, payload)

    monkeypatch.setattr(mcp_sync_module, "plan_sync", synchronized_plan_sync)
    payload = _sync_payload()
    payload["source"] = "mcp-test-concurrent"
    results = []
    errors = []

    def worker():
        try:
            with TestClient(app) as thread_client:
                resp = thread_client.post(
                    "/api/auth/login", json={"username": "mcp_writer", "password": WRITER_PW}
                )
                assert resp.status_code == 200, resp.text
                resp = thread_client.post("/api/mcp/sync/import", json=payload)
                results.append((resp.status_code, resp.text))
        except Exception as exc:  # pragma: no cover - 失败时输出线程异常
            errors.append(repr(exc))

    threads = [threading.Thread(target=worker) for _ in range(2)]
    for thread in threads:
        thread.start()
    for thread in threads:
        thread.join(timeout=30)
    assert not errors, errors
    assert sorted(status for status, _ in results) == [200, 409], results
    conflict = next(body for status, body in results if status == 409)
    assert "唯一约束" in conflict or "数据冲突" in conflict

    db = SessionLocal()
    try:
        assert db.query(McpSyncBatch).filter(McpSyncBatch.source == "mcp-test-concurrent").count() == 1
        assert db.query(McpSyncItem).count() == 1
        assert db.query(FunctionPoint).filter(FunctionPoint.function_code == "T-002").count() == 1
        fp = db.get(FunctionPoint, 2)
        assert fp.status == "已实现" and fp.owner_confirmed is False
    finally:
        db.close()


def test_init_db_requires_explicit_non_placeholder_mcp_passwords(monkeypatch):
    """F-02：初始化脚本不得使用空值、模板占位符或相同密码创建 MCP 服务账号。"""
    from scripts import init_db

    monkeypatch.setattr(init_db.settings, "mcp_reader_password", "")
    with pytest.raises(RuntimeError, match="XGPMS_MCP_READER_PASSWORD"):
        init_db._validate_mcp_service_passwords()

    monkeypatch.setattr(init_db.settings, "mcp_reader_password", "CHANGE_ME_MCP_READER_PASSWORD")
    with pytest.raises(RuntimeError, match="XGPMS_MCP_READER_PASSWORD"):
        init_db._validate_mcp_service_passwords()

    monkeypatch.setattr(init_db.settings, "mcp_reader_password", "same-password")
    monkeypatch.setattr(init_db.settings, "mcp_writer_password", "same-password")
    with pytest.raises(RuntimeError, match="密码必须分离"):
        init_db._validate_mcp_service_passwords()