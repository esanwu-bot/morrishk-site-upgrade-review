# REVIEW_REQUEST — Morrishk 独立站第一阶段开发实施工单（Planning Only）

| 项 | 值 |
|---|---|
| 文档状态 | `DRAFT_PENDING_OWNER_ACCEPTANCE` |
| 复核状态 | `SUBMITTED_FOR_INDEPENDENT_REVIEW` |
| 任务编号 | `WO-MORRISHK-SITE-PLANNING-01` |
| 送审对象 | `WO-MORRISHK-SITE-FOUNDATION-01` 及三份支撑文档 |
| 送审分支 | `review/20261225-morrishk-site-foundation-plan` |
| 送审标签 | `morrishk-site-foundation-v0.1-review` |
| 分支基线 | `main` / `acab0473d64dd5a4e9eac621625e04de16924584` |
| 应用代码基线 | `morrishk-site` / `phase2/runtime-api-readiness-20261125` / `ca9a5615fe24c5882eae6e8286b0073e8afe4524` |
| Ds Bit 代码参考基线 | `icpdf-extractor` / `96ec641547880910ec3989c3f797d666291e0067`；仅作现状证据，不是联调基线 |
| 上游契约 | product.read v4 `CONTRACT_FROZEN`，文本 SHA-256 `ac0750604f3efec51c7f4f8f9b908c3a3ad297f76a4809e0aa2ab9cf08199171` |
| Owner 接受 | `PENDING` |
| Reviewer 结论 | `PENDING` |
| 开发/实施授权 | `NOT_GRANTED` |
| 真实 Ds Bit 联调 | `NOT_AUTHORIZED` |
| 生产部署 | `NOT_AUTHORIZED` |

## 1. 送审目的

请 Owner 指定的独立 Reviewer 对本 Planning Only 交付包做技术复核，判断：

1. 仓库现状描述是否有代码/配置依据，是否把“已有代码、既有决策、未实现内容、未授权事项”混写。
2. 正式开发工单是否可执行、可验收，并能在不依赖真实 Ds Bit、生产数据库或真实凭证的情况下完成 Mock 双闭环。
3. 发布过滤、身份字段映射、单文档读取与列表/搜索边界是否正确。
4. Ds Bit Client、OAuth2 Client Credentials、缓存、超时、重试、错误和日志预留是否充分且没有暗中形成真实联调。
5. 自动化测试和人工验收是否覆盖正常、待确认、空结果、认证/权限/服务异常及敏感信息边界。
6. 待 Owner 决策事项是否完整，工单是否自行替代 Owner 作了业务或授权决定。

**本次不请求：**批准开发、授权真实 Ds Bit 联调、签发凭证、运行测试/应用、连接数据库、创建 PR、合并或生产部署。

## 2. 复核文件与用途

| 文件 | 用途 |
|---|---|
| `WO-MORRISHK-SITE-FOUNDATION-01.md` | 正式开发实施工单草案：范围、架构、任务拆分、验收和授权门槛 |
| `MORRISHK_SITE_CURRENT_STATE.md` | 应用仓库现状、复用点和代码/配置依据 |
| `MORRISHK_DS_BIT_INTEGRATION_GAP.md` | product.read v4、对接缺口、错误语义和真实联调准入条件 |
| `REVIEW_NOTES.md` | OD-MSF-01～12、技术风险和 Reviewer 重点 |
| `SHA256SUMS.txt` | 覆盖本包除自身之外的五份文件 |
| `REVIEW_REQUEST.md` | 本复核请求、核验步骤和复核边界 |

原四份正文从 Handler 独立交付目录按字节复制，未改写。原 `SHA256SUMS.txt` 在加入本请求后重新生成，因此本包的清单哈希与独立交付版本不同；四份正文哈希不变。

## 3. 建议 Reviewer 重点回答

1. 当前事实是否足以支持“复用 Next.js 页面、补齐 Yii2 API/Provider”的范围判断？是否存在遗漏的既有实现或重复建设？
2. `API_MODE` 与 `PRODUCT_DATA_PROVIDER` 的双开关是否足以避免“真实 Yii2 = 真实 Ds Bit”的误解？真实配置缺失时 fail-closed 是否明确？
3. 双 CONFIRMED + 非空 uid/pbk1 的技术前置是否正确？在 lifecycle_status 缺失时，是否仍有任何路径可能把待确认数据公开？
4. 现有 `ModelSummary.status`、`Stock.lifecycle` 与 Ds Bit 身份/生命周期语义是否已充分隔离？
5. 单文档 `product.read` 与列表/搜索的矛盾是否处理正确？是否需要补充投影、定位或多文档要求？
6. 400/401/403、404/422/500、超时、非法 JSON、缓存失效、stale 数据和 Correlation ID 处理是否安全且可测试？
7. PHP 7.4、Node 22.22.2、现有测试依赖下，任务拆分与验收标准是否可执行？是否有需要新增依赖或先决决策的项目被遗漏？
8. 是否存在越权、过度设计、范围膨胀或需要 `CHANGES_REQUIRED` 的问题？

请给出 `PASS`、`PASS_WITH_DISCLOSURE`、`CHANGES_REQUIRED` 或 `NOT_ACCEPTED`，并列出具体文件/行号、问题级别、依据和所需修订。Reviewer 结论不等于 Owner 接受或授权。

## 4. 版本与完整性核验

```bash
# 分支与固定提交
git ls-remote https://github.com/esanwu-bot/morrishk-site-upgrade-review.git \
  refs/heads/review/20261225-morrishk-site-foundation-plan

# 在该固定 commit 中检查
git ls-tree -r HEAD -- reviewer_packets/20261225_MORRISHK_SITE_FOUNDATION_PLAN

# 清单校验（不包含清单自身）
cd reviewer_packets/20261225_MORRISHK_SITE_FOUNDATION_PLAN
sha256sum -c SHA256SUMS.txt
```

四份正文的固定 SHA-256：

| 文件 | SHA-256 |
|---|---|
| `WO-MORRISHK-SITE-FOUNDATION-01.md` | `cf20989d2daed499a66d1fcbfd39a5329547b14aea69c11af41bdde16620967c` |
| `MORRISHK_SITE_CURRENT_STATE.md` | `27aa3aef8d04f7ac2302d967c90089ae31ae1f7269f2347ef161fc764dade45f` |
| `MORRISHK_DS_BIT_INTEGRATION_GAP.md` | `96fbcc0a9110047799fee5bad3967fd45856d0355fa29b8c822b807cd1040ff7` |
| `REVIEW_NOTES.md` | `3205d22767bb346413a929eed5cfdb067dbb717d74b43eb00e99a26452c5b893` |

## 5. 已披露限制

- 本轮未运行应用测试、构建或数据库迁移，不能把文档中的验收标准写成已通过。
- Ds Bit WP-04 交付包仍标注待独立复核，且有未提交测试修改；本送审不将其作为已验收上游基线。
- v4 文本存在历史“草案/DRAFT”措辞；本包按独立 Owner 冻结决定和固定 SHA-256 采用 v4，不修改原文。
- AS/token endpoint/issuer、凭证保管、ACTIVE 发布来源、Display Data、多文档选择和投影同步仍待 Owner 决策。
- 本次送审仅新增文档，不修改应用仓库、不触发任何实际开发或外部联调。

## 6. 回执建议

请 Reviewer 将原始回复交由 Owner 或 Handler 原样保存，并至少包含：

- 复核的仓库、分支、固定 commit 和 tag；
- 实际读取的文件及 SHA-256 核验范围；
- 各项结论、发现、严重级别、文件/行号和修订要求；
- 未检查范围和证据限制；
- 明确“Reviewer 结论不构成 Owner 验收、开发授权或真实联调授权”。

```text
REVIEW_STATUS: SUBMITTED_FOR_INDEPENDENT_REVIEW
REVIEWER_DECISION: PENDING
OWNER_ACCEPTANCE: PENDING
IMPLEMENTATION_AUTHORIZATION: NOT_GRANTED
DSBIT_LIVE_INTEGRATION: NOT_AUTHORIZED
PRODUCTION_DEPLOYMENT: NOT_AUTHORIZED
```
