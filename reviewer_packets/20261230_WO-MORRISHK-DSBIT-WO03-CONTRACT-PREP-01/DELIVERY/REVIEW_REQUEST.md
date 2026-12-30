# REVIEW REQUEST — WO-03 Contract Preparation (D-01～D-08 Landed)

| 字段 | 内容 |
|---|---|
| 请求类型 | WO-03 合同冻结准备独立复核（D-01～D-08 决策归档 + WO-02 两项澄清 + API-01～04 合同草案） |
| 关联工单 | `WO-MORRISHK-DSBIT-INTEGRATION-CONTRACT-SECURITY-01`（WO-02）后续：`WO-03` 合同冻结准备 |
| 日期 | 2026-12-30（Asia/Shanghai） |
| 当前状态 | 设计/评审材料；**WO-03 `PROPOSED_NOT_APPROVED`；API v1 合同冻结 `NOT_GRANTED`；数据库投影/迁移 `NOT_GRANTED`；OAuth/Keycloak/Scope 配置 `NOT_GRANTED`；实施编码 `NOT_GRANTED`** |
| 决策基线 | D-01～D-08 `OWNER_DECIDED`（2026-12-30）；D-09～D-16 仍 `OWNER_DECISION_REQUIRED`（按阶段处理） |
| WO-02 接受基线 | 审核分支 `review/20261230-wo-morrishk-dsbit-integration-contract-security-01`；审核提交 `522ea06f90c1decd580450058cfcbc8bd85f4bd3`；Owner `OWNER_ACCEPTED_WITH_DISCLOSURE` |
| 交付目录性质 | 独立合同准备交付/审核包；不修改已冻结 WO-02 审核包或已接受交付字节 |

## 1. 本次提交内容

1. `D01-D08_OWNER_DECISION_RECORD.md`：D-01～D-08 正式 Owner 决策记录（`OWNER_DECIDED`），含每项确认内容、约束、状态边界与未授权事项。
2. `WO02_CLARIFICATION_R01.md`：落实 Owner 审核披露要求的两项合同澄清：
   - C-01：首期 API-01/02 移除无来源 `description`，保留 Ds Bit `product_label`；Morrishk 本地 `Description` 不混合/不自动覆盖；未来如需返回 Ds Bit 描述须 `dsbit_description` 或等价带来源字段。
   - C-02：原始 QC 文件原样保留/哈希可追溯；Business API 对外 warnings 摘要仅返回批准 `code`/`warning_count`/安全处理展示信息（如 `display_message`），不返回路径/内部结构/诊断。
3. `WO03_INPUT_BASELINE_AND_API01-04_CONTRACT_DRAFT.md`：WO-03 输入基线、D-01～D-08 落地约束、投影输出/安全/一致性要求，以及 API-01～04 合同草案（未冻结）。
4. `REVIEW_REQUEST.md`（本文件）。
5. `SHA256SUMS.txt` / `SHA256SUMS_VERIFICATION.txt`（交付目录哈希与复算记录）。

## 2. 复核重点

- **决策记录准确性**：D-01～D-08 是否与 Owner 确认内容及补充约束一致；是否明确 D-03 仅确定受控只读投影原则、不指定技术实现；D-08 是否明确前台 Client 是 BFF 服务端身份、浏览器不持 Secret、避免不必要拆分；是否明确所有状态边界和 NOT_GRANTED。
- **未决状态**：D-09～D-16 是否仍标 `OWNER_DECISION_REQUIRED`；是否未把 D-01～D-08 决策误记为合同冻结或实施授权。
- **C-01 Description 澄清**：API-01/02 是否已移除 `description`；`product_label` 是否标明为 Ds Bit 规范产品标签；是否避免混用本地 Description；未来字段扩展是否留待评审。
- **C-02 QC warnings 澄清**：原始 QC 文件保留/哈希可追溯/不改写是否明确；API 摘要是否仅含 code/count/安全展示，不含路径/内部结构/诊断；`PASS_WITH_WARNINGS` 是否不得改写为 PASS。
- **WO-03 范围**：是否仅 API-01～04（产品列表/详情、产品文档、文档版本）；API-05/06 与历史 Run 列表是否留给 WO-04；首期不开放上传/解析触发/内容/Evidence/Formal 是否明确。
- **合同草案完整性**：每个 API-01～04 是否包含 Method/Path、Scope、Path/Query 参数、Request、Response Schema/示例、分页、过滤、资源不存在/无权访问/依赖不可用、数据版本/缓存、兼容性；是否不扩展 v4 `product.read` 的字段/错误/Scope 语义；是否体现 D-04/D-05/D-07 约束。
- **未决阻断**：D-13（版本替换/撤回/历史可见性）与 D-14（403/404 存在性策略与 v1 错误码）是否明确标为合同冻结前必须解决；`[D-14 PROVISIONAL]` 是否未被误当成已冻结合同。
- **变更边界**：是否未修改源码、数据库、OAuth/Keycloak/Client/Secret/Scope/ACL、投影、配置、Provider、数据、正式参数；是否未执行解析/上传/部署/生产操作。

## 3. 固定输入基线

| 对象 | 基线 |
|---|---|
| WO-02 审核包 | 分支 `review/20261230-wo-morrishk-dsbit-integration-contract-security-01`；提交 `522ea06f90c1decd580450058cfcbc8bd85f4bd3`；Owner `OWNER_ACCEPTED_WITH_DISCLOSURE` |
| D-01～D-08 Owner 决策 | `OWNER_DECIDED`（2026-12-30）；见 `D01-D08_OWNER_DECISION_RECORD.md` |
| Handoff-01 | 分支 `review/20261230-wo-morrishk-dsbit-integration-handoff-01`；提交 `2cda0c6f7b4307488c0cc4e486e29b5881f19694`；`OWNER_ACCEPTED_WITH_DISCLOSURE` |
| Ds Bit | `E:\workspace\.scratch\dsbit-admin-03-dev` @ `a97fda181a38a502976a3ec544e56c78bbaff1d2`（clean，未改动） |
| Parser Stage B-1 | `E:\workspace\icpdf-extractor-stage-b1` @ `55852f126d50971c67c42f0c2613ae585217adfd`（clean，未改动） |
| Morrishk foundation | `E:\workspace\独立站\morrishk-site-foundation-wt` @ `058d4c3111a7a7820ddec56d02197d5f1cdfab78`（既有未提交/未跟踪项保留） |
| Morrishk rev1 | `E:\workspace\.scratch\morrishk-site-wo-product-query-rev1` @ `0146cee49adb88cf6cff203b5e8629358ea079a5`（clean，未合并） |

## 4. 提交方声明与请求的审核结论

- 本次仅形成设计/决策/合同准备材料；未执行源码、数据库、OAuth/Keycloak、Scope/ACL、投影、Provider、PDF 上传/解析、Candidate/Evidence/QC/Review/Formal 数据或生产变更。
- 真实 DB/Keycloak/生产运行态未连接核验（`NOT_VERIFIED`）；D-13/D-14 未决，合同仍为草案。
- 请 Reviewer 独立复核并给出 `PASS` / `PASS_WITH_DISCLOSURE` / `FAIL` 结论；如通过，仅表示同意进入 WO-03 合同冻结/实施工单评审，不构成合同冻结、实施授权或 WO-03 启动。
- 请明确列出：需 Owner 确认的 D-13/D-14 等未决项、合同冻结前修改项、是否存在越权或误导性已实现表述。