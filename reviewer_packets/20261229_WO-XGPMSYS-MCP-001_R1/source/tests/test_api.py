import hashlib
import io

from scripts.seed_parser import parse_all

from .conftest import login


def test_health_and_meta(client):
    r = client.get("/api/health")
    assert r.status_code == 200
    assert r.json()["status"] == "ok"
    assert r.json()["mysql_version"].startswith("5.7")

    login(client, "admin")
    r = client.get("/api/meta/options")
    assert r.status_code == 200
    data = r.json()
    assert data["current_roles"] == ["admin"]
    assert "开发" in data["work_order_types"]
    assert "OWNER_ACCEPTED_WITH_DISCLOSURE" in data["owner_acceptance_statuses"]


def test_auth_and_viewer_readonly(client):
    assert client.get("/api/auth/me").status_code == 401
    bad = client.post("/api/auth/login", json={"username": "admin", "password": "wrong"})
    assert bad.status_code == 401

    me = login(client, "viewer")
    assert me["user"]["roles"] == ["viewer"]
    assert client.get("/api/projects").status_code == 200
    assert client.get("/api/function-points").status_code == 200
    assert client.get("/api/work-orders").status_code == 200

    payload = {"project_id": 1, "module_id": 1, "title": "viewer 不应创建", "function_ids": [1]}
    assert client.post("/api/work-orders", json=payload).status_code == 403
    assert client.post("/api/function-points", json={"project_id": 1, "module_id": 1, "function_code": "X-001", "name": "x"}).status_code == 403
    assert client.post("/api/projects", json={"code": "X", "name": "x"}).status_code == 403

    r = client.post("/api/auth/logout")
    assert r.status_code == 200
    assert client.get("/api/auth/me").status_code == 401


def test_role_boundaries(client):
    login(client, "developer")
    # developer can create work orders
    r = client.post("/api/work-orders", json={"project_id": 1, "title": "开发工单", "function_ids": [1]})
    assert r.status_code == 200, r.text
    # developer cannot manage projects/modules/functions/users
    assert client.post("/api/projects", json={"code": "DEV_P", "name": "x"}).status_code == 403
    assert client.post("/api/project-modules", json={}).status_code in (403, 404, 405)
    assert client.post("/api/function-points", json={"project_id": 1, "module_id": 1, "function_code": "X-001", "name": "x"}).status_code == 403
    assert client.post("/api/users", json={"username": "x", "password": "123456", "display_name": "x"}).status_code == 403

    # manager can manage projects/functions but not users; can also edit work orders
    client.cookies.clear()
    login(client, "manager")
    r = client.post("/api/projects", json={"code": "MGR_P", "name": "经理项目"})
    assert r.status_code == 200
    pid = r.json()["id"]
    r = client.post(f"/api/projects/{pid}/modules", json={"code": "MOD1", "name": "模块1", "sort_order": 1})
    assert r.status_code == 200
    mid = r.json()["id"]
    r = client.post("/api/function-points", json={"project_id": pid, "module_id": mid, "function_code": "MGR-001", "name": "经理功能"})
    assert r.status_code == 200
    assert client.post("/api/users", json={"username": "nobody", "password": "123456", "display_name": "x"}).status_code == 403


def test_project_module_function_crud_and_progress(client):
    login(client, "manager")
    # empty module is allowed
    r = client.post("/api/projects/1/modules", json={"code": "MOD_NEW", "name": "新模块", "sort_order": 9})
    assert r.status_code == 200
    assert r.json()["function_count"] == 0
    new_mid = r.json()["id"]

    r = client.post(
        "/api/function-points",
        json={
            "project_id": 1,
            "module_id": new_mid,
            "function_code": "NEW-001",
            "name": "新功能",
            "priority": "P0",
            "status": "未实现",
            "in_contract": True,
            "acceptance_criteria": "验收标准",
        },
    )
    assert r.status_code == 200, r.text
    fp = r.json()
    assert fp["status"] == "未实现" and fp["in_contract"] is True

    # duplicate code within project -> 409
    dup = client.post("/api/function-points", json={"project_id": 1, "module_id": new_mid, "function_code": "NEW-001", "name": "重复"})
    assert dup.status_code == 409

    # module with functions cannot be deleted
    assert client.delete(f"/api/modules/{new_mid}").status_code == 409

    # progress recalculates: seeded statuses 未实现(0), 开发中(30), new 未实现(0) => 10
    r = client.get("/api/projects/1")
    assert r.status_code == 200
    assert abs(r.json()["progress"] - 10.0) < 0.01
    assert r.json()["module_count"] == 3

    # update function status -> 已验收 increases progress
    r = client.patch(f"/api/function-points/{fp['id']}", json={"status": "已验收", "current_version": "v1.0.0"})
    assert r.status_code == 200
    assert r.json()["status"] == "已验收"
    assert r.json()["current_version"] == "v1.0.0"
    r = client.get("/api/projects/1")
    assert r.json()["progress"] > 10.0

    # filter function points
    r = client.get("/api/function-points?project_id=1&status=已验收")
    assert r.status_code == 200
    assert r.json()["total"] == 1
    assert r.json()["items"][0]["function_code"] == "NEW-001"

    # delete logic: linked function cannot be deleted; unlinked empty function can
    r = client.patch(f"/api/function-points/{fp['id']}", json={"status": "未实现"})
    assert r.status_code == 200
    r = client.delete(f"/api/function-points/{fp['id']}")
    assert r.status_code == 200
    r = client.delete(f"/api/modules/{new_mid}")
    assert r.status_code == 200


def test_work_order_full_lifecycle_logs_attachments(client):
    login(client, "manager")
    create_payload = {
        "project_id": 1,
        "module_id": 1,
        "title": "实现测试功能一",
        "description": "完整生命周期测试",
        "type": "开发",
        "priority": "P1",
        "executor_agent": "MainAgent",
        "owner_id": 1,
        "status": "待处理",
        "plan_start_date": "2026-12-29",
        "plan_end_date": "2026-12-31",
        "function_ids": [1, 2],
    }
    r = client.post("/api/work-orders", json=create_payload)
    assert r.status_code == 200, r.text
    wo = r.json()
    wid = wo["id"]
    assert wo["work_order_no"].startswith("WO-")
    assert len(wo["functions"]) == 2
    assert wo["status"] == "待处理"
    assert wo["owner_acceptance_status"] == "NOT_SUBMITTED"
    assert wo["owner_accepted_at"] is None

    # status change logs and does not alter owner acceptance
    r = client.patch(f"/api/work-orders/{wid}", json={"status": "进行中", "implementation_branch": "feat/test", "commit_sha": "abc1234"})
    assert r.status_code == 200
    assert r.json()["status"] == "进行中"
    assert r.json()["owner_acceptance_status"] == "NOT_SUBMITTED"
    assert any(l["action"] == "status_changed" for l in r.json()["logs"])

    # owner acceptance separate
    r = client.patch(f"/api/work-orders/{wid}", json={"owner_acceptance_status": "OWNER_ACCEPTED_WITH_DISCLOSURE", "owner_acceptance_note": "带披露验收"})
    assert r.status_code == 200
    wo = r.json()
    assert wo["status"] == "进行中"
    assert wo["owner_acceptance_status"] == "OWNER_ACCEPTED_WITH_DISCLOSURE"
    assert wo["owner_accepted_at"] is not None
    assert any(l["action"] == "owner_acceptance_changed" for l in wo["logs"])

    # complete work order sets actual_end_date
    r = client.patch(f"/api/work-orders/{wid}", json={"status": "已完成"})
    assert r.status_code == 200
    assert r.json()["actual_end_date"] is not None

    # custom log
    r = client.post(f"/api/work-orders/{wid}/logs", json={"note": "补充验收记录"})
    assert r.status_code == 200
    assert r.json()["action"] == "comment"

    # attachment upload/download and sha256
    content = b"xgpmsys attachment test\n"
    r = client.post(
        f"/api/work-orders/{wid}/attachments",
        files={"file": ("report.txt", io.BytesIO(content), "text/plain")},
        data={"category": "测试报告", "description": "smoke"},
    )
    assert r.status_code == 200, r.text
    att = r.json()
    assert att["sha256"] == hashlib.sha256(content).hexdigest()
    assert att["size_bytes"] == len(content)

    r = client.get(att["download_url"])
    assert r.status_code == 200
    assert r.content == content

    # filters
    assert client.get(f"/api/work-orders?function_id=2").json()["total"] == 1
    assert client.get("/api/work-orders?owner_acceptance_status=OWNER_ACCEPTED_WITH_DISCLOSURE").json()["total"] == 1
    assert client.get("/api/function-points/1").json()["linked_work_order_count"] == 1
    assert client.get("/api/function-points/2").json()["linked_work_orders"][0]["id"] == wid

    # update linked functions
    r = client.patch(f"/api/work-orders/{wid}", json={"function_ids": [2]})
    assert r.status_code == 200
    assert [f["id"] for f in r.json()["functions"]] == [2]
    assert client.get("/api/function-points/1").json()["linked_work_order_count"] == 0

    # function linked to a work order cannot be deleted
    assert client.delete("/api/function-points/2").status_code == 409

    # cross-project function rejected
    r = client.patch(f"/api/work-orders/{wid}", json={"function_ids": [99999]})
    assert r.status_code == 400

    # only admin can delete work order
    assert client.delete(f"/api/work-orders/{wid}").status_code == 403
    client.cookies.clear()
    login(client, "admin")
    assert client.delete(f"/api/work-orders/{wid}").status_code == 200
    assert client.get(f"/api/work-orders/{wid}").status_code == 404


def test_validation_and_dashboard(client):
    login(client, "manager")
    # invalid enum
    r = client.post("/api/work-orders", json={"project_id": 1, "title": "bad", "type": "不存在"})
    assert r.status_code == 400
    r = client.post("/api/work-orders", json={"project_id": 1, "title": "bad module", "module_id": 999})
    assert r.status_code == 400
    r = client.post("/api/function-points", json={"project_id": 1, "module_id": 2, "function_code": "BAD-1", "name": "bad", "status": "unknown"})
    assert r.status_code == 400

    r = client.get("/api/dashboard")
    assert r.status_code == 200
    stats = r.json()["stats"]
    assert stats["project_count"] == 1
    assert stats["module_count"] == 2
    assert stats["function_count"] == 2
    assert stats["function_status_counts"]["开发中"] == 1


def test_admin_user_management(client):
    login(client, "admin")
    r = client.post("/api/users", json={"username": "tester1", "password": "Passw0rd!", "display_name": "测试员", "role_codes": ["developer"]})
    assert r.status_code == 200, r.text
    uid = r.json()["id"]
    assert r.json()["roles"] == ["developer"]
    # duplicate username
    assert client.post("/api/users", json={"username": "tester1", "password": "Passw0rd!", "display_name": "重复"}).status_code == 409
    # invalid role
    assert client.post("/api/users", json={"username": "tester2", "password": "Passw0rd!", "display_name": "x", "role_codes": ["nope"]}).status_code == 400
    # update roles/status/password
    r = client.patch(f"/api/users/{uid}", json={"role_codes": ["viewer"], "status": 0, "password": "NewPassw0rd!"})
    assert r.status_code == 200
    assert r.json()["roles"] == ["viewer"] and r.json()["status"] == 0

    client.cookies.clear()
    # disabled user cannot login
    r = client.post("/api/auth/login", json={"username": "tester1", "password": "NewPassw0rd!"})
    assert r.status_code == 401


def test_seed_parser_all_three_lists():
    from pathlib import Path

    seed_dir = Path(__file__).resolve().parent.parent / "docs" / "seed"
    parsed = parse_all(seed_dir)
    counts = {m["module_code"]: m["row_count"] for m in parsed["modules"]}
    assert counts == {"MORRISHK_SITE": 34, "DSBIT": 46, "MORRISHK_DSBIT_INTEGRATION": 48}
    assert parsed["total"] == 128
    all_rows = [row for m in parsed["modules"] for row in m["rows"]]
    assert len({row["function_code"] for row in all_rows}) == 128
    assert all(row["source_status"] for row in all_rows)
    assert all(row["acceptance_criteria"] for row in all_rows)
    assert all(row["canonical_status"] != "已验收" for row in all_rows)
    assert all(row["owner_confirmed"] is False for row in all_rows)
    # source status must not be simplified into canonical field
    assert any("已由 Owner 接受" in row["source_status"] for row in all_rows)
    assert any(row["in_contract"] is None for row in all_rows)
    assert any(row["in_contract"] is False for row in all_rows)
    # each source file exists and hash is non-empty
    assert all(len(m["sha256"]) == 64 for m in parsed["modules"])