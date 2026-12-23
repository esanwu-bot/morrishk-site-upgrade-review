#!/bin/bash
set -euo pipefail
LAB=/home/user/Doubao/chats/38461371714362370/od_q3a_04_lab
BIN="$LAB/bin"
CONFIG="$LAB/config"
CERT="$LAB/certs"
PIDDIR=/run/odq3a04-pids

ensure_group() { getent group "$1" >/dev/null || groupadd --system "$1"; }
ensure_user() {
  local name=$1 group=$2
  id "$name" >/dev/null 2>&1 || useradd --system --no-create-home --home-dir /nonexistent --shell /usr/sbin/nologin -g "$group" "$name"
}

# Service identities: public and admin Hydra have distinct uids; only proxy-svc is in proxy-clients.
for g in hydra-admin hydra-public hydra-config hydra-db proxy-svc proxy-clients audit-sink owner-alert-svc probe-unpriv; do ensure_group "$g"; done
ensure_user hydra-admin hydra-admin
ensure_user hydra-public hydra-public
ensure_user proxy-svc proxy-svc
ensure_user audit-sink audit-sink
ensure_user owner-alert-svc owner-alert-svc
ensure_user probe-unpriv probe-unpriv
usermod -aG hydra-config,hydra-db hydra-admin
usermod -aG hydra-config,hydra-db hydra-public
usermod -aG proxy-clients proxy-svc
# Ensure retired shared identity cannot access new runtime assets if it exists.
if id hydra-svc >/dev/null 2>&1; then usermod -G hydra-svc hydra-svc || true; fi

# Stop any prior instances tracked by pid files.
if [ -d "$PIDDIR" ]; then
  for f in "$PIDDIR"/*.pid; do
    [ -e "$f" ] || continue
    p=$(cat "$f" 2>/dev/null || true)
    if [ -n "${p:-}" ] && kill -0 "$p" 2>/dev/null; then kill "$p" 2>/dev/null || true; fi
  done
  sleep 0.3
fi
mkdir -p "$PIDDIR"; chmod 0700 "$PIDDIR"

# Private state/log directories outside the user-owned lab tree.
install -d -o root -g root -m 0711 /var/lib/odq3a04
install -d -o proxy-svc -g proxy-svc -m 0700 /var/lib/odq3a04/proxy-tmp
install -d -o root -g hydra-db -m 2770 /var/lib/odq3a04/hydra
install -d -o audit-sink -g audit-sink -m 0700 /var/lib/odq3a04/audit
install -d -o owner-alert-svc -g owner-alert-svc -m 0700 /var/lib/odq3a04/owner
install -d -o root -g root -m 0711 /var/log/odq3a04
for pair in "hydra-admin:hydra-admin" "hydra-public:hydra-public" "proxy-svc:proxy-svc" "audit-sink:audit-sink" "owner-alert-svc:owner-alert-svc"; do
  u=${pair%%:*}; g=${pair##*:}
  install -d -o "$u" -g "$g" -m 0700 "/var/log/odq3a04/$u"
  touch "/var/log/odq3a04/$u/$u.log"
  chown "$u:$g" "/var/log/odq3a04/$u/$u.log"
  chmod 0640 "/var/log/odq3a04/$u/$u.log"
done

# Seed isolated Hydra SQLite database once.
if [ ! -f /var/lib/odq3a04/hydra/hydra.sqlite ]; then
  cp "$LAB/data/db/hydra.sqlite" /var/lib/odq3a04/hydra/hydra.sqlite
  chown root:hydra-db /var/lib/odq3a04/hydra/hydra.sqlite
  chmod 0660 /var/lib/odq3a04/hydra/hydra.sqlite
fi

# Root-owned deployed configuration; source files in the lab are never read by services.
install -d -o root -g root -m 0711 /etc/odq3a04
install -d -o root -g proxy-svc -m 0750 /etc/odq3a04/proxy
install -d -o root -g hydra-config -m 0750 /etc/odq3a04/hydra
install -o root -g proxy-svc -m 0440 "$CERT/server.crt" /etc/odq3a04/proxy/server.crt
install -o root -g proxy-svc -m 0440 "$CERT/server.key" /etc/odq3a04/proxy/server.key
install -o root -g proxy-svc -m 0440 "$CERT/ca.crt" /etc/odq3a04/proxy/client-ca.pem
install -o root -g proxy-svc -m 0440 "$CERT/client-crl.pem" /etc/odq3a04/proxy/client-crl.pem
install -o root -g proxy-svc -m 0440 "$CONFIG/rbac-policy.json" /etc/odq3a04/proxy/rbac-policy.json
install -o root -g hydra-config -m 0640 "$CONFIG/hydra.yaml" /etc/odq3a04/hydra/hydra.yaml

# Fresh runtime directory. Hydra admin starts with write access; after bind, root hands socket to root:proxy-clients.
rm -rf /run/odq3a04
install -d -o hydra-admin -g hydra-admin -m 0750 /run/odq3a04
install -d -o audit-sink -g proxy-clients -m 0710 /run/odq3a04/audit
install -d -o owner-alert-svc -g proxy-clients -m 0710 /run/odq3a04/owner

launch() {
  local user=$1 log=$2; shift 2
  local uid gid
  uid=$(id -u "$user"); gid=$(id -g "$user")
  setpriv --reuid="$uid" --regid="$gid" --init-groups --reset-env env HOME=/nonexistent PATH=/usr/bin:/bin "$@" >>"$log" 2>&1 &
  echo $! > "$PIDDIR/$user.pid"
}
wait_file() {
  local p=$1 i
  for i in $(seq 1 100); do [ -S "$p" ] && return 0; sleep 0.1; done
  return 1
}

# 1. Admin Hydra creates admin.sock as hydra-admin.
launch hydra-admin "/var/log/odq3a04/hydra-admin/hydra-admin.log" "$BIN/hydra" serve admin --dev --config /etc/odq3a04/hydra/hydra.yaml
wait_file /run/odq3a04/admin.sock
chown root:proxy-clients /run/odq3a04/admin.sock
chmod 0660 /run/odq3a04/admin.sock
# Hand off traversal-only parent + socket: hydra-admin/public service uids no longer have connect permission.
chown root:root /run/odq3a04
chmod 0711 /run/odq3a04

# 2. Independent audit sink.
launch audit-sink "/var/log/odq3a04/audit-sink/audit-sink.log" "$BIN/od-sinks" audit-sink --socket /run/odq3a04/audit/audit.sock --data-dir /var/lib/odq3a04/audit --allowed-uid "$(id -u proxy-svc)"
wait_file /run/odq3a04/audit/audit.sock
chown root:proxy-clients /run/odq3a04/audit/audit.sock
chmod 0660 /run/odq3a04/audit/audit.sock

# 3. Independent Owner alert sink.
launch owner-alert-svc "/var/log/odq3a04/owner-alert-svc/owner-alert-svc.log" "$BIN/od-sinks" owner-alert-sink --socket /run/odq3a04/owner/owner-alerts.sock --data-dir /var/lib/odq3a04/owner --allowed-uid "$(id -u proxy-svc)"
wait_file /run/odq3a04/owner/owner-alerts.sock
chown root:proxy-clients /run/odq3a04/owner/owner-alerts.sock
chmod 0660 /run/odq3a04/owner/owner-alerts.sock

# 4. mTLS proxy as proxy-svc (only member of proxy-clients).
uid=$(id -u proxy-svc); gid=$(id -g proxy-svc)
setpriv --reuid="$uid" --regid="$gid" --init-groups --reset-env env HOME=/nonexistent PATH=/usr/bin:/bin GOTRACEBACK=none TMPDIR=/var/lib/odq3a04/proxy-tmp /bin/sh -c 'ulimit -c 0; exec "$0" "$@"' "$BIN/od-mtls-proxy" \
  --listen 127.0.0.1:8443 \
  --admin-socket /run/odq3a04/admin.sock \
  --tls-cert /etc/odq3a04/proxy/server.crt \
  --tls-key /etc/odq3a04/proxy/server.key \
  --client-ca /etc/odq3a04/proxy/client-ca.pem \
  --client-crl /etc/odq3a04/proxy/client-crl.pem \
  --policy-file /etc/odq3a04/proxy/rbac-policy.json \
  --audit-socket /run/odq3a04/audit/audit.sock \
  --alert-socket /run/odq3a04/owner/owner-alerts.sock \
  --audit-timeout 2s \
  >>/var/log/odq3a04/proxy-svc/proxy-svc.log 2>&1 &
echo $! > "$PIDDIR/proxy-svc.pid"

# 5. Public Hydra as separate hydra-public uid.
launch hydra-public "/var/log/odq3a04/hydra-public/hydra-public.log" "$BIN/hydra" serve public --dev --config /etc/odq3a04/hydra/hydra.yaml

# Wait for listeners.
for i in $(seq 1 100); do
  if ss -ltn 2>/dev/null | grep -q '127.0.0.1:8443' && ss -ltn 2>/dev/null | grep -q '127.0.0.1:4444'; then break; fi
  sleep 0.1
done
sleep 0.5
echo "started:"
for f in "$PIDDIR"/*.pid; do echo "  $(basename "$f" .pid)=$(cat "$f")"; done
ls -ld /run/odq3a04 /run/odq3a04/audit /run/odq3a04/owner
ls -l /run/odq3a04/admin.sock /run/odq3a04/audit/audit.sock /run/odq3a04/owner/owner-alerts.sock