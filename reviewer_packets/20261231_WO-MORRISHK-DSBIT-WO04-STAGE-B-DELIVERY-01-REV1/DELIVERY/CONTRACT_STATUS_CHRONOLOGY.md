# WO-04 合同与阶段文档状态沿革说明

本说明用于消除冻结合同副本及初次交付报告中的历史状态字样与当前正式状态之间的歧义。冻结合同原文未被改写；下列当前状态均来自 Owner 后续正式决定。

## 1. 冻结合同副本中保留的历史状态

初次交付包中的冻结合同副本为 `WO04_CONTRACT_SUPPLEMENT_v1.0-rc2-REV1_OWNER_QC_WARNING_DECIDED.md`，SHA-256 `048CBA3D3BFE84B2AB945304CB5E620E56FD914DE6254BC239744FC44860CB45`。该原文正文保留了冻结前的历史状态字样，例如：

- 文件头部的 `OWNER_DECIDED / PENDING_CONTRACT_FREEZE`；
- 阶段 A 的 `PENDING_OWNER_ACCEPTANCE`；
- 文末表格中的阶段 A `PENDING_OWNER_ACCEPTANCE`、WO-04 合同正式冻结 `PENDING_CONTRACT_FREEZE（待 Owner 对修订版确认）`。

这些字样记录的是合同修订稿形成时点的历史状态，不是当前状态，也不应被解读为合同或阶段 A 尚未完成。

## 2. 后续 Owner 正式决定（按时间顺序）

| 事项 | 当前正式状态 | 依据/说明 |
|---|---|---|
| WO-04 合同补充 `v1.0-rc2-REV1` | `OWNER_FROZEN`（2026-12-31） | Owner 后续正式冻结决定，覆盖冻结合同正文中的 `PENDING_CONTRACT_FREEZE` 历史字样 |
| QC Warning 方案 A | `OWNER_DECIDED` | Owner 接受首期 Fail-Closed；`warnings=[]`、`warning_count` 仅在来源可信且列表确认完整时统计，否则 `null` |
| 阶段 A 只读准备检查 | `OWNER_ACCEPTED_WITH_DISCLOSURE` | Owner 验收记录 `STAGE_A_OWNER_ACCEPTANCE_RECORD.md`；覆盖合同副本中的 `PENDING_OWNER_ACCEPTANCE` 历史字样 |
| 阶段 B 最小本地实现 | `OWNER_GRANTED`（实施授权） | 仅限原 6 个新增文件、本地合成数据与测试；最终验收状态仍由 Owner 决定 |
| 阶段 B 当前交付状态 | `COMPLETED_PENDING_OWNER_REVIEW` | 初次交付后 Owner 复核意见为 `OWNER_REVIEW_PENDING`，建议 `PASS_WITH_DISCLOSURE_PENDING_MINIMAL_FIX`；REV1 完成最小收尾，尚未登记 Owner 验收 |
| 真实 PostgreSQL / ACL / Role | `NOT_GRANTED` | 未授权、未执行 |
| OAuth / Keycloak / 真实认证 | `NOT_GRANTED` | 未授权、未执行 |
| 真实 API 联调、真实存储访问 | `NOT_GRANTED` | 未授权、未执行 |
| 业务源仓库 Push / Merge / 部署 | `NOT_GRANTED` | 未授权、未执行；审核仓库独立分支推送仅属审核包交付 |

## 3. 使用规则

- 如需引用合同正文，保留冻结合同原文及其 SHA-256 不变；状态判断以本节及 Owner 正式决定为准。
- 不得把 `PENDING_CONTRACT_FREEZE`、`PENDING_OWNER_ACCEPTANCE` 等历史叠加字样当作当前未冻结或未验收的证据。
- 本说明不改变任何授权边界，也不构成 Owner 对阶段 B 的验收。
