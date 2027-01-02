# 独立审核请求 — WO-MORRISHK-DSBIT-P8-ISSUER-ROOT-CAUSE-01

| 项 | 值 |
|---|---|
| 工单 | `WO-MORRISHK-DSBIT-P8-ISSUER-ROOT-CAUSE-01`（Issuer 基线冲突只读根因核查与恢复方案） |
| 执行方 | ZCode（只读核查；Owner 2027-01-02 `OWNER_AUTHORIZED`） |
| 技术交付结果 | `PASS_WITH_DISCLOSURE`（核查完成；存在已明示的 `NOT_VERIFIED` 细节项） |
| P8 状态 | 维持 `BLOCKED / OWNER_ACCEPTANCE_PENDING`——本核查**不解除**P8 阻塞 |
| P9 | 维持 `NOT_GRANTED` |
| 本包基点 | `fa5ed95`（P8 Issuer 基线书面说明 packet tip，同一线程的后续工单） |

## 1. 审核对象

| 文件 | 内容 |
|---|---|
| `P8_ISSUER_ROOT_CAUSE_D1_REPORT.md` | D1 根因报告：冻结基线 vs 实际观测（逐字符）、Realm 实际状态（基线名 404 / `-local` 200）、配置来源与启动链路、完整时间线、根因判断与证据可信度分级、未验证项、四层区分 |
| `P8_RECOVERY_OPTIONS_D2.md` | D2 恢复方案：A1（启用 F: 原实例）/ A2（导出导入 E:）/ B（按原配置重建）/ C（Owner 改基线兜底），各含前提/影响/风险/回退/验证标准——**全部未执行** |
| `P8_ROOT_CAUSE_EVIDENCE_D3.md` | D3 证据包：公开探测原始输出、进程链、配置文件与文件时间线、审核仓 pickaxe 结果、F: 备份哈希核验、脱敏记录、未完成事项 |
| `evidence/p8_raw_*.json` | 公开端点只读响应存档（`p8_raw_info_*` 中 Realm 公钥已脱敏，仅留 SHA-256 指纹） |
| `evidence/p8_public_probes.sh` | 探测脚本（仅公开 GET，供复现） |

## 2. 根因结论（待独立核实）

本机存在两套独立的本地 Keycloak 部署：**原部署 F:（2026-12-25，Realm `dsbit-business-api` = Q10a 基线，数据与验收备份完整在盘）**与**第二部署 E:（2027-01-01，N2b 创建 Realm `dsbit-business-api-local`）**；product-read 全链沿 E: 实例继承 `-local`，P8 误把 P4 执行期环境记录当作批准基线比对，且审核仓历史 packet（`9035f75`）存在把 P1 的 B-5"按实际 Realm 核验"过度表述为"Owner 已接受偏差"的记录矛盾。

## 3. 请重点核查

1. **根因证据链闭环**：N2b 创建记录（TRAE 项目记忆 L26-27）+ `n4a_setup.py:4` `REALM` 常量 + secrets mtime（2027-01-01 08:49:08）+ 审核仓 pickaxe 最早提交 `6a1199a`（2027-01-01 11:21）；
2. **"基线 Realm 从未存在于 E:"的论证**：三端点 404 + E: 为 2027-01-01 全新部署（zip 01:40 / data 01:42）+ H2 首个业务 Realm 即 N2b `-local`；
3. **F: 备份完整性**：zip SHA-256 `5bb906cb…` 实测与记录一致、manifest 含逐文件哈希；
4. **NOT_VERIFIED 标注是否如实**（完整 Realm 清单、创建的原始 API 请求、N1/N2 工单原文）——不要求补全，只要求未夸大；
5. **D2 无"把未执行写成已验证"的内容**；
6. **证据边界**：公钥材料未落盘（仅 SHA-256 指纹）、全部 Secret 仅记名称/mtime、未使用 Admin REST/凭据、未启停服务（18:21 三服务消失系 Owner 关闭 TRAE，已记入 D3 §2）。

## 4. 状态与边界声明

- 本核查全程只读：未修改任何 Realm/Client/配置/数据/凭据，未重启或停止 Keycloak，未访问业务数据库，未执行 Admin REST/Token 请求，未执行 P9；
- 未将 `dsbit-business-api-local` 认定为合法基线；未改变任何原始证据或历史记录；
- 本包为审核提交，**不构成 Owner 验收，也不构成任何恢复/配置实施授权**；恢复实施（含 D2 任一方案）需 Owner 另行明确授权。

回执建议：`PASS` / `PASS_WITH_DISCLOSURE` / `CHANGES_REQUIRED` / `NOT_ACCEPTED`，并列出实际读取的文件与发现的不一致。
