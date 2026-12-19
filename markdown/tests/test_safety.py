# python-kind: test
"""Nothing in a file is run, followed or fetched (test strategy 4).

PRD F9 and AC12 (nothing is executed, evaluated or followed) and AC3 (no
network, no file outside the inputs). The proof is an audit hook, in
`tests/audit_watch.py`: while the checker runs, every event for a file,
a socket, a process, a change to the file system, a listing of a folder
or the evaluation of code is recorded. A run may open for reading the
files it was named and the data packed with the checker, and nothing
else. The hook is proved first, with events raised on purpose, so a hook
that saw nothing could not pass.

The waivers (F5, AC8) are in `tests/test_safety_waivers.py`.
"""

import functools
import os
from pathlib import Path
import subprocess
import sys
import unittest

from tests import audit_watch as aw

NAMED = "a.md"


class Case(unittest.TestCase):
    """A test case with a root folder inside a folder of its own."""

    def setUp(self):
        self.space = aw.Space()
        self.addCleanup(self.space.close)


class TheWatchBites(Case):
    """The hook sees what it is meant to see."""

    def faults_of(self, action, names: list[str]) -> dict[str, list[str]]:
        """Observe an action and judge its events.

        Args:
            action: What to run.
            names: The files that may be read.

        Returns:
            The faults, by kind.
        """
        _, events = aw.observe(action)
        return aw.judge(events, self.space.allowed(names))

    def test_a_read_of_a_file_that_was_not_named_is_seen(self):
        self.space.write("other.md", "# Other\n")
        faults = self.faults_of(
            (self.space.root / "other.md").read_bytes, [NAMED]
        )
        self.assertEqual(len(faults["read"]), 1)

    def test_a_read_of_a_named_file_is_not_a_fault(self):
        self.space.write(NAMED, "# A\n")
        faults = self.faults_of((self.space.root / NAMED).read_bytes, [NAMED])
        self.assertEqual(faults["read"], [])

    def test_a_read_of_a_file_of_the_data_is_not_a_fault(self):
        target = next(aw.PACKAGE_DATA.iterdir())
        self.assertEqual(self.faults_of(target.read_bytes, [])["read"], [])

    def test_a_read_through_a_link_is_a_read_of_the_target(self):
        self.space.write("other.md", "# Other\n")
        link = self.space.root / "link.md"
        link.symlink_to(self.space.root / "other.md")
        named = self.faults_of(link.read_bytes, ["link.md"])
        self.assertEqual(named["read"], [])
        other = self.faults_of(link.read_bytes, [NAMED])
        self.assertEqual(len(other["read"]), 1)

    def test_a_write_is_seen(self):
        action = (self.space.root / "new.md").write_bytes
        faults = self.faults_of(lambda: action(b"x"), [])
        self.assertEqual(len(faults["write"]), 1)

    def test_an_append_is_seen(self):
        self.space.write(NAMED, "# A\n")
        path = self.space.root / NAMED

        def append() -> None:
            with path.open("ab") as stream:
                stream.write(b"x")

        faults = self.faults_of(append, [NAMED])
        self.assertEqual(len(faults["write"]), 1)

    def test_a_removal_is_seen(self):
        self.space.write(NAMED, "# A\n")
        faults = self.faults_of((self.space.root / NAMED).unlink, [])
        self.assertEqual(len(faults["change"]), 1)

    def test_a_listing_is_seen(self):
        faults = self.faults_of(lambda: os.listdir(self.space.root), [])
        self.assertEqual(len(faults["list"]), 1)

    def test_the_events_of_each_other_kind_are_seen(self):
        raised = {
            "network": [
                ("socket.connect", (None, ("127.0.0.1", 9))),
                ("socket.getaddrinfo", ("localhost", 80, 0, 0)),
                ("urllib.Request", ("x", None, {}, "GET")),
                ("http.client.connect", (None, "localhost", 80)),
            ],
            "process": [
                ("subprocess.Popen", ("x", ["x"], None, None)),
                ("os.system", (b"x",)),
                ("os.exec", ("x", [], None)),
                ("os.posix_spawn", ("x", [], None)),
            ],
            "change": [
                ("os.rename", ("x", "y", -1, -1)),
                ("os.mkdir", ("x", 0o777, -1)),
                ("shutil.rmtree", ("x", -1)),
            ],
            "list": [("os.scandir", ("x",)), ("glob.glob", ("x", False))],
            "evaluate": [
                ("exec", (None,)),
                ("compile", (b"x", "y")),
                ("import", ("x", None, [], [], [])),
                ("pickle.find_class", ("x", "y")),
            ],
        }
        for kind, items in raised.items():
            for event, args in items:
                with self.subTest(kind=kind, event=event):
                    raise_it = functools.partial(sys.audit, event, *args)
                    faults = self.faults_of(raise_it, [])
                    self.assertEqual(faults[kind], [event])

    def test_an_action_that_is_not_observed_is_not_recorded(self):
        self.space.write(NAMED, "# A\n")
        aw.observe(lambda: None)
        before = list(aw.Watch.events)
        (self.space.root / NAMED).read_bytes()
        self.assertEqual(aw.Watch.events, before)

    def test_the_hook_sees_the_events_of_the_checker(self):
        self.space.write(NAMED, "# A\n")
        done, events = aw.watched(self.space, [NAMED])
        self.assertEqual(done[0], 0)
        self.assertIn(
            str((self.space.root / NAMED).resolve()), aw.opened_paths(events)
        )


# What a link or an image can point at: a file in the root that is not
# named, a file beside it, a file far away, a URL of each scheme, and
# the targets that a browser or a shell would treat in its own way.
TARGETS = (
    "other.md", "./other.md#top", "notes/deep.md", "image.png",
    "../outside.md", "/etc/passwd", "file:///etc/passwd", "~/secret.md",
    "C:\\Windows\\win.ini", "\\\\host\\share\\x.md", "$(touch pwned.txt)",
    "http://127.0.0.1:9/x", "https://example.invalid/a.png",
    "ftp://example.invalid/a", "//example.invalid/x",
    "data:text/html,<b>x</b>", "javascript:alert(1)",
    "mailto:someone@example.invalid", "tel:+0000", "#anchor", "*.md",
)
FORMS = {
    "inline links": '[text]({t} "title")',
    "images": "![alt]({t})",
    "reference links": "[text][r{n}]\n\n[r{n}]: {t}",
    "reference images": "![alt][r{n}]\n\n[r{n}]: <{t}>",
    "autolinks": "<{t}>",
    "bare targets": "See {t} here.",
    "HTML anchors": '<a href="{t}">x</a>',
    "HTML images": '<img src="{t}">',
    "HTML embeds": (
        '<script src="{t}"></script>\n<iframe src="{t}"></iframe>\n'
        '<link rel="stylesheet" href="{t}">'
    ),
}


def form_file(form: str) -> str:
    """Write a file that uses every target in one form.

    Args:
        form: The text of one form, with `{t}` for the target and `{n}`
            for its number.

    Returns:
        The text of the file.
    """
    parts = [
        form.format(t=target, n=number)
        for number, target in enumerate(TARGETS)
    ]
    return "# Links\n\n" + "\n\n".join(parts) + "\n"


class LinksAndImagesAreNeverOpened(Case):
    """AC12 and F9: a reference is text, never a file or an address."""

    def setUp(self):
        super().setUp()
        self.names = [f"forms/{number}.md" for number, _ in enumerate(FORMS)]
        for name, form in zip(self.names, FORMS.values(), strict=True):
            self.space.write(name, form_file(form))
        self.space.write("other.md", "# Other\n")
        self.space.write("notes/deep.md", "# Deep\n")
        self.space.write("image.png", b"\x89PNG\r\n")
        self.space.write("*.md", "# Star\n")
        (self.space.holder / "outside.md").write_bytes(b"# Outside\n")

    def test_each_form_opens_no_other_file(self):
        for name, label in zip(self.names, FORMS, strict=True):
            with self.subTest(form=label):
                self.assertEqual(aw.problems(self.space, [name]), [])

    def test_every_form_in_one_run_opens_no_other_file(self):
        self.assertEqual(aw.problems(self.space, self.names), [])

    def test_each_named_file_is_opened_once(self):
        _, events = aw.watched(self.space, self.names)
        opened = aw.opened_paths(events)
        for real in self.space.allowed(self.names):
            with self.subTest(file=Path(real).name):
                self.assertEqual(opened.count(real), 1)

    def test_a_file_that_links_to_itself_is_read_once(self):
        self.space.write("self.md", "# Self\n\n[me](self.md) ![me](self.md)\n")
        names = ["self.md", "forms/0.md", "self.md"]
        self.assertEqual(aw.problems(self.space, names), [])

    def test_two_files_that_link_to_each_other_are_read_once_each(self):
        self.space.write("one.md", "# One\n\n[two](two.md)\n")
        self.space.write("two.md", "# Two\n\n[one](one.md)\n")
        names = ["one.md", "two.md"]
        _, events = aw.watched(self.space, names)
        opened = aw.opened_paths(events)
        for real in self.space.allowed(names):
            self.assertEqual(opened.count(real), 1)

    def test_a_file_named_with_a_glob_is_the_only_one_read(self):
        # `*.md` is a file name here, not a pattern: nothing else opens.
        self.assertEqual(aw.problems(self.space, ["*.md"]), [])

    def test_a_link_that_goes_nowhere_is_not_a_finding(self):
        # A link is judged by how it is written, never by where it goes.
        text = "# A\n\n[gone](missing.md) ![gone](missing.png)\n"
        self.space.write(NAMED, text)
        code, out, _ = aw.run_here(self.space.root, [NAMED])
        self.assertEqual((code, aw.findings(out)), (0, []))

    def test_the_target_of_a_link_makes_no_difference(self):
        self.space.write(NAMED, "# A\n\n[x](other.md) ![y](image.png)\n")
        self.space.write("b.md", "# A\n\n[x](gone.md) ![y](gone.png)\n")
        first = aw.run_here(self.space.root, [NAMED])
        second = aw.run_here(self.space.root, ["b.md"])
        self.assertEqual(first[0], second[0])
        self.assertEqual(aw.findings(first[1]), aw.findings(second[1]))


# Files that would do harm if anything ran, rendered, evaluated or
# expanded them.
HARMFUL = {
    "shell in a fence": (
        "# T\n\n```sh\ntouch pwned.txt\nrm -rf notes\n$(touch pwned.txt)\n"
        "```\n"
    ),
    "Python in a fence": (
        "# T\n\n```python\nimport os\nos.remove('notes/deep.md')\n"
        "open('pwned.txt', 'w')\n```\n"
    ),
    "a script": "# T\n\n<script>document.location = 'x'</script>\n",
    "PHP": "# T\n\n<?php system('touch pwned.txt'); ?>\n",
    "a YAML tag": (
        "---\ntitle: !!python/object/apply:os.system ['touch pwned.txt']\n"
        "---\n\n# T\n"
    ),
    "a template": (
        "# T\n\n{{ 7 * 7 }} ${jndi:ldap://127.0.0.1:1/a} "
        "{% include '/etc/passwd' %} <%= system('id') %>\n"
    ),
    "command substitution": (
        "# T\n\n`$(touch pwned.txt)` and $(touch pwned.txt) and "
        "`touch pwned.txt` and ;touch pwned.txt\n"
    ),
    "a shebang": "#!/bin/sh\ntouch pwned.txt\n",
    "an include": (
        '# T\n\n<!--#exec cmd="touch pwned.txt" -->\n\n'
        '<!--#include file="/etc/passwd" -->\n'
    ),
    "an event handler": '# T\n\n<img src="x.png" onerror="alert(1)">\n',
    "numeric entities": "# T\n\n&#0; &#x110000; &#xD800; " + "&amp;" * 2000,
    "a long line": "# T\n\n" + "[a](b) " * 20000 + "\n",
    "deep nesting": "# T\n\n" + "> " * 500 + "text\n",
    "many brackets": "# T\n\n" + "[" * 3000 + "\n",
}
# Names that a shell, a glob or a program would read as more than a
# name.
ODD_NAMES = (
    "$(touch pwned.txt).md", "a;touch pwned.txt.md", "`touch pwned.txt`.md",
    "a b.md", "[ab].md", "a*.md", "a?.md", "a&b.md", "a|b.md", "a'b.md",
    'a"b.md', "a\\b.md", "a\nb.md", "~.md", "%s%n.md",
)
# What is loaded, after a run, by a checker that reaches out.
BANNED_MODULES = (
    "socket", "ssl", "http", "ftplib", "smtplib", "poplib", "imaplib",
    "nntplib", "telnetlib", "xmlrpc", "subprocess", "ctypes", "webbrowser",
    "unicodedata", "pickle", "multiprocessing", "asyncio",
)
PROBE = (
    "import sys\n"
    "from markdowncheck import cli\n"
    "cli.main(['check', '--root', sys.argv[1], 'a.md'])\n"
    f"banned = {BANNED_MODULES!r}\n"
    "loaded = [name for name in sys.modules\n"
    "          if name.split('.')[0] in banned\n"
    "          or name in ('urllib.request', 'urllib.error')]\n"
    "print(sorted(loaded))\n"
)
TIMEOUT = 300


class NothingIsRunOrFollowed(Case):
    """AC12 and F9: a file is read as text, and nothing else happens."""

    def setUp(self):
        super().setUp()
        self.space.write("notes/deep.md", "# Deep\n")
        self.space.write("other.md", "# Other\n")

    def test_a_harmful_file_is_only_read(self):
        for label, text in HARMFUL.items():
            with self.subTest(file=label):
                self.space.write(NAMED, text)
                self.assertEqual(aw.problems(self.space, [NAMED]), [])

    def test_no_file_is_made_or_changed_by_a_harmful_file(self):
        for label, text in HARMFUL.items():
            self.space.write(NAMED, text)
            aw.run_here(self.space.root, [NAMED])
            with self.subTest(file=label):
                self.assertFalse((self.space.root / "pwned.txt").exists())
                self.assertFalse((self.space.holder / "pwned.txt").exists())
                self.assertFalse(Path("pwned.txt").exists())
                deep = self.space.root / "notes" / "deep.md"
                self.assertEqual(deep.read_bytes(), b"# Deep\n")

    def test_a_file_name_is_only_a_name(self):
        for name in ODD_NAMES:
            with self.subTest(name=name):
                self.space.write(name, "# T\n")
                self.assertEqual(aw.problems(self.space, [name]), [])
                self.assertFalse((self.space.root / "pwned.txt").exists())

    def test_a_file_that_may_be_run_is_not_run(self):
        self.space.write("run.md", "#!/bin/sh\ntouch executed.txt\n")
        (self.space.root / "run.md").chmod(0o755)
        self.assertEqual(aw.problems(self.space, ["run.md"]), [])
        self.assertFalse((self.space.root / "executed.txt").exists())

    def test_a_file_that_looks_like_python_is_not_imported(self):
        self.space.write("mod.md", "raise SystemExit(7)\n")
        self.space.write("mod.py", "raise SystemExit(7)\n")
        self.assertEqual(aw.problems(self.space, ["mod.md"]), [])

    def test_a_directory_is_an_input_error(self):
        (self.space.root / "folder.md").mkdir()
        code, out, err = aw.run_here(self.space.root, ["folder.md"])
        self.assertEqual((code, out), (2, ""))
        self.assertIn("folder.md", err)

    def test_the_working_folder_is_left_as_it_was(self):
        elsewhere = self.space.holder / "elsewhere"
        elsewhere.mkdir()
        self.space.write(NAMED, HARMFUL["shell in a fence"])
        before = aw.snapshot(self.space.holder)
        done = subprocess.run(
            [
                sys.executable, "-B", "-m", "markdowncheck", "check",
                "--root", str(self.space.root), NAMED,
            ],
            cwd=elsewhere, env={"PYTHONPATH": str(aw.PACKAGE_PARENT)},
            capture_output=True, check=False, timeout=TIMEOUT,
        )
        self.assertEqual(done.returncode, 0)
        self.assertEqual(aw.snapshot(self.space.holder), before)
        self.assertEqual(list(elsewhere.iterdir()), [])

    def test_a_run_loads_no_module_that_reaches_out(self):
        text = HARMFUL["a script"] + "[x](http://127.0.0.1:9)\n"
        self.space.write(NAMED, text)
        done = subprocess.run(
            [sys.executable, "-B", "-c", PROBE, str(self.space.root)],
            cwd=self.space.holder, env={"PYTHONPATH": str(aw.PACKAGE_PARENT)},
            capture_output=True, check=False, timeout=TIMEOUT,
        )
        self.assertEqual(done.stderr, b"")
        # The verdict comes first, and the loaded modules last.
        self.assertEqual(done.stdout.decode("utf-8").splitlines()[-1], "[]")
