# IQ-10 / IQ-22 原始证据登记表（T02 空白模板）

- **状态：** `BLANK_TEMPLATE_PENDING_EVIDENCE_COLLECTION`
- **日期：** 2026-12-24（Asia/Shanghai）
- **对应子工单：** `WO-IQ10-IQ22-SELF-VERIFICATION-T02`（`OWNER_ACCEPTED`，基线 `c3b53b0`；由 `wuxiaoxian` 本人提交证据后使用）
- **用途：** 为 IQ-10 / IQ-22 的 14 项确认材料登记原始证据编号、来源、采集信息、适用环境和 SHA-256，供独立 Reviewer 核验。

## 1. 建议目录结构

```text
IQ10_IQ22_EVIDENCE/
├── IQ10/
│   ├── IQ10-01/
│   ├── IQ10-02/
│   ├── IQ10-03/
│   ├── IQ10-04/
│   ├── IQ10-05/
│   ├── IQ10-06/
│   └── IQ10-07/
├── IQ22/
│   ├── IQ22-01/
│   ├── IQ22-02/
│   ├── IQ22-03/
│   ├── IQ22-04/
│   ├── IQ22-05/
│   ├── IQ22-06/
│   └── IQ22-07/
├── CONFIRMATIONS/
├── EVIDENCE_REGISTER.md
└── SHA256SUMS.txt
```

> 含密钥、Token、密码、私钥或其他敏感信息的原始材料，应保存在受控位置，不得上传至普通审核仓库；确需提交复核的敏感材料，应先制作脱敏副本并说明脱敏方式。

## 2. 证据登记表

| Evidence ID | Item ID | 原始文件名 | 来源 / 系统 | 采集人 | 采集时间 | 适用环境 | SHA-256 | 脱敏状态 | 存储位置 / 受控引用 | 支持的确认内容 | 备注 |
|---|---|---|---|---|---|---|---|---|---|---|---|
| `EV-IQ10-XX-001`（示例占位，未登记） |  |  |  |  |  |  |  |  |  |  |  |

## 3. 登记规则

1. 每份证据分配唯一 Evidence ID，格式为 `EV-<ItemID>-<三位序号>`，例如 `EV-IQ10-02-001`；
2. 优先提交原始导出文件、配置记录、系统查询结果；截图仅作辅助证据，须保留来源、时间、系统名称和操作人；
3. 每份证据记录原始文件名、来源、采集人、采集时间、适用环境和 SHA-256；
4. 适用于多个环境的证据须在备注中说明环境差异；不得用环境 A 的证据推定环境 B 已配置；
5. 涉及敏感信息的证据必须脱敏；私钥、密码、Token、完整凭据等不得进入普通审核仓库；
6. 无法提供原始证据的事项在证据登记表和确认表中明确标记 `EVIDENCE_MISSING`，不得以文字声明代替；
7. 确认签字与技术证据分开管理：签字仅证明确认人作出声明，不自动证明技术事实正确，仍须由 Reviewer 核验原始证据；
8. 未实际核验的内容不得登记为已核验证据，`DESIGN_ONLY` 材料须注明仅为设计文档；
9. 证据文件发生任何修改后，重新计算 SHA-256 并更新 `SHA256SUMS.txt`；
10. 本登记表仅由执行侧依据 `wuxiaoxian` 本人提交的材料整理，执行侧不得补写、推测或代填未提供的事实。

## 4. 当前记录

```text
T02_WORK_ORDER = OWNER_ACCEPTED
EVIDENCE_RECORDS = 0
EVIDENCE_VERIFIED = 0
EVIDENCE_MISSING = NOT_ASSESSED (14 items pending self-verification)
OPS_SECURITY_CONFIRMED = 0 / 14
PENDING_CONFIRMATION = 14
```

> 本表当前为空白模板。T02 已获 Owner 接受（`OWNER_ACCEPTED`，基线 `c3b53b0`）；待 `wuxiaoxian` 本人收集并提交证据后，由执行侧据实登记，并提交独立 Reviewer 只读复核。