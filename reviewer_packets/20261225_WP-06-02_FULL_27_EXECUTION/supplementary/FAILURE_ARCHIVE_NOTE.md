# 补充材料：Harness 修正前失败归档

本目录保留 `harness/` 修正前的失败运行记录，用于披露并追溯修正过程；这些文件不属于正式 `evidence/` 根清单，但全部由包级 `SHA256SUMS.txt` 覆盖。

| 子目录 | 内容 |
|---|---|
| `harness_failure_archive/` | 148 个文件；BR-01/02、TI-02/03/06、FC-02 的失败/修正前归档（见 `FULL_27_HARNESS_CORRECTIONS_AND_DISCLOSURES.md`） |
| `archive_pre_clean_20261225T0100Z/` | 86 个文件；BR-01～04 清理旧骨架残留文件前的旧证据目录 |

说明：

- 最终执行证据位于 `evidence/<CASE_ID>/`，状态以最终运行的 `case_result.json` 为准。
- 失败归档不计入 27 项最终断言统计，不覆盖最终结果；其存在用于满足失败证据保留要求。
- 已对两个归档目录执行哨兵/令牌前缀扫描，命中数为 0。