# python-kind: test
"""Tests that each role may run the commands it is asked to run."""

from __future__ import annotations

from pathlib import Path
import re

from tools.agent_tools import roles
from tools.agent_tools.tests import test_guard

REPOSITORY = Path(__file__).resolve().parents[3]
AGENTS = REPOSITORY / ".claude" / "agents"
POLICY = re.compile(r"hooks/guard\.py ([a-z-]+)")
TOOLS = re.compile(r"^tools: (.*)$", re.MULTILINE)
MATCHER = re.compile(r'matcher: "([^"]*)"')
PREFIX = "python3 -B -m tools.agent_tools."
VALUES = {
    "role": "verifier", "task": "T", "flavour": "python",
    "rule_id": "PYT-DOC-001", "worktree": ".", "manifest": "m.json",
    "like": "python", "plan": "plan", "register": "r.json",
    "folder": "python", "detectors": "d.json", "files": "f.txt",
}
# Roles whose tool steps the orchestrator runs for them, with why.
# Each is a known gap, listed so that no new one is added unseen.
ORCHESTRATOR_RUNS = {
    "clause-author": "it has no shell",
    "corpus-author": "it has no shell: it never sees code",
}


def _definition(role: str) -> str:
    return (AGENTS / f"{role}.md").read_text(encoding="utf-8")


def _command(text: str) -> str:
    return PREFIX + re.sub(
        r"\{(\w+)\}", lambda found: VALUES[found[1]], text
    )


class TheRolesAndTheirHooks(test_guard._Case):
    """Each required tool step is allowed by the role's own hook."""

    def _allowed(self, policy: str, command: str) -> int:
        self.policy = policy
        return self._call("Bash", command=command)

    def test_every_required_command_passes_its_hook(self):
        for name, role in roles.load().items():
            definition = _definition(name)
            found = POLICY.search(definition)
            matcher = MATCHER.search(definition)
            if found is None or name in ORCHESTRATOR_RUNS:
                continue
            if "Bash" not in matcher[1]:
                continue
            for step in role.tools:
                command = str(step["command"])
                if not step["required"]:
                    continue
                with self.subTest(role=name, command=command):
                    self.assertEqual(
                        self._allowed(found[1], _command(command)), 0
                    )

    def test_a_role_with_required_tools_has_a_shell(self):
        for name, role in roles.load().items():
            listed = TOOLS.search(_definition(name))
            if not role.required_tools() or name in ORCHESTRATOR_RUNS:
                continue
            with self.subTest(role=name):
                self.assertIn("Bash", listed[1])

    def test_the_known_gaps_are_real(self):
        for name in ORCHESTRATOR_RUNS:
            listed = TOOLS.search(_definition(name))
            self.assertNotIn("Bash", listed[1])

    def test_a_refused_command_is_seen(self):
        self.assertEqual(
            self._allowed(
                "verifier", PREFIX + "gate python test --root ../x"
            ),
            2,
        )
