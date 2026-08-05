#!/usr/bin/env python3
"""Parse a Dify workflow DSL YAML and check basic graph integrity."""
from __future__ import annotations
import sys
from pathlib import Path
try:
    import yaml
except ImportError:
    print("ERROR: PyYAML required")
    sys.exit(2)

def main(path: str) -> int:
    p = Path(path)
    if not p.is_file():
        print(f"ERROR: file not found: {path}")
        return 1
    try:
        data = yaml.safe_load(p.read_text(encoding="utf-8"))
    except Exception as e:
        print(f"ERROR: YAML parse failed: {e}")
        return 1
    if not isinstance(data, dict):
        print("ERROR: root must be a mapping")
        return 1
    app = data.get("app") or {}
    print(f"app.name={app.get('name')!r} mode={app.get('mode')!r} version={data.get('version')!r}")
    graph = (data.get("workflow") or {}).get("graph") or {}
    nodes = graph.get("nodes") or []
    edges = graph.get("edges") or []
    print(f"nodes={len(nodes)} edges={len(edges)}")
    ids = set()
    for n in nodes:
        ids.add(n.get("id"))
        d = n.get("data") or {}
        print(f"  {n.get('id')}: data.type={d.get('type')} wrapper={n.get('type')}")
    missing = []
    for e in edges:
        s, t = e.get("source"), e.get("target")
        if s not in ids and not str(s).endswith("start"):
            missing.append(("source", s, e.get("id")))
        if t not in ids:
            missing.append(("target", t, e.get("id")))
    if missing:
        print("ERROR: missing edge endpoints:")
        for kind, ref, eid in missing:
            print(f"  {kind}={ref!r} edge={eid!r}")
        return 1
    for n in nodes:
        d = n.get("data") or {}
        if d.get("type") == "iteration-start" and n.get("type") != "custom-iteration-start":
            print(f"WARN: iteration-start {n.get('id')} wrapper should be custom-iteration-start")
        if d.get("type") == "llm" and "context" not in d:
            print(f"WARN: llm {n.get('id')} missing context")
    print("OK: structure checks passed")
    return 0

if __name__ == "__main__":
    if len(sys.argv) != 2:
        print(f"Usage: {sys.argv[0]} workflow.yml")
        sys.exit(2)
    sys.exit(main(sys.argv[1]))
