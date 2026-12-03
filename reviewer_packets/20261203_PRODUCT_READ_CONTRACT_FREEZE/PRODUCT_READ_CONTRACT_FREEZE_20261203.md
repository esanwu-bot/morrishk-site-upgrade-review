# Owner Decision — product.read 契约冻结（Contract Freeze，范围限定）

| 字段 | 内容 |
|---|---|
| 裁定对象 | `product.read` API最小读取契约（v3，复核仓库commit `cd120ef`） |
| 裁定性质 | **Contract Freeze——仅限product.read这一个契约本身**，不构成API编写/部署/生产接入授权，不构成五道Gate中`CONTRACT_FROZEN`总闸的通过 |
| 裁定人 | Owner |
| 裁定时间 | 2026-12-03（对话记录） |
| 冻结依据 | v3（commit `cd120ef`）经5项定点复核全部通过后冻结 |

---

## 一、冻结范围

本次冻结的对象是 `MORRISHK_DSBIT_MIN_INTEGRATION_SCOPE_v2` 范围内 `product.read` API的响应结构与契约细节，具体为v3（commit `cd120ef`）定义的：

1. 成功响应（200）结构：`uid`/`pbk1`/`brand`/`mpn`/`identity_status`（对象，含`brand_status`/`mpn_status`）/`document_id`/`document_version`/`normalizer_version`；
2. 错误响应（403）结构：`error.code`/`error.message`/`error.correlation_id`；
3. `lifecycle_status`不纳入本次冻结范围（已在v3中移除，待后续有权威枚举依据时再处理）。

## 二、5项定点复核结果（冻结前核验，原文转录）

| # | 复核项 | 结果 |
|---|---|---|
| 1 | 字段完整性（Scope v2 §2首期字段全覆盖，无擅自扩展） | 通过 |
| 2 | 身份语义（D-01/D-05/D-08/D-12/D-20/D-21/D-22一致性） | 通过 |
| 3 | 文档版本（D-11多文档关系、document_id与产品身份分离、版本缺失返回null） | 通过 |
| 4 | 安全与错误响应（403最小响应体、敏感信息排除、Correlation ID与D-15一致） | 通过 |
| 5 | 明确排除项（无写操作/批量接口/完整Evidence/Tenant扩展/未批准生命周期枚举） | 通过 |

## 三、冻结后的状态变化

| 项目 | 冻结前 | 冻结后 |
|---|---|---|
| `product.read`契约状态 | `DRAFT — CONSISTENCY_CHECKED_v2 — AWAITING_FREEZE_DECISION` | **`CONTRACT_FROZEN`（仅该契约自身）** |
| `PRODUCT_READ_API_IMPLEMENTATION` | `NOT_AUTHORIZED` | `NOT_AUTHORIZED`（**不变**） |
| S2 | `NOT_ISSUED` | `NOT_ISSUED`（**不变**） |
| B-1 | `NOT_GRANTED` | `NOT_GRANTED`（**不变**） |
| `STORAGE_AUTHORIZATION` | `NOT_GRANTED` | `NOT_GRANTED`（**不变**） |
| 五道Gate（含`CONTRACT_FROZEN`总闸） | 全部`NO` | 全部`NO`（**不变**——本次冻结的是单一API契约，不等同于五道Gate中的`CONTRACT_FROZEN`总闸，该总闸仍需完整的75矩阵评审） |

## 四、冻结的含义与边界（明确声明）

**本次冻结意味着**：`product.read`契约的字段结构、身份语义、错误响应格式已经确定，后续若要修改这些结构，需要走正式的变更流程（而非随意调整）。

**本次冻结不意味着**：

1. 可以开始编写`product.read`的实现代码——`PRODUCT_READ_API_IMPLEMENTATION`仍为`NOT_AUTHORIZED`，按最短路径规划（commit `2276eab`）仍需走完最后一轮（核对编写所需的直接依赖、测试边界、授权范围及未决风险）才能申请该授权；
2. 任何部署、生产接入或凭证发放授权；
3. 五道Gate中`CONTRACT_FROZEN`总闸的通过——该总闸是对Business API整体契约（含D-07/D-08/D-09/D-10/D-23/D-31~D-34等全部相关决策）的75矩阵评审结果，`product.read`单一契约冻结只是其中一个子集的先行工作；
4. S2/B-1/`STORAGE_AUTHORIZATION`现状的任何改变。

## 五、与既有裁定及路径规划的关系

| 事项 | 关系 |
|---|---|
| `PRODUCT_READ_API_IMPLEMENTATION`最短路径规划（commit `2276eab`） | 本次冻结完成"下一轮：冻结product.read最小读取契约"这一步，按规划进入"最后一轮"（核对编写依赖、测试边界、授权范围） |
| D-01/D-05/D-08/D-11/D-12/D-20/D-21/D-22/D-28 | 契约内容的直接依据，本次冻结未改变任何一项的裁定内容 |
| D-15（审计方案） | 403响应体的`correlation_id`字段与D-15的审计追踪要求一致，本次冻结未改变D-15范围 |

## 六、治理边界（重申）

| 项目 | 状态 |
|---|---|
| S2 | `NOT_ISSUED` |
| B-1 | `NOT_GRANTED` |
| `STORAGE_AUTHORIZATION` | `NOT_GRANTED` |
| 五道Gate | 全部`NO` |
| `PRODUCT_READ_API_IMPLEMENTATION` | `NOT_AUTHORIZED` |
| `product.read`契约 | **`CONTRACT_FROZEN`**（本次新增，仅该契约自身） |
| OWNER_DECIDED | 26（D-01~D-23、D-28、D-29、D-41） |
| OPEN | 23 |

## 七、文件性质说明

本文件由执行方（AWS Quick）根据Owner在对话中给出的冻结裁定整理存档。本文件不构成新的裁定，不改变上述裁定内容；如本文件表述与Owner原始裁定存在差异，以Owner原始裁定为准。
