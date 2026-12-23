#!/bin/bash
set -uo pipefail
LAB=/home/user/Doubao/chats/38461371714362370/od_q3a_04_lab
E="$LAB/evidence/g2"; C="$LAB/certs"; PIDDIR=/run/odq3a04-pids
mkdir -p "$E"
PID(){ sudo cat "$PIDDIR/$1.pid" 2>/dev/null || true; }
curl_common=(--cacert "$C/ca.crt" --max-time 8 -sS)

# Post-G1 restart health check
{
  echo "G2 post-G1-restart check at $(date -Iseconds)"
  echo "pids: hydra-admin=$(PID hydra-admin) hydra-public=$(PID hydra-public) proxy-svc=$(PID proxy-svc) audit-sink=$(PID audit-sink) owner-alert-svc=$(PID owner-alert-svc)"
  echo -n "monitor /version: "; curl "${curl_common[@]}" --cert "$C/clients/monitor-reader.crt" --key "$C/clients/monitor-reader.key" -o /tmp/g2p.body -w 'http=%{http_code}' https://127.0.0.1:8443/version; echo " body=$(cat /tmp/g2p.body 2>/dev/null)"
  echo "audit verify after restart:"; sudo python3 "$LAB/scripts/auditctl.py" verify audit
  rm -f /tmp/g2p.body
} > "$E/g2_post_restart_check.txt"

# TLS negative + positive
{
  echo "G2 mTLS certificate negative tests at $(date -Iseconds)"
  echo "endpoint=https://127.0.0.1:8443/version (monitor-reader cert for positive case)"
  run_case(){
    label=$1; cert=$2; key=$3
    rm -f /tmp/g2tls.body
    before=$(sudo cat /var/log/odq3a04/proxy-svc/proxy-svc.log 2>/dev/null | wc -l)
    before=${before:-0}
    if [ -n "$cert" ]; then
      out=$(curl "${curl_common[@]}" --cert "$cert" --key "$key" -o /tmp/g2tls.body -w 'http=%{http_code}' https://127.0.0.1:8443/version 2>&1); rc=$?
    else
      out=$(curl --cacert "$C/ca.crt" --max-time 8 -sS -o /tmp/g2tls.body -w 'http=%{http_code}' https://127.0.0.1:8443/version 2>&1); rc=$?
    fi
    sleep 0.2
    log=$(sudo tail -n +$((before+1)) /var/log/odq3a04/proxy-svc/proxy-svc.log 2>/dev/null | grep 'TLS handshake error' | tail -1); [ -n "$log" ] || log=NONE
    echo "case=$label exit=$rc $out body_prefix=$(head -c 120 /tmp/g2tls.body 2>/dev/null)"
    echo "  proxy_log_last_tls_error=$log"
  }
  run_case valid-monitor "$C/clients/monitor-reader.crt" "$C/clients/monitor-reader.key"
  run_case no-client-cert "" ""
  run_case wrong-ca "$C/clients/wrong-ca.crt" "$C/clients/wrong-ca.key"
  run_case expired "$C/clients/expired-client.crt" "$C/clients/expired-client.key"
  run_case revoked "$C/clients/revoked-client.crt" "$C/clients/revoked-client.key"
  echo "--- expected ---"
  echo "valid-monitor: 200. no-client-cert / wrong-ca / expired / revoked: TLS handshake failure, no HTTP response; proxy log shows corresponding reason."
  rm -f /tmp/g2tls.body
} > "$E/g2_tls_negative.log"

# Subject mapping + CRL
{
  echo "G2 client subject / certificate mapping at $(date -Iseconds)"
  for f in "$C"/clients/*.crt; do
    echo "== $(basename "$f")"
    openssl x509 -in "$f" -noout -subject -serial -dates 2>&1
    openssl x509 -in "$f" -noout -ext subjectAltName 2>/dev/null | grep -E 'URI:|DNS:' || true
  done
  echo "--- CRL details ---"
  openssl crl -in "$C/client-crl.pem" -noout -text | sed -n '1,45p'
  echo "--- openssl verify expectations ---"
  openssl verify -CAfile "$C/ca.crt" "$C/clients/monitor-reader.crt" 2>&1 || true
  openssl verify -CAfile "$C/ca.crt" "$C/clients/expired-client.crt" 2>&1 || true
  openssl verify -CAfile "$C/ca.crt" "$C/clients/wrong-ca.crt" 2>&1 || true
  openssl verify -CAfile "$C/ca.crt" -CRLfile "$C/client-crl.pem" -crl_check "$C/clients/revoked-client.crt" 2>&1 || true
  echo "--- mapping rule in proxy ---"
  echo "role URI = spiffe://od-q3a-04-isolated-01/role/<role>; role is read from verified client certificate URI SAN only; caller-supplied X-SPIFFE-Role headers are ignored."
} > "$E/g2_subject_mapping.txt"

# Fail-closed policy and CRL tests
DEP=/etc/odq3a04/proxy
restore_policy(){ sudo install -o root -g proxy-svc -m 0440 "$LAB/config/rbac-policy.json" "$DEP/rbac-policy.json"; }
restore_crl(){ sudo install -o root -g proxy-svc -m 0440 "$C/client-crl.pem" "$DEP/client-crl.pem"; }
req_status(){ rm -f /tmp/g2fc.body; curl "${curl_common[@]}" --cert "$C/clients/client-admin.crt" --key "$C/clients/client-admin.key" -o /tmp/g2fc.body -w 'http=%{http_code}' https://127.0.0.1:8443/admin/clients 2>&1; }
{
  echo "G2 fail-closed policy / authentication component failure tests at $(date -Iseconds)"
  echo "request=client-admin GET /admin/clients"
  restore_policy; restore_crl
  echo "baseline $(req_status) body=$(head -c 120 /tmp/g2fc.body 2>/dev/null)"
  sudo cp "$DEP/rbac-policy.json" /tmp/g2-rbac.bak
  sudo rm -f "$DEP/rbac-policy.json"
  out=$(req_status); echo "policy_missing $out body=$(head -c 160 /tmp/g2fc.body 2>/dev/null)"
  restore_policy
  echo "after_policy_restore $(req_status) body=$(head -c 80 /tmp/g2fc.body 2>/dev/null)"
  echo '{invalid json' | sudo tee "$DEP/rbac-policy.json" >/dev/null; sudo chown root:proxy-svc "$DEP/rbac-policy.json"; sudo chmod 0440 "$DEP/rbac-policy.json"
  out=$(req_status); echo "policy_invalid_json $out body=$(head -c 160 /tmp/g2fc.body 2>/dev/null)"
  restore_policy
  echo "after_invalid_policy_restore $(req_status) body=$(head -c 80 /tmp/g2fc.body 2>/dev/null)"
  sudo cp "$DEP/client-crl.pem" /tmp/g2-crl.bak
  printf 'BROKEN-CRL\n' | sudo tee "$DEP/client-crl.pem" >/dev/null; sudo chown root:proxy-svc "$DEP/client-crl.pem"; sudo chmod 0440 "$DEP/client-crl.pem"
  out=$(req_status); rc=$?; echo "crl_invalid exit=$rc $out body=$(head -c 120 /tmp/g2fc.body 2>/dev/null) proxy_log_last=$(sudo grep -E 'client CRL|TLS handshake error' /var/log/odq3a04/proxy-svc/proxy-svc.log | tail -1)"
  restore_crl
  echo "after_invalid_crl_restore $(req_status) body=$(head -c 80 /tmp/g2fc.body 2>/dev/null)"
  sudo rm -f "$DEP/client-crl.pem"
  out=$(req_status); rc=$?; echo "crl_missing exit=$rc $out body=$(head -c 120 /tmp/g2fc.body 2>/dev/null) proxy_log_last=$(sudo grep -E 'client CRL|TLS handshake error' /var/log/odq3a04/proxy-svc/proxy-svc.log | tail -1)"
  restore_crl
  echo "after_missing_crl_restore $(req_status) body=$(head -c 80 /tmp/g2fc.body 2>/dev/null)"
  echo "--- expected ---"
  echo "policy missing/invalid: 503 policy_unavailable (no backend call). CRL invalid/missing: TLS handshake fails closed and valid requests fail; restoring policy/CRL recovers 200. All tests are in-process/runtime, no restart used to mask failures."
  sudo rm -f /tmp/g2-rbac.bak /tmp/g2-crl.bak /tmp/g2fc.body
} > "$E/g2_fail_closed.log"

# RBAC + path matrix
{
  echo "G2 RBAC and path validation matrix at $(date -Iseconds)"
  echo "each request uses verified client certificate identity; no relying on caller headers"
  req(){
    label=$1; certname=$2; method=$3; path=$4; ticket=$5; data=$6
    local args=(-sS --path-as-is --max-time 8 --cacert "$C/ca.crt" --cert "$C/clients/$certname.crt" --key "$C/clients/$certname.key" -X "$method" -D /tmp/g2hdr -o /tmp/g2body -w 'http=%{http_code}')
    [ -n "$ticket" ] && args+=(-H "X-Change-Ticket: $ticket")
    [ -n "$data" ] && args+=(-H 'Content-Type: application/json' -d "$data")
    out=$(curl "${args[@]}" "https://127.0.0.1:8443$path" 2>&1); rc=$?
    body=$(head -c 200 /tmp/g2body 2>/dev/null | tr '\n' ' ')
    echo "case=$label cert=$certname method=$method path=$path ticket=${ticket:-NONE} exit=$rc $out body=$body"
  }
  req monitor_version monitor-reader GET /version "" ""
  req monitor_health_alive monitor-reader GET /health/alive "" ""
  req monitor_admin_clients_denied monitor-reader GET /admin/clients "" ""
  req client_admin_clients_allowed client-admin GET /admin/clients "" ""
  req client_admin_keys_denied client-admin GET /admin/keys/hydra.openid.id-token "" ""
  req client_admin_unknown_route_denied client-admin GET /admin/unknown "" ""
  req custodian_get_keys_denied key-custodian GET /admin/keys/hydra.openid.id-token "" ""
  req custodian_create_key_allowed key-custodian POST /admin/keys/hydra.openid.id-token "" '{"alg":"RS256","kid":"odq3a04-g2-rbac-001","use":"sig"}'
  req deletion_no_ticket_denied key-deletion-operator DELETE /admin/keys/hydra.openid.id-token/odq3a04-g2-rbac-001 "" ""
  req deletion_invalid_ticket_denied key-deletion-operator DELETE /admin/keys/hydra.openid.id-token/odq3a04-g2-rbac-001 "bad ticket!" ""
  req deletion_valid_ticket_allowed key-deletion-operator DELETE /admin/keys/hydra.openid.id-token/odq3a04-g2-rbac-001 "CHG-G2-RBAC-001" ""
  req unknown_role_denied unknown-role GET /version "" ""
  req break_glass_empty_denied break-glass GET /version "" ""
  out=$(curl -sS --path-as-is --max-time 8 --cacert "$C/ca.crt" --cert "$C/clients/monitor-reader.crt" --key "$C/clients/monitor-reader.key" -H 'X-SPIFFE-Role: client-admin' -o /tmp/g2body -w 'http=%{http_code}' https://127.0.0.1:8443/admin/clients 2>&1); echo "case=forged_header_denied cert=monitor-reader header_X-SPIFFE-Role=client-admin $out body=$(head -c 160 /tmp/g2body 2>/dev/null)"
  for p in '/admin/keys/%2e%2e/keys/hydra.openid.id-token' '/admin//keys' '/admin/keys/..%2fkeys/hydra.openid.id-token' '/debug/pprof/' '//admin/keys' '/admin/keys;foo/hydra.openid.id-token' '/admin/keys/../keys/hydra.openid.id-token'; do
    req "bad_path[$p]" monitor-reader GET "$p" "" ""
  done
  echo "--- note on change ticket ---"
  echo "X-Change-Ticket is checked for required presence and format ^[A-Z0-9_-]{4,64}$; this isolated lab does not integrate an external change-control approval service, so ticket value semantics are not independently verified."
  echo "--- final DB counts ---"
  sudo python3 -c "import sqlite3; c=sqlite3.connect('/var/lib/odq3a04/hydra/hydra.sqlite'); print('hydra_jwk=%d hydra_client=%d' % (c.execute('select count(*) from hydra_jwk').fetchone()[0], c.execute('select count(*) from hydra_client').fetchone()[0]))"
  rm -f /tmp/g2hdr /tmp/g2body
} > "$E/g2_matrix.log"

chown -R user:user "$E"
ls -l "$E"
echo '--- TLS'; sed -n '1,15p' "$E/g2_tls_negative.log"
echo '--- matrix tail'; tail -15 "$E/g2_matrix.log"