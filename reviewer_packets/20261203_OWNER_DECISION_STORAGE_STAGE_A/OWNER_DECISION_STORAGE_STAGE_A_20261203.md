# Owner Decision — STORAGE_AUTHORIZATION 阶段A最小存储设计授权（A）

| 字段 | 内容 |
|---|---|
| 裁定对象 | `product.read` 最小持久化存储授权申请 v6（commit `fec49ec`）所申请的 `STORAGE_AUTHORIZATION` |
| 裁定性质 | **存储授权（仅阶段A：最小存储模型设计与DDL草案编写）**；不构成DDL执行、部署、生产接入或任何写入能力授权，不构成B-1执行授权，不构成五道Gate中任何一项的通过 |
| 裁定人 | Owner |
| 裁定时间 | 2026-12-03（对话记录） |
| 裁定结果 | **A — 批准阶段A最小存储设计授权** |
| 新状态值 | **`STORAGE_AUTHORIZATION = AUTHORIZED（仅阶段A）`** |

---

## 一、授权对象与范围

获批对象为 v6（commit `fec49ec`）定义的四项最小存储对象：

| # | 存储对象 | 核心依据 |
|---|---|---|
| 1 | 正式产品身份注册表（仅当 Brand、MPN、`variant_key` 均满足已批准条件才允许进入并生成 UID/PBK1） | D-04、D-05、D-08 |
| 2 | 独立待确认队列（PENDING_BRAND、MPN PENDING、variant_key 未定待处理记录；不生成正式 UID/PBK1） | D-12、D-20、D-22 |
| 3 | Brand 权威数据及别名关联（含最小证据引用） | D-01、D-02 |
| 4 | 文档关联（待确认阶段不写入正式关联表） | D-11 |

## 二、授权内容（允许事项）

1. 设计上述四项最小存储模型；
2. 明确表、字段、关系、索引及约束的**设计方案**；
3. 编写 DDL **草案**；
4. 核对现有代码与数据结构，记录兼容性问题。

## 三、明确不授权事项

1. **执行 DDL 或修改任何数据库**——`DDL执行` 为 `NOT_AUTHORIZED`；
2. **部署任何环境**（含测试/隔离环境）——`部署` 为 `NOT_AUTHORIZED`；
3. 接入真实客户数据或原始真实 PDF；
4. 扩大 API 接口、Scope 或任何写入能力；
5. B-1 执行授权——仍 `NOT_GRANTED`；
6. 建立任何正式唯一性索引/约束（variant_key 算法与 lifecycle 状态均未定，见 v6 §四）；
7. 自行创造未裁定的状态枚举名（如 `PENDING_VARIANT`），该命名须在设计阶段A提出后经 Owner 确认。

## 四、阶段A/阶段B的关系

| 阶段 | 本次状态 |
|---|---|
| 阶段A（最小存储模型设计 + DDL草案编写） | **获准**（本次授权的全部范围） |
| 阶段B（实际建表实施） | 未授权；须在阶段A产出经 Owner 另行确认后单独申请 |

**声明**：阶段A产出（设计文档与DDL草案）为**待审阅产物，不是可执行指令**；阶段A与阶段B之间必须存在一次独立的 Owner 确认动作，不得自动流转。

## 五、与申请链的关系

| 事项 | 关系 |
|---|---|
| v1 `c9b6840` → v2 `b4e2d10` → v3 `ac2b24a` → v4 `4fae36f` → v5 `bdb1ae5` → v6 `fec49ec` | 本裁定基于 v6；v1~v5 保留不覆盖 |
| `PRODUCT_READ_API_IMPLEMENTATION = AUTHORIZED`（commit `8539f81`） | 仍为「仅编写代码」，不含本裁定涉及的存储；本裁定未扩大该授权 |
| `product.read` 契约 `CONTRACT_FROZEN`（commit `f1626dc`） | 本裁定以该冻结契约为设计输入，不改变其结构 |

## 六、治理边界（裁定后状态）

| 项目 | 状态 |
|---|---|
| `STORAGE_AUTHORIZATION` | **`AUTHORIZED（仅阶段A）`**（本次新授权） |
| DDL执行 | `NOT_AUTHORIZED` |
| 部署 | `NOT_AUTHORIZED` |
| `PRODUCT_READ_API_IMPLEMENTATION` | `AUTHORIZED`（仅编写，不含存储） |
| B-1 | `NOT_GRANTED` |
| S2 | `NOT_ISSUED` |
| 五道Gate | 全部 `NO` |
| `product.read`契约 | `CONTRACT_FROZEN`（仅该契约自身） |

## 七、后续步骤

由实施 Agent 按 v6 申请包开展阶段A工作，完成后提交**设计结果 + DDL草案**供 Owner 审阅；Owner 审阅确认后方可讨论阶段B。

## 八、文件性质说明

本文件由执行方（AWS Quick）根据 Owner 在对话中给出的裁定原文整理存档。本文件不构成新的裁定，不改变上述裁定内容；如与 Owner 原始裁定存在差异，以 Owner 原始裁定为准。**本次 A 裁定只授权阶段A设计工作，不自动产生后续实施授权。**
