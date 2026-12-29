import hashlib
import os
import re
import unicodedata
from pathlib import Path

SEED_FILES = [
    {
        "module_code": "MORRISHK_SITE",
        "module_name": "Morrishk 独立站",
        "filename": "Morrishk独立站功能清单.md",
        "prefix": "M",
        "sort_order": 10,
        "description": "Morrishk 独立站前台功能清单（来源：Morrishk 独立站功能清单.md）",
    },
    {
        "module_code": "DSBIT",
        "module_name": "Ds Bit",
        "filename": "DsBit功能清单.md",
        "prefix": "D",
        "sort_order": 20,
        "description": "Ds Bit 产品数据与 PDF 解析系统功能清单（来源：DsBit功能清单.md）",
    },
    {
        "module_code": "MORRISHK_DSBIT_INTEGRATION",
        "module_name": "Morrishk-Ds Bit 对接",
        "filename": "Morrishk对接DsBit开发清单.md",
        "prefix": "I",
        "sort_order": 30,
        "description": "Morrishk 对接 Ds Bit 开发清单（来源：Morrishk对接DsBit开发清单.md）",
    },
]

PROJECT_SEED = {
    "code": "MORRISHK_DSBIT",
    "name": "Morrishk + Ds Bit 产品数据系统",
    "description": "统一管理 Morrishk 独立站、Ds Bit 产品数据与 PDF 解析系统、Morrishk-Ds Bit 对接三个模块的功能点与开发工单。",
}

ID_RE = re.compile(r"^[A-Z]-\d{3}$")
ROW_ID_RE = re.compile(r"^\s*[A-Z]-\d{3}\b")


def _display_width(ch: str) -> int:
    if unicodedata.combining(ch):
        return 0
    return 2 if unicodedata.east_asian_width(ch) in "WF" else 1


def _display_slice(line: str, start: int, end: int) -> str:
    col = 0
    out = []
    for ch in line:
        width = _display_width(ch)
        if col >= start and col < end:
            out.append(ch)
        elif col >= end:
            break
        col += width
    return "".join(out).strip()


def _join_wrapped_cells(parts: list[str]) -> str:
    text = ""
    for part in parts:
        part = part.strip()
        if not part:
            continue
        if not text:
            text = part
            continue
        if re.search(r'[A-Za-z0-9`\)\]\},.;:]$', text):
            text += ("" if re.match(r'^[，。；、）\)]', part) else " ") + part
        elif re.search(r'[\u4e00-\u9fff]$', text) and re.match(r'^[\u4e00-\u9fff，。；、）]', part):
            text += part
        elif re.search(r'[\u4e00-\u9fff]$', text):
            text += " " + part
        else:
            text += " " + part
    return re.sub(r"\s+", " ", text).strip()


def map_canonical_status(source_status: str) -> tuple[str, str]:
    """Conservative mapping from source status text to the platform status enum.

    The original source status is always preserved separately in function_point.source_status.
    Nothing is auto-marked 已验收, and planning/design-only statuses stay 未实现.
    Returns (canonical_status, mapping_reason).
    """
    text = (source_status or "").strip()
    if any(k in text for k in ["未授权", "未纳入", "首期排除", "首期未确认", "首期候选或延后", "延后", "非默认能力"]):
        return "暂停", "超出当前授权/首期范围"
    if any(k in text for k in ["待现场验收", "待现场核验", "待验收", "待真实联调"]):
        return "待测试", "已有交付/联调前待验收或待现场核验"
    if "部分" in text or any(k in text for k in ["阶段性", "持续工作"]):
        return "开发中", "阶段性/部分交付或持续工作"
    if any(k in text for k in ["已接受", "已由 Owner 接受", "已实现", "已有交付", "已有本地 Admin 交付", "已有本地环境"]):
        return "已实现", "清单明确已有交付或已接受"
    if any(
        k in text
        for k in [
            "已有 T2/R1 相关交付",
            "已有登记能力",
            "已有隔离候选机制",
            "已有 T2/R1 产物登记工作",
            "已有追溯工作",
            "已有登记工作",
            "已有本地测试基线",
            "有本地测试基线",
            "有候选及隔离记录",
            "有候选与隔离数据",
        ]
    ):
        return "待测试", "已有阶段性实现/登记能力待核验"
    return "未实现", "仅规划/设计/待确认/待核验，无明确实现证据"


def in_contract_from_section(section: str):
    if "是否纳入合同待确认" in section:
        return None
    if "后续扩展" in section or "不属于默认首期" in section:
        return False
    return True


def parse_seed_file(path: Path) -> list[dict]:
    lines = Path(path).read_text(encoding="utf-8").splitlines()
    section = ""
    rows: list[dict] = []
    i = 0
    sep_re = re.compile(r"^\s+-+(?:\s+-+)+\s*$")
    border_re = re.compile(r"^\s+-+\s*$")
    while i < len(lines):
        line = lines[i]
        m = re.match(r"^##\s+(.+?)\s*$", line)
        if m:
            section = m.group(1).strip()
            i += 1
            continue
        if sep_re.match(line):
            spans = [(mm.start(), mm.end()) for mm in re.finditer(r"-+", line)]
            i += 1
            blocks: list[list[str]] = []
            block: list[str] = []

            def flush():
                nonlocal block
                if block:
                    blocks.append(block)
                    block = []

            while (
                i < len(lines)
                and not sep_re.match(lines[i])
                and not border_re.match(lines[i])
                and not lines[i].startswith("##")
            ):
                if not lines[i].strip():
                    flush()
                else:
                    if ROW_ID_RE.match(lines[i]) and block:
                        flush()
                    block.append(lines[i])
                i += 1
            flush()
            for row_lines in blocks:
                cells = [_join_wrapped_cells([_display_slice(ln, s, e) for ln in row_lines]) for s, e in spans]
                if len(cells) < 4 or not ID_RE.match(cells[0]):
                    continue
                source_status = cells[2]
                canonical, reason = map_canonical_status(source_status)
                owner_confirmed = bool(re.search(r"\[[xX]\]", cells[4] if len(cells) > 4 else ""))
                rows.append(
                    {
                        "function_code": cells[0],
                        "name": cells[1],
                        "source_status": source_status,
                        "canonical_status": canonical,
                        "mapping_reason": reason,
                        "acceptance_criteria": cells[3],
                        "owner_confirmed": owner_confirmed,
                        "source_section": section,
                        "in_contract": in_contract_from_section(section),
                    }
                )
            continue
        i += 1
    return rows


def sha256_file(path: Path) -> str:
    return hashlib.sha256(Path(path).read_bytes()).hexdigest()


def parse_all(seed_dir: Path) -> dict:
    seed_dir = Path(seed_dir)
    modules = []
    all_codes = set()
    for item in SEED_FILES:
        path = seed_dir / item["filename"]
        if not path.exists():
            raise FileNotFoundError(f"缺少种子文件：{path}")
        rows = parse_seed_file(path)
        for idx, row in enumerate(rows, start=1):
            if row["function_code"] in all_codes:
                raise ValueError(f"重复功能编号：{row['function_code']}")
            all_codes.add(row["function_code"])
            row["sort_order"] = idx
            row["source_file"] = item["filename"]
            row["priority"] = "P2"
            row["description"] = None
        modules.append(
            {
                **item,
                "path": path,
                "sha256": sha256_file(path),
                "rows": rows,
                "row_count": len(rows),
            }
        )
    return {
        "project": PROJECT_SEED,
        "modules": modules,
        "total": sum(module["row_count"] for module in modules),
    }