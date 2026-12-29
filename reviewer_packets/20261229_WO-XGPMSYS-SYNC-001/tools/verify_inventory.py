"""核验盘点结果（agent_*.json）中的提交 SHA 与分支头。

用法：python -I verify_inventory.py <agent_json> [<agent_json> ...]
输出：每个 40 位 SHA 在三个仓库中的存在性；review_repo/app_repo 分支名与 head_sha 是否一致。
只读：仅调用 git cat-file / rev-parse。
"""
import json
import re
import subprocess
import sys

REPOS = {
    "review": r"E:\workspace\独立站\morrishk-site-upgrade-review",
    "morrishk-site": r"E:\workspace\独立站\morrishk-site",
    "icpdf-extractor": r"E:\workspace\icpdf-extractor",
}
SHA_RE = re.compile(r"\b[0-9a-f]{40}\b")


def batch_check(repo, shas):
    """返回 {sha: type 或 None}。"""
    if not shas:
        return {}
    out = subprocess.run(
        ["git", "-C", repo, "cat-file", "--batch-check=%(objectname) %(objecttype)"],
        input="\n".join(shas) + "\n", capture_output=True, text=True, encoding="utf-8", errors="replace",
    ).stdout
    res = {}
    for line in out.splitlines():
        parts = line.split()
        if len(parts) >= 2 and parts[1] != "missing":
            res[parts[0]] = parts[1]
    return res


def resolve(repo, name):
    short = name[len("origin/"):] if name.startswith("origin/") else name
    for ref in (f"refs/heads/{short}", f"refs/remotes/origin/{short}", f"refs/tags/{short}"):
        r = subprocess.run(["git", "-C", repo, "rev-parse", "--verify", "-q", ref + "^{commit}"],
                           capture_output=True, text=True)
        if r.returncode == 0 and r.stdout.strip():
            return r.stdout.strip(), ref
    return None, None


def main(paths):
    report = {}
    for path in paths:
        text = open(path, encoding="utf-8").read()
        shas = sorted(set(SHA_RE.findall(text)))
        found = {}
        for key, repo in REPOS.items():
            for sha, typ in batch_check(repo, shas).items():
                found.setdefault(sha, []).append(f"{key}:{typ}")
        missing = [s for s in shas if s not in found]
        only_remote_tracking = {}
        data = json.loads(text)
        branch_rows = []
        for wo in data.get("work_orders", []):
            for section in ("review_repo", "app_repo"):
                for b in wo.get(section, {}).get("branches", []):
                    name, head = b.get("name"), b.get("head_sha")
                    if not name or not head:
                        continue
                    hits = []
                    for key, repo in REPOS.items():
                        sha, ref = resolve(repo, name)
                        if sha:
                            hits.append((key, sha, ref))
                    ok = any(h[1] == head for h in hits)
                    branch_rows.append({"wo": wo.get("canonical_id"), "repo_section": section, "branch": name,
                                        "claimed_head": head[:10], "match": ok,
                                        "resolved": [f"{k}:{s[:10]} ({r})" for k, s, r in hits]})
        report[path] = {
            "distinct_sha": len(shas),
            "found": len(found),
            "missing": missing,
            "found_in_review_only_remote_objects": sum(1 for s, v in found.items() if v == ["review:commit"]),
            "branches_checked": len(branch_rows),
            "branch_mismatch": [r for r in branch_rows if not r["match"]],
            "branch_unresolved": [r for r in branch_rows if not r["resolved"]],
        }
    print(json.dumps(report, ensure_ascii=False, indent=1))


if __name__ == "__main__":
    main(sys.argv[1:])
