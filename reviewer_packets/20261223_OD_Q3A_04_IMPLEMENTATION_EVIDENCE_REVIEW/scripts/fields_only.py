#!/usr/bin/env python3
"""Read a JWKS JSON body from stdin and print ONLY structural field names, never values."""
import json, sys

raw = sys.stdin.buffer.read()
try:
    doc = json.loads(raw)
except Exception as e:
    print("parse_error=" + str(e))
    sys.exit(2)
print("top_level_keys=" + ",".join(sorted(doc.keys())) if isinstance(doc, dict) else "top_level_type=" + type(doc).__name__)
keys = doc.get("keys", []) if isinstance(doc, dict) else []
print("key_count=%d" % len(keys))
private_names = {"d","p","q","dp","dq","qi","oth","k"}
for i, k in enumerate(keys):
    fields = sorted(k.keys()) if isinstance(k, dict) else []
    print("jwk[%d]_fields=%s" % (i, ",".join(fields)))
    print("jwk[%d]_private_fields_present=%s" % (i, ",".join(sorted(set(fields) & private_names)) or "NONE"))
    for f in ("kty","kid","alg","use"):
        if f in k:
            print("jwk[%d].%s=%s" % (i, f, k[f]))
print("byte_length=%d" % len(raw))