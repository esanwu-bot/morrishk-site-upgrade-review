#!/bin/bash
set -uo pipefail
LAB=/home/user/Doubao/chats/38461371714362370/od_q3a_04_lab
E="$LAB/evidence/g1"; C="$LAB/certs"; PIDDIR=/run/odq3a04-pids
mkdir -p "$E"
pidof_file(){ sudo cat "$PIDDIR/$1.pid" 2>/dev/null || true; }
APID=$(pidof_file hydra-admin); PPID_=$(pidof_file hydra-public); XPROXY=$(pidof_file proxy-svc); ASINK=$(pidof_file audit-sink); OSINK=$(pidof_file owner-alert-svc)

{
  echo "G1 socket and identity isolation at $(date -Iseconds) ENV=ENV-Q3A-04-ISOLATED-01"
  echo "run_segment=G1 baseline before intentional drift test"
  echo "pids: hydra-admin=$APID hydra-public=$PPID_ proxy-svc=$XPROXY audit-sink=$ASINK owner-alert-svc=$OSINK"
  echo "--- process identity and cmdline ---"
  for p in "$APID" "$PPID_" "$XPROXY" "$ASINK" "$OSINK"; do
    [ -n "$p" ] || continue
    echo "== pid=$p"
    ps -o pid,uid,gid,user,group,args -p "$p" --no-headers 2>&1
    echo "cmdline=$(sudo tr '\0' ' ' < /proc/$p/cmdline 2>/dev/null)"
    echo "status=$(sudo grep -E '^(Uid|Gid|Groups|CoreDumping)' /proc/$p/status 2>/dev/null | tr '\n' ' ')"
  done
  echo "--- process start time ---"; ps -o pid,lstart,etime,args -p "$APID,$PPID_,$XPROXY,$ASINK,$OSINK" 2>&1
  echo "--- runtime directory and socket permissions ---"
  sudo ls -la /run/odq3a04 /run/odq3a04/audit /run/odq3a04/owner
  sudo stat -c '%A %a %U:%G %F %n' /run/odq3a04 /run/odq3a04/admin.sock /run/odq3a04/audit/audit.sock /run/odq3a04/owner/owner-alerts.sock
  namei -l /run/odq3a04/admin.sock
  echo "--- proxy-clients group ---"; getent group proxy-clients; id hydra-svc 2>&1 || true
  echo "--- /proc/net/unix entries for lab sockets ---"
  sudo grep -E '/run/odq3a04' /proc/net/unix
  ADMIN_INODE=$(sudo python3 - <<'PY'
for line in open('/proc/net/unix'):
    p=line.split()
    if len(p)>=8 and p[7]=='/run/odq3a04/admin.sock':
        print(p[6])
PY
)
  echo "admin_socket_inode=${ADMIN_INODE:-NOT_FOUND}"
  echo "--- FD association: admin socket inode vs /proc/<pid>/fd (socket:[inode] targets) ---"
  for pair in "hydra-admin:$APID" "hydra-public:$PPID_" "proxy-svc:$XPROXY" "audit-sink:$ASINK" "owner-alert-svc:$OSINK"; do
    name=${pair%%:*}; p=${pair##*:};
    hits=$(sudo python3 - "$p" "$ADMIN_INODE" <<'PY'
import os,sys
pid=sys.argv[1]; ino=sys.argv[2]
if not pid: print('0'); raise SystemExit
targets=[]
try:
    for fd in os.listdir('/proc/%s/fd'%pid):
        try: t=os.readlink('/proc/%s/fd/%s'%(pid,fd))
        except OSError: continue
        targets.append((fd,t))
except OSError as e:
    print('ERR:'+str(e)); raise SystemExit
m=[fd for fd,t in targets if t=='socket:[%s]'%ino]
print('%d %s' % (len(m), ','.join('fd='+x for x in m)))
PY
)
    echo "$name pid=$p admin_socket_inode_matches=$hits"
    echo "  all_socket_fds_for_$name=$(sudo python3 - "$p" <<'PY'
import os,sys
pid=sys.argv[1]
try:
    out=[]
    for fd in sorted(os.listdir('/proc/%s/fd'%pid), key=lambda x:int(x) if x.isdigit() else 0):
        try: t=os.readlink('/proc/%s/fd/%s'%(pid,fd))
        except OSError: continue
        if t.startswith('socket:'): out.append(fd+'->'+t)
    print(','.join(out) if out else 'NONE')
except OSError as e: print('ERR:'+str(e))
PY
)"
  done
  echo "--- listeners (TCP and Unix) ---"
  sudo ss -ltnp 2>/dev/null | grep -E 'State|:(4444|8443|4445)\b' || true
  sudo ss -lxnp 2>/dev/null | grep -E 'State|/run/odq3a04' || true
  echo "--- expected conclusion for G1 isolation ---"
  echo "public Hydra uid=$(id -u hydra-public), admin Hydra uid=$(id -u hydra-admin), distinct; admin socket owner root group proxy-clients mode 0660; proxy-svc is only proxy-clients member; public/admin socket inode matches must be 0 for public and 1 for admin listener."
} > "$E/g1_isolation.txt"

{
  echo "G1 direct Unix socket access tests at $(date -Iseconds)"
  echo "socket=/run/odq3a04/admin.sock mode=$(sudo stat -c '%A %U:%G' /run/odq3a04/admin.sock) parent=$(sudo stat -c '%A %U:%G' /run/odq3a04)"
  echo "test command: curl --unix-socket /run/odq3a04/admin.sock -sS -m 3 http://localhost/version"
  for u in proxy-svc hydra-admin hydra-public user probe-unpriv; do
    out=$(sudo -u "$u" sh -c 'curl --unix-socket /run/odq3a04/admin.sock -sS -m 3 http://localhost/version 2>&1'); rc=$?
    echo "account=$u exit=$rc output=$out"
  done
  echo "--- identities ---"
  for u in proxy-svc hydra-admin hydra-public user probe-unpriv hydra-svc; do
    if id "$u" >/dev/null 2>&1; then id "$u"; else echo "$u: ABSENT"; fi
  done
  getent group proxy-clients
  echo "expected: only proxy-svc (same uid, member of proxy-clients) can connect and receives Hydra /version 200; all other listed accounts fail to connect; hydra-svc absent."
} > "$E/g1_socket_access.txt"

{
  echo "G1 TCP exposure checks at $(date -Iseconds)"
  echo "--- lab TCP listeners ---"; sudo ss -ltnp 2>/dev/null | grep -E 'State|:(4444|8443|4445)\b' || true
  echo "--- loopback probes ---"
  for port in 4444 8443 4445; do
    out=$(curl -sS --max-time 2 "http://127.0.0.1:$port/version" 2>&1); rc=$?
    echo "127.0.0.1:$port exit=$rc output=$(echo "$out" | head -c 200)"
  done
  echo "--- non-loopback interface probes ---"
  IP=$(hostname -I | awk '{print $1}')
  echo "non_loopback_ip=$IP"
  for port in 4444 8443 4445; do
    out=$(curl -sS --max-time 2 "http://$IP:$port/version" 2>&1); rc=$?
    echo "$IP:$port exit=$rc output=$(echo "$out" | head -c 200)"
  done
  echo "--- expected conclusion ---"
  echo "4444 (public Hydra) and 8443 (mTLS proxy) are loopback listeners; 4445 Admin API has no listener. Non-loopback probes must be connection refused. Plain http to 8443 is refused by TLS handling; use https with client cert for valid requests."
} > "$E/g1_tcp_denials.txt"

{
  echo "G1 runtime permission drift tests at $(date -Iseconds) (segment baseline pids: admin=$APID public=$PPID_ proxy=$XPROXY)"
  echo "request: client-admin GET https://127.0.0.1:8443/admin/clients"
  req(){ curl -sS --max-time 5 --cacert "$C/ca.crt" --cert "$C/clients/client-admin.crt" --key "$C/clients/client-admin.key" -o /tmp/g1drift.body -w 'http=%{http_code}' https://127.0.0.1:8443/admin/clients 2>&1; echo " body=$(head -c 160 /tmp/g1drift.body 2>/dev/null)"; }
  echo "baseline $(req)"
  sudo chmod 0600 /run/odq3a04/admin.sock
  echo "after chmod 0600 admin.sock $(req)"
  sudo chown root:proxy-clients /run/odq3a04/admin.sock; sudo chmod 0660 /run/odq3a04/admin.sock
  echo "after restore admin.sock 0660 root:proxy-clients $(req)"
  sudo chmod 0700 /run/odq3a04
  echo "after chmod 0700 /run/odq3a04 $(req)"
  sudo chown root:root /run/odq3a04; sudo chmod 0711 /run/odq3a04
  echo "after restore /run/odq3a04 0711 root:root $(req)"
  echo "--- proxy log tail after drift ---"; sudo tail -12 /var/log/odq3a04/proxy-svc/proxy-svc.log
  echo "--- expected conclusion ---"
  echo "socket chmod 0600 makes the authorized proxy fail closed (502 backend_unavailable) and restore recovers 200. chmod 0700 on the parent directory also blocks audit/owner socket paths; the proxy fails closed at the pre-audit check (503 audit_unavailable) and enters auditDegraded state, requiring lab restart before the next gate."
  rm -f /tmp/g1drift.body
} > "$E/g1_runtime_permission_drift.txt"

chown -R user:user "$E"
ls -l "$E"
echo '--- G1 isolation excerpt ---'; grep -E 'pids:|admin_socket_inode=|admin_socket_inode_matches|drwx|srw|uid=' "$E/g1_isolation.txt" | head -30
echo '--- G1 access ---'; cat "$E/g1_socket_access.txt" | sed -n '1,12p'