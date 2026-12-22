#!/usr/bin/env python3
"""Lint an AI agent skill's SKILL.md for structure and spec compliance.

Checks frontmatter, naming, description length, body content, referenced
files, and overly broad tool permissions before you publish a skill.
Standard library only; never executes the skill being checked.
"""

from __future__ import annotations

import argparse
import json
import re
import sys
from dataclasses import asdict, dataclass
from pathlib import Path

KEBAB_RE = re.compile(r"^[a-z0-9]+(-[a-z0-9]+)*$")
LINK_RE = re.compile(r"\[[^\]]*\]\(([^)\s]+)\)")
BACKTICK_PATH_RE = re.compile(r"`((?:scripts|references|assets)/[\w./-]+)`")
BROAD_TOOL_RE = re.compile(r"^(Bash\(\*\)|\*|Bash)$")


@dataclass
class Finding:
    level: str  # "error" or "warning"
    code: str
    message: str


def parse_frontmatter(text: str) -> tuple[dict[str, object] | None, str, str | None]:
    """Return (metadata, body, error). Metadata None means no frontmatter."""
    lines = text.splitlines()
    if not lines or lines[0].strip() != "---":
        return None, text, "missing"
    end = None
    for i in range(1, len(lines)):
        if lines[i].strip() == "---":
            end = i
            break
    if end is None:
        return None, text, "unclosed"

    meta: dict[str, object] = {}
    current_key: str | None = None
    for raw in lines[1:end]:
        if not raw.strip() or raw.lstrip().startswith("#"):
            continue
        item = re.match(r"^\s*-\s+(.*)$", raw)
        if item and current_key is not None:
            value = meta.setdefault(current_key, [])
            if isinstance(value, list):
                value.append(item.group(1).strip().strip("\"'"))
            continue
        pair = re.match(r"^([\w-]+)\s*:\s*(.*)$", raw)
        if not pair:
            continue
        key, value = pair.group(1), pair.group(2).strip()
        current_key = key
        if value.startswith("[") and value.endswith("]"):
            meta[key] = [v.strip().strip("\"'")
                         for v in value[1:-1].split(",") if v.strip()]
        elif value:
            meta[key] = value.strip("\"'")
        else:
            meta[key] = []
    body = "\n".join(lines[end + 1:])
    return meta, body, None


def lint(skill_file: Path) -> list[Finding]:
    findings: list[Finding] = []
    text = skill_file.read_text(encoding="utf-8", errors="replace")
    meta, body, fm_error = parse_frontmatter(text)

    if fm_error == "missing":
        findings.append(Finding("error", "FM001",
                                "Missing YAML frontmatter (file must start with ---)."))
        meta = {}
    elif fm_error == "unclosed":
        findings.append(Finding("error", "FM002",
                                "Frontmatter is not closed with a second --- line."))
        meta = {}

    name = meta.get("name")
    if not isinstance(name, str) or not name:
        findings.append(Finding("error", "NAME001",
                                "Frontmatter is missing required field: name."))
    else:
        if not KEBAB_RE.match(name):
            findings.append(Finding(
                "error", "NAME002",
                f"name '{name}' is not kebab-case (lowercase letters, digits, hyphens)."))
        if name != skill_file.parent.name:
            findings.append(Finding(
                "error", "NAME003",
                f"name '{name}' does not match directory name "
                f"'{skill_file.parent.name}'."))

    description = meta.get("description")
    if not isinstance(description, str) or not description:
        findings.append(Finding("error", "DESC001",
                                "Frontmatter is missing required field: description."))
    elif len(description) < 20:
        findings.append(Finding(
            "warning", "DESC002",
            f"description is only {len(description)} characters; agents use it "
            "to decide when to load the skill, so make it specific (>= 20)."))
    elif len(description) > 1024:
        findings.append(Finding(
            "warning", "DESC003",
            f"description is {len(description)} characters; keep it under 1024."))

    if not body.strip():
        findings.append(Finding("error", "BODY001",
                                "Skill body is empty; add instructions after the frontmatter."))
    elif not re.search(r"^#{1,6}\s+\S", body, re.M):
        findings.append(Finding("warning", "BODY002",
                                "No Markdown heading found in the skill body."))

    refs = set(LINK_RE.findall(body)) | set(BACKTICK_PATH_RE.findall(body))
    for ref in sorted(refs):
        if re.match(r"^(https?://|mailto:|#)", ref):
            continue
        target = ref.split("#")[0]
        if target and not (skill_file.parent / target).exists():
            findings.append(Finding(
                "error", "REF001",
                f"Referenced file does not exist: {target}"))

    tools = meta.get("allowed-tools", [])
    if isinstance(tools, str):
        tools = [t.strip() for t in tools.split(",")]
    for tool in tools if isinstance(tools, list) else []:
        if BROAD_TOOL_RE.match(str(tool)):
            findings.append(Finding(
                "warning", "TOOL001",
                f"allowed-tools grants overly broad permission: {tool}. "
                "Scope it to the specific commands the skill needs."))

    return findings


def resolve(target: Path) -> Path | None:
    if target.is_file():
        return target
    if target.is_dir():
        candidate = target / "SKILL.md"
        return candidate if candidate.is_file() else None
    return None


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(
        description="Lint a SKILL.md for structure and spec compliance.")
    parser.add_argument("path", help="Skill directory or SKILL.md file")
    parser.add_argument("--json", action="store_true", help="Emit JSON")
    parser.add_argument("--strict", action="store_true",
                        help="Treat warnings as failures")
    args = parser.parse_args(argv)

    skill_file = resolve(Path(args.path))
    if skill_file is None:
        print(f"error: no SKILL.md found at {args.path}", file=sys.stderr)
        return 2

    findings = lint(skill_file)
    errors = [f for f in findings if f.level == "error"]
    warnings = [f for f in findings if f.level == "warning"]
    failed = bool(errors) or (args.strict and bool(warnings))

    if args.json:
        print(json.dumps({
            "file": str(skill_file),
            "findings": [asdict(f) for f in findings],
            "errors": len(errors),
            "warnings": len(warnings),
            "ok": not failed,
        }, ensure_ascii=False, indent=2))
    else:
        for f in findings:
            print(f"[{f.level.upper()}] {f.code} {f.message}")
        if not findings:
            print(f"OK: {skill_file} passes all checks.")
        else:
            print(f"\n{len(errors)} error(s), {len(warnings)} warning(s).")
    return 1 if failed else 0


if __name__ == "__main__":
    raise SystemExit(main())
