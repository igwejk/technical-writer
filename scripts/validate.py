#!/usr/bin/env python3
"""Check the plugin manifest, agent, routing table and authoring skills for consistency."""

import json
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
SKILLS = ROOT / "skills"
ROUTER = "technical-document-routing"
AGENT = ROOT / "com.github.copilot" / "agents" / "technical-writer.agent.md"
NAME_RE = re.compile(r"^[a-z0-9]+(-[a-z0-9]+)*$")
DELIVERY_RE = re.compile(r"fenced `markdown` block", re.IGNORECASE)

errors = []


def frontmatter(path):
    text = path.read_text(encoding="utf-8")
    match = re.match(r"^---\n(.*?)\n---\n", text, re.DOTALL)
    if not match:
        errors.append(f"{path.relative_to(ROOT)}: missing frontmatter")
        return {}, text
    fields = {}
    for line in match.group(1).splitlines():
        key, sep, value = line.partition(":")
        if sep and not line.startswith(" "):
            fields[key.strip()] = value.strip()
    return fields, text[match.end():]


def check_skill(directory):
    rel = directory.relative_to(ROOT)
    path = directory / "SKILL.md"
    if not path.is_file():
        errors.append(f"{rel}: missing SKILL.md")
        return
    fields, body = frontmatter(path)
    extra = set(fields) - {"name", "description"}
    if extra:
        errors.append(f"{rel}: unexpected frontmatter fields {sorted(extra)}")
    name = fields.get("name", "")
    if name != directory.name:
        errors.append(f"{rel}: name '{name}' does not match directory")
    if not NAME_RE.match(name) or len(name) > 64:
        errors.append(f"{rel}: invalid name '{name}'")
    description = fields.get("description", "")
    if not description or len(description) > 1024:
        errors.append(f"{rel}: description must be 1-1024 characters")
    if directory.name != ROUTER:
        if not DELIVERY_RE.search(body):
            errors.append(f"{rel}: missing the Markdown delivery contract")
        if "Not for" not in description:
            errors.append(f"{rel}: description does not name a confusable alternative ('Not for ...')")
        for ref in re.findall(r"`([a-z0-9-]+-authoring)`", description):
            if not (SKILLS / ref).is_dir():
                errors.append(f"{rel}: description refers to unknown skill '{ref}'")


def check_routing(skill_dirs):
    router = SKILLS / ROUTER / "SKILL.md"
    if not router.is_file():
        errors.append(f"skills/{ROUTER}: missing")
        return
    mapped = re.findall(r"^\|[^|]+\|\s*`([a-z0-9-]+)`\s*\|$", router.read_text(encoding="utf-8"), re.MULTILINE)
    if len(mapped) != len(set(mapped)):
        errors.append("routing table maps two types to the same skill")
    for name in mapped:
        if name not in skill_dirs:
            errors.append(f"routing table refers to missing skill '{name}'")
    for name in skill_dirs - set(mapped) - {ROUTER}:
        errors.append(f"skill '{name}' is not in the routing table")
    if not (SKILLS / ROUTER / "references" / "technical-writing-types.md").is_file():
        errors.append("routing taxonomy reference is missing")


def check_agent():
    if not AGENT.is_file():
        errors.append(f"{AGENT.relative_to(ROOT)}: missing")
        return
    fields, body = frontmatter(AGENT)
    if not fields.get("description"):
        errors.append("agent: description is required")
    if ROUTER not in body:
        errors.append(f"agent: does not reference {ROUTER}")
    if len(body) > 30000:
        errors.append("agent: prompt exceeds 30,000 characters")


def check_manifest():
    path = ROOT / "plugin.json"
    try:
        manifest = json.loads(path.read_text(encoding="utf-8"))
    except (OSError, json.JSONDecodeError) as exc:
        errors.append(f"plugin.json: {exc}")
        return
    allowed = {"$schema", "name", "version", "description", "author", "homepage", "repository", "license", "keywords", "extensions"}
    extra = set(manifest) - allowed
    if extra:
        errors.append(f"plugin.json: unexpected fields {sorted(extra)}")
    name = manifest.get("name", "")
    if not re.match(r"^[a-z0-9]+([.-][a-z0-9]+)*$", name):
        errors.append(f"plugin.json: invalid name '{name}'")


skill_dirs = {p.name for p in SKILLS.iterdir() if p.is_dir()}
for name in sorted(skill_dirs):
    check_skill(SKILLS / name)
check_routing(skill_dirs)
check_agent()
check_manifest()

if errors:
    print("\n".join(errors))
    sys.exit(1)
print(f"OK: {len(skill_dirs)} skills, agent and manifest are consistent.")
