# WP-A 本地 Provider 适配层与契约测试（candidate-v1 experimental）

> **状态声明**：本目录全部实现均为 **`candidate-v1 experimental`** 本地参考骨架。
> 候选契约 `info.version = 1.0.0-candidate`，契约明文标注 **`NOT A FROZEN CONTRACT`**，
> `x-contract-status = CANDIDATE_NOT_FROZEN`。**本实现不宣称正式 Provider 已可接入**，
> 也不代表 WP-A 实施准入已解除（WP-A 仍 `BLOCKED`，P0 `1/15`，`G-07` 未豁免，实施授权 `NOT_GRANTED`）。

本交付仅存在于独立临时目录 `E:\workspace\.scratch\wp-a-local-provider\`：

- 不修改冻结仓库或已验收代码；
- 不做网络调用、不连数据库、不接 Keycloak、不做上游 OAuth；
- 不在本地生成或重算 `product_business_key`（包内零 `hashlib`）；
- 不外发任何 EC、不涉及生产部署。

---

## 1. 运行说明

### 环境

- Python：`E:\workspace\.scratch\dsbit-admin-03-dev\.venv\Scripts\python.exe`（实测 Python 3.13.14、pytest 9.2.0）
- 依赖：**仅用标准库 + 现有 venv 内 pytest**（无需 `jsonschema`；测试自带严格 Schema 子集校验器）
- 真实候选 Schema（只读引用，SHA-256 在测试中硬断言校验）：
  `E:\workspace\.scratch\morrishk-dsbit-admin-planning-01-review\12_dsbit_business_api_integration_design\contract\openapi.candidate.v1.json`
  - 期望 SHA-256：`fdeec48ecf44439776e61245ca7b98fc94f7ce0d481a7c9aea639900f1e71023`
  - 若 Schema 文件移动位置，可通过环境变量 `CANDIDATE_OPENAPI_PATH` 指定路径（SHA-256 断言仍不变）。

### 运行命令

Git Bash：

```bash
cd /e/workspace/.scratch/wp-a-local-provider
PYTHONDONTWRITEBYTECODE=1 /e/workspace/.scratch/dsbit-admin-03-dev/.venv/Scripts/python.exe -m pytest -v -p no:cacheprovider
```

PowerShell：

```powershell
Set-Location "E:\workspace\.scratch\wp-a-local-provider"
$env:PYTHONDONTWRITEBYTECODE = "1"
& "E:\workspace\.scratch\dsbit-admin-03-dev\.venv\Scripts\python.exe" -m pytest -v -p no:cacheprovider
```

实测结果：**52 passed**（详见 `pytest_output.txt` 与 `TEST_RESULTS.md`）。

---

## 2. 目录与分层

```
src/wp_a_provider/
  __init__.py          # 导出端口与领域类型，暴露 CONTRACT_STATUS / EXPERIMENTAL
  domain.py            # 业务层领域类型（不含候选 OpenAPI wire 字段名），CONTRACT_STATUS 常量
  ports.py             # ProductProvider 标准端口（search_products / get_product_detail）
                       # + BrandCandidateSource 端口 + Transport 传输协议
  errors.py            # PublicApiError(404/40401 或 503/50301)、AdapterCompatibilityError、内部信号
  mapping.py           # Provider 与业务映射层：参数守卫、包络解析、错误映射、多文档合并（纯函数）
  adapter.py           # CandidateV1ExperimentalProvider：把 ports 接到 transport + brand_source
  fixtures.py          # 合成夹具数据、SyntheticTransport（纯内存、记录调用日志）、InMemoryBrandSource
  v4_compat.py         # v4 ProductReadResponse 兼容边界守卫（不兼容即抛适配错误，不编造转换）
tests/
  schema_validator.py  # 支持 $ref/allOf/required/pattern/additionalProperties 等严格 Schema 校验器
  conftest.py          # autouse 禁 socket 网络夹具；真实 OpenAPI 文件 SHA-256 校验夹具
  test_schema_contract.py    # 真实候选 Schema 契约测试与校验器自测（含反例拒绝）
  test_provider_ports.py     # 模拟业务层仅通过 domain + ports 消费 Provider 的测试
  test_errors_and_v4.py      # 404/40401 与 503/50301 全矩阵、防泄露、v4 兼容阻断
  test_static_boundaries.py  # AST 静态检查：无网络/DB/Keycloak/hashlib、无非法调用、experimental 标识
```

### 分层职责

1. **业务层只依赖 `domain` + `ports`**：`SiteCatalogService`（见 `test_provider_ports.py`）只调用
   `provider.search_products(SearchRequest)` 与 `provider.get_product_detail(key)`。
2. **业务层字段与候选 OpenAPI 字段零重叠**：测试直接读取真实 OpenAPI 的 `Product` / `EnvelopeBase` /
   `PageMeta` 字段集合，断言 `SearchRequest` / `SearchPage` / `ProductSnapshot` 的 dataclass 字段与之完全不相交。

### 领域模型 ↔ 候选 wire 映射（仅 `mapping.py` 感知 wire 字段）

| 业务领域字段 | 候选 OpenAPI 来源 | 规则 |
| --- | --- | --- |
| `SearchRequest.query_text` | query `mpn` | 原样发送，客户端不预归一（长度 1..200、无控制符校验） |
| `SearchRequest.brand_key` | query `brand` | 经 `brand_key_map` 映射为上游 raw brand；未映射抛 `BRAND_MAPPING_UNKNOWN`，不盲传 slug |
| `SearchRequest.page_size` | query `limit` | 正整数校验，上限收敛至 50（候选允许 1..200） |
| `SearchRequest.page_token` | query `cursor` | 不透明原样透传，不解析不构造；禁止控制符与超长 |
| `ProductSnapshot.key` | `data.items[].product_business_key` / `data.product_business_key` | opaque string 原样透传，正则仅作输入防御 |
| `ProductSnapshot.mpn_label` / `brand_label` | `identity.mpn_raw` / `identity.brand_raw` | 原样读取 |
| `ProductSnapshot.document_ids` | `documents[].document_id` | 全部保留、保序去重；非 `doc_` Crockford 格式抛显式适配错误 |
| `ProductSnapshot.primary_document_id` | 无权威来源 | **恒为 `None`**（不按字典序、不解读自由字符串 `role`） |
| `SearchPage.results` | `data.items` | 同业务键多行合并文档关联；不同业务键各自保留 |
| `SearchPage.has_next` / `next_page_token` | `meta.has_more` / `meta.next_cursor` | `has_next = has_more and next_cursor is not None`；不依赖 `total` |
| `SearchPage.requires_brand_input` / `brand_options` | 本地品牌来源分支（不发上游） | 见第 3 节 |

最小权限：计划对象 `scope` 恒为 `product.read`；不发送 `q`、`sort`、`loose`，不覆盖 `release_state`。

---

## 3. 关键约束落实

### 3.1 `EC-DSB-01`（品牌候选来源修正）

- 无 `brand_key` 时，**绝不调用上游 `mpn_match=exact` 接口**（测试用 `transport.calls == []` 断言）。
- 仅有可靠候选来源（注入 `BrandCandidateSource` 且对当前 MPN 返回非空结果）时，`brand_options` 返回真实来源候选（去重保序）。
- 无来源（未注入 source，或 source 返回 `None` / 空元组）时，`requires_brand_input=True` 且 `brand_options=()`，业务层展示“请补充品牌”提示，**不展示伪造候选**。
- **绝不随机选择品牌**；`brand_key` 未映射直接抛 `AdapterCompatibilityError`（零上游调用）。

### 3.2 `EC-DSB-05`（业务键 opaque 红线）与多文档

- `product_business_key` 只作为上游返回的 opaque string 原样透传。
- AST 测试断言 `src/wp_a_provider/` 无 `hashlib` 导入、无哈希函数调用、无网络/DB/Keycloak 导入。
- 夹具中的 `pbk1_<64hex>` 由整数格式化 `f"pbk1_{n:064x}"` 生成，与 MPN 内容无关，且文档明确仅为测试合成值、非冻结编码契约。
- 同业务键多 `document_id`（无论上游分多行返回还是单个 `Product.documents` 多个元素）全部保留关联，不按 `document_id` 字典序排序、不因 `role` 字符串（如 `"PRIMARY"`）自动选主；同业务键但身份字段冲突（`mpn_raw`/`brand_raw` 不一致）fail-closed 为 `503/50301`。

### 3.3 两个接口兼容问题的特别处理

#### A. v4 `document_id` vs 候选 `doc_` Crockford Base32 —— 显式阻断，不编造转换

- 已知差异：v4 `ProductReadResponse.document_id` 为任意非空文本，`pbk1` 可空，`document_version` 为 `str | None`（无可靠跨文档排序依据）；候选 `DocumentRef.document_id` 要求 `^doc_[0-9A-HJKMNP-TV-Z]{26}$`。
- 双重防线：
  1. `v4_compat.py` 的 `adapt_v4_product_record()`：遇到 v4 非 `doc_` 格式 ID 抛 `AdapterCompatibilityError(code="V4_DOCUMENT_ID_UNMAPPED")`；`pbk1` 为 `None` 抛 `"V4_BUSINESS_KEY_UNAVAILABLE"`；只有记录已携带候选格式 ID 时才原样透传，且 `primary_document_id=None`。
  2. 通用 `mapping.py`：即使上游候选响应里混入非 `doc_` 格式 `document_id`，也抛 `AdapterCompatibilityError(code="DOCUMENT_ID_FORMAT_UNMAPPED")`，绝不本地 hash/截断/拼接伪造 `doc_` ID。
- 契约测试同时证明：真实候选 `DocumentRef` Schema 本身就会拒绝 `"doc-001"`、UUID 等 v4 文本 ID（未放松校验）。

#### B. 候选契约未冻结 —— 全部标记 experimental 并显式隔离未决点

- 包常量 `CONTRACT_STATUS = "candidate-v1 experimental"`、`EXPERIMENTAL = True`，`CandidateV1ExperimentalProvider.contract_status` 同名，`README.md` 与模块 docstring 均显式声明非正式可用。
- 测试中硬断言真实 OpenAPI 文件 SHA-256 与 `info.summary` 含 `NOT A FROZEN CONTRACT`、`x-open-blockers` 中 `IQ-09=OPEN`、`MPN-NORM-v1=PROPOSED`、`VISIBLE-STATE-RECONCILIATION=OPEN`。
- **未决契约显式隔离，不猜测**：
  - **`IQ-09`（错误包最终形状 OPEN）**：候选 OpenAPI `ErrorEnvelope` 要求 `data: null` 且 `code >= 40001`，但 `API_CONTRACT_EXAMPLES.md` 中存在 `40302`/`41001` 错误示例把 `data` 写成对象（与 OpenAPI 不一致）。本适配器**不依赖** `error.data` 形状或上游 `message` 文本，只防御性读取 HTTP 状态码、`code` 数值与 `meta.error_key`；无法确认的 `403`/`410`/错误一律 fail-closed 为 `503/50301`，绝不猜成 `404`。
  - **`B6 / VISIBLE-STATE-RECONCILIATION`（`release_state` vs `visible_state` OPEN）**：业务领域对象不暴露生命周期状态字段；请求侧不自行发送 `release_state` 过滤覆盖（沿用上游默认 `RELEASED`/`CONFIRMED`），不自行改名或合并枚举。
  - **`MPN-NORM-v1`（`PROPOSED`）**：客户端不做任何归一化或编码推导，完全交给上游服务端 Normalizer。
  - **`DocumentRef.role` 主文档语义未冻结**：即使值为 `"PRIMARY"` 也不当作权威主文档标记。

---

## 4. 错误映射表（`OD-WPA-10` E1）

| 上游情况 | 对外公开结果 | 备注 |
| --- | --- | --- |
| HTTP 404 | `404 / 40401` | 不存在防枚举 |
| HTTP 403 且 `code=40302` 或 `meta.error_key="PRODUCT_NOT_RELEASED"` | `404 / 40401` | 未发布对外防枚举（覆盖上游“返回 403 避免误判删除”语义） |
| HTTP 410 且 `code=41001` 或 `meta.error_key="PRODUCT_RELEASE_REVOKED"` | `404 / 40401` | 撤回对外防枚举；不再展示 |
| HTTP 403 其他情况（如 `403(a)` 权限不足 / 未知 403） | `503 / 50301` | 绝不映射为 404 |
| HTTP 401 / 429 / 500 / 502 / 503 / 其他 5xx | `503 / 50301` | 不刷 Token、不回退 Mock |
| 上游 422 / 400（如缺 brand 触发 42201 等非法输入） | `503 / 50301` | fail-closed，不伪装空列表 200 或 404 |
| 传输超时 / 连接失败（`TransportTimeoutError` 等） | `503 / 50301` | 不泄露内部原因 |
| HTTP 200 但包络畸形（缺 `data.items`/`meta`/`code!=0` 等） | `503 / 50301` | 不崩溃、不伪造空结果 |

防泄露：对外 `PublicApiError` 仅含 `http_status`、`public_code`、`public_message`，不含上游 `WWW-Authenticate`、内部 `correlation_id`、`request_id`、上游 `message` 或堆栈（专项测试验证）。

---

## 5. 网络 / DB / Keycloak 零调用的可验证保障

1. `conftest.py` 的 autouse 夹具在每个测试期间将 `socket.socket`、`socket.create_connection`、`socket.getaddrinfo` 替换为直接抛错的函数——任何测试若尝试网络访问立即失败。
2. `SyntheticTransport` 为纯内存对象，仅根据注入的数据字典返回预构造的 `TransportResponse`，并记录 `calls` 供测试断言调用次数与参数（无品牌/坏业务键场景断言上游调用增量为 0）。
3. AST 静态扫描全部包源码，确认无网络库、DB 驱动、`jwt`/`keycloak`/`authlib` 导入，无 `connect`/`urlopen`/`Popen` 等调用。
