#!/usr/bin/env python3
import json, socket, sys

def call(path, req):
    s = socket.socket(socket.AF_UNIX, socket.SOCK_STREAM)
    s.settimeout(3)
    s.connect(path)
    s.sendall((json.dumps(req) + "\n").encode())
    data = b""
    while not data.endswith(b"\n"):
        chunk = s.recv(65536)
        if not chunk:
            break
        data += chunk
    s.close()
    return json.loads(data.decode().strip())

if __name__ == "__main__":
    if len(sys.argv) < 2:
        raise SystemExit("usage: auditctl.py verify <audit|owner>")
    op = sys.argv[1]
    kind = sys.argv[2] if len(sys.argv) > 2 else "audit"
    path = "/run/odq3a04/audit/audit.sock" if kind == "audit" else "/run/odq3a04/owner/owner-alerts.sock"
    print(json.dumps(call(path, {"op": op}), sort_keys=True, indent=2))