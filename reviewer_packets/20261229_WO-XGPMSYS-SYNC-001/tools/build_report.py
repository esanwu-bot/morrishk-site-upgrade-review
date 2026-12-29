"""根据数据集、执行结果和回读校验结果生成 WO-XGPMSYS-SYNC-001 七项完成报告。

用法：python -I build_report.py <dataset.json> <result.json|-> <verify.json|-> <before_dir> <输出.md>
"""
import collections
import json
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import xgpm_client as x  # noqa: E402

STATUS_ORDER = ["未实现", "开发中", "待测试", "已实现", "已验收", "暂停"]
MODULE_LABEL = {"MORRISHK_SITE": "Morrishk 独立站", "DSBIT": "Ds Bit", "MORRISHK_DSBIT_INTEGRATION": "Morrishk-Ds Bit 对接", None: "跨模块"}
OWNER_LABEL = {
    "OWNER_ACCEPTED": "OWNER_ACCEPTED",
    "OWNER_ACCEPTED_WITH_DISCLOSURE": "OWNER_ACCEPTED_WITH_DISCLOSURE",
    "PENDING": "PENDING",
    "NOT_SUBMITTED": "NOT_SUBMITTED",
    "OWNER_REJECTED": "OWNER_REJECTED",
}


def cell(value):
    return str(value if value not in (None, "") else "—").replace("|", "\\|").replace("\n", " ")


def load(path):
    if path in (None, "-"):
        return None
    return x.load_json(path)


def short(sha):
    return sha[:10] + "…" if sha else "—"


def main(argv):
    ds, result, verify, before_dir, out_path = argv[1], argv[2], argv[3], argv[4], argv[5]
    ds = load(ds)
    result = load(result) or {}
    verify = load(verify) or {}
    before = x.load_json(os.path.join(before_dir, "function_points.json"))["items"]
    before_by_code = {f["function_code"]: f for f in before}
    wos = ds["work_orders"]
    fns = {f["code"]: f for f in ds["functions"]}
    res_by_key = {r["key"]: r for r in result.get("work_orders", [])}
    wo_by_code = collections.defaultdict(list)
    for wo in wos:
        for c in wo.get("function_codes", []):
            wo_by_code[c].append(wo["key"])
    L = []
    L.append("# WO-XGPMSYS-SYNC-001 完成报告\n")
    L.append("| 项 | 嵌入值 |\n|---|---|")
    L.append(f"| 任务 | `WO-XGPMSYS-SYNC-001` 现状同步 |")
    L.append(f"| 执行方 | ZCode Handler（通过 xgPmSys 本地 API） |")
    L.append(f"| Owner 最终确认 | `PENDING` |")
    L.append(f"| Gemini 独立复核 | `PENDING`（本会话无 Gemini 通道，已备复核包） |")
    L.append(f"| 导入历史工单 | {len(wos)} 条（识别 {len(wos) + len(ds.get('excluded', []))} 个编号/编号组，排除 {len(ds.get('excluded', []))} 个） |")
    L.append(f"| 功能点 | {len(fns)} / {len(before)} 条纳入本次同步规则评估 |")
    L.append("")

    # ---------- 1 ----------
    L.append("## 1. 128 个功能点的最新状态及变化\n")
    after_status = {c: f["status"] for c, f in fns.items()}
    mods = collections.OrderedDict()
    for f in before:
        mods.setdefault(f["module_name"], []).append(f)
    L.append("### 1.1 状态分布（同步前 → 同步后）\n")
    L.append("| 模块 | " + " | ".join(STATUS_ORDER) + " | 合计 |")
    L.append("|---|" + "---|" * (len(STATUS_ORDER) + 1))
    tot_b = collections.Counter()
    tot_a = collections.Counter()
    for m, items in mods.items():
        b = collections.Counter(f["status"] for f in items)
        a = collections.Counter(after_status.get(f["function_code"], f["status"]) for f in items)
        tot_b.update(b)
        tot_a.update(a)
        L.append(f"| {m} | " + " | ".join(f"{b[s]} → {a[s]}" for s in STATUS_ORDER) + f" | {len(items)} |")
    L.append("| **合计** | " + " | ".join(f"**{tot_b[s]} → {tot_a[s]}**" for s in STATUS_ORDER) + f" | **{len(before)}** |")
    changed = [f for f in before if after_status.get(f["function_code"], f["status"]) != f["status"]]
    L.append(f"\n状态发生变化的功能点：**{len(changed)}** 条；未变化：**{len(before) - len(changed)}** 条。\n")
    L.append("### 1.2 状态变化明细\n")
    L.append("| 功能码 | 功能 | 原始状态（source_status，未改动） | 同步前 | 同步后 | 关联工单 | 变化依据 |")
    L.append("|---|---|---|---|---|---|---|")
    for f in changed:
        c = f["function_code"]
        note = fns.get(c, {}).get("remarks", "")
        L.append(f"| {c} | {cell(f['name'])} | {cell(f['source_status'])} | {f['status']} | {after_status[c]} | {cell(', '.join(wo_by_code.get(c, [])))} | {cell(note)} |")
    L.append("\n### 1.3 全部 128 个功能点现状\n")
    L.append("| 功能码 | 模块 | 功能 | 原始状态（未改动） | 当前 status | 关联工单数 | 有 Owner 明确接受证据的交付 |")
    L.append("|---|---|---|---|---|---|---|")
    accepted_codes = collections.defaultdict(list)
    for wo in wos:
        if wo["owner_acceptance_status"].startswith("OWNER_ACCEPTED"):
            for c in wo.get("function_codes", []):
                accepted_codes[c].append(wo["key"])
    for f in before:
        c = f["function_code"]
        L.append(f"| {c} | {f['module_name']} | {cell(f['name'])} | {cell(f['source_status'])} | {after_status.get(c, f['status'])} | {len(wo_by_code.get(c, []))} | {cell(', '.join(accepted_codes.get(c, [])))} |")
    acc_cands = sorted(c for c in accepted_codes if after_status.get(c) == "已实现")
    L.append(f"\n**功能级「已验收」候选（本轮未标记，待 Owner 确认）**：{len(acc_cands)} 个 — {cell(', '.join(acc_cands))}")
    L.append("")

    # ---------- 2 ----------
    L.append("## 2. 历史工单：识别数量与导入数量\n")
    acts = collections.Counter(r.get("action") for r in result.get("work_orders", []))
    L.append(f"- 本次导入 **{len(wos)}** 条历史工单（新建 {acts.get('created', 0)}，更新 {acts.get('updated', 0)}，无变化 {acts.get('unchanged', 0)}）。")
    L.append(f"- 仅在规划中出现、未见启动/交付证据而**未导入**的编号：{len(ds.get('excluded', []))} 个（见 2.2）。")
    L.append(f"- xgPmSys 当前工单总数：{verify.get('checks', {}).get('work_orders_total_now', '（待回读）')}。\n")
    L.append("### 2.1 已导入工单\n")
    L.append("| xgPmSys 单号 | 原始编号 | 标题 | 类型 | 执行状态 | Reviewer | Owner 验收 | 固定提交 | 功能点 |")
    L.append("|---|---|---|---|---|---|---|---|---|")
    for wo in wos:
        r = res_by_key.get(wo["key"], {})
        L.append(f"| {cell(r.get('work_order_no', '（待执行）'))} | `{wo['key']}` | {cell(wo['title'])} | {wo['type']} | {wo['status']} | {cell(wo.get('reviewer_result'))} | {OWNER_LABEL.get(wo['owner_acceptance_status'], wo['owner_acceptance_status'])} | `{short(wo.get('commit_sha'))}` | {cell(', '.join(wo.get('function_codes', [])))} |")
    L.append("\n### 2.2 识别但未导入的编号\n")
    L.append("| 编号 | 名称 | 未导入原因 |\n|---|---|---|")
    for e in ds.get("excluded", []):
        L.append(f"| `{e['key']}` | {cell(e.get('title'))} | {cell(e.get('reason'))} |")
    L.append("")

    # ---------- 3 ----------
    L.append("## 3. 功能点与工单映射\n")
    L.append("| 工单 | 关联功能点（" + "个".join([]) + "） |\n|---|---|")
    for wo in wos:
        codes = wo.get("function_codes", [])
        L.append(f"| `{wo['key']}` | {len(codes)}：{cell(', '.join(codes))} |")
    linked = sum(1 for f in before if wo_by_code.get(f["function_code"]))
    multi = [(f["function_code"], wo_by_code[f["function_code"]]) for f in before if len(wo_by_code.get(f["function_code"], [])) > 1]
    L.append(f"\n- 已关联工单的功能点：**{linked} / {len(before)}**；未关联：**{len(before) - linked}**（主要是尚无实现证据的规划功能）。")
    L.append(f"- 关联到多个工单的功能点：{len(multi)} 个 — " + cell("; ".join(f"{c}←{', '.join(v)}" for c, v in multi)))
    L.append("")

    # ---------- 4 ----------
    L.append("## 4. Git 提交与测试证据完整性\n")
    L.append("| 工单 | 提交（已核验/已列） | 测试证据 | Reviewer 原文出处 | Owner 决定原文出处 | 置信度 |")
    L.append("|---|---|---|---|---|---|")
    agg = collections.Counter()
    for wo in wos:
        ev = wo.get("evidence", {})
        commits = ev.get("commits", [])
        verified = sum(1 for c in commits if c.get("verified"))
        rv = ev.get("reviewer", {})
        ow = ev.get("owner", {})
        has_r = bool(rv.get("quote")) and rv.get("decision") != "NOT_FOUND_IN_SEARCHED_SCOPE"
        has_o = bool(ow.get("quote")) and ow.get("decision") != "NOT_FOUND_IN_SEARCHED_SCOPE"
        has_t = bool(ev.get("test_evidence")) and "NOT_FOUND" not in ev.get("test_evidence", "")
        agg["commits_listed"] += len(commits)
        agg["commits_verified"] += verified
        agg["with_test"] += has_t
        agg["with_reviewer"] += has_r
        agg["with_owner"] += has_o
        agg["total"] += 1
        L.append(f"| `{wo['key']}` | {verified}/{len(commits)} | {'有' if has_t else '缺'} | {cell(rv.get('source') or '缺')} | {cell(ow.get('source') or '缺')} | {cell(ev.get('confidence'))} |")
    L.append(f"\n- 提交 SHA：列出 {agg['commits_listed']} 个，其中 `git cat-file` 核验存在 {agg['commits_verified']} 个。")
    L.append(f"- 有测试证据记录的工单：{agg['with_test']} / {agg['total']}（均为文档/日志记录，本轮未复跑）。")
    L.append(f"- 有 Reviewer 独立结论原文的工单：{agg['with_reviewer']} / {agg['total']}。")
    L.append(f"- 有 Owner 明确决定原文的工单：{agg['with_owner']} / {agg['total']}。")
    L.append("")

    # ---------- 5 ----------
    L.append("## 5. Gemini 独立复核结论\n")
    L.append("`GEMINI_INDEPENDENT_REVIEW: PENDING`")
    L.append("")
    L.append("本会话没有可调用的 Gemini 通道，未获得、也不会代写 Gemini 结论。复核包见 `gemini_review/` 目录（含数据集、变更前后导出、执行结果、回读校验、本报告与 SHA256SUMS）。")
    L.append("")

    # ---------- 6 ----------
    L.append("## 6. 需要核实或 Owner 决定的事项\n")
    for i, d in enumerate(ds.get("owner_decisions", []), 1):
        L.append(f"{i}. **{cell(d.get('title'))}** — {d.get('detail', '')}")
    prot = [p for p in (result.get("work_orders") or []) if p.get("protected_diff_not_applied")]
    if prot:
        L.append(f"\n已有工单中 Owner 验收字段与证据不一致、**未被自动改写**的记录：{len(prot)} 条 — " + cell(", ".join(p["key"] for p in prot)))
    L.append("")

    # ---------- 7 ----------
    L.append("## 7. 建议的下一批开发工单（仅建议，未创建）\n")
    for i, s in enumerate(ds.get("suggestions", []), 1):
        L.append(f"{i}. **{cell(s.get('title'))}** — {s.get('scope', '')} 前置：{s.get('precondition', '')}")
    L.append("")
    L.append("---\n")
    L.append("本轮只做现状同步，到此停止，等待 Owner 确认下一步。未修改业务源码/数据库、未修改账号权限、未推送、未部署、未改变已有 Owner 验收状态、未创建新开发工单。")
    text = "\n".join(L) + "\n"
    with open(out_path, "w", encoding="utf-8", newline="\n") as fh:
        fh.write(text)
    print(out_path, len(text))


if __name__ == "__main__":
    main(sys.argv)
