# WO-MORRISHK-DSBIT-WO03-S0 — 独立复核 / Owner 审阅请求

| 字段 | 内容 |
|---|---|
| 请求类型 | S0 只读技术盘点交付复核 / Owner 审阅 |
| 工单 | `WO-MORRISHK-DSBIT-WO03-S0`（所属 `WO-MORRISHK-DSBIT-WO03`） |
| 日期 | 2026-12-30（Asia/Shanghai） |
| 授权状态 | `OWNER_AUTHORIZED_LIMITED_SCOPE`（仅 S0 只读） |
| 冻结合同基线 | Business API v1 R03 @ `e84940b0b5b98c395b1302c3e30cc76e0cfc9c39`（`OWNER_FROZEN`，审核 `PASS`） |
| 整体工单状态 | `PROPOSED_NOT_APPROVED`（未改变） |
| 后续阶段状态 | S1/S2/S3/S4/S5 全部 `NOT_GRANTED` |
| 当前审核状态 | 待独立复核/Owner 审阅；未伪造任何 PASS 或接受结论 |

## 1. 请求审阅的交付物

交付目录：`E:\workspace\.scratch\wo-morrishk-dsbit-wo03-s0-readonly-inventory-01-delivery\`

1. `WO03-S0-01-DSBIT-ADMIN-DATA-MODEL.md`
2. `WO03-S0-02-BUSINESS-API-GAP-ANALYSIS.md`
3. `WO03-S0-03-OAUTH-KEYCLOAK-INVENTORY.md`
4. `WO03-S0-04-MORRISHK-BFF-FRONTEND-INVENTORY.md`
5. `WO03-S0-05-D03-READ-QUERY-OPTIONS.md`
6. `WO03-S0-06-D15-BRANCH-BASELINE-COMPARISON.md`
7. `WO03-S0-07-R03-IMPLEMENTATION-MAPPING.md`
8. `WO03-S0-08-S0-EXECUTION-REPORT.md`
9. `SHA256SUMS`（上述 8 份报告 + 本 `REVIEW_REQUEST.md` 的 SHA-256 清单）
10. `REVIEW_REQUEST.md`（本文件）

核验方式（只读）：在交付目录执行 `sha256sum -c SHA256SUMS`（或 PowerShell 逐项 `Get-FileHash -Algorithm SHA256` 对照清单）。

## 2. 请重点复核

| 编号 | 复核点 |
|---|---|
| R-01 | 授权边界：S0 是否仅做只读检查；是否未修改源码/数据库/OAuth/Keycloak/环境变量/部署；是否未执行 S1～S5；是否未决定 D-03/D-15/D-16 |
| R-02 | Ds Bit Admin 数据模型结论是否与源码/本地只读实库证据一致（PBK 现状、部分唯一索引、`ARCHIVED` 六值、缺 `is_archived`、`current_version_id` 指向 `REGISTERED`、PRIMARY 无唯一性、`unlink` 物理删除） |
| R-03 | Business API v4 路由/认证/错误 envelope 盘点是否准确；API-01～04 差距与 v4/v1 隔离要求是否完整 |
| R-04 | OAuth/Keycloak 静态配置与运行态 `BLOCKED/NOT_TESTED` 披露是否充分；F-03 可实现性分析与未来配置清单是否不越权；是否未输出任何 Secret/Token |
| R-05 | Morrishk foundation/rev1 BFF、Provider、前台调用链、字段冲突、缓存/Mode R 差距是否准确；是否未选择或切换 D-15 分支 |
| R-06 | D-03 方案 A/B/C 是否覆盖权限隔离、DDL/回填、历史完整、防直连、白名单/对象可见性、Admin 历史、性能/运维/回滚等全部要求；推荐 C 是否有代价与前置说明 |
| R-07 | D-15 提交/文件差异、兼容性、推荐 foundation/参考 rev1 的依据与风险是否准确；D-15 是否仍保持 `OWNER_DECISION_REQUIRED` |
| R-08 | S0-07 字段映射是否完整覆盖 API-01～04 全部白名单字段及 F-01/F-02/C-01 排除项；状态标识是否不夸大实现 |
| R-09 | R03 冻结合同文件在固定提交内仍含历史 `NOT_FROZEN` 文字的披露是否恰当；状态判断是否以 Owner 冻结决策记录/授权单为准且未修改合同 |
| R-10 | `SHA256SUMS` 是否可复算通过；报告是否明确标注 `BLOCKED/NOT_TESTED/NOT_VERIFIED` 项且未推测填充 |

## 3. 已披露的限制与未验证项

- 本地 Keycloak `127.0.0.1:8081` 不可达，未见常见本地部署目录；运行态 Realm/Client/Scope/Token claims 未验证（`BLOCKED/NOT_TESTED`）。
- `icpdf_wp02_test.product_read` schema 存在但 `dsbit_admin_ro` 无 `USAGE` 权限，表内容未读取；未提权、未修改 ACL（`BLOCKED/NOT_VERIFIED`）。
- `dsbit_admin` 基础建表 SQL 未在仓库中找到；基础表结构以本地隔离测试库 `dsbit_admin_local` 只读查询为补充证据；生产/预发数据库未核验。
- 本次仅使用本地合成/固定测试数据，未启用真实业务数据；D-16 仍 `OWNER_DECISION_REQUIRED`。
- R03 实现验收测试矩阵未执行（尚无实现，S0 只盘点）。

## 4. Owner 后续决策项（本请求不代替决定）

| 决策/阶段 | 当前状态 | 说明 |
|---|---|---|
| D-03 内部只读查询方案 | `OWNER_DECISION_REQUIRED` | 报告比较 A/B/C，推荐 C、备选 A；未选择、未实施 |
| D-15 Morrishk 前台分支基线 | `OWNER_DECISION_REQUIRED` | 报告推荐 foundation 为规范基线、rev1 为参考；未合并/切换 |
| D-16 真实数据启用 | `OWNER_DECISION_REQUIRED` | 首期继续合成数据，不作为 S0 阻塞项 |
| S1 内部只读查询实施 | `NOT_GRANTED` | 需另行提交具体方案与授权请求 |
| S2 API-01～04 实施 | `NOT_GRANTED` | 需独立源码实施授权 |
| S3 OAuth/Keycloak 配置变更 | `NOT_GRANTED` | 需先补运行态只读盘点并提交具体配置差异/授权请求 |
| S4 Morrishk BFF 实施 | `NOT_GRANTED` | 需 D-15 明确并取得源码授权 |
| S5 完整回归与交付 | `NOT_GRANTED` | 需前序阶段完成并取得对应授权 |

## 5. 请求结论

请独立复核人/Owner 在不扩大授权范围的前提下审阅上述交付物，确认 S0 只读盘点是否可接受，并对披露项、D-03/D-15 推荐及后续授权请求给出独立意见。本次请求不构成审核通过、合同修改或任何实施批准。
