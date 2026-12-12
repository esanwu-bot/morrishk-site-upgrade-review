# 复核请求：Q8 补测提交 818bcad（定点短复核）

## 范围
**只复核** icpdf-extractor 中 `1672491 → 818bcad` 这一个提交，即本目录下的 `git_diff_1672491_HEAD.diff`。

不在本次范围内：
- Q8 第二至第四阶段（已于 2026-12-12 17:09 复核通过）；
- 全仓测试结果。

## 背景
上轮复核时，Reviewer 提出了一条范围说明：裸 Bearer（只有认证方案名，后面没有任何字符），以及"Bearer 后跟一个 SP、之后没有凭证"，这两个原始输入没有进入 M2 的存在/不存在配对矩阵。Owner 于 17:09 决定在推送前补测，补测完成后推送。推送已在 17:26 完成，属于快进推送（`2a18577..818bcad`），未使用 force。

## 请核对
1. 改动是否只涉及 `tests/integration/test_product_read_auth_contract.py`，`src/` 是否没有任何改动；
2. 删除行是否只有形态清单编号和 docstring 的修改（"12 shapes" 改为 "14 shapes"），是否不含任何 assert；
3. 两个新增字面值是否与同文件 AC-9 表中的 `no-token` 和 `one-space` 两项逐字符一致（请以 diff 和源文件的实际字面值为准，不要依据消息通道中显示的文字）；
4. 是否没有改变已有的断言、参数、id 或测试语义，第二种形态是否没有被特殊处理；
5. 测试数量 223 → 227（M2 节点 24 → 28）与 `pytest_output.txt` 是否一致。

## 本目录文件
- `git_diff_1672491_HEAD.diff`
- `pytest_output.txt`
- `AGENT_F_PHASE5_RECEIPT.md`
- `OWNER_DECISION_Q8_PUSH_20261212.md`
- `REVIEW_REQUEST_Q8_818bcad.md`（本文件）
- `SHA256SUMS.txt`

## 边界
复核通过后，Q8 = A 归档结项。本复核不授权以下任何一项：部署、Token 验签（Q10c/d）、AS、凭证、认证存储、D-15 审计实现。
