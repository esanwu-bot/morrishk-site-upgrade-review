import os
from concurrent.futures import ThreadPoolExecutor
from threading import Barrier

import pytest
from fastapi.testclient import TestClient
from sqlalchemy import text

from app.database import SessionLocal, engine
from app.main import app
from app.models import (
    Project,
    SysRole,
    SystemConfig,
    SysUser,
    WorkOrder,
    WorkOrderLog,
    WorkOrderReviewHistory,
    WorkOrderReviewRecord,
)
from scripts.migrate_owner_review_workflow import (
    REVIEW_HISTORY_DDL,
    REVIEW_RECORD_DDL,
    migrate,
)

from .conftest import TEST_UPLOAD_DIR, login

DEFAULT_PW = "XgPm@2026"


def _logout(client):
    client.cookies.clear()


def _create_user_via_admin(client, username, role_codes, password="TestPass1!"):
    client.cookies.clear()
    login(client, "admin", DEFAULT_PW)
    r = client.post(
        "/api/users",
        json={
            "username": username,
            "password": password,
            "display_name": username,
            "role_codes": role_codes,
        },
    )
    assert r.status_code == 200, r.text
    _logout(client)
    return r.json()


def _create_work_order(client, title="Owner 审核测试工单"):
    client.cookies.clear()
    login(client, "manager", DEFAULT_PW)
    r = client.post(
        "/api/work-orders",
        json={"project_id": 1, "module_id": 1, "title": title, "function_ids": [1]},
    )
    assert r.status_code == 200, r.text
    _logout(client)
    return r.json()


def _prepare_pending_owner_decision(client):
    """准备一个处于 PENDING_OWNER_DECISION 的工单，并返回 reviewer 账号创建结果。"""
    reviewer = _create_user_via_admin(client, "reviewer1", ["reviewer"])
    wo = _create_work_order(client, "并发与回滚测试工单")

    client.cookies.clear()
    login(client, "developer", DEFAULT_PW)
    r = client.post(
        f"/api/work-orders/{wo['id']}/owner-review/submit",
        json={"commit_sha": "abc1234", "note": "提交交付", "evidence_refs": ["pytest-submit"]},
    )
    assert r.status_code == 200, r.text
    _logout(client)

    client.cookies.clear()
    login(client, "reviewer1", "TestPass1!")
    r = client.post(
        f"/api/work-orders/{wo['id']}/owner-review/reviews",
        json={"conclusion": "PASS_WITH_DISCLOSURE", "comment": "复核通过，保留披露", "evidence_refs": ["pytest-review"]},
    )
    assert r.status_code == 200, r.text
    assert r.json()["owner_acceptance_status"] == "PENDING_OWNER_DECISION"
    _logout(client)
    return wo["id"], reviewer


def test_meta_and_generic_api_guard(client):
    login(client, "admin")
    meta = client.get("/api/meta/options").json()
    assert meta["owner_review_statuses"] == [
        "NOT_SUBMITTED",
        "PENDING_REVIEW",
        "REVIEW_CHANGES_REQUIRED",
        "PENDING_OWNER_DECISION",
        "OWNER_ACCEPTED",
        "OWNER_ACCEPTED_WITH_DISCLOSURE",
        "OWNER_REJECTED",
        "OWNER_DEFERRED",
    ]
    assert meta["legacy_owner_review_statuses"] == ["PENDING"]
    assert meta["owner_acceptance_statuses"] == meta["owner_review_statuses"] + ["PENDING"]
    assert meta["reviewer_conclusions"] == ["PASS", "PASS_WITH_DISCLOSURE", "CHANGES_REQUIRED", "FAIL"]
    assert meta["owner_decisions"] == ["ACCEPT", "ACCEPT_WITH_DISCLOSURE", "REJECT", "DEFER"]
    assert "reviewer" in meta["role_definitions"]
    assert meta["role_permissions"]["reviewer"] == ["work_order.review", "user.read"]
    users = client.get("/api/users").json()["items"]
    assert all("reviewer" not in u["roles"] for u in users), "reviewer 角色不得自动授权现有账号"

    _logout(client)
    login(client, "manager")
    # 通用创建接口禁止写入 Owner/Reviewer 字段
    for field, value in (
        ("owner_acceptance_status", "PENDING"),
        ("owner_acceptance_note", "伪造"),
        ("reviewer_result", "PASS"),
    ):
        r = client.post("/api/work-orders", json={"project_id": 1, "title": "非法字段", field: value})
        assert r.status_code == 400, (field, r.text)

    r = client.post("/api/work-orders", json={"project_id": 1, "title": "正常工单", "function_ids": [1]})
    assert r.status_code == 200, r.text
    wo = r.json()
    wid = wo["id"]
    assert wo["owner_acceptance_status"] == "NOT_SUBMITTED"
    assert wo["owner_review_legacy"] is False
    assert wo["reviews"] == [] and wo["review_history"] == []
    assert wo["owner_accepted_at"] is None

    # 通用更新接口同样不能修改 Owner/Reviewer 字段
    for body in (
        {"owner_acceptance_status": "OWNER_ACCEPTED"},
        {"owner_acceptance_note": "伪造备注"},
        {"reviewer_result": "PASS"},
    ):
        r = client.patch(f"/api/work-orders/{wid}", json=body)
        assert r.status_code == 400, (body, r.text)
    detail = client.get(f"/api/work-orders/{wid}").json()
    assert detail["owner_acceptance_status"] == "NOT_SUBMITTED"
    assert detail["owner_acceptance_note"] is None
    assert detail["reviewer_result"] is None

    # 普通开发状态更新仍可用
    r = client.patch(f"/api/work-orders/{wid}", json={"status": "进行中"})
    assert r.status_code == 200
    assert r.json()["status"] == "进行中"
    assert r.json()["owner_acceptance_status"] == "NOT_SUBMITTED"


def test_owner_review_full_flow_and_permissions(client):
    # 显式创建独立 reviewer 账号和非 Owner 管理员账号
    reviewer = _create_user_via_admin(client, "reviewer1", ["reviewer"])
    admin2 = _create_user_via_admin(client, "admin2", ["admin"])
    mcp_reviewer = _create_user_via_admin(client, "mcp_reviewer", ["reviewer", "mcp_writer"])
    assert reviewer["roles"] == ["reviewer"] and admin2["roles"] == ["admin"]
    assert set(mcp_reviewer["roles"]) == {"reviewer", "mcp_writer"}

    login(client, "manager")
    r = client.post("/api/work-orders", json={"project_id": 1, "module_id": 1, "title": "完整审核流转", "function_ids": [1]})
    assert r.status_code == 200, r.text
    wid = r.json()["id"]
    _logout(client)

    # 未授权账号不能提交
    for username, password in (("viewer", DEFAULT_PW), ("mcp_writer", "test-mcp-writer-pw")):
        client.cookies.clear()
        login(client, username, password)
        assert client.post(f"/api/work-orders/{wid}/owner-review/submit", json={"note": "x"}).status_code == 403
        assert client.post(
            f"/api/work-orders/{wid}/owner-review/decisions", json={"decision": "ACCEPT"}
        ).status_code == 403
        _logout(client)

    # 贡献者提交交付
    client.cookies.clear()
    login(client, "developer", DEFAULT_PW)
    r = client.post(
        f"/api/work-orders/{wid}/owner-review/submit",
        json={
            "commit_sha": "deadbeef1234",
            "implementation_branch": "feature/owner-review",
            "test_result": "12 passed",
            "note": "提交 R1 交付",
            "evidence_refs": ["https://example.test/review/R1", {"sha256": "a" * 64}],
        },
    )
    assert r.status_code == 200, r.text
    wo = r.json()
    assert wo["owner_acceptance_status"] == "PENDING_REVIEW"
    assert wo["commit_sha"] == "deadbeef1234"
    assert len(wo["review_history"]) == 1
    h = wo["review_history"][0]
    assert h["action"] == "delivery_submitted"
    assert (h["from_status"], h["to_status"], h["actor_type"]) == ("NOT_SUBMITTED", "PENDING_REVIEW", "submitter")
    assert h["operator_id"] == 3 and h["operator_name"] == "开发工程师"
    assert len(h["evidence_refs"]) == 2
    # MCP 账号即使同时被分配 reviewer 角色，也不能登记审核结果
    client.cookies.clear()
    login(client, "mcp_reviewer", "TestPass1!")
    assert client.get(f"/api/work-orders/{wid}").json()["can_review"] is False
    assert client.post(
        f"/api/work-orders/{wid}/owner-review/reviews", json={"conclusion": "PASS"}
    ).status_code == 403
    _logout(client)

    # Reviewer 未审核前，Owner 也不能直接决策
    login(client, "admin")
    r = client.post(f"/api/work-orders/{wid}/owner-review/decisions", json={"decision": "ACCEPT"})
    assert r.status_code == 409
    _logout(client)

    # 没有 reviewer 角色的人（含 admin/owner、manager、developer）不能登记审核
    for username, password in (
        ("admin", DEFAULT_PW),
        ("manager", DEFAULT_PW),
        ("developer", DEFAULT_PW),
    ):
        client.cookies.clear()
        login(client, username, password)
        assert client.post(
            f"/api/work-orders/{wid}/owner-review/reviews", json={"conclusion": "PASS"}
        ).status_code == 403
        _logout(client)

    # 独立 Reviewer 登记 PASS_WITH_DISCLOSURE，只推进到等待 Owner 决策
    client.cookies.clear()
    login(client, "reviewer1", "TestPass1!")
    assert client.post(f"/api/work-orders/{wid}/owner-review/submit", json={"note": "越权"}).status_code == 403
    assert client.post(f"/api/work-orders/{wid}/owner-review/reviews", json={"conclusion": "UNKNOWN"}).status_code == 400
    r = client.post(
        f"/api/work-orders/{wid}/owner-review/reviews",
        json={
            "conclusion": "PASS_WITH_DISCLOSURE",
            "comment": "通过，保留 F-01 披露",
            "evidence_refs": ["review-report-R1.md"],
        },
    )
    assert r.status_code == 200, r.text
    wo = r.json()
    assert wo["owner_acceptance_status"] == "PENDING_OWNER_DECISION"
    assert wo["owner_accepted_at"] is None
    assert len(wo["reviews"]) == 1
    rec = wo["reviews"][0]
    assert rec["reviewer_id"] == reviewer["id"]
    assert rec["reviewer_name"] == "reviewer1"
    assert rec["conclusion"] == "PASS_WITH_DISCLOSURE"
    assert rec["comment"] == "通过，保留 F-01 披露"
    assert rec["evidence_refs"] == ["review-report-R1.md"]
    assert wo["review_history"][-1]["action"] == "reviewer_reviewed"
    assert wo["review_history"][-1]["actor_type"] == "reviewer"
    _logout(client)

    # 非项目 Owner（即使拥有 admin 角色）不能决策
    for username, password in (
        ("admin2", "TestPass1!"),
        ("manager", DEFAULT_PW),
        ("developer", DEFAULT_PW),
        ("reviewer1", "TestPass1!"),
        ("viewer", DEFAULT_PW),
    ):
        client.cookies.clear()
        login(client, username, password)
        r = client.post(
            f"/api/work-orders/{wid}/owner-review/decisions",
            json={"decision": "ACCEPT", "reason": "越权决策"},
        )
        assert r.status_code == 403, (username, r.text)
        _logout(client)

    # 真正项目 Owner（project.owner_id=1 admin）决策；附披露接受必须带披露事项
    client.cookies.clear()
    login(client, "admin", DEFAULT_PW)
    r = client.post(f"/api/work-orders/{wid}/owner-review/decisions", json={"decision": "ACCEPT_WITH_DISCLOSURE"})
    assert r.status_code == 400
    r = client.post(f"/api/work-orders/{wid}/owner-review/decisions", json={"decision": "REJECT"})
    assert r.status_code == 400
    r = client.post(
        f"/api/work-orders/{wid}/owner-review/decisions",
        json={
            "decision": "ACCEPT_WITH_DISCLOSURE",
            "reason": "Owner 确认",
            "disclosure": "F-04 并发限制继续保留",
            "evidence_refs": ["owner-verification-1"],
        },
    )
    assert r.status_code == 200, r.text
    wo = r.json()
    assert wo["owner_acceptance_status"] == "OWNER_ACCEPTED_WITH_DISCLOSURE"
    assert wo["owner_acceptance_note"] == "F-04 并发限制继续保留；Owner 确认"
    assert wo["owner_accepted_at"] is not None
    assert wo["latest_owner_decision"]["action"] == "owner_decided"
    assert wo["latest_owner_decision"]["actor_type"] == "owner"
    assert wo["latest_owner_decision"]["operator_id"] == 1
    assert wo["latest_owner_decision"]["operator_name"] == "系统管理员"
    assert wo["review_history"][-1]["from_status"] == "PENDING_OWNER_DECISION"
    assert wo["review_history"][-1]["to_status"] == "OWNER_ACCEPTED_WITH_DISCLOSURE"
    # 不产生任何自动业务授权/生效字段
    assert "IMPLEMENTATION_AUTHORIZED" not in str(wo)
    assert "APPROVED" not in str(wo.get("status", ""))

    # 终态不可再次决策、不可提交交付
    assert client.post(f"/api/work-orders/{wid}/owner-review/decisions", json={"decision": "REJECT", "reason": "x"}).status_code == 409
    assert client.post(f"/api/work-orders/{wid}/owner-review/submit", json={"note": "x"}).status_code == 409
    # 存在审核记录/历史的工单不能被普通管理员删除接口级联清除审计流水
    assert client.delete(f"/api/work-orders/{wid}").status_code == 409
    after_delete = client.get(f"/api/work-orders/{wid}").json()
    assert len(after_delete["reviews"]) == 1
    assert len(after_delete["review_history"]) >= 3


def test_owner_review_state_machine_legacy_and_rollback(client, monkeypatch):
    # 第二张工单验证 CHANGES_REQUIRED / FAIL / DEFER / REJECT 流转
    reviewer = _create_user_via_admin(client, "reviewer1", ["reviewer"])
    wo1 = _create_work_order(client, "整改后重新提交")
    wid1 = wo1["id"]

    # 非法从 NOT_SUBMITTED 直接审核
    client.cookies.clear()
    login(client, "reviewer1", "TestPass1!")
    assert client.post(f"/api/work-orders/{wid1}/owner-review/reviews", json={"conclusion": "PASS"}).status_code == 409
    _logout(client)

    # 提交 -> FAIL -> 整改 -> 提交 -> PASS -> 暂缓 -> 接受
    login(client, "developer", DEFAULT_PW)
    assert client.post(f"/api/work-orders/{wid1}/owner-review/submit", json={"note": "v1 提交"}).status_code == 200
    _logout(client)
    login(client, "reviewer1", "TestPass1!")
    r = client.post(f"/api/work-orders/{wid1}/owner-review/reviews", json={"conclusion": "FAIL", "comment": "需重做"})
    assert r.status_code == 200 and r.json()["owner_acceptance_status"] == "REVIEW_CHANGES_REQUIRED"
    _logout(client)
    login(client, "developer", DEFAULT_PW)
    assert client.post(f"/api/work-orders/{wid1}/owner-review/submit", json={"note": "v2 重新提交"}).status_code == 200
    _logout(client)
    login(client, "reviewer1", "TestPass1!")
    r = client.post(f"/api/work-orders/{wid1}/owner-review/reviews", json={"conclusion": "PASS", "comment": "通过"})
    assert r.status_code == 200 and r.json()["owner_acceptance_status"] == "PENDING_OWNER_DECISION"
    _logout(client)
    login(client, "admin", DEFAULT_PW)
    r = client.post(f"/api/work-orders/{wid1}/owner-review/decisions", json={"decision": "DEFER", "reason": "等待补充材料"})
    assert r.status_code == 200 and r.json()["owner_acceptance_status"] == "OWNER_DEFERRED"
    assert r.json()["owner_accepted_at"] is None
    r = client.post(f"/api/work-orders/{wid1}/owner-review/decisions", json={"decision": "ACCEPT", "reason": "最终接受"})
    assert r.status_code == 200 and r.json()["owner_acceptance_status"] == "OWNER_ACCEPTED"
    _logout(client)

    # 第三张工单验证 OWNER_REJECTED 终态
    wo2 = _create_work_order(client, "拒绝终态")
    wid2 = wo2["id"]
    login(client, "developer", DEFAULT_PW)
    assert client.post(f"/api/work-orders/{wid2}/owner-review/submit", json={}).status_code == 200
    _logout(client)
    login(client, "reviewer1", "TestPass1!")
    assert client.post(f"/api/work-orders/{wid2}/owner-review/reviews", json={"conclusion": "CHANGES_REQUIRED"}).status_code == 200
    _logout(client)
    login(client, "developer", DEFAULT_PW)
    assert client.post(f"/api/work-orders/{wid2}/owner-review/submit", json={}).status_code == 200
    _logout(client)
    login(client, "reviewer1", "TestPass1!")
    assert client.post(f"/api/work-orders/{wid2}/owner-review/reviews", json={"conclusion": "PASS"}).status_code == 200
    _logout(client)
    login(client, "admin", DEFAULT_PW)
    r = client.post(f"/api/work-orders/{wid2}/owner-review/decisions", json={"decision": "REJECT", "reason": "不接受交付"})
    assert r.status_code == 200 and r.json()["owner_acceptance_status"] == "OWNER_REJECTED"
    assert client.post(f"/api/work-orders/{wid2}/owner-review/decisions", json={"decision": "DEFER", "reason": "重开"}).status_code == 409
    assert client.post(f"/api/work-orders/{wid2}/owner-review/submit", json={"note": "重开"}).status_code == 409

    # 历史工单：设置旧 PENDING 并固定 cutoff，迁移后所有新流程入口均禁用且原数据不变
    wo3 = _create_work_order(client, "历史导入工单")
    db = SessionLocal()
    try:
        row = db.get(WorkOrder, wo3["id"])
        row.owner_acceptance_status = "PENDING"
        row.owner_acceptance_note = "历史导入备注"
        row.reviewer_result = "历史自由文本"
        db.add(row)
        cfg = db.query(SystemConfig).filter(SystemConfig.config_key == "owner_review_legacy_cutoff_id").first()
        assert cfg is not None
        cfg.config_value = str(wo3["id"])
        cfg.description = "pytest legacy cutoff"
        db.add(cfg)
        db.commit()
    finally:
        db.close()

    login(client, "admin", DEFAULT_PW)
    detail = client.get(f"/api/work-orders/{wo3['id']}").json()
    assert detail["owner_review_legacy"] is True
    assert detail["owner_acceptance_status"] == "PENDING"
    assert detail["reviewer_result"] == "历史自由文本"
    assert detail["review_history"] == []
    assert detail["reviews"] == []
    assert detail["can_submit_delivery"] is False
    assert client.post(f"/api/work-orders/{wo3['id']}/owner-review/submit", json={"note": "x"}).status_code == 409
    assert client.post(f"/api/work-orders/{wo3['id']}/owner-review/decisions", json={"decision": "ACCEPT"}).status_code == 409
    _logout(client)
    login(client, "reviewer1", "TestPass1!")
    assert client.post(f"/api/work-orders/{wo3['id']}/owner-review/reviews", json={"conclusion": "PASS"}).status_code == 409
    _logout(client)

    # cutoff 之后创建的新工单不属于历史
    wo_new = _create_work_order(client, "cutoff 之后的新工单")
    login(client, "manager", DEFAULT_PW)
    new_detail = client.get(f"/api/work-orders/{wo_new['id']}").json()
    assert new_detail["owner_review_legacy"] is False
    _logout(client)

    # 负数 / 非法字符串 / 空值 cutoff 均必须 fail-closed，不能退化为 0
    for bad_cutoff in ("-1", "-999", "not-a-number", "", "   "):
        db = SessionLocal()
        try:
            cfg = db.query(SystemConfig).filter(SystemConfig.config_key == "owner_review_legacy_cutoff_id").first()
            cfg.config_value = bad_cutoff
            db.add(cfg)
            db.commit()
        finally:
            db.close()
        login(client, "admin", DEFAULT_PW)
        dash = client.get("/api/dashboard").json()
        assert dash["owner_review_legacy_cutoff_id"] == -1, bad_cutoff
        assert dash["stats"]["owner_review_legacy_count"] == dash["stats"]["work_order_count"]
        d = client.get(f"/api/work-orders/{wo_new['id']}").json()
        assert d["owner_review_legacy"] is True, bad_cutoff
        assert d["can_submit_delivery"] is False
        assert client.post(f"/api/work-orders/{wo_new['id']}/owner-review/submit", json={"note": "x"}).status_code == 409
        _logout(client)
    # 恢复合法固定边界，供后续回滚测试创建的新工单使用
    db = SessionLocal()
    try:
        cfg = db.query(SystemConfig).filter(SystemConfig.config_key == "owner_review_legacy_cutoff_id").first()
        cfg.config_value = str(wo3["id"])
        db.add(cfg)
        db.commit()
    finally:
        db.close()

    # 事务回滚：Reviewer 记录写入后模拟历史写入异常，状态和审核记录都必须回滚
    wo_rb = _create_work_order(client, "回滚测试工单")
    wid_rb = wo_rb["id"]
    login(client, "developer", DEFAULT_PW)
    assert client.post(f"/api/work-orders/{wid_rb}/owner-review/submit", json={"note": "提交"}).status_code == 200
    _logout(client)
    login(client, "admin", DEFAULT_PW)
    before_history = len(client.get(f"/api/work-orders/{wid_rb}").json()["review_history"])
    _logout(client)

    import app.services as services_module

    original_add_history = services_module.add_owner_review_history

    def boom(*args, **kwargs):
        raise RuntimeError("simulated history failure")

    monkeypatch.setattr(services_module, "add_owner_review_history", boom)
    client.cookies.clear()
    login(client, "reviewer1", "TestPass1!")
    r = client.post(f"/api/work-orders/{wid_rb}/owner-review/reviews", json={"conclusion": "PASS", "comment": "应回滚"})
    assert r.status_code == 500
    monkeypatch.setattr(services_module, "add_owner_review_history", original_add_history)
    _logout(client)

    login(client, "admin", DEFAULT_PW)
    after = client.get(f"/api/work-orders/{wid_rb}").json()
    assert after["owner_acceptance_status"] == "PENDING_REVIEW"
    assert after["reviews"] == []
    assert len(after["review_history"]) == before_history
    _logout(client)


def test_owner_review_transaction_concurrency(client):
    wid, _ = _prepare_pending_owner_decision(client)

    # 两个独立客户端并发执行 Owner 决策：行锁串行化，只有一个成功，另一个 409
    c1 = TestClient(app)
    c2 = TestClient(app)
    try:
        login(c1, "admin", DEFAULT_PW)
        login(c2, "admin", DEFAULT_PW)
        barrier = Barrier(2)

        def call(client, body):
            barrier.wait()
            return client.post(f"/api/work-orders/{wid}/owner-review/decisions", json=body).status_code

        with ThreadPoolExecutor(max_workers=2) as pool:
            # 两个都是终态决策（ACCEPT / REJECT）；若未串行化可能出现两个都成功或丢失历史
            f1 = pool.submit(call, c1, {"decision": "ACCEPT", "reason": "并发接受"})
            f2 = pool.submit(call, c2, {"decision": "REJECT", "reason": "并发拒绝"})
            statuses = sorted([f1.result(), f2.result()])
        assert statuses == [200, 409], statuses

        detail = c1.get(f"/api/work-orders/{wid}").json()
        assert detail["owner_acceptance_status"] in ("OWNER_ACCEPTED", "OWNER_REJECTED")
        owner_hist = [h for h in detail["review_history"] if h["action"] == "owner_decided"]
        assert len(owner_hist) == 1
    finally:
        c1.cookies.clear()
        c2.cookies.clear()
        c1.close()
        c2.close()


def test_migration_idempotent_and_preserves_legacy_data(client):
    wo1 = _create_work_order(client, "迁移前历史工单 A")
    wo2 = _create_work_order(client, "迁移前历史工单 B")
    db = SessionLocal()
    try:
        for wid in (wo1["id"], wo2["id"]):
            row = db.get(WorkOrder, wid)
            row.owner_acceptance_status = "PENDING"
            row.owner_acceptance_note = "迁移前历史备注"
            row.reviewer_result = "迁移前自由文本"
            db.add(row)
        db.query(SystemConfig).filter(SystemConfig.config_key == "owner_review_legacy_cutoff_id").delete(synchronize_session=False)
        db.commit()
        before_wo = [
            (r.id, r.owner_acceptance_status, r.owner_acceptance_note, r.reviewer_result, r.owner_accepted_at)
            for r in db.query(WorkOrder).order_by(WorkOrder.id).all()
        ]
        before_logs = [
            (r.id, r.work_order_id, r.action, r.from_status, r.to_status, r.operator_name, r.note, r.created_at)
            for r in db.query(WorkOrderLog).order_by(WorkOrderLog.id).all()
        ]
    finally:
        db.close()

    # 旧库缺少 cutoff 配置且已有工单时必须 fail-closed：全部按历史只读，禁止新流程操作
    login(client, "admin", DEFAULT_PW)
    dash = client.get("/api/dashboard").json()
    assert dash["owner_review_legacy_cutoff_id"] == -1
    assert dash["stats"]["owner_review_legacy_count"] == 2
    legacy_detail = client.get(f"/api/work-orders/{wo1['id']}").json()
    assert legacy_detail["owner_review_legacy"] is True
    assert legacy_detail["can_submit_delivery"] is False
    assert legacy_detail["can_owner_decide"] is False
    assert client.post(f"/api/work-orders/{wo1['id']}/owner-review/submit", json={"note": "x"}).status_code == 409
    _logout(client)

    # 模拟已有数据库没有新表和 reviewer 角色
    with engine.begin() as conn:
        conn.execute(text("DROP TABLE IF EXISTS work_order_review_record"))
        conn.execute(text("DROP TABLE IF EXISTS work_order_review_history"))
        conn.execute(text("DELETE FROM sys_role WHERE code = 'reviewer'"))

    db_url = os.environ["XGPMS_DATABASE_URL"]

    # 已存在的同名审核表结构不匹配时，迁移必须在任何 DDL 前报错：
    # 另一张缺失表不能被顺手创建，Reviewer 角色与 cutoff 也不能创建，避免 MySQL DDL 隐式提交留下半套结构
    with engine.begin() as conn:
        conn.execute(text("CREATE TABLE work_order_review_record (id BIGINT PRIMARY KEY)"))
    with pytest.raises(RuntimeError, match="列结构不符合预期"):
        migrate(db_url)
    with engine.begin() as conn:
        assert conn.execute(text("SHOW TABLES LIKE 'work_order_review_record'")).first() is not None
        assert conn.execute(text("SHOW TABLES LIKE 'work_order_review_history'")).first() is None
        assert conn.execute(text("SELECT COUNT(*) FROM sys_role WHERE code='reviewer'")).scalar() == 0
    db = SessionLocal()
    try:
        assert db.query(SysRole).filter(SysRole.code == "reviewer").count() == 0
        assert db.query(SystemConfig).filter(SystemConfig.config_key == "owner_review_legacy_cutoff_id").count() == 0
    finally:
        db.close()
    with engine.begin() as conn:
        conn.execute(text("DROP TABLE IF EXISTS work_order_review_record"))
        conn.execute(text("DROP TABLE IF EXISTS work_order_review_history"))

    # 已有表结构完整但存在额外不符合预期的外键时，同样在 DDL 前拒绝，不创建缺失表
    with engine.begin() as conn:
        conn.execute(text(REVIEW_RECORD_DDL))
        conn.execute(
            text(
                "ALTER TABLE work_order_review_record "
                "ADD CONSTRAINT extra_unexpected_fk FOREIGN KEY (reviewer_id) REFERENCES project (id) ON DELETE SET NULL"
            )
        )
    with pytest.raises(RuntimeError, match="外键集合不符合预期"):
        migrate(db_url)
    with engine.begin() as conn:
        assert conn.execute(text("SHOW TABLES LIKE 'work_order_review_record'")).first() is not None
        assert conn.execute(text("SHOW TABLES LIKE 'work_order_review_history'")).first() is None
        assert conn.execute(text("SELECT COUNT(*) FROM sys_role WHERE code='reviewer'")).scalar() == 0
        assert conn.execute(
            text("SELECT COUNT(*) FROM system_config WHERE config_key='owner_review_legacy_cutoff_id'")
        ).scalar() == 0
        conn.execute(text("DROP TABLE IF EXISTS work_order_review_record"))
        conn.execute(text("DROP TABLE IF EXISTS work_order_review_history"))

    # 列与外键正确但主键非 PRIMARY(id) 的已有表也必须拒绝，不能补建缺失表
    with engine.begin() as conn:
        conn.execute(text(REVIEW_RECORD_DDL.replace("PRIMARY KEY (id),", "PRIMARY KEY (id, work_order_id),")))
    with pytest.raises(RuntimeError, match="主键不符合预期"):
        migrate(db_url)
    with engine.begin() as conn:
        assert conn.execute(text("SHOW TABLES LIKE 'work_order_review_history'")).first() is None
        assert conn.execute(text("SELECT COUNT(*) FROM sys_role WHERE code='reviewer'")).scalar() == 0
        conn.execute(text("DROP TABLE IF EXISTS work_order_review_record"))
        conn.execute(text("DROP TABLE IF EXISTS work_order_review_history"))

    # 已存在负数/非法 cutoff 时迁移必须在 DDL 前报错停止，不能按 0 处理
    for bad_cutoff in ("-5", "bad-cutoff", ""):
        db = SessionLocal()
        try:
            db.add(SystemConfig(config_key="owner_review_legacy_cutoff_id", config_value=bad_cutoff, description="bad cutoff"))
            db.commit()
        finally:
            db.close()
        with pytest.raises(RuntimeError, match="owner_review_legacy_cutoff_id"):
            migrate(db_url)
        with engine.begin() as conn:
            assert conn.execute(text("SHOW TABLES LIKE 'work_order_review_record'")).first() is None
            assert conn.execute(text("SHOW TABLES LIKE 'work_order_review_history'")).first() is None
            assert conn.execute(text("SELECT COUNT(*) FROM sys_role WHERE code='reviewer'")).scalar() == 0
            conn.execute(text("DELETE FROM system_config WHERE config_key='owner_review_legacy_cutoff_id'"))

    first = migrate(db_url)
    assert first["ok"] is True
    assert first["legacy_fingerprint_unchanged"] is True
    assert set(first["review_tables"]) == {"work_order_review_record", "work_order_review_history"}
    assert first["reviewer_role_created"] is True
    assert first["legacy_cutoff_created"] is True
    assert first["legacy_cutoff_id"] == wo2["id"]
    assert first["legacy_work_order_count"] == 2

    second = migrate(db_url)
    assert second["ok"] is True
    assert second["legacy_fingerprint_unchanged"] is True
    assert second["reviewer_role_created"] is False
    assert second["legacy_cutoff_created"] is False
    assert second["legacy_cutoff_id"] == first["legacy_cutoff_id"]

    db = SessionLocal()
    try:
        after_wo = [
            (r.id, r.owner_acceptance_status, r.owner_acceptance_note, r.reviewer_result, r.owner_accepted_at)
            for r in db.query(WorkOrder).order_by(WorkOrder.id).all()
        ]
        after_logs = [
            (r.id, r.work_order_id, r.action, r.from_status, r.to_status, r.operator_name, r.note, r.created_at)
            for r in db.query(WorkOrderLog).order_by(WorkOrderLog.id).all()
        ]
        assert after_wo == before_wo
        assert after_logs == before_logs
        assert db.query(WorkOrderReviewRecord).count() == 0
        assert db.query(WorkOrderReviewHistory).count() == 0
        assert db.query(SysRole).filter(SysRole.code == "reviewer").count() == 1
        cutoff = db.query(SystemConfig).filter(SystemConfig.config_key == "owner_review_legacy_cutoff_id").first()
        assert cutoff is not None and cutoff.config_value == str(wo2["id"])
        # 迁移后创建的新工单不应被划入历史范围
        project = db.query(Project).first()
        admin = db.query(SysUser).filter(SysUser.username == "admin").first()
        assert project.owner_id == admin.id
    finally:
        db.close()

    # 再创建新工单并重复迁移，cutoff 不移动
    wo_new = _create_work_order(client, "迁移后新工单")
    assert wo_new["id"] > first["legacy_cutoff_id"]
    third = migrate(db_url)
    assert third["legacy_cutoff_id"] == first["legacy_cutoff_id"]
    assert third["legacy_work_order_count"] == 2
    client.cookies.clear()
    login(client, "admin", DEFAULT_PW)
    detail = client.get(f"/api/work-orders/{wo_new['id']}").json()
    assert detail["owner_review_legacy"] is False
    assert client.get(f"/api/work-orders/{wo1['id']}").json()["owner_review_legacy"] is True
    _logout(client)

    # 迁移后若已有 cutoff 被改成负数/非法值，再次执行迁移必须报错且不篡改裁剪值/历史数据
    for bad_cutoff in ("-1", "garbage", ""):
        db = SessionLocal()
        try:
            cfg = db.query(SystemConfig).filter(SystemConfig.config_key == "owner_review_legacy_cutoff_id").first()
            cfg.config_value = bad_cutoff
            db.add(cfg)
            db.commit()
        finally:
            db.close()
        with pytest.raises(RuntimeError, match="owner_review_legacy_cutoff_id"):
            migrate(db_url)
        db = SessionLocal()
        try:
            cfg = db.query(SystemConfig).filter(SystemConfig.config_key == "owner_review_legacy_cutoff_id").first()
            assert cfg.config_value == bad_cutoff
            assert [r.id for r in db.query(WorkOrder).order_by(WorkOrder.id).all()] == [wo1["id"], wo2["id"], wo_new["id"]]
            cfg.config_value = str(first["legacy_cutoff_id"])
            db.add(cfg)
            db.commit()
        finally:
            db.close()


def test_init_db_existing_database_does_not_create_review_schema_or_role(client):
    wo = _create_work_order(client, "init_db 已有库测试工单")
    # 模拟尚未迁移的已有库：无审核表、无 reviewer 角色、无 cutoff
    with engine.begin() as conn:
        conn.execute(text("DROP TABLE IF EXISTS work_order_review_record"))
        conn.execute(text("DROP TABLE IF EXISTS work_order_review_history"))
        conn.execute(text("DELETE FROM sys_role WHERE code = 'reviewer'"))
        conn.execute(text("DELETE FROM system_config WHERE config_key = 'owner_review_legacy_cutoff_id'"))

    from scripts import init_db as init_db_module

    init_db_module.main()
    db = SessionLocal()
    try:
        assert db.query(WorkOrder).filter(WorkOrder.id == wo["id"]).count() == 1
        assert db.query(SysRole).filter(SysRole.code == "reviewer").count() == 0
        assert db.query(SystemConfig).filter(SystemConfig.config_key == "owner_review_legacy_cutoff_id").count() == 0
    finally:
        db.close()
    with engine.connect() as conn:
        assert conn.execute(text("SHOW TABLES LIKE 'work_order_review_record'")).first() is None
        assert conn.execute(text("SHOW TABLES LIKE 'work_order_review_history'")).first() is None
    # 缺少 cutoff 的已有库继续 fail-closed
    login(client, "admin", DEFAULT_PW)
    dash = client.get("/api/dashboard").json()
    assert dash["owner_review_legacy_cutoff_id"] == -1
    assert dash["stats"]["owner_review_legacy_count"] == 1