# Reviewer 复核请求：Q8 RS 侧认证框架（icpdf-extractor 2a18577..HEAD）

请直接读取本目录中的材料，不需要另外上传附件。

## 一、范围
本轮是**短复核**，只看以下两部分：
- 第四阶段 `f62ff78`：M1' 外层 OWS 处理、M2' 补测；
- 第四阶段补充提交：只改了测试函数名。

第二、三阶段你已经复核过，相应材料放在同一目录，供需要时对照。

icpdf-extractor 的所有提交**都只在本地，没有推送**，以本目录中的 diff 为准。

## 二、本目录材料
| 文件 | 内容 |
|---|---|
| `q8_diff_2a18577_2db6ffb.diff` | 第二阶段（你已复核） |
| `q8_diff_2db6ffb_60c7551.diff` | 第三阶段（你已复核） |
| `q8_diff_60c7551_f62ff78.diff` | **第四阶段（本轮复核）** |
| `q8_diff_f62ff78_HEAD.diff` | **改名补充提交（本轮复核）** |
| `q8_diff_2a18577_HEAD.diff` | 累计 diff |
| `after_HEAD_*.py` | HEAD 时 `src/icpdf/api` 下各文件及新增测试文件的快照 |
| `q8_test_run_HEAD.txt` | HEAD 时 9 个 product_read 测试文件的 `-v` 完整输出 |
| `AGENT_F_PHASE2/3/4/4B_RECEIPT*.md` | 四份执行回执原文。第二阶段回执是上两轮缺的那份 |
| `OWNER_DECISION_P1-2_Q8_SCOPE / Q8_D1-D3 / Q8_G1-G3_20261212.md` | Owner 决定记录 |
| `P1-3_AUDIT_DESIGN_product_read_20261212.md` | P1-3 v1.2，随包归档，**不在本轮复核范围** |
| `ERRATUM_PRODUCT_READ_CONTRACT_v4_STATUS_TEXT_20261212.md` | v4 状态文字勘误，随包归档 |
| `SHA256SUMS.txt` | 校验清单 |

契约 v4 冻结正文见 review 仓库分支 `review/20261212-p1-2-auth-contract-v4`（`7d23704`）。

## 三、Owner 决定（第四阶段相关）
- **BearerTOKEN**（Bearer 与 token 之间没有分隔符）：维持返回 401 `MISSING_CREDENTIALS`（2026-12-12 15:26）。
- **M1' 测试调整**：已预先批准，范围只包括"把外层 OWS 相关参数移出 400 列表，另外新建测试"（15:31）。
- **测试函数改名**：已批准（15:49），`test_m1_non_sp_separator_or_trailing_whitespace_is_400` 改为 `test_m1_non_sp_separator_is_400`。

## 四、请复核
1. **M1'**：在调用 `_split_scheme()` 之前执行 `strip(" \t")`，只去掉两端的 SP/HTAB。请确认：
   - 字段值为「前导 SP + Bearer + SP + 令牌」「Bearer + SP + 令牌 + 尾随 SP」「Bearer + SP + 令牌 + 尾随 HTAB」这三种形态时，按正常 Bearer 处理（此处用文字描述形态，避免被消息通道的凭据脱敏误替换）；
   - `Bearer\tTOKEN`、`Bearer \tTOKEN` 仍返回 400；
   - `BearerTOKEN`、`Basic …` 仍返回 401。

   执行方的实测结果是：前导 OWS 在 httptools 和 h11 下都会被去掉；尾随 OWS 只有 h11 会去掉，httptools 会保留。所以这一步由应用层自己处理。请判断这个处理是否可以接受。
2. **M2'**：现在共 12 种 400 形态，新增了 `invalid-character`、`inner-second-token`、`comma-separated-credentials`。每种形态都分别对存在和不存在的 document_id 发请求，比较两次响应，并确认 repository 调用次数为 0。请判断这是否已经完整覆盖 AC-9 和 AC-10 中所有的 400 形态。
3. **改名提交**：请确认只改了函数名和相关的注释/docstring，没有改动断言，测试结果仍为 223 passed。
4. **第二阶段的"65 处"计数**：原文已放入本目录，请顺带核对。
5. 如果以上各项都通过，请给出结论：Q8 = A 的 RS 侧认证框架（`2a18577..HEAD`）是否可以作为 Owner 决定推送 icpdf-extractor 的依据。

## 声明
你的复核意见不构成 Owner 决策，也不产生推送、部署、Token 验签、AS、凭证、存储或审计的授权。
