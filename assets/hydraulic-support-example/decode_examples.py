#!/usr/bin/env python3
"""Decode base64 parts into the three large example files."""
from pathlib import Path
import base64

ROOT = Path(__file__).resolve().parent
ENC = ROOT / ".encoded"

for name in [
    "workflow_node_manual.md",
    "hydraulic_parameter_extraction_v2.yml",
    "hydraulic_parameter_extraction_v2_full.yml",
]:
    parts = sorted(ENC.glob(f"{name}.*.b64"))
    if not parts:
        print("missing", name)
        continue
    data = "".join(p.read_text() for p in parts)
    out = ROOT / name
    out.write_bytes(base64.b64decode(data))
    print("wrote", out.name, out.stat().st_size, "bytes from", len(parts), "parts")
