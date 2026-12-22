# 独立 Reviewer 最终验收冻结材料包

| 项 | 内容 |
|---|---|
| 关联工单 | `P1-2-IQ-INDEPENDENT-REVIEW-20261222-01` |
| 阶段 | 前置处理完成，冻结待独立 Reviewer 验收（非 Reviewer 结论） |
| 仓库现场 | `E:\workspace\.scratch\wo_iq_archive\repo` |
| 基线提交 | `77fe37499b9f867fcad1551f0516c8f2c10ea125`（HEAD 仍为该提交） |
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
| `14_phase0_authority_adjudication/OWNER_DECISION_IQ11_IQ21_IQ12.md` | 未跟踪新增 | `ce4b0cb1a31d04a2f99e04cac3554cd2ab57e8121a08c349f9908a41eb8946c3` |
| `12_dsbit_business_api_integration_design/INTEGRATION_OPEN_QUESTIONS.md` | 已修改 | `f2b3ca05c46952295965015382f0ec73f9c615af9c58788fa06f7149eea9f75d` |
| `12_dsbit_business_api_integration_design/README.md` | 已修改 | `520ca336c2853be544980a40bfcecb5abe9a67cc06ea5122bd0c3eec150d67a5` |
| `12_dsbit_business_api_integration_design/SHA256SUMS.txt` | 已修改 | `b2f95fc1659024b3d19c33e49ca52d12c12ce095072adfde27eeb6f39913398a` |
| `REGISTRATION_CHANGELOG.md` | 未跟踪新增 | `197f96f7cc72d2ed2f2fc4112710e7cefd70ff131922a9bc0f4c53b38bc06718` |

## 3. 清单覆盖与校验

- `14_phase0_authority_adjudication/SHA256SUMS.txt`：清单 9 项，实际文件 9 个（不含 `SHA256SUMS.txt` 自身），无缺失、无多余；逐项实测校验 `ALL OK`。
- `12_dsbit_business_api_integration_design/SHA256SUMS.txt`：清单 6 项，实际文件 6 个（不含 `SHA256SUMS.txt` 自身，含 `contract/openapi.candidate.v1.json`），无缺失、无多余；逐项实测校验 `ALL OK`。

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