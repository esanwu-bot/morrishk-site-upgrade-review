# product.read API 修订轮 R2：Reviewer 提交说明

| 字段 | 内容 |
|---|---|
| 提交方 | Local Handler（AWS Quick） |
| 日期 | 2026-12-11 |
| 文件性质 | 修订证据汇总，供 ChatGPT 独立复核。**本文件不是 Owner 决定，也不产生任何实施授权** |
| 上一轮结论 | 需修订后复核（P1-1 / P1-2 / P1-3 / P2-1 / P2-2 / 文档表述） |

## 一、仓库与提交
- **实现仓库** `icpdf-extractor`，分支 `docs/p0-2-dc-decision-20261125`。**本地提交，未推送**，Reviewer 通过本目录中的 patch 进行审查。
  - 上一轮基线：`f348237`
  - 上一轮提交：`ed7819f`、`da95f6d`
  - 本轮新增：`695d3ab`（A：输出边界）→ `58abd27`（B：错误模型和内部错误路径）→ `da7c339`（C：文档）
- **治理仓库** `morrishk-site-upgrade-review`，分支 `review/20261127-f04-b5-v0-6`：
  - 契约 v3 `cd120ef`
  - 冻结 `f1626dc`
  - API 编写授权 `8539f81`
  - 存储阶段 A 授权 `1b1a7aa`
  - 原文见 `reviewer_packets/20261203_*`，本材料包不重复复制。

## 二、授权边界（本轮核实后的结论）
- `PRODUCT_READ_API_IMPLEMENTATION = AUTHORIZED`：只授权编写代码，依据 `8539f81`。
- `STORAGE_AUTHORIZATION = AUTHORIZED（仅阶段 A：存储设计及 DDL 草案编写）`，依据 `1b1a7aa`。
  - 以下事项未授权：DDL 执行、数据库连接、迁移、部署、阶段 B。
  - `a4830da` 只确定了开发引擎，没有扩大授权。
  - 交接文档写的"NOT_GRANTED"有误，已更正。
- 验证环境：Owner 于 2026-12-11 确认，使用本机 pytest、合成数据和测试替身，不部署，不监听。正式隔离测试环境尚未指定。
- 详见 `HANDLER_DECISION_LOG_product_read_r2_20261211.md`。

## 三、问题逐项处理

| 问题 | 处理 | 提交 | 状态（Handler 判断，待 Reviewer 确认） |
|---|---|---|---|
| P1-1 输出边界可绕过 | 在 handler 返回 200 前做三步：转为普通数据 → `ProductReadResponse.model_validate` 完整重校验 → 只序列化新对象。模型加 `frozen=True`，仅作辅助 | 695d3ab | 已修复，请复核 |
| P1-1 延伸：500 不泄露信息依赖框架默认值 | 在路由函数内用 try 显式拦截，返回空体 500。`ProductNotFoundError` 优先捕获，仍返回 403 | 58abd27 | 已修复，请复核 |
| P1-2 认证 | **未实现**。本轮只在文档中写明：403 是 D-28 的存在性隐藏，不是认证 | da7c339 | 部署前依赖 |
| P1-3 D-15 审计 | **未实现**。文档写明：生成 correlation_id 不等于完成审计，审计是部署前依赖 | da7c339 | 部署前依赖 |
| P2-1 code 固定 | 改为 `Literal["FORBIDDEN"]`，错误模型加 `frozen` | 58abd27 | 已修复，请复核 |
| P2-2 异常路径 | repository 的非 NotFound 异常、输出边界失败都返回空体 500，不转为 403 | 58abd27 | 已修复，请复核 |
| 文档表述 | 保留 "stage A design only"，补充依据 `1b1a7aa` 和"实施未授权"。另删除两处过时表述："construction time 足够"和 "does not re-derive" | da7c339 | 已修订 |

## 四、测试证据
- 共 75 项，全部通过，有 1 个 warning（Starlette 的 httpx 弃用提示）。完整输出见 `test_run.txt`。
- 75 项的构成：原有 16 项未改动；A 新增 29 项；B 新增 30 项。B 对 A 的 `_assert_blocked` 只增加了一行 `assert body == ""` 作为收紧，原断言没有放宽。
- 关键测试项：
  - T3、T4：`model_construct` 构造，以及顶层和嵌套的 `object.__setattr__`。
  - T6：16 组组合矩阵，全部通过真实 HTTP 请求验证。
  - E5：在 `app.debug=True` 下，空体 500 不泄露信息，NotFound 仍返回 403。
- B 做过一次反向验证：只注册全局 handler 时，debug 模式下会泄露 3917 字节的 traceback。验证用的探针没有提交。
- C 做了 AST 级自查：6 个文件去掉 docstring 后，语法树与修改前一致。

## 五、需要 Reviewer 判断的点
1. repository 返回合法 `dict` 时仍然返回 200（会经过完整重校验）。Owner 已同意暂时保留，请判断是否有风险。
2. 已知残留边界：接线缺失时的 `RuntimeError` 在 try 之外，debug 模式下会显示 traceback，消息中不含 uid、pbk1 或 payload。B 选择保持原样，并在代码中写明了原因。
3. Handler 补充：`_forbidden_response` 在 except 分支中构造。如果模型构造失败，会走框架默认路径。目前它使用固定常量，实际不会触发，本轮未修改。
4. 内部错误完全不记日志，原因是日志持久化未授权。可观测性需要和 D-15 一起设计。
5. 500 的空响应体是 Owner 认可的契约外最小安全处理，**不是契约行为**。

## 六、材料清单
见同目录 `SHA256SUMS.txt`。
