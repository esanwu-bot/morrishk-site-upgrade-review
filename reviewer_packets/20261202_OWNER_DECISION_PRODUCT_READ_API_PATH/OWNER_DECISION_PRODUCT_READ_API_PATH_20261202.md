# Owner Decision — product.read API 编写授权最短路径与新状态标识

| 字段 | 内容 |
|---|---|
| 裁定对象 | `product.read` API编写授权的推进路径；新引入状态标识`PRODUCT_READ_API_IMPLEMENTATION` |
| 裁定性质 | **路径规划+新状态标识的正式引入**；不是对该状态本身的授权（当前值为`NOT_AUTHORIZED`） |
| 裁定人 | Owner |
| 裁定时间 | 2026-12-02（对话记录） |
| 当前状态值 | `PRODUCT_READ_API_IMPLEMENTATION = NOT_AUTHORIZED` |

---

## 一、背景

身份主链遗留项（D-11~D-13）审查进行中，D-13已确认由D-17覆盖。Owner提出：如果目标只是授权启动Morrishk首期`product.read` API编写（而非部署或生产开放），不需要等待全部26项OPEN清零，预计还需2~3轮决策与核对。关键是把"API编写授权"与"API可投入测试或生产"分开处理。

## 二、新状态标识的引入

**`PRODUCT_READ_API_IMPLEMENTATION`**——表示是否授权编写`product.read` API的代码，独立于以下既有授权类别：

| 既有授权类别 | 与本标识的关系 |
|---|---|
| S2（有限实施授权） | 不同维度；S2覆盖的是身份方案验证工作，不直接等同于API编写授权 |
| B-1（执行授权） | 不同维度；B-1针对受`pipeline.py`等字节快照约束的文件 |
| `STORAGE_AUTHORIZATION` | 不同维度；本标识不授予任何数据库/生产存储权限 |
| 五道Gate | 不同维度；本标识的授予不构成任何一项Gate的通过 |

**明确声明**：`PRODUCT_READ_API_IMPLEMENTATION`被授予（变为`AUTHORIZED`）后，**仅代表可以编写`product.read`接口的代码**，不代表：

1. 可以部署该代码到任何环境（含测试/隔离环境）；
2. 可以开放给Morrishk实际调用；
3. 可以发放OAuth凭证；
4. 可以启动`evidence.read`或任何写操作的编写；
5. 构成S2/B-1/`STORAGE_AUTHORIZATION`/五道Gate的授予。

## 三、最短路径规划（2~3轮，非承诺固定轮数）

| 轮次 | 处理内容 | 目标状态 |
|---|---|---|
| 当前轮 | 收敛D-11～D-13：D-13与D-17覆盖关系（已完成，commit `226ebf0`+29_回填`a61fdf7`）；D-11文档/版本关系；D-12未知Brand | 关键产品身份规则明确 |
| 下一轮 | 核对`product.read`最小返回字段、身份状态和版本信息，与Scope v2、D-01/D-20/D-21/D-22等已决策一致 | API读取契约可冻结 |
| 最后一轮 | 核对编写所需的直接依赖、测试边界、授权范围及未决风险 | Reviewer给出启动建议，Owner作最终授权 |

**说明**：若下一轮核对发现现有决策已足以定义接口，可直接进入最后一轮，不强制走满3轮。

## 四、启动条件（六项，构成`PRODUCT_READ_API_IMPLEMENTATION`授权的前提要素）

1. **接口范围明确**：仅`product.read`，不顺带启动`evidence.read`或任何写操作；
2. **读取边界明确**：只返回已批准的身份标识（identity identifiers）、基本身份信息（basic identity info）、`identity_status`和版本信息（version info）；不暴露完整产品记录；
3. **身份语义明确**：未验证、待审核、冲突等状态不能被API伪装成已确认产品身份；
4. **版本语义明确**：文档处理ID（document_id）、产品业务身份（mpn_norm, brand_norm）、文档版本和解析版本不能混为一谈；
5. **测试边界明确**：仅隔离的非生产环境和合成数据（synthetic data），不使用真实客户数据或原始真实PDF；
6. **授权边界明确**：Owner明确授权编写；不能把编写授权解释为部署、生产接入、凭证发放或写操作授权。

## 五、与既有裁定的关系

| 事项 | 关系 |
|---|---|
| `MORRISHK_DSBIT_MIN_INTEGRATION_SCOPE_v2`（commit `e399950`） | §2已确定`product.read`/`evidence.read`为首期只读API范围，本路径是该Scope的具体实施步骤之一 |
| D-01（Brand权威来源=注册表+别名+证据） | 第3项"身份语义明确"的依据来源之一 |
| D-20（低置信度MPN=PENDING+人工审核） | 第3项依据来源之一 |
| D-21（唯一约束仅CONFIRMED+ACTIVE） | 第3项依据来源之一 |
| D-22（独立待确认队列） | 第3项依据来源之一 |
| D-11/D-12/D-13（身份主链遗留项，审查进行中） | "当前轮"的直接处理对象，与第4项"版本语义明确"直接相关 |

## 六、不变事项（效力边界重申）

本次路径规划与新状态标识的引入**不构成**：

1. `PRODUCT_READ_API_IMPLEMENTATION`本身的授权——当前值仍为`NOT_AUTHORIZED`；
2. 对D-11/D-12/D-13具体内容的裁定（D-13已单独裁定，D-11/D-12仍待处理）；
3. S2/B-1/`STORAGE_AUTHORIZATION`/五道Gate现状的改变；
4. 对26项OPEN事项（除D-11/D-12/D-13外）的任何裁定推定——它们继续按既有的"必须/简化/延期"分类和依赖状态处理，不因本路径规划而被提前处理或清零。

## 七、治理边界（重申）

| 项目 | 状态 |
|---|---|
| `PRODUCT_READ_API_IMPLEMENTATION` | `NOT_AUTHORIZED` |
| S2 | `NOT_ISSUED` |
| B-1 | `NOT_GRANTED` |
| `STORAGE_AUTHORIZATION` | `NOT_GRANTED` |
| 五道Gate | 全部`NO` |
| OWNER_DECIDED | 24 |
| OPEN | 25 |

## 八、文件性质说明

本文件由执行方（AWS Quick）根据Owner在对话中给出的裁定原文整理存档。本文件不构成新的裁定内容之外的任何扩大解释；如本文件表述与Owner原始裁定存在差异，以Owner原始裁定为准。
