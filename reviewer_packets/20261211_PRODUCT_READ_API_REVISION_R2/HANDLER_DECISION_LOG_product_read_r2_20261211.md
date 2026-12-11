# Handler 记录：product.read 修订轮（2026-12-11）Owner 确认事项

本文件由 Local Handler（AWS Quick）整理，用于放入 Reviewer 材料包。它只转录 Owner 在对话中给出的确认，本身不构成新的裁定。如果与 Owner 原话有出入，以 Owner 原话为准。

## 1. 存储授权状态（已定稿）
- `STORAGE_AUTHORIZATION = AUTHORIZED（仅阶段 A：存储设计及 DDL 草案编写）`，授权依据为 morrishk-site-upgrade-review 仓库的 `1b1a7aa`。
- `c9b6840`…`fec49ec` 这几个提交只是申请文件，不是授权来源。
- `a4830da` 只确定了开发引擎（PostgreSQL 16.10），没有扩大存储实施授权。
- 以下事项仍未授权：执行 DDL、建表或改库、实施数据库连接、迁移、部署、接入真实数据、阶段 B。
- 这项授权不扩大本轮 product.read API 的编写授权。
- 补查范围：本地全部 ref，以及上次 fetch 时的远端状态（`origin/review/20261127-f04-b5-v0-6` = `c3b6935` = 本地 HEAD）。补查时没有执行 fetch。
- 交接 Prompt 中的 `STORAGE_AUTHORIZATION = NOT_GRANTED` 已更正。

## 2. 输出边界校验失败时的 HTTP 行为
- Owner 接受"非 200 的 500"这一方向，不新增契约响应。
- 不得返回 200，不得转成 403，不得新增业务错误码。
- 不得泄露违规的 uid、pbk1、异常详情或对象内容。
- 不把 FastAPI 默认 500 的响应体格式写进契约，也不把默认行为当作安全保证。
- 测试必须用 `TestClient(raise_server_exceptions=False)` 显式验证 HTTP 层。
- **补充（2026-12-11 18:37，Owner 确认）**：内部错误的 500 采用**空响应体**，不带 JSON 结构、错误码或 `correlation_id`，也不复用 403 结构。现阶段不为 500 单独设计追踪响应格式。
- 实现约束：
  - 不能只注册全局 `Exception` 处理器，必须在框架 debug 错误响应层之前拦截；
  - `app.debug=True` 时须通过真实 HTTP 验证不泄露信息；
  - `ProductNotFoundError` 仍返回 403。
- 合法的 `dict` 返回值暂时保留，关键在于最终输出前做完整的 `model_validate`。
- Agent A（`695d3ab`）的状态：可以进入 B；核心修复路径已核对。在 B 完成、集成测试通过并经 Reviewer 复核之前，**暂不关闭 P1-1**，也不标记 API 通过。

## 3. Owner 对本轮验证环境的确认（2026-12-11）
Owner 确认：本轮 `product.read` API 编写阶段的代码验证环境为本机 Python / pytest 环境。该环境使用合成测试数据和 Repository 测试替身，不部署，不启动对外监听。

在该环境中得到的单元测试和集成测试结果，可以作为 Reviewer 判断以下三点的证据：本轮代码是否正确、是否符合契约、回归测试覆盖是否充分。

这项确认只适用于本轮的本地编写和代码验证。它不代表正式隔离测试环境已经指定，也不授权部署、数据库连接、DDL、迁移、真实数据接入或生产环境验证。

正式隔离测试环境须在后续部署或对外接入之前另行明确。

## 4. 仓库分工
- `icpdf-extractor`（分支 `docs/p0-2-dc-decision-20261125`）：API 实现、测试、本轮代码差异。
- `morrishk-site-upgrade-review`（分支 `review/20261127-f04-b5-v0-6`）：契约 v3 `cd120ef`、冻结 `f1626dc`、API 编写授权 `8539f81`、存储阶段 A 授权 `1b1a7aa` 及相关治理记录。

## 5. 仍未完成（部署前依赖，不属于本轮代码修复范围）
- 调用者认证（P1-2）：未实现，不得声称已实现。
- D-15 审计（P1-3）：未实现，生成 Correlation ID 不等于完成审计。
- 正式隔离测试环境：待指定。
