# WO_OD_Q3A_04 Final Candidate Manifest

- **关联工单：** `WO_OD_Q3A_04`
- **候选分支：** `review/20261223-od-q3a-04-final-candidate`
- **最终候选 commit：** 本分支 `HEAD`，即包含本清单的提交；确切 SHA 由交付消息与 Reviewer 请求通信记录给出，也可用 `git rev-parse HEAD` 在本分支解析
- **冻结设计基线 commit：** `8c2e2899c6c8da7d1f809ef9e12f12313c0d60ee`
- **设计文档 SHA-256：** `BE349C705780EE015E16E45E4705D85D1BAC6FCFF203497BD52F6E0F390DFDD3`
- **前序实施提交：** `9d855453348fa743203624f9679276ad26e23cea`
- **前序附件提交：** `fbd5debcc798090b6aa49e0a8dfff0a010fb403f`
- **候选包性质：** 文档与证据打包提交；相较 `9d855453348fa743203624f9679276ad26e23cea` 仅新增 `reviewer_uploads/` 附件和本候选目录文件，未修改源码、配置、测试、已有审核包文件或冻结设计

## 1. 候选证据包路径

### 1.1 主审核包

`reviewer_packets/20261223_OD_Q3A_04_IMPLEMENTATION_EVIDENCE_REVIEW/`

- 共 54 个文件：`PACKET_SHA256SUMS.txt` 列出的 53 项，加上 `PACKET_SHA256SUMS.txt` 自身。
- `PACKET_SHA256SUMS.txt` SHA-256：`5081CE9393681D27E8DFBAA54716E285E060327F13997DADED1BB9F707D09A4D`
- `WO_OD_Q3A_04_R1_EVIDENCE_20261223.zip`：87,184 字节，SHA-256 `16FABC6ED684A9895F2938489DCF39245AFCF029877D1D3BDA4501ACB9E4268C`
- `BUNDLE_SHA256SUMS.txt` SHA-256：`445F3E80C5E8DA33D4050EB52042F524DADA3F42250999E20E2A27848B0FE874`
- 主测试报告：`WO_OD_Q3A_04_ENV_PREP_AND_VERIFICATION_REPORT_20261223.md`（SHA-256 `C99C2FB2DE9D81870E7305B8A1AC7986A39CFCB32625BCB5498C7A33AD85E9A4`）
- 审核包清单与证据索引：`PACKET_SHA256SUMS.txt`、`evidence/SHA256SUMS.txt`、`BUNDLE_SHA256SUMS.txt`

### 1.2 R1 独立附件与审计链证据

`reviewer_uploads/20261223_OD_Q3A_04_R1/`

- 共 14 个文件，包含：
  - `WO_OD_Q3A_04_R1_EVIDENCE_20261223.zip`（87,184 字节，SHA-256 `16FABC6ED684A9895F2938489DCF39245AFCF029877D1D3BDA4501ACB9E4268C`）
  - `PACKET_SHA256SUMS.txt`（53 项）
  - `missing_six/`：六个历史缺失文件逐文件镜像及 `SIX_FILE_SHA256_VERIFICATION.txt`
  - `audit_chain/`：`audit_217_pre_closure.jsonl`、`seq218_record.jsonl`、`audit_218_reconstructed.jsonl`、`AUDIT_CHAIN_VERIFICATION.txt`

### 1.3 最终验收请求与候选清单

`reviewer_packets/20261223_OD_Q3A_04_FINAL_CANDIDATE/`

- `REVIEWER_REQUEST_WO_OD_Q3A_04_FINAL_ACCEPTANCE.md`
- `FINAL_CANDIDATE_MANIFEST.md`（本文件）
- `FINAL_CANDIDATE_PREFLIGHT_VERIFICATION.txt`
- `FINAL_CANDIDATE_SHA256SUMS.txt`（覆盖候选包内除自身以外的文件）

## 2. 文件完整性与清单核验

`FINAL_CANDIDATE_SHA256SUMS.txt` 按仓库根相对路径列出候选包内所有载荷文件（主审核包、R1 附件、本目录中的请求/清单/预检记录），并以 SHA-256 记录其原始字节值。`FINAL_CANDIDATE_PREFLIGHT_VERIFICATION.txt` 记录执行侧在 `fbd5debcc798090b6aa49e0a8dfff0a010fb403f` 证据基线上的预检结果；该预检不是独立 Reviewer 验收，也不替代 Reviewer 对最终候选 commit 的独立核验。

## 3. 已知边界与未验证事项

- **`FINAL_RUNTIME_AUDIT_JSONL: NOT_VERIFIED`**
  - 原因：后续会话环境中 `/var/lib/odq3a04/audit/audit.jsonl` 已不可取得；仓库与附件中仅有闭合前的原始 217 行备份 `audit_217_pre_closure.jsonl`（107,948 字节，SHA-256 `8F77750DBBE654495F20BC9D0F934E8DFF78466F839B62F85C0941E76BE5D6FC`）、640 字节 `seq218_record.jsonl`（SHA-256 `E3B370167AA8B4ED1F64D22757BC7C6729A11873F6992A84DA7E66F5C563FDBA`）以及由两者拼接得到的派生重建副本 `audit_218_reconstructed.jsonl`（108,588 字节，SHA-256 `F2870A00A1261EE46CB11552A2C3810D09B22CAFBD4D0EFC9477318403BF1816`）。
  - 派生重建副本支持复核内部哈希链一致性，但不得被表述或替代为最终运行态文件；WO-04 最终整体验收结论须由独立 Reviewer 对该限制如实判定。
- **seq218 闭合性质：** `closure_actor=root`、`closure_source=post_recovery_manual_reconciliation_via_audit_sink`，属于恢复后人工对账追加的终态记录，不是超时代理请求自动闭合，也不代表审计系统具备 WORM 或生产不可篡改能力。
- **授权边界：** 本候选提交本身不启动任何测试、不修改代码、不触碰生产资源、不发出 `WO_OD_Q3A_05`、不创建 PR；`WO_OD_Q3A_04` 仍为 `IN_PROGRESS`，独立整体验收仍为 `PENDING`，`WO_OD_Q3A_05` 仍为 `DRAFT` 且实施授权 `NOT_GRANTED`。

## 4. Reviewer 核验入口

- 仓库：`esanwu-bot/morrishk-site-upgrade-review`
- 分支：`review/20261223-od-q3a-04-final-candidate`
- 基线差异命令：`git diff 8c2e2899c6c8da7d1f809ef9e12f12313c0d60ee <final-candidate-commit>`
- 最终测试报告：`reviewer_packets/20261223_OD_Q3A_04_IMPLEMENTATION_EVIDENCE_REVIEW/WO_OD_Q3A_04_ENV_PREP_AND_VERIFICATION_REPORT_20261223.md`
- 最终证据索引：`reviewer_packets/20261223_OD_Q3A_04_IMPLEMENTATION_EVIDENCE_REVIEW/PACKET_SHA256SUMS.txt`
- 最终验收请求：`reviewer_packets/20261223_OD_Q3A_04_FINAL_CANDIDATE/REVIEWER_REQUEST_WO_OD_Q3A_04_FINAL_ACCEPTANCE.md`