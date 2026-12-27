"""Part 2 proxy test: LAMBDA-005 chains longer than 3 calls (sampled), and the longest chains per repository. Throwaway."""
import importlib.util
import os

_spec = importlib.util.spec_from_file_location(
    "part2_core", os.path.join(os.path.dirname(os.path.abspath(__file__)), "part2_core.py"))
P = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(P)

KEYS = ["LAMBDA-005-gt-3"] + ["LAMBDA-005-" + r for r in P.REPOS]
P.reg("LAMBDA-005-ctl-allchains-tomcat", lambda c: [p for p, n in P._chains_cached(c)], repo="tomcat")
P.reg("LAMBDA-005-ctl-allchains-jsoup", lambda c: [p for p, n in P._chains_cached(c)], repo="jsoup")
P.reg("LAMBDA-005-ctl-allchains-langchain4j", lambda c: [p for p, n in P._chains_cached(c)], repo="langchain4j")
P.reg("LAMBDA-005-ctl-allchains-petclinic", lambda c: [p for p, n in P._chains_cached(c)], repo="petclinic")
DETECTORS = {k: P.ALL[k] for k in ["LAMBDA-005-gt-3", "LAMBDA-005-ctl-allchains-tomcat", "LAMBDA-005-ctl-allchains-jsoup",
                                   "LAMBDA-005-ctl-allchains-langchain4j", "LAMBDA-005-ctl-allchains-petclinic"]}
