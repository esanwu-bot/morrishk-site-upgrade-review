# Discovery / JWKS Report

## 1. 检查结果

| 项目 | 结果 |
| --- | --- |
| 状态 | `PASS` |
| Discovery URL | `http://127.0.0.1:8081/realms/dsbit-business-api-local/.well-known/openid-configuration` |
| Discovery HTTP 状态 | `200` |
| Discovery 响应大小 | `7062` 字节 |
| Issuer | `http://127.0.0.1:8081/realms/dsbit-business-api-local` |
| Authorization Endpoint | `http://127.0.0.1:8081/realms/dsbit-business-api-local/protocol/openid-connect/auth` |
| JWKS URI | `http://127.0.0.1:8081/realms/dsbit-business-api-local/protocol/openid-connect/certs` |
| JWKS HTTP 状态 | `200` |
| JWKS 响应大小 | `3013` 字节 |
| JWKS Key 数量 | `2` |
| JWKS `kid` | `5OYXTVEuD0XARybn9dAdJ3KQXFAOPbOTBoH_58d2Gzo`；`ugfRq2XK558_iMC6vAoVOymjtjQrWuHcaYQTXo1gmzQ` |
| JWKS `kty` | `RSA` |
| JWKS `alg` | `RS256`、`RSA-OAEP` |

## 2. 说明

- 两次公开 GET 均未携带凭据，未跟随重定向。
- 目标为本地 Keycloak `127.0.0.1:8081`，未访问其他 Realm、外部 Issuer 或生产端点。
- 本报告不包含 Token、密码、Cookie、TOTP 或 Secret；仅记录 JWKS 公钥元数据摘要。
- Discovery/JWKS 正常仅表示本地 Keycloak 与目标 Realm 公开端点可用，不代表 A-11 配置核验通过。
