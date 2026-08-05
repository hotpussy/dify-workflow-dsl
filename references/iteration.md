# Iteration node wiring

## Parent

- data.type: iteration
- start_node_id: `{id}start` e.g. 100100start
- iterator_selector / output_selector / output_type
- error_handle_mode: continue-on-error
- is_parallel: false for first import

## Start child

- id: 100100start
- parentId: '100100'
- data.type: iteration-start
- wrapper type: **custom-iteration-start** (required)

## Inner nodes

- parentId, isInIteration true, iteration_id
- zIndex 1002

## Item in prompts

`{{#100100.item.fieldName#}}`
