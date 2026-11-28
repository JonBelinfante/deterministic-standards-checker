"""The reference run for the schema validator (test strategy, section 4). Run once, outside the suite; the results are
recorded in testdata/reference/ and tests/test_reference.py compares the checker with them.

It needs two third-party packages, which the checker does not use and the suite does not import. Run it with
    make py-reference        (makes docker-compose/.refvenv/, git-ignored, and runs this script and the reference test)

The recorded results state a digest of their inputs (the schema and the invalid files). `--current` compares it with the
inputs now, using the standard library only: the same inputs and the pinned packages give the same results, so a rerun is
needed only when the digest differs, and `make py-reference` reruns only then. The reference test checks the digest too.

It applies the official JSON Schema validator (draft 2020-12) to the pinned Compose schema, to each file in
testdata/reference/invalid/, and writes:
    testdata/reference/official.json   every error the official validator reports (path, keyword, message)
    testdata/reference/expected.json   the failing paths, after the normalisation below

Normalisation (both are reported in expected.json's header, and each is about where an error is reported, not whether a
file is invalid):
  1. An unknown key or a duplicate item is reported by the checker at the key or item. The official validator reports
     the object or array that holds it. The checker's path is taken to the holding object or array.
  2. The official validator also reports `unevaluatedProperties` on a service whenever a key inside it is wrong, because
     annotations from a failing branch are discarded. The checker reports only the wrong key. Such an error is dropped
     when another error lies inside its object.
"""
import glob
import hashlib
import json
import os
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
REFERENCE = os.path.join(ROOT, "testdata", "reference")


def inputs_sha256() -> str:
    """One digest over the schema and every invalid file (names and bytes, in sorted order)."""
    digest = hashlib.sha256()
    for path in [os.path.join(ROOT, "composecheck", "data", "compose-spec.json")] + sorted(glob.glob(os.path.join(REFERENCE, "invalid", "*.yaml"))):
        with open(path, "rb") as f:
            digest.update(os.path.relpath(path, ROOT).replace(os.sep, "/").encode() + b"\0" + f.read() + b"\0")
    return digest.hexdigest()


def recorded_inputs_sha256() -> str:
    with open(os.path.join(REFERENCE, "expected.json"), encoding="utf-8") as f:
        return json.load(f)["versions"].get("inputsSha256", "")


def main(argv: list) -> int:
    if argv == ["--current"]:
        current = recorded_inputs_sha256() == inputs_sha256()
        print("the recorded official results match the schema and the invalid files" if current else
              "the recorded official results are out of date: the schema or an invalid file changed")
        return 0 if current else 1
    import jsonschema
    import yaml
    import importlib.metadata as metadata

    with open(os.path.join(ROOT, "composecheck", "data", "compose-spec.json"), encoding="utf-8") as f:
        schema = json.load(f)
    validator = jsonschema.Draft202012Validator(schema)
    raw, expected = {}, {}
    for path in sorted(glob.glob(os.path.join(REFERENCE, "invalid", "*.yaml"))):
        name = os.path.basename(path)
        with open(path, encoding="utf-8") as f:
            document = yaml.safe_load(f)
        raw[name], expected[name] = _errors_of(validator, document)
    versions = {
        "jsonschema": metadata.version("jsonschema"),
        "PyYAML": metadata.version("PyYAML"),
        "validator": "jsonschema Draft202012Validator",
        "schemaSha256": hashlib.sha256(open(os.path.join(ROOT, "composecheck", "data", "compose-spec.json"), "rb").read()).hexdigest(),
        "inputsSha256": inputs_sha256(),
    }
    _record(versions, raw, expected)
    print(f"{len(expected)} files recorded")
    return 0


def _errors_of(validator, document) -> tuple:
    """(every error the official validator reports for a document, the failing paths after the normalisation)."""
    errors = sorted(validator.iter_errors(document), key=lambda e: (list(e.absolute_path), e.message))
    entries = [{"path": "/" + "/".join(str(p) for p in e.absolute_path), "keyword": e.validator,
                "message": e.message} for e in errors]
    paths = [e["path"] for e in entries]
    kept = ["" if e["path"] == "/" else e["path"] for e in entries if not _subsumed(e, paths)]
    return entries, sorted(set(kept))


def _subsumed(entry: dict, paths: list) -> bool:
    """An `unevaluatedProperties` error is dropped when another error lies inside its object."""
    return entry["keyword"] == "unevaluatedProperties" and any(
        p != entry["path"] and p.startswith(entry["path"] + "/") for p in paths)


def _record(versions: dict, raw: dict, expected: dict) -> None:
    with open(os.path.join(REFERENCE, "official.json"), "w", encoding="utf-8") as f:
        json.dump({"versions": versions, "files": raw}, f, indent=1, sort_keys=True)
        f.write("\n")
    with open(os.path.join(REFERENCE, "expected.json"), "w", encoding="utf-8") as f:
        json.dump({"versions": versions, "failingPaths": expected}, f, indent=1, sort_keys=True)
        f.write("\n")


if __name__ == "__main__":
    raise SystemExit(main(sys.argv[1:]))
