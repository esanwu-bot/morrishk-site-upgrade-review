# WO-MORRISHK-DSBIT-WO03-S1 R1 修订响应矩阵

| 字段 | 内容 |
|---|---|
| 修订日期 | 2026-12-30（Asia/Shanghai） |
| 针对审核 | `NEEDS_REVISION`（审核对象提交 `a58925651f4053ffa5ceccdfd9347cf127a0400d`） |
| R1 状态 | 待复核（`R1_PENDING_REVIEW`）；不宣称 PASS |
| 修订范围 | 仅 S1 技术方案与变更清单文档；未执行源码/DDL/回填/配置/Keycloak 操作 |
| 授权状态 | WO-03 `PROPOSED_NOT_APPROVED`；S1～S5 `NOT_GRANTED`；D-16 合成数据不变 |

| 编号 | 审核问题 | R1 处理位置与内容 | 状态（设计层面） |
|---|---|---|---|
| F-01 | PBK 不可变缺少数据库保障 | 技术方案 §3.1、变更清单 `S1-DB-01A`/`S1-SRC-22`/`S1-TEST-01`：新增 `BEFORE UPDATE` 触发器，仅允许 `NULL → 合法 PBK`，禁止修改/清空；`BEFORE INSERT` 阻断无 PBK 新建；创建/首次赋值/审计同一事务；回填使用正常写权限且禁止禁用触发器/超级用户绕过；测试触发器与事务回滚 | 已纳入 R1 设计 |
| F-02 | PBK DDL 与回填顺序冲突 | 技术方案 §3.1、变更清单 §1/`S1-DB-01A`,`S1-DB-01B`,`S1-DB-06`,`S1-SRC-26`：拆为 `0004-A`（nullable/CHECK/索引/触发器）→ `DATA-01` 幂等回填验证 → `0004-B` `SET NOT NULL`；明确停 Admin 写窗口、旧写拒绝、新版唯一写入部署顺序；`s1_migration_gate` 校验阶段 | 已修订 |
| F-03 | 当前版本指针缺少同文档约束 | 技术方案 §3.2、变更清单 `S1-DB-03`,`S1-DATA-02/05`,`S1-TEST-02`：R1 明确 S0 本地实库已确认 `documents(document_id,current_version_id) → document_versions(document_id,version_id) ON DELETE RESTRICT` 复合外键；preflight 断言存在/有效，缺失先补建；统一锁顺序 `documents→document_versions→products→product_documents`；跨文档/非 VALID/归档指针测试失败关闭 | 已修订 |
| F-04 | 非 CONFIRMED 身份统一合并映射有风险 | 技术方案 §2.3/§3.5、变更清单 `S1-SRC-19`/`S1-TEST-05`/§9：列出实际六值与主要转换；移除 `PENDING_BRAND/PENDING` 合并默认；仅 CONFIRMED→双 CONFIRMED；三闸门下非 CONFIRMED 不可见 403(b)，不进入 DTO；C-02 保持 Owner 待确认，若需公开须合同澄清 | 已修订 |
| F-05 | 只读数据库角色被标为可选 | 技术方案 §1.2/§2.4/§4.3、变更清单 `S1-DB-05`/`S1-CFG-01`/`S1-TEST-08`/§8：改为必选最小权限角色 `dsbit_business_read`（schema USAGE+五表 SELECT、无写/DDL、不得访问 `product_read`）；`S1-C` 单独授权但为 S2 对外暴露前置门禁；负向权限测试与连接角色断言 | 已修订 |
| F-06 | data_version 递增规则不精确 | 技术方案 §3.4、变更清单 `S1-DB-02`/`S1-SRC-16`/`S1-SRC-22/23`/`S1-TEST-09`：定义受控聚合字段、每事务每产品恰好一次原子 `+1`、统一锁顺序、文档当前版本/状态/归档同事务递增全部 active 关联产品、枚举 create/update/identity/lifecycle/link/unlink/doc/parser/repair 写路径、纯审计不递增、tracker 防绕过测试 | 已修订 |
| F-07 | unlink 三字段缺少完整性约束 | 变更清单 `S1-DB-04`/`S1-TEST-03`、技术方案 §3.3：增加三字段全 NULL 或全非 NULL 且操作者/原因非空 CHECK；新增已解除行不可修改/清空/恢复的 `BEFORE UPDATE` 触发器 | 已补充 |
| F-08 | ARCHIVED 恢复依赖审计但规则不清 | 技术方案 §3.2、变更清单 `S1-DATA-03`/`S1-DB-03`：明确事件码/对象/文档版本匹配、`occurred_at DESC, audit_id DESC`、唯一候选且前态 ∈ `{WITHDRAWN,INVALIDATED}`，缺失/重复/多前态/不匹配/读失败停止并输出冲突；与 0005 同事务 | 已补充 |
| F-09 | JSONL 可写日志不等于不可篡改审计 | 技术方案 §2.5、变更清单 `S1-SRC-10/17`/`S1-CFG-04/07`/`S1-TEST-07`：明确目录文件 ACL、锁/并发、append+fsync、seq+prev_hash+record_hash+SHA256/HMAC、轮转不断链、失败关闭；声明 S1 JSONL 仅隔离证据，生产 WORM/SIEM 另授权 | 已补充 |
| F-10 | 当前指针为空时 API-04 行为不明 | 技术方案 §3.2、变更清单 `S1-TEST-02`/`S1-TEST-04`：明确默认 `include_history=false` 返回 200 `items=[]`；Admin `include_history=true` 返回全部保留版本且 `is_current=false`；非空非法/归档指针 503 | 已补充 |
| F-11 | 旧 identity PBK 字段读取路径未明确停用 | 技术方案 §3.1、变更清单 `S1-SRC-20/22`/`S1-DATA-01`/`S1-TEST-01`：所有规范读路径只读 `products.product_business_key`；旧 identity 字段只保留历史、不再写入/回退/输出；preflight 统计旧值非空与不一致；测试旧字段不同/非法时不影响新值 | 已补充 |
| F-12 | 关联历史未防父记录删除/级联 | 技术方案 §3.3、变更清单 `S1-DB-04`/`S1-DATA-04`/`S1-TEST-03`：preflight 断言两外键 RESTRICT/NO ACTION，存在 CASCADE/SET NULL 先改 RESTRICT；任何父产品/文档删除在存在 active 或 unlinked 历史时被拒绝；禁止级联删除历史关联 | 已补充 |
| 文字 | 十进制/编码描述不准确 | 两份文档统一为“128-bit 无符号整数，MSB-first 固定宽度 26 位 Crockford Base32 编码，高位补 2 个零位”；给出 0/最大值向量 | 已修正 |
| 测试/回滚 | 测试矩阵/迁移顺序/回滚需更新 | 技术方案 §6、变更清单 §6/§7/§8：新增 `S1-TEST-09` data_version、强化 PBK/版本/关联/迁移/审计/角色测试；回滚按 PBK 两阶段、版本、关联、版本号、服务层、角色分组更新并保留不可逆限制 | 已更新 |

## 状态说明

- 本响应矩阵为编制方对审核意见的修订说明，不是独立复核结论；R1 需重新提交审核仓库独立分支复核。
- 未改变：R03 `OWNER_FROZEN`；D-03/D-15 `OWNER_DECIDED`；S1 审核状态仍为待复核；WO-03 `PROPOSED_NOT_APPROVED`；S1～S5 `NOT_GRANTED`；D-16 合成数据。
