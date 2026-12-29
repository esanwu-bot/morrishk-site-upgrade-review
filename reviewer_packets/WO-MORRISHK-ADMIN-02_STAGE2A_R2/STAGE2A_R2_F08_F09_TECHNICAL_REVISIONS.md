# Stage 2-A R2 技术修订：F-08（revision/无变化更新）与 F-09（COMMIT 不确定性）

- 日期：2026-12-29
- 性质：规范性设计修订；未编写实现代码、未执行数据库操作或测试、未创建 fixture
- 基线：R1 固定提交 `39441be1bfb2ff2ba5e61dd3d2395f0e70abe368`
- 效力：与 R1/R0 文档冲突时以本 R2 为准；API 合同仍为 `PROPOSED_NOT_FROZEN`

## 1. F-08：无变化更新与 revision 恢复歧义

### 1.1 无变化更新（NO_CHANGES）规则

1. 编辑请求通过白名单、类型/长度、`revision` 校验后，在事务内锁定产品行并对“可编辑字段”计算目标值：
   - 可编辑字段集合维持：`SmallCat`、`Mid`、`Description`、`Quantity`、`UnitPrice`。
   - 仅比较请求实际提供的字段（未提供字段保持当前值）；比较使用服务端规范化后的值与数据库当前值（与 revision canonical value 使用相同规范，见 §2）。
2. 如果没有任何字段的实际值发生变化（提交值与当前值全部相同）：
   - 返回 HTTP **422**，业务码 **`42202`**，`message = "NO_CHANGES"`，`data = null`；
   - 不执行 `UPDATE snsii_product`，不更新 `snsii_product_search`；
   - 不写 `pending_commit`/`committed`/`failed` 审计事件；事务直接结束（可回滚/关闭，不提交业务修改）；
   - 不产生 `revision` 变化。
3. 只要至少一个字段发生变化，才进入后续写流程；此时必须满足 `before_revision !== expected_after_revision`（服务端断言）；若不满足，视为内部一致性错误，回滚并返回 409/`40902`，不写 pending。
4. 判定必须基于服务端锁定读取的当前值与服务端规范化后的提交值，不依赖客户端“是否认为改了值”。

### 1.2 恢复状态机对 F-08 的防御规则

正常路径因 §1.1 不应产生无变化 update 的 pending 记录；但恢复程序必须按以下防御规则处理历史/异常记录：

- 若 `action=product.update` 且 `before_revision === expected_after_revision`：
  - 无论当前数据库 revision 为何值，均不得自动判为 `committed` 或 `failed`；
  - 追加 `recovery_unresolved`，`reason="revision_ambiguous_no_change"`，进入人工核查；
  - 不修改业务表，不把该 operation 标为已成功/已失败。
- 正常 update pending（`before_revision !== expected_after_revision`）恢复判定：
  - 当前 revision == `expected_after_revision` → 追加 `committed`（`recovered=true`，`reason="revision_matches_after"`）；
  - 当前 revision == `before_revision` → 追加 `failed`（`recovered=true`，`reason="revision_matches_before"`）；
  - 其他情况 → `recovery_unresolved`。
- create pending：
  - `before_revision` 必须为 `null`；若为非 null → `recovery_unresolved`（`reason="invalid_create_before_revision"`）；
  - 按 `product_id` 查到行且当前 revision == `expected_after_revision` → `committed`；
  - 按 `product_id` 查无行 → `failed`（`reason="product_absent"`）；
  - 查到行但 revision 不匹配或异常 → `recovery_unresolved`。
- 恢复扫描仍遵守：已存在 `committed`/`failed`/`recovery_unresolved` 的 operation 不重复处理；遇到 `recovery_unresolved` 不再自动改写，等待人工处理。

### 1.3 必测项（Stage 2-C）

1. 提交与当前值完全相同的 `PATCH`：返回 422/`42202` 且 message 为 `NO_CHANGES`；DB 产品/搜索行不变；审计文件无新增 `pending_commit`/`committed`/`failed` 记录。
2. 提交仅一个字段变化：正常进入事务并写审计、更新产品与搜索行；`before_revision != expected_after_revision`。
3. 强制构造 `before_revision == expected_after_revision` 的 pending 记录（测试注入）：恢复后产生 `recovery_unresolved`（reason `revision_ambiguous_no_change`），不产生 committed/failed，不改业务表。
4. 大小写/空串/NULL/前导零/小数位等类型规范化测试：同一数据库行经不同 PDO 获取类型（字符串/整数）转换后得到相同 revision；`UnitPrice` `12.5` 与 `12.50000` 规范化为同一 `"12.50000"`；`NULL` 与空串保持不同 revision。
5. 更新后从数据库重新读取行计算 revision，必须等于服务端写入前计算的 `expected_after_revision`。

## 2. Revision 精确规范化规范（PHP 7.4 / PDO / MySQL 5.7）

### 2.1 固定字段顺序与 JSON 类型

对下表 20 个字段按固定顺序组成 JSON 对象（紧凑、无多余空白）：

```json
{
  "id": "10001",
  "PartNumber": "SYN-0001",
  "PartUrl": "syn-0001",
  "BigCat": "1",
  "SmallCat": "5",
  "Mid": "1",
  "Description": "合成测试产品",
  "Quantity": "10",
  "InStock": "0",
  "UnitPrice": "12.50000",
  "ImgId": "0",
  "PdfId": "0",
  "DataAttr": null,
  "PriceNew": null,
  "Md5": "…32位…",
  "Image": null,
  "Pdf": null,
  "IsPut": "0",
  "Lifecycle": "1",
  "RoHS": "1"
}
```

规则：

1. **所有非 NULL 字段值在 canonical JSON 中均为 JSON 字符串**（不把整数写成 JSON number，不把 decimal 写成 float）；`NULL` 写为 JSON `null`。
2. 键顺序固定为上述 20 项，不按字母序、不省略字段；不允许额外字段。
3. 字符串按数据库存储值原样参与（UTF-8 字节）：不做 trim、不转小写、不改变 Unicode 规范化；`NULL` 与空字符串 `""` 严格区分（如 `Image`/`Pdf`/`DataAttr`/`PriceNew`）。
4. 编码固定使用 `json_encode($object, JSON_UNESCAPED_UNICODE | JSON_UNESCAPED_SLASHES | JSON_THROW_ON_ERROR)`（PHP 7.4 支持 `JSON_THROW_ON_ERROR`）；编码失败即失败关闭，返回 500/`50000` 或 409/`40902`，不得用空串/替代值继续。
5. 对上述 UTF-8 JSON 字节串计算 `hash('sha256', $json)`，小写十六进制；最终 revision 固定为 `sha256-<64位小写hex>`。

### 2.2 字段类型转换（与 PDO 返回类型无关）

实现必须先按 schema 显式转换，禁止直接把 PDO 取出的混合类型拼进 JSON：

| 字段 | schema 类型 | canonical 转换 |
| --- | --- | --- |
| `id` | int(8) | 非负整数十进制字符串（无前导零；`0` 为 `"0"`） |
| `PartNumber` | varchar(50) | 原样 UTF-8 字符串 |
| `PartUrl` | varchar(50) | 原样 UTF-8 字符串 |
| `BigCat` | smallint(2) | 有符号整数十进制字符串（按实际整数规范，无前导零；负数保留 `-`） |
| `SmallCat` | smallint(3) | 同上 |
| `Mid` | int(5) | 同上 |
| `Description` | varchar(100) | 原样 UTF-8 字符串 |
| `Quantity` | int(8) | 有符号整数十进制字符串 |
| `InStock` | int(8) | 有符号整数十进制字符串 |
| `UnitPrice` | decimal(10,5) | 精确十进制字符串，固定 5 位小数，整数部分无多余前导零（除单个 `0`）；例如数据库 `12.5`/`12.50`/`12.50000` 均规范为 `"12.50000"`；非法/超精度直接失败关闭 |
| `ImgId` | int(6) | 有符号整数十进制字符串 |
| `PdfId` | int(6) | 有符号整数十进制字符串 |
| `DataAttr` | text NULL | NULL→`null`；非 NULL 原样 UTF-8 字符串（保留旧格式 `^` 或 JSON 文本原貌） |
| `PriceNew` | text NULL | 同上 |
| `Md5` | char(32) | 原样 UTF-8 字符串（数据库存储值；不重新补空格/改大小写） |
| `Image` | varchar(200) NULL | NULL→`null`；非 NULL 原样 UTF-8 字符串（内部哈希使用，不对外返回原值） |
| `Pdf` | varchar(200) NULL | 同上 |
| `IsPut` | tinyint(1) | 有符号整数十进制字符串 |
| `Lifecycle` | tinyint(2) | 有符号整数十进制字符串 |
| `RoHS` | tinyint(2) | 有符号整数十进制字符串 |

补充：

- 整数转换用严格校验：输入必须为整数或纯整数字符串（可含负号），不接受浮点数、`null`、空串、带小数点/科学计数法/前导 `+` 的字符串；使用 `sprintf('%d', ...)`/规范化十进制的确定性逻辑，避免 `(int)` 静默截断。范围按对应 MySQL 类型范围检查。
- `UnitPrice` 禁止使用 PHP float：仅接受整数/字符串，按字符串去空格、拆分整数与小数，小数不足 5 位补零、超过 5 位拒绝（或按字段规则在提交前已返回 422，不在 canonical 阶段静默四舍五入）；整数部分去除多余前导零，最大值不超过 `99999.99999`；输出 `"<int>.<5位小数>"`。
- PDO 建议统一设置 `PDO::ATTR_EMULATE_PREPARES => false` 与 `PDO::ATTR_STRINGIFY_FETCHES => true`，但上述规范化不得依赖该设置；正常化和 revision 结果必须在不同 PDO 设置/不同取值类型下一致。
- `expected_after_revision` 必须由服务端在事务内用将写入数据库的同一规范化值计算；更新/插入后从数据库重读整行计算 revision 校验与预期一致，不一致即失败关闭回滚（防止写入值与计算值偏差）。

### 2.3 参数方向

- 客户端 `PATCH` 请求的 `revision` 必须为字符串 `sha256-<64位小写hex>`，仅用于与事务内由数据库当前行计算出的 revision 做严格字符串比较（常量时间比较可选）；绝不接受客户端提供的“新 revision”。
- 比较前不把客户端 revision 转小写或 trim；格式非法直接 422/`42201`；格式合法但不匹配返回 409/`40903`。

## 3. F-09：COMMIT 结果分类与审计处理

### 3.1 问题定义

`COMMIT` 发出后，如果连接中断/超时/无响应，应用无法区分“MySQL 已提交成功但响应丢失”与“MySQL 未提交”。客户端未收到成功响应 **不能** 等同于数据库未提交；直接追加 `failed` 会导致恢复程序跳过该 operation，永久掩盖可能已提交的产品修改。

### 3.2 提交结果分类（唯一允许的实现逻辑）

| 结果类别 | 判定条件（实现必须显式分类） | 审计处理 | 恢复是否处理 | API 响应 |
| --- | --- | --- | --- | --- |
| 明确成功 | `COMMIT` 调用正常返回成功，连接未报错 | 追加 `committed`（失败则告警，保留 pending） | 已有 committed，跳过 | 201（create）/200（update） |
| 明确未提交 | 在发出 `COMMIT` 前业务语句/校验失败并已确认回滚；或数据库以确证未提交的错误拒绝且回滚已被确认（不能仅凭异常类型猜测） | 追加 `failed`（如审计写入失败则保留 pending 并告警） | 已有 failed，跳过 | 按原错误返回（4xx/5xx，不返回成功） |
| 提交结果不确定 | `COMMIT` 已发出，但连接中断/超时/无响应/驱动异常/任何无法确认 commit 是否生效的情形 | **保留 `pending_commit`，不得追加 `failed`，不得追加 `committed`**；记录错误日志并告警 | 是：交由恢复程序按 §1.2/§3.3 核对 | HTTP **503**，code **`50301`**，`message = "COMMIT_RESULT_UNKNOWN"` |

强制规则：

1. 只有“明确未提交”分类允许追加 `failed`；不得把“客户端收到异常”直接映射为未提交。
2. 对不确定提交，业务代码不得尝试在已异常连接上执行 `ROLLBACK` 并据此写 failed；应关闭/丢弃该连接，保留 pending，交由恢复。
3. 不确定提交的响应不得是 2xx；503/`50301` 表示结果未知需恢复/查询核对，不作为“操作失败且无修改”的断言。
4. 若 `COMMIT` 明确成功后追加 `committed` 失败：保留 pending，触发告警；下次恢复核对 revision 后补记 committed。此情形与 F-09 的不确定提交区分开，但都保留 pending。
5. 任何恢复追加都必须经 R1 定义的持久化适配器（PHP>=8.1 `fsync` 或 PHP 7.4 已实测外部助手）；无法持久化则不得写业务数据。

### 3.3 恢复扫描与并发

- 恢复程序遵守 R1 §5 与 R2 §1.2：只读隔离测试库业务表、只追加审计记录、不修改业务表、不访问 `morris`。
- 不确定提交留下 pending 后，恢复程序读取当前 revision：
  - update 且 before != after：current == after → committed；current == before → failed；其他 → unresolved；
  - create：row exists & rev == after → committed；row absent → failed；其他 → unresolved。
- 恢复遇到数据库锁等待/连接失败：不得猜测；保持 pending 或（在可持久化时）标记待重试告警；不得自动写 committed/failed。下一次恢复可重试。
- 恢复程序同一时刻只允许一个实例运行（文件/互斥锁）；追加失败保留 pending，不删除原始行。
- 不确定提交后若应用立即发起恢复扫描，应先使用独立新连接检查；原连接因状态不明直接关闭，不将其用于后续 SQL。

### 3.4 必测项（Stage 2-C）

使用隔离测试库与测试替身/受控连接故障注入（不得对生产或 `morris`）：

1. `COMMIT` 明确成功 → committed 记录，HTTP 2xx。
2. 提交前业务失败且确认回滚 → failed 记录，HTTP 非 2xx，数据库无修改。
3. **提交已成功但客户端收到连接中断/异常**（受控测试替身实际执行提交后抛出连接异常）→ 不写 failed；保留 pending；HTTP 503/`50301`；恢复扫描核对 revision == expected_after → 补记 committed；产品修改存在且可解释。
4. `COMMIT` 发出后连接中断且数据库实际未提交（测试替身回滚后模拟断线）→ 不写 failed；保留 pending；恢复核对 revision == before（before != after）→ 补记 failed。
5. `COMMIT` 发出后不确定且数据库状态被改为 before/after 之外的未知值 → 恢复追加 `recovery_unresolved`，不写 committed/failed，不改业务表。
6. 恢复追加失败 → pending 保留，不丢记录，下一次恢复可重试。
7. 不确定提交 API 返回 503/`50301`，不返回成功；审计日志与响应均不含密码、Cookie、Session ID、CSRF Token、数据库凭据。

## 4. API 合同修订（待冻结）

在原 R1/R0 合同草案基础上增加/明确以下错误码（合同仍为 `PROPOSED_NOT_FROZEN`，需后续冻结）：

| HTTP | code | message/含义 | 场景 |
| ---: | ---: | --- | --- |
| 422 | `42202` | `NO_CHANGES` | 编辑请求所有提供字段与当前值一致，未执行任何写入/审计 |
| 503 | `50301` | `COMMIT_RESULT_UNKNOWN` | 写操作 COMMIT 结果不确定，pending_commit 保留，等待恢复核对；不表示成功或已回滚 |

- 原 `409/40903`（revision 冲突）、`409/40902`（一致性/保护错误）、`422/42201`（字段校验/禁止字段）保持不变。
- 前端对 422/`42202` 显示“没有需要保存的更改”；对 503/`50301` 提示“保存结果待确认，请刷新详情/稍后核对”，不应自动重复提交写请求（重复提交可能触发幂等/唯一冲突或 revision 冲突，按既有规则处理）。

## 5. 范围与保留披露

1. 本 R2 只修订设计规范，不修改 R1/原 Stage 2-A 固定提交，不写源码，不创建/授权 fixture，不开始 Stage 2-B/C。
2. 保留 F-02 披露：PHP 7.4 外部持久化助手仍为设计方案，尚未实现/实测；Stage 2-C 必须经实际中断/失败注入验证持久化行为，无法验证即禁用写接口（503/40902 或启动禁用写接口）。
3. 保留 F-06 披露：Stage 1 F-01～F-04 修正仍未进入固定源码提交，F-02 PID 场景仍仅静态检查。
4. 保留 F-07 历史披露：原 Stage 2-A 17 项哈希未由 Reviewer 独立复算；R1 5/5 独立复算通过仅适用于 R1 包；R2 清单仍未独立复算。