#!/usr/bin/env python3
"""Check repository conventions and run each skill's Python regression suite."""
import json
from pathlib import Path
import re
import subprocess
import sys
import xml.etree.ElementTree as ET

ROOT = Path(__file__).resolve().parents[1]
SKILLS = ROOT / "skills"


def ensure(condition, message):
    if not condition:
        raise ValueError(message)


def validate(skill):
    name = skill.name
    ensure(re.fullmatch(r"[a-z0-9]+(?:-[a-z0-9]+)*", name), f"Invalid skill name {name}")
    entry = skill / "SKILL.md"
    content = entry.read_text(encoding="utf-8")
    fields = content.split("---\n", 2)
    ensure(len(fields) == 3 and not fields[0], f"Missing frontmatter in {name}")
    meta = dict(line.split(":", 1) for line in fields[1].splitlines() if ":" in line)
    ensure(meta.get("name", "").strip() == name, f"Name mismatch in {entry}")
    ensure(meta.get("description", "").strip() and fields[2].strip(), f"Incomplete {entry}")
    ensure((ROOT / "docs" / name / "README.md").is_file(), f"Missing guide for {name}")
    for path in (ROOT / "README.md", ROOT / "README.es.md"):
        ensure(f"](skills/{name}/SKILL.md)" in path.read_text(encoding="utf-8"),
               f"{name} missing from {path.name}")


def check_files():
    for path in ROOT.rglob("*"):
        rel = path.relative_to(ROOT)
        if any(part.startswith(".") or part in {"node_modules", "__pycache__"}
               for part in rel.parts) or rel.parts[0] in {"reports", "captures"}:
            continue
        if not path.is_file():
            continue
        if path.suffix == ".json":
            json.loads(path.read_text(encoding="utf-8"))
        if path.suffix == ".svg":
            ET.parse(path)
        if path.suffix == ".md":
            base = SKILLS / rel.parts[1] if rel.parts[0] == "skills" else ROOT
            content = re.sub(r"```.*?```", "", path.read_text(encoding="utf-8"), flags=re.S)
            for url in re.findall(r"\]\(([^)]+)\)", content):
                if url.startswith(("https://", "http://", "#", "mailto:")):
                    continue
                target = (path.parent / url.split("#", 1)[0]).resolve()
                ensure(target.is_relative_to(base) and target.exists(), f"Bad link in {rel}: {url}")


def main():
    skills = sorted(s for s in SKILLS.iterdir() if s.is_dir() and not s.name.startswith("."))
    ensure(skills, "Empty collection")
    for folder in skills:
        validate(folder)
    check_files()
    for folder in skills:
        tests = ROOT / "tests" / folder.name
        if tests.is_dir() and any(tests.glob("test_*.py")):
            print(f"Testing {folder.name}", flush=True)
            subprocess.run([sys.executable, "-B", "-m", "unittest", "discover", "-s", str(tests)],
                           cwd=ROOT, check=True)
    print("Validated:", ", ".join(s.name for s in skills))


if __name__ == "__main__":
    main()
