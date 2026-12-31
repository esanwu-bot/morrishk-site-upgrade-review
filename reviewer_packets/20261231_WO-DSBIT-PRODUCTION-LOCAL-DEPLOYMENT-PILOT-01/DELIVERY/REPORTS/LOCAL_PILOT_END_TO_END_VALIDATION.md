# LOCAL_PILOT_END_TO_END_VALIDATION

- 工单：WO-DSBIT-PRODUCTION-LOCAL-DEPLOYMENT-PILOT-01 v1.0
- 阶段：L5 端到端本地试点验证
- 证据：`pilot_e2e_summary.json`、`pilot_failure_path_summary.json`、`pilot_live_service_smoke.json`、`pilot_ui_smoke.json`、`pilot_resource_snapshot.json`、`pilot_services_pids*.json`、`pilot_services_stop_record*.json`、`pytest_full.log`
- 结论：`LOCAL_PILOT_COMPLETED_WITH_DISCLOSURE`（核心真实本地链路全部跑通；存在明确披露项，未宣称生产可部署）

## 1. 端到端链路与规范数据集

链路已验证：

`Owner 指定本地 PDF → Admin 上传 SOURCE_PDF → Parser Run（本地真实 Stage B-1 CLI）→ 六类 Artifact 元数据 + 本地文件存储 → 试点 PostgreSQL → Business API v1（API-01～06 + History，真实只读角色）→ Admin（HTTP + Playwright SPA）`

规范数据集（全程 `LOCAL_PILOT_TEST_DATA_NOT_PRODUCTION`）：

| 对象 | 标识 / 值 |
|---|---|
| 产品 ID | `PRD-01529F4F8988` |
| 产品 PBK | `prd_2C0JC0WRWAYVQCDT1N00F9NKCS` |
| 隐藏产品 PBK（未发布 L1） | `prd_643W2XR2KESNJJQHA75VWBJATR`（Business API 不可见且与不存在 PBK 不可区分） |
| 文档 / v1 | `DOC-LOCAL-PILOT-4a4ffb3b8b` / `VER-AB0B6466016E`（SOURCE_PDF `ART-EE16E0441AF7`） |
| 文档 v2（历史测试） | `VER-E7FA08AF3F60`（仅登记，无 SOURCE_PDF/Parser Run；v1 进入 SUPERSEDED） |
| Parser Run | 内部 `ar-20261231T095042-fb9cf4ce` / 外部 `pr_53e27cabc12d05a4d4bb4fdf1f904e85` |
| 产品发布状态 | L6 + `last_publication_sync=SYNCED`；`data_version` 6→7 |
| 测试 PDF | `74FCT16244CTPVCTG4__cy74fct16244t.pdf`，63,694 bytes，SHA-256 `718c5ef091ce8b60c83da6cbf13bb3ebaea1d41af0a891f831aa553f3924c4bc` |
| 本地存储根 | `E:\workspace\.scratch\dsbit-admin-03-dev\public\pdf\wo_dsbit_local_pilot_20261231` |

## 2. 端到端验证项与结果

| 验证项 | 结果 |
|---|---|
| PDF 导入与来源记录 | 通过：SOURCE_PDF 注册/上传，SHA-256 与大小一致；`data_origin=SYNTHETIC_TEST_DATA`，note 标注本地试点非生产 |
| Parser Run 创建与状态记录 | 通过：QUEUED→COMPLETED，阶段状态与 QC 真实落库；单任务串行 |
| 六类 Artifact 适用元数据登记 | 通过：1 SOURCE_PDF + 15 PARSE_JSON + 2 PARSE_PARQUET + 1 QC_REPORT + 2 RUN_MANIFEST + 1 DERIVED_PDF NOT_PRODUCED = 22 行；REGISTERED 文件 21 个全部存在、大小/SHA/verify 通过 |
| Document Version 与 Parser Run 关联 | 通过：版本 `current_parser_run_id` 指向规范 Run，`parser_runs.version_id` 反向对应 |
| API-01～API-06 数据读取 | 通过：真实 PG 数据，无 Mock；字段/错误/分页/隐藏资源/scope/fail-closed 验证通过 |
| Parser Run History 查询 | 通过：Admin BFF 可读；普通 BFF 读历史 403(b)；v1 变历史后同一规则通过 |
| Admin 历史页面查询 | 通过：文档 v1/v2、产物追溯（选择 v1 显示完整 22 行/六类）、解析任务页显示规范 Run；Playwright 实测 |
| 无效身份/无权限 | 通过：无 token/未知/过期/缺 azp 401；缺 scope 403+challenge；viewer 写请求 403；伪造 Admin claims 普通客户端 403 |
| 隐藏资源 | 通过：未发布隐藏产品 403 `Forbidden`，与不存在 PBK 不可区分；隐藏历史 Run/Artifacts 对普通 BFF 403 |
| 数据库故障场景 | 通过：不可达回环端口导致 503 `DEPENDENCY_UNAVAILABLE`，无 Mock 回退；错误体无 items |
| 指针不一致 fail-closed | 通过：`current_version_id` 指向非 VALID 版本时 API-04/History 均 503，恢复后 200 |
| 服务重启后持久化 | 通过：重建 app/service 实例后 PBK、版本、历史 Run 外部 ID、产物仍可读；真实 uvicorn 停止/重启后 HTTP 冒烟与 Playwright UI 再次通过 |
| 所有测试数据标识 | 通过：产品/文档/版本/备注均带 `LOCAL_PILOT_TEST_DATA_NOT_PRODUCTION` 或本地试点非生产中文标题；无正式业务数据标记 |
| 失败路径不污染当前版本 | 通过：篡改 SOURCE_PDF 导致 409 `SOURCE_PDF_INTEGRITY_ERROR`，无 Run/Artifact，`current_parser_run_id` 保持 null、`parse_status=NOT_RUN`（`pilot_failure_path_summary.json`） |

## 3. 真实服务运行方式与监听地址

| 服务 | 启动脚本 | 监听地址 | 数据库身份 | 认证/环境标识 |
|---|---|---|---|---|
| Admin | `admin/run_pilot_admin.py` | `http://127.0.0.1:8092` | `dsbit_admin_app` | `LOCAL_TEST_IDENTITY_SIMULATION_ONLY`；环境标签 `本地生产试点环境 · 本地合成测试数据（非生产）` |
| Business API v1 | `admin/run_pilot_business_api.py` | `http://127.0.0.1:8091` | `dsbit_business_read`（READ ONLY） | `LOCAL_SYNTHETIC_AUTH_ONLY`（非 OAuth/Keycloak） |
| Parser Worker | `admin/run_pilot_parser_worker.py` | `http://127.0.0.1:8093` | `dsbit_parser_local` | 本地测试身份模拟；仅本地 Parser 接口 |

- 三个服务均由本地 `D:\Program Files (x86)\python\python.exe` 启动，绑定 127.0.0.1，日志保存在证据目录 `live_logs/`、`live_logs_restart/`。
- 已实际启动、HTTP 冒烟、Playwright UI、停止两次：`pilot_services_stop_record.json` 与 `pilot_services_stop_record_restart.json` 均 `clean_stop=true`，停止后 8091/8092/8093 无监听；最终确认 `pilot_ports_listening=0`。
- 启动方式可重复：使用相同环境变量与脚本重启成功，数据持久化可见。

## 4. 自动化测试结果

最终完整套件（命令：`PYTHONPATH=<repo>/admin/src;<repo>/admin/tests DS_PILOT_E2E=1 python -m pytest admin/tests -q`）：

- **178 passed，10 skipped，0 failed**；1 条 `StarletteDeprecationWarning`（`httpx` 与 TestClient 的既有弃用提示，不是失败）。
- 3 个本地试点真实 PostgreSQL 测试（数据库边界、端到端主流程、篡改失败路径）在 `DS_PILOT_E2E=1` 下通过。
- 10 skipped 为已接受套件中既有条件/门控跳过项；没有试点必需测试被跳过。
- 过程记录：首次全量运行时发现 `pilot_postgres.py` 位于 `business_read/` 触发既有边界测试（已移至 `dsbit_admin/pilot_postgres.py` 后通过）；并发 audit 测试 `test_jsonl_concurrent_writers_do_not_interleave` 在负载下偶发 `AUDIT_LOCK_TIMEOUT`，定向重跑通过，最终全量通过（详见执行日志）。

## 5. 性能与资源占用（本地工作站）

资源快照（`pilot_resource_snapshot.json`，服务运行期间采集）：

| 组件 | Working Set | Private | CPU 秒（启动至快照） |
|---|---:|---:|---:|
| Business API :8091 | 65.93 MB | 51.89 MB | 2.41 s |
| Admin :8092 | 70.34 MB | 57.36 MB | 10.64 s |
| Parser Worker :8093 | 68.34 MB | 54.25 MB | 2.67 s |
| postgres（采样进程） | 20.64 MB | — | 0.38 s |

- 数据库大小约 10 MB（快照时 10,539,491 bytes；最终数据后 10,703,331 bytes）。
- 试点存储目录在含探测/多轮测试数据后：402 个文件、约 44.77 MB。
- 单份规范测试 PDF 轮询观测解析耗时 **12.774 秒**；规范 Run 登记 22 行 Artifact，REGISTERED 合计 2,609,600 bytes。
- 单任务串行、无并发批量；未做规模压力测试。
- 性能发现：Admin 的 `/api/parser-runs/{id}/results` 对 426 Evidence/候选返回 259 KB 耗时约 12.5 秒（已接受服务层实现），生产前需评估；Business API 读取具备 limit/cursor 与显式列投影，但生产前仍需查询计划及 N+1 评审（详见 Business API/Admin 报告）。

## 6. 关键问题与未完成事项

1. **Admin 前端形态差异**：实际复用已接受 FastAPI 同源原生 SPA，不是工单文字所述 React + Vite SPA；未新建 React 工程。
2. **认证为本地模拟**：Business API 使用 `LOCAL_SYNTHETIC_AUTH_ONLY` 合成 token；Admin 使用本地测试身份模拟；均非真实 OAuth/Keycloak/真实 BFF 已验证。
3. **真实 PDF 兼容性**：2 个本地 Owner 目录 PDF 探测失败（PARSE_EMPTY / DUCKDB_VERIFICATION_FAILED），最终选用 1 个可成功 PDF；生产前需真实文档集兼容性验证。
4. **Artifact 完整性限制**：`DERIVED_PDF` 为 `NOT_PRODUCED` 占位；Stage B-1 正式参数固定 0、QC `PASS_WITH_WARNINGS`（2 warnings，9 partial tables）；`record_count` 与部分 `schema_version` 为空/不适用。
5. **真实重复解析/并发保护未压测**：已覆盖篡改失败路径与已接受测试；未做第二次真实重复解析与并发双启动演练。
6. **UI 自动化覆盖范围**：浏览器实测登录、环境标签、产品过滤/详情、文档版本、产物追溯/校验、解析任务页、刷新、viewer 只读；UI 分页按钮未逐点点击（API 已测），未做跨浏览器/移动端。
7. **Windows 本地化日志告警**：Business API 启动时 `icacls` 中文输出导致 Python `subprocess` reader thread 出现 `UnicodeDecodeError` 日志，服务仍正常；需后续修正日志解码。
8. **验证数据积累**：本地试点库保留了多轮迭代/失败探测的 `LOCAL-PILOT-*` 测试夹具（最终计数：products 22、identities 22、documents 15、versions 19、parser_runs 10、document_artifacts 203），全部为本地试点非生产数据，未清理也未导入任何历史库/生产。

## 7. 本地与生产环境差异

| 维度 | 本地试点 | 生产前必须补齐/不能照搬 |
|---|---|---|
| 数据库认证/网络 | 本机回环、本地 trust 免密登录 | 密码/TLS/网络隔离、密钥轮换、最小权限认证（pg_hba 不放宽）、备份恢复 |
| 身份认证 | 合成 token / 本地测试登录 | 真实 Keycloak/OIDC、真实 BFF 与服务器端 allowlist、token 签名/过期/审计 |
| 对象存储 | 本地 Windows 文件目录 | 真实对象存储/S3 或受控存储、加密、生命周期、容量与并发 |
| 数据 | 本地合成测试数据 | 真实数据接入审批、脱敏/权限/来源与合规 |
| Parser 并发/规模 | 单进程单 PDF 串行 | 队列、并发控制、超时/重试/故障恢复、真实语料兼容性 |
| 前端 | 已接受 FastAPI 原生 SPA | 若需 React/Vite 需另立项；性能、跨浏览器测试 |
| 运维 | 手动启动/停止脚本 | 服务化部署、监控、日志、告警、优雅停机、CI/CD、部署授权 |
| 云/生产操作 | 完全未触碰 | 需独立 Owner 授权与上线变更流程 |

## 8. 生产部署前仍需完成

1. 真实 Keycloak/OAuth 与 Admin BFF 接入、真实凭据管理、移除所有本地模拟身份/合成 token。
2. 生产 ACL/角色/认证策略评审（不得复制试点列级 `users` UPDATE、本地 trust 免密）；独立数据库/存储与备份恢复演练。
3. 真实 PDF 语料兼容性评估与 Stage B-1 失败模式处理；决定 `DERIVED_PDF` 是否另行建设及正式参数发布流程。
4. 性能优化与压测：Admin `/results` 延迟、Business API 查询计划/N+1、Parser 队列与资源上限；大规模前不做无界并发。
5. 修复 Windows `icacls` 输出解码告警；统一跨平台日志/审计实现。
6. Admin 前端技术栈确认（是否接受现有 SPA 或另建 React+Vite）；补全 UI 分页按钮/跨浏览器自动化。
7. 生产部署、云服务器操作、真实 Provider/OAuth/Keycloak 配置、业务源仓库 Push/Merge 均 **NOT_GRANTED**，需另行授权。

## 9. 最终结论

**LOCAL_PILOT_COMPLETED_WITH_DISCLOSURE**

核心链路（真实本地 PostgreSQL 试点库 + Admin + Parser Run + 六类 Artifact + Business API v1 + 浏览器 UI + 重启持久化 + 失败 fail-closed）全部完成并通过；上述披露项（前端形态、模拟认证、真实 PDF 兼容性、DERIVED_PDF/record_count 限制、重复解析/并发压测未做、性能与 Windows 编码告警等）未被表述为生产通过，生产部署前须完成对应事项并获得独立授权。
