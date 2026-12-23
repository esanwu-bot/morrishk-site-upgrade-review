# 独立 Reviewer 复核请求：WO_OD_Q3A_04 环境准备与 G1～G4 自检证据

- **请求编号：** `REVIEW_REQ_OD_Q3A_04_ENV_PREP_20261223`
- **请求日期：** 2026-12-23
- **工单：** `WO_OD_Q3A_04_ADMIN_API_HARDENING_20261223`
- **环境：** `ENV-Q3A-04-ISOLATED-01`
- **请求复核类型：** 实施证据复核（非工单编制复核）
- **当前状态：** `WO_OD_Q3A_04: IN_PROGRESS`；`OWNER_IMPLEMENTATION_AUTHORIZATION: AUTHORIZED`；`REVIEWER_IMPLEMENTATION_EVIDENCE_REVIEW: PENDING`
- **期望 Reviewer 结论：** `PASS` 或 `CHANGES_REQUIRED`（按证据逐项给出）

## 1. 提交文件与 SHA-256

| 文件 | SHA-256 |
|---|---|
| `WO_OD_Q3A_04_ADMIN_API_HARDENING_20261223.md` | `5744BA27773DCA73A5E47F65BBA1209E03B73D85513CD58D8FA37D0F633EAF0B` |
| `OWNER_IMPLEMENTATION_AUTHORIZATION_OD_Q3A_04_20261223.md` | `995B36FF1E59447B26697B4E167791C4C3ACBEC895AEC0F672CAF565A984089A` |
| `WO_OD_Q3A_04_ENV_PREP_AND_VERIFICATION_REPORT_20261223.md` | `0FB1D919A624FD9D0D4A8148EA759EE73EAC91E1AB02CDF3F9893D3EBE36983F` |
| `WO_OD_Q3A_04_EVIDENCE_BUNDLE_20261223.zip` | `F7939D6752F33A7343D45778CDA78E880CF9EF5643AF0CC31D83D5FF2404ACD1` |

证据包内含：报告、`evidence/`（40 个证据文件及 `SHA256SUMS.txt`）、代理源码（`src/proxy`）、脱敏后的 Hydra 配置副本。

## 2. 请求复核范围

1. Owner 实施授权记录是否准确限定环境 `ENV-Q3A-04-ISOLATED-01`、范围 `WP-01`～`WP-05`、排除项、验收边界与 `T-12` 外部依赖状态；
2. G1：监听/socket 权限、非授权本地访问拒绝、public 进程无 Admin socket 挂载、直连拒绝、运行时权限变化；
3. G2：无证书/错误 CA 拒绝、角色 RBAC 正反向、默认拒绝、路径与头绕过；
4. G3：原始响应与清洗响应字段对照、未知/嵌套/截断/超大/错误路径、清洗失败关闭、测试密钥清理；
5. G4：审计哈希链、脱敏、Owner 可见告警、存储不可用/写入失败/确认超时/完整性失败故障注入及恢复记录；
6. 实验室偏差是否影响 G1～G4 接受：`--dev`、文件级审计（非 WORM）、模拟告警、单机回环、Admin socket 位于 `/run/odq3a04`。

## 3. 执行方自检声明

- 执行方在隔离实验室自检 G1～G4 通过；该声明不是独立验收结论。
- `T-12` 未执行，保持 `NOT_RUN / EXTERNAL_DEPENDENCY`；未计入本工单完成率或验收结果。
- 测试密钥已全部清理，数据库 `hydra_jwk=0`、`hydra_client=0`。
- 未修改冻结设计 `OD_Q3A_03_ADMIN_API_AND_KEY_MANAGEMENT_DESIGN_20261223.md`、`OWNER_DECISION_OD_Q3A_03_20261223.md`、审核仓库冻结包或 PR #4。
- 生产部署、生产密钥、KMS/HSM、`Q5`/`Q8c`、`WO_OD_Q3A_05`、正式登记变更均未授权、未实施。

## 4. 请求 Reviewer 输出的检查项

建议 Reviewer 在结论中逐项列出：

- `R-ENV-AUTH`：授权边界与状态一致性；
- `R-G1`：管理面不可绕过；
- `R-G2`：身份与权限；
- `R-G3`：私钥响应保护/T-08；
- `R-G4`：审计与故障关闭；
- `R-DEV`：实验室偏差接受/不接受；
- `R-CLEAN`：测试密钥清理与无敏感正文留存；
- 最终：`PASS` / `CHANGES_REQUIRED`，及是否允许进入下一阶段或需 Owner 决策。

> 在 Reviewer 结论出具前，`REVIEWER_IMPLEMENTATION_EVIDENCE_REVIEW` 保持 `PENDING`。本请求不授予生产、KMS/HSM、Q5/Q8c、WO_OD_Q3A_05 或正式登记变更授权。