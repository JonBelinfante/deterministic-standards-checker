# python-kind: test
"""A finding names things and facts, never a value.

It names the instruction, the variable, the flag or the fact (design
section 6; the security review of 21 November 2026).

The verdict goes to terminals, CI logs, the plugin hook (and so to the
model) and stored JSON. A secret that sits in a Dockerfile must never be
printed back. The test plants one marker in every kind of value
position, runs the whole checker, and requires that the marker appears
in no output: text, JSON or standard error.
"""
import io
from pathlib import Path
import tempfile
import unittest

from dockerfilecheck import cli

MARK = "S3NTINEL-7731-DO-NOT-ECHO"

FILE = (
    "# syntax=docker/dockerfile:1\n"
    f"ARG IMAGE=python:{MARK}\n"
    f"ARG BASE_TOKEN={MARK}\n"
    f"FROM ${{IMAGE}} AS build\n"
    "ARG UNDECLARED\n"
    f"ENV DB_PASSWORD={MARK}\n"
    f"ENV API_KEY {MARK}\n"
    f"ENV PLAIN={MARK}\n"
    f'LABEL tier="{MARK}" maintainer="{MARK}"\n'
    f"WORKDIR {MARK}\n"
    f"COPY .env {MARK}\n"
    f"COPY . {MARK}\n"
    f"COPY --from={MARK} /a /b\n"
    f"ADD https://user:{MARK}@example.com/x.zip {MARK}\n"
    f"EXPOSE 22 {MARK}\n"
    "USER root\n"
    f"RUN git clone https://deploy:{MARK}@example.com/lib.git /opt/lib \\\n"
    f' && curl -k -H "Authorization: Bearer {MARK}" -H "X-Api-Key: {MARK}" '
    f"https://example.com/{MARK} -o /x \\\n"
    f' && mysql -p{MARK} -e "select 1" \\\n'
    f" && deploy --password={MARK} API_TOKEN={MARK} \\\n"
    f" && echo root:{MARK} | chpasswd \\\n"
    f" && chmod 777 /{MARK} \\\n"
    f" && eval {MARK} && sudo {MARK} && cd /{MARK}\n"
    f"RUN for f in {MARK}; do echo $f; done\n"
    "RUN <<EOF\n"
    f"echo {MARK}\n"
    "EOF\n"
    f"RUN pip install --trusted-host {MARK} {MARK} && npm install --registry "
    f"{MARK} && apk add {MARK} && go get {MARK}\n"
    f"RUN apt-get install -y {MARK}\n"
    f"ENV GIT_SSL_NO_VERIFY={MARK}\n"
    f"HEALTHCHECK CMD check --token={MARK} || true\n"
    f'CMD ["sh", "-c", "run --secret={MARK}"]\n'
    f"ENTRYPOINT run {MARK}\n"
    f"FROM ${{UNSET}}:{MARK} AS build\n"
    "COPY --from=nothing /x /y\n"
    "COPY . app\n"
    "USER root\n"
    f"ONBUILD RUN echo {MARK}\n"
)
BROKEN = f"{MARK} --token={MARK}\nFROM a\n"
BROKEN_HEREDOC = f"FROM a\nRUN <<EOF\n{MARK}\n"
BROKEN_CONTINUATION = f"FROM a\nRUN echo {MARK} \\\n"


class NothingSecretIsEchoed(unittest.TestCase):
    def run_cli(self, text, fmt):
        with tempfile.TemporaryDirectory() as folder:
            (Path(folder) / "a.Dockerfile").write_text(text, encoding="utf-8")
            out, err = io.StringIO(), io.StringIO()
            code = cli.main(
                ["check", "--root", folder, "--format", fmt, "a.Dockerfile"],
                out=out,
                err=err,
            )
        return code, out.getvalue(), err.getvalue()

    def test_text_output_never_carries_a_value(self):
        for text in (FILE, BROKEN, BROKEN_HEREDOC, BROKEN_CONTINUATION):
            with self.subTest(text=text[:20]):
                code, out, err = self.run_cli(text, "text")
                self.assertEqual(code, 1)
                self.assertNotIn(MARK, out)
                self.assertNotIn(MARK, err)

    def test_json_output_never_carries_a_value(self):
        for text in (FILE, BROKEN, BROKEN_HEREDOC, BROKEN_CONTINUATION):
            with self.subTest(text=text[:20]):
                code, out, err = self.run_cli(text, "json")
                self.assertEqual(code, 1)
                self.assertNotIn(MARK, out)
                self.assertNotIn(MARK, err)

    def test_the_file_does_get_findings_so_the_test_means_something(self):
        out = self.run_cli(FILE, "text")[1]
        for rule in (
            "BASE-003",
            "BASE-004",
            "STAGE-001",
            "STAGE-002",
            "USER-002",
            "CMD-001",
            "CMD-002",
            "PKG-004",
            "PKG-005",
            "PKG-006",
            "PKG-007",
            "COPY-002",
            "COPY-003",
            "RUN-001",
            "RUN-002",
            "RUN-003",
            "RUN-005",
            "RUN-006",
            "RUN-007",
            "SEC-001",
            "SEC-002",
            "SEC-003",
            "SEC-004",
            "SEC-005",
            "SEC-006",
            "HLTH-001",
            "ENV-001",
            "MODE-001",
            "MISC-001",
            "MISC-002",
            "MISC-003",
            "STRUCT-006",
        ):
            self.assertIn("DKF-" + rule, out)

    def test_each_unreadable_file_fails_under_struct_001(self):
        for text in (BROKEN, BROKEN_HEREDOC, BROKEN_CONTINUATION):
            out = self.run_cli(text, "text")[1]
            self.assertIn("DKF-STRUCT-001", out)
