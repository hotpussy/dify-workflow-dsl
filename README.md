# dify-workflow-dsl

Grok / Agent **Skill**：生成可导入的 Dify Workflow DSL（YAML），并配套节点配置与功能说明书。

面向 **Dify 1.14.x**（DSL `version: 0.1.5`）。

## 安装到 Agent Skills 目录

```bash
git clone https://github.com/hotpussy/dify-workflow-dsl.git ~/.grok/skills/dify-workflow-dsl
```

目录名必须为 `dify-workflow-dsl`，且与 `SKILL.md` 中 `name` 一致。

## 触发示例

- 「生成一个 Dify workflow DSL」
- 「把 LangChain 提取流程迁到 Dify」
- 「写节点配置与功能说明书」

## 目录

```
SKILL.md
scripts/validate_dsl_yaml.py
references/
assets/minimal-workflow.yml
assets/hydraulic-support-example/   # 液压支架全量样例
```

## 校验 DSL

```bash
python3 scripts/validate_dsl_yaml.py assets/minimal-workflow.yml
```

## 样例

`assets/hydraulic-support-example/` 含线性版、全量版 DSL 与说明书。导入 Dify 后请替换 LLM 模型并配置 `API_BASE_URL`。
