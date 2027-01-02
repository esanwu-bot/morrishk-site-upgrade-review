# DOUBAO SHA256 VERIFICATION SCOPE CLARIFICATION

- 归档工单：`WO-MORRISHK-DSBIT-P8-A1-PRECHECK-DOUBAO-CLARIFICATION-ARCHIVE-01`
- 所属审核包：`WO-MORRISHK-DSBIT-P8-A1-RECOVERY-PRECHECK-01`
- 性质：审核包补充证据（文档归档）；不改变原 A1 `BLOCKED` 结论
- 来源：Doubao 提供的《原始交付包 SHA256 核验口径针对性说明》
- 归档日期：2027-01-02（Asia/Shanghai）

## 1. 核验对象

- 原始核验目录：`C:\Users\Administrator\Doubao\chats\2026-12-22\new-chat\DsBit-Keycloak-Local`
- Git HEAD：`abae2188601660bea2aa4eb02db6931755f76ee1`
- 清单：`SHA256SUMS.txt` 共 **39 项**

## 2. 核验口径与结果

| 项目 | 内容/状态 |
|---|---|
| Doubao 此前实际复算 | 26 项；结果 26/26 一致；状态 **`CONFIRMED / 26_OF_26_MATCH`** |
| 其余 13 项 | 均属于 `SHA256SUMS.txt` 清单条目；具体路径和类型以 Doubao 本次说明为准（本归档不重新列出或读取敏感候选路径）；此前未读取、未计算 SHA-256 |
| 13 项独立哈希及处理方式 | 对 13 项是否仅执行 hash-only、是否未解析或输出文件内容，当前没有独立命令日志；状态保持 **`NOT_VERIFIED`** |
| TRAE 报告的 39/39 | 属执行方报告结果；状态 **`REPORTED`**（不作为 Doubao 已独立复算确认的结论） |
| 核验对象一致性 | 两次核验针对同一目录、同一 Git HEAD、同一份 `SHA256SUMS.txt`；结果差异源于核验策略（26 项复算与 39 项执行方报告的范围/处理方式差异） |
| F: Secret 与 H2 数据 | `F:\DsBit-Keycloak\secrets\local-secrets.env` 与 H2 数据文件不属于这 39 项；Doubao 本次说明未重新读取其内容；状态 **`NOT_VERIFIED`** |

## 3. 状态口径汇总

| 事项 | 状态 |
|---|---|
| 26 项复算 | `CONFIRMED / 26_OF_26_MATCH` |
| TRAE 39/39 | `REPORTED` |
| 13 项独立哈希及处理方式 | `NOT_VERIFIED` |
| F: Secret / H2 内容 | 未读取，`NOT_VERIFIED` |
| A1 实际恢复 | `BLOCKED / NOT_GRANTED` |
| P9 | `NOT_GRANTED` |

## 4. 归档边界说明

- 本文件仅记录 Doubao 对 SHA256 核验口径的说明并归档为补充证据；
- 本次归档未重新读取或计算那 13 个敏感候选文件的哈希，未读取 Secret、H2、Token、JWT、JWKS 或证据文件内容；
- 未执行任何 Keycloak 脚本，未启停服务，未修改 F:/E:/H:、业务代码或 xgPmSys；
- 本补充说明不构成 A1 前置风险已修复，不改变原 A1 的 `BLOCKED` 结论，也不构成恢复实施或 P9 授权。
