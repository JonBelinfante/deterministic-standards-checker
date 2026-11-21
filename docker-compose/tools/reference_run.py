"""The reference run for the schema validator (test strategy, section 4). Run once, outside the suite; the results are
recorded in testdata/reference/ and tests/test_reference.py compares the checker with them.

It needs two third-party packages, which the checker does not use and the suite does not import. Run it with
    make py-reference        (makes docker-compose/.refvenv/, git-ignored, and runs this script and the reference test)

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

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
REFERENCE = os.path.join(ROOT, "testdata", "reference")


def main() -> int:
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
        errors = sorted(validator.iter_errors(document), key=lambda e: (list(e.absolute_path), e.message))
        entries = [{"path": "/" + "/".join(str(p) for p in e.absolute_path), "keyword": e.validator,
                    "message": e.message} for e in errors]
        raw[name] = entries
        paths = [e["path"] for e in entries]
        kept = []
        for e in entries:
            if e["keyword"] == "unevaluatedProperties" and any(p != e["path"] and p.startswith(e["path"] + "/")
                                                                for p in paths):
                continue
            kept.append("" if e["path"] == "/" else e["path"])
        expected[name] = sorted(set(kept))
    versions = {
        "jsonschema": metadata.version("jsonschema"),
        "PyYAML": metadata.version("PyYAML"),
        "validator": "jsonschema Draft202012Validator",
        "schemaSha256": hashlib.sha256(open(os.path.join(ROOT, "composecheck", "data", "compose-spec.json"), "rb").read()).hexdigest(),
    }
    with open(os.path.join(REFERENCE, "official.json"), "w", encoding="utf-8") as f:
        json.dump({"versions": versions, "files": raw}, f, indent=1, sort_keys=True)
        f.write("\n")
    with open(os.path.join(REFERENCE, "expected.json"), "w", encoding="utf-8") as f:
        json.dump({"versions": versions, "failingPaths": expected}, f, indent=1, sort_keys=True)
        f.write("\n")
    print(f"{len(expected)} files recorded")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
