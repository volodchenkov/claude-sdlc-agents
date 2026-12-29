#!/usr/bin/env python3
"""Build (and optionally install) a native Antigravity (``agy``) plugin from sdlc-agents.

Why this script exists:
    ``agents/*.md`` uses Claude Code frontmatter (comma-separated ``tools:`` strings and
    ``model: sonnet|opus`` tiers). Running ``agy plugin install`` directly on the repo
    imports the 13 skills but silently skips all 19 agents because Antigravity requires
    ``tools`` as a YAML list of Antigravity tool names and ``model`` in
    ``inherit|flash|pro``.

This script converts all 19 agents to Antigravity-native frontmatter, appends
``runtimes/agy.md`` so standalone ``agy --agent <role>`` sessions inherit Antigravity
tool mappings automatically, writes a native ``plugin.json`` manifest, and optionally
installs the resulting bundle via ``agy plugin install``.

Usage:
    python3 tools/build_agy_plugin.py --install
    python3 tools/build_agy_plugin.py --out /tmp/sdlc-agents-agy
"""

from __future__ import annotations

import argparse
import json
import re
import shutil
import subprocess
import sys
import tempfile
from pathlib import Path

REPO_ROOT = Path(__file__).resolve().parent.parent

_KEY_RE = re.compile(r"^([A-Za-z0-9_-]+)\s*:\s*(.*)$")


def parse_frontmatter(text: str, path: Path) -> tuple[dict[str, str], str]:
    """Extract top-level scalar fields and body from a Markdown file with YAML frontmatter."""
    if not text.startswith("---\n"):
        raise ValueError(f"{path}: missing opening '---' frontmatter")
    end = text.find("\n---\n", 4)
    if end == -1:
        raise ValueError(f"{path}: unclosed YAML frontmatter")

    header_lines = text[4:end].splitlines()
    body = text[end + 5 :]

    meta: dict[str, str] = {}
    i = 0
    while i < len(header_lines):
        line = header_lines[i]
        m = _KEY_RE.match(line)
        if not m:
            i += 1
            continue
        key, val = m.group(1), m.group(2).strip()
        if val in (">", ">-", "|", "|-"):
            block: list[str] = []
            i += 1
            while i < len(header_lines) and (
                header_lines[i].startswith((" ", "\t")) or header_lines[i] == ""
            ):
                block.append(header_lines[i].strip())
                i += 1
            meta[key] = " ".join(part for part in block if part).strip()
            continue
        if len(val) >= 2 and val[0] == val[-1] and val[0] in ("'", '"'):
            val = val[1:-1]
        meta[key] = val
        i += 1

    for req in ("name", "description"):
        if not meta.get(req):
            raise ValueError(f"{path}: frontmatter missing required '{req}'")
    return meta, body


def convert_agent(src: Path, agy_runtime_md: str) -> str:
    """Convert one Claude Code agent file into an Antigravity-native custom agent."""
    meta, body = parse_frontmatter(src.read_text(encoding="utf-8"), src)
    name = meta["name"].strip()
    desc = " ".join(meta["description"].split())

    frontmatter = (
        "---\n"
        f"name: {json.dumps(name, ensure_ascii=False)}\n"
        f"description: {json.dumps(desc, ensure_ascii=False)}\n"
        "model: inherit\n"
        "mainAgent: true\n"
        "subagent: true\n"
        "---\n\n"
    )
    return frontmatter + body.strip() + "\n\n---\n\n" + agy_runtime_md.strip() + "\n"


def build_plugin(out_dir: Path, repo_root: Path = REPO_ROOT) -> tuple[int, int]:
    """Assemble the Antigravity plugin bundle in ``out_dir``; return (agents, skills) counts."""
    claude_manifest = json.loads(
        (repo_root / ".claude-plugin" / "plugin.json").read_text(encoding="utf-8")
    )
    if out_dir.exists():
        shutil.rmtree(out_dir)
    out_dir.mkdir(parents=True, exist_ok=True)

    agy_manifest = {
        "$schema": "https://antigravity.google/schemas/v1/plugin.json",
        "name": claude_manifest["name"],
        "displayName": "SDLC Agents",
        "version": claude_manifest["version"],
        "description": claude_manifest["description"],
        "author": claude_manifest.get("author", {"name": "Dmitry Volodchenkov"}),
        "homepage": claude_manifest.get(
            "homepage", "https://github.com/volodchenkov/sdlc-agents"
        ),
        "repository": claude_manifest.get(
            "repository", "https://github.com/volodchenkov/sdlc-agents"
        ),
        "license": claude_manifest.get("license", "MIT"),
        "keywords": ["sdlc", "agents", "babok", "ddd", "istqb", "owasp", "plane"],
        "suggestedPrompts": [
            "Act as business-analyst (standalone) and elicit requirements for a new feature",
            "Act as architect (standalone) and review our SPEC.md against the 8-area checklist",
            "Act as project-manager (Tron) and triage this task into S-size FIX or full SDLC",
        ],
    }
    (out_dir / "plugin.json").write_text(
        json.dumps(agy_manifest, indent=2, ensure_ascii=False) + "\n",
        encoding="utf-8",
    )

    for fname in ("README.md", "LICENSE"):
        src_file = repo_root / fname
        if src_file.is_file():
            shutil.copy2(src_file, out_dir / fname)

    for folder in ("skills", "runtimes", "template"):
        src_dir = repo_root / folder
        if src_dir.is_dir():
            shutil.copytree(src_dir, out_dir / folder)

    agy_runtime_md = (repo_root / "runtimes" / "agy.md").read_text(encoding="utf-8")
    agents_out = out_dir / "agents"
    agents_out.mkdir(parents=True, exist_ok=True)
    agent_files = sorted((repo_root / "agents").glob("*.md"))
    for src in agent_files:
        (agents_out / src.name).write_text(
            convert_agent(src, agy_runtime_md),
            encoding="utf-8",
        )

    skill_count = len(list((out_dir / "skills").glob("*/SKILL.md")))
    return len(agent_files), skill_count


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(
        description="Build (and optionally install) a native Antigravity (agy) plugin bundle."
    )
    parser.add_argument(
        "--out",
        type=Path,
        default=None,
        help="Output directory for the generated Antigravity plugin.",
    )
    parser.add_argument(
        "--install",
        action="store_true",
        help="Validate and install the generated plugin via `agy plugin install`.",
    )
    parser.add_argument(
        "--agy-bin",
        default="agy",
        help="Path to the Antigravity CLI binary (default: agy).",
    )
    args = parser.parse_args(argv)

    if args.out is None and not args.install:
        parser.error("specify --out <dir> and/or --install")

    if args.out is not None:
        out_dir = args.out.resolve()
        agent_count, skill_count = build_plugin(out_dir)
        print(
            f"Built Antigravity plugin at {out_dir} ({agent_count} agents, {skill_count} skills)"
        )
        if not args.install:
            return 0
        return _install(out_dir, args.agy_bin)

    with tempfile.TemporaryDirectory(prefix="sdlc-agents-agy-") as tmp:
        out_dir = Path(tmp) / "sdlc-agents"
        agent_count, skill_count = build_plugin(out_dir)
        print(f"Built Antigravity plugin ({agent_count} agents, {skill_count} skills)")
        return _install(out_dir, args.agy_bin)


def _install(out_dir: Path, agy_bin: str) -> int:
    val = subprocess.run([agy_bin, "plugin", "validate", str(out_dir)], check=False)
    if val.returncode != 0:
        print("Antigravity plugin validation failed.", file=sys.stderr)
        return val.returncode

    # Reinstall cleanly if an older version is already registered.
    subprocess.run(
        [agy_bin, "plugin", "uninstall", "sdlc-agents"],
        stdout=subprocess.DEVNULL,
        stderr=subprocess.DEVNULL,
        check=False,
    )
    inst = subprocess.run([agy_bin, "plugin", "install", str(out_dir)], check=False)
    return inst.returncode


if __name__ == "__main__":
    raise SystemExit(main())
