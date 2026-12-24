# Owner 决定 — WO-IQ10-IQ22-SELF-VERIFICATION-T02

- **决定日期：** 2026-12-24（Asia/Shanghai）
- **签署人：** Owner（wuxiaoxian）
- **决定：** `OWNER_ACCEPTED`
- **接受对象：** 子工单 `WO-IQ10-IQ22-SELF-VERIFICATION-T02`，基于审核仓库分支 `review/20261224-wo-iq10-iq22-self-verification-t02` 的提交 `c3b53b02ded005f439819f1620fa4c6dc9fa5e1d`
- **上级工单：** `WO-IQ10-IQ22-RQ-COLLECTION`（`OWNER_ACCEPTED`，基线 `e6fa7b9`；已复核冻结包 `2f0d348`；本决定不修改该冻结包）

## 1. 接受范围

- 在上级工单范围内，由 `wuxiaoxian` 本人分别以 `OWNER` / `OPS` / `SECURITY` 角色逐项核实 IQ-10、IQ-22 共 14 项的实际状态；
- 收集本人能够取得的原始证据，对尚未建设、无法取得或无法验证的项目如实标记；
- 执行侧仅依据 Owner 提交的材料整理证据登记表、证据目录和 SHA-256 清单，不代填、不代签、不推定确认；
- 独立 Reviewer 只读复核确认表、原始证据及 SHA-256，并披露无法直接访问的机器、平台或环境；
- 复核后由 Owner 决定是否更新 IQ-10 / IQ-22 状态，以及 Q10c 是否具备最终生效条件。

## 2. 约束条件

- 确认表须由 `wuxiaoxian` 本人签署，并记录 `SINGLE_PERSON_ROLE_COMBINATION`；不得表述为独立双人交叉确认；
- 设计决定或设计文档不得作为已部署事实；`DESIGN_ONLY` 不得填写为 `CONFIRMED`，`NOT_IMPLEMENTED` 不得填写为 `CONFIRMED`，无原始证据须标记 `EVIDENCE_MISSING`；
- 14 项在证据核验及 Owner 作出后续决定前继续全部保持 `PENDING_CONFIRMATION`（当前 `0/14`）；IQ-10、IQ-22 继续保持 `OPEN`；Q10c 不因本决定自动转为 `EFFECTIVE`；
- 本决定不授权 WP-02 真实认证源码实施，不授权 Keycloak 实例、数据库、realm、client、凭据、JWT 签名密钥、DNS、TLS、Nginx、网络路由或防火墙/白名单配置操作；
- 不修改已通过复核的 6 文件冻结包 `2f0d348`；不裁定 Q12 限流配额、JWKS 故障外部响应契约，也不扩展 IQ-11 的 JWT 签名密钥责任；
- `product.read` 继续保持 `NOT_READY`；
- 私钥、密钥、Token、密码等敏感材料不得上传至普通审核仓库，仅可提交脱敏副本或受控引用。

## 3. 启动与待办

- 本决定接受 T02 工单及单人角色组合执行安排；正式确认表仍须由 `wuxiaoxian` 本人签署并填写 `SINGLE_PERSON_ROLE_COMBINATION` 披露，不因本决定自动视为已填写；
- 原始证据的受控存放位置和可提交到审核仓库的脱敏副本范围，由 Owner 在首次提交证据前明确；
- 下一步可按 WP-A（IQ-10）与 WP-B（IQ-22）逐项开展自核实；执行侧不得代填或补写实际状态。

## 4. 验收条件

1. 14 项确认表由 `wuxiaoxian` 本人填写并签署，记录实际状态、确认依据、责任角色、证据编号或 `EVIDENCE_MISSING`；
2. 证据登记表、证据目录和 SHA-256 清单完整，敏感材料已脱敏或仅保留受控引用；
3. 独立 Reviewer 完成只读复核并出具报告及披露；
4. Owner 根据复核结果决定 IQ-10 / IQ-22 状态及 Q10c 是否具备最终生效条件。

## 5. 当前状态记录

```text
T02_WORK_ORDER = OWNER_ACCEPTED
ACCEPTED_BASELINE = c3b53b02ded005f439819f1620fa4c6dc9fa5e1d
PARENT_WORK_ORDER = OWNER_ACCEPTED (baseline e6fa7b9; frozen package 2f0d348)
SELF_VERIFICATION = NOT_STARTED
EVIDENCE_RECORDS = 0
CONFIRMED_ITEMS = 0 / 14
PENDING_CONFIRMATION = 14
OPS_SECURITY_CONFIRMED = 0
IQ-10 = OPEN
IQ-22 = OPEN
Q10c = OWNER_DECIDED (not EFFECTIVE)
WP-02 = NOT_AUTHORIZED / BLOCKED
product.read = NOT_READY
```

> 本决定仅确认 Owner 接受 T02 子工单及单人角色组合自核实与证据收集范围，不构成 WP-02 或其他实施授权。本次提交仅新增本决定记录并同步 T02 草案包的状态表述，不改变 T02 的范围与边界，也不修改 `2f0d348` 已冻结的 6 文件包。