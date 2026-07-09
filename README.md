# 本地工具增强型 Agent 系统（团队仓库）

这是实训 B 方向的团队完整项目仓库。项目实现了一个本地文件驱动的工具增强型 Agent 系统，能够完成用户输入解析、记忆读取、工具选择、工具执行、模型生成和对话记忆保存等完整流程。

团队仓库强调 B1-B5 五个模块的整体协作关系，而不是某一个单独模块的个人展示。

## 系统目标

本项目的目标是构建一个可本地运行、可追踪、可扩展的 Agent 系统：

- 使用本地大模型完成推理与工具调用决策。
- 使用标准 `AIMessage`、`tool_calls`、`ToolMessage` 管理消息流。
- 支持本地工具调用，例如文件读取、数学计算、文件搜索、表格分析和格式转换。
- 支持记忆读取与记忆保存，使 Agent 具备上下文延续能力。
- 输出 `messages.json`、`trace.json`、`final_answer.md` 等可复现实验产物。

## 团队模块分工

| 模块 | 入口文件 | 职责 |
| :---: | :--- | :--- |
| B1 Agent Runtime | `code/b1_agent_runtime.py` | 负责 Agent 主循环、消息管理、工具调用轮次控制、checkpoint、trace 和最终产物汇总。 |
| B2 Skill Functions | `code/b2_run_skill.py` / `skills/` | 提供 calculator、file_reader、local_file_search、table_analyzer、format_converter 等可执行本地工具。 |
| B3 Tool Layer | `code/b3_tool_layer.py` | 根据 `configs/tools.yaml` 生成 `tools_schema`，校验并执行模型返回的 `tool_calls`。 |
| B4 Local Agent LLM | `code/b4_local_agent_llm.py` / B4 适配接口 | 调用本地模型生成标准 AIMessage，决定是否请求工具调用或直接输出最终答案。 |
| B5 Memory | `code/b5_memory.py` / B5 适配接口 | 负责全局记忆、对话记忆的读取、截断、保存和索引维护。 |
| 完整演示 | `code/run_full_demo.py` | 以 B1 为入口串联 B2-B5，跑通完整 Agent 流程并生成演示报告。 |

## 整体工作流

```text
User Input
  -> B5 Memory Retrieval
  -> B1 Message Construction
  -> B3 Tools Schema Export
  -> B4 LLM Decision
  -> B3 Tool Call Execution
  -> B2 Skill Functions
  -> B1 ToolMessage Feedback
  -> B4 Final Answer
  -> B5 Memory Save
```

典型消息序列为：

```text
system -> user -> assistant(tool_calls) -> tool -> assistant(final_answer)
```

## 公共数据格式

### AIMessage

工具调用型 AIMessage：

```json
{
  "role": "assistant",
  "content": "",
  "tool_calls": [
    {
      "id": "call_001",
      "name": "file_reader",
      "args": {
        "path": "docs/agent_intro.txt",
        "max_chars": 5000
      }
    }
  ]
}
```

最终回答型 AIMessage：

```json
{
  "role": "assistant",
  "content": "最终回答内容",
  "tool_calls": []
}
```

### ToolMessage

```json
{
  "role": "tool",
  "tool_call_id": "call_001",
  "name": "file_reader",
  "content": "{\"skill_name\":\"file_reader\",\"status\":\"success\",...}",
  "status": "success"
}
```

### SkillResult

```json
{
  "skill_name": "calculator",
  "status": "success",
  "input": {
    "expression": "23 * 17 + 9"
  },
  "output": {
    "result": 400
  },
  "error": null,
  "latency_ms": 0.5
}
```

## 环境准备

推荐使用独立 conda 环境：

```bash
conda create -n agent_env python=3.10 -y
conda activate agent_env
export PYTHONNOUSERSITE=1
pip install -r requirements.txt
```

如果使用真实本地模型，需要在 `configs/model.yaml` 中配置模型路径。mock 模式可用于无 GPU 或联调场景，`prompt_json` 模式用于真实模型推理。

## 运行完整 Demo

从项目根目录进入 `code`：

```bash
cd code
```

运行完整系统：

```bash
python run_full_demo.py \
  --input ../data/runtime_input.json \
  --tools_config ../configs/tools.yaml \
  --memory_config ../configs/memory.yaml \
  --model_config ../configs/model.yaml \
  --llm_mode prompt_json \
  --outdir ../outputs/full_demo
```

如果只做联调，可将 `--llm_mode prompt_json` 改为：

```bash
--llm_mode mock
```

## 关键输出

| 输出文件 | 说明 |
| :--- | :--- |
| `messages.json` | 完整 Agent 消息序列。 |
| `trace.json` | 每轮模型调用、工具调用、状态和错误信息。 |
| `final_answer.md` | 最终回答。 |
| `tools_schema.json` | 当前可用工具 schema。 |
| `tool_messages.json` | 工具执行后返回的 ToolMessage 列表。 |
| `selected_memory.json` | 运行前注入的记忆内容。 |
| `saved_memory.json` | 运行结束后保存的记忆信息。 |
| `runtime_log.jsonl` | Agent 运行日志。 |
| `demo_report.md` | 完整演示汇总报告。 |

## 已验证能力

- B1-B5 模块能够通过标准接口集成。
- B4 能生成标准 `tool_calls`。
- B3 能接收并执行 `tool_calls`。
- B2 能返回结构化 SkillResult。
- B1 能把 ToolMessage 回填给 B4 并获得最终答案。
- B5 能完成记忆读取与保存。
- 系统能输出可追踪、可复现的运行产物。

## 仓库说明

本仓库为团队完整合并代码库，包含团队系统运行所需的代码、配置、样例输入和说明文档。个人模块的详细技术说明以各成员个人仓库和个人结题报告为准。
