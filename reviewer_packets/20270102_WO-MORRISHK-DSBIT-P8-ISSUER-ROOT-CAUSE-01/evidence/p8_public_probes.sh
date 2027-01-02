#!/usr/bin/env bash
# P8 §3.1/3.4/3.5 只读公开探测：候选 Realm 存在性 + Discovery + JWKS 结构摘要
# 仅公开 GET；不读取凭据；JWKS 仅保存结构摘要，不保存/输出密钥材料
set -u
cd /e/workspace/.scratch/product-read-local-integration-evidence
echo "P8_PROBES_TS=$(date -Iseconds)"
probe() {
  local url="$1" tag="$2"
  local meta code redir bytes
  meta=$(curl -sS -o p8_tmp.body -w "%{http_code}|%{redirect_url}" --max-time 10 -H "Accept: application/json" "$url" 2>&1) || true
  code="${meta%%|*}"; redir="${meta#*|}"
  bytes=$(wc -c < p8_tmp.body 2>/dev/null 2>&1 || echo 0)
  echo "GET $url"
  echo "  HTTP=$code  redirect=${redir:-none}  bytes=$bytes"
  if [ "$code" = "200" ]; then
    case "$tag" in
      *jwks*)
        python - "$tag" <<'PY'
import json,sys
d=json.load(open('p8_tmp.body'))
keys=d.get('keys',[])
out={"note":"仅结构摘要；密钥材料未保存","key_count":len(keys),
     "keys":[{"kty":k.get("kty"),"use":k.get("use"),"alg":k.get("alg"),"kid_present":bool(k.get("kid"))} for k in keys]}
json.dump(out,open(sys.argv[1],'w'),ensure_ascii=False,indent=1)
print("  -> saved structure summary:",sys.argv[1])
PY
        rm -f p8_tmp.body ;;
      *) mv p8_tmp.body "$tag"; echo "  -> saved raw body: $tag" ;;
    esac
  else
    echo -n "  body_head: "; head -c 160 p8_tmp.body | tr -d '\n'; echo
    rm -f p8_tmp.body
  fi
}
probe "http://127.0.0.1:8081/realms/master/.well-known/openid-configuration" p8_raw_disc_master.json
probe "http://127.0.0.1:8081/realms/dsbit-business-api/.well-known/openid-configuration" p8_raw_disc_base.json
probe "http://127.0.0.1:8081/realms/dsbit-business-api-local/.well-known/openid-configuration" p8_raw_disc_local.json
probe "http://127.0.0.1:8081/realms/master" p8_raw_info_master.json
probe "http://127.0.0.1:8081/realms/dsbit-business-api" p8_raw_info_base.json
probe "http://127.0.0.1:8081/realms/dsbit-business-api-local" p8_raw_info_local.json
probe "http://127.0.0.1:8081/realms/dsbit-business-api-local/protocol/openid-connect/certs" p8_raw_jwks_local.summary.json
probe "http://127.0.0.1:8081/realms/dsbit-business-api/protocol/openid-connect/certs" p8_raw_jwks_base.summary.json
echo "===== issuer 逐字符比对 ====="
python -I - <<'PY'
import json, os
frozen='http://127.0.0.1:8081/realms/dsbit-business-api'
expected_local='http://127.0.0.1:8081/realms/dsbit-business-api-local'
if os.path.exists('p8_raw_disc_local.json'):
    d=json.load(open('p8_raw_disc_local.json',encoding='utf-8'))
    iss=d.get('issuer')
    print('ISSUER_ACTUAL =',repr(iss))
    print('ISSUER==EXPECTED(-local):',iss==expected_local)
    print('ISSUER==FROZEN_BASELINE  :',iss==frozen)
    print('JWKS_URI =',d.get('jwks_uri'))
else:
    print('p8_raw_disc_local.json MISSING')
print('P8_RAW_FILES:',sorted(f for f in os.listdir('.') if f.startswith('p8_raw')))
PY
echo "P8_PROBES_DONE"
