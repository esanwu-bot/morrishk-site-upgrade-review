# P8 披露、继承项与未执行事项（REV2 修正）

> REV2（2027-01-02，Owner 独立复核后）：新增阻断项 `P8-BLOCK-01`；P8 状态更正为 **`BLOCKED / OWNER_ACCEPTANCE_PENDING`**；撤回 `PASS_WITH_DISCLOSURE` 建议；live 结果重分类为未批准 Realm 配置验证。其余继承披露保持不变。

## 0. 阻断项（P8-BLOCK-01）

| 项 | 内容 |
|---|---|
| 阻断项 | Issuer 基线不一致 |
| Owner 冻结基线 | `http://127.0.0.1:8081/realms/dsbit-business-api` |
| 实际 Discovery issuer | `http://127.0.0.1:8081/realms/dsbit-business-api-local` |
| 比对结果 | **FAIL**（逐字符不一致；`-local` 非获准备用 Realm） |
| Discovery HTTP 200 | 可确认（PASS） |
| 获准 Issuer 的 JWKS 一致性 | **`NOT_VERIFIED`** |
| 获准 Issuer Discovery 只读探测 | HTTP 404 `{"error":"Realm does not exist"}`（`P8_APPROVED_ISSUER_PROBE.txt`） |
| 影响 | 12 项 live HTTP 结果仅属未批准配置验证，**不得作为批准基线集成通过证据**；不得以 BFF 200/Ds Bit 接受 Token 替代基线检查 |
| 当前状态 | P8 `BLOCKED / OWNER_ACCEPTANCE_PENDING`；不自动授权 P9 |

错误 Realm 来源与误记 P4 基线原因详见 `P8_ISSUER_BASELINE_CONFLICT_ANALYSIS.md`：`-local` 为 P3 时既有本地 Keycloak Realm（P3 未修改 Realm），经 P4 执行基线沿用，P8 继承既有运行配置；P8 误将执行期基线记录当作 Owner 批准基线而判定一致，已撤回。

## 1. P4～P7 已验收证据与继承状态

| 阶段 | 审核提交 | 验收状态 | 核心结论 |
|---|---|---|---|
| P4 回归加固 | 审核仓 `review/20270102-wo-morrishk-dsbit-product-read-p4-regression-hardening-01` @ `d87c7aa9f8384e554239b1f17b17384cda6bb971` | `OWNER_ACCEPTED_WITH_DISCLOSURE` | BFF JSON 顶层对象修复；E2E 8/8；故障注入 15/15；BFF 单测 6/6（22 assertions）；冲突空 500 根因定位；未改 Ds Bit。注：P4 环境基线记录为 `-local`，不等于 Owner 冻结 Issuer 基线 |
| P5 API 错误语义 | `review/20270102-wo-morrishk-dsbit-product-read-p5-api-error-semantics-01` @ `7dd23c158937207df1e47d747ef301b8837a62e9` | `OWNER_ACCEPTED_WITH_DISCLOSURE` | 403(b) 符合 v4（PASS）；冲突语义未定义（BLOCKED）→ U-1 **Option A**：保留 fail-closed 空 500，不改契约、不新增错误码；252 DB-free passed |
| P6 数据完整性诊断 | `review/20270102-wo-morrishk-dsbit-product-read-p6-data-integrity-diagnosis-01` @ `d539919cafcfd6bdfc58f0bc1fea64585bff40c5` | `OWNER_ACCEPTED_WITH_DISCLOSURE` | 隔离库仅 1 条 WP04 合成夹具跨表冲突；同表重复 0；真实数据 `NOT_VERIFIED`；方案 **D**（维持现状 + 监控治理方向） |
| P7 生命周期设计 | `review/20270102-wo-morrishk-dsbit-product-read-p7-pending-lifecycle-decision-01` @ `1b66040724e602930853a0cc8e0e5610088bfc41`（REV2 `b7d1bac40f2a5ee908ef1a64e338a33d4f097251`） | `OWNER_ACCEPTED_WITH_DISCLOSURE` | A/B/C 方案比较；**D1=D 暂不决定**；**D6=S1 OWNER_DECIDED**（始终 fail-closed）、S2 `NOT_GRANTED`；D2～D5 `NOT_APPLICABLE_YET`；D7～D10 `NOT_GRANTED`；P7 关闭 |

继承的冻结基线：`product.read v4` 契约（审核仓 commit `7d237049b9772f134e90417574fc825e89ecbc0b`，SHA-256 `ac0750604f3efec51c7f4f8f9b908c3a3ad297f76a4809e0aa2ab9cf08199171`）；Ds Bit 业务仓库 HEAD `96ec641547880910ec3989c3f797d666291e0067`；Owner 冻结本地 Issuer `http://127.0.0.1:8081/realms/dsbit-business-api`。

## 2. P8 披露项

| 编号 | 披露内容 | 状态/说明 |
|---|---|---|
| **P8-BLOCK-01** | **Issuer 基线不一致**：实际 live 使用 `-local` Realm，Owner 冻结基线为 `dsbit-business-api`；获准 Realm 当前不存在（Discovery 404）；JWKS 与获准 Issuer 一致性 `NOT_VERIFIED` | **阻断项**；P8 `BLOCKED`；不自行创建/切换/枚举 Realm |
| P8-D-00 | **报告误述纠正**：REV1 将 `-local` 记作“与 P4 基线一致 → 配置 PASS”，混淆执行期环境记录与 Owner 批准基线 | 已在 REV2 撤回并更正 |
| P8-D-01 | **BFF 运行时读取凭据**：live 验证复用现有 BFF 进程，该进程按其既有设计在内存读取其配置的 Secret 文件换取 Token；TRAE 未直接读取、输出、复制或落盘 Secret，未捕获/输出 Token。若 Owner 将“不读取 Secret”解释为禁止 BFF 运行时读取，则实时成功路径无法验证 | 已披露；无越权直接读取 |
| P8-D-02 | live GET 请求可能按既有实现追加 Ds Bit 审计 JSONL 与 Keycloak 登录事件（非数据库写入）；数据库前后快照完全一致 | 已披露；非 DB 写入 |
| P8-D-03 | 实时 403(a) scope 不足未执行：铸造低 scope Token 需 Secret 或 Keycloak Client 变更，均被禁止；仅由 DB-free AC-3 覆盖，自动化不能冒充实时覆盖 | `NOT_EXECUTED`（实时）；自动化 PASS |
| P8-D-04 | 真实 Ds Bit 停服/中断未测试（禁止停止/重启 PID `78144`）；P4 故障注入不替代真实停服测试 | `NOT_VERIFIED` |
| P8-D-05 | 冲突文档上游仍返回空 body 500（**非 v4 契约响应**），BFF 映射为 502 JSON；底层重复/冲突根因未修复；维持 P5 U-1 Option A / P6 方案 D / P7 D1、D6 决定 | 继承披露；非契约响应 |
| P8-D-06 | 真实业务/生产数据未访问；仅隔离测试库合成夹具；真实数据重复情况仍 `NOT_VERIFIED`，真实数据访问 `NOT_GRANTED` | 继承披露 |
| P8-D-07 | `client_secret_basic` 独占性仍 `NOT_VERIFIED`（P4 观察到 Keycloak 同时接受 `client_secret_post` 返回 200）；P8 未重新探测 | 继承披露 |
| P8-D-08 | Keycloak Client 级配置未独立查询（需管理凭据/Secret）；当前获准 Realm 不存在，无法在批准基线验证 Client；OIDC discovery 仅证明 `-local` Realm 可达 | 间接/受限验证 |
| P8-D-09 | Ds Bit 直连 401 响应未带 `Cache-Control`；v4 契约未规定缓存响应头；BFF 全部响应已统一 `no-store` | 观察项 |
| P8-D-10 | Morrishk 全局 `site/error`/`SnSiiController` 仍依赖旧 MySQL，非本 BFF 路由存在风险；未修改全局代码 | 继承 P4 U-05/U-07 |
| P8-D-11 | Morrishk 业务代码（`config/params.php`、`ApiV1ProductController.php`、`ProductReadBffTest.php`）仍在工作区未提交；未授权 commit/push/PR | 继承 P4 U-06 |
| P8-D-12 | Ds Bit 工作树存在既有未提交修改/未跟踪文件（`tests/integration/test_product_read_request_validation.py`、P5 新增测试文件等），P8 未新增/修改业务代码 | 继承状态 |
| P8-D-13 | v4 契约文件内残留旧 `DRAFT`/“不构成冻结”表述（P5/P6 已披露）；冻结裁定与 SHA-256 指定文件为准；未修改 | 继承披露 |
| P8-D-14 | `SHA256SUMS.txt` 由执行方逐项校验；Owner/独立复核方未独立重算全部文件哈希 | 待复核 |
| P8-D-15 | 真实 Token 的 iss/aud/scope/azp 声明未在 P8 重新解码验证（P4 已核对，且当时为 `-local`）；P8 live 仅证明 `-local` 链可运行 | 不构成批准基线证据 |
| P8-D-16 | P7 的 pending 生命周期策略仍未决定（D1=D），P8 不改变该状态 | 继承 |
| P8-D-17 | 历史 packet `20270102_WO-DSBIT-PRODUCT-READ-JWT-CLAIMS-REVIEW-01`（commit `9035f75`）称 `-local` 为“Owner 已接受的 B-5 偏差”，与本次 Owner 冻结基线裁定冲突 | 如实登记供 Owner 核对；不用于主张 `-local` 有效 |

## 3. 未执行事项（按继承限制）

- 未访问生产环境、xgPmSys、真实业务/生产数据。
- 未停止/重启/替换 Keycloak（`28728`）、Ds Bit API（`78144`）、Morrishk BFF（`101644`）。
- 未启动临时 API 实例或临时服务。
- 未写数据库、未修改 Schema/索引/约束、未清理 WP04 合成夹具。
- 未直接读取/输出/复制 Secret 或 Token；未创建/修改 Keycloak Client/Realm/Mapper/Role/用户。
- 未修改 Ds Bit/Morrishk 业务代码、`product.read v4` 契约或 P5～P7 已接受决定。
- 未部署、未创建 PR 或合并；未执行业务仓库 Git commit/push。
- 未扩展产品搜索、列表或分页。
- 未在 Owner 批准 Issuer 上进行实时验证（获准 Realm 不存在）；未创建/切换/枚举 Realm。

## 4. P8 结论与后续

- **P8 状态：`BLOCKED / OWNER_ACCEPTANCE_PENDING`**（技术复核 BLOCKED；Owner 验收尚未通过）。
- 已执行原始结果（12 项 live、252 DB-free、6 PHP tests、DB 前后一致、服务未重启）保留，不推翻测试事实；但 live 结果仅属未批准 Realm 配置验证，不能作为批准基线验收依据。
- 后续需 Owner 决定基线冲突处理（确认维持 `dsbit-business-api` 并另行授权配置 Keycloak/BFF/Ds Bit 运行环境，或书面修订基线），再由 Owner 决定是否进行受限的批准基线实时复验。
- P8 不改变 P5/P6/P7 已接受决定；不自动授权 P9 或任何代码/契约/Schema/数据/服务/Keycloak 变更。
