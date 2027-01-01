# A-11 HTTP Request Audit

## 1. Summary

- 生成时间：2027-01-01T22:03:19+08:00
- 授权依据：A-11 REV3 / OWNER_AUTHORIZED；A-11 补执行 RERUN-02（复用已运行本地 Keycloak，用户名 admin）
- 身份分支：`MASTER_BACKUP` / `HIGH_PRIVILEGE_CREDENTIAL_USE`
- 公开 Discovery/JWKS GET：2 次（复用运行中 Keycloak 后的环境确认，均 HTTP 200）
- Token Endpoint POST 次数：1（授权上限 1；HTTP 200）
- Admin REST GET 次数：46（R1=23，R2=23）
- 重定向：0；重试：0；非白名单请求：0
- 本审计仅记录方法、URL、目标对象、响应状态、字节数和耗时；不记录 Authorization、密码、Token、Cookie 或响应正文。

## 1.1 Preflight 公开 GET（环境确认，不计入 Admin REST 白名单请求）

| 序号 | 阶段 | Method | URL | 目标 | 状态 | 字节 | 耗时ms |
| --- | --- | --- | --- | --- | --- | --- | --- |
| P1 | PREFLIGHT_PUBLIC | GET | `http://127.0.0.1:8081/realms/dsbit-business-api-local/.well-known/openid-configuration` | 本地 Keycloak Discovery 确认 | 200 | 7062 | N/A |
| P2 | PREFLIGHT_PUBLIC | GET | `http://127.0.0.1:8081/realms/dsbit-business-api-local/protocol/openid-connect/certs` | 本地 Keycloak JWKS 确认 | 200 | 3013 | N/A |

## 2. A-11 请求明细（按发送顺序）

| 序号 | 阶段 | Method | URL | 目标 | 状态 | 字节 | 耗时ms |
| --- | --- | --- | --- | --- | --- | --- | --- |
| 1 | AUTH | POST | `http://127.0.0.1:8081/realms/master/protocol/openid-connect/token` | master admin token (admin-cli password grant) | 200 | 1720 | 720 |
| 2 | R1 | GET | `http://127.0.0.1:8081/admin/realms/dsbit-business-api-local` | realm | 200 | 4666 | 419 |
| 3 | R1 | GET | `http://127.0.0.1:8081/admin/realms/dsbit-business-api-local/clients?clientId=dsbit-admin-login` | client lookup dsbit-admin-login | 200 | 1377 | 100 |
| 4 | R1 | GET | `http://127.0.0.1:8081/admin/realms/dsbit-business-api-local/clients/47871549-3b6b-4b4c-b00f-2544bda7ac5e/default-client-scopes` | client dsbit-admin-login default scopes | 200 | 665 | 23 |
| 5 | R1 | GET | `http://127.0.0.1:8081/admin/realms/dsbit-business-api-local/clients/47871549-3b6b-4b4c-b00f-2544bda7ac5e/optional-client-scopes` | client dsbit-admin-login optional scopes | 200 | 1013 | 14 |
| 6 | R1 | GET | `http://127.0.0.1:8081/admin/realms/dsbit-business-api-local/clients/47871549-3b6b-4b4c-b00f-2544bda7ac5e/scope-mappings` | client dsbit-admin-login scope mappings | 200 | 2 | 29 |
| 7 | R1 | GET | `http://127.0.0.1:8081/admin/realms/dsbit-business-api-local/clients/47871549-3b6b-4b4c-b00f-2544bda7ac5e/roles` | client dsbit-admin-login roles | 200 | 2 | 27 |
| 8 | R1 | GET | `http://127.0.0.1:8081/admin/realms/dsbit-business-api-local/clients/47871549-3b6b-4b4c-b00f-2544bda7ac5e/protocol-mappers/models` | client dsbit-admin-login protocol mappers | 200 | 2 | 15 |
| 9 | R1 | GET | `http://127.0.0.1:8081/admin/realms/dsbit-business-api-local/client-scopes/fbab3821-c509-4aa9-a523-ab6fa732fecb/scope-mappings` | client-scope acr scope mappings | 200 | 2 | 28 |
| 10 | R1 | GET | `http://127.0.0.1:8081/admin/realms/dsbit-business-api-local/client-scopes/fbab3821-c509-4aa9-a523-ab6fa732fecb/protocol-mappers/models` | client-scope acr protocol mappers | 200 | 285 | 36 |
| 11 | R1 | GET | `http://127.0.0.1:8081/admin/realms/dsbit-business-api-local/client-scopes/3d248da6-e972-4b40-aefa-9c046329a20f/scope-mappings` | client-scope profile scope mappings | 200 | 2 | 14 |
| 12 | R1 | GET | `http://127.0.0.1:8081/admin/realms/dsbit-business-api-local/client-scopes/3d248da6-e972-4b40-aefa-9c046329a20f/protocol-mappers/models` | client-scope profile protocol mappers | 200 | 5150 | 24 |
| 13 | R1 | GET | `http://127.0.0.1:8081/admin/realms/dsbit-business-api-local/client-scopes/34b3399a-b92b-4e25-9d9d-701bf302e34f/scope-mappings` | client-scope dsbit-admin-login-identity scope mappings | 200 | 2 | 14 |
| 14 | R1 | GET | `http://127.0.0.1:8081/admin/realms/dsbit-business-api-local/client-scopes/34b3399a-b92b-4e25-9d9d-701bf302e34f/protocol-mappers/models` | client-scope dsbit-admin-login-identity protocol mappers | 200 | 458 | 17 |
| 15 | R1 | GET | `http://127.0.0.1:8081/admin/realms/dsbit-business-api-local/client-scopes/b65c0878-95b9-40fa-9305-2d2eda870378/scope-mappings` | client-scope address scope mappings | 200 | 2 | 26 |
| 16 | R1 | GET | `http://127.0.0.1:8081/admin/realms/dsbit-business-api-local/client-scopes/b65c0878-95b9-40fa-9305-2d2eda870378/protocol-mappers/models` | client-scope address protocol mappers | 200 | 503 | 21 |
| 17 | R1 | GET | `http://127.0.0.1:8081/admin/realms/dsbit-business-api-local/client-scopes/eebf8123-d523-40b3-8673-f33c55eff088/scope-mappings` | client-scope phone scope mappings | 200 | 2 | 19 |
| 18 | R1 | GET | `http://127.0.0.1:8081/admin/realms/dsbit-business-api-local/client-scopes/eebf8123-d523-40b3-8673-f33c55eff088/protocol-mappers/models` | client-scope phone protocol mappers | 200 | 796 | 20 |
| 19 | R1 | GET | `http://127.0.0.1:8081/admin/realms/dsbit-business-api-local/client-scopes/6d730d9c-cd92-48f4-ad59-56380d00df45/scope-mappings` | client-scope offline_access scope mappings | 200 | 218 | 23 |
| 20 | R1 | GET | `http://127.0.0.1:8081/admin/realms/dsbit-business-api-local/client-scopes/6d730d9c-cd92-48f4-ad59-56380d00df45/protocol-mappers/models` | client-scope offline_access protocol mappers | 200 | 2 | 17 |
| 21 | R1 | GET | `http://127.0.0.1:8081/admin/realms/dsbit-business-api-local/client-scopes/2cdef2a0-5fc6-4f59-8554-36fff8c6b12c/scope-mappings` | client-scope organization scope mappings | 200 | 2 | 14 |
| 22 | R1 | GET | `http://127.0.0.1:8081/admin/realms/dsbit-business-api-local/client-scopes/2cdef2a0-5fc6-4f59-8554-36fff8c6b12c/protocol-mappers/models` | client-scope organization protocol mappers | 200 | 349 | 17 |
| 23 | R1 | GET | `http://127.0.0.1:8081/admin/realms/dsbit-business-api-local/client-scopes/6a6fd763-b752-484e-97dd-3af8187ddd59/scope-mappings` | client-scope microprofile-jwt scope mappings | 200 | 2 | 15 |
| 24 | R1 | GET | `http://127.0.0.1:8081/admin/realms/dsbit-business-api-local/client-scopes/6a6fd763-b752-484e-97dd-3af8187ddd59/protocol-mappers/models` | client-scope microprofile-jwt protocol mappers | 200 | 750 | 16 |
| 25 | R2 | GET | `http://127.0.0.1:8081/admin/realms/dsbit-business-api-local` | realm | 200 | 4666 | 14 |
| 26 | R2 | GET | `http://127.0.0.1:8081/admin/realms/dsbit-business-api-local/clients?clientId=dsbit-admin-login` | client lookup dsbit-admin-login | 200 | 1377 | 15 |
| 27 | R2 | GET | `http://127.0.0.1:8081/admin/realms/dsbit-business-api-local/clients/47871549-3b6b-4b4c-b00f-2544bda7ac5e/default-client-scopes` | client dsbit-admin-login default scopes | 200 | 665 | 15 |
| 28 | R2 | GET | `http://127.0.0.1:8081/admin/realms/dsbit-business-api-local/clients/47871549-3b6b-4b4c-b00f-2544bda7ac5e/optional-client-scopes` | client dsbit-admin-login optional scopes | 200 | 1013 | 16 |
| 29 | R2 | GET | `http://127.0.0.1:8081/admin/realms/dsbit-business-api-local/clients/47871549-3b6b-4b4c-b00f-2544bda7ac5e/scope-mappings` | client dsbit-admin-login scope mappings | 200 | 2 | 20 |
| 30 | R2 | GET | `http://127.0.0.1:8081/admin/realms/dsbit-business-api-local/clients/47871549-3b6b-4b4c-b00f-2544bda7ac5e/roles` | client dsbit-admin-login roles | 200 | 2 | 17 |
| 31 | R2 | GET | `http://127.0.0.1:8081/admin/realms/dsbit-business-api-local/clients/47871549-3b6b-4b4c-b00f-2544bda7ac5e/protocol-mappers/models` | client dsbit-admin-login protocol mappers | 200 | 2 | 10 |
| 32 | R2 | GET | `http://127.0.0.1:8081/admin/realms/dsbit-business-api-local/client-scopes/fbab3821-c509-4aa9-a523-ab6fa732fecb/scope-mappings` | client-scope acr scope mappings | 200 | 2 | 15 |
| 33 | R2 | GET | `http://127.0.0.1:8081/admin/realms/dsbit-business-api-local/client-scopes/fbab3821-c509-4aa9-a523-ab6fa732fecb/protocol-mappers/models` | client-scope acr protocol mappers | 200 | 285 | 11 |
| 34 | R2 | GET | `http://127.0.0.1:8081/admin/realms/dsbit-business-api-local/client-scopes/3d248da6-e972-4b40-aefa-9c046329a20f/scope-mappings` | client-scope profile scope mappings | 200 | 2 | 15 |
| 35 | R2 | GET | `http://127.0.0.1:8081/admin/realms/dsbit-business-api-local/client-scopes/3d248da6-e972-4b40-aefa-9c046329a20f/protocol-mappers/models` | client-scope profile protocol mappers | 200 | 5150 | 13 |
| 36 | R2 | GET | `http://127.0.0.1:8081/admin/realms/dsbit-business-api-local/client-scopes/34b3399a-b92b-4e25-9d9d-701bf302e34f/scope-mappings` | client-scope dsbit-admin-login-identity scope mappings | 200 | 2 | 14 |
| 37 | R2 | GET | `http://127.0.0.1:8081/admin/realms/dsbit-business-api-local/client-scopes/34b3399a-b92b-4e25-9d9d-701bf302e34f/protocol-mappers/models` | client-scope dsbit-admin-login-identity protocol mappers | 200 | 458 | 13 |
| 38 | R2 | GET | `http://127.0.0.1:8081/admin/realms/dsbit-business-api-local/client-scopes/b65c0878-95b9-40fa-9305-2d2eda870378/scope-mappings` | client-scope address scope mappings | 200 | 2 | 14 |
| 39 | R2 | GET | `http://127.0.0.1:8081/admin/realms/dsbit-business-api-local/client-scopes/b65c0878-95b9-40fa-9305-2d2eda870378/protocol-mappers/models` | client-scope address protocol mappers | 200 | 503 | 12 |
| 40 | R2 | GET | `http://127.0.0.1:8081/admin/realms/dsbit-business-api-local/client-scopes/eebf8123-d523-40b3-8673-f33c55eff088/scope-mappings` | client-scope phone scope mappings | 200 | 2 | 13 |
| 41 | R2 | GET | `http://127.0.0.1:8081/admin/realms/dsbit-business-api-local/client-scopes/eebf8123-d523-40b3-8673-f33c55eff088/protocol-mappers/models` | client-scope phone protocol mappers | 200 | 796 | 12 |
| 42 | R2 | GET | `http://127.0.0.1:8081/admin/realms/dsbit-business-api-local/client-scopes/6d730d9c-cd92-48f4-ad59-56380d00df45/scope-mappings` | client-scope offline_access scope mappings | 200 | 218 | 15 |
| 43 | R2 | GET | `http://127.0.0.1:8081/admin/realms/dsbit-business-api-local/client-scopes/6d730d9c-cd92-48f4-ad59-56380d00df45/protocol-mappers/models` | client-scope offline_access protocol mappers | 200 | 2 | 13 |
| 44 | R2 | GET | `http://127.0.0.1:8081/admin/realms/dsbit-business-api-local/client-scopes/2cdef2a0-5fc6-4f59-8554-36fff8c6b12c/scope-mappings` | client-scope organization scope mappings | 200 | 2 | 14 |
| 45 | R2 | GET | `http://127.0.0.1:8081/admin/realms/dsbit-business-api-local/client-scopes/2cdef2a0-5fc6-4f59-8554-36fff8c6b12c/protocol-mappers/models` | client-scope organization protocol mappers | 200 | 349 | 11 |
| 46 | R2 | GET | `http://127.0.0.1:8081/admin/realms/dsbit-business-api-local/client-scopes/6a6fd763-b752-484e-97dd-3af8187ddd59/scope-mappings` | client-scope microprofile-jwt scope mappings | 200 | 2 | 29 |
| 47 | R2 | GET | `http://127.0.0.1:8081/admin/realms/dsbit-business-api-local/client-scopes/6a6fd763-b752-484e-97dd-3af8187ddd59/protocol-mappers/models` | client-scope microprofile-jwt protocol mappers | 200 | 750 | 12 |

## 3. 白名单校验声明

- 每个请求发送前均校验 HTTP Method、Host=127.0.0.1:8081、Realm、REST Path、Request Target。
- 未跟随任何重定向；未自动重试；未发送 Token POST 之外的任何 POST/PUT/PATCH/DELETE。
- 凭据文件仅在执行进程内存中读取，未输出或落盘密码、Access Token、Refresh Token、Cookie 或 TOTP。
