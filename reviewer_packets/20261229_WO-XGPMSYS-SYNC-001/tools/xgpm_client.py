"""WO-XGPMSYS-SYNC-001 最小 API 客户端（仅标准库，仅访问本地回环地址）。

用法：
  python -I xgpm_client.py whoami
  python -I xgpm_client.py export <输出目录>       # 导出功能点/工单/元数据快照（只读）
账号来自环境变量 XGPMS_USER / XGPMS_PWD；口令不落盘、不打印。
"""
import hashlib
import json
import os
import sys
import urllib.error
import urllib.parse
import urllib.request

if hasattr(sys.stdout, "reconfigure"):
    sys.stdout.reconfigure(encoding="utf-8")

BASE = os.environ.get("XGPMS_BASE", "http://127.0.0.1:8010").rstrip("/")
USER = os.environ.get("XGPMS_USER", "")
PWD = os.environ.get("XGPMS_PWD", "")
USER_AGENT = "zcode-handler/WO-XGPMSYS-SYNC-001"


def call(method, path, token=None, body=None, query=None, timeout=30):
    url = BASE + path
    if query:
        url += "?" + urllib.parse.urlencode(query)
    data = None
    headers = {"Accept": "application/json", "User-Agent": USER_AGENT}
    if body is not None:
        data = json.dumps(body, ensure_ascii=False).encode("utf-8")
        headers["Content-Type"] = "application/json"
    if token:
        headers["Authorization"] = "Bearer " + token
    req = urllib.request.Request(url, data=data, headers=headers, method=method)
    try:
        with urllib.request.urlopen(req, timeout=timeout) as resp:
            raw = resp.read()
            return resp.status, (json.loads(raw.decode("utf-8")) if raw else None)
    except urllib.error.HTTPError as exc:
        raw = exc.read()
        try:
            payload = json.loads(raw.decode("utf-8"))
        except Exception:
            payload = raw.decode("utf-8", "replace")
        return exc.code, payload


def login():
    if not USER or not PWD:
        raise SystemExit("缺少 XGPMS_USER / XGPMS_PWD 环境变量")
    status, payload = call("POST", "/api/auth/login", body={"username": USER, "password": PWD})
    if status != 200:
        raise SystemExit(f"登录失败 HTTP {status}: {payload}")
    return payload["access_token"], payload["user"]


def get_all(token, path, query, limit, key="items"):
    """按 offset 翻页取全量。"""
    items = []
    offset = 0
    total = None
    while True:
        status, payload = call("GET", path, token=token, query=dict(query, limit=limit, offset=offset))
        if status != 200:
            raise SystemExit(f"GET {path} 失败 HTTP {status}: {payload}")
        batch = payload[key]
        items.extend(batch)
        total = payload.get("total")
        offset += len(batch)
        if not batch or offset >= (total or 0):
            break
    return items, total


def sha256_text(text):
    return hashlib.sha256(text.encode("utf-8")).hexdigest()


def load_json(path):
    with open(path, encoding="utf-8") as fh:
        return json.load(fh)


def dump(path, obj):
    text = json.dumps(obj, ensure_ascii=False, indent=2, sort_keys=True) + "\n"
    with open(path, "w", encoding="utf-8", newline="\n") as fh:
        fh.write(text)
    return sha256_text(text)


def export(outdir):
    token, me = login()
    os.makedirs(outdir, exist_ok=True)
    status, health = call("GET", "/api/health")
    status, meta = call("GET", "/api/meta/options", token=token)
    status, projects = call("GET", "/api/projects", token=token, query={"limit": 100})
    funcs, funcs_total = get_all(token, "/api/function-points", {}, 1000)
    wos, wos_total = get_all(token, "/api/work-orders", {}, 500)
    details = []
    for wo in wos:
        st, detail = call("GET", f"/api/work-orders/{wo['id']}", token=token)
        details.append(detail)
    users_status, users = call("GET", "/api/users", token=token)
    # 用户导出只保留与同步溯源有关的非敏感字段
    users_list = users.get("items", []) if isinstance(users, dict) else (users or [])
    users_safe = [
        {k: u.get(k) for k in ("id", "username", "display_name", "status", "roles")} for u in users_list
    ]
    manifest = {}
    for name, obj in (
        ("health.json", {"http": status, "body": health}),
        ("meta_options.json", meta),
        ("projects.json", projects),
        ("function_points.json", {"total": funcs_total, "count": len(funcs), "items": funcs}),
        ("work_orders.json", {"total": wos_total, "count": len(wos), "items": wos}),
        ("work_order_details.json", details),
        ("users_safe.json", users_safe),
        ("me.json", me),
    ):
        digest = dump(os.path.join(outdir, name), obj)
        manifest[name] = digest
    dump(os.path.join(outdir, "SHA256SUMS.json"), manifest)
    print(json.dumps({
        "login_user": me.get("username"),
        "roles": me.get("roles"),
        "function_points_total": funcs_total,
        "work_orders_total": wos_total,
        "outdir": outdir,
        "manifest": manifest,
    }, ensure_ascii=False, indent=2))


def main(argv):
    cmd = argv[1] if len(argv) > 1 else ""
    if cmd == "whoami":
        token, me = login()
        print(json.dumps(me, ensure_ascii=False, indent=2))
    elif cmd == "export":
        export(argv[2])
    else:
        print(__doc__)


if __name__ == "__main__":
    main(sys.argv)
