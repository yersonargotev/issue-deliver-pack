#!/usr/bin/env python3
"""Validate the pack without third-party dependencies."""

from __future__ import annotations

import re
import sys
from pathlib import Path
from urllib.parse import unquote, urlparse


ROOT = Path(__file__).resolve().parents[1]
SKILLS_ROOT = ROOT / "skills"
SKILLS = ("deliver-issue", "deliver-issue-matt", "setup-issue-delivery")
LINK = re.compile(r"(?<!!)\[[^]]*\]\(([^)]+)\)")
CODE_PATH = re.compile(r"`((?:\.\.?/)[^`\n\s]+)`")
FRONTMATTER = re.compile(r"\A---\n(.*?)\n---\n", re.DOTALL)
MATT_BRANCH_POLICY = SKILLS_ROOT / "deliver-issue-matt" / "references" / "01-qualify-and-isolate.md"
MATT_BRANCH_DIRECTIVE = re.compile(
    r"^(?:(?:when creating (?:a|the) branch,\s+)?(?:always\s+)?(?:use|create|name)\b|"
    r"(?:the\s+)?(?:delivery\s+)?branch(?: name)?s?\s+(?:must|shall)\b)",
    re.IGNORECASE,
)


def fail(errors: list[str], message: str) -> None:
    errors.append(message)


def local_link_target(raw: str) -> str | None:
    target = raw.strip().split(maxsplit=1)[0].strip("<>")
    parsed = urlparse(target)
    if parsed.scheme or target.startswith("//") or target.startswith("#"):
        return None
    return unquote(parsed.path)


def validate_markdown(path: Path, errors: list[str]) -> None:
    text = path.read_text(encoding="utf-8")
    relative = path.relative_to(ROOT)
    if "TODO" in text:
        fail(errors, f"{relative}: contains unfinished TODO text")

    for raw in LINK.findall(text):
        target = local_link_target(raw)
        if target is None or not target:
            continue
        validate_target(path, target, raw, errors)

    for target in CODE_PATH.findall(text):
        validate_target(path, target, target, errors)


def validate_target(path: Path, target: str, display: str, errors: list[str]) -> None:
    relative = path.relative_to(ROOT)
    destination = (path.parent / target).resolve()
    try:
        destination.relative_to(ROOT)
    except ValueError:
        fail(errors, f"{relative}: link escapes the pack: {display}")
        return
    if not destination.exists():
        fail(errors, f"{relative}: missing linked target: {display}")


def validate_skill(name: str, errors: list[str]) -> None:
    skill = SKILLS_ROOT / name / "SKILL.md"
    if not skill.is_file():
        fail(errors, f"{name}: missing SKILL.md")
        return
    text = skill.read_text(encoding="utf-8")
    match = FRONTMATTER.match(text)
    if match is None:
        fail(errors, f"{name}/SKILL.md: requires YAML frontmatter at the start")
    else:
        fields = dict(
            line.split(":", 1) for line in match.group(1).splitlines() if ":" in line
        )
        if fields.get("name", "").strip() != name:
            fail(errors, f"{name}/SKILL.md: frontmatter name must be {name}")
        description = fields.get("description", "").strip()
        if not description or "TODO" in description:
            fail(errors, f"{name}/SKILL.md: requires a complete description")
    validate_markdown(skill, errors)

    metadata = SKILLS_ROOT / name / "agents" / "openai.yaml"
    if not metadata.is_file():
        fail(errors, f"{name}: missing agents/openai.yaml")
        return
    metadata_text = metadata.read_text(encoding="utf-8")
    for key in ("display_name:", "short_description:", "default_prompt:"):
        if key not in metadata_text:
            fail(errors, f"{name}/agents/openai.yaml: missing {key[:-1]}")
    if f"${name}" not in metadata_text:
        fail(errors, f"{name}/agents/openai.yaml: default prompt must name ${name}")

    explicit_frontmatter = "disable-model-invocation: true" in text
    explicit_metadata = "allow_implicit_invocation: false" in metadata_text
    if name in ("deliver-issue-matt", "setup-issue-delivery"):
        if not explicit_frontmatter or not explicit_metadata:
            fail(errors, f"{name}: explicit-only invocation metadata is incomplete")
    elif explicit_frontmatter or explicit_metadata:
        fail(errors, f"{name}: must remain available for model invocation")


def validate_matt_branch_policy(errors: list[str]) -> None:
    if not MATT_BRANCH_POLICY.is_file():
        return
    text = MATT_BRANCH_POLICY.read_text(encoding="utf-8")
    for paragraph in text.split("\n\n"):
        directive = " ".join(paragraph.split()).lstrip("-* >")
        if "codex/issue-" in directive.lower() and MATT_BRANCH_DIRECTIVE.match(directive):
            relative = MATT_BRANCH_POLICY.relative_to(ROOT)
            fail(errors, f"{relative}: Matt branch fallback must not identify an agent or vendor")
            return


def main() -> int:
    errors: list[str] = []
    for required in ("README.md", "AGENTS.md", "LICENSE", "pack.json"):
        if not (ROOT / required).is_file():
            fail(errors, f"missing required root file: {required}")
    pack_notice = ROOT / "notices" / "issue-delivery-mit"
    if not pack_notice.is_file():
        fail(errors, "missing Pack notice: notices/issue-delivery-mit")
    elif pack_notice.read_bytes() != (ROOT / "LICENSE").read_bytes():
        fail(errors, "notices/issue-delivery-mit must exactly match LICENSE")
    for name in SKILLS:
        validate_skill(name, errors)
    validate_matt_branch_policy(errors)
    for required in (
        "skills/setup-issue-delivery/scripts/validate_policy.py",
        "skills/setup-issue-delivery/tests/test_validate_policy.py",
    ):
        if not (ROOT / required).is_file():
            fail(errors, f"missing required setup validation file: {required}")
    for path in sorted(ROOT.rglob("*.md")):
        if path.name != "SKILL.md":
            validate_markdown(path, errors)
    if errors:
        print("Validation failed:", file=sys.stderr)
        print("\n".join(f"- {error}" for error in errors), file=sys.stderr)
        return 1
    print("Pack structure and Markdown pointers are valid.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
