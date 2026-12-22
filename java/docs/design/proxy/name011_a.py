"""NAME-011 batch A: overall and per repository. Throwaway."""
import importlib.util
import os

_spec = importlib.util.spec_from_file_location(
    "name011_core", os.path.join(os.path.dirname(os.path.abspath(__file__)), "name011_core.py"))
_n = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(_n)

DETECTORS = {
    "JAV-NAME-011": _n.make(lambda w: True),
    "JAV-NAME-011-petclinic": _n.make(lambda w: True, repo="petclinic"),
    "JAV-NAME-011-jsoup": _n.make(lambda w: True, repo="jsoup"),
    "JAV-NAME-011-langchain4j": _n.make(lambda w: True, repo="langchain4j"),
    "JAV-NAME-011-tomcat": _n.make(lambda w: True, repo="tomcat"),
}
