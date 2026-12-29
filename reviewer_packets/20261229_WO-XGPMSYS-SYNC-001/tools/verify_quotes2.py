"""逐条核验 Reviewer / Owner 原文引用是否存在于其声称的出处（加强版，只读）。

用法：python -I -X utf8 verify_quotes2.py <out.json> <dataset.json|agent_*.json> ...
输入两种结构：
  dataset.json : work_orders[].evidence.reviewer / evidence.owner
  agent_*.json  : work_orders[].reviewer / .owner
每条输出：status ∈ VERBATIM_HIT / PARTIAL_HIT / NOT_FOUND / SOURCE_UNRESOLVED / NO_QUOTE
  VERBATIM_HIT       所有片段在同一出处文件中逐字命中（去空白、去 ** 与反引号后）
  PARTIAL_HIT       部分片段命中，缺失片段列出
  NOT_FOUND         出处已定位，但没有任何片段命中
  SOURCE_UNRESOLVED 无法定位出处（不推定命中）
候选出处来源：三个仓库中的 40 位/短 SHA 提交树、分支名（含带“...”的缩写）、审核仓库主工作树未跟踪文件、
绝对路径文件/目录、zip 包内文件、“同上”沿用上一条。
"""
import glob
import json
import os
import re
import subprocess
import sys
import zipfile

REPOS = {
    "review": r"E:\workspace\独立站\morrishk-site-upgrade-review",
    "morrishk-site": r"E:\workspace\独立站\morrishk-site",
    "icpdf-extractor": r"E:\workspace\icpdf-extractor",
}
REVIEW_REPO = REPOS["review"]
WIN_PATH_RE = re.compile(r"[A-Za-z]:\\[^\s\"'「」（）()，；]+?(?=[\s\"'「」（）()，；]|$)")
SHA_RE = re.compile(r"(?<![\w-])[0-9a-f]{7,40}(?![\w-])")
REL_RE = re.compile(r"[\w\-./\[\]()\u4e00-\u9fff（）]+\.(?:md|txt|json|tsv|csv|html)")
BRANCH_RE = re.compile(r"(?:origin/)?((?:review|docs|feat|fix|candidate|test|integration|security|backup|merge-prep)/[\w\-./]+)")
ZIP_ENTRY_RE = re.compile(r"([\w\-.（）]+\.(?:md|txt|json))\s*[）)]\s*$")


def run(args):
    r = subprocess.run(args, capture_output=True)
    return r.returncode, r.stdout.decode("utf-8", "replace")


def norm(text):
    text = text.replace("**", "").replace("`", "").replace("“", '"').replace("”", '"').replace("’", "'").replace("‘", "'")
    return re.sub(r"\s+", "", text)


def fragments(quote):
    parts = re.split(r"……|\.\.\.|…", quote or "")
    out = []
    for p in parts:
        p = norm(p).strip("；;，,。 ")
        if len(p) < 4 or "NOT_FOUND" in p or "未展开全文" in p or "未转录" in p or "占位" in p:
            continue
        out.append(p)
    return list(dict.fromkeys(out))


_tree_cache = {}


def tree(repo, sha):
    key = (repo, sha)
    if key not in _tree_cache:
        code, out = run(["git", "-C", REPOS[repo], "ls-tree", "-r", "--name-only", sha])
        _tree_cache[key] = [l for l in out.splitlines() if l.strip()] if code == 0 else []
    return _tree_cache[key]


_text_cache = {}


def git_text(repo, sha, path):
    key = (repo, sha, path)
    if key not in _text_cache:
        code, out = run(["git", "-C", REPOS[repo], "show", f"{sha}:{path}"])
        _text_cache[key] = out if code == 0 and not out.startswith("fatal") else None
    return _text_cache[key]


def file_text(path):
    try:
        return open(path, encoding="utf-8", errors="replace").read()
    except OSError:
        return None


def all_remote_branches():
    code, out = run(["git", "-C", REVIEW_REPO, "for-each-ref", "--format=%(refname:short)", "refs/remotes/origin"])
    return out.split() if code == 0 else []


NON_GIT_DIRS = [r"C:\Users\Administrator\Doubao\chats"]
_heads_cache = []


def all_remote_heads():
    """全部远端分支头的完整 SHA（去重），用于按路径后缀兜底定位。"""
    if not _heads_cache:
        code, out = run(["git", "-C", REVIEW_REPO, "for-each-ref", "--format=%(objectname)", "refs/remotes/origin"])
        _heads_cache.extend(dict.fromkeys(o for o in out.split() if len(o) == 40))
    return _heads_cache


def gather(source, target_commit, prev_cands):
    cands = []  # list of (label, getter)

    def add(label, getter):
        if all(label != l for l, _ in cands):
            cands.append((label, getter))

    source = source or ""
    extra = source
    if source.startswith("同上"):
        extra = re.sub(r"^同上[^\w]*", "", source)
        if not extra.strip():
            return list(prev_cands)
    text_all = extra + " " + (target_commit or "")

    # 1) 提交：三个仓库分别解析短 SHA / 40 位 SHA
    commits = []  # (repo, full)
    for s in dict.fromkeys(SHA_RE.findall(text_all)):
        for repo in REPOS:
            code, out = run(["git", "-C", REPOS[repo], "rev-parse", "--verify", "-q", s + "^{commit}"])
            if code == 0 and out.strip():
                commits.append((repo, out.strip()))
    # 2) 分支名（含缩写“...”）：解析为提交
    branches = []
    for br in dict.fromkeys(BRANCH_RE.findall(text_all)):
        br = br.rstrip(".")
        if "..." in br:
            prefix = br.split("...")[0]
            for full in all_remote_branches():
                if full.startswith(prefix):
                    branches.append(full)
        else:
            branches.append(br)
    for br in dict.fromkeys(branches):
        for ref in (f"refs/remotes/origin/{br}", f"refs/heads/{br}"):
            code, out = run(["git", "-C", REVIEW_REPO, "rev-parse", "--verify", "-q", ref + "^{commit}"])
            if code == 0 and out.strip():
                commits.append(("review", out.strip()))
                break
    commits = list(dict.fromkeys(commits))

    rels = list(dict.fromkeys(r.lstrip("@:： ") for r in REL_RE.findall(text_all)))
    # 无扩展名的文件名线索（全大写 + 下划线，如 NEXT_PHASE_READINESS_SUMMARY）
    tokens = [t for t in re.findall(r"\b[A-Z][A-Z0-9]+(?:_[A-Z0-9]+){1,}\b", text_all) if len(t) >= 12 and t not in ("NOT_FOUND_IN_SEARCHED_SCOPE",)]
    matchers = [(os.path.basename(re.sub(r"[（）()\s]+$", "", r)), True) for r in rels]
    matchers += [(t, False) for t in tokens]
    for key, exact in matchers:
        for repo, sha in commits:
            for path in tree(repo, sha):
                base = os.path.basename(path)
                if (path.endswith(key) if exact else (key in base and base.endswith(".md"))):
                    add(f"{repo}@{sha[:10]}:{path}", lambda repo=repo, sha=sha, path=path: git_text(repo, sha, path))
        for root in (REVIEW_REPO,):
            for rel in rels:
                local = os.path.join(root, rel)
                if os.path.isfile(local):
                    add(f"worktree:{rel}", lambda local=local: file_text(local))

    # 3) 绝对路径：文件 / 目录 / zip
    for p in WIN_PATH_RE.findall(source):
        p = p.rstrip("。；;，,")
        if os.path.isfile(p):
            if p.lower().endswith(".zip"):
                m = ZIP_ENTRY_RE.search(source)
                wanted = m.group(1) if m else None
                try:
                    with zipfile.ZipFile(p) as z:
                        for name in z.namelist():
                            if wanted and os.path.basename(name) != wanted:
                                continue
                            if not name.lower().endswith((".md", ".txt", ".json")):
                                continue
                            data = z.read(name).decode("utf-8", "replace")
                            add(f"zip:{os.path.basename(p)}::{name}", lambda data=data: data)
                except zipfile.BadZipFile:
                    pass
            else:
                add(f"file:{p}", lambda p=p: file_text(p))
        elif os.path.isdir(p):
            for f in sorted(glob.glob(os.path.join(p, "**", "*"), recursive=True)):
                if os.path.isfile(f) and f.lower().endswith((".md", ".txt", ".json")):
                    add(f"file:{f}", lambda f=f: file_text(f))

    # 3b) 裸文件名（NON_GIT）：到 Doubao 聊天目录与各工作树里按文件名找
    for rel in rels:
        if any(l.startswith(("worktree:", "file:")) and rel.split("/")[-1] in l for l, _ in cands):
            continue
        base = os.path.basename(re.sub(r"[（）()\s]+$", "", rel))
        for root_dir in NON_GIT_DIRS + [REVIEW_REPO]:
            if not os.path.isdir(root_dir):
                continue
            for f in glob.glob(os.path.join(root_dir, "**", base), recursive=True):
                if os.path.isfile(f) and ".git" not in f:
                    add(f"file:{f}", lambda f=f: file_text(f))
    # 3c) 给了相对路径但任何已解析提交里都没有：遍历全部远端分支头按路径后缀找
    for rel in rels:
        rel_clean = re.sub(r"[（）()\s]+$", "", rel)
        if any(rel_clean in l or os.path.basename(rel_clean) in l for l, _ in cands):
            continue
        for head in all_remote_heads():
            for path in tree("review", head):
                if path == rel_clean or path.endswith("/" + rel_clean):
                    add(f"review@{head[:10]}:{path}", lambda head=head, path=path: git_text("review", head, path))

    # 4) 无路径但有提交：按工单号在 reviewer_packets 下搜 .md
    if not rels and not tokens:
        for repo, sha in commits:
            for path in tree(repo, sha):
                if path.startswith("reviewer_packets/") and path.endswith(".md"):
                    add(f"{repo}@{sha[:10]}:{path}", lambda repo=repo, sha=sha, path=path: git_text(repo, sha, path))
    if source.startswith("同上"):
        seen = {l for l, _ in prev_cands}
        cands = list(prev_cands) + [c for c in cands if c[0] not in seen]
    return cands


def check(obj, prev_cands):
    quote = obj.get("quote") or ""
    frs = fragments(quote)
    base = {"quote": quote, "source": obj.get("source") or "", "target_commit": obj.get("target_commit") or ""}
    if not frs:
        return {**base, "status": "NO_QUOTE", "reason": "引用为空或仅为占位"}, prev_cands
    cands = gather(base["source"], base["target_commit"], prev_cands)
    best = None
    for label, getter in cands:
        text = getter()
        if not text:
            continue
        ntext = norm(text)
        hit = [f for f in frs if f in ntext]
        if hit and (best is None or len(hit) > len(best[1])):
            best = (label, hit)
    if best is None:
        res = {**base, "located_in": None, "fragments_total": len(frs), "fragments_hit": 0,
               "missing_fragments": frs, "candidates_tried": [l for l, _ in cands][:6], "n_candidates": len(cands)}
        if not cands:
            return {**res, "status": "SOURCE_UNRESOLVED"}, cands
        # 二级判定：出处存在时，引用按标点切成子句，看内容是否存在但并非逐字
        pieces = []
        for f in frs:
            for p in re.split(r"[；;，,。、()（）|\"“”]", f):
                p = p.strip("：:—- ")
                if len(p) >= 6:
                    pieces.append(p)
        pieces = list(dict.fromkeys(pieces))
        hit_where = {}
        for label, getter in cands:
            text = getter()
            if not text:
                continue
            ntext = norm(text)
            for p in pieces:
                if p in ntext and p not in hit_where:
                    hit_where[p] = label
        if pieces and hit_where:
            return {**res, "status": "CONTENT_PRESENT_NOT_VERBATIM",
                    "sub_pieces_total": len(pieces), "sub_pieces_hit": len(hit_where),
                    "sub_pieces_missing": [p for p in pieces if p not in hit_where],
                    "sub_pieces_found_in": sorted(set(hit_where.values()))[:3]}, cands
        return {**res, "status": "NOT_FOUND"}, cands
    label, hit = best
    missing = [f for f in frs if f not in hit]
    return {**base, "status": "PARTIAL_HIT" if missing else "VERBATIM_HIT", "located_in": label,
            "fragments_total": len(frs), "fragments_hit": len(hit), "missing_fragments": missing,
            "n_candidates": len(cands)}, cands


def records(path):
    data = json.load(open(path, encoding="utf-8"))
    kind = "dataset" if "work_orders" in data and data["work_orders"] and "evidence" in data["work_orders"][0] else "agent"
    for wo in data.get("work_orders", []):
        wid = wo.get("key") if kind == "dataset" else wo.get("canonical_id")
        ev = wo.get("evidence", {}) if kind == "dataset" else wo
        for role in ("reviewer", "owner"):
            obj = ev.get(role) or {}
            if not obj.get("decision") or str(obj.get("decision")).startswith("NOT_FOUND"):
                continue
            yield kind, wid, role, obj


STATUSES = ("VERBATIM_HIT", "PARTIAL_HIT", "CONTENT_PRESENT_NOT_VERBATIM", "NOT_FOUND", "SOURCE_UNRESOLVED", "NO_QUOTE")


def main(argv):
    out_path, inputs = argv[0], argv[1:]
    results = []
    stats = {}
    for path in inputs:
        prev = []
        rows = []
        for kind, wid, role, obj in records(path):
            res, prev = check(obj, prev)
            rows.append({"origin_file": os.path.basename(path), "origin_kind": kind, "wo": wid, "role": role,
                         "decision": obj.get("decision"), **res})
        results.extend(rows)
        stats[os.path.basename(path)] = {s: sum(1 for r in rows if r["status"] == s) for s in STATUSES}
    summary = {"inputs": stats,
               "totals": {s: sum(1 for r in results if r["status"] == s) for s in STATUSES},
               "rules": {"VERBATIM_HIT": "所有片段在同一出处文件中逐字命中（去空白、去 ** 与反引号、统一引号）",
                         "PARTIAL_HIT": "部分片段逐字命中，缺失片段见 missing_fragments",
                         "CONTENT_PRESENT_NOT_VERBATIM": "引用整体不逐字，但按标点切分后 ≥1 个子句（≥6 字）在出处中逐字存在；引用属于缩写/转述",
                         "NOT_FOUND": "出处已定位，但没有任何片段或子句命中",
                         "SOURCE_UNRESOLVED": "无法定位出处，不推定命中",
                         "NO_QUOTE": "引用为空或占位"},
               "inputs_note": "decision 以 NOT_FOUND 开头的记录不核验；同一文件内连续“同上”沿用上一条出处并合并新线索"}
    json.dump({"summary": summary, "records": results}, open(out_path, "w", encoding="utf-8", newline="\n"),
              ensure_ascii=False, indent=1)
    print(json.dumps(summary, ensure_ascii=False, indent=1))


if __name__ == "__main__":
    main(sys.argv[1:])
