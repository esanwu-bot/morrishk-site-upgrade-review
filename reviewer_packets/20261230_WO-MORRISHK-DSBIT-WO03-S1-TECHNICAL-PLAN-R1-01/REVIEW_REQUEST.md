# 独立复核请求：WO-MORRISHK-DSBIT-WO03-S1 技术方案与变更清单 R1

| 字段 | 内容 |
|---|---|
| 请求日期 | 2026-12-30（Asia/Shanghai） |
| 审核包路径 | `reviewer_packets/20261230_WO-MORRISHK-DSBIT-WO03-S1-TECHNICAL-PLAN-R1-01/` |
| 审核分支 | `review/20261230-wo-morrishk-dsbit-wo03-s1-technical-plan-r1-01`（基于上一版 S1 审核提交 `a58925651f4053ffa5ceccdfd9347cf127a0400d`；独立审核分支，不修改旧 R03/S0/S1 分支及审核包） |
| 针对审核 | 上一版 `NEEDS_REVISION`；针对 F-01～F-12 及 PBK 编码表述做一次 R1 修订 |
| R1 状态 | `R1_PENDING_REVIEW`（待复核；不宣称 PASS） |
| 冻结合同基线 | Business API v1 R03 @ `e84940b0b5b98c395b1302c3e30cc76e0cfc9c39`（`OWNER_FROZEN`） |
| Owner 正式决策 | D-03=C（服务层受控只读查询）；D-15=foundation（规范实施基线，rev1 仅参考、不合并）；2026-12-30 `OWNER_DECIDED` |
| S0 状态 | `COMPLETED_WITH_DISCLOSURE` / `PASS_WITH_DISCLOSURE`（Owner 基于执行报告评估） |
| WO-03 整体状态 | `PROPOSED_NOT_APPROVED`（未改变） |
| 后续阶段 | S1～S5 全部 `NOT_GRANTED`；D-16 继续使用合成数据、`OWNER_DECISION_REQUIRED` |
| 本包性质 | S1 R1 文档修订复核；不代表实施批准、合同修改或授权通过 |
| 推送说明 | 仅将 S1 R1 文档修订包提交并推送至审核仓库独立分支；不涉及 Ds Bit、Morrishk 业务源码仓库 Push/Merge/Deploy，也未执行任何源码/数据库/配置变更 |

## 1. 审核包结构

```text
20261230_WO-MORRISHK-DSBIT-WO03-S1-TECHNICAL-PLAN-R1-01/
├── .gitattributes                    # ** -text（保持文件字节不变）
├── REVIEW_REQUEST.md                 # 本请求（审核包根）
├── SHA256SUMS.txt                    # 根哈希：本文件 + DELIVERY/ 5 个文件（共 6 项）
├── SHA256SUMS_VERIFICATION.txt       # 根哈希复算记录
└── DELIVERY/
    ├── WO-MORRISHK-DSBIT-WO03-S1_TECHNICAL_PLAN.md
    ├── WO-MORRISHK-DSBIT-WO03-S1_CHANGE_LIST.md
    ├── WO-MORRISHK-DSBIT-WO03-S1_R1_REVISION_RESPONSE.md
    ├── SHA256SUMS                    # DELIVERY 内 4 个文件清单（3 报告 + REVIEW_REQUEST.md）
    └── REVIEW_REQUEST.md             # 交付层审阅请求
```

## 2. 请重点复核

1. **F-01 PBK 数据库不可变**：`BEFORE UPDATE` 仅允许 `NULL → 合法 PBK`、禁止修改/清空；`BEFORE INSERT` 阻断旧创建路径写 NULL；创建/首次赋值/审计同事务；回填正常写权限且禁止禁用触发器/owner 绕过，是否满足 D-02 永久不可变。
2. **F-02 PBK 迁移顺序**：`0004-A`（nullable/CHECK/索引/触发器）→ `DATA-01` 回填验证 → `0004-B` `SET NOT NULL`；旧/新应用共存停写顺序是否自洽、不会产生无 PBK 产品；回滚是否受限。
3. **F-03 当前版本指针**：是否保留/预检现有 `documents(document_id,current_version_id) → document_versions(document_id,version_id)` 复合外键并在缺失环境补建；统一锁顺序、并发冲突、跨文档/非 VALID/归档指针失败关闭测试是否完整。
4. **F-04 identity_status**：实际六值与转换是否准确列出；是否彻底移除未经验证的合并映射；三闸门下非 CONFIRMED 不可见；C-02 是否保持待确认且无实施规则化。
5. **F-05 只读角色**：`dsbit_business_read` 是否已改为必选最小权限角色；`S1-C` 单独授权但为 S2 对外前置门禁；负向权限测试/连接角色断言是否充分。
6. **F-06 data_version**：受控聚合定义、每事务每产品恰好一次原子 `+1`、并发/回滚、文档版本变化同事务递增全部 active 关联产品、全部写路径清单/防绕过测试是否精确。
7. **F-07～F-12**：unlink 三字段 CHECK/不可变触发器；ARCHIVED 确定性恢复；JSONL ACL/锁/fsync/hash+HMAC/轮转及生产边界；指针为空时 API-04 默认/历史语义；旧 identity PBK 全读路径停用及差异测试；父记录 RESTRICT/禁级联；编码文字是否全部修正。
8. **迁移/回滚/授权拆分与状态**：`0004-A`+`0005`→新版部署→`DATA-01`→`0004-B` 顺序是否一致；`S1-B1`/`S1-B2`/`S1-C` 边界、测试矩阵、回滚限制是否完整；是否仍保持 WO-03 `PROPOSED_NOT_APPROVED`、S1～S5 `NOT_GRANTED`。
9. **哈希完整性**：`DELIVERY/SHA256SUMS` 与根 `SHA256SUMS.txt` 是否复算通过；是否存在 Secret/Token 泄露。

## 3. 已披露限制

- R1 仅为文档修订，无代码/DDL/回填/迁移/配置执行，也无测试运行结果；测试矩阵为设计。
- F-03 现有复合外键依据 S0 本地隔离库只读证据；R1 未重新连接该数据库。F-04 六值/转换依据本地 Ds Bit Admin 源码基线 `a97fda181a38a502976a3ec544e56c78bbaff1d2` 只读核对；未修改源码。
- 本地 Keycloak 运行态不可达；真实 Realm/Client/Scope/Token/Admin Client/allowlist 未验证，S1 仅测试夹具，真实 E2E 属 S3 `BLOCKED/PENDING_S3`。
- D-16 仍 `OWNER_DECISION_REQUIRED`，仅合成/固定测试数据；R03 验收矩阵仍未执行。
- C-01～C-05 仍待 Owner 确认；C-02 无合并默认值；`S1-C` 正式只读角色未授权/未实施前 S2 不得对外暴露。
- 本次环境不能代替独立复核人对远端分支 HEAD 的核验；本地已复算哈希并将在提交后核对远端分支提交。

## 4. 请求结论

请独立复核人/Owner 在只读、不扩大授权的前提下审阅 R1 修订包，确认上一轮 `NEEDS_REVISION` 的 F-01～F-12 与编码文字是否已按意见完成针对性修订，并对剩余 C-01～C-05 及迁移/回滚/测试设计给出独立意见。本请求不构成审核通过、合同修改或任何实施批准。
