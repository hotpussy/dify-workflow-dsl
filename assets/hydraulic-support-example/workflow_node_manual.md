# 液压支架参数提取 V2 — 节点配置与功能说明书

| 项目 | 说明 |
|------|------|
| 适用 DSL | `hydraulic_parameter_extraction_v2_full.yml` |
| Dify 版本 | 1.14.2 |
| 应用模式 | Workflow（工作流） |
| 文档版本 | V2.0 Full |
| 更新日期 | 2026-08-05 |

---

## 1. 总体说明

### 1.1 业务目标

将煤矿液压支架**技术协议**（Word/PDF）自动解析，识别文档中的架型，按架型分批从参数模板中提取参数值，经 AI 校验后批量写入业务库，并生成提取报告。

### 1.2 端到端流程

```
上传文档
  → 文档解析 / 标准化
  → 拉取架型列表 + 参数定义（HTTP）
  → AI 识别架型
  → AI 按架型拆分章节
  → 生成提取批次
  → 分批循环提取参数（Iteration）
  → 合并结果
  → AI 校验
  → 批量入库
  → AI 生成报告
  → 结束
```

### 1.3 环境变量

| 变量名 | 类型 | 必填 | 说明 | 示例 |
|--------|------|------|------|------|
| `API_BASE_URL` | string | 是 | 业务后端 API 根地址 | `http://host.docker.internal:8000` |

导入后请在工作流「环境变量」中修改为实际地址。

### 1.4 启动输入（Start 节点）

| 变量 | 类型 | 必填 | 说明 |
|------|------|------|------|
| `files` | file-list | 是 | 技术协议文件，支持 `.docx` / `.doc` / `.pdf` |
| `project_no` | text | 否 | 项目编号，入库关联用 |
| `original_filename` | text | 否 | 原始文件名；不填则用 `uploaded_document` |

---

## 2. 节点一览

| 序号 | 节点 ID | 标题 | 类型 | 作用 |
|------|---------|------|------|------|
| 1 | 100001 | 开始 | start | 接收文件与项目信息 |
| 2 | 100002 | 文档解析 | document-extractor | Word/PDF → 文本 |
| 3 | 100003 | 文档标准化 | code | 清洗、截断、输出元数据 |
| 4 | 100004 | 获取架型列表 | http-request | GET 架型定义 |
| 5 | 100005 | 获取参数定义 | http-request | GET 参数模板 |
| 6 | 100006 | AI识别架型 | llm | 从候选中识别文档架型 |
| 7 | 100007 | AI拆分章节 | llm | 按架型切分正文 |
| 8 | 100008 | 准备提取批次 | code | 组装 Iteration 输入 |
| 9 | 100100 | 分批参数提取 | iteration | 按批循环 |
| 9.1 | 100100start | （迭代起点） | iteration-start | Iteration 内部起点 |
| 9.2 | 100101 | AI参数提取 | llm | 单批查值 |
| 9.3 | 100102 | 解析提取结果 | code | JSON → definition_id |
| 10 | 100200 | 合并结果 | code | 汇总各批结果 |
| 11 | 100201 | AI参数校验 | llm | 纠幻觉 / 格式 |
| 12 | 100202 | 应用校验结果 | code | 生成最终入库 payload |
| 13 | 100203 | 批量入库 | http-request | POST bulk |
| 14 | 100204 | AI生成报告 | llm | Markdown 报告 |
| 15 | 100205 | 结束 | end | 输出报告与统计 |

---

## 3. 节点详细配置

### 3.1 开始（100001）

**类型：** start  

**功能：** 工作流入口，接收用户上传的技术协议与项目元数据。

**配置要点：**
- 开启文件上传，类型为 document
- 允许扩展名：`.docx` `.doc` `.pdf`
- 支持 local_file / remote_url

**输出变量：**
- `files`：文件列表
- `project_no`：项目编号
- `original_filename`：原始文件名

---

### 3.2 文档解析（100002）

**类型：** document-extractor  

**功能：** 使用 Dify 内置文档提取能力，将 Word/PDF 转为纯文本（含表格内容）。

**配置要点：**
| 项 | 值 |
|----|-----|
| 输入 | `{{#100001.files#}}` |
| is_array_file | true（支持多文件列表） |

**输出：**
- `text`：提取出的全文（字符串或字符串数组）

**说明：** 扫描件 PDF 依赖 OCR 能力；纯图片型 PDF 可能提取为空，需后续扩展 OCR 节点。

---

### 3.3 文档标准化（100003）

**类型：** code（Python3）  

**功能：**
1. 将提取结果统一为单一字符串
2. 压缩多余空行
3. 超长截断（默认 100000 字符），防止后续 LLM 爆 Token
4. 透传项目编号、文件名

**输入：**

| 变量 | 来源 |
|------|------|
| text | 100002.text |
| project_no | 100001.project_no |
| original_filename | 100001.original_filename |

**输出：**

| 变量 | 类型 | 说明 |
|------|------|------|
| full_text | string | 标准化后的全文 |
| char_count | number | 字符数 |
| truncated | boolean | 是否被截断 |
| project_no | string | 项目编号 |
| original_filename | string | 文件名 |

---

### 3.4 获取架型列表（100004）

**类型：** http-request  

**功能：** 从业务后端拉取全部架型（含「通用」）。

| 项 | 值 |
|----|-----|
| Method | GET |
| URL | `{{#env.API_BASE_URL#}}/api/v1/frame-types` |
| Auth | no-auth（可按实际改为 API Key） |

**期望响应（JSON 数组或带 data 包装）：**

```json
[
  {"id": 1, "type_name": "通用参数", "is_common": 1},
  {"id": 2, "type_name": "中部支架", "is_common": 0},
  {"id": 3, "type_name": "端头支架", "is_common": 0}
]
```

**输出：** `body`（响应体字符串）

---

### 3.5 获取参数定义（100005）

**类型：** http-request  

**功能：** 拉取全部激活的参数定义模板（约数千条）。

| 项 | 值 |
|----|-----|
| Method | GET |
| URL | `{{#env.API_BASE_URL#}}/api/v1/parameter-definitions?is_active=1` |

**期望响应：**

```json
[
  {
    "id": 101,
    "frame_type": "1",
    "level_1": "结构参数",
    "level_2": "中心距",
    "level_3": "",
    "param_name": "中心距"
  }
]
```

**约定：** `frame_type` 存的是 `frame_types.id` 的字符串形式。

**输出：** `body`

---

### 3.6 AI识别架型（100006）

**类型：** llm  

**功能：** 在候选架型中，语义判断本文档实际涉及哪些架型。

**模型配置（导入后请改为本环境模型）：**

| 项 | 默认占位 |
|----|----------|
| Provider | openai |
| Model | gpt-4o-mini |
| Temperature | 0.2 |
| Mode | chat |

**Prompt 要点：**
- System：架型匹配规则（基本支架→中部支架、两架一组、整体式、横式等）
- User：候选架型 `{{#100004.body#}}` + 全文 `{{#100003.full_text#}}`

**期望输出：** 仅 JSON 数组，例如：

```json
["中部支架", "端头支架"]
```

**输出：** `text`

---

### 3.7 AI拆分章节（100007）

**类型：** llm  

**功能：** 按已识别架型，从全文中拆出各架型相关段落，并单独保留「通用」段落。后续提取只看对应章节，显著降低 Token。

**模型：** Temperature 0.1（与识别节点同模型族，导入后自行切换）

**期望输出：**

```json
{
  "通用": "...",
  "中部支架": "...",
  "端头支架": "..."
}
```

**输入：** 识别结果 `{{#100006.text#}}` + 全文 `{{#100003.full_text#}}`  

**输出：** `text`

---

### 3.8 准备提取批次（100008）

**类型：** code（Python3）  

**功能：**
1. 解析架型识别 JSON、章节拆分 JSON
2. 解析 HTTP 返回的架型 / 参数定义
3. 将「通用参数 + 各检测到的架型参数」按每批最多 **80** 条切分
4. 每批附带：参数列表文本、params_json、对应章节文本

**输出：**

| 变量 | 类型 | 说明 |
|------|------|------|
| batches | array[object] | Iteration 输入列表 |
| detected_frames | array[string] | 识别到的架型名 |
| batch_count | number | 批次数 |
| total_params | number | 待提取参数总数 |
| project_no / original_filename / full_text | — | 透传 |

**单批对象结构：**

```json
{
  "label": "中部支架 第1批",
  "frame_name": "中部支架",
  "param_count": 80,
  "param_list_text": "  [1] 结构参数 / 中心距\n  [2] ...",
  "params_json": "[{\"db_id\":101,\"level_1\":\"...\"}]",
  "section_text": "该架型相关章节原文..."
}
```

若无任何批次，会注入一个空批次，避免 Iteration 报错。

---

### 3.9 分批参数提取（100100）— Iteration

**类型：** iteration  

**功能：** 对 `batches` 中每一项执行「提取 → 解析」子流程。

| 配置项 | 值 |
|--------|-----|
| iterator_selector | 100008.batches |
| output_selector | 100102.result |
| output_type | array[object] |
| is_parallel | false（串行，稳定优先） |
| parallel_nums | 1 |
| error_handle_mode | continue-on-error |
| start_node_id | 100100start |

**输出：** `output`（各批 `result` 组成的数组）

> 若需提速，可在画布中打开并行模式，并按模型限流调整 `parallel_nums`。

#### 3.9.1 迭代起点（100100start）

Iteration 内部起始节点，无业务逻辑。

#### 3.9.2 AI参数提取（100101）

**类型：** llm（Iteration 内）  

**功能：** 针对当前批次参数模板，在对应章节文本中逐项查值。

**关键输入（Iteration item）：**
- `{{#100100.item.frame_name#}}`
- `{{#100100.item.label#}}`
- `{{#100100.item.param_count#}}`
- `{{#100100.item.param_list_text#}}`
- `{{#100100.item.section_text#}}`

**期望输出：**

```json
{
  "filled": [
    {"template_id": 1, "value": "1500mm", "found": true},
    {"template_id": 2, "value": "", "found": false}
  ]
}
```

`template_id` 与批次内参数序号（从 1 开始）一一对应。

#### 3.9.3 解析提取结果（100102）

**类型：** code（Iteration 内）  

**功能：**
1. 解析 LLM JSON（兼容 markdown 代码块）
2. 将 `template_id` 映射为 `definition_id`（db_id）
3. 仅保留 `found=true` 的项

**输出 `result`：**

```json
{
  "label": "中部支架 第1批",
  "frame_name": "中部支架",
  "values": [
    {"definition_id": 101, "param_value": "1500mm", "found": true}
  ],
  "found_count": 1,
  "total_in_batch": 80
}
```

---

### 3.10 合并结果（100200）

**类型：** code  

**功能：**
1. 汇总 Iteration 全部批次
2. 按 `definition_id` 去重（后者覆盖前者）
3. 生成入库用 `payload_json` 与校验用 `values_json`

**主要输出：**

| 变量 | 说明 |
|------|------|
| payload_json | 待入库完整 JSON |
| values_json | 供校验的 values 列表 |
| total_found | 有值参数个数 |
| total_params | 模板总参数数 |
| full_text_preview | 原文前 8000 字（供校验） |
| summary | 人类可读摘要 |

---

### 3.11 AI参数校验（100201）

**类型：** llm  

**功能：** 对照原文摘要，检查提取结果中的幻觉、单位/格式错误、明显冲突，输出修正后的 values 与 issues 列表。

**输入：** `values_json` + `full_text_preview`  

**期望输出：**

```json
{
  "values": [
    {"definition_id": 101, "param_value": "1500mm", "found": true}
  ],
  "issues": ["参数xxx原文未出现，已删除"]
}
```

---

### 3.12 应用校验结果（100202）

**类型：** code  

**功能：**
1. 解析校验 JSON；解析失败则回退合并阶段的 payload
2. 过滤 `found=false` 的项
3. 生成最终 `payload_json` 与统计摘要

**输出：** payload_json / total_found / issues_json / summary 等

---

### 3.13 批量入库（100203）

**类型：** http-request  

| 项 | 值 |
|----|-----|
| Method | POST |
| URL | `{{#env.API_BASE_URL#}}/api/v1/parameter-values/bulk` |
| Headers | `Content-Type: application/json` |
| Body | raw-text → `{{#100202.payload_json#}}` |

**请求体结构：**

```json
{
  "project_no": "P2026-001",
  "source_document": "xxx.docx",
  "detected_frames": ["中部支架", "端头支架"],
  "values": [
    {
      "definition_id": 101,
      "param_value": "1500mm",
      "is_current": 1
    }
  ]
}
```

**后端建议行为：**
- 同项目旧 `is_current=1` 记录置为 0
- 批量插入新值
- 返回导入条数等统计

**输出：** `body`（后端响应原文）

---

### 3.14 AI生成报告（100204）

**类型：** llm  

**功能：** 根据统计、架型、校验问题、入库响应，生成 Markdown 提取报告。

**建议报告结构：**
1. 基本信息（文件名、项目编号）
2. 识别架型
3. 提取统计（成功数 / 模板数）
4. 校验问题
5. 建议人工复核项

**输出：** `text`（报告正文）

---

### 3.15 结束（100205）

**类型：** end  

**输出映射：**

| 输出名 | 来源 |
|--------|------|
| report | 100204.text |
| summary | 100202.summary |
| total_found | 100202.total_found |
| total_params | 100202.total_params |
| detected_frames | 100202.detected_frames |
| insert_response | 100203.body |

---

## 4. 后端 API 约定

### 4.1 GET `/api/v1/frame-types`

返回架型数组。字段至少包含：`id`、`type_name`、`is_common`（1 表示通用）。

### 4.2 GET `/api/v1/parameter-definitions?is_active=1`

返回参数定义数组。字段至少包含：

| 字段 | 说明 |
|------|------|
| id | 定义主键，对应入库 definition_id |
| frame_type | 架型 id 字符串 |
| level_1 / level_2 / level_3 | 层级名称，用于 Prompt 展示 |

### 4.3 POST `/api/v1/parameter-values/bulk`

Body 见 3.13。建议响应：

```json
{
  "imported": 4068,
  "project_no": "P2026-001"
}
```

---

## 5. 运行与调优建议

### 5.1 导入后检查清单

1. [ ] 四个 LLM 节点模型已换成生产模型  
2. [ ] `API_BASE_URL` 可从 Dify 容器访问后端  
3. [ ] Iteration 内部连线：`100100start → 100101 → 100102`  
4. [ ] 用一份小样本协议先跑通（建议先 Mock HTTP）  

### 5.2 Token 与批次

| 参数 | 位置 | 默认 | 建议 |
|------|------|------|------|
| 全文截断 | 100003 | 100000 字 | 按模型上下文调整 |
| 章节截断 | 100008 | 40000 字/批 | 拆章后可再降 |
| 批大小 | 100008 `BATCH` | 80 | 可调 50–100 |

### 5.3 失败处理

- Iteration 已设 `continue-on-error`：单批 LLM 失败不中断整条流  
- 校验解析失败会回退到合并阶段的 values，避免空入库  
- HTTP 失败可在节点上开启 Dify 自带重试（画布内配置）  

### 5.4 与原 LangChain 服务的对应关系

| 原 extraction_service.py | 本工作流 |
|--------------------------|----------|
| `_extract_full_text_sync` | 100002 + 100003 |
| `_discover_frame_types_sync` | 100006 |
| 无 | 100007 章节拆分（V2 新增） |
| `_fill_batch_sync` | 100101（Iteration） |
| `_parse_llm_json_response` | 100102 |
| `_batch_insert_from_map` | 100203 bulk |
| 无 | 100201/100202 校验、100204 报告 |

---

## 6. 已知限制（V2 Full）

1. **无 OCR：** 扫描件 PDF 依赖 Dify/底层解析能力，复杂扫描件需另接 OCR  
2. **章节拆分依赖 LLM：** 拆分质量影响后续命中率与 Token  
3. **Iteration 默认串行：** 大批次耗时较长，可按配额开并行  
4. **模型占位：** DSL 内为 openai/gpt-4o-mini，必须改成本地已配置模型  
5. **无人工复核节点：** 复核需在业务系统侧基于报告与入库数据完成  

---

## 7. 附录：节点依赖关系简图

```
100001 Start
   │
100002 Document Extractor
   │
100003 Code Normalize ─────────────────────────────┐
   │                                               │
100004 HTTP FrameTypes ──┐                         │
   │                     │                         │
100005 HTTP ParamDefs ───┼──► 100006 LLM Detect    │
                         │         │               │
                         │    100007 LLM Split     │
                         │         │               │
                         └──► 100008 Code Batches ◄┘
                                   │
                            100100 Iteration
                              │         │
                         100101 LLM   100102 Code
                                   │
                            100200 Code Merge
                                   │
                            100201 LLM Validate
                                   │
                            100202 Code Apply
                                   │
                            100203 HTTP Bulk
                                   │
                            100204 LLM Report
                                   │
                            100205 End
```

---

**文档结束。** 如需导出为 Word/PDF 版说明书或补充「运维手册 / API 接口说明」独立文档，可说明格式要求后继续生成。
