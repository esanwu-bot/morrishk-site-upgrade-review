# P7 执行报告 — Pending → Confirmed 生命周期规则设计

| 项 | 内容 |
|---|---|
| 工单 | `WO-MORRISHK-DSBIT-PRODUCT-READ-P7-PENDING-LIFECYCLE-DECISION-01` |
| 执行依据 | Owner 确认按补充边界执行 P7 纯设计交付（2027-01-02） |
| 执行日期 | 2027-01-02（Asia/Shanghai） |
| 性质 | **纯设计/决策支持文档**，不构成任何业务规则、实现或授权 |
| 验收状态 | **`OWNER_ACCEPTED_WITH_DISCLOSURE`**（Owner 复核 2027-01-02，技术复核 `PASS_WITH_DISCLOSURE`）；P7 接受并关闭 |
| 修订记录 | REV1（2027-01-02）：初次交付，审核提交 `1b66040724e602930853a0cc8e0e5610088bfc41`；REV2（2027-01-02）：按 Owner 复核补充推送时间阶段说明（第 3 节）、登记 Owner 决定（P7-D1～D10）与两项披露修正，不重跑 P7 分析 |
| 证据目录 | `E:\workspace\.scratch\dsbit-product-read-p7-pending-lifecycle-decision-01\` |

## 1. 执行范围与依据基线（固定引用）

| 依据 | 位置 / 标识 | 校验值 |
|---|---|---|
| Stage A 最小存储模型设计 v3 | 审核仓 commit `120349c`：`reviewer_packets/20261203_STAGE_A_MIN_STORAGE_MODEL_DESIGN/STAGE_A_MIN_STORAGE_MODEL_DESIGN_v3_20261203.md` | SHA-256 `1e12d9507a6617c3352d57a4a06e7c8196e04be9cb08ea1c04998cf66d925529`（14496 bytes，213 行） |
| 冻结 `product.read v4` 契约 | 审核仓 commit `7d237049b9772f134e90417574fc825e89ecbc0b`：`reviewer_packets/20261212_P1-2_AUTH_AND_CONTRACT_v4/PRODUCT_READ_CONTRACT_DRAFT_v4_20261212.md` | SHA-256 `ac0750604f3efec51c7f4f8f9b908c3a3ad297f76a4809e0aa2ab9cf08199171`（17742 bytes，186 行） |
| Ds Bit 源码基线 | `E:\workspace\icpdf-extractor` HEAD `96ec641547880910ec3989c3f797d666291e0067` | 工作树状态未改动（仅既有未提交项 + P5 新增测试文件） |
| 现有存储 Schema | `src/icpdf/api/migrations/001_product_read_schema.sql`（L7-L63） | — |
| P5 审核提交 | 审核仓 `review/20270102-wo-morrishk-dsbit-product-read-p5-api-error-semantics-01` @ `7dd23c158937207df1e47d747ef301b8837a62e9` | 已验收 `OWNER_ACCEPTED_WITH_DISCLOSURE` |
| P6 审核提交 | 审核仓 `review/20270102-wo-morrishk-dsbit-product-read-p6-data-integrity-diagnosis-01` @ `d539919cafcfd6bdfc58f0bc1fea64585bff40c5` | 已验收 `OWNER_ACCEPTED_WITH_DISCLOSURE` |
| WP04 业务映射说明 | `docs/WP04_PRODUCT_READ_FUNCTIONAL_INTEGRATION.md` | — |

说明：P7 对 `D-04`、`D-11`、`D-17`、`D-22`、`D-44` 等裁定的引用均为**转引 Stage A v3 文档**，本工单未另行调取原始裁定全文核对（标记 `NOT_VERIFIED` 范围见第 4 节）。

## 2. 执行内容与核心结论

1. **复核依据**：Stage A v3、v4 契约、现有 Schema/查询实现、P5/P6 诊断结论。
2. **转换过程与关联梳理**：Stage A v3 §五 L148 说明“仅当记录已进入对象1后建立（对象4 文档关联）；待确认阶段的文档关联留在对象2”；§2.3 L61-L67 规定进入对象1的准入条件（Brand、MPN、`variant_key` 均满足）。但设计**未规定转正后旧 `pending_product_records` 行是删除、保留还是打标**；现有 Schema 亦无 lifecycle/取代状态列、无跨表约束/触发器/外键关联。
3. **三种策略比较**：A 删除旧 pending；B 保留历史记录（无状态标记）；C 保留并增加明确的终结/取代状态。详见 `P7_PENDING_LIFECYCLE_OPTIONS.md`。
4. **影响分析**：读取行为、审计/可追溯性、重复检测、数据一致性、迁移与兼容性，详见 `P7_PENDING_LIFECYCLE_OPTIONS.md` 与 `P7_READ_BEHAVIOR_IMPACT.md`。
5. **两表并存语义**：当前默认行为为 P5 U-1 Option A / P6 方案 D 的 fail-closed（空 body 500，非契约响应）；任何“经 Owner 批准的例外”均需单独决策并另立授权，本设计稿未设定任何例外。
6. **推荐与待决登记**：`P7_PENDING_LIFECYCLE_OPTIONS.md` 给出有条件建议；`P7_OWNER_DECISION_REGISTER.md` 将所有未决事项登记为 `NOT_DECIDED`/`OPEN`，未替 Owner 作任何决定。

### 核心结论摘要

| 项 | 结论 |
|---|---|
| 现有设计是否已定义转正后旧 pending 行处理 | **否**（`NOT_DECIDED`，Stage A v3 未定义，Schema 无状态字段） |
| 现有设计是否定义两表并存业务语义 | **否**（仅有 fail-closed 实现行为，P5 明确非契约响应） |
| 若选 A（删除） | 模型最简、并存消除、无需改读取逻辑；但必须定义删除时机/事务边界/审计线索留存与回滚 |
| 若选 B（保留历史、无状态） | 在现有模型下无法区分历史与当前有效 pending，且会持续触发 ambiguity 空 500；单独采用不可行，除非同时改读取逻辑或引入 C 的状态标记 |
| 若选 C（保留 + 终结/取代状态） | 审计最完整、可区分有效/历史，但成本最高：需状态定义、存量回填、查询过滤、迁移与兼容性评估，全部需另行授权 |
| 推荐（有条件，非决定） | 短期维持 P6 方案 D（暂不决定）；若必须定规则，在明确“历史 pending 审计线索是否必须留在 `product_read` 表内”后，在 A 与 C 之间选择；B 不建议单独采用 |
| 两表并存默认语义 | 维持 fail-closed；例外需 Owner 批准 + 契约/代码/测试评估与授权 |

## 3. 边界遵守

- 未访问真实业务/生产数据；未连接数据库、未执行任何 SQL；未调用运行中服务、未触碰 PID `78144`。
- 未写数据库；未修改 Schema、索引或约束；未清理 WP04 合成夹具。
- 未修改 Ds Bit、Morrishk 业务代码；未修改 `product.read v4` 契约。
- 未执行任何 Git 写操作；未推送审核仓库（审核包推送需后续单独“送审”授权）。
- 仅生成本目录下的 4 个设计文档 + `SHA256SUMS.txt`；未将任何设计建议表述为 Owner 已批准规则。

**REV2 补充说明（推送时间阶段区分）**：上述“未推送审核仓库”仅指 P7 **执行阶段**（纯设计交付期间未执行任何 Git 写操作）。执行完成后的**送审阶段**，依据 Owner 指示“送审”，审核包已提交并推送至审核仓库独立审核分支 `review/20270102-wo-morrishk-dsbit-product-read-p7-pending-lifecycle-decision-01`，初审 commit 为 `1b66040724e602930853a0cc8e0e5610088bfc41`（父提交 P6 `d539919cafcfd6bdfc58f0bc1fea64585bff40c5`，ahead_by=1、behind_by=0，新增 6 文件，未修改 P6 已验收文件）；本 REV2 修订（D6 状态登记修正与 Owner 决定登记）随后以非强制追加提交推送至同一审核分支。两阶段边界不同，特此区分，不重跑 P7。

## 4. 未验证与披露

1. `D-04/D-11/D-17/D-22/D-44` 等原始裁定全文未在本工单独立调取，仅转引 Stage A v3 表述（`NOT_VERIFIED`：原始裁定文本逐字核对）。
2. 仓库内未发现 pending → confirmed 的生产写入/转正实现（P6 已记录）；本设计对“转换过程”的梳理属于 `DESIGN_ONLY`，不代表真实实现已存在或已按此运行。
3. 真实业务数据是否存在跨表重复仍为 `NOT_VERIFIED`（P6 结论，真实数据访问 `NOT_GRANTED`）。
4. 本设计未评估具体迁移脚本可行性、性能或回滚演练；若选 A/B/C 需另立工单评估与实施。
5. 本报告不构成对 A/B/C 任何一项、监控实施、代码修改、契约修改、Schema 修改或数据操作的授权；P8 亦未获自动授权。
6. **复核披露（REV2 登记）**：P7-D6 初审登记为 `NOT_DECIDED` 不准确；已修正为 S1 `OWNER_DECIDED`（沿用 P5 U-1 Option A 与 P6 方案 D 继续生效）、S2 `NOT_GRANTED`/`NOT_APPROVED`（未批准任何例外）。原初审结论与方案比较不受影响。
7. **哈希核验披露**：`SHA256SUMS.txt` 由执行方逐项校验通过；Owner 复核时未独立重算全部文件哈希，仍按执行方报告披露。
8. **Owner 决定登记（2027-01-02）**：P7-D1 = D（暂不决定，维持 P6 方案 D）；P7-D2～D5 = `NOT_APPLICABLE_YET`（未选择 A/B/C）；P7-D6 = S1 `OWNER_DECIDED`、S2 `NOT_GRANTED`；P7-D7～D10 = `NOT_GRANTED`。详见 `P7_OWNER_DECISION_REGISTER.md` REV2。验收结论：`OWNER_ACCEPTED_WITH_DISCLOSURE`，P7 关闭；后续边界不变，不自动启动 P8。

## 5. 交付物清单（本目录）

| 文件 | 说明 |
|---|---|
| `P7_EXECUTION_REPORT.md` | 本报告 |
| `P7_PENDING_LIFECYCLE_OPTIONS.md` | 依据复核、转换过程梳理、A/B/C 方案比较、影响与推荐（有条件） |
| `P7_READ_BEHAVIOR_IMPACT.md` | 读取行为现状与各方案对读取路径/并存语义的影响分析 |
| `P7_OWNER_DECISION_REGISTER.md` | Owner 决策登记表（全部未决事项保持 `NOT_DECIDED`/`OPEN`） |
| `SHA256SUMS.txt` | 上述 4 个文件 SHA-256 清单（不含自身） |
