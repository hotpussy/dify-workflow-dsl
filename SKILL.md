---
name: dify-workflow-dsl
description: Create import-ready Dify Workflow/Chatflow DSL YAML and matching node config manuals. Use when the user asks for Dify workflow YAML, DSL export/import, hydraulic or business workflow migration to Dify, node configuration docs, or Dify 1.14/1.15 graph nodes including iteration, LLM, code, HTTP, document-extractor.
---

# Dify Workflow DSL

Produce **import-ready** Dify App DSL YAML (Workflow mode) plus optional node configuration manuals. Target Dify **1.14.x** with DSL `version: '0.1.5'` unless the user specifies otherwise.

## When to use

- Migrate LangChain or custom Python pipelines into Dify
- Generate or repair workflow.yml for Import DSL
- Document each node (inputs, outputs, prompts, HTTP contracts)
- Build graphs with Iteration, LLM, Code, HTTP, Document Extractor

## Hard rules (import success)

1. Confirm Dify version before generating. 1.14.x uses `version: '0.1.5'`. Do not invent unsupported top-level keys.
2. Prefer **numeric string node IDs** (e.g. `'100001'`).
3. Node wrapper is `type: custom` for almost all nodes. Iteration-start wrapper must be `type: custom-iteration-start`.
4. `data.type` is the runtime kind — start, end, llm, code, http-request, document-extractor, iteration, iteration-start, if-else, variable-aggregator, etc.
5. Every edge needs source, target, sourceHandle, targetHandle, type custom, and data.sourceType / data.targetType.
6. Inside Iteration set isInIteration true, iteration_id, parentId on children. Edges need data.iteration_id and zIndex 1002.
7. Iteration node must set start_node_id to `{iterationId}start`, plus iterator_selector, output_selector, output_type.
8. LLM nodes always include `context` with enabled false and variable_selector empty list when unused.
9. Code nodes use Python3 `def main(...):` returning a dict whose keys match outputs.
10. Prompt variable refs use `{{#nodeId.field#}}`.
11. Never hardcode API secrets. Use environment_variables or placeholders.
12. After writing YAML, parse with PyYAML and verify every edge endpoint exists.
13. Prefer a linear smoke-test graph first if full graphs previously failed import (400 on apps/imports).

## Authoring steps

1. Clarify mode (workflow vs advanced-chat), inputs, outputs, external APIs.
2. Sketch nodes and edges (Start to End).
3. Generate YAML with app, kind app, version, workflow.graph.nodes and edges.
4. Validate parse and connectivity. Quote flow-map types like `'array[string]'`. Quote every value_selector item.
5. Deliver under /home/workdir/artifacts/. Optionally write a manual under docs/.
6. Tell user post-import steps — replace LLM model/provider, set env vars, verify Iteration inner edges.

## Minimal safe graph (smoke test)

```
start → document-extractor → code(normalize)
  → http-request → llm → code → http-request → end
```

## Full document-extraction pattern

```
start → document-extractor → code(normalize)
  → HTTP(meta A) → HTTP(meta B)
  → LLM(detect) → LLM(split sections)
  → code(prepare batches)
  → iteration
       ├ iteration-start → LLM(extract) → code(parse)
  → code(merge) → LLM(validate) → code(apply)
  → HTTP(bulk) → LLM(report) → end
```

Batch size 50–100. Pass per-section text into extract to reduce tokens. Validate before bulk insert.

## Common import failures

| Symptom | Likely cause | Fix |
|---------|--------------|-----|
| 400 on apps/imports | Invalid node or YAML | Simplify graph; fix value_selector quotes |
| React error 130 after import | Partial/broken graph | Delete app; reimport fixed DSL |
| 502 system-features | Dify backend down | Restart api/worker containers first |
| Iteration empty inside | Wrong start wrapper or start_node_id | custom-iteration-start; id `{parent}start` |

## Node config manual

When the user asks for manuals or node docs, write Markdown covering overall flow, env vars, node table, per-node I/O, backend API examples, import checklist, and ASCII diagram. See references/manual-template.md.

## Bundled resources

- references/dsl-structure.md — field checklist
- references/iteration.md — iteration wiring
- references/manual-template.md — manual outline
- assets/minimal-workflow.yml — smallest skeleton
- assets/hydraulic-support-example/ — hydraulic support parameter extraction sample (linear DSL, full DSL, manual)
- scripts/validate_dsl_yaml.py — parse and connectivity check

When the user needs a concrete enterprise document-extraction example, adapt files under assets/hydraulic-support-example/ rather than inventing from scratch.

```bash
python3 scripts/validate_dsl_yaml.py /path/to/workflow.yml
```

## Delivery checklist

- YAML parses
- All edge endpoints exist; Start and End reachable
- LLM models marked as placeholders with replace instructions
- Env vars documented
- Manual node IDs match the YAML
- Reply in the user language for post-import steps
