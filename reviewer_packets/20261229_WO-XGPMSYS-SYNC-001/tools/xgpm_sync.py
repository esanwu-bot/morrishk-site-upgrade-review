"""WO-XGPMSYS-SYNC-001 幂等同步引擎（仅标准库；只访问本地回环地址的 xgPmSys API）。

用法（均需 XGPMS_USER / XGPMS_PWD 环境变量，口令不落盘）：
  python -I xgpm_sync.py validate <dataset.json>              # 只校验数据集，不联网
  python -I xgpm_sync.py plan     <dataset.json>              # 只读：拉取现状并计算计划
  python -I xgpm_sync.py apply    <dataset.json> <result.json># 执行写入（先 plan，再逐项写入）
  python -I xgpm_sync.py verify   <dataset.json> <before_dir> <result.json>  # 回读校验

幂等与保护规则：
  1. 工单以 description 首行同步键 "[SYNC] WO-XGPMSYS-SYNC-001 key=<原始工单号>" 识别；
     已存在则不新建，只对受管字段做差异 PATCH；同一键出现多条时报告重复且不再写入。
  2. 已存在工单的 owner_acceptance_status / owner_acceptance_note 永不通过 PATCH 改写；
     与数据集不一致时只记录为 OWNER_ACCEPTANCE_DIFF_NOT_APPLIED。
  3. 功能点只更新 status / current_version / remarks；source_status、owner_confirmed 等不触碰。
"""
import json
import os
import re
import sys
from datetime import date

if hasattr(sys.stdout, "reconfigure"):
    sys.stdout.reconfigure(encoding="utf-8")

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import xgpm_client as x  # noqa: E402

SYNC_ID = "WO-XGPMSYS-SYNC-001"
KEY_PREFIX = f"[SYNC] {SYNC_ID} key="
MANAGED_FIELDS = (
    "module_id",
    "title",
    "type",
    "executor_agent",
    "status",
    "actual_end_date",
    "implementation_branch",
    "commit_sha",
    "test_result",
    "reviewer_result",
    "description",
)
PROTECTED_FIELDS = ("owner_acceptance_status", "owner_acceptance_note")
WO_TYPES = ["开发", "修复", "优化", "测试", "部署"]
WO_STATUSES = ["待处理", "进行中", "待审核", "待验收", "已完成", "阻塞", "取消"]
FUNCTION_STATUSES = ["未实现", "开发中", "待测试", "已实现", "已验收", "暂停"]
OWNER_STATUSES = ["NOT_SUBMITTED", "PENDING", "OWNER_ACCEPTED", "OWNER_ACCEPTED_WITH_DISCLOSURE", "OWNER_REJECTED"]
FUNCTION_FIELDS = ("status", "current_version", "remarks")
PROVENANCE_NOTE = f"由 ZCode Handler 通过 API 执行 {SYNC_ID} 现状同步创建；内容为历史证据转录，非 Owner 本人在本系统操作。"


def key_line(key):
    return KEY_PREFIX + key


def norm(value):
    """API 把空值返回为 None；统一成空串便于比较。"""
    return "" if value is None else value


def desc_text(wo):
    body = (wo.get("description") or "").strip()
    return key_line(wo["key"]) + ("\n" + body if body else "")


def load(path):
    with open(path, encoding="utf-8") as fh:
        return json.load(fh)


def validate_dataset(ds):
    errors = []
    keys = [w["key"] for w in ds["work_orders"]]
    if len(keys) != len(set(keys)):
        errors.append("work_orders.key 存在重复")
    for w in ds["work_orders"]:
        k = w["key"]
        if re.search(r"\s", k):
            errors.append(f"{k}: key 不能含空白")
        if w["type"] not in WO_TYPES:
            errors.append(f"{k}: type 非法 {w['type']}")
        if w["status"] not in WO_STATUSES:
            errors.append(f"{k}: status 非法 {w['status']}")
        if w["owner_acceptance_status"] not in OWNER_STATUSES:
            errors.append(f"{k}: owner_acceptance_status 非法")
        if w.get("module") and w["module"] not in ds["modules"]:
            errors.append(f"{k}: module 非法 {w['module']}")
        if len(desc_text(w)) > 60000:
            errors.append(f"{k}: description 过长")
        if len(w["title"]) > 255:
            errors.append(f"{k}: title 超过 255")
        if len(w.get("reviewer_result") or "") > 512:
            errors.append(f"{k}: reviewer_result 超过 512")
        if len(w.get("owner_acceptance_note") or "") > 512:
            errors.append(f"{k}: owner_acceptance_note 超过 512")
        if len(w.get("implementation_branch") or "") > 255:
            errors.append(f"{k}: implementation_branch 超过 255")
        if len(w.get("executor_agent") or "") > 128:
            errors.append(f"{k}: executor_agent 超过 128")
        sha = w.get("commit_sha")
        if sha and not re.fullmatch(r"[0-9a-f]{40}", sha):
            errors.append(f"{k}: commit_sha 不是 40 位小写十六进制")
        for f in ("actual_end_date",):
            v = w.get(f)
            if v:
                try:
                    date.fromisoformat(v)
                except ValueError:
                    errors.append(f"{k}: {f} 不是 ISO 日期")
        for code in w.get("function_codes", []):
            if not re.fullmatch(r"[MDI]-\d{3}", code):
                errors.append(f"{k}: function_codes 非法 {code}")
    codes = [f["code"] for f in ds["functions"]]
    if len(codes) != len(set(codes)):
        errors.append("functions.code 存在重复")
    for f in ds["functions"]:
        if f["status"] not in FUNCTION_STATUSES:
            errors.append(f"{f['code']}: status 非法 {f['status']}")
        if "source_status" in f or "owner_confirmed" in f:
            errors.append(f"{f['code']}: 数据集不得包含 source_status / owner_confirmed")
    return errors


def desired_wo(ds, wo):
    return {
        "module_id": ds["modules"].get(wo.get("module")) if wo.get("module") else None,
        "title": wo["title"].strip(),
        "type": wo["type"],
        "executor_agent": wo.get("executor_agent") or None,
        "status": wo["status"],
        "actual_end_date": wo.get("actual_end_date") or None,
        "implementation_branch": wo.get("implementation_branch") or None,
        "commit_sha": wo.get("commit_sha") or None,
        "test_result": wo.get("test_result") or None,
        "reviewer_result": wo.get("reviewer_result") or None,
        "description": desc_text(wo),
    }


def fetch_state(token):
    funcs, _ = x.get_all(token, "/api/function-points", {}, 1000)
    summaries, _ = x.get_all(token, "/api/work-orders", {}, 500)
    details = {}
    for s in summaries:
        st, d = x.call("GET", f"/api/work-orders/{s['id']}", token=token)
        if st != 200:
            raise SystemExit(f"读取工单 {s['id']} 失败 HTTP {st}")
        details[s["id"]] = d
    return funcs, details


def index_by_key(details):
    out = {}
    for wo in details.values():
        first = (wo.get("description") or "").split("\n", 1)[0].strip()
        if first.startswith(KEY_PREFIX):
            out.setdefault(first[len(KEY_PREFIX):].strip(), []).append(wo)
    return out


def plan_work_orders(ds, by_key, code_to_id):
    plan = []
    for wo in ds["work_orders"]:
        want = desired_wo(ds, wo)
        want_links = sorted(code_to_id[c] for c in wo.get("function_codes", []))
        found = by_key.get(wo["key"], [])
        item = {"key": wo["key"], "changed_fields": [], "protected_diff": {}, "links_changed": False}
        if len(found) > 1:
            item.update(action="duplicate_error", ids=[f["id"] for f in found])
            plan.append(item)
            continue
        if not found:
            item.update(action="create", links_changed=bool(want_links))
            plan.append(item)
            continue
        cur = found[0]
        diff = [f for f in MANAGED_FIELDS if norm(cur.get(f)) != norm(want[f])]
        cur_links = sorted(f["id"] for f in cur.get("functions", []))
        prot = {f: {"current": cur.get(f), "dataset": wo.get(f)} for f in PROTECTED_FIELDS if norm(cur.get(f)) != norm(wo.get(f))}
        item.update(
            action="update" if (diff or cur_links != want_links) else "unchanged",
            id=cur["id"],
            work_order_no=cur["work_order_no"],
            changed_fields=diff,
            links_changed=cur_links != want_links,
            protected_diff=prot,
        )
        plan.append(item)
    return plan


def plan_functions(ds, funcs):
    by_code = {f["function_code"]: f for f in funcs}
    plan = []
    for want in ds["functions"]:
        cur = by_code.get(want["code"])
        if not cur:
            plan.append({"code": want["code"], "action": "missing_error"})
            continue
        diff = [f for f in FUNCTION_FIELDS if norm(cur.get(f)) != norm(want.get(f))]
        plan.append({
            "code": want["code"],
            "id": cur["id"],
            "action": "update" if diff else "unchanged",
            "changed_fields": diff,
            "before": {f: cur.get(f) for f in diff},
            "after": {f: want.get(f) for f in diff},
        })
    return plan


def cmd_validate(ds_path):
    ds = load(ds_path)
    errors = validate_dataset(ds)
    print(json.dumps({"work_orders": len(ds["work_orders"]), "functions": len(ds["functions"]), "errors": errors}, ensure_ascii=False, indent=2))
    return 1 if errors else 0


def cmd_plan(ds_path):
    ds = load(ds_path)
    errors = validate_dataset(ds)
    if errors:
        raise SystemExit("数据集校验失败：" + "; ".join(errors))
    token, _ = x.login()
    funcs, details = fetch_state(token)
    code_to_id = {f["function_code"]: f["id"] for f in funcs}
    missing = sorted({c for w in ds["work_orders"] for c in w.get("function_codes", []) if c not in code_to_id})
    if missing:
        raise SystemExit(f"数据集引用了不存在的功能点：{missing}")
    wo_plan = plan_work_orders(ds, index_by_key(details), code_to_id)
    fn_plan = plan_functions(ds, funcs)
    out = {
        "existing_work_orders_total": len(details),
        "existing_sync_keyed": sum(len(v) for v in index_by_key(details).values()),
        "work_order_plan": {a: sum(1 for p in wo_plan if p["action"] == a) for a in ("create", "update", "unchanged", "duplicate_error")},
        "function_plan": {a: sum(1 for p in fn_plan if p["action"] == a) for a in ("update", "unchanged", "missing_error")},
        "protected_diffs": [p for p in wo_plan if p.get("protected_diff")],
        "work_orders": wo_plan,
        "functions": fn_plan,
    }
    print(json.dumps(out, ensure_ascii=False, indent=2))
    return 0


def cmd_apply(ds_path, result_path):
    ds = load(ds_path)
    errors = validate_dataset(ds)
    if errors:
        raise SystemExit("数据集校验失败：" + "; ".join(errors))
    token, _ = x.login()
    funcs, details = fetch_state(token)
    code_to_id = {f["function_code"]: f["id"] for f in funcs}
    missing = sorted({c for w in ds["work_orders"] for c in w.get("function_codes", []) if c not in code_to_id})
    if missing:
        raise SystemExit(f"数据集引用了不存在的功能点：{missing}")
    by_key = index_by_key(details)
    wo_plan = plan_work_orders(ds, by_key, code_to_id)
    fn_plan = plan_functions(ds, funcs)
    dup = [p for p in wo_plan if p["action"] == "duplicate_error"]
    if dup:
        raise SystemExit(f"存在重复同步键，停止写入：{dup}")

    results = {"sync_id": SYNC_ID, "work_orders": [], "functions": [], "errors": []}
    by_key_items = {w["key"]: w for w in ds["work_orders"]}

    # ---- 工单 ----
    for p in wo_plan:
        wo = by_key_items[p["key"]]
        want = desired_wo(ds, wo)
        links = [code_to_id[c] for c in wo.get("function_codes", [])]
        rec = {"key": p["key"], "planned_action": p["action"]}
        try:
            if p["action"] == "create":
                payload = dict(want, project_id=ds["project_id"], function_ids=links,
                               owner_acceptance_status=wo["owner_acceptance_status"],
                               owner_acceptance_note=wo.get("owner_acceptance_note") or None)
                st, body = x.call("POST", "/api/work-orders", token=token, body=payload)
                if st != 200:
                    results["errors"].append({"key": p["key"], "step": "create", "http": st, "body": body})
                    rec["action"] = "error"
                    results["work_orders"].append(rec)
                    continue
                rec.update(action="created", id=body["id"], work_order_no=body["work_order_no"],
                           owner_accepted_at=body.get("owner_accepted_at"))
                st2, log = x.call("POST", f"/api/work-orders/{body['id']}/logs", token=token,
                                  body={"note": PROVENANCE_NOTE, "action": "comment"})
                rec["provenance_log_http"] = st2
            elif p["action"] == "update":
                cur = by_key[p["key"]][0]
                patch = {f: want[f] for f in p["changed_fields"]}
                if p["links_changed"]:
                    patch["function_ids"] = links
                if patch:
                    st, body = x.call("PATCH", f"/api/work-orders/{cur['id']}", token=token, body=patch)
                    if st != 200:
                        results["errors"].append({"key": p["key"], "step": "patch", "http": st, "body": body})
                        rec.update(action="error", id=cur["id"])
                        results["work_orders"].append(rec)
                        continue
                rec.update(action="updated", id=cur["id"], work_order_no=cur["work_order_no"],
                           changed_fields=p["changed_fields"], links_changed=p["links_changed"])
            else:
                rec.update(action="unchanged", id=p.get("id"), work_order_no=p.get("work_order_no"))
            if p.get("protected_diff"):
                rec["protected_diff_not_applied"] = p["protected_diff"]
        except Exception as exc:  # 记录后继续，最后统一汇报
            results["errors"].append({"key": p["key"], "step": "exception", "message": repr(exc)})
            rec["action"] = "error"
        results["work_orders"].append(rec)

    # ---- 功能点 ----
    for p in fn_plan:
        rec = {"code": p["code"], "planned_action": p["action"]}
        try:
            if p["action"] == "update":
                want = next(f for f in ds["functions"] if f["code"] == p["code"])
                patch = {f: want.get(f) for f in p["changed_fields"]}
                st, body = x.call("PATCH", f"/api/function-points/{p['id']}", token=token, body=patch)
                if st != 200:
                    results["errors"].append({"code": p["code"], "step": "patch", "http": st, "body": body})
                    rec["action"] = "error"
                else:
                    rec.update(action="updated", changed_fields=p["changed_fields"], before=p["before"], after=p["after"])
            else:
                rec.update(action=p["action"])
        except Exception as exc:
            results["errors"].append({"code": p["code"], "step": "exception", "message": repr(exc)})
            rec["action"] = "error"
        results["functions"].append(rec)

    summary = {
        "work_orders": {a: sum(1 for r in results["work_orders"] if r["action"] == a) for a in ("created", "updated", "unchanged", "error")},
        "functions": {a: sum(1 for r in results["functions"] if r["action"] == a) for a in ("updated", "unchanged", "error")},
        "errors": len(results["errors"]),
        "protected_diffs_not_applied": sum(1 for r in results["work_orders"] if r.get("protected_diff_not_applied")),
    }
    results["summary"] = summary
    x.dump(result_path, results)
    print(json.dumps(summary, ensure_ascii=False, indent=2))
    return 1 if results["errors"] else 0


def cmd_verify(ds_path, before_dir, result_path):
    ds = load(ds_path)
    token, _ = x.login()
    funcs, details = fetch_state(token)
    report = {"checks": {}, "problems": []}
    by_key = index_by_key(details)
    code_to_id = {f["function_code"]: f["id"] for f in funcs}
    for wo in ds["work_orders"]:
        found = by_key.get(wo["key"], [])
        if len(found) != 1:
            report["problems"].append({"key": wo["key"], "issue": f"同步键记录数={len(found)}（应为 1）"})
            continue
        cur = found[0]
        want = desired_wo(ds, wo)
        diff = [f for f in MANAGED_FIELDS if norm(cur.get(f)) != norm(want[f])]
        if diff:
            report["problems"].append({"key": wo["key"], "issue": f"受管字段不一致：{diff}"})
        links = sorted(f["id"] for f in cur.get("functions", []))
        if links != sorted(code_to_id[c] for c in wo.get("function_codes", [])):
            report["problems"].append({"key": wo["key"], "issue": "功能点关联不一致"})
        for f in PROTECTED_FIELDS:
            if norm(cur.get(f)) != norm(wo.get(f)):
                report["problems"].append({"key": wo["key"], "issue": f"{f} 与数据集不一致（未自动改写，需 Owner 确认）", "current": cur.get(f)})
    report["checks"]["work_orders_with_sync_key"] = sum(len(v) for v in by_key.values())
    report["checks"]["work_orders_dataset"] = len(ds["work_orders"])
    report["checks"]["work_orders_total_now"] = len(details)
    report["checks"]["duplicate_keys"] = sorted(k for k, v in by_key.items() if len(v) > 1)

    before = x.load_json(os.path.join(before_dir, "function_points.json"))["items"]
    before_by_code = {f["function_code"]: f for f in before}
    protected_fn = ("source_status", "source_file", "source_section", "owner_confirmed", "acceptance_criteria", "name", "in_contract", "priority")
    fn_changes = {"status": [], "current_version": [], "remarks": []}
    for cur in funcs:
        old = before_by_code.get(cur["function_code"])
        if not old:
            report["problems"].append({"code": cur["function_code"], "issue": "变更前快照中不存在"})
            continue
        for f in protected_fn:
            if cur.get(f) != old.get(f):
                report["problems"].append({"code": cur["function_code"], "issue": f"受保护字段被改动：{f}"})
        for f in fn_changes:
            if norm(cur.get(f)) != norm(old.get(f)):
                fn_changes[f].append({"code": cur["function_code"], "before": old.get(f), "after": cur.get(f)})
    want_fn = {f["code"]: f for f in ds["functions"]}
    for cur in funcs:
        w = want_fn.get(cur["function_code"])
        if not w:
            continue
        diff = [f for f in FUNCTION_FIELDS if norm(cur.get(f)) != norm(w.get(f))]
        if diff:
            report["problems"].append({"code": cur["function_code"], "issue": f"功能点字段与数据集不一致：{diff}"})
    report["checks"]["function_points_total"] = len(funcs)
    report["checks"]["function_points_dataset"] = len(ds["functions"])
    report["checks"]["function_status_counts"] = {s: sum(1 for f in funcs if f["status"] == s) for s in FUNCTION_STATUSES}
    report["checks"]["function_changes"] = fn_changes
    report["checks"]["linked_function_counts"] = {}
    for cur in funcs:
        n = sum(1 for wo in details.values() if cur["id"] in [f["id"] for f in wo.get("functions", [])])
        report["checks"]["linked_function_counts"][cur["function_code"]] = n
    report["checks"]["functions_with_links"] = sum(1 for n in report["checks"]["linked_function_counts"].values() if n > 0)
    before_wos = x.load_json(os.path.join(before_dir, "work_orders.json"))
    report["checks"]["work_orders_before"] = before_wos.get("total")
    unsynced = [wo for wo in details.values() if not (wo.get("description") or "").startswith(KEY_PREFIX)]
    report["checks"]["work_orders_not_from_sync"] = [wo["work_order_no"] for wo in unsynced]
    if result_path:
        results = load(result_path)
        report["checks"]["apply_summary"] = results.get("summary")
    report["ok"] = not report["problems"]
    print(json.dumps(report, ensure_ascii=False, indent=2))
    return 0 if report["ok"] else 1


def main(argv):
    cmd = argv[1] if len(argv) > 1 else ""
    if cmd == "validate":
        return cmd_validate(argv[2])
    if cmd == "plan":
        return cmd_plan(argv[2])
    if cmd == "apply":
        return cmd_apply(argv[2], argv[3])
    if cmd == "verify":
        return cmd_verify(argv[2], argv[3], argv[4] if len(argv) > 4 else None)
    print(__doc__)
    return 2


if __name__ == "__main__":
    sys.exit(main(sys.argv))
