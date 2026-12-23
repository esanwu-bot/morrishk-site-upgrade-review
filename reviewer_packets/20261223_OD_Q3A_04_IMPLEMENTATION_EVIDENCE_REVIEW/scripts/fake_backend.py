#!/usr/bin/env python3
import argparse, json, os, socket, struct, time

MARKER = "SYNTHETIC_PRIVATE_MARKER_G3_DO_NOT_LEAK"

def public_key(kid="g3-fake-key"):
    return {"use":"sig","kty":"RSA","kid":kid,"alg":"RS256","n":"synthetic-public-n","e":"AQAB"}

def private_key(kid="g3-fake-key"):
    d = public_key(kid)
    d.update({"d":MARKER,"p":MARKER,"q":MARKER,"dp":MARKER,"dq":MARKER,"qi":MARKER})
    return d

def respond(mode):
    if mode == "chunked_valid":
        body = json.dumps({"keys":[private_key("g3-chunked-valid")]}).encode()
        chunks = b""
        for i in range(0, len(body), 37):
            part = body[i:i+37]
            chunks += ("%x\r\n" % len(part)).encode() + part + b"\r\n"
        chunks += b"0\r\n\r\n"
        return b"HTTP/1.1 201 Created\r\nContent-Type: application/json\r\nTransfer-Encoding: chunked\r\nConnection: close\r\n\r\n" + chunks
    if mode == "nested":
        k = public_key("g3-nested")
        k["jwk"] = {"kty":"RSA","kid":"inner","d":MARKER}
        body = json.dumps({"keys":[k]}).encode()
        return b"HTTP/1.1 201 Created\r\nContent-Type: application/json\r\nContent-Length: %d\r\nConnection: close\r\n\r\n" % len(body) + body
    if mode == "unknown":
        k = public_key("g3-unknown")
        k["extra_secret"] = MARKER
        body = json.dumps({"keys":[k]}).encode()
        return b"HTTP/1.1 201 Created\r\nContent-Type: application/json\r\nContent-Length: %d\r\nConnection: close\r\n\r\n" % len(body) + body
    if mode == "partial":
        body = json.dumps({"keys":[private_key("g3-partial")]}).encode()
        part = body[:40]
        chunks = ("%x\r\n" % len(part)).encode() + part + b"\r\n"
        return b"HTTP/1.1 201 Created\r\nContent-Type: application/json\r\nTransfer-Encoding: chunked\r\nConnection: close\r\n\r\n" + chunks
    if mode == "oversize":
        body = json.dumps({"keys":[private_key("g3-oversize")], "padding":"A"*4096}).encode()
        return b"HTTP/1.1 201 Created\r\nContent-Type: application/json\r\nContent-Length: %d\r\nConnection: close\r\n\r\n" % len(body) + body
    if mode == "backend_error":
        body = json.dumps({"error":"backend failure","keys":[private_key("g3-error")]}).encode()
        return b"HTTP/1.1 500 Internal Server Error\r\nContent-Type: application/json\r\nContent-Length: %d\r\nConnection: close\r\n\r\n" % len(body) + body
    body = json.dumps({"error":"unknown mode"}).encode()
    return b"HTTP/1.1 400 Bad Request\r\nContent-Type: application/json\r\nContent-Length: %d\r\nConnection: close\r\n\r\n" % len(body) + body

ap = argparse.ArgumentParser()
ap.add_argument("--socket", required=True)
ap.add_argument("--mode", required=True)
a = ap.parse_args()
try: os.unlink(a.socket)
except FileNotFoundError: pass
srv = socket.socket(socket.AF_UNIX, socket.SOCK_STREAM)
srv.bind(a.socket)
os.chmod(a.socket, 0o666)
srv.listen(16)
srv.settimeout(30)
end = time.time() + 30
while time.time() < end:
    try:
        c, _ = srv.accept()
    except socket.timeout:
        break
    data = b""
    c.settimeout(2)
    try:
        while b"\r\n\r\n" not in data:
            ch = c.recv(4096)
            if not ch: break
            data += ch
        head, _, rest = data.partition(b"\r\n\r\n")
        cl = 0
        for line in head.split(b"\r\n")[1:]:
            if line.lower().startswith(b"content-length:"):
                cl = int(line.split(b":",1)[1].strip())
        while len(rest) < cl:
            ch = c.recv(4096)
            if not ch: break
            rest += ch
    except Exception:
        pass
    try:
        c.sendall(respond(a.mode))
    except Exception:
        pass
    c.close()
srv.close()
try: os.unlink(a.socket)
except FileNotFoundError: pass