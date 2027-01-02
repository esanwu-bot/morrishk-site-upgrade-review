# P8 Issuer 基线冲突书面说明

- 工单：`WO-MORRISHK-DSBIT-PRODUCT-READ-P8-LOCAL-INTEGRATION-FINAL-ACCEPTANCE-01`
- 提交依据：Owner 2027-01-02 指示“下一步只处理一个问题：Issuer 基线冲突”，要求执行方书面说明三项问题
- 提交日期：2027-01-02（Asia/Shanghai）
- 性质：事实说明与责任澄清；不构成基线变更、不修改任何配置、不启动新测试

## 0. 当前锁定状态

| 项目 | 状态 |
|---|---|
| P8 执行方报告 | `PASS_WITH_DISCLOSURE`（执行方建议；注：执行方已在 REV2 撤回该建议并接受独立复核 `BLOCKED`，Owner 记录保留原始执行方建议口径） |
| P8 独立技术复核 | `BLOCKED` |
| P8 Owner 验收 | `PENDING` |
| P9 授权 | `NOT_GRANTED` |

本说明完成前严格遵守：**未切换 Realm、未创建 Realm、未读取其他 Realm、未修改任何配置、未启动新一轮实时测试**。本轮仅查阅既有本地证据文件与审核仓既有文档，未访问 Keycloak（包括 Admin REST）。

---

## 1. `dsbit-business-api-local` 配置的来源、引入时间及配置责任边界

### 1.1 来源与性质

- `dsbit-business-api-local` 是本地 Keycloak 26.8.4（`127.0.0.1:8081`，H2 `dev-file`）中**既有的本地开发/测试 Realm**，并非 product-read 工单创建。
- 证据：
  - `WO-KEYCLOAK-MORRISHK-CLIENT-01` Phase 0 预检报告（2027-01-02）记录：Keycloak 已恢复运行（Java PID `28728`），“实际 Realm / Issuer：`dsbit-business-api-local` / `http://127.0.0.1:8081/realms/dsbit-business-api-local`”；Realm 存在且启用，`id=96a4c015-a2cf-42b1-a365-3e72f24fee32`、`sslRequired=none`、`bruteForceProtected=false`，报告注明其为“本地测试 Realm 现状”；当时目标 Client `morrishk-product-read-local` 不存在（`count=0`）。见 `E:\workspace\.scratch\keycloak-morrishk-client-01-evidence\CLIENT_PREFLIGHT_REPORT.md` L15-L16、L42-L57。
  - 更早的 Ds Bit Admin 本地集成证据（2027-01-01）已使用同一 Realm/Issuer：N5 运行配置 `DS_PILOT_OIDC_ISSUER=http://127.0.0.1:8081/realms/dsbit-business-api-local`；N6-C 计划与 A2 在线只读快照记录 Realm `dsbit-business-api-local`（含 Client `dsbit-admin-login`、Flow、Mapper 等）。见审核仓 packet `20270101_WO-DSBIT-ADMIN-OAUTH-N5-RUNTIME-CONFIG`（commit `6a1199a`）、`20270101_WO-DSBIT-ADMIN-OAUTH-N6-C-MINIMAL-PLAN`（commit `8df269f`）等。
  - P1 本地环境基线（2027-01-02）记录 Keycloak H2 数据文件 `keycloakdb.mv.db` 修改时间为 `2027-01-01 22:07:01`，早于 product-read P1-A 启动尝试。见 `E:\workspace\.scratch\product-read-local-integration-evidence\P1_ENVIRONMENT_RUNTIME_BASELINE.md` L29、L49。
- **Realm 创建时间与创建工单**：现有证据未记载；精确创建时间与创建责任工单为 **`NOT_VERIFIED`**（本说明阶段未查询 Keycloak Admin REST、未读取其他 Realm，故不推测）。

### 1.2 引入 product-read 链路的时间线

| 时间 | 事件 | 证据 |
|---|---|---|
| 2026-12-12 11:05 | Owner Q10a 决定：**realm=`dsbit-business-api`**；Q10b audience=`dsbit-business-api`；Q10c issuer 仍 `OPEN`，未找到任何 `OWNER_DECISION_*Q10*` 专项裁定 | `E:\workspace\.scratch\q10cd_decision_briefs\Q10C_ISSUER_DECISION_BRIEF.md` L15、L61、L195-L197 |
| 2027-01-02 09:01 | P1-A 基线目标（Owner 已确认）：预期 Realm `dsbit-business-api`，预期 Issuer `http://127.0.0.1:8081/realms/dsbit-business-api`；Keycloak 启动尝试失败，Discovery 未取得 | `P1_ENVIRONMENT_RUNTIME_BASELINE.md` L8-L15、L59-L66；`P1_EXECUTION_REPORT.md` L55-L65 |
| 2027-01-02（恢复运行后） | `WO-KEYCLOAK-MORRISHK-CLIENT-01` 使用既有本地 Keycloak（PID `28728`），在既有 Realm `dsbit-business-api-local` 中创建/补全 Client `morrishk-product-read-local`、创建专用 Client Scope `product.read`、配置 Audience Mapper；后续凭据交付/Token 校验与 Audience Mapper 修复均在该 Realm 进行 | `CLIENT_PREFLIGHT_REPORT.md` L15-L16、L42-L59；`MERGED_IMPLEMENTATION_REPORT.md` L12-L14、L34-L47；`CREDENTIAL_TOKEN_VALIDATION_REPORT.md` L13-L16、L28-L30；`AUDIENCE_MAPPER_FIX_REPORT.md` L36、L47 |
| 2027-01-02 14:xx | P3 本地 E2E 首次将 `-local` Realm/Issuer 记录为 product-read 链路基线（BFF token endpoint、Ds Bit issuer 均指向 `-local`）；P3 明确未修改 Keycloak Client/Scope/Mapper/Realm | `E:\workspace\.scratch\product-read-p3-evidence\PREFLIGHT_REPORT.md` L15-L16、L46；`ENVIRONMENT_BASELINE.md` L20、L42 |
| 2027-01-02 14:47 | P4 沿用 P3 执行环境；`P4_ENVIRONMENT_BASELINE.md` L14、L34 继续记录 `-local` | `E:\workspace\.scratch\product-read-p4-evidence\P4_ENVIRONMENT_BASELINE.md` |
| 2027-01-02 15:23 | P8 复用既有运行服务与配置，live Discovery 返回 `-local`，未按 Owner 冻结基线校验 | `P8_LIVE_HTTP_RESULTS_REDACTED.json` |

结论：`-local` 在 product-read 链路的**首次书面引入**是 2027-01-02 `WO-KEYCLOAK-MORRISHK-CLIENT-01` 在既有 Realm 中配置 product-read Client/Scope/Mapper 之时；P3 于同日将其记录为 E2E 执行基线，P4/P8 沿用。该 Realm 本身早于 product-read 存在（至少可追溯至 2027-01-01 Ds Bit Admin 本地集成及 H2 数据文件 2027-01-01 22:07:01）。

### 1.3 配置责任边界

| 范围 | 事实 | 责任边界 |
|---|---|---|
| Realm `dsbit-business-api-local` 本身 | 既有本地开发 Realm（用于 Ds Bit Admin 本地集成）；P3/P4/P8 均未创建/修改 Realm | 创建者/创建时间 `NOT_VERIFIED`；不属于 product-read P3/P4/P8 新建范围 |
| `-local` 内的 product-read Client `morrishk-product-read-local`、Scope `product.read`、Audience Mapper、Secret 文件 | 2027-01-02 由 `WO-KEYCLOAK-MORRISHK-CLIENT-01`（及后续凭据/Token 校验、Audience Mapper 修复工单）在既有 `-local` Realm 中创建/配置/交付 | 配置实施责任属于上述 Keycloak 工单；这些工单记录显示其操作对象为既有 `-local` Realm（未修改 Realm 设置） |
| P3/P4 执行基线 | P3 记录并使用既有 `-local` 配置（未修改 Keycloak）；P4 沿用；P3/P4 获 `OWNER_ACCEPTED_WITH_DISCLOSURE` | 记录与复用责任在执行方；但 P3/P4 验收不构成对 Issuer 基线的变更批准 |
| P8 验证 | 复用既有运行配置，未修改 Realm/配置；但未按 Owner 冻结基线 `dsbit-business-api` 校验，并将 P4 执行记录当作批准基线判定一致 | **验证失职责任在执行方**；已撤回错误 PASS 并接受 `BLOCKED` |
| Owner 批准基线 | Q10a 已定 realm=`dsbit-business-api`；P1 基线（Owner 已确认）预期 Issuer=`http://127.0.0.1:8081/realms/dsbit-business-api`；本次复核再次明确该冻结基线 | `-local` 不属于获准备用 Realm |

---

## 2. 为什么 `P8_CONFIG_AND_CALL_CHAIN_REVIEW.md` 将其描述为 P4 基线

- REV1 的实际做法：将 P8 实时 OIDC Discovery 返回的 `http://127.0.0.1:8081/realms/dsbit-business-api-local` 与 `P4_ENVIRONMENT_BASELINE.md` L14/L34 记录的 `MORRISHK_DSBIT_TOKEN_ENDPOINT`（`-local`）、Realm/Issuer（`-local`）比对，因二者相同而写入“与 P4 基线一致”，并在核对结论表中将“Keycloak issuer/token/jwks 端点”判为 `PASS`。
- 错误原因：
  1. **混淆了“执行期环境基线记录”与“Owner 冻结的批准基线”**：`P4_ENVIRONMENT_BASELINE.md` 只是 P4 当时实际运行环境的记录，并非 Owner 批准的 Issuer 裁定；P8 未将其与 Owner 冻结基线 `http://127.0.0.1:8081/realms/dsbit-business-api` 逐字符比对。
  2. **以调用成功替代基线检查**：P8 将 BFF 200 / Ds Bit 接受 Token 视为配置正确的旁证，但按复核要求，成功调用不能替代 Issuer 基线核对。
  3. **未回溯 P1 基线目标与 Q10a 裁定**：P1 `P1_ENVIRONMENT_RUNTIME_BASELINE.md` 已写明 Owner 确认的预期 Issuer 为 `.../realms/dsbit-business-api`；Q10a 已定 realm=`dsbit-business-api`；P8 未以此为准。
- 纠正：REV2 已撤回“与 P4 基线一致 → PASS”的表述，明确 `-local` 不是 Owner 批准基线，并将 P8 状态改为 `BLOCKED / OWNER_ACCEPTANCE_PENDING`；`P8_CONFIG_AND_CALL_CHAIN_REVIEW.md` 已改为“Discovery Issuer 与 Owner 基线匹配：FAIL；获准 Issuer 的 JWKS 一致性：`NOT_VERIFIED`”。

---

## 3. 是否存在“实际运行配置与 Owner 冻结基线之间存在已批准变更”的证据

**结论：不存在。执行方明确承认：没有证据证明 `dsbit-business-api-local` 与 Owner 冻结基线 `dsbit-business-api` 之间存在已批准的变更。**

核对依据：

1. **Q10a/Q10c 决策材料**：`Q10C_ISSUER_DECISION_BRIEF.md` 明确记录 Q10a realm=`dsbit-business-api`（2026-12-12），Q10c issuer 状态 `OPEN`；并写明“未找到任何 `OWNER_DECISION_*Q10*` 专项裁定文件”“未找到任何将 Q10c 状态改为 DECIDED 的记录”（L9、L15、L61、L195-L197、L234）。
2. **P1 基线**：Owner 已确认的本地环境基线要求预期 Realm `dsbit-business-api`、预期 Issuer `http://127.0.0.1:8081/realms/dsbit-business-api`（`P1_ENVIRONMENT_RUNTIME_BASELINE.md` L10-L15）。
3. **Keycloak 工单证据**：`WO-KEYCLOAK-MORRISHK-CLIENT-01`、`WO-KEYCLOAK-MORRISHK-CREDENTIAL-TOKEN-VALIDATION-01`、Audience Mapper 修复证据均记录在既有 `-local` Realm 内操作，但**没有任何 Owner 批准将基线由 `dsbit-business-api` 变更为 `-local` 的文书**；其记录中的“Realm `-local` 一致”是工单执行前置环境描述，不是基线变更批准。
4. **唯一相关表述**：审核仓 packet `20270102_WO-DSBIT-PRODUCT-READ-JWT-CLAIMS-REVIEW-01`（commit `9035f75`）中 `JWT_CLAIMS_REVIEW_REPORT.md` L43/L184 与 `KEYCLOAK_MINIMUM_PERMISSION_RECOMMENDATION.md` L151 称 `-local` “属于 Owner 已接受的 B-5 偏差”，但该表述：
   - 出自执行/复核侧只读报告，并非 Owner 决策文书；
   - 未引用任何 Owner 裁定文件编号或签署记录；
   - 与 Owner 2027-01-02 复核明确裁定的冻结基线 `.../realms/dsbit-business-api` 冲突。
   因此该表述不能作为“已批准变更”的证据；仅作为历史记录矛盾如实登记，供 Owner 核对。
5. **当前 Owner 裁定**：冻结基线为 `http://127.0.0.1:8081/realms/dsbit-business-api`，`-local` 不属于获准备用 Realm；获准 Realm 当前 Discovery 404 `Realm does not exist`（`P8_APPROVED_ISSUER_PROBE.txt`），JWKS 与获准 Issuer 一致性 `NOT_VERIFIED`。

---

## 4. 后续边界与待 Owner 决定

- 本说明提交后，在 Owner 明确决定前：不切换 Realm、不创建 Realm、不读取其他 Realm、不修改配置、不启动新一轮实时测试。
- P8 保持 `BLOCKED / OWNER_ACCEPTANCE_PENDING`；P9 `NOT_GRANTED`；P5～P7 决策不变。
- 已完成的 12 项 live HTTP、252 项 DB-free、6 项 PHP 测试、DB 前后快照保留原状；其中 live 结果仅证明未批准 `-local` 配置下的运行事实，**不能证明批准基线（`dsbit-business-api`）上的集成已通过**。
- 后续如 Owner 决定补测：先确认现有实例能否在不触碰未授权资源的前提下按冻结 Issuer 完成验证；如不能，再提交明确的授权请求（范围、对象、操作、回滚），不自行寻找替代配置。

## 5. 引用证据索引

| 证据 | 位置 |
|---|---|
| Q10c/Q10a 决策材料 | `E:\workspace\.scratch\q10cd_decision_briefs\Q10C_ISSUER_DECISION_BRIEF.md` |
| P1 基线与执行报告 | `E:\workspace\.scratch\product-read-local-integration-evidence\P1_ENVIRONMENT_RUNTIME_BASELINE.md`、`P1_EXECUTION_REPORT.md` |
| Keycloak Client 预检/实施/凭据/Token/Mapper 证据 | `E:\workspace\.scratch\keycloak-morrishk-client-01-evidence\` |
| P3 本地 E2E 基线 | `E:\workspace\.scratch\product-read-p3-evidence\PREFLIGHT_REPORT.md`、`ENVIRONMENT_BASELINE.md` |
| P4 环境基线 | `E:\workspace\.scratch\product-read-p4-evidence\P4_ENVIRONMENT_BASELINE.md` |
| JWT Claims 历史 packet（B-5 表述） | 审核仓 commit `9035f75`：`reviewer_packets/20270102_WO-DSBIT-PRODUCT-READ-JWT-CLAIMS-REVIEW-01/JWT_CLAIMS_REVIEW_REPORT.md`、`KEYCLOAK_MINIMUM_PERMISSION_RECOMMENDATION.md` |
| N5/N6-C 既有 `-local` Realm 记录 | 审核仓 commit `6a1199a`、`8df269f` 等 packet |
| P8 live Discovery 与获准 Issuer 探测 | `P8_LIVE_HTTP_RESULTS_REDACTED.json`、`P8_APPROVED_ISSUER_PROBE.txt` |
