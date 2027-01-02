# P8 Issuer 基线冲突说明与证据修正（REV2）

> 性质：对 Owner 独立技术复核裁定的响应与证据修正；不改变既有测试原始结果，不修改代码/契约/Keycloak/Secret/数据库/Schema。

## 1. 裁定接受与状态更正

- 接受 Owner 独立技术复核裁定：**P8 技术复核 `BLOCKED`**。
- 撤回 P8 执行报告原先建议的 `PASS_WITH_DISCLOSURE`；P8 状态更正为 **`BLOCKED / OWNER_ACCEPTANCE_PENDING`**，不得作为 Owner 已验收通过。
- 阻断原因：P8 实时验证使用的 Keycloak Realm/Issuer 为 `http://127.0.0.1:8081/realms/dsbit-business-api-local`，与 Owner 冻结的本地 Issuer 基线 `http://127.0.0.1:8081/realms/dsbit-business-api` **不一致**。
- 保留原始结果：12/12 HTTP、252 项 DB-free 测试、6 项 PHP 测试的原始执行结果保留，不推翻测试事实；但 12 项实时结果重新定性为**针对未获批准 Realm 配置的验证**，不得作为批准基线的集成通过证据。

## 2. 事实核对

| 项 | 值 | 来源 |
|---|---|---|
| Owner 冻结本地 Issuer 基线 | `http://127.0.0.1:8081/realms/dsbit-business-api` | Owner 独立复核（2027-01-02） |
| P8 实时 OIDC Discovery 返回 issuer | `http://127.0.0.1:8081/realms/dsbit-business-api-local` | `P8_LIVE_HTTP_RESULTS_REDACTED.json` |
| Discovery HTTP 状态 | 200 | 同上 |
| Discovery Issuer 与 Owner 基线匹配 | **FAIL** | 逐字符不一致 |
| 获准 Issuer 的 JWKS 一致性 | **`NOT_VERIFIED`** | 未在获准 Realm 上验证 |
| 获准 Issuer Discovery 只读探测 | **HTTP 404**，`{"error":"Realm does not exist"}` | `P8_APPROVED_ISSUER_PROBE.txt`（2027-01-02T15:30:27+08:00，仅查询 Owner 指定 Issuer，未枚举其他 Realm，无 Secret） |

## 3. 错误 Realm 配置的来源说明

1. **P3 本地集成前已存在**：`P3 PREFLIGHT_REPORT.md` L15-L16 记录本地 Keycloak `127.0.0.1:8081`（PID `28728`）的 Realm 为 `dsbit-business-api-local`、Issuer 为 `http://127.0.0.1:8081/realms/dsbit-business-api-local`；P3 `ENVIRONMENT_BASELINE.md` L20/L42 记录 `MORRISHK_DSBIT_TOKEN_ENDPOINT` 与 Issuer 均使用 `-local`；P3 `PREFLIGHT_REPORT.md` L46 明确“Keycloak Client、Scope、Mapper、Realm 未修改；使用既有已交付 Secret 文件”。
2. **P4 继承**：`P4_ENVIRONMENT_BASELINE.md` L14/L34 继续记录 `-local` Realm/Issuer；P4 实时 E2E 使用该既有本地 Realm。
3. **P8 继承**：P8 复用既有运行中的 Keycloak（PID `28728`）、Ds Bit API（PID `78144`）、Morrishk BFF（PID `101644`）及其既有环境变量配置，未创建、切换或修改 Realm；实时验证因此继续命中 `-local`。
4. **结论**：`-local` 是 P3 时既有本地 Keycloak 环境的 Realm 名称，被 P3/P4 执行基线沿用，P8 直接继承；**不是 P8 新建或切换的 Realm**。但它与 Owner 冻结的 Issuer 基线 `.../realms/dsbit-business-api` 不符，且当前本地 Keycloak 中获准 Realm 不存在（Discovery 404）。

## 4. 为什么 P8 报告将其记作“P4 基线”并误判一致

- P8 `P8_CONFIG_AND_CALL_CHAIN_REVIEW.md` 将实时 Discovery 结果与 `P4_ENVIRONMENT_BASELINE.md` 中记录的 `-local` 进行比对，因两者一致而判定“与 P4 基线一致 → PASS”。
- 该判断混淆了“**执行期环境基线记录**”与“**Owner 冻结的批准基线**”：P4 基线文件只是记录 P4 当时运行环境，不等于 Owner 批准的 Issuer 基线；P8 未按 Owner 基线 `http://127.0.0.1:8081/realms/dsbit-business-api` 做逐字符校验。
- 同时，P8 以 BFF 200 和 Ds Bit 接受 Token 间接推断链路有效，但按复核要求，成功调用不能替代 Issuer 基线检查。
- **纠正**：撤回 `P8_CONFIG_AND_CALL_CHAIN_REVIEW.md` 中“配置一致 PASS”的表述；`dsbit-business-api-local` 不再作为获准基线或 PASS 依据保留。

## 5. 历史记录冲突（供 Owner 核对，不用于抗辩）

审核仓 P6/P7 分支中包含 packet `20270102_WO-DSBIT-PRODUCT-READ-JWT-CLAIMS-REVIEW-01`（commit `9035f75`），其中：

- `JWT_CLAIMS_REVIEW_REPORT.md` L43/L184 写明“本地实际 Issuer 为 `http://127.0.0.1:8081/realms/dsbit-business-api-local`”，并称“属于 Owner 已接受的 B-5 偏差”；
- `KEYCLOAK_MINIMUM_PERMISSION_RECOMMENDATION.md` L151 同样称“本地 Issuer 偏差已由 Owner B-5 接受”。

该历史文档与 Owner 本次明确裁定（冻结基线为 `.../realms/dsbit-business-api`，`-local` 不属于获准备用 Realm）冲突。执行方**不**引用该历史文档来主张 `-local` 有效；仅如实列出，供 Owner 核对并消除历史记录矛盾。当前以 Owner 本次裁定为准：P8 `BLOCKED`。

## 6. 对 P8 各证据的影响重分类

| 证据 | 处理 | 说明 |
|---|---|---|
| 12 项实时 HTTP 结果（`P8_LIVE_HTTP_RESULTS_REDACTED.json`） | **保留原始结果；重新定性为非批准配置验证** | 不作为批准基线集成通过证据；其中 Keycloak Discovery issuer 与 Owner 基线比对为 FAIL |
| Keycloak Discovery HTTP 200 | 可确认 | 仅证明本地 Keycloak 可达；Issuer 匹配 FAIL |
| JWKS 与获准 Issuer 一致性 | `NOT_VERIFIED` | 获准 Realm 不存在（404） |
| Ds Bit DB-free 252 passed | **保留有效** | 使用 synthetic verifier，不依赖实时 Realm；不能替代 Issuer 基线检查 |
| Morrishk PHP 6 tests / 22 assertions | **保留有效** | 本地桩/无网络，不依赖实时 Realm |
| DB 前后快照一致 | 保留有效 | 证明 live 请求未写库 |
| 服务 PID/端口快照 | 保留有效 | 三服务未停止/重启 |
| 凭据隔离与泄漏扫描 | 保留为未批准配置下的运行时观察 | 不作为批准基线验收通过证据 |
| P8 配置/调用链“一致 PASS”结论 | **撤回** | 修正为 Issuer 基线 FAIL |

## 7. 后续处理建议（均未执行，需 Owner 决定与另行授权）

1. **Owner 决定基线冲突**：确认以 `http://127.0.0.1:8081/realms/dsbit-business-api` 为唯一批准基线，或另行书面修订基线（不得由执行方自行切换/创建 Realm 或修改验收标准）。
2. 若维持批准基线：当前本地 Keycloak 不存在该 Realm（Discovery 404）；需要另行授权配置 Keycloak Realm/Client/Scope/Audience Mapper/Secret 及调整 BFF/Ds Bit 运行配置（本工单禁止修改 Keycloak/Secret/契约/业务代码）。
3. 配置获准后，在明确授权的受限窗口内仅依据 Owner 确认的 Issuer 进行实时复验；不得自行创建 Realm、切换备用 Realm 或枚举其他 Realm。
4. 在阻断项解决前，P8 保持 `BLOCKED / OWNER_ACCEPTANCE_PENDING`；不自动授权 P9。

## 8. 本次修正的边界

- 未修改 Keycloak、Secret、数据库、Schema、契约、Ds Bit/Morrishk 业务代码或配置。
- 未停止/重启任何服务（PID `28728`/`78144`/`101644` 保持运行）。
- 未创建/切换/枚举 Realm；仅对 Owner 指定的 Issuer Discovery 执行一次只读 GET（无 Secret），结果 404。
- 未执行业务仓库 Git 写、PR、合并或部署；仅更新审核证据包并追加推送至原 P8 审核分支。
