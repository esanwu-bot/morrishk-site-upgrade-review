# D02 业务数据映射测试

固定提交：`96ec641547880910ec3989c3f797d666291e0067`；测试文件：`tests/integration/test_product_read_wp04_mapping.py`、`tools/wp04_business_integration.py`、`tests/wp04_product_read_fixtures.py`。

合成数据仅写入本机隔离数据库 `icpdf_wp02_test`。runner 直接调用 `PostgresProductReadRepository.get_by_document_id()` 并将返回模型 `model_dump(mode="json")` 与冻结 v3 期望对象逐字段精确比较，同时断言响应中不出现任何内部字段。

## 映射测试矩阵（8/8 PASS）

| 编号 | 映射场景 | document_id | 结果 | 判定 |
|---|---|---|---|---|
| WP04-01-M01 | 已确认品牌+MPN，确认记录 A | `doc-wp04-confirmed-001` | 精确字段匹配 | PASS |
| WP04-01-M02 | 同一产品身份关联多条文档，按 document_id 精确返回文档 B | `doc-wp04-confirmed-002` | 精确字段匹配 | PASS |
| WP04-01-M03 | 已确认记录但 document_version 缺失，返回 null 且不缺失字段 | `doc-wp04-confirmed-nullver-001` | 精确字段匹配 | PASS |
| WP04-01-M04 | 品牌待确认、MPN 已确认，uid/pbk1 必须为 null | `doc-wp04-pending-brand-001` | 精确字段匹配 | PASS |
| WP04-01-M05 | MPN 低置信度待人工复核，品牌已确认，uid/pbk1 必须为 null | `doc-wp04-pending-mpn-lowconf-001` | 精确字段匹配 | PASS |
| WP04-01-M06 | 品牌与 MPN 双待确认，可选字段缺失且 document_version 为 null | `doc-wp04-pending-both-001` | 精确字段匹配 | PASS |
| WP04-01-M07 | 产品记录不存在：抛出 ProductNotFoundError | `doc-wp04-does-not-exist-synthetic` | ProductNotFoundError | PASS |
| WP04-01-M08 | 同一 document_id 同时存在于确认表与待确认表：拒绝任意选行 | `doc-wp04-conflict-001` | ProductReadAmbiguityError | PASS |

## 关键语义核对

- 已确认记录：`uid`、`pbk1`、`brand`、`mpn`、`identity_status`、`document_id`、`document_version`、`normalizer_version` 与数据库行一一对应；
- 同身份两条文档：分别按 `document_id` 返回文档 A（`rev-wp04-a`、`wp04-normalizer-v1`）与文档 B（`rev-wp04-b`、`wp04-normalizer-v2`），不串行；
- `document_version` 为数据库 NULL 时：JSON 字段仍存在且值为 `null`；
- 品牌待确认 / MPN 待确认 / 双待确认：`identity_status` 保持各字段独立语义，`uid`/`pbk1` 均为 `null`；
- 内部字段排除：`pending_reasons`、`evidence_ref`、`source_run_id`、`requested_mpn_raw`、`brand_candidate_ref`、`variant_key_candidate`、`pending_id`、`normalized_mpn`、`brand_raw`、`lifecycle_status` 均不出现；
- 不存在记录：抛出 `ProductNotFoundError`（异常对象不包含产品字段数据；HTTP 层映射为既有 existence-hiding 403）；
- 跨表冲突记录：抛出 `ProductReadAmbiguityError`，固定消息不含 `document_id`，拒绝任意选行。

## 可重复执行

```powershell
$env:PYTHONPATH = "E:\workspace\icpdf-extractor\src;E:\workspace\icpdf-extractor"
python -m pytest -o addopts= tests/integration/test_product_read_wp04_mapping.py -q
```

干净工作树验证结果：`tests/integration/test_product_read_wp04_mapping.py` 5 个测试通过；runner 映射用例 8/8（见 `runtime_evidence/wp04_runner_output/wp04_results.json` 的 `mapping_cases`）。
