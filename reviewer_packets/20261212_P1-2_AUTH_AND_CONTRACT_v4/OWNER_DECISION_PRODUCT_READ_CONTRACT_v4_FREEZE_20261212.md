# Owner Decision：product.read 契约 v4 冻结

| 字段 | 内容 |
|---|---|
| 裁定对象 | `PRODUCT_READ_CONTRACT_DRAFT_v4_20261212.md`（修订版 v4-r4） |
| 冻结文本 SHA-256 | `ac0750604f3efec51c7f4f8f9b908c3a3ad297f76a4809e0aa2ab9cf08199171`（写入冻结状态之后的文件） |
| 裁定人 | Owner |
| 裁定时间 | 2026-12-12 11:11（对话记录） |
| 裁定结果 | **v4 = CONTRACT_FROZEN** |
| 整理方 | Local Handler（AWS Quick）。本文件只转录裁定，不另作裁定；如与 Owner 原始裁定有出入，以原始裁定为准 |

## 一、复核依据
- Reviewer 共做了四轮定点复核（v4、r1、r2、r3）。对 r3 的结论是"没有发现需要重新设计契约的实质性问题"，只提了两处文字修改，r4 已经全部落实。
- **r4 的两处文字修改，Reviewer 没有再做最终确认。** Owner 选择直接冻结。本记录如实写明这一点：Reviewer 并没有出具"v4 文本复核通过"的最终意见。

## 二、冻结的范围
1. 200 响应：与 v3 相同。
2. 400 `INVALID_REQUEST`：只用于认证请求格式错误，具体见 §2.6 和 §2.7。
3. 401：分为 `MISSING_CREDENTIALS` 和 `INVALID_TOKEN` 两种。
4. 403：分为 (a) scope 不足和 (b) D-28 资源层拒绝两种，响应体都是 `FORBIDDEN`。
5. `WWW-Authenticate`：realm 固定为 `dsbit-business-api`。error 和 error_description 都是固定常量，编码约束见 §2.5。
6. 规范性约束（§3）和验收要求 AC-1 到 AC-12（§4）。

## 三、与 v3 的关系
- v3（`cd120ef` / `f1626dc`）**原样保留，不覆盖**。从本裁定开始，product.read 的**现行契约是 v4**。
- 现有代码（icpdf-extractor `2a18577`）是按 v3 实现的，没有接入认证，不会返回 400 或 401。v4 冻结**不要求**也**不授权**修改代码。

## 四、本裁定不构成的事项
1. Q8 认证代码实现的授权；
2. AS 的选型、实现或部署，凭证签发，client 注册，Token 存储；
3. 对 Q2–Q5、Q9、Q10c（issuer）、Q10d（Token 校验方式）、Q11、Q12 的裁定；
4. 任何 scope 的授予。Q10b 只是确定了 audience 标识；
5. 存储授权的变化（仍然只限阶段 A，`1b1a7aa`），以及 DDL、数据库连接、迁移、部署、对外暴露、Morrishk 的实际调用；
6. 五道 Gate 中 `CONTRACT_FROZEN` 总闸的通过。本次冻结的只是单一 API 契约。

## 五、治理状态
| 项目 | 状态 |
|---|---|
| product.read 契约 v4 | **CONTRACT_FROZEN（现行）** |
| product.read 契约 v3 | 已被 v4 取代，保留原文 |
| PRODUCT_READ_API_IMPLEMENTATION | AUTHORIZED（`8539f81`，只限编写代码）。**它是否覆盖按 v4 接入认证，属于 Q8，仍待决** |
| P1-2 Q1 / Q10a / Q10b | OWNER_DECIDED |
| P1-2 其他 Q | OPEN |
| P1-3 D-15 审计 | 未实现 |
| STORAGE_AUTHORIZATION | AUTHORIZED（仅阶段 A） |
