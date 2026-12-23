# 独立 Reviewer 复核请求：WO_OD_Q3A_04 / WO-04-R1 窄范围收尾（G4 生命周期闭合与包字节校验）

- **请求编号：** `REVIEW_REQ_OD_Q3A_04_R1_20261223`
- **请求日期：** 2026-12-23
- **工单：** `WO_OD_Q3A_04_ADMIN_API_HARDENING_20261223`
- **整改项：** `WO-04-R1`（仅限 G4 审计生命周期闭合、G4 最终状态重生成、审核包原始字节 SHA-256 核验；不另开大工单）
- **环境：** `ENV-Q3A-04-ISOLATED-01`
- **审核分支：** `review/20261223-od-q3a-04-implementation`（**未创建 PR**）
- **保留基线：** `dad92fa7a53cbb8e9dadd4bbb4e035548b98b359`（修订前）；`87dc34f8f0bb07b79b4a5832d98d93caafeb1f31`（R1 收尾前，本轮复核对象）
- **当前状态：** `WO_OD_Q3A_04: IN_PROGRESS`；`OWNER_IMPLEMENTATION_AUTHORIZATION: AUTHORIZED`（不扩大范围）；`REVIEWER_IMPLEMENTATION_EVIDENCE_REVIEW`：`87dc34f8` 为 `CHANGES_REQUIRED`（G1～G3 证据支持通过；G4 `PENDING_REMEDIATION`），R1 收尾提交为 `PENDING`
- **期望 Reviewer 结论：** 确认 G4 闭合是否成立、53 项原始字节 SHA-256 是否由 Reviewer 独立核验通过，并给出 `PASS` 或仍需整改的具体项

## 1. 提交文件与 SHA-256（R1 收尾版）

| 文件 | SHA-256 |
|---|---|
| `WO_OD_Q3A_04_ADMIN_API_HARDENING_20261223.md` | `AAD0B23E502663AEBC3E4585FF1308CE9AC485E8CBB7C8BC942359AE22D3A394` |
| `OWNER_IMPLEMENTATION_AUTHORIZATION_OD_Q3A_04_20261223.md` | `7FD974AAADC44C3B2D6C5F65F5BADD10221242E12F6EC6E4C58ABEB64F1F8DD0` |
| `WO_OD_Q3A_04_ENV_PREP_AND_VERIFICATION_REPORT_20261223.md` | `C99C2FB2DE9D81870E7305B8A1AC7986A39CFCB32625BCB5498C7A33AD85E9A4` |
| `WO_OD_Q3A_04_R1_EVIDENCE_20261223.zip` | `16FABC6ED684A9895F2938489DCF39245AFCF029877D1D3BDA4501ACB9E4268C` |
| `evidence/SHA256SUMS.txt`（包内，27 项） | `53B9EE98213FCD952A9AE2F76FB9DEAE6411951F2FD2D715D7DCF5278BE83BB1` |
| `evidence/g4/g4_final_state.txt` | `82F3E5941C6D828A2B775F851B1AA6CF7AD0A5D029CBCB62E7B5631F9195391D` |
| `evidence/g4/g4_recovery_report.txt` | `1197A25A698C36E09E92A91483462D1D7EAABF709B6AA654CC24993FB73A162D` |

审核分包根目录：`reviewer_packets/20261223_OD_Q3A_04_IMPLEMENTATION_EVIDENCE_REVIEW/`。仍为 53 项（`.gitattributes`、`BUNDLE_SHA256SUMS.txt`、4 份文档、R1 zip、`evidence/` 28 项（27 个证据文件 + 清单）、`scripts/` 11 项、`src/` 5 项、`config/` 2 项）；`PACKET_SHA256SUMS.txt` 已重算。相对 `87dc34f8`，本轮只替换 R1 zip、更新报告/请求/工单/授权记录、更新 2 个 G4 证据及 3 个清单；**未改代理、sink、certtool 源码或配置/脚本**。

## 2. WO-04-R1 实际整改内容

### 2.1 G4：闭合 F3 `dangling_pre`

- 问题请求：`70932675f81a72fe`，pre 记录为 audit seq 207（`phase=pre, decision=allow, reason=key-custodian-policy-match, method=POST, path=/admin/keys/hydra.openid.id-token`）。
- 故障事实：F3 期间 audit sink 被 `SIGSTOP`，代理 2s 确认超时后返回 503 `audit_unavailable`，未调用 Hydra 后端，DB 为 0；sink 恢复后 pre 记录落盘；重启时记录 `RECOVERY_GAP` 并发出 Owner `recovery_gap` 告警。
- 收尾操作：2026-12-23 15:25:52（Asia/Shanghai），在恢复后的审计链上，由 root 经 audit sink Unix socket `append` 协议追加终结记录（未直接改写文件、未修改 seq 207、未重启服务、未调用代理/后端）。
- seq 218 记录关键字段：
  - `phase=result`、`decision=deny`、`reason=audit_ack_timeout_before_backend_dispatch`、`status=503`
  - `event_id=70932675f81a72fe`、`request_id=70932675f81a72fe`、`original_pre_seq=207`、`reconciled=true`
  - `closure_scope=WO-04-R1`、`closure_source=post_recovery_manual_reconciliation_via_audit_sink`、`closure_actor=root`
  - `prev_hash=77b6014785131d391c362f204b5cd47e38b6eac3b874c6c4961f08d35258f466`
  - `hash=89ebedf1e70e062187fde928c5a0a7e64526f75eea3a524c2d7adf5b5ecd4bfe`
- 追加前后：
  - 追加前：`lines=217, seq=217, integrity_ok=true, dangling_pre=["70932675f81a72fe"]`
  - sink 响应：`{"ok":true,"seq":218,"hash":"89ebedf1e70e062187fde928c5a0a7e64526f75eea3a524c2d7adf5b5ecd4bfe"}`
  - 追加后：`lines=218, seq=218, integrity_ok=true`，`dangling_pre=[]`（空列表在 JSON 中按 `omitempty` 省略），`audit_seq_contiguous_after_closure=True`，`missing_seq=[]`
- 原始事实保留：seq 207 pre 未改；F3 超时 503 记录保留；代理日志 `RECOVERY_GAP dangling_pre=70932675f81a72fe` 保留；Owner `recovery_gap` 告警（owner seq 134、140）保留；Owner 行数维持 144、hash `c032d43eb8555e5fb2bc6e2123073213fcfb7714d02474ddfb09c08a6f1b85ab`。
- 如实披露：该终结记录是恢复后 root 经 sink 追加的对账/终结记录，不是超时代理请求自身写出；`closure_source` 与 `closure_actor` 已写入记录。
- 证据：`evidence/g4/g4_recovery_report.txt` 保留原报告并追加 `=== post-recovery audit lifecycle closure (WO-04-R1) ===` addendum；`evidence/g4/g4_final_state.txt` 已更新为 218 行、hash `89eb...`、`dangling_pre=[]`、DB `hydra_jwk=0 hydra_client=0`、runtime scans 0、无新代理请求。

### 2.2 清单与包

- `evidence/SHA256SUMS.txt`：27 项重算并更新（SHA-256 `53B9EE...`）。
- `WO_OD_Q3A_04_R1_EVIDENCE_20261223.zip`：46 个文件（45 个内容文件 + `BUNDLE_SHA256SUMS.txt`；`BUNDLE_SHA256SUMS.txt` 列 45 项，不包含自身），SHA-256 `16FABC6E...`；`evidence/` 内含更新后的 2 个 G4 文件和证据清单。
- `PACKET_SHA256SUMS.txt`：53 项重算；审核包内不再保留旧 `WO_OD_Q3A_04_REVISION_EVIDENCE_20261223.zip`（已由 R1 zip 替换），旧版在 `87dc34f8` 与 `dad92fa` 历史中完整保留。

### 2.3 执行侧本地字节重算（非独立核验）

- `PACKET_SHA256SUMS.txt` 53 项：逐文件原始字节重算，0 不一致。
- `BUNDLE_SHA256SUMS.txt` 45 项：逐文件原始字节重算，0 不一致；R1 zip 46 项（含清单）与清单一致。
- `evidence/SHA256SUMS.txt` 27 项：逐文件原始字节重算，0 不一致。
- 以上由执行侧在 Windows 工作副本完成，仅证明当前材料自洽；**独立字节级核验仍须由 Reviewer 重新计算全部 53 项后给出结论**。

## 3. 边界与未变更事项

- **审计不是 WORM：** 继续维持独立 UID append-only sink + `O_APPEND` + `fsync` + SHA-256 链 + 权限隔离的披露；不要求 WO-04 临时建设内核 WORM。root/主机管理员是信任根。
- **Owner 告警不是生产通知系统：** 实验室接收端点/ack 仅作隔离实验室技术验证，生产邮件、短信、工单、双人审批不并入本轮。
- **后续注意事项（不并入本轮）：** Go 代理仅清洗 Hydra key 创建响应；client-admin 创建/更新客户端响应可能回显 `client_secret`（Hydra 文档提示），待 WO-04 收尾后由 Owner 单独决定授权角色、一次性凭据交付与日志保护规则；本轮未修改该行为。
- **不扩大授权：** 未执行生产部署、生产密钥、KMS/HSM、Q5/Q8c、正式登记变更或 `T-12`；`T-12` 保持 `NOT_RUN / EXTERNAL_DEPENDENCY`。
- **未启动后续：** 未创建 PR，未启动 `WO_OD_Q3A_05`/`WO_OD_Q3A_06`；未修改冻结设计 `OD_Q3A_03_ADMIN_API_AND_KEY_MANAGEMENT_DESIGN_20261223.md`（`BE349C705780EE015E16E45E4705D85D1BAC6FCFF203497BD52F6E0F390DFDD3`）或 `OWNER_DECISION_OD_Q3A_03_20261223.md`（`27F3F9BC14778A0C4E2AB7011E440F78901002198DA7B797A76817D34EAA5062`）。

## 4. 请求 Reviewer 输出的检查项

1. R1 提交相对 `87dc34f8` 的差异是否严格限于 WO-04-R1 范围；
2. F3 终结记录是否有效闭合 `dangling_pre`，同时保留原 F3 故障、恢复日志与 Owner 告警事实；`integrity_ok=true`、`dangling_pre=[]`、seq 1–218 连续；
3. 审核包 53 项原始字节 SHA-256 的**独立**重算结果（执行侧本地结果仅供对照）；
4. `G4` 是否可关闭，`G1`～`G3` 是否按“证据支持通过（未环境复测）”汇总；
5. 明确 `T-12: NOT_RUN / EXTERNAL_DEPENDENCY`、`WO_OD_Q3A_05: NOT_ISSUED`、生产/KMS/HSM/Q5/Q8c/正式登记 `NOT_GRANTED`、无 PR；
6. 给出最终 `REVIEWER_IMPLEMENTATION_EVIDENCE_REVIEW` 建议（`PASS` / 仍需整改项）及是否可提交 Owner 收尾决策。

> 在 Reviewer 出具新结论前，状态保持 `WO_OD_Q3A_04: IN_PROGRESS`、`REVIEWER_IMPLEMENTATION_EVIDENCE_REVIEW: PENDING`、`G4: 待独立复核`；本请求不授予生产、KMS/HSM、Q5/Q8c、WO-05 或正式登记变更授权。