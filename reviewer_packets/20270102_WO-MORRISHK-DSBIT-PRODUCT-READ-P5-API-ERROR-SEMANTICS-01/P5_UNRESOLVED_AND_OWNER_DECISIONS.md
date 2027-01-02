# P5 REV2 未解决事项与 Owner 决策请求

> 本文件仅为状态披露与决策请求，**不构成**任何后续执行的授权。以下选项均未执行。

## U-1（BLOCKED）冲突/重复记录（`ProductReadAmbiguityError`）的对外响应语义未被 `product.read v4` 契约定义

### 事实

- 触发条件：`PostgresProductReadRepository.get_by_document_id` 查询同一 `document_id` 返回多于 1 行（已确认路径与待确认路径两张独立表均命中同一文档）时，抛 `ProductReadAmbiguityError`（`postgres_repository.py` L123-L128，固定消息，不含 document_id 或行数据）。
- 当前行为：`handlers.py` 无专用分支，落入 L756-L772 `except Exception` → `_internal_error_response()`（L300-L316）→ HTTP 500、空 body、无挑战头、无 JSON、无错误码；`debug=False/True` 相同。
- 契约状态：冻结 v4 契约第 26 行明确“500 空体 / 422 / `lifecycle_status` 仍不在契约内”；全文未定义冲突/重复记录的状态码、错误码、响应体或业务语义。
- 源码自述：`handlers.py` L50-L61 明确空 500 是“minimal safety measure for a situation the frozen contract does not define”“the exact body/format for internal errors still needs a separate Owner decision”；`repository.py` L39-L49 说明冲突由既有通用内部错误路径转成空 500 且不泄漏数据。
- 风险面：该行为 fail-closed，不泄漏记录数据，也不会被误判为 200/403；但调用方（如 Morrishk BFF）只能看到无结构的 500，无法区分“冲突数据”与其他内部错误，也无法获得契约定义的错误码或 correlation_id（审计日志侧有 `internal_error` 事件与 correlation_id）。

### 为什么本工单不能自行修复

REV2 明确：“若契约未定义冲突、重复记录的 HTTP 状态码或错误语义，不得自行新增错误码、状态码或业务语义”“无法确认的部分标记为 `BLOCKED` 或 `PASS_WITH_DISCLOSURE`，提交证据供 Owner 决策”“不得以测试通过替代契约依据”。因此未修改 Ds Bit 生产代码，仅新增 1 个 DB-free 测试固化当前 fail-closed 安全属性（非契约形状）。

### 需 Owner 决策的选项（三选一或另行指示）

- **选项 A — 接受现状，不改契约**
  - 含义：确认空 body 500 作为契约外内部错误的最小安全措施继续保留；P5 冲突项按“接受披露/现状”关闭，不视为契约响应。
  - 后续（另立工单，不在本工单）：在契约或运维文档中注明 500 为契约外内部错误；监控/告警与隔离测试数据治理另行安排。
- **选项 B — 修订契约，定义冲突响应**
  - 含义：另立契约变更（v4 addendum 或 v5），由 Owner 冻结冲突场景的 HTTP 状态码（例如 409 或 500，由 Owner 定）、响应体（是否 `{error:{code,message,correlation_id}}`）、错误码常量、`message` 固定常量、是否带挑战头、审计字段、以及防枚举影响（是否会成为 document_id 存在性侧信道，需要与 AC-5 一并评估）。
  - 契约冻结后另行授权 Ds Bit 代码修改与测试，并明确验证方式（是否允许重启 PID `78144`、是否允许启动临时隔离 API 实例及端口/依赖/隔离边界、是否允许 DB fixture 写入或只读既有隔离库）。
- **选项 C — 数据治理优先**
  - 含义：若确认冲突记录仅存在于隔离测试数据、生产/业务数据不存在跨表重复，可另立工单（需 DB 写与可能的 Schema/唯一约束修改授权）清理并加约束；本工单不执行任何 DB 写入或 Schema 修改。

### 本工单建议（仅供参考，不构成决定）

若 Owner 以“不扩大契约、不新增语义”为当前原则，选项 A 与 REV2 边界最一致；若需要调用方对冲突有可编程处理能力，则需走选项 B 的契约变更流程，并同步评估防枚举（AC-5）影响。

## U-2（NOT_EXECUTED）运行中 Ds Bit API 的实时 HTTP 证据

- 边界：REV2 禁止停止、重启、替换 PID `78144`；且明确“临时隔离 API 实例：本 REV2 不授权启动”。因此未对运行中服务发起请求，也未启动任何新实例。
- 当前证据替代：冻结契约文本 + 源码路径核对 + DB-free synthetic `TestClient` 行为捕获（252 passed）。
- 若 Owner 需要实时实例证据：需另行书面授权，并明确以下边界（本工单不启动）：
  - 方式：临时隔离实例（启动命令、绑定端口、仅 `127.0.0.1`、依赖的配置/环境变量、与 PID `78144` 及真实 Keycloak/DB 的隔离边界），或指定重启窗口允许重启现有实例；
  - 验证用 Token 的获取方式与最小权限（仅 `product.read` scope）；
  - 允许访问的测试数据范围（只读既有隔离库数据，或另行授权 fixture 写入）。

## U-3（NOT_EXECUTED）仓库层冲突路径的 DB 集成测试

- `tests/integration/test_product_read_wp04_mapping.py` 的 `db_url` fixture 会执行 `reset_and_migrate` / `reset_and_seed_wp04`（数据库写入/重建），违反 REV2“禁止数据库写入、Schema 修改及测试数据持久化”，本次未运行、未改动。
- 若需在仓库层对真实 PostgreSQL 冲突查询做只读验证：需 Owner 明确授权对**已预置数据的既有隔离测试库**做只读连接（不得执行任何写入/migrate/seed），或另行授权 fixture 写入。
- 当前已有证据：`postgres_repository.py` L111-L129 源码核对确认 `LIMIT 2` + `fetchall()`、0 行 → `ProductNotFoundError`、>1 行 → `ProductReadAmbiguityError`；HTTP 层由新增 synthetic 测试覆盖。
