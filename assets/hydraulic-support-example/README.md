# 液压支架技术协议参数提取 — Dify 样例

面向 Dify 1.14.x 的煤矿液压支架技术协议 AI 参数提取工作流。

## 文件

| 文件 | 说明 |
|------|------|
| hydraulic_parameter_extraction_v2.yml | 线性工程测试版（无 Iteration，导入最稳） |
| hydraulic_parameter_extraction_v2_full.yml | 全量版（架型识别、章节拆分、分批 Iteration、校验、入库、报告） |
| workflow_node_manual.md | 与全量版对应的节点配置与功能说明书 |

## 使用顺序

1. 先导入线性版验证基础链路
2. 再导入全量版
3. 将 LLM 节点模型改为本环境已配置模型
4. 设置环境变量 API_BASE_URL
5. 对照说明书对接后端接口

## 后端最小接口

- GET /api/v1/frame-types
- GET /api/v1/parameter-definitions?is_active=1
- POST /api/v1/parameter-values/bulk
