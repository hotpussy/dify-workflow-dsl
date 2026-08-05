# 大文件样例说明

以下文件体积较大，若仓库中暂未包含完整内容，请从本地 skill 目录拷贝后推送：

```bash
# 克隆本仓库
git clone https://github.com/hotpussy/dify-workflow-dsl.git
cd dify-workflow-dsl

# 从本地 Grok skill 目录拷贝（路径按你的环境调整）
cp ~/.grok/skills/dify-workflow-dsl/assets/hydraulic-support-example/hydraulic_parameter_extraction_v2.yml \
   assets/hydraulic-support-example/
cp ~/.grok/skills/dify-workflow-dsl/assets/hydraulic-support-example/hydraulic_parameter_extraction_v2_full.yml \
   assets/hydraulic-support-example/
cp ~/.grok/skills/dify-workflow-dsl/assets/hydraulic-support-example/workflow_node_manual.md \
   assets/hydraulic-support-example/

git add assets/hydraulic-support-example/
git commit -m "feat: add hydraulic support full DSL examples and manual"
git push
```

本地文件位于：

- `hydraulic_parameter_extraction_v2.yml` (~21KB，线性可导入版)
- `hydraulic_parameter_extraction_v2_full.yml` (~40KB，全量 Iteration 版)
- `workflow_node_manual.md` (~16KB，节点说明书)
