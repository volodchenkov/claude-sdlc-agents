"""Every pipeline agent lists in `tools:` exactly the role-bound Plane operations its role owns.

Owners follow `skills/plane-operations/plane-api.md` §6: post_review (§6.7b) — architect and
reviewer; post_bug_report (§6.7e) — the testers; post_changes (§6.7d) — the coders;
mark_spec_approved (§6.7f) — architect; mark_phase_complete (§6.6b) — business-analyst and
system-analyst; set_pipeline_route (§6.13b) — business-analyst; create_sub_issue (§6.5) — every
role that owns a sub-issue (not the business-analyst, who writes the root description, nor the
architect and reviewer, who comment); update_sub_issue_description (§6.6) — every role but the
reviewer (the architect applies minor edits to the SPEC). An operation in an agent that does not
own it lets the agent post another role's artifact; a missing one stops the role mid-run. Shared
operations (pickup_issue, post_comment, request_handoff, …) are not checked.

Run: python3 -I -m unittest discover -s tools -p 'test_*.py'
"""

import unittest
from pathlib import Path

# The builder's stdlib frontmatter parser: the test command runs without third-party packages.
from build_agy_plugin import _parse_frontmatter_fallback

AGENTS = Path(__file__).resolve().parent.parent / "agents"
PREFIX = "mcp__plane-tower__"


def frontmatter(path, text):
    """The scalar fields between the opening and closing `---`."""
    end = text.find("\n---\n", 4)
    return _parse_frontmatter_fallback(text[4:end], path)


def pipeline_agents():
    """Role -> its plane-tower operations; pipeline roles declare an `artifact_label`."""
    out = {}
    for path in sorted(AGENTS.glob("*.md")):
        text = path.read_text(encoding="utf-8")
        if "\nartifact_label:" not in text:
            continue
        tools = {t.strip() for t in frontmatter(path, text).get("tools", "").split(",")}
        out[path.stem] = {t.removeprefix(PREFIX) for t in tools if t.startswith(PREFIX)}
    return out


class AgentTools(unittest.TestCase):
    def test_every_agent_declares_its_role(self):
        missing = []
        for path in sorted(AGENTS.glob("*.md")):
            text = path.read_text(encoding="utf-8")
            block = text.partition("\n## Role declaration")[2].partition("\n## ")[0]
            for field in ("role_label", "role_slug", "kb_extra", "skills_extra"):
                if f"\n{field}:" not in block:
                    missing.append(f"{path.stem}: {field}")
        self.assertEqual(missing, [])

    def test_roles_read_their_shared_rules(self):
        """A role that does not say so in its prompt runs without the rules (gates, worktree)."""
        errors = []
        for role, ops in pipeline_agents().items():
            text = (AGENTS / f"{role}.md").read_text(encoding="utf-8")
            start = next(
                (
                    ln
                    for ln in text.splitlines()
                    if ln.startswith("At session start, load")
                ),
                "",
            )
            wanted = ["`agent-base`", "`pipeline.md`"]
            if "post_changes" in ops:
                wanted.append("`coder.md`")
            errors += [f"{role}: {name}" for name in wanted if name not in start]
        self.assertEqual(errors, [])

    def test_role_bound_operations(self):
        agents = pipeline_agents()
        self.assertGreaterEqual(len(agents), 16)
        everyone = set(agents)
        coders = {
            "1c-developer",
            "android-developer",
            "devops-engineer",
            "django-developer",
            "ios-developer",
            "react-developer",
            "rust-developer",
            "vue-developer",
        }
        owners = {
            "post_review": {"architect", "reviewer"},
            "post_bug_report": {"api-tester", "ui-tester", "mobile-tester"},
            "post_changes": coders,
            "mark_spec_approved": {"architect"},
            "mark_phase_complete": {"business-analyst", "system-analyst"},
            "set_pipeline_route": {"business-analyst"},
            "create_sub_issue": everyone
            - {"business-analyst", "architect", "reviewer"},
            "update_sub_issue_description": everyone - {"reviewer"},
        }
        errors = []
        for role, ops in agents.items():
            for op, allowed in owners.items():
                if op in ops and role not in allowed:
                    errors.append(f"{role}: lists {op}, which it does not own")
                if op not in ops and role in allowed:
                    errors.append(f"{role}: owns {op} but does not list it")
        self.assertEqual(errors, [], "\n".join(errors))


if __name__ == "__main__":
    unittest.main()
