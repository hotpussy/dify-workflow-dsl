# Dify Workflow DSL structure (1.14.x)

## Top level

```yaml
app:
  name: string
  description: string
  mode: workflow
  icon: string
  icon_background: '#E8F5E9'
  use_icon_as_answer_icon: false
kind: app
version: '0.1.5'
workflow:
  conversation_variables: []
  environment_variables: []
  features: {}
  graph:
    edges: []
    nodes: []
    viewport: { x: 0, y: 0, zoom: 0.5 }
```

## Edge

```yaml
- data:
    isInIteration: false
    sourceType: start
    targetType: code
  id: e-100001-100002
  source: '100001'
  sourceHandle: source
  target: '100002'
  targetHandle: target
  type: custom
  zIndex: 0
```

## Node rules

- Wrapper type is usually `custom`; iteration-start uses `custom-iteration-start`.
- Runtime kind is `data.type`.
- LLM must include `context` object.
- Code uses `def main(...):` and outputs map.
- Quote every `value_selector` item and flow types like `'array[string]'`.
