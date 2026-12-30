# WO-MORRISHK-DSBIT-WO03-S1 — 技术方案与变更清单审阅请求

| 字段 | 内容 |
|---|---|
| 请求类型 | S1 技术方案与变更清单审阅（非实施、非授权申请） |
| 工单 | `WO-MORRISHK-DSBIT-WO03-S1`（所属 `WO-MORRISHK-DSBIT-WO03`） |
| 编制/提交日期 | 2026-12-30（Asia/Shanghai） |
| 合同基线 | Business API v1 R03 @ `e84940b0b5b98c395b1302c3e30cc76e0cfc9c39`（`OWNER_FROZEN`，审核 `PASS`） |
| Owner 正式决策 | D-03=C（服务层受控只读查询，A 备选、B 首期不采用）；D-15=foundation（规范实施基线，rev1 仅特性参考、不合并）；2026-12-30 `OWNER_DECIDED`，已记录 xgPmSys 工单 ID 43 |
| S0 状态 | `COMPLETED_WITH_DISCLOSURE`；技术盘点结论 `PASS_WITH_DISCLOSURE`（Owner 基于执行报告评估；非 Owner 独立读取文件/哈希/远端复核） |
| WO-03 整体状态 | `PROPOSED_NOT_APPROVED`（未改变） |
| 授权状态 | S1～S5 全部 `NOT_GRANTED`；D-16 继续使用合成数据、`OWNER_DECISION_REQUIRED` |
| 本包性质 | S1 技术方案与变更清单审阅；不含代码/DDL/回填/配置修改，不构成 S1 实施授权申请或批准 |
| 推送说明 | 本轮 Owner 指示“推送审核仓库”，仅将已完成 S1 计划与变更清单提交并推送至审核仓库独立分支；不涉及 Ds Bit、Morrishk 业务源码仓库 Push/Merge/Deploy |

## 1. 请求审阅的交付物

1. `WO-MORRISHK-DSBIT-WO03-S1_TECHNICAL_PLAN.md` — S1 技术方案（C 服务层查询、PBK、版本/归档、PRIMARY/unlink 历史、认证与对象可见性、测试与验收、Owner 待确认参数 C-01～C-05）。
2. `WO-MORRISHK-DSBIT-WO03-S1_CHANGE_LIST.md` — 变更清单（`S1-DB-*`、`S1-DATA-*`、`S1-SRC-*`、`S1-CFG-*`、`S1-TEST-*`、`S1-OPS-*`、回滚方案、建议授权拆分）。
3. `SHA256SUMS`（上述两份文档与本 `REVIEW_REQUEST.md` 的 SHA-256 清单）。
4. `REVIEW_REQUEST.md`（本文件）。

核验方式（只读）：在 `DELIVERY/` 目录执行 `sha256sum -c SHA256SUMS`，或 PowerShell 逐项 `Get-FileHash -Algorithm SHA256` 对照清单。

## 2. 请重点复核

| 编号 | 复核点 |
|---|---|
| R-01 | 授权与状态完整性：是否仅为 S1 计划/变更清单，没有执行源码、DDL、回填、迁移或配置修改；WO-03/S1～S5/D-16 状态是否保持未授权；是否未把 D-03/D-15 正式决定写成 S1 授权 |
| R-02 | PBK 方案：规范归属 `products.product_business_key`、生成器（128-bit CSPRNG、MSB-first 26 位 Crockford `prd_`）、不可变/不接受客户端输入、回填幂等/审计/失败停止及回滚是否满足 D-02/F-04 |
| R-03 | 版本与归档：五值 `version_state` + 独立 `is_archived`、`ARCHIVED` 历史恢复/冲突停止、当前版本离开 VALID 时清空不自动提升、读取不合法指针 503 失败关闭是否覆盖 R03/D-13 |
| R-04 | 关联历史：软 unlink 字段/保留 `link_id`、active 唯一与每产品单 active PRIMARY 部分唯一索引、并发/预检/冲突处理、document_count/current_primary 仅 active 是否满足 D-05 |
| R-05 | C 方案服务层：是否避免“给 Admin 查询加 HTTP 包装”；独立只读模块/事务/连接、DTO 白名单、Scope 精确映射、服务端 allowlist、F-03 历史权限、对象可见性三闸门、统一错误与独立审计 fail-closed 是否完整 |
| R-06 | 变更清单与回滚：DB/数据/源码/配置/测试/OPS 编号是否完整、依赖/授权属性/回滚限制是否明确；是否未改动 v4 `src/icpdf/api`、Morrishk 源码、0002/0003 已验收基线 |
| R-07 | 测试与真实依赖披露：合成测试数据、隔离库、测试 JWT/JWKS fixture 是否不冒充真实 Keycloak；S3 真实 Keycloak/Admin Client/allowlist 依赖、D-16、未执行验收矩阵是否明确披露 |
| R-08 | Owner 待确认参数 C-01～C-05 是否清楚且未被当作已批准；建议的 S1 授权拆分（S1-A～S1-D）是否保持待申请状态 |
| R-09 | `DELIVERY/SHA256SUMS` 与审核包根 `SHA256SUMS.txt` 是否可复算通过；文档是否完整、无 Secret/Token 泄露 |

## 3. 已披露限制与未验证项

- 本包仅为技术方案与变更清单，无任何实际代码修改、DDL/回填/迁移/配置执行；相关变更全部 `NOT_GRANTED`。
- 真实 Keycloak（127.0.0.1:8081）当前不可达，真实 Realm/Client/Scope/Token/Admin Client/allowlist 运行态未验证；S1 仅设计测试 fixture，真实 E2E 属 S3 且为 `BLOCKED/PENDING_S3`。
- D-16 仍 `OWNER_DECISION_REQUIRED`，S1 仅使用合成/固定测试数据，不启用真实业务数据。
- R03 合同验收矩阵仍未执行（S1 尚无实现）。
- S1 技术方案中的 C-01～C-05（可见性三闸门、非 CONFIRMED identity_status 映射、products.data_version、当前指针修复策略、历史关联不进入 WO-03 API）为建议默认值，需 Owner 在实施授权前确认。
- 当前本地 S0 只读事实仅作设计输入；生产/预发数据库、真实迁移与回填未验证。

## 4. 请求结论

请独立复核人/Owner 在只读、不扩大授权的前提下审阅 S1 技术方案与变更清单，确认其是否可作为后续 S1 实施授权申请的依据，并对 C-01～C-05 及变更/回滚设计给出意见。本请求不构成审核通过、合同修改、S1 授权或任何实施批准。
