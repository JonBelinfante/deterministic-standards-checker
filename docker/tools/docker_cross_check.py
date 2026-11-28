"""Cross-check with Docker (delivery plan P10-3; test strategy section 7): run `docker buildx build --check` over the sample
corpus and the reference Dockerfiles, record which of Docker's own build checks fire on each file, and compare them with the
rules of this checker that name the same defect.

    python3 -B -m tools.docker_cross_check            run Docker over every file and rewrite corpus/docker-check.json
    python3 -B -m tools.docker_cross_check --report   read corpus/docker-check.json and print the comparison

Run by hand, on a machine that has Docker (it loads each base image's metadata from the registry, so it needs the network).
Nothing is built or run: `--check` only evaluates Docker's build checks. This tool is not part of the checker, is not in the
package whose coverage is held at 100 per cent, and the test suite never runs Docker; a test only reads the recorded file.
"""
import json
import os
import re
import subprocess
import sys
import tempfile

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
RESULT = os.path.join(ROOT, "corpus", "docker-check.json")
WARNING = re.compile(r"^WARNING: (\w+) - ", re.M)

# Docker build check -> the rules of this checker that name the same defect (standard, rule texts).
SAME_DEFECT = {
    "ConsistentInstructionCasing": ["DKF-STRUCT-004"],
    "DuplicateStageName": ["DKF-STAGE-001"],
    "MultipleInstructionsDisallowed": ["DKF-CMD-003"],
    "JSONArgsRecommended": ["DKF-CMD-001"],
    "LegacyKeyValueFormat": ["DKF-ENV-001"],
    "SecretsUsedInArgOrEnv": ["DKF-SEC-001"],
    "InvalidDefaultArgInFrom": ["DKF-BASE-004"],
    "UndefinedArgInFrom": ["DKF-BASE-004"],
    "UndefinedVar": ["DKF-ENV-002"],
    "WorkdirRelativePath": ["DKF-MISC-001"],
}


def files():
    found = []
    for folder, dirs, names in os.walk(os.path.join(ROOT, "corpus")):
        dirs.sort()
        found += [os.path.join(folder, n) for n in sorted(names) if n.endswith(".Dockerfile")]
    comfort = os.path.join(ROOT, "testdata", "comfort")
    found += [os.path.join(comfort, n) for n in sorted(os.listdir(comfort)) if n.endswith(".Dockerfile")]
    return found


def check(path: str, context: str) -> dict:
    done = subprocess.run(["docker", "buildx", "build", "--check", "--progress=plain", "-f", path, context],
                          capture_output=True, text=True, check=False)
    output = done.stdout + done.stderr
    return {"exit": done.returncode, "warnings": sorted(set(WARNING.findall(output))),
            "error": "ERROR:" in output}


def record() -> int:
    results = {}
    with tempfile.TemporaryDirectory() as context:
        for path in files():
            name = os.path.relpath(path, ROOT).replace(os.sep, "/")
            results[name] = check(path, context)
            print(name, results[name]["exit"], ",".join(results[name]["warnings"]), flush=True)
    version = subprocess.run(["docker", "buildx", "version"], capture_output=True, text=True, check=False).stdout.strip()
    with open(RESULT, "w", encoding="utf-8", newline="\n") as f:
        json.dump({"tool": version, "files": results}, f, indent=2, sort_keys=True)
        f.write("\n")
    return 0


def expected_rules() -> dict:
    with open(os.path.join(ROOT, "corpus", "expected.json"), encoding="utf-8") as f:
        return json.load(f)


def compare(data: dict, expected: dict) -> dict:
    """For each Docker check that has a counterpart: the files where only Docker warned and where only this checker did."""
    report = {}
    for docker_rule, ours in SAME_DEFECT.items():
        only_docker, only_ours, both = [], [], []
        for name, result in sorted(data["files"].items()):
            key = name[len("corpus/"):] if name.startswith("corpus/") else None
            if key is not None:
                kind = _agreement(docker_rule in result["warnings"], any(rule in expected.get(key, []) for rule in ours))
                {"both": both, "only_docker": only_docker, "only_ours": only_ours}.get(kind, []).append(key)
        report[docker_rule] = {"ours": ours, "both": both, "only_docker": only_docker, "only_ours": only_ours}
    return report


def _agreement(docker_says: bool, we_say: bool) -> str:
    """`both`, `only_docker`, `only_ours`, or `none`: who reported the defect."""
    if docker_says and we_say:
        return "both"
    if docker_says:
        return "only_docker"
    return "only_ours" if we_say else "none"


def print_report() -> int:
    with open(RESULT, encoding="utf-8") as f:
        data = json.load(f)
    report = compare(data, expected_rules())
    print(data["tool"])
    for docker_rule, found in report.items():
        print(f"\n{docker_rule} <-> {', '.join(found['ours'])}: both {len(found['both'])}, "
              f"only Docker {len(found['only_docker'])}, only this checker {len(found['only_ours'])}")
        for label in ("only_docker", "only_ours"):
            for key in found[label]:
                print(f"   {label.replace('_', ' ')}: {key}")
    extra = sorted({w for r in data["files"].values() for w in r["warnings"]} - set(SAME_DEFECT))
    print("\nDocker checks with no counterpart rule that fired somewhere:", ", ".join(extra) or "none")
    return 0


if __name__ == "__main__":
    sys.exit(print_report() if "--report" in sys.argv[1:] else record())
