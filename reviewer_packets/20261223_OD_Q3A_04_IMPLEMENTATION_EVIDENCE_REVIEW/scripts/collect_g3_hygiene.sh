#!/bin/bash
set -uo pipefail
LAB=/home/user/Doubao/chats/38461371714362370/od_q3a_04_lab
E="$LAB/evidence/g3"; C="$LAB/certs"
PRX=$(sudo cat /run/odq3a04-pids/proxy-svc.pid 2>/dev/null || true)
{
  echo "G3 static and runtime hygiene checks at $(date -Iseconds)"
  echo "proxy_pid=$PRX"
  echo "--- process cmdline ---"; sudo tr '\0' ' ' < /proc/$PRX/cmdline; echo
  echo "--- process security-relevant env ---"; sudo sh -c "tr '\\0' '\\n' < /proc/$PRX/environ" | grep -E '^(GOTRACEBACK|TMPDIR|PATH|HOME)=' || true
  echo "--- process limits (core) ---"; sudo grep -E 'Max core file size|Max open files' /proc/$PRX/limits
  echo "--- process status core flags ---"; sudo grep -E '^(CoreDumping|Dumpable|NoNewPrivs|Seccomp)' /proc/$PRX/status || true
  echo "--- startup coredump policy log (last startup entries) ---"; sudo grep -E 'coredump policy|AUDIT INTEGRITY|listening' /var/log/odq3a04/proxy-svc/proxy-svc.log | tail -6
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
  echo "--- source: allowed/private field whitelist and fail-closed cleaning ---"
  grep -nE -A35 'func cleanKeySetResponse' "$LAB/src/proxy/main.go" | head -45
  echo "--- source: field definitions ---"
  grep -nE -A8 'privateJWKField|publicJWKField' "$LAB/src/proxy/main.go" | head -35
  echo "--- source: response size limit / no logging of raw body ---"
  grep -n 'LimitReader\|maxResponseBytes\|max-response-bytes' "$LAB/src/proxy/main.go" | head -20
  echo "respBody occurrences in proxy source (memory-only; no log/printf):"; grep -n 'respBody' "$LAB/src/proxy/main.go" || true
  echo "log.Printf lines that mention body/private: $(grep -nE 'log\.Printf.*(respBody|private|"d"|"p")' "$LAB/src/proxy/main.go" | wc -l)"
  grep -n 'PR_SET_DUMPABLE\|prctl\|Cache-Control\|X-Response-Cleaned' "$LAB/src/proxy/main.go" | head -20
  echo "--- runtime sensitive value scan (private field key patterns and synthetic marker) ---"
  echo "private_field_key_matches_in_audit_owner_proxy_log=$(sudo grep -RhEc '"(d|p|q|dp|dq|qi|oth|k)"[[:space:]]*:' /var/lib/odq3a04/audit /var/lib/odq3a04/owner /var/log/odq3a04/proxy-svc 2>/dev/null | awk '{s+=$1} END{print s+0}')"
  echo "synthetic_marker_matches_in_runtime=$(sudo grep -Rh 'SYNTHETIC_PRIVATE_MARKER_G3_DO_NOT_LEAK' /var/lib/odq3a04 /var/log/odq3a04 2>/dev/null | wc -l)"
  echo "--- final DB counts ---"
  sudo python3 -c "import sqlite3; c=sqlite3.connect('/var/lib/odq3a04/hydra/hydra.sqlite'); print('hydra_jwk=%d hydra_client=%d' % (c.execute('select count(*) from hydra_jwk').fetchone()[0], c.execute('select count(*) from hydra_client').fetchone()[0]))"
} > "$E/g3_runtime_hygiene.txt"
chown user:user "$E/g3_runtime_hygiene.txt"
head -22 "$E/g3_runtime_hygiene.txt"