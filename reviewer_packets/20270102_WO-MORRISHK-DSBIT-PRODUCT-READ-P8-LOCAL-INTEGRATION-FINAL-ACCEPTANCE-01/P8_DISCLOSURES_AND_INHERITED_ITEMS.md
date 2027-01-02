# P8 披露、继承项与未执行事项

> 本文件汇总 P4～P7 继承披露与 P8 新发现/限制；所有未验证事项保持 `NOT_VERIFIED`，未执行事项保持 `NOT_EXECUTED`，不推测。

## 1. P4～P7 已验收证据与继承状态

| 阶段 | 审核提交 | 验收状态 | 核心结论 |
|---|---|---|---|
| P4 回归加固 | 审核仓 `review/20270102-wo-morrishk-dsbit-product-read-p4-regression-hardening-01` @ `d87c7aa9f8384e554239b1f17b17384cda6bb971` | `OWNER_ACCEPTED_WITH_DISCLOSURE` | BFF JSON 顶层对象修复；E2E 8/8；故障注入 15/15；BFF 单测 6/6（22 assertions）；冲突空 500 根因定位；未改 Ds Bit |
| P5 API 错误语义 | `review/20270102-wo-morrishk-dsbit-product-read-p5-api-error-semantics-01` @ `7dd23c158937207df1e47d747ef301b8837a62e9` | `OWNER_ACCEPTED_WITH_DISCLOSURE` | 403(b) 符合 v4（PASS）；冲突语义未定义（BLOCKED）→ U-1 **Option A**：保留 fail-closed 空 500，不改契约、不新增错误码；252 DB-free passed |
| P6 数据完整性诊断 | `review/20270102-wo-morrishk-dsbit-product-read-p6-data-integrity-diagnosis-01` @ `d539919cafcfd6bdfc58f0bc1fea64585bff40c5` | `OWNER_ACCEPTED_WITH_DISCLOSURE` | 隔离库仅 1 条 WP04 合成夹具跨表冲突；同表重复 0；真实数据 `NOT_VERIFIED`；方案 **D**（维持现状 + 监控治理方向） |
| P7 生命周期设计 | `review/20270102-wo-morrishk-dsbit-product-read-p7-pending-lifecycle-decision-01` @ `1b66040724e602930853a0cc8e0e5610088bfc41`（REV2 `b7d1bac40f2a5ee908ef1a64e338a33d4f097251`） | `OWNER_ACCEPTED_WITH_DISCLOSURE` | A/B/C 方案比较；**D1=D 暂不决定**；**D6=S1 OWNER_DECIDED**（始终 fail-closed）、S2 `NOT_GRANTED`；D2～D5 `NOT_APPLICABLE_YET`；D7～D10 `NOT_GRANTED`；P7 关闭 |

继承的冻结基线：`product.read v4` 契约（审核仓 commit `7d237049b9772f134e90417574fc825e89ecbc0b`，SHA-256 `ac0750604f3efec51c7f4f8f9b908c3a3ad297f76a4809e0aa2ab9cf08199171`）；Ds Bit 业务仓库 HEAD `96ec641547880910ec3989c3f797d666291e0067`。

## 2. P8 披露项

| 编号 | 披露内容 | 状态/说明 |
|---|---|---|
| P8-D-01 | **BFF 运行时读取凭据**：live 验证复用现有 BFF 进程，该进程按其既有设计在内存读取其配置的 Secret 文件换取 Token；TRAE 未直接读取、输出、复制或落盘 Secret，未捕获/输出 Token。若 Owner 将“不读取 Secret”解释为禁止 BFF 运行时读取，则实时成功路径无法验证 | 已披露；无越权直接读取 |
| P8-D-02 | live GET 请求可能按既有实现追加 Ds Bit 审计 JSONL 与 Keycloak 登录事件（非数据库写入）；数据库前后快照完全一致 | 已披露；非 DB 写入 |
| P8-D-03 | 实时 403(a) scope 不足未执行：铸造低 scope Token 需 Secret 或 Keycloak Client 变更，均被禁止；仅由 DB-free AC-3 覆盖 | `NOT_EXECUTED`（实时）；自动化 PASS |
| P8-D-04 | 真实 Ds Bit 停服/中断未测试（禁止停止/重启 PID `78144`）；P4 故障注入不替代真实停服测试 | `NOT_VERIFIED` |
| P8-D-05 | 冲突文档上游仍返回空 body 500（**非 v4 契约响应**），BFF 映射为 502 JSON；底层重复/冲突根因未修复；维持 P5 U-1 Option A / P6 方案 D / P7 D1、D6 决定 | 继承披露；非契约响应 |
| P8-D-06 | 真实业务/生产数据未访问；仅隔离测试库合成夹具；真实数据重复情况仍 `NOT_VERIFIED`，真实数据访问 `NOT_GRANTED` | 继承披露 |
| P8-D-07 | `client_secret_basic` 独占性仍 `NOT_VERIFIED`（P4 观察到 Keycloak 同时接受 `client_secret_post` 返回 200）；P8 未重新探测 | 继承披露 |
| P8-D-08 | Keycloak Client 级配置未独立查询（需管理凭据/Secret）；通过 OIDC discovery 与 BFF 成功获取 Token 间接验证 | 间接验证 |
| P8-D-09 | Ds Bit 直连 401 响应未带 `Cache-Control`；v4 契约未规定缓存响应头；BFF 全部响应已统一 `no-store` | 观察项 |
| P8-D-10 | Morrishk 全局 `site/error`/`SnSiiController` 仍依赖旧 MySQL，非本 BFF 路由存在风险；未修改全局代码 | 继承 P4 U-05/U-07 |
| P8-D-11 | Morrishk 业务代码（`config/params.php`、`ApiV1ProductController.php`、`ProductReadBffTest.php`）仍在工作区未提交；未授权 commit/push/PR | 继承 P4 U-06 |
| P8-D-12 | Ds Bit 工作树存在既有未提交修改/未跟踪文件（`tests/integration/test_product_read_request_validation.py`、P5 新增测试文件等），P8 未新增/修改业务代码 | 继承状态 |
| P8-D-13 | v4 契约文件内残留旧 `DRAFT`/“不构成冻结”表述（P5/P6 已披露）；冻结裁定与 SHA-256 指定文件为准；未修改 | 继承披露 |
| P8-D-14 | `SHA256SUMS.txt` 由执行方逐项校验；Owner 未独立重算全部文件哈希 | 待 Owner 复核 |
| P8-D-15 | 真实 Token 的 iss/aud/scope/azp 声明未在 P8 重新解码验证（P4 已核对）；P8 通过 BFF 200 与 Ds Bit 校验间接证明链有效 | 间接验证 |
| P8-D-16 | P7 的 pending 生命周期策略仍未决定（D1=D），P8 不改变该状态 | 继承 |

## 3. 未执行事项（按继承限制）

- 未访问生产环境、xgPmSys、真实业务/生产数据。
- 未停止/重启/替换 Keycloak（`28728`）、Ds Bit API（`78144`）、Morrishk BFF（`101644`）。
- 未启动临时 API 实例或临时服务。
- 未写数据库、未修改 Schema/索引/约束、未清理 WP04 合成夹具。
- 未直接读取/输出/复制 Secret 或 Token；未创建/修改 Keycloak Client/Realm/Mapper/Role/用户。
- 未修改 Ds Bit/Morrishk 业务代码、`product.read v4` 契约或 P5～P7 已接受决定。
- 未部署、未创建 PR 或合并；未执行业务仓库 Git commit/push。
- 未扩展产品搜索、列表或分页。

## 4. P8 结论与建议

- 在授权边界内，P8 执行结果建议记为 **`PASS_WITH_DISCLOSURE`**：所有已执行 live 验证（12/12）与自动化测试（252 + 6）通过；配置/调用链/凭据隔离核对一致；数据库前后一致、服务未重启、边界未突破。
- 继承披露（冲突空 500、真实数据/停服未验证、`client_secret_basic` 独占性、旧 MySQL 全局依赖、未提交代码、契约文件旧措辞）继续保留，不因 P8 验收而视为已修复。
- P8 不改变 P5/P6/P7 已接受决定；不自动授权 P9 或任何代码/契约/Schema/数据/服务变更。
