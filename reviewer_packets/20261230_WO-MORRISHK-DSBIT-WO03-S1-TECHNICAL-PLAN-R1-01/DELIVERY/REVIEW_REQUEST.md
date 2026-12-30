# WO-MORRISHK-DSBIT-WO03-S1 R1 — 技术方案与变更清单修订审阅请求

| 字段 | 内容 |
|---|---|
| 请求类型 | S1 技术方案与变更清单 R1 修订审阅（非实施、非授权申请） |
| 工单 | `WO-MORRISHK-DSBIT-WO03-S1`（所属 `WO-MORRISHK-DSBIT-WO03`） |
| 提交日期 | 2026-12-30（Asia/Shanghai） |
| 针对版本 | 上一版提交 `a58925651f4053ffa5ceccdfd9347cf127a0400d`；审核结论 `NEEDS_REVISION` |
| 本包状态 | `R1_PENDING_REVIEW`（待复核；不宣称 PASS） |
| 合同基线 | Business API v1 R03 @ `e84940b0b5b98c395b1302c3e30cc76e0cfc9c39`（`OWNER_FROZEN`） |
| Owner 正式决策 | D-03=C（服务层受控只读查询）；D-15=foundation（规范实施基线，rev1 不合并）；2026-12-30 `OWNER_DECIDED` |
| S0 状态 | `COMPLETED_WITH_DISCLOSURE` / `PASS_WITH_DISCLOSURE`（Owner 基于执行报告评估） |
| WO-03 整体状态 | `PROPOSED_NOT_APPROVED`（未改变） |
| 授权状态 | S1～S5 全部 `NOT_GRANTED`；D-16 继续使用合成数据、`OWNER_DECISION_REQUIRED` |
| 本包性质 | R1 文档修订送审；未执行源码、DDL、回填、迁移、角色 ACL、配置或认证修改；不构成 S1 实施授权申请/批准 |

## 1. 请求审阅的交付物

1. `WO-MORRISHK-DSBIT-WO03-S1_TECHNICAL_PLAN.md` — S1 技术方案（R1）。
2. `WO-MORRISHK-DSBIT-WO03-S1_CHANGE_LIST.md` — S1 变更清单（R1）。
3. `WO-MORRISHK-DSBIT-WO03-S1_R1_REVISION_RESPONSE.md` — 对 F-01～F-12 及编码文字的逐项修订响应矩阵。
4. `SHA256SUMS` — 上述三份文档与本 `REVIEW_REQUEST.md` 的 SHA-256 清单。
5. `REVIEW_REQUEST.md` — 本文件。

核验方式（只读）：在 `DELIVERY/` 目录执行 `sha256sum -c SHA256SUMS`，或 PowerShell 逐项 `Get-FileHash -Algorithm SHA256` 对照清单。

## 2. R1 主要修订点（请重点复核）

| 编号 | 修订内容 |
|---|---|
| F-01 | PBK 新增数据库 `BEFORE UPDATE` 不可变触发器（仅允许 `NULL → 合法 PBK`）与 `BEFORE INSERT` 必填触发器；创建/首次赋值/审计同一事务；回填正常写权限且不得禁用触发器或使用 owner/超级用户绕过 |
| F-02 | PBK 迁移拆为 `0004-A`（nullable/CHECK/索引/触发器）→ `DATA-01` 幂等回填并验证 → `0004-B` `SET NOT NULL`；明确停写窗口、旧版无 PBK 插入被拒绝、新版唯一写入部署顺序及回滚限制 |
| F-03 | 保留/预检现有复合外键 `documents(document_id,current_version_id) → document_versions(document_id,version_id) ON DELETE RESTRICT`（S0 本地只读确认），缺失则补建；统一锁顺序 `documents→document_versions→products→product_documents`，补充并发/不一致失败关闭与测试 |
| F-04 | 列出实际 `IdentityState` 六值与主要转换；删除非 CONFIRMED 统一合并映射；仅 `CONFIRMED` 输出双 CONFIRMED，三闸门下其余状态 403(b) 不可见；C-02 保持 Owner 待确认 |
| F-05 | `dsbit_business_read` 独立只读角色改为必选最小权限边界；`S1-C` 单独授权但为 S2 对外暴露前置门禁；补充负向权限测试与 URL 角色断言 |
| F-06 | 明确 `data_version` 受控聚合字段、每事务每产品恰好一次原子 `+1`、并发/回滚、文档版本变化同事务递增全部 active 关联产品、全部写路径清单与 tracker 防绕过测试 |
| F-07 | `product_documents` 三字段一致性 CHECK 与已解除行不可修改/清空触发器；解除要求操作者/时间/原因非空 |
| F-08 | `ARCHIVED` 恢复明确事件筛选、排序、唯一候选/前态约束及缺失/重复/多前态/不匹配停止条件 |
| F-09 | JSONL 审计明确文件 ACL、锁/并发、append+fsync、seq+prev_hash+record_hash+HMAC、轮转不断链、失败关闭；声明 S1 JSONL 不是生产不可篡改审计，生产 WORM/SIEM 另授权 |
| F-10 | 当前指针为空时 API-04 默认返回 200 `items=[]`，Admin `include_history=true` 返回全部保留版本且 `is_current=false`；非空非法/归档指针 503 |
| F-11 | 旧 `product_identities.product_business_key` 全读路径停用、不写入/不回退/不输出；增加旧字段与新列不一致测试 |
| F-12 | `product_documents` 两外键必须 RESTRICT/NO ACTION，存在 CASCADE 先改 RESTRICT；父产品/文档存在 active 或历史关联时不得删除，禁止级联删除历史关联 |
| 编码文字 | 统一为“128-bit 无符号整数，MSB-first 固定宽度 26 位 Crockford Base32 编码，高位补 2 个零位” |

## 3. 其他请复核点

- 是否保持目标/合同/授权边界：仅文档修订，未修改 v4 `src/icpdf/api`、Morrishk 源码、0002/0003 迁移、数据库、配置；WO-03/S1～S5/D-16 状态未变。
- 新迁移顺序（`0004-A` + `0005` → 新版 Admin 部署 → `DATA-01` → `0004-B`）及 `S1-B1`/`S1-B2` 授权拆分是否清晰、无自相矛盾。
- 锁顺序、`data_version` 写路径清单、回滚限制与测试矩阵是否覆盖审核意见。
- 新增 `S1-SRC-16..19/26`、`S1-TEST-09`、`S1-CFG-07`、`S1-OPS-03` 编号是否完整可追踪。
- `DELIVERY/SHA256SUMS` 与根 `SHA256SUMS.txt` 是否可复算通过；无 Secret/Token 泄露。

## 4. 已披露限制与未验证项

- R1 仅为文档修订，无任何实际代码/DDL/回填/迁移/配置执行，无测试运行结果；测试矩阵为设计。
- F-03 现有复合外键依据 S0 本地隔离库只读证据；R1 未重新连接该数据库核验，方案要求迁移前 preflight 复验。F-04 六值/转换依据本地 Ds Bit Admin 源码基线 `a97fda181a38a502976a3ec544e56c78bbaff1d2` 只读核对；未改动源码。
- 本地 Keycloak 运行态仍不可达；真实 Realm/Client/Scope/Token/Admin Client/allowlist 未验证，S1 仅测试夹具，真实 E2E 属 S3 `BLOCKED/PENDING_S3`。
- D-16 仍 `OWNER_DECISION_REQUIRED`，仅合成/固定测试数据；R03 实现验收矩阵仍未执行。
- C-01～C-05 仍待 Owner 确认；C-02 无合并默认值；`S1-C` 正式只读角色未授权/未实施前不得对外暴露 S2。
- 本包哈希已本地复算，但不代替独立复核人复算与远端 HEAD 检查。

## 5. 请求结论

请独立复核人/Owner 只读审阅 R1 修订包，确认 `NEEDS_REVISION` 各项是否已按审核意见完成针对性修订，并对剩余 C-01～C-05、迁移/回滚/测试设计给出独立意见。本请求不构成审核通过、合同修改或任何实施批准。
