# Phase 1 设计草案 5：涉及的 29_ 待 Owner 决策字段清单

| 项 | 值 |
|---|---|
| 文档编号 | MRH-DSBIT-SESSIONB-B1-PHASE1-DESIGN-005 |
| 状态 | **INVENTORY — READ_ONLY — NO_DECISION** |
| 性质 | 整理性盘点；不裁定任何字段，供 Owner 优先排序参考 |
| 依据 | `29_/OWNER_DECISION_REGISTER.md`；设计草案 1–4 中标注的依赖项 |

## 1. 按 Phase 1 设计草案中的依赖关系汇总

| 字段 ID | 决策问题 | 被哪份设计草案依赖 | 当前状态 |
|---|---|---|---|
| D-01 | Brand 权威来源与注册表 | 草案 1（Brand 字段设计） | `PENDING_OWNER` |
| D-02 | Brand 规范化/别名/合并/更名 | 草案 1（`brand_norm` 计算） | `PENDING_OWNER` |
| D-03 | MPN 归一化规则 | 草案 1（`mpn_norm` 计算，已部分由 B5 冻结覆盖，但 D-03 本身是另一独立字段，需核对与 B5 的关系） | `PENDING_OWNER` |
| D-24 | 全局产品跨租户共享 | 草案 4（API Tenant 隔离） | `PENDING_OWNER` |
| D-28 | 404/403 存在性泄露策略 | 草案 4（§3 安全范围） | `PENDING_OWNER` |
| D-30 | OAuth Scope 与 Tenant ACL 组合 | 草案 4（`product.read` scope） | `PENDING_OWNER` |
| D-33 | Tenant Product Access 模型与级别 | 草案 4（API Tenant 过滤） | `PENDING_OWNER` |
| D-46 | 首期 Evidence visibility 范围 | 草案 4（Field 级访问控制） | `PENDING_OWNER` |
| D-49 | Global Product 唯一写入入口 | 草案 2（`ProductMaster` 写入模型，Phase 2/4 范畴） | `PENDING_OWNER` |

## 2. 建议优先级（建议，不代为裁定）

按"对 Phase 1 设计草案落地代码的直接阻塞程度"排序：

| 优先级 | 字段 | 理由 |
|---|---|---|
| 高 | D-01、D-02、D-03 | 直接阻塞草案 1（Business Key/Global ID）的字段语义确定；不裁定则无法最终确认 `ProductIdentity` 模型字段定义 |
| 中 | D-30、D-33、D-24 | 阻塞草案 4（API）的安全范围，但 API 本身排在 Roadmap Phase 5，时间上晚于 Phase 1 | 
| 中 | D-28、D-46 | 同上，影响 API 细节但不阻塞 Phase 1/2 的模型设计 |
| 低（暂不需要） | D-49 | 属于 Phase 2/4 的写入入口设计，Phase 1 阶段的只读设计文档不依赖此项裁定 |

## 3. 声明

本清单不改变 29_ 任何字段的状态，全部维持 `PENDING_OWNER`；不构成裁定请求的强制顺序，仅供 Owner 参考；Owner 仍可按任意顺序或范围裁定。
