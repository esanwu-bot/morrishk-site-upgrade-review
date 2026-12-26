# 测试结果与验收对照（WP-A 本地 Provider 适配层，candidate-v1 experimental）

测试时间：2026-12-26  
测试目录：`E:\workspace\.scratch\wp-a-local-provider`（独立临时目录，未提交任何仓库）  
运行解释器：`E:\workspace\.scratch\dsbit-admin-03-dev\.venv\Scripts\python.exe`（Python 3.13.14，pytest 9.2.0）  
真实 Schema 来源：`openapi.candidate.v1.json`（SHA-256 `fdeec48ecf44439776e61245ca7b98fc94f7ce0d481a7c9aea639900f1e71023`，62,005 字节，`info.version = 1.0.0-candidate`）

## 1. 实测运行记录

### 运行 A（交付目录，`pytest -v`）

命令：
```bash
cd /e/workspace/.scratch/wp-a-local-provider
PYTHONDONTWRITEBYTECODE=1 /e/workspace/.scratch/dsbit-admin-03-dev/.venv/Scripts/python.exe -m pytest -v -p no:cacheprovider
```

结果：**52 passed in 0.44s**（退出码 `0`）。完整 `-v` 输出原样保存在 `pytest_output.txt`（共收集 52 项，全部 `PASSED`）。

过程记录（如实披露）：首轮开发运行曾为 `51 passed, 1 failed`（`test_domain_types_do_not_expose_candidate_openapi_field_names` 检出 `SearchPage.items` 与上游 `data.items` 字段同名）。未放宽测试断言，而是将领域字段改名为 `results` 并更新映射与调用方，随后 52/52 全部通过。

### 运行 B（干净复制目录独立复跑）

将 `src/` 与 `tests/` 复制到全新目录 `E:\workspace\.scratch\wp-a-local-provider-cleanrun`（不含任何缓存）后运行：

命令：
```bash
PYTHONDONTWRITEBYTECODE=1 /e/workspace/.scratch/dsbit-admin-03-dev/.venv/Scripts/python.exe -m pytest -q -p no:cacheprovider
```

输出：
```
....................................................                     [100%]
52 passed in 0.39s
```
退出码 `clean_run_exit=0`。

## 2. 验收标准逐项对照

| 验收项 | 要求 | 实际结果 | 证据 |
| --- | --- | --- | --- |
| 自动化测试 | 全部通过 | **52 passed**，退出码 0（开发目录与干净复制目录各通过一次） | `pytest_output.txt`、上方运行 B 输出 |
| Schema 校验 | 使用真实候选 Schema | 直接读取只读 `openapi.candidate.v1.json`，校验文件 SHA-256 精确相等；覆盖 `ProductListEnvelope`、`ProductEnvelope`、`ErrorEnvelope`、`DocumentRef`；含 6 类反例拒绝自测与 v4 文本 `document_id` 拒绝测试，零放宽 | `test_schema_contract.py`、`conftest.py` |
| 网络 / DB / Keycloak | 零调用 | 每个测试运行期禁 `socket`；包源码 AST 断言无 `socket`/`http`/`urllib`（仅 `urllib.parse.quote` 字符串编码除外）/`httpx`/`requests`/`sqlalchemy`/`psycopg`/`sqlite3`/`jwt`/`keycloak` 等导入或调用 | `conftest.py`、`test_static_boundaries.py` |
| 冻结代码 | 零修改 | 见第 3 节前后对比：Ds Bit Admin 冻结 worktree HEAD `2b4ae71` 且 dirty=0；审核仓库 HEAD `5fd2767` 且 dirty=0；`icpdf-extractor` HEAD `96ec641` 且仅保留任务开始前已存在的 3 项未提交条目（逐行一致） | 下方 git 状态记录 |
| 业务键 | 不本地生成或重算 | 包内零 `hashlib` 导入与调用（AST 检查）；`product_business_key` 原样透传；任意不同 MPN 配同一上游 pbk 仍返回该上游 pbk；`uid`/畸形键本地 40401 拦截且上游 0 调用 | `test_static_boundaries.py`、`test_errors_and_v4.py` |
| 不确定契约 | 显式隔离，不猜测 | `IQ-09` 错误包不猜 `data` 形状、未知 403/410 fail-closed `503/50301`；`B6` 生命周期字段不进业务模型也不下发过滤覆盖；`MPN-NORM-v1` 不本地归一；`DocumentRef.role` 不当权威主文档标记；全部标记 `candidate-v1 experimental` | `domain.py`、`mapping.py`、`README.md` 第 3.3 节 |
| 交付 | 源码、测试、运行说明、测试结果 | 8 个包源码模块、5 个测试/校验模块、`README.md`、`pytest_output.txt`、本文件、`SHA256SUMS.txt` | 目录清单 |

## 3. 场景覆盖清单（对照实施范围）

- **Provider 接口**：`search_products()`、`get_product_detail()` 定义于 `ports.py`；`Provider 与业务映射层分离`（`adapter.py` 调用纯函数 `mapping.py`）；模拟业务层 `SiteCatalogService` 只导入 `domain`/`ports`，字段名与候选 wire 字段不相交。
- **Fixture / Mock Adapter**：`SyntheticTransport` + `InMemoryBrandSource` 覆盖：
  - 正常搜索（`test_business_layer_normal_search_and_opaque_key_passthrough`）
  - 无品牌（有可靠来源→真实候选；无可靠来源/来源空→提示补充品牌且候选为空元组；两者上游调用均为 0）
  - 品牌候选不随机选、未知 brand_key 拒绝（`BRAND_MAPPING_UNKNOWN`）
  - 多文档（搜索同键多行合并、详情多 `documents`、均保留全部关联且 `primary_document_id=None`、不解读自由 `role`）
  - 详情不存在（`404/40401`）及分页 `data.items`/`meta.next_cursor`/`has_more`（含 `has_more=True` 但 `next_cursor=None`、含 `total` 字段忽略验证）
- **特别处理两个接口兼容问题**：
  - v4 `document_id`：真实候选 Schema 拒绝测试 + `v4_compat.adapt_v4_product_record` 抛 `V4_DOCUMENT_ID_UNMAPPED` / `V4_BUSINESS_KEY_UNAVAILABLE` + 通用映射遇到非 `doc_` ID 抛 `DOCUMENT_ID_FORMAT_UNMAPPED`，全程无编造转换。
  - `candidate-v1 experimental`：`CONTRACT_STATUS` 包常量、Provider 实例属性、所有模块 docstring 均含标识（有测试逐项断言）。

## 4. 冻结仓库与审核仓库完整性核验（实测命令输出）

任务开始前基线：

```
frozen dsbit-admin-03-dev HEAD=2b4ae719bfc96aedb02633b51cf39a9570971331 dirty=0
icpdf-extractor HEAD=96ec641547880910ec3989c3f797d666291e0067 dirty=3
  M tests/integration/test_product_read_request_validation.py
 ?? aq_product_read_review.patch
 ?? reviewer/p0_2_dc_decision_20261125/review_verdicts/iq01_independent_review/
```

全部测试完成后的复核输出：

```
frozen dsbit-admin-03-dev HEAD=2b4ae719bfc96aedb02633b51cf39a9570971331 status_lines=0
icpdf-extractor HEAD=96ec641547880910ec3989c3f797d666291e0067
 M tests/integration/test_product_read_request_validation.py
?? aq_product_read_review.patch
?? reviewer/p0_2_dc_decision_20261125/review_verdicts/iq01_independent_review/
review HEAD=5fd2767b97903b9b181dedb7b64e9f19db1dbeee status_lines=0
```

结论：冻结 Ds Bit Admin worktree、审核仓库、候选契约文件零改动；`icpdf-extractor` 未新增任何修改，仅保留会话开始前已有的 3 项本地工作区条目，未触碰。

## 5. 边界声明

- 本次授权仅覆盖本地参考实现与自动化测试；不涉及 WP-A 正式实施、仓库合并、上游接入、部署或真实环境操作。
- WP-A 准入仍 `BLOCKED`（P0 `1/15`，仅 `CQ-21` `MET_O_ONLY`），`G-07` 未豁免；Priority-3 三项 EC 内部 `PASS` 不改变外部 `PREPARED_NOT_SENT`（0 外发、0 回复）与上游候选端点零实现的事实。
- 待 Owner 按 **Review → Owner 确认 → PASS** 审查本交付；执行方不自称 PASS。
