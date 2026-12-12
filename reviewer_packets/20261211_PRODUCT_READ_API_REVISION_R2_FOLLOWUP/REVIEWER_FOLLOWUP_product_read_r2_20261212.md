# product.read R2 定点修订（FOLLOWUP）：Reviewer 复核说明

| 字段 | 内容 |
|---|---|
| 提交方 | Local Handler（AWS Quick） |
| 日期 | 2026-12-12 |
| 性质 | 针对 Reviewer R2 复核意见（R2-R1 ~ R2-R4）的定点修订证据。**不构成 Owner 决定，不产生任何实施授权** |
| 前一包 | 同分支 `944ff65`，目录 `reviewer_packets/20261211_PRODUCT_READ_API_REVISION_R2/`（未改动） |

## 一、范围
- 实现仓库 `icpdf-extractor`，分支 `docs/p0-2-dc-decision-20261125`，本地提交、未推送。
- 本次修订只有 1 个提交：`da7c339 → cc75a99`。
- 改动文件只有 2 个：
  - `src/icpdf/api/handlers.py`（+/-）
  - 新增 `tests/integration/test_product_read_r2_followup.py`
- `models.py`、`repository.py`、契约、200/403 结构、错误码、路由均未改动。

## 二、逐项处理

| 编号 | 处理 | 位置（cc75a99） |
|---|---|---|
| **R2-R1** | `_to_plain_payload` 改为两步：顶层只接受 BaseModel 或 dict，然后交给新的 `_plainify` 逐层递归处理。<br>· BaseModel：先 dump，再继续递归<br>· dict：键必须是 str，值逐个递归<br>· list/tuple：元素逐个递归<br>· str/int/float/bool/None/Enum：原样保留<br>· 其他类型：一律判为边界失败<br>· 递归深度上限 32 | `handlers.py` 第 102、117–160、187 行 |
| R2-R2 | `get_product_read_repository(request)` 移入 `try` 内部（第 246–247 行）。接线缺失时返回空体 500，debug 开或关都一样 | 第 246–287 行 |
| R2-R3 | 403 的表述收窄为 Reviewer 给出的原句 | 第 9 行起 |
| **R2-R4** | 新增 F1–F8 及一个额外用例，每项都在 `app.debug` 为 False 和 True 下各跑一次，共 20 项 | 新测试文件 |

## 三、测试与反证
- 修订后共 95 项（原 75 项加新增 20 项），全部通过，9 条 warning。原有断言一行未改。
- 9 条 warning 都是 Pydantic 在 dump 非法枚举（`ALIEN`）时发出的 `PydanticSerializationUnexpectedValue`，出现在被拦截的用例里，不影响结论。
- **修复前反证**（在 `da7c339` 的临时 worktree 上运行新测试，见 `prefix_counterproof.txt`）：共 6 项失败。
  - F1、F2：修复前返回 **200**，响应体含 `"brand_status":"ALIEN"`，与 Reviewer 描述的缺陷一致。
  - F7：debug 关时返回 `Internal Server Error` 纯文本；debug 开时返回完整 traceback。
- **与预期不一致的地方（执行 Agent 如实报告）**：F4、F5、F6 在修复前就已经通过。
  - F4、F5：所有模型都设置了 `extra="forbid"`，这两种输入形态在旧实现下同样无法通过 `model_validate`，也会得到 500。
  - F6：走 BaseModel 分支，`model_dump` 本来就会递归展开。
  - 因此这三项是**回归守卫**，不是缺陷复现。真正复现缺陷的是 F1、F2、F7。

## 四、请 Reviewer 判断
1. R2-R1 允许原样保留的类型（含 Enum）、深度上限 32、非 str 键判为失败，这些规则是否足以覆盖"最终输出前只剩普通数据"这一要求。
2. F5 的形态与 Reviewer 原意（深层嵌套中的非法模型）是否一致。如果 Reviewer 认为还需要构造一个修复前确实能复现的深层嵌套用例，请指出具体形态。
3. R2-R3 替换后，模块 docstring 里不再出现 403 响应体结构 `{error: {code, message, correlation_id}}` 的描述。该结构仍由 `_forbidden_response`、模型和测试保证，契约 v3 也有原文。是否需要补回这句描述，请 Reviewer 给出意见。
4. 仍保留的边界：
   - `_forbidden_response` 构造失败的路径（Reviewer 已判定为非阻断）
   - 认证 P1-2、D-15 审计 P1-3 未实现
   - 500 空体格式属于契约外处理
   - 无日志
   - 422 仍为框架默认
   - 仅用 TestClient 验证

## 五、声明
Handler 已核对仓库实际文件：HEAD = `cc75a99`，递归函数与 try 结构的行号与上表一致。**这项核对不等于复核通过。** P1-1 是否关闭，由 Reviewer 判断。本包不产生部署、对外暴露、数据库连接、DDL、迁移、阶段 B 或 Morrishk 实际调用的授权。
