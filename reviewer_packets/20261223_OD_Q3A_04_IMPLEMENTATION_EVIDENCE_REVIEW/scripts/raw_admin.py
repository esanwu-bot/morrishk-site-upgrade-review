#!/usr/bin/env python3
"""Talk to Hydra Admin over Unix socket; print status and ONLY JWK field names for JSON bodies."""
import argparse, json, socket, sys
PRIVATE = {"d","p","q","dp","dq","qi","oth","k"}

def fields_report(raw: bytes):
    try:
        doc = json.loads(raw.decode())
    except Exception as e:
        text = raw[:160].decode(errors="replace").replace("\n", " ")
        return "json_parse=error:%s raw_prefix_class=sanitized_unparsed_length=%d" % (e, len(raw))
    out = []
    if isinstance(doc, dict):
        out.append("top_level_keys=" + ",".join(sorted(doc.keys())))
        keys = doc.get("keys", [])
        if isinstance(keys, list):
            out.append("key_count=%d" % len(keys))
            for i, k in enumerate(keys):
                if isinstance(k, dict):
                    fs = sorted(k.keys())
                    out.append("jwk[%d]_fields=%s" % (i, ",".join(fs)))
                    out.append("jwk[%d]_private_fields_present=%s" % (i, ",".join(sorted(set(fs) & PRIVATE)) or "NONE"))
                    for f in ("kty", "kid", "alg", "use"):
                        if f in k:
                            out.append("jwk[%d].%s=%s" % (i, f, k[f]))
        else:
            out.append("keys_type=%s" % type(keys).__name__)
    else:
        out.append("top_level_type=%s" % type(doc).__name__)
    out.append("body_bytes=%d" % len(raw))
    return "\n".join(out)

def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--socket", default="/run/odq3a04/admin.sock")
    ap.add_argument("--method", required=True)
    ap.add_argument("--path", required=True)
    ap.add_argument("--data", default=None)
    ap.add_argument("--header", action="append", default=[])
    a = ap.parse_args()
    body = (a.data or "").encode()
    req = "%s %s HTTP/1.1\r\nHost: localhost\r\nConnection: close\r\n" % (a.method, a.path)
    if a.data is not None:
        req += "Content-Type: application/json\r\nContent-Length: %d\r\n" % len(body)
    for h in a.header:
        req += h + "\r\n"
    req += "\r\n"
    s = socket.socket(socket.AF_UNIX, socket.SOCK_STREAM)
    s.settimeout(10)
    s.connect(a.socket)
    s.sendall(req.encode() + body)
    chunks = []
    while True:
        c = s.recv(65536)
        if not c:
            break
        chunks.append(c)
    s.close()
    data = b"".join(chunks)
    head, _, resp_body = data.partition(b"\r\n\r\n")
    lines = head.decode(errors="replace").split("\r\n")
    if any(l.lower().startswith("transfer-encoding:") and "chunked" in l.lower() for l in lines[1:]):
        decoded = b""
        rest = resp_body
        while rest:
            size_line, sep, rest = rest.partition(b"\r\n")
            if not sep:
                break
            try:
                size = int(size_line.split(b";", 1)[0].strip(), 16)
            except ValueError:
                break
            if size == 0:
                break
            decoded += rest[:size]
            rest = rest[size+2:] if len(rest) >= size+2 else b""
        resp_body = decoded
    status = lines[0] if lines else "NO_STATUS"
    print("status=" + status)
    for line in lines[1:]:
        low = line.lower()
        if low.startswith(("content-type:", "cache-control:", "x-response-cleaned:", "x-request-id:")):
            print(line)
    if resp_body:
        print(fields_report(resp_body))
    else:
        print("body=EMPTY")

if __name__ == "__main__":
    main()