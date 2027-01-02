# P4 UNRESOLVED ISSUES

| 编号 | 问题 | 当前状态 | 建议 |
| --- | --- | --- | --- |
| U-01 | Ds Bit 冲突文档返回合同外空 body 500 | 已定位根因：`ProductReadAmbiguityError` → 宽泛 `except Exception` → 空 500；未修改 Ds Bit | 由 Ds Bit 侧决定明确错误契约或隔离冲突数据；BFF 已安全映射 502 JSON |
| U-02 | 不存在文档返回 403 而非 404 | 保留观察项；审计 reason=`resource_not_found` | 若需 404 语义需另立合同/接口变更，不在 P4 |
| U-03 | `client_secret_basic` 独占性 | `NOT_VERIFIED`：实测 `client_secret_post` 返回 HTTP 200 token | 若必须强制 Basic，仅可另立 Keycloak 配置变更授权；当前未改配置 |
| U-04 | 真实 Ds Bit 停服/中断未实测 | 未测试（不停止现有服务） | 通过本地故障注入覆盖 BFF 错误映射；真实停服测试需 Owner 另行授权维护窗口 |
| U-05 | Morrishk 全局 `site/error` 旧 MySQL 依赖 | 风险已评估；未修改全局代码 | 后续独立工单为 API 增加独立 JSON 错误处理并解耦 DB 初始化 |
| U-06 | Morrishk 业务代码未提交 Git | 工作区保留修改 | 待 Owner 另行授权 commit/push/PR |
| U-07 | 旧站 MySQL 仍为站点其他页面依赖 | 本 BFF 未使用、无回退 | 本工单不处理；继续保持隔离 |
