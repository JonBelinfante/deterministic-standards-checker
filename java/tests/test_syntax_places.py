# python-kind: test
"""The places a snippet of the grammar test stands in.

Each place is a wrapper with one `{}` where the snippet goes, so that a
snippet of any production can be parsed as a whole file.
"""

WRAPS = {
    "file": "{}\n",
    "member": "class A {{ {} }}\n",
    "statement": "class A {{ void f() {{ {} }} }}\n",
    "expression": "class A {{ Object o = {}; }}\n",
    "type": "class A {{ {} v; }}\n",
}

FILE, MEMBER, STATEMENT, EXPRESSION, TYPE = (
    "file",
    "member",
    "statement",
    "expression",
    "type",
)
