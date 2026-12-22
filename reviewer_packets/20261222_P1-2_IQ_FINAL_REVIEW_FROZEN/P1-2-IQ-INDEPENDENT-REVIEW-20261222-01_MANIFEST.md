# 独立 Reviewer 最终验收冻结材料包

| 项 | 内容 |
|---|---|
| 关联工单 | `P1-2-IQ-INDEPENDENT-REVIEW-20261222-01` |
| 阶段 | 前置处理完成，冻结待独立 Reviewer 验收（非 Reviewer 结论） |
| 仓库现场 | `E:\workspace\.scratch\wo_iq_archive\repo` |
| 基线提交 | `77fe37499b9f867fcad1551f0516c8f2c10ea125` |
| 原始冻结 commit | `f4aa8b24d4af4360f53ca11f132dda5695f0fbc7`（保留为审查历史基线，不改写） |
| 前置处理日期 | `2026-12-22` |
| 本次允许修改 | `14_phase0_authority_adjudication/README.md` 第 133 行（§6 第 1 条）；`14_phase0_authority_adjudication/SHA256SUMS.txt` 中 `README.md` 对应 SHA256 |
| 补丁文件 | `E:\workspace\.scratch\wo_iq_archive\P1-2-IQ-INDEPENDENT-REVIEW-20261222-01.diff` |
| 补丁 SHA256 | `10a971e5e0f4bb53723f9757c35d58985eb4222ac114893d6d7fd0a7d07de74f` |
| 补丁行数 / 字节 | 695 行 / 68,072 字节 |

## 1. 本次前置修订

- `14_phase0_authority_adjudication/README.md` 第 133 行已改为：
  `- 不构成对任何分支、产品权威、分类权威、ID 规则或目标系统的批准（已正式登记的 IQ-01 / IQ-02 / IQ-13 / IQ-11 / IQ-21 及 IQ-12 的 Q2a/Q2c 子项除外，见 §7–§9；且仅限登记范围，不构成实施授权）。`
- `14_phase0_authority_adjudication/SHA256SUMS.txt` 首项已更新为：
  `0637a383e399ad8ffbd35bb03db7aa6bc40a6ce9c35ac2de8397b3475b8d8e8c *README.md`

## 2. 待审查文件清单与实测 SHA256

| 文件 | 状态 | 实测 SHA256 |
|---|---|---|
| `14_phase0_authority_adjudication/README.md` | 已修改（前置修订） | `0637a383e399ad8ffbd35bb03db7aa6bc40a6ce9c35ac2de8397b3475b8d8e8c` |
| `14_phase0_authority_adjudication/SHA256SUMS.txt` | 已修改（清单同步） | `1618226bba4c92b53cd31aefd20db25812cdcd4ae96decf90632e262bc1db0c8` |
| `14_phase0_authority_adjudication/DECISION_REGISTER.md` | 已修改 | `4f041b58f2a1bdf526f50ff9f2421797a02ebee5bf8b87276c6d9e3d178728db` |
| `14_phase0_authority_adjudication/PHASE0_OPEN_QUESTIONS_MATRIX.md` | 已修改 | `6f423e4f240e2ae20a55e52bd85d65df5e82ee582568c96227252fe362253d47` |
| `14_phase0_authority_adjudication/OWNER_DECISION_IQ11_IQ21_IQ12.md` | 新增（随冻结提交纳入） | `ce4b0cb1a31d04a2f99e04cac3554cd2ab57e8121a08c349f9908a41eb8946c3` |
| `12_dsbit_business_api_integration_design/INTEGRATION_OPEN_QUESTIONS.md` | 已修改 | `f2b3ca05c46952295965015382f0ec73f9c615af9c58788fa06f7149eea9f75d` |
| `12_dsbit_business_api_integration_design/README.md` | 已修改 | `520ca336c2853be544980a40bfcecb5abe9a67cc06ea5122bd0c3eec150d67a5` |
| `12_dsbit_business_api_integration_design/SHA256SUMS.txt` | 已修改 | `b2f95fc1659024b3d19c33e49ca52d12c12ce095072adfde27eeb6f39913398a` |
| `REGISTRATION_CHANGELOG.md` | 新增（随冻结提交纳入） | `197f96f7cc72d2ed2f2fc4112710e7cefd70ff131922a9bc0f4c53b38bc06718` |

## 3. 清单覆盖与校验（执行侧实测范围）

**校验执行方**：执行 Agent（非独立 Reviewer）。  
**校验现场**：原始工作区 `E:\workspace\.scratch\wo_iq_archive\repo`，验证时 HEAD 为原始冻结 commit `f4aa8b24d4af4360f53ca11f132dda5695f0fbc7`。  
**校验方法**：对 `SHA256SUMS.txt` 中每一行列出文件逐项运行 `Get-FileHash -Algorithm SHA256`，将实际字节哈希与清单期望值比较。  
**完整逐项日志**：`reviewer_packets/20261222_P1-2_IQ_FINAL_REVIEW_FROZEN/HASH_VERIFICATION_LOG_20261222.md`（SHA256 `c4acf1e0a2e27d45fde75371bcb8fa8b60decfde373050df5e80880b2f3820ac`）。

| 清单 | 清单条目 | 本次冻结提交范围内（已修改/新增） | 历史文件（本次未修改） | 覆盖情况 | 执行侧实测结果 |
|---|---:|---:|---:|---|---|
| `14_phase0_authority_adjudication/SHA256SUMS.txt` | 9 | 4 | 5 | 无缺失、无多余 | 9 / 9 OK |
| `12_dsbit_business_api_integration_design/SHA256SUMS.txt` | 6 | 2 | 4 | 无缺失、无多余（含 `contract/openapi.candidate.v1.json`） | 6 / 6 OK |
| 合计 | 15 | 6 | 9 | — | 15 / 15 OK |

**9 个历史文件（本次未修改）的执行侧实测结果如下，均与清单匹配：**

1. `14_phase0_authority_adjudication/DSBIT_AUTHORITY_BASELINE.md`
2. `14_phase0_authority_adjudication/IQ01_PRODUCT_IDENTITY_ADJUDICATION.md`
3. `14_phase0_authority_adjudication/IQ02_TAXONOMY_AUTHORITY_ADJUDICATION.md`
4. `14_phase0_authority_adjudication/IQ05_IQ09_IQ15_IQ21_DECISION_BRIEFS.md`
5. `14_phase0_authority_adjudication/EVIDENCE_INDEX.md`
6. `12_dsbit_business_api_integration_design/Ds Bit ↔ Morrishk Business API Integration Design v1.md`
7. `12_dsbit_business_api_integration_design/API_CONTRACT_CANDIDATE_v1.md`
8. `12_dsbit_business_api_integration_design/API_CONTRACT_EXAMPLES.md`
9. `12_dsbit_business_api_integration_design/contract/openapi.candidate.v1.json`

**证据范围澄清：**

- 上表 `ALL OK` 仅表示：执行 Agent 已在原始工作区对清单全部 15 项文件实际计算 SHA256 并全部匹配，且清单覆盖无缺失、无多余；不是仅凭清单中存在哈希值作出的推断。
- 对 9 个历史文件的重算结果仅表明它们与仓库既有 `SHA256SUMS.txt` 一致；本次未修改这些文件，也不对其内容作新的批准、认证或实质复核。
- 该实测由执行 Agent 完成，**不等于独立 Reviewer 已在自身环境独立重算**。独立 Reviewer 对全部待审文件的独立复核与最终验收仍为 `PENDING`，本材料包不构成 `PASS` 或任何验收结论。

## 4. `git status --short`

```text
 M 12_dsbit_business_api_integration_design/INTEGRATION_OPEN_QUESTIONS.md
 M 12_dsbit_business_api_integration_design/README.md
 M 12_dsbit_business_api_integration_design/SHA256SUMS.txt
 M 14_phase0_authority_adjudication/DECISION_REGISTER.md
 M 14_phase0_authority_adjudication/PHASE0_OPEN_QUESTIONS_MATRIX.md
 M 14_phase0_authority_adjudication/README.md
 M 14_phase0_authority_adjudication/SHA256SUMS.txt
?? 14_phase0_authority_adjudication/OWNER_DECISION_IQ11_IQ21_IQ12.md
?? REGISTRATION_CHANGELOG.md
```

## 5. 冻结声明

自本材料包生成后，`E:\workspace\.scratch\wo_iq_archive\repo` 进入待独立 Reviewer 审查冻结状态；待审查的 9 个文件不再修改。未执行 `git commit`、`git push`、PR 创建/合并，未修改验收范围之外的文件，未实施任何凭据、OAuth/AS、JWT、部署或生产操作。

## 6. 供独立 Reviewer 留意的范围事实（非裁定）

- `REGISTRATION_CHANGELOG.md` 是阶段 B 形成时的变更记录，其中记录的 `14.../README.md` 旧 SHA256（`0d184147...`）与 `SHA256SUMS.txt` 旧 SHA256（`7b1720ea...`）为阶段 B 时点值；本次前置修订仅获准修改 README 与 `SHA256SUMS.txt`，未改动 `REGISTRATION_CHANGELOG.md`。独立 Reviewer 可按工单范围判断该历史记录是否需后续同步。
- 正式登记文件中的独立 Reviewer 验收状态保持 `PENDING`；本材料包不构成 `PASS` 或任何验收结论。

## 7. 哈希证据范围澄清（后续修订，不改写原始冻结 commit）

- **修订原因：** 原始冻结 Manifest（SHA256 `df6739eec5b6601be4defda3a54fa1dfa166e8c414d6905b540451e64aa7f3e2`，见 commit `f4aa8b24d4af4360f53ca11f132dda5695f0fbc7`）的 §3 仅写“逐项实测校验 `ALL OK`”，未明示校验执行方为执行 Agent、未附完整逐项日志，也未区分 9 个历史未修改文件与独立 Reviewer 尚未独立复算的边界。
- **核实结论：** 执行 Agent 在阶段 B 校验时确已对两份 `SHA256SUMS.txt` 清单全部条目执行 `Get-FileHash -Algorithm SHA256` 循环并得到 `ALL OK`；原输出未单独落盘。本轮在相同原始工作区与冻结内容上复跑，并将逐项结果固化为 `HASH_VERIFICATION_LOG_20261222.md`（SHA256 `c4acf1e0a2e27d45fde75371bcb8fa8b60decfde373050df5e80880b2f3820ac`）。
- **修订范围：** 更新本 Manifest 的基线/冻结 commit 元数据、文件状态表述与 §3 证据范围；新增上述验证日志。其余 9 个冻结文件与补丁文件内容未改动，原始冻结 commit `f4aa8b2...` 保留在分支历史中。
- **独立 Reviewer 状态：** 仍为 `PENDING`；执行 Agent 的实测不代替独立 Reviewer 在自身环境的独立复核与验收。