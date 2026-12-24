# WP-06-01 技术方案批准准备报告

- **工单编号：** `WO-WP-06-01-APPROVAL-READINESS`
- **报告日期：** 2026-12-24
- **修订轮次：** R2（状态同步；R1 内容修订已由独立 Reviewer 复核，复核对象 `0997f49965afbc08ba3aec998a874d3c08122398`，父提交 `12f094d5d363b316f9f205c9a67fc9ca71bbf5a2`）
- **R1 独立复核结论：** `PASS_WITH_DISCLOSURE`（R1-01、R1-02 PASS；`AP-03d`～`AP-03g` 文档设计复核 `PASS_WITH_DISCLOSURE`，仅限文档设计）
- **固定技术方案：** `WP-06-01 Independent Audit Storage Technical Plan v1.3`
- **Repository：** `esanwu-bot/morrishk-site-upgrade-review`
- **Branch：** `review/20261223-wp-06-01-audit-storage-plan`
- **Commit：** `d5347d331ade79a0b28475ba07edf1b57a43b35a`
- **Parent：** `604a54e55a39f5d0e4520b96442a1af9d099b7e5`
- **原始审查基线：** `39ed0d706b418e03c84cd857f7f09335a224fe05`
- **前置工单：** `WO-WP-06-01-DOC-ACCEPTANCE`（已关闭；Owner 文档交付接受已完成）
- **当前状态：** `APPROVAL_READINESS: READY_FOR_OWNER_REVIEW`（R2 状态同步完成；等待 Owner 对 AP-04、AP-05 及设计基线批准作出独立决定）
- **技术方案状态：** `WP-06-01: NOT_APPROVED`（本工单不批准）
- **资源/实施状态：** `OWNER_RESOURCE_APPROVAL: NOT_GRANTED`；`EXTERNAL_RESOURCE_PROVISIONING: NOT_AUTHORIZED`；`OWNER_IMPLEMENTATION_AUTHORIZATION: NOT_GRANTED`

> 本报告为只读核查与 Owner 决策准备材料，不构成技术方案批准、资源审批、外部资源开通、环境访问或实施授权；不修改固定技术方案及此前正式交付文件。

## 1. 固定交付文件身份

| 文件 | 字节数 | SHA-256 |
|---|---:|---|
| `WP-06-01_INDEPENDENT_AUDIT_STORAGE_TECHNICAL_PLAN_20261223.md`（v1.3） | 89,143 | `8539650093c051a218513dc28487db1b4aaa065f4cd569475a31f4e45a9f24f9` |
| `WP-06-01_EXECUTION_REPORT_20261223.md` | 13,071 | `a2ed2b978613f96d59183d4754ea88c83601252de2c3934494c1315623bd3469` |
| `WP-06-01_SHA256SUMS.txt` | 257 | `04b16eafae26e4159ad5808b4bc5707df330444aedc4a26e5ce669a600c33c83` |

核对结论：固定 commit 与父提交匹配；相对原始基线 `39ed0d…` 为 ahead 3 / behind 0，仅变更上述三份文件；三份文件均通过严格 UTF-8 校验，字节数和 SHA-256 与清单及独立复核一致。独立 Reviewer 对 v1.3 的文档复核结论为 `PASS_WITH_DISCLOSURE`；Owner 已于 2026-12-24 通过 `WO-WP-06-01-DOC-ACCEPTANCE` 接受该文档交付并保留 `WP-06-01: NOT_APPROVED`。文档交付接受与技术方案正式批准是两项独立决定。

## 2. 总体批准准备结论

**结论：`APPROVAL_READINESS: READY_FOR_OWNER_REVIEW`（R2 状态同步完成）。**

- 独立 Reviewer 已对 R1 提交 `0997f49…` 作出 `PASS_WITH_DISCLOSURE` 复核结论：R1-01、R1-02 PASS；`AP-03a`～`AP-03c` 为文档设计 PASS，`AP-03d`～`AP-03g`（T1/T1-M 完整事务边界与恢复、leader fencing、快照隔离、fail-closed）为文档设计 `PASS_WITH_DISCLOSURE`。所有 `AP-03a`～`AP-03g` 仅关闭**文档设计复核**门槛，不代表供应商能力或运行行为已通过。
- 技术方案批准仍应**明确与资源审批、外部资源开通、实施授权分离**：本报告不授权任何资源或实施动作。即使在设计基线获准后，供应商书面确认、报价/配额、环境方案和实施授权仍须另行关闭，当前不具备实施条件。
- 主要未决事项分为三类：Owner 政策/风险接受决定（`AP-04` 正式保留期政策、`AP-05` 残余风险接受）、供应商书面能力确认与成本/配额/环境确认、后续运行验证。任何供应商能力或运行控制未验证前，不得推定其已支持，也不得将文档 `PASS_WITH_DISCLOSURE` 表述为运行态通过或 `G4` 已修复。
- 建议 Owner 仅在以下条件同时满足时选择选项 A：Owner 在同一正式批准决定中**明确选择正式保留期政策并关闭 AP-04**（须有合规/审计责任方的书面依据或确认，不能仅凭未说明依据的天数自动认定合规）；Owner 明确接受 AP-05 所列残余风险；并确认资源、报价/配额、实施授权继续作为后续独立门槛。若保留期政策尚未确定或缺少合规/审计书面依据，应选择选项 B 并保持 `WP-06-01: NOT_APPROVED`；不得将 AP-04 留作选项 A 下的未关闭门槛。本报告不替 Owner 选择。

### 2.1 R1/R2 修订与复核记录

- **R1-01：** 将 R-01、R-02 单飞行、R-02 清单物化屏障三项独立复核结论单独列示；当时将尚未获本轮独立复核的 `leader fencing`、`快照隔离`、`fail-closed` 标为 `DESIGN_DOCUMENTED / NOT_INDEPENDENTLY_REVIEWED`；所有运行验证未执行项保持 `NOT_VERIFIED / NOT_EXECUTED`。
- **R1-02：** `AP-04` 保持 Category A，并明确必须在正式技术方案批准决定中关闭；选项 A 要求 Owner 同一决定中选定正式保留期政策并关闭 `AP-04`，否则只能选择选项 B 且 `WP-06-01: NOT_APPROVED`，已删除“选项 A 可继续保留 AP-04 为后续未关闭门槛”的表述。
- **R1 独立复核（R2 同步依据）：** 固定复核对象 `0997f49965afbc08ba3aec998a874d3c08122398`；结论 `PASS_WITH_DISCLOSURE`；R1-01、R1-02 PASS；本轮 Reviewer 同时对 `AP-03d`～`AP-03g` 作出文档设计 `PASS_WITH_DISCLOSURE` 复核结论。
- **R2 状态同步：** 将 `AP-03d`～`AP-03g` 更新为 `CLOSED / DESIGN_REVIEWED / PASS_WITH_DISCLOSURE`（仅限文档设计）；运行验证保持 `NOT_VERIFIED / NOT_EXECUTED`；`AP-04`、`AP-05` 保持 Owner 待决；批准准备状态更新为 `READY_FOR_OWNER_REVIEW`。

## 3. A. 方案基线与历史决策

### 3.1 版本演进

| 版本 | 关键变化 | 复核结果 |
|---|---|---|
| v1.0 | 建立独立审计归档域 B、独立日志归档域 C、合规对象锁/WORM 控制目标、角色权限矩阵、生命周期与验证矩阵、资源/TBD 清单 | 原始字节与提交追溯通过；技术方案 `CHANGES_REQUIRED`（R-01、R-02） |
| v1.1 | 引入 ACC 单一提交协调者、T0/T1、唯一 `original_pre_seq` 闭合仲裁、失败占号和孤立终态；补全 `closures/`、`conflicts/` 统一事件流 | R-01 核心方向补齐；R-02 并发预留协议仍 `CHANGES_REQUIRED`；执行报告 Git 交付表述需修正 |
| v1.2 | 明确单飞行 INTENT：`open_intent` 持久化互斥、接入队列不预占 `seq`、失败闭合序号转 `CONTROL_ABORT`、冲突事件占 `N+1` | 单飞行与失败占号通过设计复核；提交清单物化顺序仍 `CHANGES_REQUIRED` |
| v1.3 | 新增 §6.2.7 顺序物化屏障：T1 事务日志保存规范化 `manifest_body`/`manifest_sha256`，T1-M 物化回读确认后才释放飞行；下一提交只引用已验证摘要 | 独立复核 `PASS_WITH_DISCLOSURE`；文档交付接受已完成；技术方案仍 `NOT_APPROVED` |

### 3.2 决策与证据关系

1. 独立 Reviewer 的 `PASS_WITH_DISCLOSURE` 是对固定 commit `d5347d3…` 文档设计的复核结论，不是运行态证据。
2. `WO-WP-06-01-DOC-ACCEPTANCE` 的 Owner 文档交付接受记录（2026-12-24）只确认文档交付身份、完整性及披露；其记录明确保留 `WP-06-01: NOT_APPROVED` 以及资源、开通、实施授权未授予。
3. 技术方案正式批准应由 Owner 另行独立决定；资源审批、供应商选定与实施授权亦须分别决定，不得因本轮批准准备或后续文档复核自动取得。
4. 2026-12-24 R1 独立复核以 `0997f49965afbc08ba3aec998a874d3c08122398` 为固定复核对象，结论为 `PASS_WITH_DISCLOSURE`：R1-01、R1-02 PASS；`AP-03d`～`AP-03g` 的文档设计复核为 `PASS_WITH_DISCLOSURE`。该结论仅限文档设计，不是供应商能力、运行态或 `G4` 验收结论。

## 4. B. 技术设计批准条件评估

状态定义：

- `DESIGN_REVIEWED`：该具体项目已有独立 Reviewer 明确复核结论（仅限文档设计，不等同运行验证）；
- `DESIGN_DOCUMENTED / NOT_INDEPENDENTLY_REVIEWED`：仅用于描述 R1 提交前的历史状态（v1.3 文档已记载但当时尚无本轮独立复核明确证据）；R2 中 `AP-03d`～`AP-03g` 已获独立复核，不再使用该状态作为当前状态；
- `PASS` / `PASS_WITH_DISCLOSURE`：用于文档设计复核结论，不代表供应商能力、运行验证或 `G4` 已通过；
- `NOT_VERIFIED` / `NOT_EXECUTED`：运行态或供应商验证未执行；不得标为 `PASS`；
- `TBD`：参数/政策未定；`BLOCKED`：当前存在阻止对应阶段推进的未关闭条件。

### 4.1 独立复核结论（单独列示，仅限文档设计）

| 门槛 | 评估项 | 独立复核结论 | 披露/依据与边界 |
|---|---|---|---|
| `AP-03a` | R-01 终态竞争、失败占号及恢复闭环 | `CLOSED / DESIGN_REVIEWED / PASS`（仅文档设计） | 前轮 Reviewer 对 R-01 设计复核通过；v1.3 沿用。运行验证 `NOT_VERIFIED / NOT_EXECUTED`（待 `V-06-06-02`） |
| `AP-03b` | R-02 单飞行 INTENT、序号分配 | `CLOSED / DESIGN_REVIEWED / PASS`（仅文档设计） | 前轮 Reviewer 对 R-02 单飞行设计复核通过。运行验证 `NOT_VERIFIED / NOT_EXECUTED`（待 `V-06-06-01`、`V-06-06-04`） |
| `AP-03c` | R-02 提交清单物化屏障 | `CLOSED / DESIGN_REVIEWED / PASS`（仅文档设计） | v1.3 独立 Reviewer 对 §6.2.7 清单顺序物化屏障设计复核通过。运行验证 `NOT_VERIFIED / NOT_EXECUTED`（待 `V-06-06-05`） |
| `AP-03d` | T1/T1-M 完整事务边界、重复执行与故障恢复 | `CLOSED / DESIGN_REVIEWED / PASS_WITH_DISCLOSURE`（仅文档设计） | T1 原子提交、T1-M 物化、回读校验、屏障释放、幂等重试和异常恢复的文档逻辑完整；实际事务存储与对象存储的能力仍需验证。运行验证 `NOT_VERIFIED / NOT_EXECUTED`（`V-06-06-04`、`V-06-06-05`、`V-06-02-02`） |
| `AP-03e` | Leader fencing 与接管 | `CLOSED / DESIGN_REVIEWED / PASS_WITH_DISCLOSURE`（仅文档设计） | 单一有效 Leader、单调 fencing token、`head_version` 条件更新、旧 Leader 拒绝和新 Leader 恢复顺序均有明确要求；token 获取、租约及底层事务服务的真实保证仍需实施设计和验证。运行验证 `NOT_VERIFIED / NOT_EXECUTED`（`V-06-06-04`、`V-06-02-01`） |
| `AP-03f` | 快照隔离与高水位 | `CLOSED / DESIGN_REVIEWED / PASS_WITH_DISCLOSURE`（仅文档设计） | `C0/H0` 线性化快照、对象版本固定、提交链验证、未决清单排除和增量采集边界定义合理；实际 ACC 快照语义和对象版本读取一致性仍未验证。运行验证 `NOT_VERIFIED / NOT_EXECUTED`（`V-06-06-01`） |
| `AP-03g` | Fail-closed 语义 | `CLOSED / DESIGN_REVIEWED / PASS_WITH_DISCLOSURE`（仅文档设计） | `pre` 失败阻止敏感操作、终结提交不确定时阻断后续敏感操作、存储/ACC 不可用时禁止无锁降级，语义明确；实际故障注入尚未执行。运行验证 `NOT_VERIFIED / NOT_EXECUTED`（`V-06-02-02`、`V-06-06-03`、`V-06-06-05`） |

### 4.2 运行与供应商验证边界（不因文档复核而关闭）

| 门槛 | 设计复核状态 | 运行/供应商验证状态 | 仍未验证事项 |
|---|---|---|---|
| `AP-03d` | `DESIGN_REVIEWED / PASS_WITH_DISCLOSURE` | `NOT_VERIFIED / NOT_EXECUTED` | 实际事务存储与对象存储能力；故障注入与恢复重建 |
| `AP-03e` | `DESIGN_REVIEWED / PASS_WITH_DISCLOSURE` | `NOT_VERIFIED / NOT_EXECUTED` | token 获取、租约及底层事务服务真实保证；双实例切换 |
| `AP-03f` | `DESIGN_REVIEWED / PASS_WITH_DISCLOSURE` | `NOT_VERIFIED / NOT_EXECUTED` | 实际 ACC 快照语义；对象版本读取一致性；持续写入测试 |
| `AP-03g` | `DESIGN_REVIEWED / PASS_WITH_DISCLOSURE` | `NOT_VERIFIED / NOT_EXECUTED` | 故障注入下的实际阻断行为与恢复后一致性 |

**技术设计结论：** `AP-03a`～`AP-03c` 已获独立文档设计 `PASS`，`AP-03d`～`AP-03g` 已获独立文档设计 `PASS_WITH_DISCLOSURE`；`AP-03` 的文档设计复核门槛已关闭。上述结论仅限文档设计，不代表供应商能力或运行行为通过；所有实际控制能力保持 `NOT_VERIFIED / NOT_EXECUTED`，须在后续获得单独实施授权后按 §8 执行验证，验证失败不得降标准。`AP-04`、`AP-05` 仍为 Owner 待决事项。

## 5. C. WORM/Object Lock 与供应商能力待确认项

以下项目均 **`NOT_VERIFIED`**，必须取得供应商书面材料（官方文档、合同/服务条款或书面确认）并在后续实施授权后取得服务端拒绝/状态证据；不得自行推定支持。

| 编号 | 供应商书面确认项 | 当前证据 | 关闭要求/责任方 | 阶段类别 |
|---|---|---|---|---|
| SUP-01 | 是否实际支持 Compliance Mode；与 Governance Mode 的差异；是否仅支持 Governance Mode | 无 | 供应商书面文档/合同确认；存储/安全负责人 + 供应商 | 资源审批/实施前置；方案 A 可行性关键 |
| SUP-02 | 保留期是否不可缩短、是否允许管理员/root/break-glass 绕过或删除锁定版本 | 无 | 书面承诺 + 后续 `V-06-01-02`/`V-06-01-01` 实际拒绝测试 | 资源审批/实施前置；运行验收必须关闭 |
| SUP-03 | 对象版本、删除标记、覆盖写入、条件创建（`If-None-Match: *` 或等效）语义及版本读取保证 | 无 | 官方 API 文档/测试证据；ACC/存储负责人 | 资源/实施前置；运行验证 `V-06-06-05` |
| SUP-04 | 强一致性及读写可见性保证；是否支持所需线性化快照/一致读取 | 无 | 供应商一致性模型书面说明 + 后续测试；ACC/存储负责人 | 资源/实施前置；运行验收必须关闭 |
| SUP-05 | 对象锁配置、默认保留、保留状态查询和变更操作是否形成可导出的管理/访问审计证据 | 无 | 文档 + 独立日志导出验证；安全运营/存储负责人 | 资源/实施前置；运行验收 `V-06-02-03` ~ `05` |
| SUP-06 | 账号管理员、存储管理员、应用身份、日志归档管理员与 KMS 管理员的权限隔离能力及最小权限/SCP 护栏 | 无 | IAM/组织策略说明 + 权限枚举；安全/基础设施负责人 | 资源/实施前置；运行验收 `V-06-01-03` |
| SUP-07 | 法规合规、数据地域/驻留、数据保留与销毁要求，及日志归档是否可独立锁定保留 | 无 | 合规/法务 + 供应商书面确认；数据地域 `TBD-01` | 正式批准决定中关闭 `AP-04`（TBD-04/Category A，须合规/审计书面依据或确认）+ 资源/实施前置 |
| SUP-08 | 配额、限速、可用性/HA、备份/跨区复制能力与费用口径 | 无 | 供应商配额/报价/服务等级文件；基础设施/采购 | 资源审批前置；费用 `TBD-06`/`TBD-07` |

**供应商确认结论：** 对 `SUP-01`～`SUP-08` 当前均无书面证据；方案中所有相关能力仅作为设计要求，不是已确认产品事实。若候选供应商无法满足 Compliance Mode 不可绕过要求或 ACC 所需线性化/条件事务/快照能力，方案 A 不可行，必须更换供应商或重新评估备选方案，不得降级为治理模式或普通版本控制。

## 6. D. 资源、成本与运维要求

### 6.1 资源清单摘要

方案 §11.1 定义以下需求（未开通、未采购）：

| 资源 | 需求 | 关键说明 |
|---|---|---|
| `RS-01` 独立审计归档账号/安全域 | 1 | 与业务账号/VM 隔离，承载信任域 B |
| `RS-02` 不可变业务审计对象桶 | 1 桶，多前缀 | 版本控制 + 合规对象锁/WORM；`events/`、`commits/`、`closures/`、`conflicts/`、`orphan_terminal/` |
| `RS-03` ACC（审计提交协调器） | 1 套 HA | 事务日志、闭合唯一索引、接入队列、`pending_manifest`/outbox、leader fencing；容量 `TBD-07` |
| `RS-04` 审计读取/验证路径 | 只读角色 + 端点 | 线性化快照/版本读取，不得写 |
| `RS-05` 独立日志归档域 | 1 域 + 1 桶 | 单向导出管理面/访问/身份/ACC 日志；独立管理员和保留 |
| `RS-06` KMS/密钥管理 | 至少 2 个密钥 | 业务审计与日志归档加密，独立 KMS 管理员 |
| `RS-07` 私有网络端点/受控出口 | 1 套 | 应用仅到 ACC API，禁止直写/管理面 |
| `RS-08` 独立管理访问设施 | 0 或 1 | 堡垒机/管理主机（若现有设施不足） |
| `RS-09` 告警与监控接入 | 1 条独立通道 | 写入失败、保留/配置变更、日志导出中断等 |
| `RS-10` 独立备份/复制（可选） | 0 或 1 | 不可变冗余副本，不替代原始运行态证据 |

### 6.2 容量与请求量估算

公式（来自方案 §11.2）：

```text
Events_per_day = Requests_per_day × Events_per_request
Raw_bytes_per_day = Events_per_day × Avg_event_bytes
Retained_raw = Raw_bytes_per_day × Retention_days × (1 + Growth_factor)
Provisioned_capacity = Retained_raw × (1 + Overhead_factor)
```

规划示例假设（**仅计算示例，不是业务实测或承诺**）：平均事件 2 KiB（2,048 B）、每请求 2.5 个事件、保留 180 天、`Overhead_factor=1.5`；示例表未另计 `Growth_factor`（等价于按 0 处理的基线估算）。结果：

| 假设日请求量 | 日事件数（约） | 日原始量（十进制，约） | 180 天原始量（约） | 含 1.5 倍开销规划容量（约） |
|---:|---:|---:|---:|---:|
| 10,000 | 25,000 | 51.2 MB | 9.22 GB | 13.82 GB |
| 100,000 | 250,000 | 512 MB | 92.16 GB | 138.24 GB |
| 1,000,000 | 2,500,000 | 5.12 GB | 921.6 GB | 1.38 TB |

说明：实际保留期 `TBD-04`、实际请求量/事件大小/增长率/峰值 `TBD-05` 未确认；管理面日志导出量、ACC 事务日志与备份容量、对象版本元数据、检索/恢复请求量需按 `TBD-05`/`TBD-07`/`TBD-11` 复核。不能将上述假设值写成实际审计量或报价依据。

### 6.3 费用项与待询价项

| 费用项 | 计费口径 | 估算依据/假设 | 当前费用结论 |
|---|---|---|---|
| 对象存储容量 | GB-月，含版本/对象锁版本 | §6.2 公式与 `TBD-05` | `TBD`（`TBD-06`） |
| 请求费用 | PUT/LIST/GET/生命周期请求 | 每请求事件数、提交清单、验证读取次数 | `TBD`（`TBD-06`） |
| 日志归档存储/导出/检索 | 日志存储量 + 导出/查询请求 | 管理操作/访问/ACC 日志量 `TBD-11` | `TBD`（`TBD-06`/`TBD-11`） |
| ACC 与事务日志/备份 | 实例/托管规格、事务存储、HA、请求/吞吐 | 峰值事件率、恢复并发、HA 余量 `TBD-05`/`TBD-07` | `TBD`（`TBD-06`） |
| KMS/密钥 | 密钥月费 + 加密请求费 | 至少 2 个密钥及请求量 | `TBD`（`TBD-06`/`TBD-09`） |
| 私有端点/网络流量 | 端点小时费 + 数据传输 | 审计写入/读取流量 `TBD-05` | `TBD`（`TBD-06`） |
| 堡垒机/监控/告警 | 计算/许可/监控服务费 | 现有设施缺口 `TBD-08` | `TBD`（`TBD-06`） |
| 备份/跨区复制/DR（可选） | 复制流量 + 副本存储 | 冗余策略与保留期 | `TBD`（`TBD-06`/`TBD-07`） |

**费用结论：** 当前无任何供应商报价、币种或配额确认；不得虚构价格、总额或配额。资源审批前必须取得正式报价或供应商费用计算器确认，并由 Owner/财务书面批准。方案未默认采购 HSM/硬件；KMS 或自建密钥资源如新增须另行报批。

### 6.4 人员与运维角色

所需责任角色（不表示当前已配置人员或授权）：Owner（批准与政策）、基础设施/采购/财务（区域、供应商、预算）、存储/安全负责人（WORM、权限、KMS）、ACC 实现/平台负责人（事务日志、leader/fencing、HA）、应用/业务负责人（事件量口径与 fail-closed 接入）、合规/审计负责人（保留期/法务）、安全运营/SIEM/日志归档管理员（监控与导出）、独立 Reviewer（后续复核与验收）。具体人员分配、值班/告警响应与运维预算 `TBD`，须在资源审批/实施准备阶段明确。

### 6.5 备份、监控、告警与灾难恢复

- **备份/复制：** `RS-10` 为可选不可变冗余副本，不得替代原始运行态证据；副本须同等锁定与访问控制。
- **监控与告警：** `RS-09` 独立通道，覆盖写入失败、保留/配置变更、权限提升、日志导出中断、ACC leader/fencing 异常、清单物化失败/屏障未释放等；告警不得被存储管理员单方面关闭。
- **灾难恢复：** 需基于 ACC active/standby、事务日志备份/恢复、对象锁副本及 `V-06-02-06` 恢复验证；实际 RTO/RPO、跨区策略与费用未定，须在实施设计中明确并验证，不能假定已具备。

## 7. E. 风险、TBD 与证据缺口摘要

详见 `WP-06-01_APPROVAL_GATES_REGISTER.md`。关键事实：

- 设计风险已识别：`RK-05`（应用 VM root 提交前伪造/抑制）、`RK-06`（平台超级管理员最终控制）、`RK-12`（ACC 可用性/fencing/事务日志）、`RK-13`（Writer API 滥用）等为已知/结构性残余风险；Owner 需在批准决定中明确接受或附加条件。
- 供应商未验证：`RK-01`/`TBD-02`（Compliance Mode/WORM 不可绕过、管理日志独立保留）、`RK-02`/`TBD-03`（ACC 强一致事务日志/单飞行/物化屏障/fencing/条件写/快照）、`TBD-07` 配额。
- 参数未确认：`TBD-01`（供应商/区域）、`TBD-04`（保留期）、`TBD-05`（事件量/峰值）、`TBD-06`（报价/币种）、`TBD-08`~`TBD-11`（网络/IdP/KMS/break-glass/日志导出）。
- 运行验证全部未执行：§8 的 `V-06-01-01`~`V-06-06-05` 均为验证计划，不是测试结果；`V-06-06-05` 仅证明设计上定义了清单物化屏障测试方法，不证明实际系统已通过。
- 当前 `G4` 未因文档复核而修复，WORM/Object Lock 未完成运行验证。

## 8. 对工单关键问题的回答

1. **v1.3 是否具备正式批准所需设计完整性？** 独立 Reviewer 已确认 `AP-03a`～`AP-03c` 文档设计 `PASS`、`AP-03d`～`AP-03g` 文档设计 `PASS_WITH_DISCLOSURE`（覆盖 T1/T1-M 完整事务边界与恢复、leader fencing、快照隔离、fail-closed），设计文档层面的复核门槛已关闭。上述结论仅限文档设计；运行验证与供应商能力均未验证，不能表述为运行通过或 `G4` 已修复。
2. **哪些问题仅需 Owner 接受风险或明确政策？** 正式保留期政策（`TBD-04`，须在正式批准决定中关闭 `AP-04`，并须有合规/审计责任方的书面依据或确认，不能仅凭未说明依据的天数自动认定合规；不能留作后续未关闭门槛）、残余风险接受（如 `RK-05`/`RK-06`/`RK-12`/`RK-13`）。若保留期政策未确定或缺少合规/审计书面依据，Owner 只能选择暂缓并保持 `WP-06-01: NOT_APPROVED`。Owner 接受风险不等于供应商能力已验证。
3. **哪些必须先取得供应商书面确认？** `SUP-01`~`SUP-08`，尤其是 Compliance Mode 不可绕过、保留不可缩短、版本/条件写/强一致性、权限隔离、审计导出与配额；无书面证据前不得推定支持，不得进入资源采购/配置。
4. **哪些必须通过后续运行验证关闭？** §8 全部验证项：实际拒绝路径（root/管理员/break-glass）、独立日志、防篡改、fail-closed、恢复重建、单飞行并发、闭合仲裁、leader fencing、清单顺序物化屏障、快照隔离与持续写入完整性；未授权实施前均保持 `NOT_VERIFIED`。
5. **需要哪些外部资源、预算和人员？** 见 §6：独立归档账号/域、对象桶、HA ACC、日志归档域、KMS、私网端点、可选堡垒机/备份、监控；所有价格/配额 `TBD`；人员角色见 §6.4；未获 Owner 资源批准前不采购或开通。
6. **哪些事项必须作为实施前置条件？** 见 Gates Register：供应商书证、报价/配额/预算批准、环境/网络/IdP/KMS/break-glass/日志导出方案、独立实施授权（含隔离环境、范围、时间窗口、禁止事项、证据要求）。其中保留期政策（`AP-04`）属于**正式批准决定中必须关闭**的条件，同时也是实施基线；资源未批准或实施授权未签发不得修改源码/配置/测试或访问环境。
7. **是否存在足以阻止技术方案批准的重大缺口？** 未发现已证实的根本性设计矛盾；`AP-03a`～`AP-03g` 已获独立文档设计复核结论（`AP-03d`～`AP-03g` 为 `PASS_WITH_DISCLOSURE`），设计复核门槛已关闭。当前正式批准仍需 Owner 在同一决定中关闭 `AP-04`（正式保留期政策，须有合规/审计责任方的书面依据或确认）并处理 `AP-05`（残余风险接受）；若保留期政策未确定或缺少书面依据，只能选择选项 B 并保持 `NOT_APPROVED`。供应商能力、报价/配额和实施授权属于资源/实施前置，不随设计批准自动授予。

## 9. 交付与自检状态

- 本报告、`WP-06-01_APPROVAL_GATES_REGISTER.md`、`WP-06-01_OWNER_APPROVAL_DECISION_DRAFT.md` 与 `WP-06-01_APPROVAL_READINESS_SHA256SUMS.txt` 构成本工单交付物；
- 所有结论可追溯至固定 commit `d5347d3…` 的 v1.3 技术方案、执行报告、独立复核记录及 Owner 文档交付接受记录；R1 修订依据目标提交 `12f094d…` 的 R1 指令，R1 独立复核对象为 `0997f49…`（结论 `PASS_WITH_DISCLOSURE`），R2 为状态同步；
- 所有 `TBD`、`NOT_VERIFIED / NOT_EXECUTED` 与披露均保留；历史 R1 状态仅作为修订记录保留，当前 `AP-03d`～`AP-03g` 已更新为 `CLOSED / DESIGN_REVIEWED / PASS_WITH_DISCLOSURE`（仅文档设计）；R1/R2 修订仅创建审核仓库新 commit，不修改固定技术方案及历史 Owner 决定记录，未执行资源、环境、测试、部署或源码操作；
- 固定技术方案及此前正式交付文件未修改。

```text
WORK_ORDER: WO-WP-06-01-APPROVAL-READINESS
APPROVAL_READINESS: READY_FOR_OWNER_REVIEW
REVISION: R2
R1_REVIEW_COMMIT: 0997f49965afbc08ba3aec998a874d3c08122398
R1_REVIEW_CONCLUSION: PASS_WITH_DISCLOSURE
WP-06-01: NOT_APPROVED
OWNER_RESOURCE_APPROVAL: NOT_GRANTED
EXTERNAL_RESOURCE_PROVISIONING: NOT_AUTHORIZED
OWNER_IMPLEMENTATION_AUTHORIZATION: NOT_GRANTED
```