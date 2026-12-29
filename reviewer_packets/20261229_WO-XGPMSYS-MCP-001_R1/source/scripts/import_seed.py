"""Import the three seed Markdown lists into project/module/function_point tables.

Default behavior is idempotent: existing function codes are skipped, missing rows inserted.
Use --refresh-source to update source-derived fields on existing rows (canonical status/source
status/acceptance criteria/section/file) without deleting work order links.
"""
import argparse
import json
import sys
from collections import Counter
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from app.database import SessionLocal
from app.models import FunctionPoint, Project, ProjectMember, ProjectModule, SysUser
from app.services import recalculate_project_progress
from scripts.seed_parser import PROJECT_SEED, parse_all


def run(seed_dir: Path, refresh_source: bool = False):
    parsed = parse_all(seed_dir)
    db = SessionLocal()
    try:
        project = db.query(Project).filter(Project.code == PROJECT_SEED["code"]).first()
        admin = db.query(SysUser).filter(SysUser.username == "admin").first()
        if not project:
            project = Project(
                code=PROJECT_SEED["code"],
                name=PROJECT_SEED["name"],
                description=PROJECT_SEED["description"],
                owner_id=admin.id if admin else None,
                status="进行中",
                progress=0,
            )
            db.add(project)
            db.flush()
        else:
            project.name = PROJECT_SEED["name"]
            project.description = PROJECT_SEED["description"]
            if not project.owner_id and admin:
                project.owner_id = admin.id

        if admin:
            existing_owner_member = (
                db.query(ProjectMember)
                .filter(ProjectMember.project_id == project.id, ProjectMember.user_id == admin.id)
                .first()
            )
            if not existing_owner_member:
                db.add(ProjectMember(project_id=project.id, user_id=admin.id, project_role="项目负责人"))
            for username, role in [("manager", "项目经理"), ("developer", "开发"), ("viewer", "观察者")]:
                member_user = db.query(SysUser).filter(SysUser.username == username).first()
                if member_user:
                    exists = (
                        db.query(ProjectMember)
                        .filter(ProjectMember.project_id == project.id, ProjectMember.user_id == member_user.id)
                        .first()
                    )
                    if not exists:
                        db.add(ProjectMember(project_id=project.id, user_id=member_user.id, project_role=role))

        module_results = []
        total_inserted = 0
        total_skipped = 0
        total_refreshed = 0
        for module_cfg in parsed["modules"]:
            module = (
                db.query(ProjectModule)
                .filter(
                    ProjectModule.project_id == project.id,
                    ProjectModule.code == module_cfg["module_code"],
                )
                .first()
            )
            if not module:
                module = ProjectModule(
                    project_id=project.id,
                    code=module_cfg["module_code"],
                    name=module_cfg["module_name"],
                    description=module_cfg["description"],
                    sort_order=module_cfg["sort_order"],
                    status="启用",
                )
                db.add(module)
                db.flush()
            else:
                module.name = module_cfg["module_name"]
                module.description = module_cfg["description"]
                module.sort_order = module_cfg["sort_order"]

            inserted = 0
            skipped = 0
            refreshed = 0
            for row in module_cfg["rows"]:
                existing = (
                    db.query(FunctionPoint)
                    .filter(
                        FunctionPoint.project_id == project.id,
                        FunctionPoint.function_code == row["function_code"],
                    )
                    .first()
                )
                source_fields = {
                    "module_id": module.id,
                    "name": row["name"],
                    "acceptance_criteria": row["acceptance_criteria"],
                    "source_status": row["source_status"],
                    "status": row["canonical_status"],
                    "source_file": row["source_file"],
                    "source_section": row["source_section"],
                    "owner_confirmed": row["owner_confirmed"],
                    "in_contract": row["in_contract"],
                    "sort_order": row["sort_order"],
                }
                if existing:
                    skipped += 1
                    if refresh_source:
                        for key, value in source_fields.items():
                            setattr(existing, key, value)
                        refreshed += 1
                    continue
                db.add(
                    FunctionPoint(
                        project_id=project.id,
                        module_id=module.id,
                        function_code=row["function_code"],
                        priority=row["priority"],
                        description=row["description"],
                        **{k: v for k, v in source_fields.items() if k != "module_id"},
                    )
                )
                inserted += 1
            total_inserted += inserted
            total_skipped += skipped
            total_refreshed += refreshed
            module_results.append(
                {
                    "module_code": module_cfg["module_code"],
                    "module_name": module_cfg["module_name"],
                    "source_file": module_cfg["filename"],
                    "source_sha256": module_cfg["sha256"],
                    "parsed_count": module_cfg["row_count"],
                    "inserted": inserted,
                    "skipped_existing": skipped,
                    "refreshed_if_existing": refreshed,
                    "canonical_status_counts": dict(Counter(r["canonical_status"] for r in module_cfg["rows"])),
                    "source_status_counts": dict(Counter(r["source_status"] for r in module_cfg["rows"])),
                    "function_codes": [r["function_code"] for r in module_cfg["rows"]],
                }
            )
        recalculate_project_progress(db, project.id)
        db.commit()

        report = {
            "project": {"id": project.id, "code": project.code, "name": project.name},
            "total_parsed": parsed["total"],
            "total_inserted": total_inserted,
            "total_skipped_existing": total_skipped,
            "total_refreshed_existing": total_refreshed,
            "modules": module_results,
            "status_mapping_note": "原始状态保存在 source_status；规范 status 为保守映射，规划/设计/待确认不标记已实现，也不自动标记已验收。",
        }
        report_path = seed_dir / "import_report.json"
        report_path.write_text(json.dumps(report, ensure_ascii=False, indent=2), encoding="utf-8")
        return report
    finally:
        db.close()


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--seed-dir", default=str(ROOT / "docs" / "seed"))
    parser.add_argument("--refresh-source", action="store_true")
    args = parser.parse_args()
    report = run(Path(args.seed_dir), refresh_source=args.refresh_source)
    print(
        f"[ok] project={report['project']['code']} parsed={report['total_parsed']} "
        f"inserted={report['total_inserted']} skipped={report['total_skipped_existing']}"
    )
    for item in report["modules"]:
        print(
            f"  - {item['module_name']}: parsed={item['parsed_count']} inserted={item['inserted']} "
            f"status={item['canonical_status_counts']}"
        )


if __name__ == "__main__":
    main()