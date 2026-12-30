# 独立复核请求：WO-03 Contract Clarification R03（F-03/F-04）

| 字段 | 内容 |
|---|---|
| 请求日期 | 2026-12-30（Asia/Shanghai） |
| 审核包路径 | `reviewer_packets/20261230_WO-MORRISHK-DSBIT-WO03-CONTRACT-CLARIFICATION-R03-01/` |
| 审核分支 | `review/20261230-wo-morrishk-dsbit-wo03-contract-clarification-r03-01`（基于 R02 提交 `c577478ac4a00edde30fbe6bb45e323029385a1f`；新独立审核分支，不修改旧分支） |
| 上一版审核包 | 分支 `review/20261230-wo-morrishk-dsbit-wo03-final-contract-candidate-01`；提交 `c577478ac4a00edde30fbe6bb45e323029385a1f`；`PASS_WITH_DISCLOSURE`，保留披露 F-03/F-04 |
| 决策基线 | D-01～D-08、D-02 最终格式、D-13、D-14 均 `OWNER_DECIDED`（2026-12-30）；本次不重做决策 |
| 当前状态 | R03 合同候选 `NOT_FROZEN`；API v1 合同冻结 `NOT_GRANTED`；WO-03 `PROPOSED_NOT_APPROVED`；数据库/OAuth/Keycloak/Scope/ACL/源码/生产写入/部署/业务源仓库远程 Push 均 `NOT_GRANTED` |
| 本包性质 | 仅针对 F-03、F-04 的窄范围合同澄清与验收矩阵修订；不重做 D-01～D-14，不授权实施 |
| 审核方式 | 仅只读复核本审核包及固定基线；不得修改审核包、源码、数据库、Keycloak、配置或执行部署/推送 |

## 1. 审核包结构

```text
20261230_WO-MORRISHK-DSBIT-WO03-CONTRACT-CLARIFICATION-R03-01/
├── .gitattributes                    # ** -text（保持文件字节不变）
├── REVIEW_REQUEST.md                 # 本请求（审核包根）
├── SHA256SUMS.txt                    # 根哈希：本文件 + DELIVERY/ 7 个文件（共 8 项）
├── SHA256SUMS_VERIFICATION.txt       # 根哈希独立复算记录
└── DELIVERY/
    ├── WO03_CONTRACT_CLARIFICATION_R03.md
    ├── WO03_FINAL_CONTRACT_CANDIDATE_API01-04_R03.md
    ├── WO03_CONTRACT_TEST_ACCEPTANCE_MATRIX_R03.md
    ├── CHANGE_LOG_R03.md
    ├── REVIEW_REQUEST.md             # 交付目录审核请求
    ├── SHA256SUMS.txt                # 交付目录 5 项哈希
    └── SHA256SUMS_VERIFICATION.txt   # 交付目录 5/5 复算记录
```

## 2. 固定输入基线

| 对象 | 基线 |
|---|---|
| WO-02 已接受交付 | `review/20261230-wo-morrishk-dsbit-integration-contract-security-01` @ `522ea06f90c1decd580450058cfcbc8bd85f4bd3`；`OWNER_ACCEPTED_WITH_DISCLOSURE` |
| WO-03 合同准备审核包 | `review/20261230-wo-morrishk-dsbit-wo03-contract-prep-01` @ `4b1d80a49f2b0120a50da85ac92b41d81d87df1d`；`PASS_WITH_DISCLOSURE` |
| WO-03 最终合同候选 R02 | `review/20261230-wo-morrishk-dsbit-wo03-final-contract-candidate-01` @ `c577478ac4a00edde30fbe6bb45e323029385a1f`；`PASS_WITH_DISCLOSURE`；披露 F-03/F-04 |
| Owner 决策 | D-01～D-08、D-02 格式、D-13、D-14 `OWNER_DECIDED`（2026-12-30） |
| Ds Bit Admin / API | `a97fda181a38a502976a3ec544e56c78bbaff1d2`；clean（未改动） |
| Parser Stage B-1 | `55852f126d50971c67c42f0c2613ae585217adfd`；clean（未改动） |
| Morrishk foundation | `058d4c3111a7a7820ddec56d02197d5f1cdfab78`；既有未提交/未跟踪项保留未动 |
| Morrishk rev1 | `0146cee49adb88cf6cff203b5e8629358ea0795`；clean；未合并/未改动 |

## 3. 复核范围与重点

1. **F-03：`include_history` 调用方隔离**
   - 是否明确 Admin BFF 必须使用独立、可识别的服务端 Client 身份；前台 BFF 不得复用。
   - 是否明确只依据签名验证后的 Token Client 身份 + 服务端 allowlist 判定；不得相信请求 query/body、浏览器角色、前端声明或自报调用方名称。
   - 是否明确共用同一个 Client 身份时无法区分前后台历史权限，不能以“实际调用主体相同”或“不为了形式增加 Client”为由保留当前历史授权规则；必须重新设计授权边界；无法证明独立 Admin 身份时 fail-closed。
   - 错误语义：前台/非 Admin 调用 `include_history=true` → 403(b) `FORBIDDEN` 无 challenge；Token 缺可验证 Client 身份 claim/无效 → 401 `INVALID_TOKEN`；伪造参数/角色/自报身份不提权。
   - 是否明确不授权 Keycloak/Client 配置变更。
2. **F-04：128-bit Crockford Base32 规范编码**
   - 128-bit 无符号整数、26 位固定宽度、MSB-first、130-bit 高位补 2 个零、首字符 `0`～`7`。
   - 正则 `^prd_[0-7][0-9A-HJKMNP-TV-Z]{25}$`；字符集大写 Crockford Base32（排除 I/L/O/U）。
   - 拒绝小写、别名/替代解释、省略前导零、长度非 26、首字符超出 128-bit 范围；不做归一化。
   - 边界向量：`v=0` → `prd_` + 26 个 `0`；`v=2^128-1` → `prd_7` + 25 个 `Z`。
   - API-02/03 路径校验及验收矩阵是否同步。
3. **范围与状态**
   - 是否仅修订 F-03/F-04 相关合同文本与验收矩阵；是否未改变 D-01～D-14 已有裁定、C-01/C-02、F-01/F-02、API-01～04 范围、D-03 投影原则、D-05 关联规则、v4 `product.read` 隔离。
   - 是否仍为 `NOT_FROZEN`；合同冻结/WO-03 实施/数据库/OAuth/Keycloak/Scope/源码/部署/业务源仓库 Push 状态未变。
   - 是否未修改旧 R02 提交 `c577478...`、旧 WO-03 合同准备提交 `4b1d80a...`、WO-02 提交 `522ea06f...` 或业务源仓库。

## 4. 提交方声明

- 本包仅新增于审核仓库独立分支；不修改旧提交或既有审核包字节；不纳入审核仓库主检出其他未提交/未跟踪项。
- 仅形成 F-03/F-04 窄范围合同澄清与验收矩阵；未执行源码、数据库、OAuth/Keycloak、Scope/ACL、投影、Provider、PDF/解析数据或生产变更；未连接真实 DB/Keycloak/生产环境。
- 测试矩阵仍 `NOT_EXECUTED`。
- 请 Reviewer 独立复核并给出 `PASS` / `PASS_WITH_DISCLOSURE` / `FAIL` 结论；通过仅表示 F-03/F-04 披露可关闭/进入 Owner 合同冻结审议，不构成合同冻结、WO-03 启动或任何实施授权。