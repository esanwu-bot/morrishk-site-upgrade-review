# S1-D 阶段验收材料审核报告

| 字段 | 内容 |
|---|---|
| 工单 | `WO-MORRISHK-DSBIT-WO03-S1-D-OWNER-ACCEPTANCE-01` |
| 审核日期 | 2026-12-31（Asia/Shanghai） |
| 审核对象 | S1-D 只读交付证据包（`cd160fac4a1141f55d6acc83a8fed9492168db8d`，父 `e271510d32a8017589518cf423408b3b1628880a`）及验收材料 |
| 审核方式 | 只读核对审核仓库提交关系、文件清单、SHA-256 清单、交付索引、前序阶段引用和本地验收记录；未连接数据库、未执行 SQL/测试 |
| 审核结果 | **`PASS_WITH_DISCLOSURE`** |

## 1. 证据包完整性核对结果

| 检查项 | 结果 |
|---|---|
| S1-D 提交与 Parent | `cd160fac4a1141f55d6acc83a8fed9492168db8d` 的父提交为 `e271510d32a8017589518cf423408b3b1628880a`，匹配 |
| S1-D diff | 15 个文件全部新增（A），0 修改，0 删除 |
| 包文件数 | 实际证据包目录 15 个文件；根清单 12 项（`REVIEW_REQUEST.md` + 10 个 `DELIVERY` 文件 + `DELIVERY/08_SHA256SUMS.txt`） |
| 根清单 `SHA256SUMS.txt` | 12/12 OK |
| 交付清单 `DELIVERY/08_SHA256SUMS.txt` | 10/10 OK |
| 旧证据包完整性 | 未修改既有 S1-D 证据包和既有审核提交；本次工单在独立分支/独立目录新增验收材料 |
| 工作单引用路径 | 工单写 `...-S1-D-EVIDENCE-01/` 不存在；实际路径为 `...-S1-D_READONLY_EVIDENCE_PACKAGE/`，存在且哈希通过（披露项，非阻断） |

**结论**：证据包完整、提交关系正确、清单全部通过；路径名称差异按披露记录。

## 2. 前序阶段引用及状态一致性

- 审核仓库从技术方案 R1 `316bd8e` 到 S1-D `cd160fac` 共 10 个父子关系逐段核对，均为单提交线性前进、全部文件新增，各包根 `SHA256SUMS.txt` 全部 OK（明细见 `S1_D_EVIDENCE_RECONCILIATION.md`）。
- S1-C-A REV1 实际为 18 个新增文件（14 个 `DELIVERY/` + 4 个包根文件），与对账记录一致；S1-D 证据包文件数与 15 个新增文件一致。
- 前序阶段引用链核对：S1-A（`3935eb2`/`6bb43af`/`2715a21`、源码 HEAD `35a8e8c`）、S1-B1（本地交付，无独立审核包提交）、S1-B2（`d973166`）、S1-B2 Ledger（`7a70322`/`48b97db`）、S1-C-A（`8dd690f`/`1138ca6`/`e271510`）均能在仓库或本地证据目录中对应；本地七组清单全部通过（15/15、68/68、50/50、22/22、12/12、13/13、9/9）。
- 状态一致性：
  - S1-C-A 当前为 `OWNER_ACCEPTED_WITH_DISCLOSURE`（`OWNER_ACCEPTANCE_RECORD.md`，SHA-256 `663b33e76ceb375a8cb082e7d611224f524a231d8dd14d98f72ea69bb7c8ae74`）；该记录保存全部披露并明确不授权 S1-C-B。
  - 旧 S1-D 证据包在归档时点记录 S1-C-A 为 `COMPLETED_PENDING_OWNER_ACCEPTANCE`，属于历史快照；它明确未自行登记接受。后续接受记录更新当前状态，不需要修改旧证据包。
  - S1-D 阶段仍为待 Owner 决策；本工单仅整理验收材料，**不将 S1-D 登记为 `OWNER_ACCEPTED` / `OWNER_ACCEPTED_WITH_DISCLOSURE`**。
  - S1-C-B 仍为 `NOT_GRANTED / HELD_AUTH_PRECONDITION`；S1-C-C、S1-C-D、S2–S5 仍为 `NOT_GRANTED`。

## 3. 已知披露是否完整保留

已核对 S1-D 既有证据包及本次验收材料，以下披露均保留：

1. S1-A 数据库依赖测试未执行、回滚未实际执行、`C-02` 待确认、UI 旧文案/POSIX/OAuth/WORM 未验证；
2. S1-B1 无独立审核包提交、通用 Admin PostgreSQL 集成测试未运行、0005 冲突停止仅 dry-run、回填报告脚本 `AttributeError`、首轮 5 项检查定义错误及修正后 48/48；
3. S1-B2 通用集成测试未运行、执行时 `schema_migrations=0`、未执行 rollback；
4. Ledger 独立复核未直连数据库、catalog 指纹未覆盖全部 ACL/角色成员关系；
5. S1-C-A `pg_hba_file_rules` 权限不足、`PGPASSFILE` 未检查、未通过 `SHOW hba_file` 核实路径、其他库对象级 PUBLIC 权限未全面核查、`PUBLIC CONNECT` 不等于对象可读、`dsbit_business_read` 不存在、无 `CREATEROLE`/`SUPERUSER` 执行身份限制、S1-C-B 草案未执行及最小范围约束；
6. S1-D 复核未访问本地工作树、本地哈希复算为执行侧报告结果、未重新执行 PostgreSQL 测试/数据库验证；
7. 本次发现的工作单路径差异与旧包历史状态快照说明。

**结论**：已知披露完整保留，未把披露事项写成已通过或已执行。

## 4. 是否存在阻止 S1-D 阶段验收的实质问题

**不存在阻止 S1-D 阶段验收的实质问题。**

- 证据包提交、父提交、15 个新增文件、根/交付清单和交付索引均可核对，内容与提交 `cd160fac` 一致。
- 工作单引用的 `20261231_WO-MORRISHK-DSBIT-WO03-S1-D-EVIDENCE-01/` 目录名不存在，但实际包路径在提交中唯一且完整；这是工单引用名称偏差，不造成证据缺失，建议在 Owner 验收决定中写明实际路径，不需要改写历史提交。
- 旧包内 S1-C-A 待验收快照与后续 Owner 接受记录的差异已通过时间线和 `OWNER_ACCEPTANCE_RECORD.md` 说明，不构成状态冲突；旧包不应回写。
- 旧包没有独立复核记录文件，但工单明确将 `PASS_WITH_DISCLOSURE` 作为已知基准；本次不补造复核文件，保留可追溯性披露。

## 5. 建议的 Owner 决策及适用范围

建议 Owner 作如下决定：

> 接受 S1-D 阶段为 `OWNER_ACCEPTED_WITH_DISCLOSURE`。接受范围仅限 S1-D 只读交付证据整理准备及既有证据包（提交 `cd160fac4a1141f55d6acc83a8fed9492168db8d`，实际路径 `reviewer_packets/20261231_WO-MORRISHK-DSBIT-WO03-S1-D_READONLY_EVIDENCE_PACKAGE/`）和本次验收材料；保留上述全部披露与复核限制；不构成 `S1-C-B`、`S1-C-C`、`S1-C-D`、`S2–S5` 或任何数据库/角色/ACL/认证配置/源码修改/部署授权。

## 6. 审核结论

**`PASS_WITH_DISCLOSURE`**

本审核报告不构成 Owner 接受；S1-D 阶段验收状态仍须由 Owner 在 `OWNER_DECISION_REQUEST.md` 中明确决定。
