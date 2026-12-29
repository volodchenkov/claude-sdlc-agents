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
from typing import Any

REPO_ROOT = Path(__file__).resolve().parent.parent
AGY_PLUGIN_SCHEMA = "https://antigravity.google/schemas/v1/plugin.json"
COPIED_SUBDIRS = ("skills", "runtimes", "template")

_KEY_RE = re.compile(r"^([A-Za-z0-9_-]+)\s*:\s*(.*)$")
_BLOCK_INDICATOR_RE = re.compile(r"^[>|][+-]?\d*$")


def _parse_frontmatter_fallback(header: str, path: Path) -> dict[str, str]:
    """Strict stdlib YAML frontmatter parser (used only if PyYAML is unavailable)."""
    header_lines = header.splitlines()
    meta: dict[str, str] = {}
    i = 0
    while i < len(header_lines):
        line = header_lines[i]
        if not line.strip() or line.lstrip().startswith("#"):
            i += 1
            continue
        m = _KEY_RE.match(line)
        if not m:
            raise ValueError(f"{path}: unsupported frontmatter line: {line!r}")
        key, val = m.group(1), m.group(2).strip()
        if _BLOCK_INDICATOR_RE.fullmatch(val):
            block: list[str] = []
            i += 1
            while i < len(header_lines) and (
                header_lines[i].startswith((" ", "\t")) or header_lines[i] == ""
            ):
                block.append(header_lines[i].strip())
                i += 1
            meta[key] = " ".join(part for part in block if part).strip()
            continue
        if val.startswith(('"', "'")):
            quote = val[0]
            if len(val) < 2 or not val.endswith(quote):
                raise ValueError(
                    f"{path}: multi-line or unclosed quoted scalar for {key!r} requires PyYAML"
                )
            if quote == '"':
                try:
                    decoded = json.loads(val)
                except json.JSONDecodeError as exc:
                    raise ValueError(
                        f"{path}: unsupported double-quoted YAML escape for {key!r}"
                    ) from exc
                meta[key] = str(decoded)
            else:
                inner = val[1:-1]
                # YAML single-quoted strings escape `'` as `''`; any lone `'` is invalid.
                if re.search(r"(?<!')'(?!')", inner):
                    raise ValueError(
                        f"{path}: invalid single-quoted YAML scalar for {key!r}"
                    )
                meta[key] = inner.replace("''", "'")
            i += 1
            continue
        if val.startswith((">", "|", "[", "{", "&", "*", "!")):
            raise ValueError(f"{path}: unsupported YAML form for {key!r}: {val!r}")
        parts = [val] if val else []
        i += 1
        while i < len(header_lines) and header_lines[i].startswith((" ", "\t")):
            parts.append(header_lines[i].strip())
            i += 1
        meta[key] = " ".join(part for part in parts if part).strip()
    return meta


def parse_frontmatter(text: str, path: Path) -> tuple[dict[str, str], str]:
    """Extract top-level scalar fields and body from a Markdown file with YAML frontmatter."""
    if not text.startswith("---\n"):
        raise ValueError(f"{path}: missing opening '---' frontmatter")
    end = text.find("\n---\n", 4)
    if end == -1:
        raise ValueError(f"{path}: unclosed YAML frontmatter")

    header = text[4:end]
    body = text[end + 5 :]

    meta: dict[str, Any]
    try:
        import yaml  # type: ignore[import-untyped]
    except ImportError:
        meta = _parse_frontmatter_fallback(header, path)
    else:
        loaded = yaml.safe_load(header)
        if not isinstance(loaded, dict):
            raise TypeError(f"{path}: frontmatter must be a YAML mapping")
        meta = loaded

    out: dict[str, str] = {}
    for req in ("name", "description"):
        val = meta.get(req)
        if not isinstance(val, str) or not val.strip():
            raise ValueError(f"{path}: frontmatter missing required string '{req}'")
        out[req] = val
    return out, body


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


def _is_within(path: Path, parent: Path) -> bool:
    try:
        path.relative_to(parent)
    except ValueError:
        return False
    return True


def _validate_out_dir(out_dir: Path, repo_root: Path, plugin_name: str) -> None:
    """Refuse unsafe output targets before creating or cleaning ``out_dir``."""
    resolved_out = out_dir.resolve()
    resolved_root = repo_root.resolve()

    if resolved_out == resolved_root or _is_within(resolved_root, resolved_out):
        raise ValueError(
            f"refusing unsafe output directory {resolved_out}: "
            f"cannot be the repository root or an ancestor of {resolved_root}"
        )
    for sub in (*COPIED_SUBDIRS, "agents"):
        sub_path = resolved_root / sub
        if _is_within(resolved_out, sub_path):
            raise ValueError(
                f"refusing unsafe output directory {resolved_out}: "
                f"cannot be inside copied source directory {sub_path}"
            )

    if resolved_out.exists():
        if not resolved_out.is_dir():
            raise ValueError(
                f"output path exists and is not a directory: {resolved_out}"
            )
        if any(resolved_out.iterdir()):
            manifest_path = resolved_out / "plugin.json"
            owned = False
            if manifest_path.is_file():
                try:
                    existing = json.loads(manifest_path.read_text(encoding="utf-8"))
                    owned = (
                        isinstance(existing, dict)
                        and existing.get("$schema") == AGY_PLUGIN_SCHEMA
                        and existing.get("name") == plugin_name
                    )
                except (OSError, json.JSONDecodeError):
                    owned = False
            if not owned:
                raise ValueError(
                    f"refusing to overwrite non-empty directory {resolved_out} "
                    f"(not a previous {plugin_name!r} Antigravity build)"
                )


def build_plugin(out_dir: Path, repo_root: Path = REPO_ROOT) -> tuple[int, int]:
    """Assemble the Antigravity plugin bundle in ``out_dir``; return (agents, skills) counts."""
    claude_manifest = json.loads(
        (repo_root / ".claude-plugin" / "plugin.json").read_text(encoding="utf-8")
    )
    plugin_name = str(claude_manifest["name"])
    _validate_out_dir(out_dir, repo_root, plugin_name)

    if out_dir.exists():
        shutil.rmtree(out_dir)
    out_dir.mkdir(parents=True, exist_ok=True)

    agy_manifest = {
        "$schema": AGY_PLUGIN_SCHEMA,
        "name": plugin_name,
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

    for folder in COPIED_SUBDIRS:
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

    existing_dir = Path.home() / ".gemini" / "config" / "plugins" / "sdlc-agents"
    with tempfile.TemporaryDirectory(prefix="sdlc-agents-agy-backup-") as backup_root:
        backup_dir: Path | None = None
        if existing_dir.is_dir():
            backup_dir = Path(backup_root) / "sdlc-agents"
            shutil.copytree(existing_dir, backup_dir)

        if backup_dir is not None:
            subprocess.run(
                [agy_bin, "plugin", "uninstall", "sdlc-agents"],
                stdout=subprocess.DEVNULL,
                stderr=subprocess.DEVNULL,
                check=False,
            )

        inst = subprocess.run([agy_bin, "plugin", "install", str(out_dir)], check=False)
        if inst.returncode != 0 and backup_dir is not None:
            print(
                "Replacement install failed — restoring previous sdlc-agents plugin.",
                file=sys.stderr,
            )
            subprocess.run([agy_bin, "plugin", "install", str(backup_dir)], check=False)
        return inst.returncode


if __name__ == "__main__":
    raise SystemExit(main())
