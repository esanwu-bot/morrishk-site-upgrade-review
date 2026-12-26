# OWNER_ACCEPTANCE_RECORD — WP-A 本地 Provider 适配层骨架（candidate-v1 experimental）

- **Owner 决定**：`OWNER_ACCEPTED`（2026-12-26，由 Owner 在对话中明确输入 `OWNER_ACCEPTED` 确认 Reviewer 建议的决策文本）
- **审查最终结论**：`PASS_WITH_DISCLOSURE`
- **闭环方式**：内部 Review（Reviewer 直接核对 ZIP 源码与独立复跑）→ Owner 确认裁定

## 1. 验收对象（冻结交付物身份）

- **被验收压缩包**：`wp-a-local-provider.zip`
  - 大小：`39,352` bytes
  - SHA-256：`2bca4e4e963a08b78f231d426e11fa7c73c9265b583139476fa1d3b7c3a549bb`（Owner 决策文本中缩写为 `2bca4e4e...c3a549bb`）
  - 文件数：18 项（`src/`、`tests/`、`README.md`、`TEST_RESULTS.md`、`pytest_output.txt`、`SHA256SUMS.txt`）
  - 内部清单：`SHA256SUMS.txt` 17/17 通过
- **交付所在审核分支与提交（执行方记录）**：分支 `review/20261226-dsbit-admin-02-readiness`，提交 `b3a563a3b5e5781d5a0e5bcc255bd355fe42d5d3`（父 `5fd2767b97903b9b181dedb7b64e9f19db1dbeee`），目录 `reviewer_packets/20261226_WPA_LOCAL_PROVIDER/`。
- **Reviewer 核验边界（如实区分）**：Reviewer 直接核对的是当前会话中的 **ZIP 本体**（已独立确认大小、SHA-256、18 项文件数与内部 17/17 清单）；Reviewer **未独立确认 Git 提交身份**。
- 本收口记录位于**独立目录** `reviewer_packets/20261226_WPA_LOCAL_PROVIDER_CLOSURE/`，**不修改**已验收 ZIP，也不修改原审核目录 `reviewer_packets/20261226_WPA_LOCAL_PROVIDER/` 中的任何文件或其 `PACKET_SHA256SUMS.txt`（21 项保持永久有效）。

## 2. Owner 裁定原文记录

> OWNER_ACCEPTED：接受 `wp-a-local-provider.zip`（SHA-256：`2bca4e4e...c3a549bb`）作为本轮本地 Provider skeleton 交付，审查结论为 `PASS_WITH_DISCLOSURE`。接受范围仅限本地骨架与已验证测试，不代表 Schema 契约测试全部通过，不构成 WP-A 实施授权。P2-01、P2-02、P2-03 及 P3 项作为后续改进事项，其中 P2-02 应在进入真实上游集成前修复并验证。WP-A 继续保持 `BLOCKED / NOT_GRANTED`，P0 `1/15`，G-07 未豁免。

## 3. 接受范围与披露边界

### 3.1 接受范围内

- 本地 Provider adapter skeleton 与代码分层：`domain.py` 业务领域类型与候选 OpenAPI wire 字段解耦，`ports.py` 标准端口（`search_products` / `get_product_detail`）、`adapter.py`、`mapping.py` 映射分离。
- 已确认保留的实现红线：
  - 无品牌时不发送无效上游 exact 请求；仅在有可靠候选来源时返回真实候选，否则提示补充品牌且不伪造候选、不随机选品牌。
  - `product_business_key` 仅作 opaque string 原样透传，不本地生成或重算。
  - 多文档保留关联，不按字典序或自由 `role` 隐式选主。
  - v4 自由文本 `document_id` 不符合候选 v1 `doc_` Crockford 格式时显式阻断，不编造转换。
  - `IQ-09`、B6、`MPN-NORM-v1` 未冻结内容不被擅自固化，全部标记 `candidate-v1 experimental`。

### 3.2 测试证据分层（严格区分已独立复跑与未独立复跑）

- **Reviewer 独立复跑通过**：45 项不依赖候选 OpenAPI 文件的非 Schema 测试（Reviewer 报告已独立复跑通过；并独立确认 ZIP 内部 17/17 哈希通过）。
- **Reviewer 未确认通过**：其余 **7 项**依赖候选 OpenAPI 夹具（`openapi_spec`）的测试未获 Reviewer 独立确认通过。执行方核对这 7 项的确切构成为：
  - `tests/test_schema_contract.py` 中 6 项（3 项直接用 `openapi_spec`，3 项经 `check_schema` 间接依赖 `openapi_spec`）；
  - `tests/test_provider_ports.py::test_domain_types_do_not_expose_candidate_openapi_field_names` 1 项（直接使用 `openapi_spec`）。
  - 未确认原因：ZIP 未附带候选 OpenAPI 文件，且 `tests/conftest.py` 第 17–20 行默认路径硬编码为开发机 Windows 绝对路径（虽提供 `CANDIDATE_OPENAPI_PATH` 环境变量替代入口，交付包本身不自包含）。执行方本地报告的 7 项通过不能替代 Reviewer 独立验证。
- **明确不属于本次授权**：WP-A 实施授权、真实上游集成许可、上游候选端点联调、部署授权、生产/真实 DB/DDL/Keycloak/凭据授权。P2-02 未修复验证前不得进入真实上游集成路径。

## 4. 后续改进事项（已确认成立，作为后续任务保留；本验收件不修改）

| 编号 | 优先级/时点 | Reviewer 确认的问题与执行方复核事实 | 后续修复验收要求 |
| --- | --- | --- | --- |
| **P2-02** | **优先；进入真实上游集成前必须修复并验证** | `mapping.py` 403/410 判断用 `or`（`code_int == 40302 or error_key == "PRODUCT_NOT_RELEASED"`、`code_int == 41001 or error_key == "PRODUCT_RELEASE_REVOKED"`）。两个信号同时存在但语义冲突时（如 403、`code=40301`、`error_key="PRODUCT_NOT_RELEASED"`）会错误映射为 `404/40401`。 | 增加明确冲突检测：两字段同时存在但语义不一致时统一 fail-closed 为 `503/50301`；仅单信号存在且明确匹配时才映射对应语义；补齐全部冲突组合单元测试。不得扩大错误映射范围。 |
| **P2-03** | 接口边界事项（不表述为已发生公网泄露） | `adapter.py` 直接调用 `BrandCandidateSource` 未封装来源异常，`ports.py` 未定义异常契约，来源异常可越过 Provider 边界。是否泄露给公网取决于未来调用层处理，当前交付未证明已发生实际公网泄露。 | 在 `ports.py` 明确品牌候选来源异常契约；`adapter.py` 捕获来源异常并按受控策略 fail-closed（不得泄露内部异常细节，也不得用伪造候选兜底）；补异常注入测试。 |
| **P2-01** | 补齐自包含后复跑 7 项测试 | `tests/conftest.py` 第 17–20 行默认依赖单一 Windows 硬编码路径且 ZIP 未附候选 Schema，交付包不自包含。 | 解除对单一 Windows 路径的依赖（如清晰仓库相对路径解析 + 环境变量覆盖，并在交付包/说明中明确随附经哈希校验的候选 Schema 副本或其仓库相对路径）；补齐后由独立环境复跑全部 52 项（含 7 项 Schema 相关测试）通过。 |
| **P3-01** | 测试覆盖缺口（非已发现逻辑缺陷） | `merge_same_key_snapshots()` 本身按 `product_business_key` 分组、不同键保留不同结果；但缺单次响应内「同 MPN、不同品牌、不同业务键」并存测试。 | 补单次响应多品牌多业务键并存测试，断言结果条数、业务键各自独立且不随机选品牌。 |
| **P3-02** | 小型健壮性与清理 | `meta.limit` 仅检查整数未检查正数（候选 `PageMeta.limit` 有 `minimum: 1`）；`mapping.py` 第 157 行确有冗余局部导入 `from .errors import AdapterCompatibilityError`（12 空格缩进处，顶层已有同名导入）。 | `meta.limit` 补 `>= 1` 正整数校验（不符 fail-closed `503/50301` 并补测试）；清理第 157 行局部导入改用顶层导入。 |

**修订纪律**：上述修正不得在已验收的 `wp-a-local-provider.zip`（SHA-256 `2bca4e4e...c3a549bb`）上原地改写后冒充同一交付；后续修复须另建修正版本/新提交，经 Reviewer 复核后报 Owner 确认。本轮 `OWNER_ACCEPTED` 不等于已授权立即启动修正编码，修正工作待 Owner 明确指示后启动。

## 5. 保持不变的边界

- WP-A 实施准入继续 `BLOCKED / NOT_GRANTED`，P0 `1/15`（仅 `CQ-21` 为 `MET_O_ONLY`），`G-07` 未豁免；候选契约仍 `CANDIDATE_NOT_FROZEN`，上游候选端点仍零实现。
- Priority-3 三项 EC（`EC-DSB-06`/`05`/`01`）内部闭环 `PASS` 不变；外发事实仍为 `PREPARED_NOT_SENT`（0 外发、0 外部回复），不虚报 `SENT` 或外部 `E`。
- 冻结代码与仓库不变：Ds Bit Admin 冻结 worktree 保持 `2b4ae719bfc96aedb02633b51cf39a9570971331` 零修改；本记录提交不触碰 `icpdf-extractor` 仓库代码。
