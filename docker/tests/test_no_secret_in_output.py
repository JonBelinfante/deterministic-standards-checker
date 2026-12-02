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
import tempfile
import unittest
from pathlib import Path

from dockerfilecheck import cli

MARK = "S3NTINEL-7731-DO-NOT-ECHO"

FILE = f"""# syntax=docker/dockerfile:1
ARG IMAGE=python:{MARK}
ARG BASE_TOKEN={MARK}
FROM ${{IMAGE}} AS build
ARG UNDECLARED
ENV DB_PASSWORD={MARK}
ENV API_KEY {MARK}
ENV PLAIN={MARK}
LABEL tier="{MARK}" maintainer="{MARK}"
WORKDIR {MARK}
COPY .env {MARK}
COPY . {MARK}
COPY --from={MARK} /a /b
ADD https://user:{MARK}@example.com/x.zip {MARK}
EXPOSE 22 {MARK}
USER root
RUN git clone https://deploy:{MARK}@example.com/lib.git /opt/lib \\
 && curl -k -H "Authorization: Bearer {MARK}" -H "X-Api-Key: {MARK}" https://example.com/{MARK} -o /x \\
 && mysql -p{MARK} -e "select 1" \\
 && deploy --password={MARK} API_TOKEN={MARK} \\
 && echo root:{MARK} | chpasswd \\
 && chmod 777 /{MARK} \\
 && eval {MARK} && sudo {MARK} && cd /{MARK}
RUN for f in {MARK}; do echo $f; done
RUN <<EOF
echo {MARK}
EOF
RUN pip install --trusted-host {MARK} {MARK} && npm install --registry {MARK} && apk add {MARK} && go get {MARK}
RUN apt-get install -y {MARK}
ENV GIT_SSL_NO_VERIFY={MARK}
HEALTHCHECK CMD check --token={MARK} || true
CMD ["sh", "-c", "run --secret={MARK}"]
ENTRYPOINT run {MARK}
FROM ${{UNSET}}:{MARK} AS build
COPY --from=nothing /x /y
COPY . app
USER root
ONBUILD RUN echo {MARK}
"""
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
        _, out, _ = self.run_cli(FILE, "text")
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
            _, out, _ = self.run_cli(text, "text")
            self.assertIn("DKF-STRUCT-001", out)


if __name__ == "__main__":
    unittest.main()
