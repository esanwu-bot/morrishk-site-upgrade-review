# P8 自动化测试与回归结果

> **REV2 修正（2027-01-02，Owner 独立复核后）**：Ds Bit DB-free 252 passed 与 Morrishk PHP 6 tests / 22 assertions 仍然有效（不依赖实时 Keycloak Realm）；第 3 节 12 项 live HTTP 结果是在未获批准的 `-local` Realm 配置下取得，仅保留为原始运行证据，**不构成批准基线验收通过证据**；P8 整体 `BLOCKED / OWNER_ACCEPTANCE_PENDING`。
>
> 所有测试均在授权边界内运行：无数据库写入、无 Secret 读取（PHP 单测使用测试替身/本地无网络桩，不读取真实 Secret 文件内容）、未启停既有服务。

## 1. Ds Bit DB-free 自动化回归

**命令**（工作目录 `E:\workspace\icpdf-extractor`）：

```
python -W ignore -m pytest -q --disable-warnings \
  tests/integration/test_product_read_internal_error_path.py \
  tests/integration/test_product_read_auth_contract.py \
  tests/integration/test_product_read_output_boundary.py \
  tests/integration/test_product_read_p5_ambiguity_semantics.py \
  tests/unit/test_product_read_error_model.py \
  tests/unit/test_product_read_repository.py \
  tests/unit/test_product_read_config.py \
  tests/unit/test_product_read_jwt_verifier.py \
  tests/unit/test_product_read_model_immutability.py
```

**结果**：**252 passed**，`EXIT_CODE=0`，耗时约 12～13 秒；无失败/错误。
原始日志：`P8_PYTEST_DB_FREE_RAW.log`（输出 72+72+72+36 = 252 个通过点；与 P5 同一套件 252 passed 一致）。

**覆盖内容（摘要）**：

- 认证契约 AC-1～AC-12：缺失凭据/无效 Token/scope 不足/403(b)/防枚举/不泄漏 Token/client_id/correlation_id/认证方案边界等（synthetic verifier，无网络、无 DB）。
- 输出边界 T3～T6：`model_construct`/`object.__setattr__`/非法 dict/非模型对象均不能到达 200；500 为空体且不泄漏内部信息。
- 内部错误路径 E3～E5：`ProductNotFoundError` 的 403 形状不变；任意其他异常（含 `ProductReadAmbiguityError`）→ 500 空 body，debug 开/关一致，无泄漏。
- P5 新增冲突安全属性（2 参数化用例）：`ProductReadAmbiguityError` → 非 200/403、500 空体、无挑战头、不泄漏 document_id/异常消息/类名/Traceback；不将空 500 宣称为契约形状。
- 错误模型、配置、JWT verifier、仓库接口、模型不可变性单元测试。

**说明**：该套件为 DB-free，不代表真实 PostgreSQL 冲突场景集成验证；真实 DB 路径由 live 验证（只读）覆盖 200/403(b)/冲突映射，未做写入型测试。

## 2. Morrishk BFF PHP 单元测试

**命令**（工作目录 `E:\workspace\独立站\morrishk-site`）：

```
& "D:\phpstudy_pro\Extensions\php\php7.4.3nts\php.exe" "vendor\bin\codecept" run unit tests/unit/ProductReadBffTest.php --no-colors
```

**结果**：Codeception 4.1.29 / PHPUnit 8.5.23，**OK (6 tests, 22 assertions)**，耗时 2.72s，`EXIT_CODE=0`。
原始日志：`P8_PHP_UNIT_RAW.log`。

**覆盖用例**：

1. Invalid document id returns 400 without upstream call
2. Non loopback upstream is rejected
3. Missing credential file is rejected without upstream call
4. Token endpoint failure returns safe error without fallback
5. Json object validation rejects non object top level json
6. Scope expansion is rejected

## 3. 实时集成验证

12 项 live HTTP 用例全部符合预期（详见 `P8_INTEGRATION_ACCEPTANCE_MATRIX.md` 与 `P8_LIVE_HTTP_RESULTS_REDACTED.json`）：Keycloak discovery 200；Ds Bit 直连 401×2；BFF 200×5、403×1、502×1、400×2、405×1。

## 4. 数据库只读与前后一致性

| 表 | 行数 | 内容 md5（前/后一致） |
|---|---|---|
| `product_read.product_identities` | 3 | `033258e996118487d707720fc870922d` |
| `product_read.product_documents` | 4 | `48c8bfdb3a4ba0b043dcbbd7669b3a84` |
| `product_read.pending_product_records` | 4 | `d1d9015ad5652826a8c6dbbac02fbd1d` |

- 连接 `conn.read_only=True`，`SHOW transaction_read_only = on`；仅执行 `SELECT/SHOW`。
- 前后快照 `IDENTICAL=True`（`P8_DB_STATE_BEFORE.txt` / `P8_DB_STATE_AFTER.txt`）。
- 未运行会 reset/seed 的测试（如 `test_product_read_wp04_mapping.py`）。

## 5. 继承的自动化证据（P4～P7）

- P4：Morrishk BFF 单测 6/6（22 assertions）；真实 E2E 8/8；本地故障注入 15/15（不替代真实停服测试）。
- P5：DB-free 252 passed；403(b) 契约 PASS；冲突语义 U-1 Option A。
- P6：隔离库只读诊断；仅 WP04 合成夹具冲突 1 条，同表重复 0。
- P7：纯设计交付，无测试变更。

## 6. 未执行测试

- 真实停服/中断测试（禁止停止/重启 PID `78144`）。
- 真实业务/生产数据测试（禁止访问）。
- 低 scope Token 的实时 403(a) 测试（需 Secret/Keycloak 变更，禁止）。
- 写入型/迁移型测试（禁止 DB 写入/Schema 修改）。
