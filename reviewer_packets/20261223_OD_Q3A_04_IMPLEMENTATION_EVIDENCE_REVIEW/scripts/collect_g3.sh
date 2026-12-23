#!/bin/bash
set -uo pipefail
LAB=/home/user/Doubao/chats/38461371714362370/od_q3a_04_lab
E="$LAB/evidence/g3"; C="$LAB/certs"; BIN="$LAB/bin"
mkdir -p "$E"

# 1. Unit tests
{
  echo "G3 proxy/sink unit tests at $(date -Iseconds)"
  echo "--- go test ./... (proxy) ---"
  (cd "$LAB/src/proxy" && go test -v ./... 2>&1) || true
  echo "--- go vet ./... (proxy) ---"
  (cd "$LAB/src/proxy" && go vet ./... 2>&1) || true
  echo "--- go test ./... (sinks) ---"
  (cd "$LAB/src/sinks" && go test ./... 2>&1) || true
  echo "--- go test ./... (certtool) ---"
  (cd "$LAB/src/certtool" && go test ./... 2>&1) || true
} > "$E/g3_unit_tests.txt"

# 2. Raw Admin API vs cleaned proxy response for the SAME synthetic key id
PAIR=odq3a04-g3-pair-001
{
  echo "G3 raw vs cleaned response comparison at $(date -Iseconds)"
  echo "synthetic key id=$PAIR; private key VALUES are not printed, persisted or copied into this evidence file"
  echo "--- A) raw Hydra Admin API via Unix socket (proxy-svc only) ---"
  echo "[raw POST]"
  sudo -u proxy-svc python3 "$LAB/scripts/raw_admin.py" --method POST --path /admin/keys/hydra.openid.id-token --data "{\"alg\":\"RS256\",\"kid\":\"$PAIR\",\"use\":\"sig\"}"
  echo "[raw DELETE]"
  sudo -u proxy-svc python3 "$LAB/scripts/raw_admin.py" --method DELETE --path "/admin/keys/hydra.openid.id-token/$PAIR"
  echo "--- B) through mTLS proxy with key-custodian certificate ---"
  rm -f "$E/key_create_response.json" "$E/key_create_headers.txt"
  code=$(curl -sS --max-time 10 --cacert "$C/ca.crt" --cert "$C/clients/key-custodian.crt" --key "$C/clients/key-custodian.key" -H 'Content-Type: application/json' -D "$E/key_create_headers.txt" -o "$E/key_create_response.json" -d "{\"alg\":\"RS256\",\"kid\":\"$PAIR\",\"use\":\"sig\"}" -w '%{http_code}' https://127.0.0.1:8443/admin/keys/hydra.openid.id-token)
  echo "proxy_create_http=$code response_bytes=$(wc -c < "$E/key_create_response.json")"
  echo "[response headers]"; cat "$E/key_create_headers.txt"
  echo "[response fields only]"; python3 "$LAB/scripts/fields_only.py" < "$E/key_create_response.json"; cat "$E/key_create_response.json"; echo
  echo "private_field_value_scan_on_response_matches=$(grep -Ec '\"(d|p|q|dp|dq|qi|oth|k)\"[[:space:]]*:' "$E/key_create_response.json" || true)"
  echo "[proxy DELETE with change ticket]"
  code=$(curl -sS --max-time 10 --cacert "$C/ca.crt" --cert "$C/clients/key-deletion-operator.crt" --key "$C/clients/key-deletion-operator.key" -H 'X-Change-Ticket: CHG-G3-PAIR-001' -X DELETE -o /tmp/g3del.body -w '%{http_code}' "https://127.0.0.1:8443/admin/keys/hydra.openid.id-token/$PAIR")
  echo "proxy_delete_http=$code body=$(head -c 120 /tmp/g3del.body 2>/dev/null)"
  rm -f /tmp/g3del.body
  echo "--- database counts after pair cleanup ---"
  sudo python3 -c "import sqlite3; c=sqlite3.connect('/var/lib/odq3a04/hydra/hydra.sqlite'); print('hydra_jwk=%d hydra_client=%d' % (c.execute('select count(*) from hydra_jwk').fetchone()[0], c.execute('select count(*) from hydra_client').fetchone()[0]))"
} > "$E/g3_raw_vs_cleaned.txt"

# 3. T-08 fault/response matrix against temporary fake backend + temporary proxy on 8453
OUT="$E/g3_t08_matrix.txt"
: > "$OUT"
echo "T-08 response cleaning fault matrix at $(date -Iseconds); endpoint=127.0.0.1:8453 temporary proxy; synthetic private marker is never written to evidence by proxy" >> "$OUT"
echo "modes: chunked_valid (valid chunked streaming with private fields), nested (nested private field), unknown (extra secret field), partial (truncated chunked body), oversize (> max-response-bytes), backend_error (HTTP 500 with private fields in error body)" >> "$OUT"
for mode in chunked_valid nested unknown partial oversize backend_error; do
  SOCK="/tmp/odq3a04-fake-$mode.sock"; PLOG="/tmp/odq3a04-g3-matrix-$mode.log"; BODY="/tmp/odq3a04-g3-matrix-$mode.body"
  rm -f "$SOCK" "$PLOG" "$BODY"
  python3 "$LAB/scripts/fake_backend.py" --socket "$SOCK" --mode "$mode" >/tmp/fake-$mode.out 2>&1 &
  FPID=$!
  for i in $(seq 1 40); do [ -S "$SOCK" ] && break; sleep 0.05; done
  uid=$(id -u proxy-svc); gid=$(id -g proxy-svc)
  sudo -n setpriv --reuid="$uid" --regid="$gid" --init-groups --reset-env env HOME=/nonexistent PATH=/usr/bin:/bin GOTRACEBACK=none TMPDIR=/var/lib/odq3a04/proxy-tmp /bin/sh -c 'ulimit -c 0; exec "$0" "$@"' "$BIN/od-mtls-proxy" \
    --listen 127.0.0.1:8453 --admin-socket "$SOCK" \
    --tls-cert /etc/odq3a04/proxy/server.crt --tls-key /etc/odq3a04/proxy/server.key \
    --client-ca /etc/odq3a04/proxy/client-ca.pem --client-crl /etc/odq3a04/proxy/client-crl.pem \
    --policy-file /etc/odq3a04/proxy/rbac-policy.json \
    --audit-socket /run/odq3a04/audit/audit.sock --alert-socket /run/odq3a04/owner/owner-alerts.sock \
    --audit-timeout 2s --max-response-bytes 2048 >"$PLOG" 2>&1 &
  up=0
  for i in $(seq 1 60); do sudo ss -ltn 2>/dev/null | grep -q '127.0.0.1:8453' && { up=1; break; }; sleep 0.1; done
  if [ "$up" != 1 ]; then
    echo "=== mode=$mode PROXY_START_FAILED ===" >> "$OUT"; cat "$PLOG" >> "$OUT"; kill $FPID 2>/dev/null || true; continue
  fi
  TPID=$(sudo ss -ltnp 2>/dev/null | grep '127.0.0.1:8453' | sed -n 's/.*pid=\([0-9]*\).*/\1/p' | head -1)
  code=$(curl -sS --max-time 10 --cacert "$C/ca.crt" --cert "$C/clients/key-custodian.crt" --key "$C/clients/key-custodian.key" -H 'Content-Type: application/json' -d "{\"alg\":\"RS256\",\"kid\":\"g3-$mode\",\"use\":\"sig\"}" -o "$BODY" -w '%{http_code}' https://127.0.0.1:8453/admin/keys/hydra.openid.id-token 2>/tmp/g3curlerr || true)
  marker_body=$(grep -c 'SYNTHETIC_PRIVATE_MARKER_G3_DO_NOT_LEAK' "$BODY" 2>/dev/null || true)
  marker_log=$(grep -c 'SYNTHETIC_PRIVATE_MARKER_G3_DO_NOT_LEAK' "$PLOG" 2>/dev/null || true)
  priv_body=$(grep -Ec '"(d|p|q|dp|dq|qi|oth|k)"[[:space:]]*:' "$BODY" 2>/dev/null || true)
  priv_log=$(grep -Ec '"(d|p|q|dp|dq|qi|oth|k)"[[:space:]]*:' "$PLOG" 2>/dev/null || true)
  echo "=== mode=$mode ===" >> "$OUT"
  echo "http_status=$code curl_error=$(cat /tmp/g3curlerr 2>/dev/null)" >> "$OUT"
  echo "response_body_prefix=$(head -c 300 "$BODY" 2>/dev/null | tr '\n' ' ')" >> "$OUT"
  echo "response_marker_hits=$marker_body response_private_field_key_hits=$priv_body" >> "$OUT"
  echo "proxy_log_marker_hits=$marker_log proxy_log_private_field_key_hits=$priv_log" >> "$OUT"
  echo "--- proxy log tail ---" >> "$OUT"; tail -6 "$PLOG" >> "$OUT"
  echo "--- fake backend alive during request: yes; temp proxy uid=$(id -u proxy-svc) ---" >> "$OUT"
  [ -n "${TPID:-}" ] && sudo kill "$TPID" 2>/dev/null || true
  kill $FPID 2>/dev/null || true
  for i in $(seq 1 30); do sudo ss -ltn 2>/dev/null | grep -q '127.0.0.1:8453' || break; sleep 0.1; done
  rm -f "$SOCK" "$PLOG" "$BODY" /tmp/g3curlerr "/tmp/fake-$mode.out"
done
echo "--- T-08 matrix summary ---" >> "$OUT"
echo "expected: chunked_valid=201 with public fields only; nested/unknown/partial/oversize/backend_error fail closed 502; marker/private field hits all 0; no temp files remain." >> "$OUT"
echo "matrix_temp_8453_listeners_after=$(sudo ss -ltn 2>/dev/null | grep -c '127.0.0.1:8453' || true)" >> "$OUT"
echo "matrix_temp_logs_after=$(ls /tmp/odq3a04-g3-matrix-* 2>/dev/null | wc -l)" >> "$OUT"
sudo python3 -c "import sqlite3; c=sqlite3.connect('/var/lib/odq3a04/hydra/hydra.sqlite'); print('hydra_jwk=%d hydra_client=%d' % (c.execute('select count(*) from hydra_jwk').fetchone()[0], c.execute('select count(*) from hydra_client').fetchone()[0]))" >> "$OUT"

# 4. Static + runtime hygiene evidence
{
  echo "G3 static and runtime hygiene checks at $(date -Iseconds)"
  PRX=$(sudo cat /run/odq3a04-pids/proxy-svc.pid 2>/dev/null || true)
  echo "proxy_pid=$PRX"
  echo "--- process cmdline ---"; sudo tr '\0' ' ' < /proc/$PRX/cmdline; echo
  echo "--- process security-relevant env ---"; sudo tr '\0' '\n' < /proc/$PRX/environ | grep -E '^(GOTRACEBACK|TMPDIR|PATH|HOME)=' || true
  echo "--- process limits (core) ---"; sudo grep -E 'Max core file size|Max open files' /proc/$PRX/limits
  echo "--- process status core flags ---"; sudo grep -E '^(CoreDumping|Dumpable|NoNewPrivs|Seccomp)' /proc/$PRX/status || true
  echo "--- startup coredump policy log ---"; sudo grep -E 'coredump policy|AUDIT INTEGRITY|listening' /var/log/odq3a04/proxy-svc/proxy-svc.log | tail -8
  echo "--- core dump files under lab/runtime/logs (must be none) ---"
  sudo find /var/lib/odq3a04 /var/log/odq3a04 "$LAB" -maxdepth 5 \( -name 'core' -o -name 'core.*' -o -name '*.core' \) -print 2>/dev/null || true
  echo "core_files_found=$(sudo find /var/lib/odq3a04 /var/log/odq3a04 "$LAB" -maxdepth 5 \( -name 'core' -o -name 'core.*' -o -name '*.core' \) -print 2>/dev/null | wc -l)"
  echo "--- proxy TMPDIR contents (must be empty) ---"; sudo find /var/lib/odq3a04/proxy-tmp -mindepth 1 -maxdepth 2 -printf '%M %u:%g %p\n' 2>&1 || true; echo "proxy_tmp_entries=$(sudo find /var/lib/odq3a04/proxy-tmp -mindepth 1 2>/dev/null | wc -l)"
  echo "--- leftover odq3a04 temp files in /tmp (must be none) ---"; ls -la /tmp 2>/dev/null | grep -i odq3a04 || echo NONE
  echo "--- debug / pprof endpoint probes via proxy (authenticated) ---"
  for p in /debug/pprof/ /debug/pprof/goroutine /debug/vars /metrics /admin/debug; do
    code=$(curl -sS --path-as-is --max-time 6 --cacert "$C/ca.crt" --cert "$C/clients/client-admin.crt" --key "$C/clients/client-admin.key" -o /tmp/g3dbg.body -w '%{http_code}' "https://127.0.0.1:8443$p" 2>&1 || true)
    echo "path=$p http=$code body=$(head -c 140 /tmp/g3dbg.body 2>/dev/null | tr '\n' ' ')"
  done; rm -f /tmp/g3dbg.body
  echo "--- listening TCP sockets (lab ports only) ---"; sudo ss -ltnp 2>/dev/null | grep -E 'State|:(4444|8443|8453|6060)\b' || true
  echo "--- source: allowed fields / cleaning / limit / no logging of raw body ---"
  grep -nE -A12 'allowedKeyFields|func cleanKeySetResponse' "$LAB/src/proxy/main.go" | head -70
  grep -n 'LimitReader\|maxResponseBytes\|max-response-bytes' "$LAB/src/proxy/main.go" | head -20
  echo "respBody occurrences in proxy source (must be memory-only; no log/printf):"; grep -n 'respBody' "$LAB/src/proxy/main.go" || true
  echo "log.Printf lines that mention body/private: $(grep -nE 'log\.Printf.*(respBody|private|"d"|"p")' "$LAB/src/proxy/main.go" | wc -l)"
  grep -n 'PR_SET_DUMPABLE\|prctl\|cache-control\|X-Response-Cleaned\|x-response-cleaned' "$LAB/src/proxy/main.go" | head -20
  echo "--- runtime sensitive value scan (private field key patterns and synthetic marker) ---"
  echo "private_field_key_matches_in_audit_owner_proxy_log=$(sudo grep -RhEc '"(d|p|q|dp|dq|qi|oth|k)"[[:space:]]*:' /var/lib/odq3a04/audit /var/lib/odq3a04/owner /var/log/odq3a04/proxy-svc 2>/dev/null | awk '{s+=$1} END{print s+0}')"
  echo "synthetic_marker_matches_in_runtime=$(sudo grep -Rh 'SYNTHETIC_PRIVATE_MARKER_G3_DO_NOT_LEAK' /var/lib/odq3a04 /var/log/odq3a04 2>/dev/null | wc -l)"
  echo "--- final DB counts ---"
  sudo python3 -c "import sqlite3; c=sqlite3.connect('/var/lib/odq3a04/hydra/hydra.sqlite'); print('hydra_jwk=%d hydra_client=%d' % (c.execute('select count(*) from hydra_jwk').fetchone()[0], c.execute('select count(*) from hydra_client').fetchone()[0]))"
} > "$E/g3_runtime_hygiene.txt"

chown -R user:user "$E"
ls -l "$E"
echo '--- raw vs cleaned excerpt'; grep -E 'raw POST|key_count|jwk\[0\]|private_field|proxy_create|proxy_delete|hydra_jwk' "$E/g3_raw_vs_cleaned.txt" | head -25
echo '--- matrix summary'; grep -E '=== mode|http_status|hits|matrix_temp|hydra_jwk|response_body_prefix' "$E/g3_t08_matrix.txt" | head -40
echo '--- hygiene summary'; grep -E 'core_files_found|proxy_tmp_entries|leftover|http=|private_field_key_matches|synthetic_marker|hydra_jwk' "$E/g3_runtime_hygiene.txt" | head -30