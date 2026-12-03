#!/usr/bin/env python3
"""Check every SKILL.md against the Agent Skills spec (https://agentskills.io/specification).

Dependency-free. Run from anywhere: python scripts/validate_skills.py [skills_dir ...]
"""
from __future__ import annotations

import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
NAME_RE = re.compile(r"^[a-z0-9]+(-[a-z0-9]+)*$")


def frontmatter(text: str) -> dict[str, str] | None:
    if not text.startswith("---\n"):
        return None
    end = text.find("\n---", 4)
    if end == -1:
        return None
    fields: dict[str, str] = {}
    key = None
    for line in text[4:end].splitlines():
        m = re.match(r"^([A-Za-z_-]+):\s*(.*)$", line)
        if m:
            key = m.group(1)
            val = m.group(2).strip()
            fields[key] = "" if val in (">", ">-", "|", "|-") else val.strip("\"'")
        elif key and line.startswith((" ", "\t")):
            fields[key] = (fields[key] + " " + line.strip()).strip()
    return fields


def check(skill_md: Path) -> list[str]:
    errors = []
    fm = frontmatter(skill_md.read_text(encoding="utf-8"))
    if fm is None:
        return ["missing or unclosed frontmatter"]
    name = fm.get("name", "")
    desc = fm.get("description", "")
    if not name:
        errors.append("missing name")
    else:
        if len(name) > 64 or not NAME_RE.match(name):
            errors.append(f"name '{name}' must be lowercase letters, digits and single hyphens, 64 chars max")
        if name != skill_md.parent.name:
            errors.append(f"name '{name}' does not match folder '{skill_md.parent.name}'")
    if not desc:
        errors.append("missing description")
    elif len(desc) > 1024:
        errors.append(f"description is {len(desc)} chars, limit is 1024")
    if len(fm.get("compatibility", "")) > 500:
        errors.append("compatibility is over 500 chars")
    return errors


def main(argv: list[str]) -> int:
    dirs = [Path(a) for a in argv] or [ROOT / "skills"]
    files = sorted(p for d in dirs for p in d.glob("*/SKILL.md"))
    if not files:
        print("no SKILL.md files found")
        return 1
    bad = 0
    for f in files:
        for e in check(f):
            bad += 1
            print(f"{f.relative_to(ROOT)}: {e}")
    print(f"checked {len(files)} skills, {bad} problem(s)")
    return 1 if bad else 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
