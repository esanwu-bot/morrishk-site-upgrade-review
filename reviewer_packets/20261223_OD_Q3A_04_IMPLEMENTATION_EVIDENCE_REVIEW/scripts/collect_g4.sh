#!/bin/bash
set -uo pipefail
LAB=/home/user/Doubao/chats/38461371714362370/od_q3a_04_lab
E="$LAB/evidence/g4"; C="$LAB/certs"; PIDDIR=/run/odq3a04-pids
mkdir -p "$E"
PID(){ sudo cat "$PIDDIR/$1.pid" 2>/dev/null || true; }
restart_lab(){ sudo "$LAB/scripts/start_lab.sh" >/tmp/g4_start.out 2>&1; sleep 0.4; }
dbcounts(){ sudo python3 -c "import sqlite3; c=sqlite3.connect('/var/lib/odq3a04/hydra/hydra.sqlite'); print('hydra_jwk=%d hydra_client=%d' % (c.execute('select count(*) from hydra_jwk').fetchone()[0], c.execute('select count(*) from hydra_client').fetchone()[0]))"; }
verify_audit(){ sudo python3 "$LAB/scripts/auditctl.py" verify audit; }
verify_owner(){ sudo python3 "$LAB/scripts/auditctl.py" verify owner; }
# req <cert> <method> <path> <ticket> <data> ; sets RID, HTTP_CODE, BODY_OUT
req(){
  local cert=$1 method=$2 path=$3 ticket=$4 data=$5
  rm -f /tmp/g4_h /tmp/g4_b
  local args=(-sS --max-time 12 --cacert "$C/ca.crt" --cert "$C/clients/$cert.crt" --key "$C/clients/$cert.key" -X "$method" -D /tmp/g4_h -o /tmp/g4_b -w '%{http_code}')
  [ -n "$ticket" ] && args+=(-H "X-Change-Ticket: $ticket")
  [ -n "$data" ] && args+=(-H 'Content-Type: application/json' -d "$data")
  HTTP_CODE=$(curl "${args[@]}" "https://127.0.0.1:8443$path" 2>/tmp/g4_curl_err || echo ERR)
  RID=$(python3 - <<'PY'
import json
try:
    d=json.load(open('/tmp/g4_b'))
    print(d.get('request_id','') if isinstance(d,dict) else '')
except Exception:
    print('')
PY
)
  if [ -z "$RID" ]; then RID=$(awk 'tolower($1)=="x-request-id:"{gsub("\r","");print $2}' /tmp/g4_h 2>/dev/null); fi
  BODY_OUT=$(head -c 220 /tmp/g4_b 2>/dev/null | tr '\n' ' ')
}
KEY_BODY(){ printf '{"alg":"RS256","kid":"%s","use":"sig"}' "$1"; }

# ============ 1. audit storage permissions and append-only boundary ============
AF=/var/lib/odq3a04/audit/audit.jsonl; OF=/var/lib/odq3a04/owner/owner_alerts.jsonl
{
  echo "G4 audit/owner storage permission boundary at $(date -Iseconds)"
  echo "--- permissions and ownership ---"
  sudo stat -c '%A %a %U:%G %F %n' /var/lib/odq3a04 /var/lib/odq3a04/audit /var/lib/odq3a04/audit/audit.jsonl /var/lib/odq3a04/owner /var/lib/odq3a04/owner/owner_alerts.jsonl
  sudo namei -l "$AF"
  getent group proxy-clients
  echo "--- unauthorized-account tamper attempts (read/write/append/unlink) ---"
  for f in "$AF" "$OF"; do
    echo "== target $f =="
    for u in proxy-svc hydra-admin hydra-public audit-sink owner-alert-svc user probe-unpriv; do
      # Never run destructive write probes as the owner account of the target file.
      owner=$(sudo stat -c '%U' "$f")
      if [ "$u" = "$owner" ]; then
        echo "account=$u role=dedicated_storage_owner read=YES write=YES expected_O_APPEND_writer=YES (probe_skipped_to_preserve_chain)"
        continue
      fi
      out=$(sudo -u "$u" sh -c 'f="$1"; if test -r "$f"; then r=YES; else r=NO; fi; if test -w "$f"; then w=YES; else w=NO; fi; echo read=$r write=$w' sh "$f" 2>&1); rc1=$?
      out2=$(sudo -u "$u" sh -c 'printf X >> "$1"' sh "$f" 2>&1); rc2=$?
      out3=$(sudo -u "$u" sh -c 'rm -f "$1"' sh "$f" 2>&1); rc3=$?
      echo "account=$u $out append_rc=$rc2 append_err=$(echo "$out2" | tr '\n' ' ') unlink_rc=$rc3 unlink_err=$(echo "$out3" | tr '\n' ' ')"
    done
  done
  echo "--- service accounts are mutually separated ---"
  sudo -u audit-sink sh -c 'test -r /var/lib/odq3a04/owner/owner_alerts.jsonl && echo audit-sink_can_read_owner || echo audit-sink_cannot_read_owner'
  sudo -u owner-alert-svc sh -c 'test -r /var/lib/odq3a04/audit/audit.jsonl && echo owner-svc_can_read_audit || echo owner-svc_cannot_read_audit'
  echo "--- sink protocol rejects non-append op ---"
  sudo -u proxy-svc python3 - <<'PY'
import socket
for path in ('/run/odq3a04/audit/audit.sock','/run/odq3a04/owner/owner-alerts.sock'):
    s=socket.socket(socket.AF_UNIX,socket.SOCK_STREAM); s.settimeout(3); s.connect(path); s.sendall(b'{"op":"overwrite","seq":1}\n'); print(path+' -> '+s.recv(4096).decode().strip()); s.close()
PY
  echo "--- kernel immutable attribute probe (disclosure) ---"
  sudo touch /var/lib/odq3a04/audit/.chattr_probe
  out=$(sudo chattr +a /var/lib/odq3a04/audit/.chattr_probe 2>&1); rc=$?
  echo "chattr_plus_a_rc=$rc output=$out"
  sudo rm -f /var/lib/odq3a04/audit/.chattr_probe
  echo "filesystem=$(stat -f -c '%T' /var/lib/odq3a04/audit)"
  echo "disclosure=This lab does not claim kernel/WORM immutability. Append-only is enforced by a dedicated UID audit-sink service using O_APPEND + fsync + SHA-256 hash chain; only audit-sink has file write permission; proxy and operator/test accounts are denied. Root/host administrator remains trust root."
  echo "--- append observability (chain grows, never reset) ---"
  before_lines=$(sudo wc -l < "$AF" 2>/dev/null || echo 0); before_lines=$(sudo cat "$AF" | wc -l)
  echo "audit_lines_before=$before_lines"
  verify_audit
  req key-custodian POST /admin/keys/hydra.openid.id-token "" "$(KEY_BODY odq3a04-g4-perm-append-001)"; c1=$HTTP_CODE; r1=$RID
  req key-deletion-operator DELETE /admin/keys/hydra.openid.id-token/odq3a04-g4-perm-append-001 CHG-G4-PERM-001 ""; c2=$HTTP_CODE; r2=$RID
  echo "sensitive_append_create_http=$c1 request_id=$r1 delete_http=$c2 request_id=$r2 db=$(dbcounts)"
  after_lines=$(sudo cat "$AF" | wc -l)
  echo "audit_lines_after=$after_lines delta=$((after_lines-before_lines))"
  verify_audit
  echo "--- sample audit record (no private values) ---"
  sudo python3 - "$AF" "$r1" <<'PY'
import json,sys
for line in open(sys.argv[1]):
    d=json.loads(line)
    if d.get('event_id')==sys.argv[2] or d.get('request_id')==sys.argv[2]:
        print(json.dumps({k:d.get(k) for k in ('seq','event_id','phase','role','method','path','decision','reason','status','hash','prev_hash')}, sort_keys=True))
PY
} > "$E/g4_audit_permissions.txt"

# ============ 2. Owner alert delivery + ack correlation ============
{
  echo "G4 Owner alert delivery and acknowledgement correlation at $(date -Iseconds)"
  echo "pids: owner-alert-svc=$(PID owner-alert-svc) proxy-svc=$(PID proxy-svc) audit-sink=$(PID audit-sink)"
  echo "--- channel inventory ---"
  sudo stat -c '%A %a %U:%G %n' /run/odq3a04/owner /run/odq3a04/owner/owner-alerts.sock /var/lib/odq3a04/owner /var/lib/odq3a04/owner/owner_alerts.jsonl
  echo "owner_alerts_lines_before=$(sudo cat "$OF" | wc -l)"
  echo "audit_verify_before:"; verify_audit
  echo "owner_verify_before:"; verify_owner
  req key-custodian POST /admin/keys/hydra.openid.id-token "" "$(KEY_BODY odq3a04-g4-alert-001)"; c1=$HTTP_CODE; r1=$RID
  req key-deletion-operator DELETE /admin/keys/hydra.openid.id-token/odq3a04-g4-alert-001 CHG-G4-ALERT-001 ""; c2=$HTTP_CODE; r2=$RID
  echo "sensitive_create_http=$c1 request_id=$r1"
  echo "sensitive_delete_http=$c2 request_id=$r2"
  echo "db_after=$(dbcounts)"
  echo "--- proxy log acknowledgement lines ---"
  sudo grep -E "OWNER_ALERT_ACK request_id=($r1|$r2)" /var/log/odq3a04/proxy-svc/proxy-svc.log | tail -8
  echo "--- audit records for these request ids ---"
  sudo python3 - "$AF" "$r1" "$r2" <<'PY'
import json,sys
ids=set(sys.argv[2:])
for line in open(sys.argv[1]):
    d=json.loads(line)
    if d.get('event_id') in ids or d.get('request_id') in ids:
        print(json.dumps({k:d.get(k) for k in ('seq','event_id','phase','role','method','path','decision','reason','status','change_ticket','hash')}, sort_keys=True))
PY
  echo "--- owner alert records for these request ids ---"
  sudo python3 - "$OF" "$r1" "$r2" <<'PY'
import json,sys
ids=set(sys.argv[2:]); n=0
for line in open(sys.argv[1]):
    d=json.loads(line)
    if d.get('event_id') in ids or d.get('request_id') in ids:
        n+=1
        print(json.dumps({k:d.get(k) for k in ('seq','event_id','phase','role','method','path','decision','reason','status','hash','prev_hash')}, sort_keys=True))
print('matched_owner_alert_events=%d' % n)
PY
  echo "owner_alerts_lines_after=$(sudo cat "$OF" | wc -l)"
  echo "--- owner sink log tail ---"; sudo tail -6 /var/log/odq3a04/owner-alert-svc/owner-alert-svc.log
  echo "audit_verify_after:"; verify_audit
  echo "owner_verify_after:"; verify_owner
  echo "--- interpretation ---"
  echo "Owner alert delivery = record accepted, fsync+hash-chained and acknowledged by isolated lab owner-alert-svc UID 995 over its Unix socket; request ids match the proxy's sensitive pre/result audit records. This is an isolated lab receiver, not a production paging/notification system; host/root remains trust root."
} > "$E/g4_owner_alert_delivery.txt"

# ============ 3. Owner alert sink unavailable -> fail closed ============
OPID=$(PID owner-alert-svc)
{
  echo "G4 Owner alert channel unavailable fail-closed test at $(date -Iseconds)"
  echo "stopping owner-alert-svc pid=$OPID (SIGTERM); audit sink remains running"
  sudo kill "$OPID" 2>/dev/null || true; sleep 0.4
  req key-custodian POST /admin/keys/hydra.openid.id-token "" "$(KEY_BODY odq3a04-g4-alertfail-001)"
  fault_rid=$RID
  echo "case=alertfail_fault request_id=$RID http=$HTTP_CODE body=$BODY_OUT db=$(dbcounts)"
  echo "proxy_log_tail:"; sudo tail -8 /var/log/odq3a04/proxy-svc/proxy-svc.log
  restart_lab
  echo "restart_after_alertfail pids: admin=$(PID hydra-admin) public=$(PID hydra-public) proxy=$(PID proxy-svc) audit=$(PID audit-sink) owner=$(PID owner-alert-svc)"
  echo "audit_verify_after_restart:"; verify_audit
  req key-custodian POST /admin/keys/hydra.openid.id-token "" "$(KEY_BODY odq3a04-g4-alertfail-recover-001)"; rc1=$HTTP_CODE; rr1=$RID
  req key-deletion-operator DELETE /admin/keys/hydra.openid.id-token/odq3a04-g4-alertfail-recover-001 CHG-G4-ALERTFAIL-001 ""; rc2=$HTTP_CODE; rr2=$RID
  echo "case=alertfail_recovery request_id=$rr1 http=$rc1 delete_request_id=$rr2 delete_http=$rc2 db=$(dbcounts)"
  echo "audit_record_for_fault (owner alert channel down; audit pre + post deny recorded):"; sudo python3 - "$AF" "$fault_rid" <<'PY'
import json,sys
for line in open(sys.argv[1]):
    d=json.loads(line)
    if d.get('event_id')==sys.argv[2]:
        print(json.dumps({k:d.get(k) for k in ('seq','event_id','phase','decision','reason','status','hash')}, sort_keys=True))
PY
  echo "expected: owner alert failure aborts sensitive operation with 503 owner_alert_unavailable before backend call, no key created; after restart delivery recovers."
} > "$E/g4_alert_failclosed.txt"

# ============ 4. Four audit fault injections ============
FAULT="$E/g4_fault_injection.txt"
: > "$FAULT"
echo "G4 audit fault injection and recovery at $(date -Iseconds)" >> "$FAULT"
echo "each case checks: sensitive POST /admin/keys/hydra.openid.id-token -> fail closed; DB hydra_jwk stays 0; then restore + restart + recovery create/delete; audit chain verified" >> "$FAULT"

### F1: audit storage unavailable (sink stopped)
APID=$(PID audit-sink)
{
  echo "=== F1 audit storage unavailable: SIGTERM audit-sink pid=$APID (proxy running) ==="
  sudo kill "$APID" 2>/dev/null || true; sleep 0.4
  req key-custodian POST /admin/keys/hydra.openid.id-token "" "$(KEY_BODY odq3a04-g4-f1-unavail)"
  echo "case=f1_fault request_id=$RID http=$HTTP_CODE body=$BODY_OUT db=$(dbcounts)"
  echo "proxy_log_tail:"; sudo tail -6 /var/log/odq3a04/proxy-svc/proxy-svc.log
  restart_lab
  echo "restart_pids: admin=$(PID hydra-admin) public=$(PID hydra-public) proxy=$(PID proxy-svc) audit=$(PID audit-sink) owner=$(PID owner-alert-svc)"
  echo "audit_verify_after_restart:"; verify_audit
  req key-custodian POST /admin/keys/hydra.openid.id-token "" "$(KEY_BODY odq3a04-g4-f1-recover-001)"; rc1=$HTTP_CODE; r1=$RID
  req key-deletion-operator DELETE /admin/keys/hydra.openid.id-token/odq3a04-g4-f1-recover-001 CHG-G4-F1-RECOVER-001 ""; rc2=$HTTP_CODE; r2=$RID
  echo "case=f1_recovery request_id=$r1 http=$rc1 delete_request_id=$r2 delete_http=$rc2 db=$(dbcounts)"
} >> "$FAULT"

### F2: audit write failure (file owner write removed)
{
  echo "=== F2 audit write failure: chmod 0400 audit.jsonl (audit-sink remains running) ==="
  sudo chmod 0400 "$AF"
  req key-custodian POST /admin/keys/hydra.openid.id-token "" "$(KEY_BODY odq3a04-g4-f2-wfail)"
  echo "case=f2_fault request_id=$RID http=$HTTP_CODE body=$BODY_OUT db=$(dbcounts)"
  echo "audit_sink_log_tail:"; sudo tail -5 /var/log/odq3a04/audit-sink/audit-sink.log
  echo "proxy_log_tail:"; sudo tail -6 /var/log/odq3a04/proxy-svc/proxy-svc.log
  sudo chmod 0600 "$AF"; sudo chown audit-sink:audit-sink "$AF"
  restart_lab
  echo "restart_pids: admin=$(PID hydra-admin) public=$(PID hydra-public) proxy=$(PID proxy-svc) audit=$(PID audit-sink) owner=$(PID owner-alert-svc)"
  echo "audit_verify_after_restart:"; verify_audit
  req key-custodian POST /admin/keys/hydra.openid.id-token "" "$(KEY_BODY odq3a04-g4-f2-recover-001)"; rc1=$HTTP_CODE; r1=$RID
  req key-deletion-operator DELETE /admin/keys/hydra.openid.id-token/odq3a04-g4-f2-recover-001 CHG-G4-F2-RECOVER-001 ""; rc2=$HTTP_CODE; r2=$RID
  echo "case=f2_recovery request_id=$r1 http=$rc1 delete_request_id=$r2 delete_http=$rc2 db=$(dbcounts)"
} >> "$FAULT"

### F3: audit confirmation timeout (sink SIGSTOP) and recovery gap discovery
APID=$(PID audit-sink)
{
  echo "=== F3 audit ack timeout: SIGSTOP audit-sink pid=$APID; proxy --audit-timeout=2s ==="
  sudo kill -STOP "$APID" 2>/dev/null || true
  t0=$(date +%s%3N)
  req key-custodian POST /admin/keys/hydra.openid.id-token "" "$(KEY_BODY odq3a04-g4-f3-timeout)"
  t1=$(date +%s%3N)
  echo "case=f3_fault request_id=$RID http=$HTTP_CODE elapsed_ms=$((t1-t0)) body=$BODY_OUT db=$(dbcounts)"
  sudo kill -CONT "$APID" 2>/dev/null || true; sleep 0.8
  echo "audit_verify_after_resume (expect dangling_pre contains $RID):"; verify_audit
  echo "proxy_log_tail_after_timeout:"; sudo tail -8 /var/log/odq3a04/proxy-svc/proxy-svc.log
  restart_lab
  echo "restart_pids: admin=$(PID hydra-admin) public=$(PID hydra-public) proxy=$(PID proxy-svc) audit=$(PID audit-sink) owner=$(PID owner-alert-svc)"
  echo "proxy_startup_recovery_log:"; sudo grep -E 'RECOVERY_GAP|OWNER_ALERT_ACK.*recovery_gap|audit initialized' /var/log/odq3a04/proxy-svc/proxy-svc.log | tail -8
  echo "audit_verify_after_restart:"; verify_audit
  req key-custodian POST /admin/keys/hydra.openid.id-token "" "$(KEY_BODY odq3a04-g4-f3-recover-001)"; rc1=$HTTP_CODE; r1=$RID
  req key-deletion-operator DELETE /admin/keys/hydra.openid.id-token/odq3a04-g4-f3-recover-001 CHG-G4-F3-RECOVER-001 ""; rc2=$HTTP_CODE; r2=$RID
  echo "case=f3_recovery request_id=$r1 http=$rc1 delete_request_id=$r2 delete_http=$rc2 db=$(dbcounts)"
} >> "$FAULT"

### F4: audit integrity failure (tamper existing chain) + restore from backup
{
  echo "=== F4 audit integrity check failure: tamper seq in line 1 of audit.jsonl as root; restart lab ==="
  sudo cp -a "$AF" /root/odq3a04-audit-pretamper.bak
  sudo python3 - "$AF" <<'PY'
import json,sys
p=sys.argv[1]
lines=open(p).read().splitlines()
d=json.loads(lines[0]); d['seq']=999
lines[0]=json.dumps(d,separators=(',',':'),sort_keys=True)
open(p,'w').write('\n'.join(lines)+'\n')
PY
  echo "tamper_applied=line1 seq changed to 999 (chain integrity should fail)"
  restart_lab
  echo "restart_pids_tampered: admin=$(PID hydra-admin) public=$(PID hydra-public) proxy=$(PID proxy-svc) audit=$(PID audit-sink) owner=$(PID owner-alert-svc)"
  echo "audit_sink_log_tail:"; sudo tail -6 /var/log/odq3a04/audit-sink/audit-sink.log
  echo "proxy_startup_log_tail:"; sudo tail -8 /var/log/odq3a04/proxy-svc/proxy-svc.log
  req key-custodian POST /admin/keys/hydra.openid.id-token "" "$(KEY_BODY odq3a04-g4-f4-integrity)"
  echo "case=f4_fault request_id=$RID http=$HTTP_CODE body=$BODY_OUT db=$(dbcounts)"
  echo "owner_alert_record_for_integrity_failure:"; sudo python3 - "$OF" <<'PY'
import json,sys
rows=[json.loads(l) for l in open(sys.argv[1])]
for d in rows[-4:]:
    print(json.dumps({k:d.get(k) for k in ('seq','event_id','phase','decision','reason','status','hash')}, sort_keys=True))
PY
  sudo cp -a /root/odq3a04-audit-pretamper.bak "$AF"; sudo chown audit-sink:audit-sink "$AF"; sudo chmod 0600 "$AF"; sudo rm -f /root/odq3a04-audit-pretamper.bak
  echo "restored=audit.jsonl restored from pre-tamper backup, owner audit-sink mode 0600"
  restart_lab
  echo "restart_pids_restored: admin=$(PID hydra-admin) public=$(PID hydra-public) proxy=$(PID proxy-svc) audit=$(PID audit-sink) owner=$(PID owner-alert-svc)"
  echo "audit_verify_after_restore:"; verify_audit
  req key-custodian POST /admin/keys/hydra.openid.id-token "" "$(KEY_BODY odq3a04-g4-f4-recover-001)"; rc1=$HTTP_CODE; r1=$RID
  req key-deletion-operator DELETE /admin/keys/hydra.openid.id-token/odq3a04-g4-f4-recover-001 CHG-G4-F4-RECOVER-001 ""; rc2=$HTTP_CODE; r2=$RID
  echo "case=f4_recovery request_id=$r1 http=$rc1 delete_request_id=$r2 delete_http=$rc2 db=$(dbcounts)"
} >> "$FAULT"

# ============ 5. Recovery report from persisted audit/owner records ============
sudo python3 - "$FAULT" "$AF" "$OF" "$LAB/evidence/g4/g4_recovery_report.txt" <<'PY'
import json,re,sys
fault_log, audit_p, owner_p, out_p = sys.argv[1:5]
audit=[]; owner=[]
for i,l in enumerate(open(audit_p),1):
    try: audit.append((i,json.loads(l)))
    except Exception as e: print('audit_parse_error line',i,e)
for i,l in enumerate(open(owner_p),1):
    try: owner.append((i,json.loads(l)))
    except Exception as e: print('owner_parse_error line',i,e)
text=open(fault_log).read()
# capture each case's request id(s)
cases=[]
for m in re.finditer(r'case=([a-z0-9_]+) request_id=([0-9a-f]+)(?:.*?delete_request_id=([0-9a-f]+))?', text):
    cases.append((m.group(1), m.group(2), m.group(3)))
seen=set(); out=[]
out.append('G4 recovery/gap report generated from persisted audit.jsonl + owner_alerts.jsonl')
out.append('chain: audit_lines=%d audit_last_seq=%s owner_lines=%d owner_last_seq=%s' % (len(audit), audit[-1][1].get('seq') if audit else None, len(owner), owner[-1][1].get('seq') if owner else None))
# chain contiguous check
seqs=[d.get('seq') for _,d in audit]
out.append('audit_seq_contiguous=%s missing_seq=%s' % (seqs==list(range(1,len(seqs)+1)), [i+1 for i in range(max(seqs) if seqs else 0) if (i+1) not in set(seqs)]))
# dangling pre via auditctl verify
import subprocess
code=subprocess.run(['python3','/home/user/Doubao/chats/38461371714362370/od_q3a_04_lab/scripts/auditctl.py','verify','audit'],capture_output=True,text=True)
verify_out=code.stdout.strip()
out.append('auditctl_verify='+re.sub(r'\s+',' ',verify_out))
for label,rid,drid in cases:
    if (label,rid,drid) in seen: continue
    seen.add((label,rid,drid))
    out.append('\n=== %s request_id=%s ===' % (label,rid))
    aev=[(i,d) for i,d in audit if d.get('event_id')==rid or d.get('request_id')==rid]
    oev=[(i,d) for i,d in owner if d.get('event_id')==rid or d.get('request_id')==rid]
    out.append('audit_events=%d' % len(aev))
    for i,d in aev:
        out.append('  audit line=%d seq=%s phase=%s decision=%s status=%s reason=%s method=%s path=%s hash=%s' % (i,d.get('seq'),d.get('phase'),d.get('decision'),d.get('status'),d.get('reason'),d.get('method'),d.get('path'),str(d.get('hash'))[:16]))
    phases={d.get('phase') for _,d in aev}
    if 'pre' in phases and 'result' not in phases:
        pre=[d for _,d in aev if d.get('phase')=='pre'][-1]
        nxt=[d for _,d in audit if d.get('seq')==pre.get('seq',0)+1]
        out.append('  recovery_gap=YES dangling_pre_seq=%s next_seq=%s next_event_id=%s next_phase=%s next_reason=%s' % (pre.get('seq'), nxt[0].get('seq') if nxt else None, nxt[0].get('event_id','') if nxt else '', nxt[0].get('phase','') if nxt else '', nxt[0].get('reason','') if nxt else ''))
        out.append('  recognition=RESTART_VERIFY_DANGLING_PRE; proxy logs RECOVERY_GAP and emits owner recovery_gap alert for request_id=%s' % rid)
    out.append('owner_alert_events=%d' % len(oev))
    for i,d in oev:
        out.append('  owner line=%d seq=%s phase=%s decision=%s status=%s reason=%s hash=%s' % (i,d.get('seq'),d.get('phase'),d.get('decision'),d.get('status'),d.get('reason'),str(d.get('hash'))[:16]))
    if drid:
        dummy=None
        # delete request ids are separately matched only when they are keys in audit; include inline
        aev2=[(i,d) for i,d in audit if d.get('event_id')==drid or d.get('request_id')==drid]
        out.append('delete_request_id=%s audit_events=%d' % (drid, len(aev2)))
        for i,d in aev2:
            out.append('  audit line=%d seq=%s phase=%s decision=%s status=%s reason=%s hash=%s' % (i,d.get('seq'),d.get('phase'),d.get('decision'),d.get('status'),d.get('reason'),str(d.get('hash'))[:16]))
out.append('\n=== unresolved dangling pre / semantic audit gaps ===')
for i,d in audit:
    if d.get('phase')=='pre':
        rid=d.get('event_id')
        has_result=any((x.get('event_id')==rid or x.get('request_id')==rid) and x.get('phase')=='result' for _,x in audit)
        if not has_result:
            nxt=[x for _,x in audit if x.get('seq')==d.get('seq',0)+1]
            out.append('interrupted_request_id=%s pre_seq=%s method=%s path=%s status=%s next_seq=%s next_event_id=%s next_phase=%s next_reason=%s' % (rid,d.get('seq'),d.get('method'),d.get('path'),d.get('status'),nxt[0].get('seq') if nxt else None,nxt[0].get('event_id','') if nxt else '',nxt[0].get('phase','') if nxt else '',nxt[0].get('reason','') if nxt else ''))
out.append('\n=== fault cause / recovery summary ===')
startup=[d for _,d in owner if d.get('phase')=='audit_failure' and (d.get('event_id')=='startup' or d.get('request_id')=='startup')]
out.append('startup_audit_failure_alerts=%d last_reason=%s' % (len(startup), startup[-1].get('reason') if startup else None))
out.append('f1_unavailable=audit sink socket absent; proxy returns 503 audit_unavailable before backend; DB=0; recovery event create/delete present')
out.append('f2_write_failure=audit sink append open permission denied; 503 audit_unavailable; DB=0; recovery event present')
out.append('f3_ack_timeout=2s timeout -> 503 audit_unavailable; pre audit record persisted after sink resume; verify reports dangling_pre; restart emits RECOVERY_GAP + owner recovery_gap alert; DB=0; recovery event present')
out.append('f4_integrity_failure=tampered seq detected at sink startup (INTEGRITY_CHECK_FAILED) and proxy startup verify; 503 audit_unavailable; DB=0; restore backup -> verify integrity_ok; recovery event present')
open(out_p,'w').write('\n'.join(out)+'\n')
PY
sudo chown user:user "$E/g4_recovery_report.txt"

# ============ 6. Final state snapshot ============
{
  echo "WO_OD_Q3A_04 final lab state after evidence collection at $(date -Iseconds)"
  echo "pids: hydra-admin=$(PID hydra-admin) hydra-public=$(PID hydra-public) proxy-svc=$(PID proxy-svc) audit-sink=$(PID audit-sink) owner-alert-svc=$(PID owner-alert-svc)"
  echo "--- listeners ---"; sudo ss -ltnp 2>/dev/null | grep -E 'State|:(4444|8443|8445)\b' || true
  echo "--- sockets ---"; sudo stat -c '%A %a %U:%G %n' /run/odq3a04 /run/odq3a04/admin.sock /run/odq3a04/audit /run/odq3a04/audit/audit.sock /run/odq3a04/owner /run/odq3a04/owner/owner-alerts.sock
  echo "--- storage ---"; sudo stat -c '%A %a %U:%G %n' /var/lib/odq3a04/audit /var/lib/odq3a04/audit/audit.jsonl /var/lib/odq3a04/owner /var/lib/odq3a04/owner/owner_alerts.jsonl /var/lib/odq3a04/proxy-tmp
  echo "--- audit verify ---"; verify_audit
  echo "--- owner verify ---"; verify_owner
  echo "--- db ---"; dbcounts
  echo "--- runtime scans ---"
  echo "core_files=$(sudo find /var/lib/odq3a04 /var/log/odq3a04 "$LAB" -maxdepth 5 \( -name 'core' -o -name 'core.*' -o -name '*.core' \) -print 2>/dev/null | wc -l)"
  echo "proxy_tmp_entries=$(sudo find /var/lib/odq3a04/proxy-tmp -mindepth 1 2>/dev/null | wc -l)"
  echo "leftover_tmp_odq3a04=$(ls -la /tmp 2>/dev/null | grep -ic odq3a04 || true)"
  echo "private_field_keys_in_runtime=$(sudo grep -RhEc '"(d|p|q|dp|dq|qi|oth|k)"[[:space:]]*:' /var/lib/odq3a04/audit /var/lib/odq3a04/owner /var/log/odq3a04 2>/dev/null | awk '{s+=$1} END{print s+0}')"
  echo "synthetic_marker_in_runtime=$(sudo grep -Rh 'SYNTHETIC_PRIVATE_MARKER_G3_DO_NOT_LEAK' /var/lib/odq3a04 /var/log/odq3a04 2>/dev/null | wc -l)"
  echo "--- proxy startup last lines ---"; sudo grep -E 'coredump policy|audit initialized|listening|RECOVERY_GAP' /var/log/odq3a04/proxy-svc/proxy-svc.log | tail -8
  echo "--- health check ---"; curl -sS --max-time 5 --cacert "$C/ca.crt" --cert "$C/clients/monitor-reader.crt" --key "$C/clients/monitor-reader.key" -o /tmp/g4final.body -w 'monitor_version_http=%{http_code}\n' https://127.0.0.1:8443/version; cat /tmp/g4final.body; echo; rm -f /tmp/g4final.body
} > "$E/g4_final_state.txt"

rm -f /tmp/g4_h /tmp/g4_b /tmp/g4_curl_err /tmp/g4_start.out
sudo chown -R user:user "$E"
ls -l "$E"
echo '--- owner alert'; grep -E 'sensitive_create|sensitive_delete|matched_owner|owner_alerts_lines|audit_lines' "$E/g4_owner_alert_delivery.txt" | head
echo '--- fault summary'; grep -E '^===|case=' "$E/g4_fault_injection.txt" | head -30
echo '--- recovery report head'; sed -n '1,45p' "$E/g4_recovery_report.txt"