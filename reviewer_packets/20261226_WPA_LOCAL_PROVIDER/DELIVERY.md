# WP-A 本地 Provider 适配层与契约测试交付审核包（candidate-v1 experimental）

## 1. 本目录内容

- `wp-a-local-provider.zip`：**Reviewer 请求的原始交付压缩包**，可直接下载解压。
  - 字节数：**39352 B**
  - SHA-256：**`2bca4e4e963a08b78f231d426e11fa7c73c9265b583139476fa1d3b7c3a549bb`**
  - 内容：恰好 18 个文件（`src/`、`tests/`、`README.md`、`TEST_RESULTS.md`、`pytest_output.txt`、`SHA256SUMS.txt`），**不含**虚拟环境、`__pycache__`、`.pytest_cache`、`.pyc` 或其他未声明文件。
- `payload/`：与 zip 内文件**逐字节完全相同**的解压副本（含内部 `SHA256SUMS.txt`）。提供本目录是为了让 Reviewer 无需下载解压也能通过 GitHub 文本接口直接审查 `src/` 与 `tests/` 的实际源码与测试文件，并可直接在本地对 `payload/` 跑 `sha256sum -c` 与 `pytest`。
- `PACKET_SHA256SUMS.txt`：本审核包外层全文件 SHA-256 清单（不含自身）。
- `.gitattributes`：`* -text`，确保克隆检出不做 EOL 转换，哈希逐字节可复现。

## 2. 打包前的一处文本归一化说明

原工作目录中 `pytest_output.txt` 因 Windows shell 输出重定向带有 CRLF（其余 16 个源码/文档/测试文件与 `SHA256SUMS.txt` 原本均为 LF）。打包前已将 `pytest_output.txt` 统一转换为 LF，并**重新计算了内部 `SHA256SUMS.txt`** 使清单与磁盘真实字节一致。此后未再修改任何源码、测试或文档内容（`pytest_output.txt` 内容与交付报告一致，`52 passed in 0.44s`）。

## 3. 执行方对压缩包本身做的独立解压验证（非仅凭原目录结果）

- 将 `wp-a-local-provider.zip` 解压到全新空目录 `E:\workspace\.scratch\wp-a-provider-zip-verify\`；
- 在该解压目录执行 `sha256sum -c SHA256SUMS.txt`：**17/17 全部 `OK`**，零 CR；
- 在该解压目录执行 `PYTHONDONTWRITEBYTECODE=1 <venv python> -m pytest -q -p no:cacheprovider`：结果 **`52 passed in 0.40s`**（退出码 `0`），无缓存文件残留。

## 4. 供 Reviewer 独立复核的命令

解压 zip 后直接复核（或 `cd payload/` 复核，两者字节一致）：

```bash
sha256sum -c SHA256SUMS.txt
# 复核 zip 本身 SHA-256：
sha256sum wp-a-local-provider.zip   # 在外层审核包目录执行

# 运行测试（请用 Reviewer 自己或现有 Python 3.13 + pytest 环境；测试仅用标准库与 pytest）：
PYTHONDONTWRITEBYTECODE=1 python -m pytest -v -p no:cacheprovider
```

测试默认只读引用以下真实候选 OpenAPI 文件，并在运行时硬断言其 SHA-256 等于 `fdeec48ecf44439776e61245ca7b98fc94f7ce0d481a7c9aea639900f1e71023`（若路径不同可设环境变量 `CANDIDATE_OPENAPI_PATH` 指向同一文件）：
`12_dsbit_business_api_integration_design/contract/openapi.candidate.v1.json`（位于本审核仓库根目录下，不是 `reviewer_packets/` 下）。

## 5. 独立审查重点对照索引（均可在 `payload/src` 与 `payload/tests` 直接检查）

| Reviewer 检查项 | 源码位置 | 对应测试文件 |
| --- | --- | --- |
| Provider 架构解耦（端口、领域模型、Adapter、mapping 分离） | `ports.py`、`domain.py`、`adapter.py`、`mapping.py` | `test_provider_ports.py`（`SiteCatalogService` 只依赖 `domain`+`ports`；字段名与 wire 不相交断言） |
| 品牌候选（无可靠来源绝不返回候选、绝不伪造） | `adapter.py`（`BRAND_GUIDANCE` 分支）、`mapping.py`（`build_search_plan`） | `test_provider_ports.py`（3 种无可靠来源场景 `brand_options == ()` 且 `transport.calls == []`） |
| 业务键（无隐蔽本地生成/转换/重算） | `mapping.py`、`adapter.py`、`fixtures.py` | `test_static_boundaries.py`（AST 无 `hashlib`/哈希调用）、`test_errors_and_v4.py`（不同 MPN 同 pbk 原样透传、坏键/uid 本地 40401 零上游调用） |
| 文档兼容（v4 ID 不错误转为候选 v1 ID） | `v4_compat.py`、`mapping.py`（`DOCUMENT_ID_FORMAT_UNMAPPED`） | `test_errors_and_v4.py`、`test_schema_contract.py`（真实 Schema 拒绝 v4 ID） |
| 多文档（无隐式主文档、无冲突泄漏） | `mapping.py`（`_snapshot_from_wire`、`merge_same_key_snapshots`） | `test_provider_ports.py`（保留全部关联、`primary_document_id is None`、忽略自由 `role`；同键冲突身份 fail-closed `503/50301`） |
| 错误映射（403(a)/401/429/422/500/超时 fail-closed） | `mapping.py`（`map_upstream_error`）、`adapter.py`（`_call_transport`） | `test_errors_and_v4.py`（17 组参数化矩阵 + 端到端 + 防泄露） |
| Schema（真实指定哈希候选 OpenAPI） | — | `conftest.py`（SHA-256 硬断言）、`schema_validator.py`、`test_schema_contract.py` |
| 测试隔离（无网络、DB、Keycloak） | 全部包源码 | `conftest.py`（autouse 禁 socket）、`test_static_boundaries.py`（AST 禁导入/调用扫描） |
| 可复现性（不依赖隐藏环境/偶然状态） | — | 仅用标准库 + pytest；无网络/DB/外部服务；`README.md` 给出完整运行命令；固定 venv 路径仅为执行方便，测试本身可通过任何具备 pytest 的 Python 3.13 解释器运行 |

## 6. 边界与状态声明

- 本交付仅为本地参考实现与契约测试（`candidate-v1 experimental`），未修改冻结仓库或已验收代码，未合并任何业务仓库，未接入上游、未部署、未做真实环境操作。
- 测试中所用 `pbk1_<64hex>` 与 `doc_<26位>` 均为测试合成常量（整数格式化生成），不作为正式编码契约。
- WP-A 准入仍 `BLOCKED`（P0 `1/15`、`G-07` 未豁免）；Priority-3 三项 EC 内部 `PASS` 仍为 0 外发、0 外部回复（`PREPARED_NOT_SENT`）。
- 本提交仅推送交付材料供独立审查，不代表执行方自称 PASS；等待 Reviewer 给出 `PASS` / `PASS_WITH_DISCLOSURE` / `RETURN_FOR_FIX` 后由 Owner 裁定。
