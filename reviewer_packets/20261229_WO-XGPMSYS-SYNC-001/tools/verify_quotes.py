"""核验盘点结果中 Reviewer / Owner 的原文引用确实存在于其声称的出处。

用法：python -I verify_quotes.py <agent_json> [<agent_json> ...]
对每条 work_orders[].reviewer / .owner：
  - decision 以 NOT_FOUND 开头的跳过；
  - 出处线索：Windows 绝对路径、40 位/短 SHA（source 与 target_commit）、@分支名、仓库相对路径；
  - 读取方式：绝对路径文件 / git show <sha>:<rel> / 按文件名在该提交树中定位 / 审核仓库主工作树未跟踪文件；
  - 用 quote（去掉 ** 和反引号，按 …… 分段）的片段做去空白子串匹配。
只读。
"""
import json
import os
import re
import subprocess
import sys

REVIEW_REPO = r"E:\workspace\独立站\morrishk-site-upgrade-review"
APP_REPOS = [r"E:\workspace\独立站\morrishk-site", r"E:\workspace\icpdf-extractor"]
WIN_PATH_RE = re.compile(r"[A-Za-z]:\\[^\s\"'「」（）()，；]+")
SHA_RE = re.compile(r"\b[0-9a-f]{40}\b")
SHORT_RE = re.compile(r"(?<![\w-])@([0-9a-f]{7,10})(?![\w])")
REL_RE = re.compile(r"[\w\-./\[\]()\u4e00-\u9fff]+\.(?:md|txt|json|tsv|csv)")
BRANCH_RE = re.compile(r"@(?:\s*)(?:origin/)?((?:review|docs|feat|fix|test|integration|security|candidate|backup|merge-prep)/[\w\-./]+)")


def norm(text):
    return re.sub(r"\s+", "", text.replace("**", "").replace("`", ""))


def needles(quote):
    parts = [p for p in re.split(r"……|\.\.\.|…", quote) if p and p.strip()]
    parts = [p for p in parts if "NOT_FOUND" not in p and "未展开全文" not in p and "未转录" not in p]
    return sorted((norm(p) for p in parts), key=len, reverse=True)


def run(args):
    r = subprocess.run(args, capture_output=True)
    return r.returncode, r.stdout.decode("utf-8", "replace")


def resolve_short(sha):
    for repo in [REVIEW_REPO] + APP_REPOS:
        code, out = run(["git", "-C", repo, "rev-parse", "--verify", "-q", sha + "^{commit}"])
        if code == 0 and out.strip():
            return out.strip(), repo
    return None, None


def gather(source, target_commit):
    """返回 (候选读取器列表, 全部提交, 仓库相对路径)。"""
    cands, shas, rels = [], [], []
    for p in WIN_PATH_RE.findall(source):
        if os.path.isfile(p):
            cands.append((f"file:{p}", lambda p=p: open(p, encoding="utf-8", errors="replace").read()))
    raw_shas = SHA_RE.findall(source) + SHA_RE.findall(target_commit or "") + SHORT_RE.findall(source)
    for s in raw_shas:
        full, _ = resolve_short(s)
        if full:
            shas.append(full)
    for br in BRANCH_RE.findall(source):
        for ref in (f"refs/remotes/origin/{br}", f"refs/heads/{br}"):
            code, out = run(["git", "-C", REVIEW_REPO, "rev-parse", "--verify", "-q", ref + "^{commit}"])
            if code == 0 and out.strip():
                shas.append(out.strip())
                break
    shas = list(dict.fromkeys(shas))
    rels = list(dict.fromkeys(r.lstrip("@:： ") for r in REL_RE.findall(source)))
    trees = {}

    def tree(sha):
        if sha not in trees:
            code, out = run(["git", "-C", REVIEW_REPO, "ls-tree", "-r", "--name-only", sha])
            trees[sha] = [l for l in out.splitlines() if l.strip()] if code == 0 else []
        return trees[sha]

    for rel in rels:
        base = os.path.basename(rel)
        for sha in shas:
            for path in tree(sha):
                if path == rel or os.path.basename(path) == base:
                    def get(sha=sha, path=path):
                        code, text = run(["git", "-C", REVIEW_REPO, "show", f"{sha}:{path}"])
                        return text if code == 0 and not text.startswith("fatal") else None
                    cands.append((f"review@{sha[:10]}:{path}", get))
        local = os.path.join(REVIEW_REPO, rel)
        if os.path.isfile(local):
            cands.append((f"worktree:{rel}", lambda local=local: open(local, encoding="utf-8", errors="replace").read()))
    return cands, shas, rels


def check(obj):
    quote = obj.get("quote") or ""
    source = obj.get("source") or ""
    nd = needles(quote)
    if not nd:
        return {"status": "NO_NEEDLE", "note": "引用为空或仅为占位"}
    cands, shas, rels = gather(source, obj.get("target_commit"))
    # 先按“任一片段可在任一出处命中”判定
    for needle in nd:
        for label, getter in cands:
            text = getter()
            if text and needle in norm(text):
                return {"status": "FOUND", "where": label, "needle_len": len(needle)}
    return {"status": "NOT_FOUND", "tried": [c[0] for c in cands][:4], "n_cands": len(cands), "shas": [s[:10] for s in shas], "rels": rels[:4]}


def main(paths):
    summary = {}
    for path in paths:
        data = json.load(open(path, encoding="utf-8"))
        rows = []
        for wo in data.get("work_orders", []):
            for role in ("reviewer", "owner"):
                obj = wo.get(role, {})
                dec = obj.get("decision", "")
                if not dec or dec.startswith("NOT_FOUND"):
                    continue
                res = check(obj)
                rows.append({"wo": wo.get("canonical_id"), "role": role, "decision": dec, **res})
        summary[os.path.basename(path)] = {
            "checked": len(rows),
            "found": sum(1 for r in rows if r["status"] == "FOUND"),
            "found_detail": {f"{r['wo']}|{r['role']}": r["where"] for r in rows if r["status"] == "FOUND"},
            "not_found": [r for r in rows if r["status"] == "NOT_FOUND"],
            "no_needle": [f"{r['wo']}|{r['role']}" for r in rows if r["status"] == "NO_NEEDLE"],
        }
    print(json.dumps(summary, ensure_ascii=False, indent=1))


if __name__ == "__main__":
    main(sys.argv[1:])
