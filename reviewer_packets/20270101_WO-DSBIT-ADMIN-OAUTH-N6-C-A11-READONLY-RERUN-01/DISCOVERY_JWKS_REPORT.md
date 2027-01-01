# Discovery / JWKS Report

## 1. 检查结果

| 项目 | 结果 |
| --- | --- |
| 状态 | `PASS` |
| Discovery URL | `http://127.0.0.1:8081/realms/dsbit-business-api-local/.well-known/openid-configuration` |
| Discovery HTTP 状态 | `200` |
| 检查时间 | `2027-01-01 21:47:24` |
| Issuer | `http://127.0.0.1:8081/realms/dsbit-business-api-local` |
| Authorization Endpoint | `http://127.0.0.1:8081/realms/dsbit-business-api-local/protocol/openid-connect/auth` |
| Token Endpoint（业务 Realm） | `http://127.0.0.1:8081/realms/dsbit-business-api-local/protocol/openid-connect/token` |
| JWKS URI | `http://127.0.0.1:8081/realms/dsbit-business-api-local/protocol/openid-connect/certs` |
| JWKS HTTP 状态 | `200` |
| JWKS 检查时间 | `2027-01-01 21:47:25` |
| JWKS Key 数量 | `2` |
| JWKS `kid` | `5OYXTVEuD0XARybn9dAdJ3KQXFAOPbOTBoH_58d2Gzo`；`ugfRq2XK558_iMC6vAoVOymjtjQrWuHcaYQTXo1gmzQ` |
| JWKS `kty` | `RSA` |
| JWKS `alg` | `RS256`、`RSA-OAEP` |

## 2. 说明

- 两次公开 GET 均未携带凭据，未跟随重定向。
- 未访问其他 Realm、外部 Issuer 或生产端点。
- 本报告不包含任何 Token、密码、Cookie、TOTP 或 Secret；JWKS 仅记录公钥元数据摘要，不记录密钥材料。
- Discovery/JWKS 正常仅证明本地 Keycloak 服务与目标 Realm 公开端点可用，不代表 A-11 Admin REST 配置核验通过。
