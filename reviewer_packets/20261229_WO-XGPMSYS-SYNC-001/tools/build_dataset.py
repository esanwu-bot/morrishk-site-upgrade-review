"""生成 WO-XGPMSYS-SYNC-001 幂等导入数据集。

用法：python -I build_dataset.py <输出 dataset.json>
输入：inventory/agent_D.json、agent_I.json、agent_M.json（如存在）、export/before_*/function_points.json
证据文字全部取自盘点结果；本文件只做人工归并判断（范围、字段映射、状态口径），并在写出前核验提交 SHA 存在。
"""
import json
import os
import re
import subprocess
import sys

sys.stdout.reconfigure(encoding="gbk", errors="replace")
BASE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
INV = os.path.join(BASE, "inventory")
REPOS = {
    "review": r"E:\workspace\独立站\morrishk-site-upgrade-review",
    "morrishk-site": r"E:\workspace\独立站\morrishk-site",
    "icpdf-extractor": r"E:\workspace\icpdf-extractor",
}
SYNC_NOTE = "由 ZCode Handler 依据证据转录，非 Owner 本人在本系统操作"
NOT_RERUN = "本轮未复跑（NOT_RERUN）"

MODULE_LABEL = {"MORRISHK_SITE": "Morrishk 独立站", "DSBIT": "Ds Bit", "MORRISHK_DSBIT_INTEGRATION": "Morrishk-Ds Bit 对接", None: "跨模块"}


def load(name):
    p = os.path.join(INV, name)
    return json.load(open(p, encoding="utf-8")) if os.path.exists(p) else None


def agents():
    out = {}
    for tag in "DIM":
        d = load(f"agent_{tag}.json")
        if d:
            for w in d["work_orders"]:
                out[(tag, w["canonical_id"])] = w
    return out


_SHA_CACHE = {}


def sha_exists(sha):
    if sha in _SHA_CACHE:
        return _SHA_CACHE[sha]
    for repo in REPOS.values():
        r = subprocess.run(["git", "-C", repo, "cat-file", "-t", sha], capture_output=True, text=True)
        if r.returncode == 0 and r.stdout.strip() == "commit":
            _SHA_CACHE[sha] = True
            return True
    _SHA_CACHE[sha] = False
    return False


def clean_id(s):
    return re.sub(r"[（(].*$", "", s).strip()


def join_i(value):
    """agent_I 的 work_orders 字段是逐字符的列表，先拼回字符串。"""
    if isinstance(value, list):
        text = "".join(str(v) for v in value)
    else:
        text = str(value or "")
    text = text.replace("WO-MORRISHK-DSBIT-END-TO-END-INTEGRATION-ASSESSMENT-01", "@@E2E@@")
    text = text.replace("WO-MORRISHK-SITE-FOUNDATION-", "@@F@@").replace("FOUNDATION-", "@@F@@")
    text = re.sub(r"WP0([2-5])", r"WP-0\1", text)
    text = text.replace("WP-A", "@@WP-A@@").replace("评估01", "@@E2E@@")
    ids = re.findall(r"(?:WO|WP)-[A-Z0-9][A-Z0-9_]*(?:-[A-Z0-9]+)*|@@F@@[0-9]+|@@E2E@@|@@WP-A@@", text)
    out = []
    for i in ids:
        i = re.sub(r"^@@F@@", "WO-MORRISHK-SITE-FOUNDATION-", i)
        i = i.replace("@@E2E@@", "WO-MORRISHK-DSBIT-END-TO-END-INTEGRATION-ASSESSMENT-01").replace("@@WP-A@@", "WO-MORRISHK-SITE-FOUNDATION-04")
        out.append(clean_id(i))
    return out


NAME_TO_KEY = {
    "WO-PRODUCT-READ-REMEDIATION-01-WP01": None,
    "WO-WP-06-01-IMPLEMENTATION-01": "WO-WP-06-01-IMPLEMENTATION-01",
    "P1-2-PRODUCT-READ-CONTRACT-V4-FREEZE": None,  # 治理决定包，不是工单
    "OD-Q3A-DESIGN-LINE": None,
}


def name_to_key(agent, name, split_remediation):
    name = clean_id(name)
    if name in NAME_TO_KEY:
        return [NAME_TO_KEY[name]] if NAME_TO_KEY[name] else []
    if name == "WO-PRODUCT-READ-REMEDIATION-01":
        return ["WO-PRODUCT-READ-REMEDIATION-01", "WP-02"] if split_remediation else ["WO-PRODUCT-READ-REMEDIATION-01"]
    if name in ("WP02-PRODUCT-READ-IMPLEMENTATION-REVIEW",):
        return ["WP-02"]
    if name in ("WO-WP-03-PRODUCT-READ-LOCAL-E2E", "WP03-PRODUCT-READ-LOCAL-E2E-INTEGRATION", "WP-03"):
        return ["WP-03"]
    if name in ("WP-04", "WP04"):
        return ["WO-WP-04-PRODUCT-READ-FUNCTIONAL-INTEGRATION"]
    if name == "WO-Q8-AUTH-FRAMEWORK":
        return ["Q8-AUTH-FRAMEWORK"]
    if name == "WO_ORY_HYDRA_NONPROD_POC_EVAL_20261223":
        return ["WO-Q3A-REASSESS-001"]
    return [name]


# ---------------------------------------------------------------- 工单归并表
# owner：写入 owner_acceptance_status 的值；status：xgPmSys 工单开发状态
WOS = [
    # ---------- Ds Bit ----------
    dict(key="WO-DSB-ADMIN-01", src=("D", "WO-DSB-ADMIN-01"), module="DSBIT", type="开发", status="已完成", owner="OWNER_ACCEPTED", end="2026-12-26",
         commit="cc9fd935dc39176fe3c79d484f9eb78bbcd84251", branch="review/20261226-dsbit-admin-planning-01", executor="Doubao（按会话链推断）",
         kind="规划（D01～D12 规划交付物）", drop=["D-208x"], flags=["规划工作包 WP-ADMIN-01～08 仅为计划，未执行", "规划验收不等于后台实施授权：实施授权、真实环境授权均 NOT_GRANTED"]),
    dict(key="WO-DSB-ADMIN-02", src=("D", "WO-DSB-ADMIN-02"), module="DSBIT", type="开发", status="已完成", owner="OWNER_ACCEPTED", end="2026-12-26",
         commit="a0daa31e7ecaeb54733a5c1048ba6cf1f81fc7bd", branch="review/20261226-dsbit-admin-02-readiness", executor="Doubao（按会话链推断）",
         kind="实施准备文档（R01～R07）", flags=["仅文档交付验收；WP-A 准入仍 BLOCKED"]),
    dict(key="WO-DSB-ADMIN-03", src=("D", "WO-DSB-ADMIN-03"), module="DSBIT", type="开发", status="已完成", owner="OWNER_ACCEPTED", end="2026-12-26",
         commit="2b4ae719bfc96aedb02633b51cf39a9570971331", branch="feat/dsbit-admin-local-dev-wo03", executor="Doubao",
         kind="开发（本地 Admin 应用）", drop=["D-406"], flags=["接受范围仅限本地可运行、合成数据、内存存储、模拟 OIDC 的版本", "分支头 89259ba 已超出接受基线 2b4ae71 四个提交（后续 PG 集成与 T2 交付）", "Reviewer 未独立运行 R2 的 80 项测试（披露）"]),
    dict(key="WO-DSB-ADMIN-PDF-INGESTION-T2-IMPLEMENTATION-01", src=("D", "WO-DSB-ADMIN-PDF-INGESTION-T2-IMPLEMENTATION-01"), module="DSBIT", type="开发", status="已完成", owner="OWNER_ACCEPTED_WITH_DISCLOSURE", end="2026-12-28",
         commit="89259ba9388998f1360ad30240694439966dfea4", branch="feat/dsbit-admin-local-dev-wo03", executor="Doubao",
         kind="开发（T2 实施 R1）", flags=["证据未归档：审核包与 Owner 验收决定文件均为未跟踪本地文件，未进入任何提交", "Reviewer 为 Gemini 静态审查（未重算哈希、未连库）", "V101 保持 TEST_FIXTURE_UNVERIFIED_PROVENANCE，仅限本地受限测试"]),
    dict(key="WO-DSB-ADMIN-PDF-10-DOCUMENTS-INGESTION-01", src=("D", "WO-DSB-ADMIN-PDF-10-DOCUMENTS-INGESTION-01"), module="DSBIT", type="开发", status="进行中", owner="PENDING",
         commit="5b67ffbcfa0dc32a5fa8600c769bcf2d371db086", branch="review/20261228-wo-dsb-admin-pdf-10-documents-ingestion-01-*（t1 / layer1 / acl v2–v5）", executor="Doubao",
         kind="开发（T1 只读审计、Layer1 数据库基础设施、只读 ACL）", owner_scope="Owner 接受 T1（797fc2a + R9 修订 5b67ffb）并授权先实施 Layer1；整体工单 PROPOSED_NOT_APPROVED，T2～T6 未授权",
         flags=["整体工单仍 PROPOSED_NOT_APPROVED", "schema_migrations 账本 0 行；app/ro 角色无密码、依赖本地 trust", "Layer1 实施包与 ACL v3/v5 未见独立 Reviewer 结论"]),
    dict(key="WO-DSB-ADMIN-PARSER-RUN-AND-REVIEW-01", src=("D", "WO-DSB-ADMIN-PARSER-RUN-AND-REVIEW-01"), module="DSBIT", type="开发", status="待审核", owner="PENDING",
         commit="a97fda181a38a502976a3ec544e56c78bbaff1d2", branch="feat/wo-admin-parser-run-review-01", executor="Doubao",
         kind="开发（真实单 PDF 解析运行与候选人工审核）", flags=["证据未归档：审核包与 .rar 为未跟踪本地文件", "真实 Run 输入为合成 PDF（SYNTHETIC_TEST_DATA）", "Reviewer 结论与 Owner 交付验收均未找到"]),
    dict(key="WO-DSB-PDF-STAGE-B-IMPLEMENTATION-INVENTORY-01", src=("D", "WO-DSB-PDF-STAGE-B-IMPLEMENTATION-INVENTORY-01"), module="DSBIT", type="开发", status="待审核", owner="PENDING",
         commit="9884b2bde9d921915a12f5b19586b0ac72b3b176", branch="review/20261226-dsb-pdf-stage-b-implementation-inventory-01", executor="Doubao",
         kind="只读盘点（Stage B 实现盘点）", flags=["工单原文状态 PROPOSED_NOT_APPROVED；未见独立 Reviewer 结论与 Owner 验收", "盘点基线 96ec641 不含其后 Stage B-1（55852f1）交付"]),
    dict(key="WO-DSB-PDF-STAGE-B1-SINGLE-PDF-E2E-VALIDATION-01", src=("D", "WO-DSB-PDF-STAGE-B1-SINGLE-PDF-E2E-VALIDATION-01"), module="DSBIT", type="开发", status="待验收", owner="PENDING",
         commit="55852f126d50971c67c42f0c2613ae585217adfd", branch="feat/wo-stage-b1-single-pdf-e2e-20261227", executor="Doubao",
         kind="开发（Stage B-1 单 PDF 端到端验证路径）", owner_scope="争议项：清单称 Owner 已以 PASS_WITH_DISCLOSURE 接受，但验收原文未找到；仅见 T2-R1 Owner 决定将其作为已接受固定基线引用",
         flags=["Owner 验收原文未找到：交付固定包与审核包副本均在非 Git 目录", "Run QC 为 PASS_WITH_WARNINGS（8 个 partial tables、4 个 deferred/skipped groups、87 个隔离参数、0 个正式参数），不得改写为无警告通过"]),
    dict(key="WO-DSB-MORRISHK-LOCAL-STARTUP-GUIDE-01", src=("D", "WO-DSB-MORRISHK-LOCAL-STARTUP-GUIDE-01"), module="MORRISHK_DSBIT_INTEGRATION", type="开发", status="待审核", owner="NOT_SUBMITTED",
         commit="00620d2e3a1eb97d5a981b0d45c09a508c1b1798", branch="review/20261226-dsb-morrishk-local-startup-guide-01", executor="Doubao",
         kind="文档（本地启动手册 5 份 + 证据）", add=["M-401"], flags=["包内自述：独立 Reviewer 复核尚未进行、Owner 验收尚未作出", "人工测试清单按设计须 Owner 亲自执行"]),
    dict(key="WO-DSB-ADMIN-PG-STARTUP-AND-PRODUCT-MASTER-VERIFY-01", src=("D", "WO-DSB-ADMIN-PG-STARTUP-AND-PRODUCT-MASTER-VERIFY-01"), module="DSBIT", type="测试", status="待审核", owner="PENDING",
         commit="a97fda181a38a502976a3ec544e56c78bbaff1d2", branch="feat/wo-admin-parser-run-review-01", executor="Doubao（Admin Implementation Agent）",
         kind="测试（Admin PostgreSQL 启动与产品主档空态核验）", flags=["证据未归档：交付目录位于非 Git 目录（wo_admin_pg_startup_verify_20261228）", "工单原文状态仍为 PROPOSED_NOT_APPROVED，执行依据为 Owner 会话指示", "产品主档为空态（products=0），不代表产品数据导入完成"]),
    dict(key="WP-06-01", src=("D", "WP-06-01"), module="DSBIT", type="开发", status="已完成", owner="OWNER_ACCEPTED_WITH_DISCLOSURE", end="2026-12-24",
         commit="d5347d331ade79a0b28475ba07edf1b57a43b35a", branch="review/20261223-wp-06-01-audit-storage-plan", executor="Doubao",
         kind="技术方案（独立审计存储 v1.3 文档）", owner_scope="仅 WP-06-01 v1.3 文档交付接受；技术方案 NOT_APPROVED（建议 DEFER）、资源与实施授权 NOT_GRANTED",
         flags=["Owner 决定文件位于非 Git 目录", "AP-04（保留期政策）OPEN/DEFERRED、AP-05（残余风险）待 Owner 决策", "本地实施另见 WO-WP-06-01-IMPLEMENTATION-01"]),
    dict(key="WO-WP-06-01-IMPLEMENTATION-01", src=("D", "WP-06-01"), module="DSBIT", type="开发", status="进行中", owner="PENDING",
         commit="a250c59662bf7880cd1c1b2444f0967557576a7a", branch="feat/wp-06-01-independent-audit-storage-20261224", executor="Doubao",
         kind="开发（独立审计存储本地第一版实施及 FIX1/FIX2）", add=["D-308"], title="独立审计存储本地第一版实施（WP-06-01 实施线：首版→FIX1→FIX2）",
         reviewer_override="NEEDS_CHANGES｜首轮 5ab983d 两项阻塞；FIX1 24a43cb 确认两项修复并提出元数据/Manifest 一致性新缺口；FIX2 a250c59 已修复并有测试，FIX2 后独立复核结论未找到",
         flags=["正式批准仍 NOT_APPROVED；实施为本地、合成、隔离环境", "运行验证（V-06-01-*）见 WP-06-02；WORM/Object Lock 未运行验证", "a250c59 是 WP-06-02 隔离验证的被测源码基线"]),
    dict(key="WP-06-02", src=("D", "WP-06-02"), module="DSBIT", type="测试", status="已完成", owner="OWNER_ACCEPTED", end="2026-12-25",
         commit="f72828ac031e68550d13963b4a86ef087e6ca61e", branch="review/20261225-wp-06-02-full-27-execution（被测源码 a250c59）", executor="Doubao",
         kind="测试（本地隔离非生产环境验证：VG-0 准入 + 27 项用例）", add=["D-308"], owner_scope="接受执行报告及配套证据交付；不代表 CF-02 已修复、VG-2 转 PASS 或整体验证全量通过",
         flags=["Owner 决定文件位于非 Git 目录", "遗留：CF-02 FAIL / VG-2 FAIL；OVERALL_VERIFICATION: NOT_FULL_PASS", "WP-06-03～06 仅为规划"]),
    dict(key="WO-PRODUCT-READ-VERIFICATION-01", src=("I", "WO-PRODUCT-READ-VERIFICATION-01"), module="DSBIT", type="测试", status="待审核", owner="PENDING",
         commit="516f99dba84fcde37059568efcd5a8d4f1295bf2", branch="review/20261224-wo-product-read-verification-01", executor="未署名",
         kind="核实（product.read 实现独立核实）", add=["D-404"], reviewer_override="NOT_FOUND_IN_SEARCHED_SCOPE｜核实报告为执行方产出，总体判断 PARTIAL（针对基线 818bcad）",
         flags=["PARTIAL 结论已被其后 WP-02/03/04 交付部分取代"]),
    dict(key="WO-PRODUCT-READ-REMEDIATION-01", src=("I", "WO-PRODUCT-READ-REMEDIATION-01"), module="DSBIT", type="修复", status="进行中", owner="NOT_SUBMITTED",
         commit="55ee25143ea58c5e0bbf9fcc0c341e7166ce6279", branch="review/20261224-wo-product-read-remediation-01", executor="未署名",
         kind="补救工单（WP-00 基线授权核对止步、WP-01 补齐）", flags=["WP-00 按停止条件止步后，WP-02 由 Owner 另行授权执行（见 WP-02）", "Owner 决定（OWNER_DECIDED）是实施授权，不是交付验收"]),
    dict(key="WP-02", src=("I", "WP02-PRODUCT-READ-IMPLEMENTATION-REVIEW"), module="DSBIT", type="开发", status="待审核", owner="PENDING",
         commit="1bdefc67e72ce52889e7fdfc13b8022228887620", branch="feat/product-read-wp02-20261224", executor="未署名",
         kind="开发（product.read 真实可运行实现）", title="WP-02 product.read 真实可运行实现（RS256 JWT/JWKS、PostgreSQL Repository、D-15 审计）",
         flags=["修正后复审最终结论与 Owner 交付验收未找到", "仅本地隔离合成环境；应用仓库远端未推送、不在 main 祖先链", "测试库角色为测试库 owner（披露：非生产最小权限）"]),
    dict(key="WP-03", src=("D", "WO-WP-03-PRODUCT-READ-LOCAL-E2E"), module="DSBIT", type="测试", status="待审核", owner="PENDING",
         commit="27e7227ac61a5beb0c6adf73d9284690f4235766", branch="feat/product-read-wp02-20261224（后并入 wp04 分支）", executor="未署名",
         kind="测试（product.read 本地端到端集成验证）", title="WP-03 product.read 本地端到端集成验证（16 场景 + JWT/JWKS 策略 + PG 只读边界）",
         flags=["首轮 Reviewer CHANGES_REQUIRED（D-15 缺请求参数白名单元数据），修正 27e7227 后复审结论未找到", "属 Ds Bit 单系统本地验证，不是 Keycloak→Ds Bit→Morrishk 跨系统 E2E"]),
    dict(key="WO-WP-04-PRODUCT-READ-FUNCTIONAL-INTEGRATION", src=("D", "WO-WP-04-PRODUCT-READ-FUNCTIONAL-INTEGRATION"), module="DSBIT", type="测试", status="待审核", owner="PENDING",
         commit="96ec641547880910ec3989c3f797d666291e0067", branch="feat/product-read-wp04-functional-integration-20261224", executor="未署名",
         kind="测试（product.read 业务集成验证 WP04-01～05）", owner_scope="Owner 接受工单并授权在本地隔离合成环境执行；交付的独立 Reviewer 复核与 Owner 验收未找到",
         flags=["包内明示：记录不代替独立 Reviewer 复核结论", "主工作树停在该提交且有未提交测试修改与未跟踪文件", "跨表冲突场景 500 契约形态列入 D09 未决项"]),
    dict(key="Q8-AUTH-FRAMEWORK", src=("D", "WO-Q8-AUTH-FRAMEWORK"), module="DSBIT", type="开发", status="待验收", owner="PENDING",
         commit="818bcadfbf056337df2c2c598c24ac6689415c46", branch="docs/p0-2-dc-decision-20261125", executor="未署名",
         kind="开发（P1-2 Q8=A：RS 侧认证框架，按契约 v4）", title="Q8 RS 侧认证框架实现（P1-2 Q8=A：400/401/403 + WWW-Authenticate，按契约 v4）",
         owner_scope="Owner 决定补测后推送 Codeup（818bcad）；未出具交付验收结论，推送不构成部署/验签/AS/凭证授权",
         flags=["本编号来自审核包名（Q8_AUTH_FRAMEWORK），不是 WO- 形式工单号", "该阶段无 JWT 验签，真实验签在 WP-02 才实现"]),
    dict(key="WO-WP-05-EVIDENCE-READ-CONTRACT-AND-DATA-MAPPING", src=("I", "WO-WP-05-EVIDENCE-READ-CONTRACT-AND-DATA-MAPPING"), module="DSBIT", type="开发", status="待审核", owner="PENDING",
         commit="8a5928d8dbbb87979c46a885d545c5a53a06df15", branch="review/20261224-wp05-evidence-read-contract-and-data-mapping", executor="未署名",
         kind="文档（evidence.read 契约草案与数据映射）", flags=["工单状态 PROPOSED_NOT_APPROVED；evidence.read 首期排除、未实现、需单独授权"]),
    dict(key="WO-DSBIT-KEYCLOAK-LOCAL-DEPLOY-01", src=("D", "WO-DSBIT-KEYCLOAK-LOCAL-DEPLOY-01"), module="DSBIT", type="部署", status="进行中", owner="PENDING",
         commit="abae2188601660bea2aa4eb02db6931755f76ee1", branch="review/20261225-keycloak-local-deploy-01", executor="Doubao",
         kind="部署（本地 Keycloak 开发实例 127.0.0.1:8081）", flags=["首版 Reviewer CHANGES_REQUIRED（KCF-01～04）；R1 整改后 14 PASS 为实施方自测，未见独立复测与 Owner 验收", "交付目录位于非 Git 目录", "已知偏差：Token TTL 270s（Q2a 决定为 300s）、本地 Issuer 8081 与 Q10c dev Issuer 不一致", "只验证了 AS，未验证 RS 用 Keycloak JWT 验签"]),
    dict(key="WO-NEXT-FUNCTION-FLOW-01", src=("D", "WO-NEXT-FUNCTION-FLOW-01"), module="DSBIT", type="开发", status="待审核", owner="NOT_SUBMITTED",
         commit="ef0aedac6ecd36cef4184a6ebc7b2af432ec53de", branch="review/20261224-wo-next-function-flow-01", executor="Doubao",
         kind="状态核对（下一功能流程与依赖核对）", flags=["READY_TASK_COUNT: 0；本状态快照（12-24）早于其后 WP-06-02 执行"]),
    # ---------- 对接与治理 ----------
    dict(key="WO-INT-01", src=("I", "WO-INT-01"), module="MORRISHK_DSBIT_INTEGRATION", type="开发", status="已完成", owner="OWNER_ACCEPTED_WITH_DISCLOSURE", end="2026-12-28",
         commit="66af832453322776ae1002ac3cce59980a175c6a", branch="review/20261228-wo-int-01-contract-security-decision", executor="未署名",
         kind="治理（Business API 契约与安全语义决策包）", owner_scope="仅接受决策材料及披露；D-INT-01～12 全部 NOT_DECIDED；契约冻结与实施均 NOT_GRANTED",
         flags=["证据未归档：Owner 接受记录（WO-INT-01_POST_REVIEW）为未跟踪本地文件", "Reviewer 结论来自 Gemini 代审（未逐字重读原始文件、未重算哈希）", "WO-INT-02～10 仅为规划，未启动"]),
    dict(key="WO-MORRISHK-DSBIT-END-TO-END-INTEGRATION-ASSESSMENT-01", src=("I", "WO-MORRISHK-DSBIT-END-TO-END-INTEGRATION-ASSESSMENT-01"), module="MORRISHK_DSBIT_INTEGRATION", type="开发", status="已完成", owner="OWNER_ACCEPTED_WITH_DISCLOSURE", end="2026-12-28",
         commit="2fcb41cc8b2129d0243836f6333079bc12e72114", branch="review/20261228-wo-morrishk-dsbit-end-to-end-integration-assessment-01", executor="未署名",
         kind="只读盘点（端到端集成评估 9 份报告）", flags=["无正式独立 Reviewer 结论（Owner 澄清口径：接受并保留“尚无正式 PR Review 记录”披露）", "结论：未达到真实端到端目标（契约未冻结/OAuth 未接入/Morrishk 全 Mock）"]),
    dict(key="WO-MORRISHK-SITE-FOUNDATION-03", src=("I", "WO-MORRISHK-SITE-FOUNDATION-03"), module="MORRISHK_SITE", type="开发", status="已完成", owner="OWNER_ACCEPTED", end="2026-12-25",
         commit="c672dbe002a1a215cc0c7c1e12a4b75c47fc6ef2", branch="review/20261225-morrishk-site-foundation-03-prep", executor="未署名",
         kind="准备（真实 Ds Bit Provider 接入准备与联调方案 9 份文档）", add=["M-104", "M-107"], flags=["独立 Reviewer 复核未见结论；接受依据为 FOUNDATION-04 包内对 Owner 原话的登记（@2c59ddb，已入库文件）", "明确不代表真实 Provider 实施授权或 E2E 验证", "口径冲突：文档记 WP-02=NOT_AUTHORIZED，与 2026-12-24 WP-02 实施授权及已交付代码并存"]),
    dict(key="WO-MORRISHK-SITE-FOUNDATION-04", src=("I", "WO-MORRISHK-SITE-FOUNDATION-04"), module="MORRISHK_SITE", type="开发", status="已完成", owner="OWNER_ACCEPTED", end="2026-12-25",
         commit="6602de003ab739ef100e1eb20b6016478d859ab1", branch="review/20261225-morrishk-site-foundation-04-wpa", executor="未署名",
         kind="规划（WP-A：15 份 Owner 决策简报 + 21 份外部确认函）", add=["M-108"], flags=["OD-WPA-01～04 已签 4/15；EC 0/21 外发（PREPARED_NOT_SENT）", "真实实施准入 BLOCKED / NOT_READY_FOR_IMPLEMENTATION_APPROVAL", "Reviewer 结论为包内登记（原件未找到）；2c59ddb 增补 REVIEW_REQUEST 后的复核结论未见"]),
    dict(key="WO-WPA-EC-PRIORITY3-REPAIR-01", src=("I", "WO-WPA-EC-PRIORITY3-REPAIR-01"), module="MORRISHK_SITE", type="修复", status="进行中", owner="PENDING",
         commit="e796ada4342ba860ea397ab679f9d613e4f20912", branch="review/20261226-dsbit-admin-02-readiness（含该审核包）", executor="未署名",
         kind="修复（三份 EC 确认函结构修复与送批）", flags=["REPAIRED_PENDING_OWNER_APPROVAL；发送授权未获得，严禁自动外发"]),
    dict(key="WO-Q10CD-K1-PARAM-DECISION-20261223-01", src=("I", "WO-Q10CD-K1-PARAM-DECISION-20261223-01"), module="MORRISHK_DSBIT_INTEGRATION", type="开发", status="待验收", owner="PENDING",
         commit="88842022f66484440d27a08c7e13edcf07c6fc25", branch="review/20261224-p1-2-q3a-q10c-q10d-decision", executor="未署名",
         kind="决策简报（Q10c/Q10d/K1 参数）", owner_scope="Owner 已就 Q3a/Q10c/Q10d 作出决定（OWNER_DECIDED，8884202）；未见对该交付包的验收声明",
         flags=["参数决定不等于实施、部署、凭据授权或正式登记变更", "简报早版建议 JWKS 缓存 300s，Owner 决定收敛为 60s"]),
    dict(key="WO-Q3A-REASSESS-001", src=("I", "WO_ORY_HYDRA_NONPROD_POC_EVAL_20261223"), module="MORRISHK_DSBIT_INTEGRATION", type="测试", status="待审核", owner="PENDING",
         commit="ab79fba3ac7d0cf93ea8e5b8a409043155bf037a", branch="review/20261223-ory-hydra-poc-frozen", executor="本地执行 Agent（未署名）",
         kind="受控 PoC（Ory Hydra 非生产评估与 Q3A 重评估）", title="WO-Q3A-REASSESS-001 Ory Hydra 非生产受控 PoC 评估与 Q3A 授权服务器重评估",
         flags=["POC-09 销毁核验 Owner 未签收；哈希独立核验 PENDING", "Q3a 最终选择自托管 Keycloak，未选 Hydra 作为 AS"]),
    dict(key="WO-IQ10-IQ22-RQ-COLLECTION", src=("I", "WO-IQ10-IQ22-RQ-COLLECTION"), module="MORRISHK_DSBIT_INTEGRATION", type="开发", status="进行中", owner="NOT_SUBMITTED",
         commit="2f0d348fa35f1ce03170355803c2ddd3e21a10b5", branch="review/20261224-wo-iq10-iq22-rq-collection", executor="未署名",
         kind="治理（IQ-10/IQ-22 运维与安全书面确认收集）", owner_scope="Owner 已批准工单与收集流程（OWNER_ACCEPTED，指工单批准）；14 项确认 0/14，交付未提交验收",
         flags=["Owner 单人兼任三角色；14 项确认在有效证据前保持 PENDING_CONFIRMATION", "Q10c 不因此自动 EFFECTIVE；product.read 保持 NOT_READY"]),
    dict(key="WO-IQ10-IQ22-SELF-VERIFICATION-T02", src=("I", "WO-IQ10-IQ22-SELF-VERIFICATION-T02"), module="MORRISHK_DSBIT_INTEGRATION", type="开发", status="进行中", owner="NOT_SUBMITTED",
         commit="e414aeba7ef54021ba2071cac737dc235e1df253", branch="review/20261224-wo-iq10-iq22-self-verification-t02", executor="Owner 本人（OWNER/OPS/SECURITY 三角色）",
         kind="治理（IQ-10/IQ-22 自核子工单 T02）", owner_scope="Owner 已接受 T02 工单及单人角色组合执行安排；14 项 0/14 保持 PENDING_CONFIRMATION",
         flags=["须签署 SINGLE_PERSON_ROLE_COMBINATION 披露；复核独立性弱"]),
    # ---------- 跨模块（归属待 Owner 确认） ----------
    dict(key="WO_OD_Q3A_04", src=("D", "WO_OD_Q3A_04"), module=None, type="开发", status="进行中", owner="PENDING",
         commit="2a249906ae9da06db70b67fe512ea5082c97b320", branch="review/20261223-od-q3a-04-final-candidate", executor="Doubao",
         kind="开发（Admin API 安全加固：隔离环境网络隔离、mTLS 代理与 RBAC、私钥响应清洗、审计与责任控制；别名 WO-04 / WO-04-R1）",
         owner_scope="Owner 于 2026-12-23 授权实施（AUTHORIZED，仅隔离环境 ENV-Q3A-04-ISOLATED-01 与操作窗口）；整体验收未作出，独立整体验收 NOT_ACCEPTED",
         flags=["模块归属待 Owner 确认：实施代码不在本地两个应用仓库中，本轮未定位源码基线", "Owner 授权文件位于非 Git 目录", "既有授权只覆盖 2026-12-23 14:00–18:00 窗口，其后操作无新授权记录", "最终候选 2a24990 冻结后不得原地修改；补救工单 WO_OD_Q3A_06 仅内容接受、实施 NOT_GRANTED"]),
    # ---------- Morrishk 独立站 ----------
    dict(key="WO-MORRISHK-ADMIN-01", src=("M", "WO-MORRISHK-ADMIN-01"), module="MORRISHK_SITE", type="开发", status="进行中", owner="PENDING",
         commit="5631c958bcb8467c4ccdeb7e4db99d76f7f446f5", branch="feat/20261229-wo-morrishk-admin-01-stage1", executor="未署名",
         kind="开发（Stage 0 基线/差距包 + Stage 1 管理员认证 API 与独立 SPA）",
         owner_scope="Stage 0 已由 Owner 带披露接受（执行方登记 @887e4cb）；Stage 1 按 Owner 直接指令实施最小范围，Stage 1 交付未见独立验收记录",
         reviewer_override="Stage 0：PASS_WITH_DISCLOSURE（执行方登记，报告原件未找到）；Stage 1：Reviewer 提出 F-01～F-06（原件未找到），F-01～F-04 修正至今未进入任何固定提交",
         flags=["Stage 1 F-01～F-04 安全修正仍为工作区未提交内容（foundation-wt 未跟踪 stage1_hardening.php、未提交 LoginPage.tsx）", "分支 tip 88ca9ef 实为 Stage 2-B 提交，Stage 1 源码固定提交为 5631c95", "Stage 2 产品管理、角色/ACL 扩展、生产部署均 NOT_GRANTED"]),
    dict(key="WO-MORRISHK-ADMIN-02", src=("M", "WO-MORRISHK-ADMIN-02"), module="MORRISHK_SITE", type="开发", status="进行中", owner="PENDING",
         commit="ab7acbc7282c4c1a6411aa341e05b3e80fe1a116", branch="feat/20261229-wo-morrishk-admin-02-stage2c-product-write", executor="未署名",
         kind="开发（Stage 2-A 设计 R0–R3 / Stage 2-B 只读 / Stage 2-C readiness R1–R4 / Stage 2-C 写入 R5 / UI 启用）",
         owner_scope="有文件记录：Stage 2-C readiness 工单 OWNER_APPROVED（包内 §10）；Stage 2-B 接受为执行方登记；争议项：清单称 Stage 2-C R5（ab7acbc）以 OWNER_ACCEPTED_WITH_DISCLOSURE 接受，但未找到 Owner 决定文件，且该提交未送审",
         reviewer_override="NOT_FOUND_IN_SEARCHED_SCOPE｜Stage 2-A R2 = PASS_WITH_DISCLOSURE、Stage 2-C readiness 得 F-R01 等结论均为执行方登记（原件未找到）；R4-01(19d9b86)/e37fd99/ab7acbc/058d4c3 无送审包",
         flags=["ab7acbc 不在 main 祖先链，也未出现在审核仓库任何分支", "058d4c3（UI 入口启用）在 ab7acbc 之后，是否在已接受范围内无记录", "Stage 2-C 写入轮（e37fd99/ab7acbc/058d4c3）只有测试脚本存在于源码，未找到成文测试结果", "M-303/M-304 的 UI 入口现场启用验收无记录", "Stage 2-C 实际业务编码的授权依据未找到独立记录（readiness 工单批准时记为 NOT_GRANTED）"]),
    dict(key="WO-WEB-PRODUCT-QUERY-LOCAL-01", src=("M", "WO-WEB-PRODUCT-QUERY-LOCAL-01"), module="MORRISHK_SITE", type="开发", status="待验收", owner="PENDING",
         commit="0146cee49adb88cf6cff203b5e8629358ea079a5", branch="feat/wo-web-product-query-local-01-rev1", executor="未署名",
         kind="开发（本地合成产品查询闭环：Yii2 ProductQueryController + Next.js 前端 + E2E）",
         owner_scope="Owner 仅追认审核资料推送（限审核仓库分支 560eda2 一次推送），明确不等同于整个本地交付的 OWNER_ACCEPTED；源码仓库 push/merge/deploy 未授权",
         flags=["Reviewer 报告原件未找到；结论见于审核包 REVIEW_HANDOFF（@560eda2）", "数据为 Mock/合成，不构成真实联调证据", "R1-P3-01（候选品牌请求竞态）登记为 BACKLOG/NON_BLOCKING", "fd25ab5 与 0146cee 均不在 main 祖先链"]),
    dict(key="WO-MORRISHK-SITE-FOUNDATION-01", src=("M", "WO-MORRISHK-SITE-FOUNDATION-01"), module="MORRISHK_SITE", type="开发", status="已完成", owner="OWNER_ACCEPTED", end="2026-12-25",
         commit="fd25ab5811f9111c24cfd9f7309bcb171f68dbf9", branch="feat/20261225-morrishk-site-foundation-01", executor="未署名",
         kind="开发（Mock-first 双闭环：Next.js 前端 Mock + Yii2 合成 Mock Provider、发布过滤、缓存单飞、询价幂等）",
         owner_scope="工单接受 OWNER_ACCEPTED（以 R2 389d16b 为据）+ 实施授权 AUTHORIZED（LOCAL_SYNTHETIC_MOCK_IMPLEMENTATION）；fd25ab5 实施基线在 FOUNDATION-03 文档中记为 OWNER_ACCEPTED、Reviewer PASS_WITH_DISCLOSURE",
         flags=["Reviewer 报告原件未归档；结论依据为应用仓库 fd25ab5 的审计记录与 FOUNDATION-03 文档的登记", "真实 Ds Bit Provider、真实凭证、真实数据库、生产部署、合并 main、push 均 NOT_AUTHORIZED", "锁/幂等为单机文件锁语义", "WO-MORRISHK-SITE-FOUNDATION-02 在两仓库均未出现（编号跳过）"]),
    dict(key="WO-MORRISHK-SITE-PLANNING-01", src=("M", "WO-MORRISHK-SITE-PLANNING-01"), module="MORRISHK_SITE", type="开发", status="已完成", owner="OWNER_ACCEPTED", end="2026-12-25",
         commit="389d16b87c6b7f5440e76ec190ace58f8c2956dc", branch="review/20261225-morrishk-site-foundation-plan", executor="ZCode Handler",
         kind="规划（现状盘点 + WO-MORRISHK-SITE-FOUNDATION-01 工单编制 v0.1/R1/R2）",
         owner_scope="Owner 正式接受工单并签发实施授权，均以 R2 固定提交 389d16b 为依据；实施授权转入 WO-MORRISHK-SITE-FOUNDATION-01",
         flags=["Reviewer 报告原件未归档；R2 结论依据为应用仓库 fd25ab5 的审计记录状态块（执行方保存）", "v0.1（0435cd3）早期的 PASS_WITH_DISCLOSURE 与旧 Owner 基线接受已被 CHANGES_REQUIRED 取代，仅作历史", "R1（bf0cf95）：CHANGES_REQUIRED，F-01～F-04 CLOSED、F-05 PARTIALLY_CLOSED"]),
    dict(key="WP-SEC-01A", src=("M", "WP-SEC-01A"), module="MORRISHK_SITE", type="修复", status="进行中", owner="NOT_SUBMITTED",
         commit=None, branch="fix/wp-sec-01a-admin-auth-csrf（= main，尚无独立提交）", executor="未署名",
         kind="修复（旧站后台 admin auth/CSRF 安全加固）",
         flags=["仅工作树未提交修改（morrishk-site-wt-wp-sec-01a：6 个 ejadmin 控制器 +58/-8），无固定提交", "未找到授权记录、送审包、Reviewer 结论或 Owner 验收记录"]),
]
WOS_M_PATH = os.path.join(INV, "curated_M.json")

EXCLUDED = [
    dict(key="WO-INT-02 ～ WO-INT-10", title="端到端评估路线图中的 9 个提案工单", reason="全部 PROPOSED_NOT_APPROVED、未启动；按“不自动创建下一批业务开发工单”不导入"),
    dict(key="WP-ADMIN-01 ～ WP-ADMIN-08", title="WO-DSB-ADMIN-01 D11 中的规划工作包", reason="仅为计划（阶段 A～F），未执行；已作为 WO-DSB-ADMIN-01 的别名记录"),
    dict(key="WP-06-03 ～ WP-06-06", title="审计存储技术方案后续工作包", reason="仅规划，无实施授权与交付"),
    dict(key="WO_OD_Q3A_06 / Q3A-05", title="Q3A 补救工单与草案", reason="仅内容评审，实施 NOT_GRANTED，未启动"),
    dict(key="P1-2 契约 v4 冻结决定包", title="product.read 契约 v4 CONTRACT_FROZEN（7d23704）", reason="Owner 决定包，不是工单；作为 I-001、D-401 等功能点的证据引用"),
    dict(key="P1-2-IQ 签署归档（20261222）", title="IQ-10/11/21/12 责任方确认稿归档", reason="治理归档包，无工单编号；作为 I-004、I-009 的证据引用"),
    dict(key="OD-Q3A 设计线", title="OD-Q3A-03 设计评审、Q3A 选项重评估材料", reason="设计/复评材料，无独立工单编号；相关 PoC 已并入 WO-Q3A-REASSESS-001"),
    dict(key="WO-DSH-BOOTSTRAP-01", title="DSH 调度工具能力盘点与治理文档", reason="属调度工具治理，不是 Morrishk/Ds Bit 业务工单；R1 修订待第二轮独立复核"),
    dict(key="WO-WP-06-01-* / WP-06-02-* 子步骤", title="DOC-ACCEPTANCE、OWNER-APPROVAL-01、APPROVAL-READINESS、VG-0、FULL-27 等", reason="WP-06-01 / WP-06-02 的过程步骤，已作为别名记录"),
    dict(key="P0-2 / Session B / Gate 6A / S2B", title="Ds Bit 早期设计、安全合并与解析器主线", reason="设计/治理包或解析器主线提交，无工单编号"),
    dict(key="Morrishk 旧站 Round 32–44 / fix/morrishk-v1-runtime-defects", title="v1 验收期缺陷修复（95fa092、d740112、af4765f、23f9986）与 R38/R39/R43 兼容安全轮次", reason="版本评审轮次，无工单编号；修复分支均不在 main；仅在功能点备注中引用为证据"),
    dict(key="Session-C 合仓 / feat/morrishk-website-implementation", title="Next.js 与 Yii2 合仓（main 963c276）及早期 SEO 实现分支", reason="仓库集成与早期实现提交，无工单编号；已并入 main，仅在功能点备注中引用"),
    dict(key="V1.1 客户文件修订 R1–R4.2 / 客户商务包", title="客户商务文档修订与签署包", reason="客户文档轮次，非编码工单；签署/接受状态未找到"),
    dict(key="WO-MORRISHK-SITE-FOUNDATION-02", title="按编号序列应存在的工单", reason="两仓库与全分支检索均无命中（编号跳过），待 Owner 确认"),
]

# ---------------------------------------------------------------- 功能点状态口径
# 默认规则（只上调、不下调）：
#   PARTIAL → 开发中；IMPLEMENTED_UNVERIFIED → 待测试；
#   IMPLEMENTED_TESTED → 已实现（仅当主交付工单已被 Owner 接受）否则 待测试；
#   NOT_IMPLEMENTED / DESIGN_ONLY / CONTRACT_FROZEN_NO_RUNTIME → 维持基线。
STATUS_ORDER = ["未实现", "开发中", "待测试", "已实现", "已验收", "暂停"]
ACCEPTED_WOS = {w["key"] for w in WOS if w["owner"].startswith("OWNER_ACCEPTED")}
# 人工覆盖（code: 状态）及理由
STATUS_OVERRIDE = {
    "D-004": ("待测试", "解析真实调用有测试记录；交付工单 Stage B-1 的 Owner 验收原文未找到、PARSER-RUN 待复核"),
    "D-203": ("待测试", "Evidence JSON 1448/1448 可追溯有实测；仅 Stage B-1 交付，Owner 验收原文未找到"),
    "D-401": ("待测试", "本地 loopback 实现并有测试记录（323 passed），但复审结论与 Owner 验收未找到，真实服务待核验"),
    "D-403": ("待测试", "JWKS/RS256 校验已实现并有策略检查记录；WP-02/03 复审结论未找到"),
    "D-404": ("待测试", "product.read 本地实现并有 15/15 场景记录；独立 Reviewer 复核与 Owner 验收未找到"),
    "I-101": ("待测试", "Ds Bit 侧单产品读取已实现并有测试；跨系统消费端未实现"),
    "I-102": ("待测试", "v4 八字段已实现并有测试；D-INT-03 逐字段确认待决"),
    "I-104": ("开发中", "document_version 字段已随 v4 冻结并实现；版本兼容规则未定"),
    "I-004": ("未实现", "规则已冻结（R2 提案 §3），Morrishk 侧 Token 获取未实现"),
    "I-005": ("未实现", "audience 规则已冻结，DS 侧有 aud 校验；消费端未实现"),
    "I-006": ("未实现", "scope 规则已冻结，DS 侧有 insufficient_scope；消费端未实现"),
    "I-008": ("未实现", "Q10d 参数已冻结且 Ds Bit 侧校验器已实现（常量一致）；Morrishk 侧无真实 Provider"),
    "M-201": ("开发中", "询价 API 与页面仅存在于本地合成闭环（不发邮件、不落真实商机），且是否纳入合同待确认"),
    "M-006": ("待测试", "短缓存（TTL、失效、单飞互斥）已实现并有测试记录；页面性能与撤回传播 SLA 未见验证记录（OD-WPA-12 待签）"),
}
CURRENT_VERSION = {
    "M-301": "Stage 1（5631c95）",
    "M-302": "Stage 2-B（88ca9ef）",
    "M-303": "Stage 2-C R5（ab7acbc）；UI 入口 058d4c3",
    "M-304": "Stage 2-C R5（ab7acbc）；UI 入口 058d4c3",
    "M-305": "058d4c3（product.create / product.update 白名单）",
    "M-306": "R5（ab7acbc）",
}

OWNER_DECISIONS = [
    dict(title="Stage 2-C R5（ab7acbc7282c4c1a6411aa341e05b3e80fe1a116）的 Owner 接受",
         detail="清单称已以 OWNER_ACCEPTED_WITH_DISCLOSURE 接受，但未找到 Owner 决定文件，且该提交及之后的 058d4c3（UI 入口启用）都没有送审包、不在 main。请指认决定记录或确认；本系统该工单验收字段记为 PENDING。M-303/M-304 的现场启用验收如何安排也请明确。"),
    dict(title="Stage B-1（55852f1）的 Owner 验收原文",
         detail="清单称“已接受（PASS_WITH_DISCLOSURE）”，但交付包与审核包副本均在非 Git 目录，未找到决定记录；只见 T2-R1 Owner 决定把它作为已接受固定基线引用。请确认或提供出处。"),
    dict(title="未归档证据的处置",
         detail="以下 Owner 决定或审核包只存在于未跟踪文件或非 Git 目录：T2-R1 验收决定、WO-INT-01_POST_REVIEW 接受记录、PARSER-RUN 审核包、WP-06-01 与 WP-06-02 决定、Q3A-04 授权、Keycloak 本地部署交付、Stage B-1 固定包、PG 启动核验交付。本系统按其原文录入并标注“证据未归档”；是否归档进审核仓库请决定。"),
    dict(title="Reviewer 结论原件缺失",
         detail="Morrishk 线（ADMIN-01/02、WEB-PRODUCT-QUERY、FOUNDATION-01/03/04、PLANNING-01）的独立复核报告原件多未归档，现有结论来自已入库的执行方登记或审计记录；product.read 线 WP-02/03 修正后的复审结论、WP-04 的独立复核也未找到。是否要求补归档或补复核请决定。"),
    dict(title="规划工单 R2 状态更正",
         detail="ZCode 此前通报“R2 待复核、实施授权 NOT_GRANTED”为过时信息。应用仓库 fd25ab5 的审计记录显示：R2（389d16b）PASS_WITH_DISCLOSURE、F-01～F-05 全部 CLOSED，Owner 已接受工单并签发实施授权（限本地合成 Mock）。请确认以该记录为准。"),
    dict(title="Keycloak 本地实例偏差",
         detail="整改后 14 项通过为实施方自测，未见独立复测与 Owner 验收；Token 有效期 270s 与 Q2a 决定的 300s 不一致，本地 Issuer 与 Q10c dev Issuer 不一致。是否整改并复测请决定。"),
    dict(title="WP-06-02 遗留失败项",
         detail="27 项验证中 CF-02 FAIL、关口 VG-2 FAIL，Owner 接受的是执行报告交付；AP-04（保留期政策）OPEN/DEFERRED、AP-05 待决。是否立项修复请决定。"),
    dict(title="WO-DSB-ADMIN-PDF-10-DOCUMENTS-INGESTION-01 的后续",
         detail="整体工单仍 PROPOSED_NOT_APPROVED；T1 与 Layer1 已获接受/执行，T2～T6 未授权；schema_migrations 账本为 0 行、app/ro 角色无密码。是否继续请决定。"),
    dict(title="分支与接受基线不一致",
         detail="feat/dsbit-admin-local-dev-wo03 分支头 89259ba 超出 WO-DSB-ADMIN-03 接受基线 2b4ae71 四个提交；Morrishk 的 R39/R43 与 runtime-defects 修复分支、phase2 分支、FOUNDATION-01 与 product-query 分支均不在 main；Stage 1 F-01～F-04 修正仍是未提交内容。合入或重做口径请决定。"),
    dict(title="对接前置决策仍未收敛",
         detail="WO-INT-01 的 D-INT-01～12 全部 NOT_DECIDED；OD-WPA 11 项待签、EC 确认函 0/21 外发；IQ-10/IQ-22 14 项确认 0/14。真实 Ds Bit Provider 的实施准入仍为 BLOCKED。"),
    dict(title="WO_OD_Q3A_04 的模块归属",
         detail="Admin API 安全加固工单已录入为“跨模块”：实施代码不在本地两个应用仓库中，授权仅覆盖 2026-12-23 的隔离环境窗口，独立整体验收 NOT_ACCEPTED。归属与后续请确认。"),
    dict(title="WO-MORRISHK-SITE-FOUNDATION-02 编号缺失",
         detail="两仓库与全分支检索均无命中（编号跳过），请确认是有意跳过还是遗漏。"),
    dict(title="功能点状态口径",
         detail="本轮未把任何功能点标为“已验收”，状态只凭正向证据上调；D-001、D-302、M-303、M-304、M-305 的基线为“已实现”而评估为“未验证”，均未下调，差异写在备注中。是否认可这两条规则请确认。"),
]

SUGGESTIONS = [
    dict(title="Morrishk Admin Stage 2-C 收口", scope="为 e37fd99 / ab7acbc / 058d4c3 补送审包与成文测试结果 → 独立复核 → UI 入口现场启用验收 → 决定是否合并 main", precondition="Owner 先确认 R5 的接受范围"),
    dict(title="Stage 1 安全修正入固定提交", scope="把 F-01～F-04 修正（stage1_hardening.php、LoginPage.tsx）纳入固定提交并复测", precondition="Owner 指示纳入时机"),
    dict(title="product.read 线复核与验收", scope="WP-02、WP-03 修正后的复审，WP-04 的独立复核，以及 Q8、WP-02～04 的 Owner 交付验收", precondition="Owner 决定是否补做"),
    dict(title="Keycloak 本地实例整改与复测", scope="Token 有效期对齐 300s、登记 Issuer 偏差、独立复测 KC-01～14", precondition="Owner 确认偏差处理方式"),
    dict(title="证据归档", scope="把未跟踪的 Owner 决定、审核包与非 Git 交付目录归档进审核仓库，补齐 Reviewer 报告原件", precondition="Owner 确认归档位置与方式"),
    dict(title="真实 Ds Bit Provider 最小实现", scope="Morrishk 侧 Client Credentials Token 获取、HTTP Client、JWKS 校验与真实 Provider 接入", precondition="D-INT-01～12 决策、OD-WPA 签署、EC 确认、Keycloak 复测通过；需另行授权"),
    dict(title="Ds Bit Admin 10 份 PDF 摄入 T2", scope="Admin 持久化改造接入与 10 份 PDF 批次摄入", precondition="整体工单批准、Layer1 遗留项（schema_migrations 账本、角色口令）处理"),
    dict(title="候选到正式数据路径与 QC/发布管理", scope="D-306（候选→正式数据）与 D-307（QC/发布状态管理）的设计与实现", precondition="需先完成设计并获授权"),
    dict(title="WP-06-02 遗留修复", scope="CF-02 可用性达标与 VG-2 关口转 PASS", precondition="Owner 决定是否立项"),
    dict(title="product-finder（WEB-PRODUCT-QUERY）验收", scope="本地合成闭环的 Owner 验收与 R1-P3-01 竞态问题处理", precondition="Owner 作出验收决定"),
]
KEEP_NOTE = {}  # code: 不上调/不下调的说明


def rank(status):
    return STATUS_ORDER.index(status) if status in STATUS_ORDER else -1


def desired_status(code, before, assessment, linked):
    if code in STATUS_OVERRIDE:
        return STATUS_OVERRIDE[code][0]
    base = before[code]["status"]
    if base in ("暂停",):
        return base
    accepted_link = any(k in ACCEPTED_WOS for k in linked)
    if assessment.startswith("PARTIAL"):
        target = "开发中"
    elif assessment.startswith("IMPLEMENTED_UNVERIFIED"):
        target = "待测试"
    elif assessment.startswith("IMPLEMENTED_TESTED"):
        target = "已实现" if accepted_link else "待测试"
    else:
        return base
    return target if rank(target) > rank(base) else base


def main(out_path):
    A = agents()
    before_list = json.load(open(os.path.join(BASE, "export", "before_20261229", "function_points.json"), encoding="utf-8"))["items"]
    before = {f["function_code"]: f for f in before_list}
    notes = {}
    for tag in "DIM":
        d = load(f"agent_{tag}.json")
        if d:
            for code, n in d["feature_notes"].items():
                notes.setdefault(code, {})[tag] = n

    # 工单 → 功能点
    links = {w["key"]: set() for w in WOS}
    keyset = set(links)
    for code, by_tag in notes.items():
        for tag, n in by_tag.items():
            raw = n.get("work_orders")
            names = [clean_id(v) for v in raw] if isinstance(raw, list) else join_i(raw)
            for cand in (n.get("feature_candidates") or []):
                names.append(clean_id(cand["code"] if isinstance(cand, dict) else cand))
            for name in names:
                for k in name_to_key(tag, name, split_remediation=(tag == "D")):
                    if k in keyset and code in before:
                        links[k].add(code)
    # feature_candidates 属于工单表
    for w in WOS:
        a = A.get(w["src"])
        if a:
            for cand in a.get("feature_candidates") or []:
                code = cand["code"] if isinstance(cand, dict) else cand
                if code in before:
                    links[w["key"]].add(code)
        for code in w.get("add", []):
            links[w["key"]].add(code)
        for code in w.get("drop", []):
            links[w["key"]].discard(code)

    # ---- 工单记录 ----
    work_orders = []
    for w in WOS:
        a = A[w["src"]]
        rv, ow = a.get("reviewer", {}), a.get("owner", {})
        rv_text = w.get("reviewer_override") or f"{rv.get('decision')}｜{rv.get('round', '')}｜目标 {(rv.get('target_commit') or '')[:40]}｜出处 {rv.get('source', '')}"
        owner_scope = w.get("owner_scope") or ow.get("scope", "")
        ow_text = f"Owner：{w['owner']}｜{owner_scope}｜出处：{ow.get('source', '')}｜{SYNC_NOTE}"
        commits = []
        for c in (a.get("app_repo") or {}).get("commits", []):
            commits.append(f"- {c.get('date', '')} {c.get('sha', '')} {(c.get('subject') or '')[:160]}")
        branches = [f"- {b.get('name', '')} @ {b.get('head_sha', '')}" for b in (a.get("review_repo") or {}).get("branches", [])]
        packets = [f"- {p}" for p in (a.get("review_repo") or {}).get("packets", [])]
        app_branches = [f"- {b.get('name', '')} @ {b.get('head_sha', '')}" for b in (a.get("app_repo") or {}).get("branches", [])]
        flags = w.get("flags", []) + ([a["disputes_or_caveats"]] if a.get("disputes_or_caveats") else [])
        desc = "\n".join([
            f"[SYNC] WO-XGPMSYS-SYNC-001 key={w['key']}",
            f"工单性质：{w.get('kind', '')}；模块：{MODULE_LABEL[w.get('module')]}",
            f"摘要：{a.get('summary', '')}",
            f"交付状态依据：{a.get('delivery_state', '')}；授权：实施 {a.get('authorization', {}).get('implementation', '')} / 生产 {a.get('authorization', {}).get('production', '')}",
            "应用提交：" + ("\n" + "\n".join(commits) if commits else "无（非代码交付或提交未进入本地对象库）"),
            "应用分支：" + ("\n" + "\n".join(app_branches) if app_branches else "无"),
            "审核仓库分支：" + ("\n" + "\n".join(branches) if branches else "无"),
            "审核包：" + ("\n" + "\n".join(packets) if packets else "无"),
            f"执行方：{(a.get('executor') or {}).get('agent', '')}（{(a.get('executor') or {}).get('evidence', '')}）",
            f"Reviewer：{rv_text}",
            f"Owner：{ow_text}" if not ow_text.startswith("Owner：") else ow_text,
            f"争议与披露：" + "；".join(flags),
        ])
        test = a.get("test_evidence") or "无测试证据记录"
        if "NOT_RERUN" not in test:
            test += f"（{NOT_RERUN}）"
        work_orders.append({
            "key": w["key"],
            "aliases": a.get("aliases", []),
            "module": w.get("module"),
            "title": f"{w['key']} {w.get('title') or a.get('title', '')}"[:255],
            "kind": w.get("kind"),
            "type": w["type"],
            "priority": "P2",
            "executor_agent": (w.get("executor") or "UNKNOWN")[:128],
            "status": w["status"],
            "actual_end_date": w.get("end"),
            "implementation_branch": w["branch"][:255],
            "commit_sha": w["commit"],
            "test_result": test,
            "reviewer_result": rv_text[:512],
            "owner_acceptance_status": w["owner"],
            "owner_acceptance_note": ow_text[:512],
            "description": desc,
            "function_codes": sorted(links[w["key"]]),
            "evidence": {
                "commits": [dict(c, repo=(a.get("app_repo") or {}).get("repo", ""), verified=bool(sha_exists(c.get("sha", "")))) for c in (a.get("app_repo") or {}).get("commits", [])],
                "reviewer": rv, "owner": ow, "test_evidence": a.get("test_evidence"),
                "confidence": a.get("confidence"), "flags": flags, "source_agent": f"{w['src'][0]}:{w['src'][1]}",
            },
        })

    # ---- 功能点记录 ----
    linked_by_code = {}
    for k, codes in links.items():
        for c in codes:
            linked_by_code.setdefault(c, set()).add(k)
    functions = []
    for code, b in before.items():
        n = notes.get(code, {})
        primary = n.get(code[0]) or next(iter(n.values()), None)
        if not primary:
            functions.append({"code": code, "status": b["status"], "current_version": CURRENT_VERSION.get(code), "remarks": None})
            continue
        assessment = primary.get("implementation_assessment", "")
        linked = sorted(linked_by_code.get(code, []))
        new = desired_status(code, before, assessment, linked)
        notes_text = "；".join(x for x in [primary.get("baseline_claim_consistency")] if x)
        remarks = (
            f"WO-XGPMSYS-SYNC-001（2026-12-29）。实现评估：{assessment}。关联工单：{', '.join(linked) if linked else '无'}。"
            f"证据：{(primary.get('implementation_evidence') or '')[:420]}"
            f" 测试：{(primary.get('test_evidence') or '')[:200]}（{NOT_RERUN}）"
            f" 基线描述核对：{notes_text[:200]}"
        )
        if code in STATUS_OVERRIDE:
            remarks += f" 状态口径：{STATUS_OVERRIDE[code][1] if isinstance(STATUS_OVERRIDE[code], tuple) else ''}"
        if new == b["status"] and rank(new) >= rank("待测试") and assessment.startswith(("IMPLEMENTED_UNVERIFIED", "PARTIAL")):
            remarks += f" 状态维持「{b['status']}」（规则只上调、不下调）。"
        if primary.get("notes"):
            remarks += f" 备注：{primary['notes'][:300]}"
        functions.append({"code": code, "status": new, "current_version": CURRENT_VERSION.get(code), "remarks": remarks})

    ds = {
        "sync_id": "WO-XGPMSYS-SYNC-001",
        "project_id": 1,
        "modules": {"MORRISHK_SITE": 1, "DSBIT": 2, "MORRISHK_DSBIT_INTEGRATION": 3},
        "work_orders": work_orders,
        "functions": functions,
        "excluded": EXCLUDED,
        "owner_decisions": OWNER_DECISIONS,
        "suggestions": SUGGESTIONS,
    }
    json.dump(ds, open(out_path, "w", encoding="utf-8"), ensure_ascii=False, indent=1)
    chg = [(f["code"], before[f["code"]]["status"], f["status"]) for f in functions if f["status"] != before[f["code"]]["status"]]
    print(f"work_orders={len(work_orders)} functions={len(functions)} status_changes={len(chg)}")
    for c in chg:
        print("  ", c[0], c[1], "→", c[2])
    bad = [c["key"] for c in WOS if c["commit"] and not sha_exists(c["commit"])]
    print("commit_sha 不存在：", bad or "无")
    print("无固定提交的工单：", [c["key"] for c in WOS if not c["commit"]] or "无")
    unver = [(w["key"], c.get("sha", "")[:10]) for w in work_orders for c in w["evidence"]["commits"] if not c.get("verified")]
    print("证据中未核验存在的提交：", unver or "无")
    print("无关联功能点的工单：", [w["key"] for w in work_orders if not w["function_codes"]] or "无")


if __name__ == "__main__":
    main(sys.argv[1])
