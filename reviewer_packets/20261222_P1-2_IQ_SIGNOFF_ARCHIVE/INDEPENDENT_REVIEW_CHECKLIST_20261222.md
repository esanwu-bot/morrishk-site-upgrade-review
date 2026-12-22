# 独立 Reviewer 检查清单：P1-2 上游责任方确认稿归档（2026-12-22）

| 字段 | 内容 |
|---|---|
| 文档性质 | 独立复核检查清单（**待独立 Reviewer 复核**） |
| 状态 | `AWAITING_INDEPENDENT_REVIEW` |
| 归档包 | `reviewer_packets/20261222_P1-2_IQ_SIGNOFF_ARCHIVE/` |
| 归档分支 / 基线 | `review/20261222-p1-2-iq-signoff-archive` / `18afee9ecf5d8f924a01600e4af194abb649f65c` |
| 执行方自检日期 | 2026-12-22 |
| 独立复核人 / 日期 | ________________________ / ____________ |
| 独立复核结论 | □ 通过　□ 有条件通过　□ 不通过　备注：________________________ |

> 说明：下表“执行方自检”仅为归档执行方的完整性自检，**不能替代独立 Reviewer 复核**；“独立 Reviewer 结论”列留空，待独立 Reviewer 填写。

## 1. 必查项

| 序号 | 检查项 | 执行方自检 | 证据 / 说明 | 独立 Reviewer 结论（待填） |
|---|---|---|---|---|
| 1 | 四份确认稿的 SHA256 与提交内容一致 | 通过 | 四份文件哈希与源草稿逐字节一致；`SHA256SUMS.txt` 可复算 | □ 通过　□ 不通过 |
| 2 | 责任方确认与正式登记没有被混写 | 通过 | 本包未修改 `DECISION_REGISTER.md` / `PHASE0_OPEN_QUESTIONS_MATRIX.md` / `INTEGRATION_OPEN_QUESTIONS.md`；登记仅存在草案中 | □ 通过　□ 不通过 |
| 3 | IQ-10 的 B 没有被扩大解释成 Q10c 已冻结 | 通过 | 索引、登记草案、完成报告均写明：B 仅为 API 域名与环境拓扑方案，`dsb.<domain>/api/v1` 需核对是 API Base URL 还是 OAuth issuer 标识；`Q10c = OPEN` | □ 通过　□ 不通过 |
| 4 | IQ-11 没有混入 JWT 签名密钥轮换 | 通过 | 确认稿及登记草案均限定为 OAuth 客户端注册与 `client_secret` 轮换；明确不含 `Q10d` JWT 签名密钥轮换；`Q10d = OPEN` | □ 通过　□ 不通过 |
| 5 | IQ-21 的非生产凭证许可没有被扩大成部署或生产授权 | 通过 | 确认稿/登记草案均限定为本地/预发非生产凭证，严格隔离、禁止指向生产数据；明确生产凭证仍禁止，不构成部署或生产授权 | □ 通过　□ 不通过 |
| 6 | IQ-12 只关闭已经确认的子项（且 IQ-12 未整体 CLOSED） | 通过 | 仅确认 `Q2a=300s` / `Q2c=≤TTL（300s）` 的登记；限流配额与环境区分另行提交；明确不得整体标记 IQ-12 为 `CLOSED` | □ 通过　□ 不通过 |
| 7 | WO-IQ21 同一人兼任两个签字角色的事实被如实保留 | 通过 | 确认稿、索引、登记草案均记录 `wuxiaoxian` 兼任客户业务负责人 + 安全，并注明不得表述为两个独立人员的交叉确认 | □ 通过　□ 不通过 |
| 8 | 四份确认稿未被修改（原样归档） | 通过 | 字节数与 SHA256 核对：<br>WO-IQ10 4,719 B / `a395b15c...e15d72`<br>WO-IQ11 6,465 B / `422ffc67...7dd0c`<br>WO-IQ21 6,271 B / `830de209...65f73`<br>WO-IQ12 9,526 B / `44bfceeb...3d0c` | □ 通过　□ 不通过 |
| 9 | 既有决策文件与正式登记文件未被覆盖或改写 | 通过 | 归档包为独立目录；`git diff 18afee9 --name-status` 仅新增本包及 `.gitattributes` 一行（待 Reviewer 复核提交后 diff） | □ 通过　□ 不通过 |
| 10 | 当前授权边界未被改变 | 通过 | `Q3a = D（暂缓）`、`Q10c = OPEN`、`Q10d = OPEN`、`Q5 无认证存储授权`、`Q8c 无 JWT 验签授权` | □ 通过　□ 不通过 |

## 2. 独立 Reviewer 复核输入

- `ARCHIVE_INDEX_20261222.md`
- `WO-IQ10_DOMAIN_TOPOLOGY_SIGNOFF_DRAFT.md`
- `WO-IQ11_CLIENT_SECRET_ROTATION_SIGNOFF_DRAFT.md`
- `WO-IQ21_NONPROD_CREDENTIALS_SIGNOFF_DRAFT.md`
- `WO-IQ12_TTL_300S_REGISTER_DRAFT.md`
- `REGISTRATION_DRAFT_IQ10_IQ11_IQ21_IQ12_20261222.md`
- `IQ10_IQ11_IQ21_IQ12_REGISTRATION_COMPLETION_REPORT_20261222.md`
- `SHA256SUMS.txt`

## 3. 建议复核命令

```text
git -C <repo> show <archive_commit>:reviewer_packets/20261222_P1-2_IQ_SIGNOFF_ARCHIVE/SHA256SUMS.txt
cd <packet_dir> && sha256sum -c SHA256SUMS.txt
git -C <repo> diff --name-status 18afee9..<archive_commit>
```

## 4. 复核结论栏（待独立 Reviewer 填写）

| 项 | 内容 |
|---|---|
| 独立 Reviewer 姓名 / 角色 | ________________________ |
| 复核日期 | ________________________ |
| 是否确认哈希与提交内容一致 | □ 是　□ 否 |
| 是否确认未混写确认与正式登记 | □ 是　□ 否 |
| 是否确认六项边界均未被扩大解释 | □ 是　□ 否 |
| 复核意见 / 遗留问题 | ____________________________________________________________<br>____________________________________________________________ |
| 签字 | ________________________ |

**当前状态：独立 Reviewer 复核尚未执行，本清单保持 `AWAITING_INDEPENDENT_REVIEW`。**