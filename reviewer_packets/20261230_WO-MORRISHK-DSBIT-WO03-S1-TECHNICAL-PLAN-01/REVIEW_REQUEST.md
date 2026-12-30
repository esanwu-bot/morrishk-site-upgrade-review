# 独立复核请求：WO-MORRISHK-DSBIT-WO03-S1 技术方案与变更清单

| 字段 | 内容 |
|---|---|
| 请求日期 | 2026-12-30（Asia/Shanghai） |
| 审核包路径 | `reviewer_packets/20261230_WO-MORRISHK-DSBIT-WO03-S1-TECHNICAL-PLAN-01/` |
| 审核分支 | `review/20261230-wo-morrishk-dsbit-wo03-s1-technical-plan-01`（基于 S0 审核提交 `5b281d532147c398f0377fc4d6860be87067f65f`；父链包含 R03 冻结合同提交 `e84940b0b5b98c395b1302c3e30cc76e0cfc9c39` 与 S0 审核包；独立审核分支，不修改旧 R03/S0 分支及审核包） |
| 冻结合同基线 | Business API v1 R03 @ `e84940b0b5b98c395b1302c3e30cc76e0cfc9c39`（`OWNER_FROZEN`，审核 `PASS`，生效 2026-12-30） |
| Owner 正式决策 | D-03=C（服务层受控只读查询，A 保留备选、B 首期不采用）；D-15=foundation（规范实施基线，rev1 仅特性参考、不合并）；2026-12-30 `OWNER_DECIDED`，已记录 xgPmSys 工单 ID 43 |
| S0 状态 | `COMPLETED_WITH_DISCLOSURE`；技术盘点结论 `PASS_WITH_DISCLOSURE`（Owner 基于执行报告评估；非 Owner 独立读取文件/哈希/远端复核） |
| S1 当前状态 | 技术方案与变更清单已编制并送审；S1 授权 `NOT_GRANTED`；未提交 S1 实施授权申请 |
| WO-03 整体状态 | `PROPOSED_NOT_APPROVED`（未改变） |
| 后续阶段 | S1/S2/S3/S4/S5 全部 `NOT_GRANTED`；D-16 继续使用合成数据，`OWNER_DECISION_REQUIRED` |
| 本包性质 | S1 技术方案与变更清单独立复核 / Owner 审阅；不代表实施批准、合同修改或授权通过 |
| 推送说明 | Owner 指示“推送审核仓库”，仅将已完成 S1 方案与变更清单提交并推送至审核仓库独立审核分支；不涉及 Ds Bit、Morrishk 业务源码仓库 Push/Merge/Deploy，也不改变任何后续实施授权 |

## 1. 审核包结构

```text
20261230_WO-MORRISHK-DSBIT-WO03-S1-TECHNICAL-PLAN-01/
├── .gitattributes                    # ** -text（保持文件字节不变）
├── REVIEW_REQUEST.md                 # 本请求（审核包根）
├── SHA256SUMS.txt                    # 根哈希：本文件 + DELIVERY/ 4 个文件（共 5 项）
├── SHA256SUMS_VERIFICATION.txt       # 根哈希复算记录
└── DELIVERY/
    ├── WO-MORRISHK-DSBIT-WO03-S1_TECHNICAL_PLAN.md
    ├── WO-MORRISHK-DSBIT-WO03-S1_CHANGE_LIST.md
    ├── SHA256SUMS                    # DELIVERY 内 3 个文件清单（2 报告 + REVIEW_REQUEST.md）
    └── REVIEW_REQUEST.md             # 交付层审阅请求
```

## 2. 请重点复核

1. **授权与状态完整性**：本包是否仅编制 S1 技术方案/变更清单，未实施、未执行 DDL/回填/迁移/配置修改；WO-03 整体、S1～S5、D-16 状态是否保持未授权；D-03/D-15 是否仅作已记录的正式技术方向决定，而未被扩张为 S1 授权。
2. **PBK 方案**：`products.product_business_key` 规范归属、CSPRNG 128-bit 生成与 26 位 Crockford 编码、不可变/不接受客户端输入、历史回填幂等/审计/失败停止、回滚限制是否满足 D-02/F-04。
3. **版本与归档**：`document_versions` 五值状态与独立 `is_archived`、`ARCHIVED` 历史迁移/冲突停止、当前版本离开 VALID 时清空不自动提升、读取非法指针 503 失败关闭是否满足 R03/D-13。
4. **关联历史**：`product_documents` 软 unlink 字段、保留历史行、active 唯一/每产品单 active PRIMARY 部分唯一索引、并发与服务层冲突处理、document_count/current_primary 只计 active 是否满足 D-05。
5. **C 方案服务层与安全**：独立只读模块/事务/连接、显式列查询、DTO 白名单、Scope 精确映射、服务端 allowlist、F-03 历史权限、公开可读三闸门、统一错误语义、独立审计 fail-closed、S2/S3 边界是否完整且不越权。
6. **变更清单与回滚**：`S1-DB/DATA/SRC/CFG/TEST/OPS-*` 是否覆盖方案内容、依赖与授权归属是否清楚、回滚限制（PBK 不复用/不清理、物理删除不可逆、历史关联保留等）是否充分；是否未要求修改 v4 `src/icpdf/api`、Morrishk 源码及 0002/0003 已验收基线。
7. **测试与真实依赖**：S1 合成测试/隔离库/测试 JWT-JWKS fixture 与真实 Keycloak S3 依赖是否清楚区分；D-16、R03 验收矩阵未执行等披露是否充分；是否存在 Secret/Token 泄露。
8. **Owner 待确认参数**：C-01～C-05 建议默认值是否清楚且仍为待确认，而非已批准；建议的 S1-A～S1-D 授权拆分是否保持待申请状态。
9. **哈希完整性**：`DELIVERY/SHA256SUMS` 与根 `SHA256SUMS.txt` 是否复算通过。

## 3. 主要结论摘要（详见 DELIVERY）

- D-03=C：在 Ds Bit Admin 包内新增 `business_read` 受控只读服务层，使用独立只读连接/事务、显式列与 DTO 白名单、服务端 allowlist、对象可见性策略及独立 append-only 审计；不修改 v4，不物化投影/缓存。
- D-15=foundation：S1 不改 Morrishk 源码、不切分支、不合并 rev1。
- PBK 规范列置于 `products.product_business_key`，Admin 服务生成并不可变；提供幂等回填/审计；旧 `product_identities` 列保留但非规范来源。
- 版本引入独立 `is_archived` 并收紧五值 `version_state`；当前指针与有效版本不变量失败关闭。
- 文档关联改软 unlink 并保留历史；数据库部分唯一索引保证每产品最多一个 active PRIMARY。
- 所有实现项均 `NOT_GRANTED`，待 Owner 确认 C-01～C-05 后单独提交 S1 实施授权申请。

## 4. 已披露限制

- 本包无任何代码/数据库/配置实施，仅计划与变更设计；含代码/DDL/回填/迁移/权限/Keycloak 配置的变更均未执行。
- 真实 Keycloak 运行态不可达；真实 Realm/Client/Scope/Token/Admin Client/allowlist 未验证，S1 仅测试夹具，真实 E2E 属 S3 `BLOCKED/PENDING_S3`。
- 本地实库事实沿自 S0 只读盘点输入；生产/预发数据库、真实迁移/回填未验证。
- D-16 仍 `OWNER_DECISION_REQUIRED`，仅使用合成/固定测试数据；R03 验收矩阵仍未执行。
- C-01～C-05 待 Owner 在实施授权前确认；S1 实施授权申请尚未提交。

## 5. 请求结论

请独立复核人/Owner 在只读、不扩大授权的前提下审阅本审核包，确认 S1 技术方案与变更清单是否可作为后续 S1 实施授权申请的依据，并对 C-01～C-05、变更/回滚设计及披露项给出独立意见。本请求不构成审核通过、合同修改或任何实施批准。
