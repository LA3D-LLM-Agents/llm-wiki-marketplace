#!/usr/bin/env python3
"""Check that every link in a frontmatter edge field becomes an edge.

A field may list its targets as a YAML list or pack them into one string
("[[A]], [[B]]"). Both are legal and both must give the same edges: a string
that kept only its first link lost 61% of one wiki's declared edges.

Run with the pipeline's own interpreter (it needs PyYAML):

    ~/.llm-wiki-kg/venv/bin/python test-edge-values.py
"""
import importlib.util
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
spec = importlib.util.spec_from_file_location("converter", HERE / "wiki-to-jsonld.py")
converter = importlib.util.module_from_spec(spec)
spec.loader.exec_module(converter)


def targets(value, title_uri_map=None):
    refs = converter.process_edge_value(value, title_uri_map)
    if refs is None:
        return []
    return [ref["@id"] for ref in (refs if isinstance(refs, list) else [refs])]


CASES = [
    # (description, value, expected targets)
    ("three wikilinks in one string", "[[A]], [[B]], [[C]]", ["A", "B", "C"]),
    ("the same three as a list", ["[[A]]", "[[B]]", "[[C]]"], ["A", "B", "C"]),
    ("display text, fragment and .md are stripped per link",
     "[[A|shown]] and [[B#part]]; [[C.md]]", ["A", "B", "C"]),
    ("wikilink then GitHub-wiki link", "[[A]], [Shown](B)", ["A", "B"]),
    ("GitHub-wiki link then wikilink keeps written order", "[Shown](B), [[A]]", ["B", "A"]),
    ("a list item holding two links", ["[[A]], [[B]]", "[[C]]"], ["A", "B", "C"]),
    ("one wikilink", "[[A]]", ["A"]),
    ("one GitHub-wiki link", "[Shown](A.md#part)", ["A"]),
    ("an external link is not an edge", "[site](https://example.org)", []),
    ("plain text is not an edge", "no links here", []),
    ("empty string", "", []),
    ("non-string list items are skipped", ["[[A]]", 7, "text"], ["A"]),
]

failures = 0
for description, value, expected in CASES:
    got = targets(value)
    if got != expected:
        failures += 1
        print(f"FAIL {description}: {value!r} gave {got}, expected {expected}")
    else:
        print(f"ok   {description}")

# One link stays a single ref, not a one-item list, as callers have always seen.
single = converter.process_edge_value("[[A]]")
if single != {"@id": "A"}:
    failures += 1
    print(f"FAIL one link should stay a single ref, got {single!r}")
else:
    print("ok   one link stays a single ref")

# Each link in a string is resolved through the title map, not only the first.
mapped = targets("[[A]], [[B]]", {"A": "urn:a", "B": "urn:b"})
if mapped != ["urn:a", "urn:b"]:
    failures += 1
    print(f"FAIL title map applied per link, got {mapped}")
else:
    print("ok   title map applied per link")

print(f"\n{'FAILED' if failures else 'passed'}: {failures} failing")
sys.exit(1 if failures else 0)
