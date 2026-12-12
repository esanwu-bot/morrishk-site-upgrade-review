# Owner 决定记录：P1-2 Q8 实施细节 D1–D3（2026-12-12 14:31）

| 字段 | 内容 |
|---|---|
| 决定人 | Owner |
| 决定时间 | 2026-12-12 14:31（对话记录） |
| 依据 | Agent F 第一阶段冲突分析回执；Handler 核对意见 |
| 整理方 | Local Handler（AWS Quick），本文件只转录，不另作裁定 |

## 一、决定内容
| 决策项 | Owner 选择 | 边界 |
|---|---|---|
| D1 | `ErrorDetail.code` 的 `Literal` 扩为 4 个值（`FORBIDDEN`、`MISSING_CREDENTIALS`、`INVALID_TOKEN`、`INVALID_REQUEST`）；`test_e1_error_code_literal_is_single_valued` 的断言改为集合相等 | **只改这一处断言**。`INTERNAL_ERROR` 继续由 `test_e1_any_other_code_is_rejected` 拒绝 |
| D2 | 没有注入校验器时，返回**空体 500** | fail-closed：不算认证通过，不回退到测试替身，不转成 401，不调用 repository，不返回内部异常细节。**返回 500 不等于真实认证已经实现** |
| D3 | `read_product` 改为 `async def`；表单体用标准库 `urllib.parse.parse_qs` 解析；同步的 repository 调用通过 Starlette 现有的 `run_in_threadpool` 执行 | **不新增依赖** |

## 二、第二阶段的硬性约束
1. 文档必须写清楚两件事：RS 侧认证框架已经实现；Token 验签没有实现，仓库里也没有真实的校验器。部署仍然禁止。
2. 有 65 处测试只改了准备代码，必须逐处列出，并用 diff 证明断言一行没改。唯一允许的断言修改是 D1。
3. 校验器抛出的任何异常，一律落到空体 500，绝不能降级为认证通过。
4. Q8 授权范围不变：不写 JWT 解析、算法、密钥、JWKS、issuer，不接真实 AS，不做审计、存储、部署配置，不开放给 Morrishk 调用。
