# P5 CODE CHANGES

## 结论

- 生产代码：**无修改**。
  - 不存在文档 → 403(b)：与冻结 `product.read v4` 契约 §2.3(b) / §2.4 L79 / AC-4 一致，不修改。
  - 冲突/重复记录（`ProductReadAmbiguityError`）→ 空 body 500：契约第 26 行明确“500 空体 / 422 / `lifecycle_status` 仍不在契约内”，契约未定义冲突语义；按 REV2 禁止自行新增错误码、状态码或业务语义，**停止该项修改**并标记 `BLOCKED` 提交 Owner 决策。
  - 未修改 `handlers.py`、`postgres_repository.py`、`repository.py`、`auth.py`、契约文件、Morrishk、Keycloak、DB Schema。

## 本地工作树新增文件（未提交）

- `E:\workspace\icpdf-extractor\tests\integration\test_product_read_p5_ambiguity_semantics.py`（新增，仅测试，DB-free，synthetic）
  - 2 个参数化用例（`debug=False/True`）：synthetic repository 抛出与生产相同消息的 `ProductReadAmbiguityError`，经真实 FastAPI/TestClient HTTP 层断言最小安全属性：到达 repository、HTTP 500、非 200/403、空 body（0 字节）、无 `WWW-Authenticate`、不泄漏 document_id / 异常消息 / 类名 / Traceback。
  - 文件内明确声明：v4 契约未定义冲突响应，本测试**不建立契约形状**，仅固化现有 fail-closed 内部错误路径的安全属性；是否赋予契约响应由 Owner 决策。
  - SHA-256：`d9f6b72e2ddbe4efa3cf961e355986d0d27c26ae9e097cd5716822a606b8b33c`（3279 bytes）。

完整差异见 `P5_WORKTREE_TEST_DIFF.patch`（仅新增上述测试文件，无生产代码差异）。

## 未执行

- 未执行任何 Git 写操作（业务仓库 Ds Bit / Morrishk 均未 commit、未建分支、未 push）；本审核包仅推送至审核仓库 `morrishk-site-upgrade-review` 的独立审核分支。
