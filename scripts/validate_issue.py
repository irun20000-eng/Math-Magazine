"""Validate PRISM magazine issue packages (JSON schema, assets, guide refs, LaTeX balance)."""

from __future__ import annotations

import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent


def check_balanced_latex(text: str, location: str, errors: list[str]) -> None:
    """Verify balanced $$ and $ delimiters inside a string."""
    display_count = text.count("$$")
    if display_count % 2 != 0:
        errors.append(f"{location}: unbalanced '$$' count ({display_count})")
        return
    stripped = text.replace("$$", "")
    # Ignore escaped \$
    stripped = stripped.replace("\\$", "")
    inline_count = stripped.count("$")
    if inline_count % 2 != 0:
        errors.append(f"{location}: unbalanced '$' count ({inline_count})")


def walk_strings(obj, prefix: str, skip_keys: set[str], errors: list[str]) -> None:
    if isinstance(obj, dict):
        for k, v in obj.items():
            if k in skip_keys:
                continue
            walk_strings(v, f"{prefix}.{k}", skip_keys, errors)
    elif isinstance(obj, list):
        for i, item in enumerate(obj):
            walk_strings(item, f"{prefix}[{i}]", skip_keys, errors)
    elif isinstance(obj, str):
        check_balanced_latex(obj, prefix, errors)


def check_asset(rel_path: str, location: str, errors: list[str]) -> None:
    if not rel_path:
        return
    p = (ROOT / rel_path).resolve()
    if not p.exists() or p.stat().st_size == 0:
        errors.append(f"{location}: missing or empty asset '{rel_path}'")


def validate_issue(issue_dir: Path) -> list[str]:
    errors: list[str] = []
    required = ["issue.json", "cover-story.json", "teacher-guide.json", "worksheet.json"]
    data: dict[str, dict] = {}
    for fname in required:
        fp = issue_dir / fname
        if not fp.exists():
            errors.append(f"Missing required file: {fp}")
            return errors
        try:
            data[fname] = json.loads(fp.read_text(encoding="utf-8"))
        except json.JSONDecodeError as exc:
            errors.append(f"Invalid JSON in {fp}: {exc}")
            return errors

    issue = data["issue.json"]
    story = data["cover-story.json"]
    guide = data["teacher-guide.json"]
    worksheet = data["worksheet.json"]

    # Asset checks
    check_asset(issue["cover"]["image"], "issue.cover.image", errors)
    for r in issue.get("radar", []):
        check_asset(r.get("figure", ""), f"issue.radar[{r.get('id')}].figure", errors)

    check_asset(story.get("heroImage", ""), "cover-story.heroImage", errors)
    for ch in story.get("chapters", []):
        for b in ch.get("blocks", []):
            if b.get("type") == "figure":
                check_asset(b.get("src", ""), f"cover-story.{ch['id']}.figure", errors)

    for fig in worksheet.get("figures", []):
        check_asset(fig.get("src", ""), "worksheet.figures", errors)

    # Guide reference integrity
    guide_ids = {s["id"] for s in guide.get("sections", [])}
    for ch in story.get("chapters", []):
        for gl in ch.get("guideLinks", []):
            if gl["refId"] not in guide_ids:
                errors.append(f"cover-story.{ch['id']}: unresolved guideRef '{gl['refId']}'")

    # Balanced LaTeX
    for fname, obj in data.items():
        walk_strings(obj, fname, {"pythonCode", "geogebraScript"}, errors)

    return errors


def main() -> int:
    errors: list[str] = []
    catalog_path = ROOT / "data" / "catalog.json"
    if not catalog_path.exists():
        print("ERROR: data/catalog.json missing")
        return 1

    catalog = json.loads(catalog_path.read_text(encoding="utf-8"))
    for iss in catalog.get("issues", []):
        if iss.get("status") != "published":
            continue
        check_asset(iss.get("coverImage", ""), f"catalog.issues[{iss['id']}].coverImage", errors)
        issue_dir = ROOT / "data" / "issues" / iss["id"]
        errors.extend(validate_issue(issue_dir))

    if errors:
        print("VALIDATION FAILED:")
        for err in errors:
            print(" -", err)
        return 1

    print("VALIDATED OK")
    return 0


if __name__ == "__main__":
    sys.exit(main())
