# 未关闭事项与披露

本文件列出本工单已知限制、披露与未关闭事项；均不影响本次“本地 API-01～04 实现与合成数据测试”的完成判定，但对后续真实接入/验收有约束。当前状态 `COMPLETED_PENDING_OWNER_REVIEW`，未登记 Owner 接受。

## 1. 披露事项（随交付保留）

| 编号 | 披露 | 影响与边界 |
|---|---|---|
| D-S2-01 | **本地认证为合成 verifier，不是生产 JWT 验证** | `LocalSyntheticTokenVerifier` 仅依据测试夹具预置的合成 token→已验证 claims 映射，未实现签名/JWKS/issuer/audience/TTL；真实 Keycloak/OIDC 集成测试未执行。生产接入必须另行实现/验证真实 `TokenVerifier`，保证 `VerifiedTokenClaims` 只来自已验证 Token。 |
| D-S2-02 | **未运行 11 项 PostgreSQL 集成测试** | 全量回归命令为 `-k "not postgres"`，153 passed，11 deselected；未执行任何真实 PostgreSQL 连接/事务/并发/ACL 测试。11 项清单见 `API_01_04_TEST_REPORT.md` 第 4 节及 `07_S2_TEST_COLLECT_POSTGRES_DESELECTED.txt`。 |
| D-S2-03 | **未连接真实 Ds Bit Business API / Morrishk / Keycloak / 网络** | 未创建 `dsbit_business_read`、未配置 `DSBIT_V1_READ_DATABASE_URL`、未执行 SQL/迁移/回滚、未修改角色/ACL/`pg_hba.conf`、未部署/推业务仓库。 |
| D-S2-04 | **S2 本地 API 未接入生产 `app.py`** | 新增 `create_business_read_app` 独立本地 FastAPI 工厂，仅测试/本地显式注入使用，未挂载到生产 Admin 应用，未开放端口/外部网络访问；生产接入与路由暴露需后续授权。 |
| D-S2-05 | **S1-A 服务层/DTO 原样复用** | `business_read` 内部包未修改；S2 仅在包外增加本地 HTTP/auth 适配层。S1-A `CallerContext` 内部信任边界假设延续（见 D-S2-06）。 |
| D-S2-06 | **S1-A `CallerContext` 信任边界假设仍在** | 已接受的内部服务以 `CallerContext` 为受信边界；本地适配强制经 `VerifiedTokenClaims` + 非空 `azp` + 服务端 allowlist 构造上下文，且不读取外部 role/purpose 字符串；但未改造已验收 `CallerContext` 默认值。生产认证适配器必须作为唯一可信入口，禁止外部请求直接构造上下文。 |
| D-S2-07 | **R03 合同文档历史头部仍写 `NOT_FROZEN`** | R03 提交 `e84940b...` 的合同正文头部保留历史草稿标注 `NOT_FROZEN` 与历史 `403(b)` 无 challenge 旁注；本工单按用户明确基准（R03 提交 `OWNER_FROZEN`、Owner 已决定 C-01/C-03/C-04/C-05 及 F-03/F-04 CLOSED）执行，并与冻结正文/OpenAPI 一致。未改写历史审核文件。 |
| D-S2-08 | **API-01 `mpn`/`brand` 过滤沿用 S1-A 规范化身份精确匹配** | 过滤基于 S1-A 规范化后的 `mpn_normalized`/`brand_normalized` 精确匹配，不返回 `mpn_status` 非 `MATCHED` 的产品；测试数据仅覆盖单一 `p2-v1` 合成数据集，未做跨 `normalizer_version`（p1/p2/p3）兼容矩阵验证；合同要求仅精确匹配 `mpn`/`brand`，未新增扩展排序/模糊搜索。 |
| D-S2-09 | **测试边界断言依赖源码结构** | 既有 S1-A 回归测试禁止 `business_read` 包内出现 FastAPI/APIRouter 依赖；S2 新增 FastAPI 适配层因此放在 `dsbit_admin/business_api_v1_local*.py`（包外），测试内以结构断言维持 S1-A 边界；后续重构需保持该边界。 |
| D-S2-10 | **审计 sink 使用内存记录** | S2 测试使用 `MemoryReadAuditSink` 验证审计原因码；JSONL 持久化审计链仅在 S1-A 既有测试覆盖，未在真实共享日志目录/生产环境验证；未写真实审计文件。 |
| D-S2-11 | **本地合成数据非真实数据** | 全部 API 测试使用 `InMemoryAdminStore` 合成数据；`data_origin=SYNTHETIC_TEST_DATA` 原样输出；不证明真实数据库行、PBK 回填数据或真实 Morrishk 本地商业字段行为。 |
| D-S2-12 | **既有审核提交/历史证据包未修改** | 本工单审核包在独立分支基线 `24319d3...` 上新增；未修改既有 S1-D 证据包或历史验收记录；业务源码只在本地工作树分支提交，未 remote push。 |
| D-S2-13 | **测试 warning** | 全量/targeted/business_read 运行各有 1 个 warning：Starlette `TestClient` 依赖 `httpx` 的既有弃用提示；非失败，不影响断言结果。 |
| D-S2-14 | **S2 工单状态非 Owner 接受** | 执行侧与交付物只建议结论 `PASS_WITH_DISCLOSURE`；不得将本工单或 S2 记为 `OWNER_ACCEPTED`/`OWNER_ACCEPTED_WITH_DISCLOSURE`，Owner 验收需单独决定。 |

## 2. 未关闭事项（后续阶段，均未授权）

| 编号 | 未关闭事项 | 当前状态 / 阻塞 |
|---|---|---|
| O-S2-01 | 真实认证接入（Keycloak/OIDC、真实 JWT/JWKS/issuer/audience/TTL、真实 Client/Scope/allowlist） | 未授权；需在设计并授权生产 `TokenVerifier` 与配置后进行 |
| O-S2-02 | 真实数据库只读身份 `dsbit_business_read`、`DSBIT_V1_READ_DATABASE_URL`、真实 PostgreSQL 11 项集成测试、S1-C-B | `NOT_GRANTED / HELD_AUTH_PRECONDITION`（S1-C-B）；需单独认证/权限方案与授权 |
| O-S2-03 | S2 真实数据库接入 / 生产部署 / 外部网络暴露 / 业务仓库 push-merge | `NOT_GRANTED`；需独立授权 |
| O-S2-04 | S1-C-C / S1-C-D / S3–S5 | `NOT_GRANTED` |
| O-S2-05 | API-05/06、PDF 上传/解析、Artifact/Evidence/Candidate/Review/Formal 接口 | 本工单明确排除，未实现 |
| O-S2-06 | 生产 `app.py` 路由挂载与真实持久化审计 sink | 未授权；后续生产接入时需评审 |
| O-S2-07 | 跨 `normalizer_version`（p1/p2/p3）过滤矩阵与真实 PBK 回填数据验证 | 真实数据/PBK 回填相关 S1-C-B 阻塞；当前仅本地 p2-v1 合成覆盖 |

## 3. 阻断性判断

- 对“本工单范围：API-01～04 本地服务层/DTO/查询逻辑/合成数据测试/独立审核包”未发现阻断性缺项或矛盾；11 项 PostgreSQL 测试、真实认证与真实 Business API 均属本工单明确未授权/不要求执行范围，已按披露记录。
- 未发现源码修改超出 4 个新增文件；未发现既有测试回归；未发现交付包包含真实凭据/密码/Token/敏感连接字符串。
