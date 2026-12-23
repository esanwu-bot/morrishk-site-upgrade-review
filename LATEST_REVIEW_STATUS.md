# LATEST_REVIEW_STATUS — WO_OD_Q3A_04 最新复核意见与未关闭问题

| 项目 | 内容 |
|---|---|
| 文档编号/版本 | DSH-Q3A04-PREP-02 / 0.1-draft-prep |
| 生成时间 | 2026-12-23T21:31:44+08:00（Asia/Shanghai） |
| 编制角色 | DSH Next |
| 阶段状态 | `PREPARATION_ONLY` / `DISPATCH_STATUS: NOT_DISPATCHED` / `OWNER_DECISION_STATUS: PENDING` |
| 最新整体验收记录 | `WO_OD_Q3A_04_INDEPENDENT_REVIEW_RESULT_20261223.md`（S-06，本地工作区保存），结论 **`NOT_ACCEPTED`** |
| 关键来源 | S-01、S-02、S-03、S-04、S-05、S-06、S-07、S-08、S-09、S-18；冻结候选 commit `2a249906ae9da06db70b67fe512ea5082c97b320` 的原始 Git 对象；用户授权后的ChatGPT/豆包上下文对齐记录 |

> **重要纠偏：** 本任务提示所说“最近一轮 Reviewer 复核存在 `CHANGES_REQUIRED` 事项”，回查后应精确化为：`CHANGES_REQUIRED` 是较早的实施证据复核轮次结论；目前能取得的最晚整体验收记录为 **`NOT_ACCEPTED`**（G0 PASS、G1/G2 NOT_VERIFIED、G3/G4 FAIL、G5 NOT_ACCEPTED）。本文不将旧轮次结论覆盖最新结论，不把任一历史局部 PASS 写成最终通过，也不修改原始 Reviewer 原话或既有记录。

## 1. 证据来源与证明力边界

| 证据 | 作用 | 证明力边界 |
|---|---|---|
| S-06 `WO_OD_Q3A_04_INDEPENDENT_REVIEW_RESULT_20261223.md` | 当前可得最新整体验收结论及待 Owner 决定事项的记录 | 4,948 B，SHA-256 `7dffa91646bce9922c9bcad1f6a46af025b27615cbc7980c2f45c4555a447d5a`；位于当前工作区，为复核结果记录文本，未能在已抓取 Git 分支找到；**未取得可独立验证签名的 Reviewer 原始回复独立文件**。故其详细引用只按该记录原文陈述，不扩写成原始 Reviewer 全量报告。 |
| S-04 `REVIEWER_REQUEST_WO_OD_Q3A_04_FINAL_ACCEPTANCE.md` | 最终整体验收请求、验收对象、Gate 判定规则、请求的复核范围 | 21,229 B，SHA-256 `5f39ef5f2606e8586eb32cb927aee61304a21841a732b6068a6364f2942d2f1a`；系验收请求而非 Reviewer 结论 |
| S-03 `WO_OD_Q3A_04_ENV_PREP_AND_VERIFICATION_REPORT_20261223.md` | 执行方 R1 自检报告、历史整改描述、已披露限制 | 34,095 B，SHA-256 `c99c2fb2de9d81870e7305b8a1ac7986a39cfcb32625bcb5498c7a33ad85e9a4`；执行方自检，不等于独立复核 |
| S-05 `WO_OD_Q3A_04_FINAL_CANDIDATE_HANDOFF_20261223.md` | 最终候选 commit/父提交、证据入口索引、状态快照 | 5,990 B，SHA-256 `797a339f6c7fa60ed4904e320489226d1d1a3d2dfdfed5e3e1b4b0edcbe8f1b4`；写于最终复核前，部分状态是当时快照 |
| 冻结候选 Git 对象 | 核对最终候选的报告、配置、代码、清单、哈希 | 分支 `review/20261223-od-q3a-04-final-candidate` commit `2a249906ae9da06db70b67fe512ea5082c97b320`；DSH 从 Git 只读取得，未连接实验室 |
| S-07、S-08、S-09 | 最终复核后的 Owner 决定与 WO-06 当前记录 | 三者位于当前工作区，未在已抓取 Git 分支发现镜像；用于当前状态与授权边界，不取代正式复核原文 |
| S-18 `WO_OD_Q3A_06_WP-06-01_TECHNICAL_PLAN_WORK_ORDER_20261223.md`（v3） | WO-06子工作包WP-06-01的**编制工单**、资源需求与状态字段 | 本地工作区文本，14,195 B，SHA-256 `ed4e0d197035354f3c2fa67539006ef542a351290b1564ae3400a6b75e6ba19b`；`READY_FOR_OWNER_REVIEW`、Reviewer短复核`PASS_WITH_DISCLOSURE`（仅编制工单文本）、Owner接受PENDING、资源未批、实施未授权；不等于技术方案或Q3A-04通过 |
| ChatGPT 现有 Edge 会话答复（2026-12-23） | 用户授权 DSH 就直接上下文提问后的交叉核对 | 它称直接读取了冻结候选 GitHub 文档并据此确认 `NOT_ACCEPTED`、原授权已到期、候选宜暂停；属于会话技术意见，不是 Owner 授权或新的正式独立验收报告 |
| 豆包现有会话对齐答复（2026-12-23 约21:37，UI显示） | 用户追加指示后DSH发一条仅上下文询问，非实际任务 | 其文字确认`NOT_ACCEPTED`、无新Owner执行/延期/澄清记录；并指出WP-06-01 v3状态字段，DSH读取S-18核实一致；豆包声明未检查字节/远端/实验室/未知外部决定；仅上下文参考，不是正式报告/授权；详见 `DOUBAO_CONTEXT_ALIGNMENT_NOTE.md` |

## 2. 复核轮次时间线（只按可得记录）

| 顺序 | 对象/提交 | 复核类型与结论 | 当前意义 |
|---|---|---|---|
| 1 | WO-04 工单编制首轮 | 工单内容复核 `CHANGES_REQUIRED`（R1～R3） | 历史工单内容问题；后经修订第二轮内容 `PASS`，R1～R3关闭 |
| 2 | WO-04 工单第二轮 | 工单内容复核 `PASS`（基于文本，未独立哈希核验） | 只表示内容复核通过，不是实施验收或实施授权 |
| 3 | 实施基线 `dad92fa7a53cbb8e9dadd4bbb4e035548b98b359` | 实施证据复核 `CHANGES_REQUIRED`（R-G1～R-G4） | 对应 Unix socket 独占访问、过期/吊销证书及故障测试、T-08/私钥响应证据、G4 防篡改及 Owner告警等历史问题 |
| 4 | 提交 `87dc34f8f0bb07b79b4a5832d98d93caafeb1f31` | 实施证据复核再次 `CHANGES_REQUIRED`：报告称 G1～G3 证据支持通过（未进入环境复测），G4仍待整改（F3超时请求 pre seq207 未闭合、生命周期/完整性材料不足） | 只是该轮局部证据评价；不能代替最终整体验收；G4仍未通过 |
| 5 | WO-04-R1 收尾及最终候选打包 `2a249906ae9da06db70b67fe512ea5082c97b320` | 执行方完成收尾/打包并请求最终整体验收；等待复核时 `PENDING` | 固定候选保持冻结；最终复核后状态改变 |
| 6 | **最终候选 `2a249906...` 的独立整体验收** | **`NOT_ACCEPTED`**（S-06记录；G0 PASS其余见下） | **当前最新整体验收意见**；不是 `CHANGES_REQUIRED`，也不是通过 |
| 7 | Owner remediation-preparation 决定 | `APPROVED/EFFECTIVE`；只准 WO-06 编制/证据要求/内容复核；不授权实施/测试/实验室运行等 | 原授权不得自动续期；WO-04维持未通过 |
| 8 | WO-06 内容复核及 Owner 内容接受 | 内容复核 `PASS`（基于粘贴文本，原始哈希核验未完成）；Owner 接受内容 `ACCEPTED/EFFECTIVE` | WO-06当前 `CONTENT_REVIEWED`；实施仍 `NOT_GRANTED`、环境未分配、窗口未授权 |
| 9 | WO-06子项WP-06-01的**编制工单**v3 | `READY_FOR_OWNER_REVIEW`；Reviewer对编制工单短复核`PASS_WITH_DISCLOSURE`（仅文本，原始hash未核验，不代表技术方案或Q3A-04通过）；Owner接受PENDING；资源批准NOT_GRANTED、外部开通NOT_AUTHORIZED；实施NOT_GRANTED | 只是一个允许文本编制的工单待Owner审阅；未开通任何外部资源/未启动实施，未改变原Q3A-04 NOT_ACCEPTED |

> 说明：表中“实际时间”的精确秒数并非每项都在可得文件中；DSH 不编造不存在的精度，顺序以文件内容、提交关系及本地生成时间链为准。

## 3. 最新整体验收 Gate 状态（S-06 原文）

| Gate（最终整体验收口径） | 结论 | 记录中的核心依据 |
|---|---|---|
| `G0` 授权与范围 | `PASS` | 授权环境、WP-01～WP-05、合成数据、测试密钥与操作窗口有记录；未发现生产或 WO-05 越权实施证据 |
| `G1` 版本与交付完整性 | `NOT_VERIFIED` | 唯一 commit/目录已核，71项清单路径存在且无重复；但完整71项原始字节复算未由Reviewer完成，且候选说明材料存在哈希登记错误 |
| `G2` 实现与设计符合性 | `NOT_VERIFIED` | mTLS、CRL、RBAC、默认拒绝、响应清洗有支持性证据；内部错误暴露配置及非密钥接口错误响应处理仍需核实 |
| `G3` WP-01～WP-05 测试证据 | `FAIL` | WP-01～WP-03 有较完整证据；WP-04 审计存储要求未满足；敏感请求审计闭合路径未覆盖 |
| `G4` 审计链与生命周期 | `FAIL` | 未满足运维权限隔离/WORM要求；最终运行态 `audit.jsonl` 缺失；源码存在确定审计生命周期缺口 |
| `G5` 整体安全边界与残余风险 | `NOT_ACCEPTED` | G1/G2未完全验证、G3/G4实质问题，不能整体通过 |

**当前状态：** `WO_OD_Q3A_04: IN_PROGRESS`；`INDEPENDENT_FINAL_ACCEPTANCE: NOT_ACCEPTED`；`FINAL_RUNTIME_AUDIT_JSONL: NOT_VERIFIED`；`OWNER_CLOSURE_DECISION: NOT_ISSUED`；最终候选 `2a249906...` 冻结；`WO_OD_Q3A_05: DRAFT/NOT_GRANTED`；`PR: NOT_CREATED`（据 S-06/S-07/S-08/S-09 记录）。子项另见 `WO_OD_Q3A_06-WP-06-01-PLAN: READY_FOR_OWNER_REVIEW`、`OWNER_WORK_ORDER_ACCEPTANCE: PENDING`、`OWNER_RESOURCE_APPROVAL: NOT_GRANTED`、`EXTERNAL_RESOURCE_PROVISIONING: NOT_AUTHORIZED`、`OWNER_IMPLEMENTATION_AUTHORIZATION: NOT_GRANTED`（S-18）。

> **Gate 名称提醒：** WO-04 原工单 §5 的技术验收 G1～G4 是管理面不可绕过、身份与权限、私钥响应保护、审计与故障关闭；最终整体验收请求/S-06 使用 G0～G5 的版本完整性、设计符合性、WP测试证据、审计链等口径。两套同字母 Gate 不得混用。无论采用哪套口径，最新整体结论均未允许将 G1～G4 全部写成通过。

## 4. 历史问题逐项状态

| 问题 | 早期 Reviewer 指出的缺口 | 后续提交的支持性证据 | 最新整体状态/不能宣称 |
|---|---|---|---|
| **Unix socket 独占访问控制** | 基线 `dad92fa`：原 socket `srw-rw---- hydra-svc:hydra-admin`，public/admin共用 `hydra-svc`，public身份也可能访问；原FD检查仅按路径字符串、未以socket inode关联 | R-G1/后续报告称删除共享hydra-svc；hydra-admin uid999、hydra-public uid998分离；`proxy-svc`为`proxy-clients`唯一成员；admin socket `0660 root:proxy-clients`、父目录`0711 root:root`；直接访问拒绝记录；以inode关联FD，public匹配0、admin匹配1；运行权限漂移测试记录 | 属于已有实质整改证据、较早期缺口已部分处理；第二轮Reviewer只判证据支持G1～G3、未入环境复测。最终整体未将相关Gate写成PASS：G1 `NOT_VERIFIED`、G2 `NOT_VERIFIED`。因此不能宣称最终管理面不可绕过已独立验收 |
| **证书与认证/策略故障测试** | 早期 R-G2：缺过期/吊销客户端证书拒绝测试、缺认证/策略组件故障 fail-closed 证据 | 后续报告称增加过期/吊销客户端证书及CA签名CRL、每握手重新加载校验、CRL缺失/损坏、policy缺失/非法JSON fail-closed材料等 | 原始缺口已有部分补充证据；最终整体 G2 `NOT_VERIFIED`，不能宣布证书/故障处理整体通过。S-06所指 G2 未验证核心为内部错误响应及非密钥错误响应处理；不得用早期局部补充抹去最终保留 |
| **T-08 证据完整性/私钥响应保护** | 早期 R-G3：缺同一key原始/清洗字段级对照、流式/部分响应及清洗故障场景、核心转储/调试接口/临时文件/日志检查不足 | 后续报告称加入 `g3_raw_vs_cleaned.txt`、`g3_t08_matrix.txt`（chunked/partial/oversize/backend_error/嵌套/未知等）、`g3_runtime_hygiene.txt`、单元测试/字段扫描；失败关闭与敏感信息不入日志等 | 执行方自检矩阵不能作为独立验收PASS；最终整体 G3 为 `FAIL`。ChatGPT会话核对称 T-08 的证据充分性仍不足以支撑通过；S-06 摘录未给独立 T-08 子结论，故精确表述为：**不能登记 T-08 通过；G3整体FAIL**；更细T-08专项需原始正式Reviewer报告补证。O3-D-02仍要求T-08验收通过前清洗不得视为有效控制 |
| **G4 审计防篡改/运维权限隔离** | 早期 R-G4：文件级append+hash非WORM、未证明运维账号不可篡改、本地alerts不等于Owner通道到达、故障注入不完整 | 后续有独立audit-sink/owner-alert-svc、独立UID/文件/ack、O_APPEND+fsync+SHA-256链、权限拒绝、故障注入、恢复报告；报告披露overlayfs `chattr +a` 失败，不是内核WORM，root/宿主机管理员仍是信任根 | **仍阻断：最终 G4 `FAIL`。** 最终记录认定WP-04审计存储要求未满足（独立UID append-only不足以证明运维权限不可篡改/WORM）；不能宣称审计防篡改通过或生产不可篡改 |
| **Owner 告警证据** | 早期：实验室本地 `owner_alerts.jsonl`/接收确认被指不等同于 Owner 真实通道到达 | 后续 `owner-alert-svc` 为隔离实验室本机接收/确认端点，有投递/故障关闭证据；报告明确它不是生产邮件/分页/工单通知系统 | 本机隔离实验室告警有材料，但未证明生产或真实Owner通知通道到达；仍属必须保留的披露。最终 G4 FAIL；不得把本地ack写成生产通知或消除阻断 |
| **独立运行态审计文件** | 最终验收请求已列 `FINAL_RUNTIME_AUDIT_JSONL: NOT_VERIFIED`；不得用重建副本替代 | 后续声称 `seq218` 经 audit sink 人工补记后重建218行链连续、hash一致、`dangling_pre=[]` | **仍是 `NOT_VERIFIED`。** 最终运行态 `/var/lib/odq3a04/audit/audit.jsonl` 无法取得；仅有217行原始备份、640字节seq218及派生218行重建，重建不能补位。`seq218`为`closure_actor=root`、`closure_source=post_recovery_manual_reconciliation_via_audit_sink`的事后人工闭合，不是代理自动闭合，也不证明原运行态已通过 |
| **敏感请求审计生命周期缺口** | `src/proxy/main.go` 在已写`phase=pre`后请求体读取失败/超过1MiB可早返回413，未写`phase=result`，形成dangling pre | DSH从冻结候选源码核对：`src/proxy/main.go`第592–596行读取限额判断返回413在pre之后；`config/hydra.yaml`第24行`expose_internal_errors: true` | 最新最终复核将敏感请求生命周期列WP-04实质缺口、G3/G4 FAIL；seq218人工闭合只修历史记录不修该代码路径。须后续 WO-06 范围在新授权下修复/补证 |
| **内部错误响应暴露/非密钥错误处理** | 最终整体G2指 `oauth2.expose_internal_errors: true`，代理对非密钥端点错误响应可能透传后端正文，需明确处理及负向测试 | DSH在冻结候选 `config/hydra.yaml` 第24行确认该值为true；S-09将WP-06-04列为补救范围（关闭或等效严格配置、全Admin路径错误清洗、负向测试） | 当前 `G2 NOT_VERIFIED`；不可声称错误响应已脱敏。任何修复/测试未获授权，属 WO-06内容但未授权实施 |
| **G1 清单/哈希登记** | S-06：71项未全部独立复算；`FINAL_CANDIDATE_MANIFEST.md` 哈希文字错误 | DSH准备阶段只读复算：以冻结候选Git对象计算 `FINAL_CANDIDATE_SHA256SUMS.txt` 的71条清单：路径71个唯一，原始字节SHA-256 **71/71与正式清单相符**。同时确认说明第51行将 `audit_218_reconstructed.jsonl` 实际 SHA-256 `f2870a00...b11544a2...` 写成了 `...b11552a2...`（两个十六进制位不一致）；正式 `FINAL_CANDIDATE_SHA256SUMS.txt` 对应值为正确实际值 | DSH的71项复算只作为补充核验，不擅自改写Reviewer的 `G1 NOT_VERIFIED`；正式候选冻结不可原地改。需由Reviewer独立复算/决定是否接受新候选或勘误包 |

## 5. 冻结候选关键文件与已核事实

- 最终候选分支：`review/20261223-od-q3a-04-final-candidate`；commit：`2a249906ae9da06db70b67fe512ea5082c97b320`；与父提交 `fbd5debcc798090b6aa49e0a8dfff0a010fb403f` 关系见 S-05；打包提交未修改源码/配置/测试/运行态。
- 候选清单 `FINAL_CANDIDATE_SHA256SUMS.txt`（71项）：11,350 B，SHA-256 `e814e2f8b5457abc03050686debada503a7782d19f2c49f1f62de134c4827b66`。DSH从Git原始对象复算71项均与清单匹配。
- `FINAL_CANDIDATE_MANIFEST.md`：5,150 B，SHA-256 `7f5c1ccdd633fb7596668a56e5b3cb4a4ed7dedd8746364536dfbc4dced1da33`；第51行重建文件文字哈希错误如上。
- `audit_218_reconstructed.jsonl`：108,588 B，实际 SHA-256 `f2870a00a1261ee46cb11544a2c3810d09b22cafbd4d0efc9477318403bf1816`；它是**派生重建**，非最终运行态文件。
- `evidence/g3/g3_t08_matrix.txt`：8,766 B，SHA-256 `82071debb80fa5231de6ca4a7caf42a7c23069eda34261a3dbe555baa3d15429`；执行方测试矩阵材料，不等于Reviewer PASS。
- `evidence/g4/g4_final_state.txt`：3,749 B，SHA-256 `82f3e5941c6d828a2b775f851b1aa6cf7ad0a5d029cbcb62e7b5631f9195391d`；自检状态，不等于独立通过。
- `config/hydra.yaml`：647 B，SHA-256 `bcd6f6111dd7557a9174b69a4e16fc3cadc3d4f46f26e349508d93f574d72ae4`；第24行确为 `expose_internal_errors: true`（不复制其中其他敏感测试配置值）。

## 6. 不得改写与证据缺口

- 本文件未重写历史 Reviewer 结论。`CHANGES_REQUIRED` 仍然属于其实际轮次，但最新整体验收是 `NOT_ACCEPTED`；不得把早期 G1～G3“证据支持通过”写成最终独立通过。
- 未能取得独立、带可验证签名/完整抬头的原始 Reviewer 最新报告文件；S-06 为工作区保存的复核结果记录。DSH 已披露并在 `EVIDENCE_GAP_REGISTER.md` 列为 GAP-10，由 Owner/记录方决定是否补存正式原件。此为记录完备性问题，不改变当前更严格状态。
- 本文件未连接实验室、未运行任何实时检查命令、未改代码/配置/证据/候选；所有被测文件哈希核验均来自已提交 Git 对象或本地明文材料只读读取。详细缺口与补齐建议见 `EVIDENCE_GAP_REGISTER.md`。
