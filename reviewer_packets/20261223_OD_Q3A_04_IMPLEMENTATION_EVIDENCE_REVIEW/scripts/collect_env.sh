#!/bin/bash
set -uo pipefail
LAB=/home/user/Doubao/chats/38461371714362370/od_q3a_04_lab
E="$LAB/evidence/env"; BIN="$LAB/bin"; C="$LAB/certs"
mkdir -p "$E"

{
  echo "ENV=ENV-Q3A-04-ISOLATED-01 collected_at=$(date -Iseconds)"
  echo "host=$(hostname) kernel=$(uname -srm) os=$(grep -E '^(PRETTY_NAME|VERSION_ID)=' /etc/os-release | tr '\n' ' ')"
  echo "note=isolated Linux lab host (vm); single operator root trust root; synthetic data only"
  echo "--- service identities ---"
  for u in hydra-admin hydra-public proxy-svc audit-sink owner-alert-svc probe-unpriv user hydra-svc; do
    if id "$u" >/dev/null 2>&1; then id "$u"; getent group "$(id -gn "$u")" | awk -F: '{print "primary_group="$1" gid="$3" members="$4}'; else echo "$u: ABSENT"; fi
  done
  echo "--- relevant group memberships ---"
  for g in hydra-admin hydra-public hydra-config hydra-db proxy-svc proxy-clients audit-sink owner-alert-svc probe-unpriv; do getent group "$g" || echo "group $g ABSENT"; done
  echo "--- binary inventory ---"
  for b in hydra od-mtls-proxy od-sinks od-certtool; do
    echo "binary=$b path=$BIN/$b"; sha256sum "$BIN/$b"
    if [ "$b" = hydra ]; then "$BIN/$b" version 2>&1 | head -3 || true; else go version -m "$BIN/$b" 2>&1 | head -4 || true; fi
  done
  echo "--- tool versions ---"; go version; openssl version; python3 --version
  echo "--- config inventory ---"
  for f in "$LAB/config/hydra.yaml" "$LAB/config/rbac-policy.json"; do echo "config=$f"; sha256sum "$f"; done
  echo "--- deployed permissions ---"
  sudo find /etc/odq3a04 /var/lib/odq3a04 -maxdepth 2 -printf '%M %m %u:%g %p\n' 2>&1 | sort
} > "$E/env_inventory.txt"

{
  echo "certificate and CRL inventory at $(date -Iseconds)"
  echo "--- CA / server ---"
  for f in ca.crt server.crt; do echo "== $f"; openssl x509 -in "$C/$f" -noout -subject -issuer -serial -dates -fingerprint -sha256; openssl x509 -in "$C/$f" -noout -ext subjectAltName 2>/dev/null || true; done
  echo "--- clients ---"
  for f in "$C"/clients/*.crt; do
    echo "== $(basename "$f")"; openssl x509 -in "$f" -noout -subject -serial -dates 2>&1; openssl x509 -in "$f" -noout -ext subjectAltName 2>/dev/null | grep -E 'URI:|DNS:' || true; done
  echo "--- active CRL ---"; openssl crl -in "$C/client-crl.pem" -noout -text | grep -E 'Issuer:|Last Update:|Next Update:|Serial Number:|CRL Number:' || openssl crl -in "$C/client-crl.pem" -noout -text | head -40
  echo "--- verify active clients against CA (without CRL check) ---"
  for f in "$C"/clients/{monitor-reader,client-admin,key-custodian,key-deletion-operator,break-glass,unknown-role}.crt; do openssl verify -CAfile "$C/ca.crt" "$f"; done
  echo "--- expected negative chain checks ---"
  openssl verify -CAfile "$C/ca.crt" "$C/clients/expired-client.crt" 2>&1 || true
  openssl verify -CAfile "$C/ca.crt" "$C/clients/wrong-ca.crt" 2>&1 || true
  openssl verify -CAfile "$C/ca.crt" -CRLfile "$C/client-crl.pem" -crl_check "$C/clients/revoked-client.crt" 2>&1 || true
} > "$E/cert_inventory.txt"

cat > "$E/execution_controls.txt" <<'TX'
Execution controls for ENV-Q3A-04-ISOLATED-01
operation_window=2026-12-23 14:00-18:00 Asia/Shanghai (unified with Owner authorization; no separate 14:00-15:00 window)
actual_evidence_collection_window=see per-file collected_at timestamps (all within 14:00-18:00)
authorization=OWNER_IMPLEMENTATION_AUTHORIZATION: AUTHORIZED for WO_OD_Q3A_04, env ENV-Q3A-04-ISOLATED-01, WP-01..WP-05
scope_excluded=production deployment, production keys, KMS/HSM procurement/integration, Q5/Q8c, formal registry changes, T-12 external dependency tests
key_material=synthetic test-only certificates and keys generated for this lab; no production key access
data=synthetic keys/clients created and deleted during tests (hydra_jwk and hydra_client expected zero at end)
operator=single execution operator with root on isolated vm; root/host administrator is explicit trust root; not a production separation-of-duties claim
stop_conditions=stop if any isolation/identity precondition fails; any unauthorized account can connect/read/write; any private key field or synthetic marker reaches response/log/temp; any gate fails; any audit write/ack/verify fails unexpectedly; operation outside window
changes_since_first_submission=shared hydra-svc removed; hydra-admin and hydra-public distinct uids; admin socket root:proxy-clients 0660 under 0711 root:root; proxy-svc sole proxy-clients member; separate audit-sink and owner-alert-svc services and UIDs; proxy reject/cert/CRL/policy/coredump hardened
role_boundary=execution operator drafted evidence; independent Reviewer must review; no self-acceptance of gates
TX

sudo python3 - <<'PY' > "$E/db_inventory.txt"
import sqlite3, os, stat
p='/var/lib/odq3a04/hydra/hydra.sqlite'
st=os.stat(p)
print('db_path='+p)
print('db_mode=%o owner_uid=%d owner_gid=%d size=%d' % (stat.S_IMODE(st.st_mode), st.st_uid, st.st_gid, st.st_size))
c=sqlite3.connect(p)
for t in ('hydra_jwk','hydra_client','hydra_oauth2_authentication_session'):
    try: print('%s_count=%d' % (t, c.execute('select count(*) from '+t).fetchone()[0]))
    except Exception as e: print('%s_error=%s' % (t,e))
PY
chown -R user:user "$E"
ls -l "$E"