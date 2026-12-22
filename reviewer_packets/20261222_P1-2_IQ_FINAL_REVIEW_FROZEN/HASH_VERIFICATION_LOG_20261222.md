# 哈希验证日志（执行 Agent 工作区实测）

- 验证时间（本地）：2026-12-22 18:16:30 +08:00
- 工作区：`E:\workspace\.scratch\wo_iq_archive\repo`
- 分支：`review/20261222-iq11-iq21-iq12-frozen`
- 验证时 HEAD：`f4aa8b24d4af4360f53ca11f132dda5695f0fbc7`
- 方法：PowerShell `Get-FileHash -Algorithm SHA256` 对 `SHA256SUMS.txt` 中每一行列出文件逐项读取实际字节并计算哈希，与清单期望值对比。

> 范围声明：本日志是**执行 Agent** 在原始工作区的实测重算结果，不代表独立 Reviewer 已在自身环境复算或验收通过；独立 Reviewer 验收仍为 `PENDING`。

> 过程说明：阶段 B 校验时已对两目录全部清单条目执行同类 `Get-FileHash` 循环并得到 `ALL OK`，但当时未将逐项输出落盘；本日志在相同冻结工作区（HEAD `f4aa8b2`）复跑并固化完整逐项结果。

## 清单：`14_phase0_authority_adjudication/SHA256SUMS.txt`

| 文件 | 类别 | 期望 SHA256 | 实测 SHA256 | 结果 |
|---|---|---|---|---|
| `14_phase0_authority_adjudication/README.md` | 本次冻结提交范围内（已修改/新增） | `0637a383e399ad8ffbd35bb03db7aa6bc40a6ce9c35ac2de8397b3475b8d8e8c` | `0637a383e399ad8ffbd35bb03db7aa6bc40a6ce9c35ac2de8397b3475b8d8e8c` | OK |
| `14_phase0_authority_adjudication/DSBIT_AUTHORITY_BASELINE.md` | 历史文件（本次未修改） | `c8c391de29665b2abb3b724be32bf1bf3ef2ec86b68ef4c808dcd37e1826f401` | `c8c391de29665b2abb3b724be32bf1bf3ef2ec86b68ef4c808dcd37e1826f401` | OK |
| `14_phase0_authority_adjudication/IQ01_PRODUCT_IDENTITY_ADJUDICATION.md` | 历史文件（本次未修改） | `2e19b28944f1ad025920502f737ac1fe954373645133afbf0e73989637fcb491` | `2e19b28944f1ad025920502f737ac1fe954373645133afbf0e73989637fcb491` | OK |
| `14_phase0_authority_adjudication/IQ02_TAXONOMY_AUTHORITY_ADJUDICATION.md` | 历史文件（本次未修改） | `60bc96d379f08e3fc4d747d568149140496b36605a206c32512727245db3c855` | `60bc96d379f08e3fc4d747d568149140496b36605a206c32512727245db3c855` | OK |
| `14_phase0_authority_adjudication/IQ05_IQ09_IQ15_IQ21_DECISION_BRIEFS.md` | 历史文件（本次未修改） | `8a5eb7dc8fd4da59a5f745af995d1465bcbb899f9253165958b353cc48a31a4b` | `8a5eb7dc8fd4da59a5f745af995d1465bcbb899f9253165958b353cc48a31a4b` | OK |
| `14_phase0_authority_adjudication/PHASE0_OPEN_QUESTIONS_MATRIX.md` | 本次冻结提交范围内（已修改/新增） | `6f423e4f240e2ae20a55e52bd85d65df5e82ee582568c96227252fe362253d47` | `6f423e4f240e2ae20a55e52bd85d65df5e82ee582568c96227252fe362253d47` | OK |
| `14_phase0_authority_adjudication/OWNER_DECISION_IQ11_IQ21_IQ12.md` | 本次冻结提交范围内（已修改/新增） | `ce4b0cb1a31d04a2f99e04cac3554cd2ab57e8121a08c349f9908a41eb8946c3` | `ce4b0cb1a31d04a2f99e04cac3554cd2ab57e8121a08c349f9908a41eb8946c3` | OK |
| `14_phase0_authority_adjudication/EVIDENCE_INDEX.md` | 历史文件（本次未修改） | `c809f53112b01af8b153b98b536ca4faa4d346037b7a668cf40a77db805fb7c5` | `c809f53112b01af8b153b98b536ca4faa4d346037b7a668cf40a77db805fb7c5` | OK |
| `14_phase0_authority_adjudication/DECISION_REGISTER.md` | 本次冻结提交范围内（已修改/新增） | `4f041b58f2a1bdf526f50ff9f2421797a02ebee5bf8b87276c6d9e3d178728db` | `4f041b58f2a1bdf526f50ff9f2421797a02ebee5bf8b87276c6d9e3d178728db` | OK |

## 清单：`12_dsbit_business_api_integration_design/SHA256SUMS.txt`

| 文件 | 类别 | 期望 SHA256 | 实测 SHA256 | 结果 |
|---|---|---|---|---|
| `12_dsbit_business_api_integration_design/README.md` | 本次冻结提交范围内（已修改/新增） | `520ca336c2853be544980a40bfcecb5abe9a67cc06ea5122bd0c3eec150d67a5` | `520ca336c2853be544980a40bfcecb5abe9a67cc06ea5122bd0c3eec150d67a5` | OK |
| `12_dsbit_business_api_integration_design/Ds Bit ↔ Morrishk Business API Integration Design v1.md` | 历史文件（本次未修改） | `8d161917394d90758c35e9de6b1348969772ac6b805c374ca3d6568ac0e19fd8` | `8d161917394d90758c35e9de6b1348969772ac6b805c374ca3d6568ac0e19fd8` | OK |
| `12_dsbit_business_api_integration_design/API_CONTRACT_CANDIDATE_v1.md` | 历史文件（本次未修改） | `948da30aaf31f40094920cbf488ab568fce6055dbd0074747ee1340c133d3b0a` | `948da30aaf31f40094920cbf488ab568fce6055dbd0074747ee1340c133d3b0a` | OK |
| `12_dsbit_business_api_integration_design/API_CONTRACT_EXAMPLES.md` | 历史文件（本次未修改） | `b24da97020e87175bf9b54ba47ff52d905a63a840afe167cf11db6f6a25f6bb7` | `b24da97020e87175bf9b54ba47ff52d905a63a840afe167cf11db6f6a25f6bb7` | OK |
| `12_dsbit_business_api_integration_design/INTEGRATION_OPEN_QUESTIONS.md` | 本次冻结提交范围内（已修改/新增） | `f2b3ca05c46952295965015382f0ec73f9c615af9c58788fa06f7149eea9f75d` | `f2b3ca05c46952295965015382f0ec73f9c615af9c58788fa06f7149eea9f75d` | OK |
| `12_dsbit_business_api_integration_design/contract/openapi.candidate.v1.json` | 历史文件（本次未修改） | `fdeec48ecf44439776e61245ca7b98fc94f7ce0d481a7c9aea639900f1e71023` | `fdeec48ecf44439776e61245ca7b98fc94f7ce0d481a7c9aea639900f1e71023` | OK |

## 汇总

- 清单条目总数：15
- 逐项匹配：15 / 15
- 其中历史文件（本次未修改）：9
- 结论：执行 Agent 对两份清单的 15 个文件均完成 SHA256 实测，全部匹配；此为执行侧实测日志，不替代独立 Reviewer 验收。