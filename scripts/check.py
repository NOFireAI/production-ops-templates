#!/usr/bin/env python3
"""Local checks for production-ops-templates. Standard library only.

Checks every template against FORMAT.md:
- SKILL.md: frontmatter with name and description, name matches the folder,
  under 12,000 characters, no fenced code blocks.
- agent.md: spec_version 1, description at most 200 characters, every runbook
  it names exists in the template or in shared/skills, every workflow it
  names exists in the template or in shared/workflows.
- Workflows (template and shared): each *.yaml has a *.cases.json with valid
  JSON, a list of cases with name, inputs and expected_outcome, unique names.
- No em dashes in any file.

Optional: set DENYLIST_FILE to a file with one pattern per line (account
names that must never appear). The list itself is kept out of this
repository.

Run: python3 scripts/check.py
"""

import json
import os
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
USE_CASES = ["change-management", "cost-optimization", "incidents", "security"]
MAX_SKILL_CHARS = 12000
MAX_DESCRIPTION = 200
FENCE = "`" * 3
EM_DASH = chr(0x2014)

errors = []


def error(path, message):
    errors.append(f"{path.relative_to(ROOT)}: {message}")


def frontmatter(text):
    if not text.startswith("---\n"):
        return None
    end = text.find("\n---", 4)
    if end == -1:
        return None
    return text[4:end]


def field(fm, key):
    match = re.search(rf"^{key}:\s*(.+)$", fm, re.MULTILINE)
    if not match:
        return None
    return match.group(1).strip().strip("'\"")


def list_under(fm, key):
    """Items of a YAML block list, such as knowledge.runbooks or workflows."""
    match = re.search(rf"^(\s*){key}:\s*$", fm, re.MULTILINE)
    if not match:
        return []
    items = []
    for line in fm[match.end():].splitlines()[1:]:
        item = re.match(r"^\s*-\s+([a-z0-9][a-z0-9-_]*)\s*$", line)
        if item:
            items.append(item.group(1))
        elif line.strip():
            break
    return items


def check_skill(path):
    text = path.read_text()
    fm = frontmatter(text)
    if fm is None:
        error(path, "no YAML frontmatter")
        return
    name = field(fm, "name")
    if name != path.parent.name:
        error(path, f"name {name!r} does not match folder {path.parent.name!r}")
    if not field(fm, "description"):
        error(path, "no description")
    if len(text) > MAX_SKILL_CHARS:
        error(path, f"{len(text)} characters, over {MAX_SKILL_CHARS}")
    if FENCE in text:
        error(path, "fenced code block (Agent Studio refuses skills with fences)")


def check_agent(path, shared_skills):
    text = path.read_text()
    fm = frontmatter(text)
    if fm is None:
        error(path, "no YAML frontmatter")
        return
    if field(fm, "spec_version") != "1":
        error(path, "spec_version is not 1")
    description = field(fm, "description") or ""
    if len(description) > MAX_DESCRIPTION:
        error(path, f"description is {len(description)} characters, over {MAX_DESCRIPTION}")
    if re.search(r"^team:", fm, re.MULTILINE):
        error(path, "team is set; the installer adds it")
    template = path.parent
    local_skills = {p.parent.name for p in template.glob("skills/*/SKILL.md")}
    for runbook in list_under(fm, "runbooks"):
        if runbook not in local_skills and runbook not in shared_skills:
            error(path, f"runbook {runbook!r} not found in skills/ or shared/skills/")
    local_workflows = {p.stem for p in template.glob("workflows/*.yaml")}
    shared_workflows = {p.stem for p in (ROOT / "shared" / "workflows").glob("*.yaml")}
    for workflow in list_under(fm, "workflows"):
        if workflow not in local_workflows and workflow not in shared_workflows:
            error(path, f"workflow {workflow!r} not found in workflows/ or shared/workflows/")


def check_cases(path):
    try:
        cases = json.loads(path.read_text())
    except json.JSONDecodeError as exc:
        error(path, f"invalid JSON: {exc}")
        return
    if not isinstance(cases, list) or not cases:
        error(path, "must be a non-empty list of cases")
        return
    names = set()
    for i, case in enumerate(cases):
        for key in ("name", "inputs", "expected_outcome"):
            if key not in case:
                error(path, f"case {i} has no {key}")
        name = case.get("name")
        if name in names:
            error(path, f"duplicate case name {name!r}")
        names.add(name)


def check_template(template, shared_skills):
    for required in ("README.md", "agent.md", "tests/posts.md"):
        if not (template / required).exists():
            error(template, f"missing {required}")
    values = list(template.glob("skills/*-values/SKILL.md"))
    if len(values) != 1:
        error(template, "needs exactly one skills/<agent name>-values/SKILL.md")
    for skill in template.glob("skills/*/SKILL.md"):
        check_skill(skill)
    if (template / "agent.md").exists():
        check_agent(template / "agent.md", shared_skills)
    check_workflows(template / "workflows")


def check_workflows(folder):
    """Every workflow has a cases file with valid cases."""
    for spec in folder.glob("*.yaml"):
        cases = folder / f"{spec.stem}.cases.json"
        if not cases.exists():
            error(spec, f"no {cases.name}")
        else:
            check_cases(cases)


def check_text(denylist):
    for path in ROOT.rglob("*"):
        if not path.is_file() or ".git" in path.parts or path.suffix in {".png", ".jpg"}:
            continue
        try:
            text = path.read_text()
        except UnicodeDecodeError:
            continue
        if EM_DASH in text:
            error(path, "em dash")
        for pattern in denylist:
            if re.search(pattern, text, re.IGNORECASE):
                error(path, "matches a denylist pattern")


def main():
    shared = ROOT / "shared" / "skills"
    shared_skills = {p.parent.name for p in shared.glob("*/SKILL.md")}
    for skill in shared.glob("*/SKILL.md"):
        check_skill(skill)
    check_workflows(ROOT / "shared" / "workflows")
    templates = [t for uc in USE_CASES for t in sorted((ROOT / uc).glob("*")) if t.is_dir()]
    if not templates:
        errors.append("no templates found")
    for template in templates:
        check_template(template, shared_skills)

    denylist = []
    denylist_file = os.environ.get("DENYLIST_FILE")
    if denylist_file:
        denylist = [line.strip() for line in Path(denylist_file).read_text().splitlines()
                    if line.strip() and not line.startswith("#")]
    check_text(denylist)

    if errors:
        print("\n".join(errors))
        print(f"\n{len(errors)} problem(s)")
        return 1
    print(f"OK: {len(templates)} templates, {len(shared_skills)} shared skills")
    return 0


if __name__ == "__main__":
    sys.exit(main())
