# IQ-10 / IQ-22 原始证据与脱敏审核副本登记表（T02 空白模板）

- **状态：** `BLANK_TEMPLATE_PENDING_EVIDENCE_COLLECTION`
- **日期：** 2026-12-24（Asia/Shanghai）
- **对应子工单：** `WO-IQ10-IQ22-SELF-VERIFICATION-T02`（`OWNER_ACCEPTED`，基线 `c3b53b0`；由 `wuxiaoxian` 本人提交证据后使用）
- **证据管理规则：** `TWO_LAYER_RAW_LOCAL_REVIEW_REDACTED`（原始证据仅保存在本地受控目录；审核仓库只提交脱敏副本）
- **用途：** 为 IQ-10 / IQ-22 的 14 项确认材料登记证据编号、来源、采集信息、适用环境、原始文件 SHA-256、脱敏审核副本 SHA-256 及脱敏说明，供独立 Reviewer 核验。

## 1. 两层存放结构

### 1.1 A. 本地受控原始证据区（不进入审核仓库）

根目录：`E:\project-evidence\dsbit\IQ10-IQ22\`（位于项目工作区和审核仓库之外；首次采集前如调整由 Owner 确认）

```text
E:\project-evidence\dsbit\IQ10-IQ22\
├── IQ10\
│   ├── IQ10-01\
│   ├── IQ10-02\
│   ├── IQ10-03\
│   ├── IQ10-04\
│   ├── IQ10-05\
│   ├── IQ10-06\
│   └── IQ10-07\
├── IQ22\
│   ├── IQ22-01\
│   ├── IQ22-02\
│   ├── IQ22-03\
│   ├── IQ22-04\
│   ├── IQ22-05\
│   ├── IQ22-06\
│   └── IQ22-07\
├── CONFIRMATIONS\
└── EVIDENCE_REGISTER_PRIVATE.md
```

- 保存原始导出、完整配置、系统查询结果及必要的内部记录；
- 目录应限制访问，所在磁盘建议启用加密；
- 本目录中的原始证据及私有登记表均不提交审核仓库，也不推送到 GitHub。

### 1.2 B. 审核仓库中的脱敏证据区

路径：`reviewer_packets/20261224_IQ10_IQ22_EVIDENCE_REVIEW/`

```text
reviewer_packets/20261224_IQ10_IQ22_EVIDENCE_REVIEW/
├── IQ10/
├── IQ22/
├── CONFIRMATIONS/
├── EVIDENCE_REGISTER.md
└── SHA256SUMS.txt
```

仅存放 Reviewer 判断技术事实所需的最小必要材料，例如：

- 脱敏后的 DNS 查询结果和配置导出；
- Keycloak 实例及数据库隔离情况说明；
- TLS 证书公有信息、有效期和检测结果；
- 网络入口、白名单及限流配置摘要；
- 责任人本人的核实记录。

## 2. 不得进入审核仓库的内容

以下内容不得提交到审核仓库，原则上也不需要提供给执行侧或 Reviewer：

- TLS 私钥、JWT 签名私钥；
- `client_secret`、Token、密码；
- 数据库连接凭据；
- 可用于访问管理后台的会话信息；
- 包含无关个人信息或敏感网络信息的完整配置。

如证据必须依赖上述敏感内容才能验证，应提供脱敏后的配置结构、公开密钥或验证结果，而不是秘密本身。

## 3. 证据登记表

| Evidence ID | Item ID | 原始文件名 | Source | Environment | Collected At | Collector | Original SHA-256 | Review Copy SHA-256 | Redaction | 私有原件位置 / 引用 | 支持的确认内容 | 备注 |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
| `EV-IQ10-XX-001`（示例占位，未登记） |  |  |  |  |  |  |  |  |  |  |  |  |

字段说明：

- `Original SHA-256`：本地受控原始文件的哈希，在脱敏前计算；
- `Review Copy SHA-256`：提交到审核仓库的脱敏副本哈希；
- 原始文件与脱敏副本分别计算哈希；两者不同是正常的，不得把脱敏副本哈希冒充原始证据哈希；
- 无原始证据时，在确认表和登记表中明确标记 `EVIDENCE_MISSING`，不得以文字声明代替。

## 4. 登记规则

1. 每份证据分配唯一 Evidence ID，格式为 `EV-<ItemID>-<三位序号>`，例如 `EV-IQ10-02-001`；
2. 原始证据只保存在本地受控目录；审核仓库只提交脱敏副本，且以最小必要为原则；
3. 每条登记至少记录：Evidence ID、Item ID、Source、Environment、Collected At、Collector、Original SHA-256、Review Copy SHA-256、Redaction、私有原件位置 / 引用；
4. 优先使用原始导出文件、配置记录、系统查询结果；截图仅作辅助证据，须保留来源、时间、系统名称和操作人；
5. 适用于多个环境的证据须在备注中说明环境差异；不得用环境 A 的证据推定环境 B 已配置；
6. 涉及敏感信息的证据必须脱敏；第 2 节所列内容不得进入审核仓库；
7. 无法提供原始证据的事项明确标记 `EVIDENCE_MISSING`，不得以文字声明代替；
8. 确认签字与技术证据分开管理：签字仅证明确认人作出声明，不自动证明技术事实正确，仍须由 Reviewer 核验证据；
9. 未实际核验的内容不得登记为已核验证据，`DESIGN_ONLY` 材料须注明仅为设计文档；`NOT_IMPLEMENTED` 项须如实记录实际状态，不得填写为 `CONFIRMED`；
10. 原始文件修改后重新计算 `Original SHA-256`；脱敏副本修改后重新计算 `Review Copy SHA-256` 并更新审核仓库 `SHA256SUMS.txt`；
11. `EVIDENCE_REGISTER_PRIVATE.md` 仅保存在本地受控目录；审核仓库中的 `EVIDENCE_REGISTER.md` 仅记录脱敏副本及必要的脱敏说明；
12. 本登记表仅由执行侧依据 `wuxiaoxian` 本人提供或确认的材料整理，执行侧不得补写、推测或代填未提供的事实。

## 5. 建议执行顺序

1. 确认并建立本地原始证据目录 `E:\project-evidence\dsbit\IQ10-IQ22\` 与审核仓库脱敏目录 `reviewer_packets/20261224_IQ10_IQ22_EVIDENCE_REVIEW/`；
2. 先做 IQ-10，再做 IQ-22；
3. 每核实一项，在确认表中记录实际状态与确认依据；尚未部署的直接标记 `NOT_IMPLEMENTED`；
4. 每项有证据就建立 Evidence ID；没有证据就标记 `EVIDENCE_MISSING`；
5. 汇总脱敏副本、证据登记表和 SHA-256 清单，提交独立 Reviewer 只读复核；
6. 不新增工单，不增加审批层。

## 6. 当前记录

```text
T02_WORK_ORDER = OWNER_ACCEPTED
EVIDENCE_MANAGEMENT = TWO_LAYER_RAW_LOCAL_REVIEW_REDACTED
RAW_EVIDENCE_ROOT = E:\project-evidence\dsbit\IQ10-IQ22\ (local only; not in review repo)
REVIEW_COPY_ROOT = reviewer_packets/20261224_IQ10_IQ22_EVIDENCE_REVIEW/
LOCAL_PROTECTION = ACL_RESTRICTED (current account + SYSTEM) + EFS_ENABLED (AES-256)
VOLUME_ENCRYPTION = BITLOCKER_OFF (no TPM; directory-level EFS used)
CLOUD_SYNC_OR_SHARE = NONE_DETECTED (no active sync process/service; no SMB share covering E:)
IQ10-01 = OWNER_SELF_REPORTED (not evidence-verified; subdomain DNS config NOT_VERIFIED)
IQ10-01_EVIDENCE = EVIDENCE_MISSING
T02_EXECUTION_STATUS = PAUSED_BY_OWNER (2026-12-24; priority shifted to WP-02 implementation authorization)
RAW_EVIDENCE_RECORDS = 0
REVIEW_COPY_RECORDS = 0
EVIDENCE_RECORDS = 0
EVIDENCE_VERIFIED = 0
EVIDENCE_MISSING = NOT_ASSESSED (remaining items pending self-verification)
OPS_SECURITY_CONFIRMED = 0 / 14
PENDING_CONFIRMATION = 14
```

- **IQ10-01（Owner 自述，非独立核验）：** `0668xgwl.com` 由 `wuxiaoxian` 在阿里云注册；DNS 解析由 `wuxiaoxian` 登录阿里云平台自行管理。尚未实际核实子域解析配置，不记为已完成，原始证据状态 `EVIDENCE_MISSING`。
- **T02 执行状态：** Owner 决定暂停逐项证据收集，优先转向 WP-02 `product.read` 真实可运行实现与实施授权范围确认；恢复时间由 Owner 另行指示，暂停不改变 14 项 `PENDING_CONFIRMATION` 与 IQ-10 / IQ-22 `OPEN` 状态。

> 本表当前为空白模板。T02 已获 Owner 接受（`OWNER_ACCEPTED`，基线 `c3b53b0`），两层证据存放规则已明确；待 `wuxiaoxian` 本人收集并提交证据后，由执行侧据实登记，并提交独立 Reviewer 只读复核。