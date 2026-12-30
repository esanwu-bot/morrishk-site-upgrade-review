# 独立复核请求：WO-MORRISHK-DSBIT-WO03-S0 只读技术盘点

| 字段 | 内容 |
|---|---|
| 请求日期 | 2026-12-30（Asia/Shanghai） |
| 审核包路径 | `reviewer_packets/20261230_WO-MORRISHK-DSBIT-WO03-S0-READONLY-INVENTORY-01/` |
| 审核分支 | `review/20261230-wo-morrishk-dsbit-wo03-s0-readonly-inventory-01`（基于 R03 冻结合同提交 `e84940b0b5b98c395b1302c3e30cc76e0cfc9c39`；独立审核分支，不修改旧 R03 分支/审核包） |
| 冻结合同基线 | Business API v1 R03 @ `e84940b0b5b98c395b1302c3e30cc76e0cfc9c39`（`OWNER_FROZEN`，审核 `PASS`，生效 2026-12-30） |
| S0 授权状态 | `OWNER_AUTHORIZED_LIMITED_SCOPE`（仅限 S0 只读技术盘点） |
| WO-03 整体状态 | `PROPOSED_NOT_APPROVED`（未改变） |
| 后续阶段 | S1/S2/S3/S4/S5 全部 `NOT_GRANTED`；D-03/D-15/D-16 均 `OWNER_DECISION_REQUIRED` |
| 本包性质 | S0 只读盘点交付物独立复核 / Owner 审阅；不代表 WO-03 实施批准或合同修改 |
| 推送说明 | S0 原授权单禁止 commit/push；Owner 于本轮另行明确指示“推送审核仓库”，仅将已完成 S0 交付包提交并推送至本审核仓库独立审核分支，不涉及业务源码仓库 push/merge/deploy，也不改变任何后续实施授权 |
| 审核方式 | 仅只读复核本审核包及固定基线；不得修改审核包、源码、数据库、Keycloak、配置或执行部署/后续阶段实施 |

## 1. 审核包结构

```text
20261230_WO-MORRISHK-DSBIT-WO03-S0-READONLY-INVENTORY-01/
├── .gitattributes                    # ** -text（保持文件字节不变）
├── REVIEW_REQUEST.md                 # 本请求（审核包根）
├── SHA256SUMS.txt                    # 根哈希：本文件 + DELIVERY/ 10 个文件（共 11 项）
├── SHA256SUMS_VERIFICATION.txt       # 根哈希复算记录
└── DELIVERY/
    ├── WO03-S0-01-DSBIT-ADMIN-DATA-MODEL.md
    ├── WO03-S0-02-BUSINESS-API-GAP-ANALYSIS.md
    ├── WO03-S0-03-OAUTH-KEYCLOAK-INVENTORY.md
    ├── WO03-S0-04-MORRISHK-BFF-FRONTEND-INVENTORY.md
    ├── WO03-S0-05-D03-READ-QUERY-OPTIONS.md
    ├── WO03-S0-06-D15-BRANCH-BASELINE-COMPARISON.md
    ├── WO03-S0-07-R03-IMPLEMENTATION-MAPPING.md
    ├── WO03-S0-08-S0-EXECUTION-REPORT.md
    ├── SHA256SUMS                    # DELIVERY 内 9 个文件清单（8 报告 + REVIEW_REQUEST.md）
    └── REVIEW_REQUEST.md             # S0 交付请求
```

## 2. 请重点复核

1. **授权与只读边界**：S0 是否仅执行只读检查；是否未修改源码、数据库、OAuth/Keycloak、环境变量或部署；是否未执行 S1～S5、未决定 D-03/D-15/D-16。
2. **数据模型与实库证据**：Ds Bit Admin 源码/本地隔离测试库只读查询结果是否一致，特别是 PBK 列与部分唯一索引存在但无生成/回填、PBK 位于 identity、`ARCHIVED` 六值与缺 `is_archived`、`current_version_id` 指向 `REGISTERED`、PRIMARY 无唯一性、`unlink` 物理删除关联行。
3. **Business API 差距**：v4 单文档端点、认证与 400/401/403(a)/403(b) 错误现状，以及 API-01～API-04 全部未实现、500 空 body、404/503/504 缺失、v4/v1 隔离要求是否记录完整。
4. **OAuth/Keycloak 与 F-03**：静态配置/凭据保护、无 Secret/Token 泄露、运行态 Keycloak `BLOCKED/NOT_TESTED` 披露、F-03 可实现性与未来配置清单是否不越权。
5. **Morrishk 盘点**：foundation Provider fail-closed、前台调用链、缓存/Mode R 差距、rev1 旧 `pbk1_` 与 R03 `prd_` 冲突是否准确；是否未选择/切换 D-15。
6. **D-03 与 D-15 建议**：三方案比较是否覆盖要求，推荐 C/备选 A 的依据与前置是否充分；D-15 推荐 foundation 为规范基线、rev1 为参考的风险是否充分；两者是否仍保持 `OWNER_DECISION_REQUIRED`。
7. **R03 字段映射与哈希**：API-01～04 字段/排除项映射是否完整；`DELIVERY/SHA256SUMS` 与根 `SHA256SUMS.txt` 是否复算通过。

## 3. 主要结论摘要（详见 DELIVERY）

- Ds Bit 当前仅有 v4 `GET /product/read/{document_id}`；API-01～API-04 全部 `NOT_IMPLEMENTED`。
- `product_business_key` 列/部分唯一索引存在，但无生成器/回填，实值全空，且模型挂在 identity；与 D-02 产品级不可变要求有缺口。
- 本地实库存在 `current_version_id` 指向 `REGISTERED` 版本的数据；版本状态含 `ARCHIVED` 六值、无独立 `is_archived`；PRIMARY 无每产品唯一约束。
- Keycloak `127.0.0.1:8081` 不可达，Realm/Client/Scope/Token 运行态 `BLOCKED/NOT_TESTED`；无真实 Admin BFF Client/服务端 allowlist。
- Morrishk foundation 无真实 Ds Bit Provider/OAuth Client，非 mock fail-closed；rev1 使用旧 `pbk1_` 与 R03 冲突。
- D-03 推荐方案 C（备选 A，不推荐首期 B）；D-15 推荐 foundation 为规范基线（rev1 为参考）；均为建议，不构成 Owner 决定。

## 4. 已披露限制

- 本地 Keycloak 运行态未验证；`icpdf_wp02_test.product_read` schema 存在但只读角色无 `USAGE` 权限，表内容未读取（`BLOCKED/NOT_VERIFIED`）。
- 未找到 `dsbit_admin` 基础建表 SQL；基础结构以本地隔离测试库只读查询补充；生产/预发数据库未核验。
- 仅使用本地合成/固定样本，未启用真实业务数据（D-16 未决）。
- R03 实现验收矩阵 `NOT_EXECUTED`。
- R03 固定提交内合同文件仍保留历史 `NOT_FROZEN` 文字，已在 S0-07/S0-08 披露；状态以 Owner 合同冻结决策记录及 S0 授权单为准，未修改合同文本。

## 5. 请求结论

请独立复核人/Owner 审阅本审核包，确认 S0 只读盘点交付是否可接受，并对披露项、D-03/D-15 建议及后续授权请求给出独立意见。本请求不构成审核通过或任何实施批准。
