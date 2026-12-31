# WO-DSBIT-PRODUCTION-LOCAL-READINESS-01（阶段 B 执行工单）

版本：v1.0  
工单状态：DRAFT_PENDING_OWNER_REVIEW；**阶段 B 已获 Owner `OWNER_AUTHORIZED` 实施，待 Owner 审核**  
类型：本地生产准备修复与验证（P1）  
执行环境：Windows 本地开发环境  
关联项目：Ds Bit  
关联基线：WO-DSBIT-PRODUCTION-LOCAL-DEPLOYMENT-PILOT-01

## 1. Owner 阶段 B 授权记录

Owner 明确回复：

> OWNER_AUTHORIZED  
> 已确认：阶段 B 的 B1、B2a、B2b 全部获准实施。  
> 执行 Agent 可以按以下范围开始，不需要再拆分申请。

| 工作项 | 授权内容 | 验收目标 |
|---|---|---|
| B1 | Admin Results 批量读取、内存索引 | 7 次请求中位耗时 ≤ 1,000 ms |
| B2a | 修复零参数表 DuckDB 身份校验 | 空表正确处理，非空表严格校验 |
| B2b | Admin 保留 parse 阶段原始错误 | 不再被嵌套 source.pdf 错误覆盖 |

执行要求：仅限 Windows 本地环境和现有本地试点数据；三项分别记录代码变更、测试结果和验收证据；B1 必须对比同一 Run 的响应内容、字段、权限和耗时；B2a 必须验证空表、正确身份、缺失身份、错误身份和混合身份；B2b 必须验证 `PARSE_EMPTY` 原因能够正确传递，不能把失败变成成功；完成后提交独立审核分支、SHA-256 清单和审核包。

仍未授权事项（全部保持 `NOT_GRANTED`）：生产数据库、云服务器、OAuth / Keycloak、Morrishk 真实 Provider、数据库结构或权限变更，以及业务源码 Push、PR、Merge、部署。

## 2. 阶段 B 范围与约束

### B1. Results 接口优化
- 以阶段 A 调查结论为依据，优先最小修改：消除已确认的不必要重复读取；避免无必要的全量加载和重复计算。
- 保持现有 API 路径、权限验证、响应字段和业务语义；不得删除 Admin UI/API 合同字段；不得通过跳过权限验证或降低数据完整性换取性能。
- 未预先采用分页、缓存、异步化或数据库结构变更。

### B2a. PDF 解析问题修复（零参数表 DuckDB 身份校验）
- 仅针对 A2 确认的 Parser 代码缺陷做最小范围修复。
- 保持现有 PDF 处理规则和 Artifact 状态语义；不伪造空解析结果为成功；不降低 DuckDB 校验标准。

### B2b. Admin parse 失败错误保留
- 保留 Parser manifest 原始失败原因（如 `PARSE_EMPTY`），不被嵌套 source.pdf 副本误报覆盖。
- 不改变 Parser Run 和 Artifact 状态语义，不把失败改为成功。

## 3. 禁止范围（保持 NOT_GRANTED）

连接或修改生产数据库；修改 PostgreSQL Role、ACL、Schema、Migration；OAuth / Keycloak 接入或配置修改；生产凭据、Token 或 Secret 操作；云服务器 SSH、部署、服务重启或配置修改；Morrishk 真实 Provider 启用；生产 PDF 或生产业务数据访问；业务源码仓库 Push、PR、Merge；生产部署；修改本地试点基线提交或重写既有历史。

## 4. 阶段 B 验收标准

- 仅实施 Owner 授权的三项修复；
- 回归测试通过，原有功能和权限语义不变；
- Results 性能改善有可复核数据（7 次中位 ≤ 1,000 ms，响应内容/字段/权限/完整性不变）；
- B2a 空表/非空表严格校验测试通过，真实失败 PDF 重测符合预期，不伪造成功；
- B2b `PARSE_EMPTY` 在真实 Run 与 Admin 映射中保留，失败状态不被改写；
- 不引入新的生产环境依赖；
- 提交独立审核分支、SHA-256 清单和审核包。
