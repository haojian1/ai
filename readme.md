# Agent Demo Based On LangChain

一个基于 LangChain Agent + RAG 的中文智能体示例项目，当前场景聚焦在扫地/扫拖机器人问答与使用报告生成。

项目实现了：

- 基于 ReAct 的工具调用式 Agent
- 基于 Chroma 的本地向量库检索
- 面向扫地机器人知识库的 RAG 问答
- 基于外部结构化数据的用户使用报告生成
- 通过 middleware 动态切换 prompt

## Features

- `RAG 问答`
  基于本地知识库检索相关资料，再由大模型生成简洁中文回答。

- `工具调用`
  Agent 可以调用天气、用户信息、月份、外部记录查询等工具完成任务。

- `报告生成`
  当进入报告生成场景时，中间件会切换到报告 prompt，引导模型查询用户 ID、月份和外部记录后生成 Markdown 报告。

- `可扩展结构`
  项目按 `agent / tools / rag / config / utils` 拆分，便于继续加工具、加 middleware、换模型或扩展业务场景。

## Project Structure

```text
agent/
├─ agent/
│  ├─ middleware.py          # 中间件：监控工具调用、动态切换 prompt
│  └─ react_agent.py         # Agent 封装与流式执行入口
├─ config/
│  ├─ agent.py               # 业务配置
│  ├─ chroma.py              # 向量库配置
│  ├─ model.py               # 模型与 embedding 配置
│  └─ prompt.py              # system prompt / RAG prompt / report prompt
├─ data/
│  ├─ external/
│  │  └─ records.csv         # 外部结构化使用记录
│  ├─ 扫地机器人100问.pdf
│  ├─ 扫地机器人100问2.txt
│  ├─ 扫拖一体机器人100问.txt
│  ├─ 故障排除.txt
│  ├─ 维护保养.txt
│  └─ 选购指南.txt
├─ model/
│  └─ factory.py             # 模型与 embedding 构造
├─ rag/
│  ├─ rag_service.py         # RAG 服务封装
│  ├─ vector_store.py        # Chroma 向量库封装
│  ├─ chroma_db/             # 本地向量库持久化目录
│  └─ md5_file.txt           # 入库去重使用的 md5 记录
├─ tools/
│  └─ custom_tools.py        # 自定义工具集合
├─ utils/
│  ├─ file_handler.py        # 文件加载
│  ├─ logger_handler.py      # 日志工具
│  └─ path_utils.py          # 路径处理
├─ logs/                     # 运行日志
├─ test.py                   # 本地测试入口
└─ readme.md
```

## Core Workflow

### 1. 普通问答

1. 用户输入问题
2. Agent 判断是否需要调用工具
3. 如需知识检索，调用 `rag_summarize`
4. RAG 从向量库检索上下文并交给模型总结
5. Agent 输出最终回答

### 2. 使用报告生成

1. 用户提出“生成使用报告”类请求
2. Agent 调用 `fill_context_for_report`
3. middleware 根据上下文切换到 `report_prompt`
4. Agent 继续调用 `get_user_id`、`get_current_month`、`fetch_external_data`
5. 模型根据查询结果生成 Markdown 报告与建议

## Built-in Tools

当前项目内置的主要工具包括：

- `rag_summarize(query)`
  从本地知识库中检索并总结相关资料

- `get_weather(city)`
  返回模拟天气信息

- `get_user_location()`
  返回模拟用户所在地

- `get_user_id()`
  返回模拟用户 ID

- `get_current_month()`
  返回模拟当前月份

- `fetch_external_data(user_id, month)`
  从 `data/external/records.csv` 中读取指定用户在指定月份的使用记录

- `fill_context_for_report()`
  标记当前场景为报告生成场景，供中间件切换 prompt 使用

## Quick Start

### 1. Install Dependencies

建议使用 Python 3.11。

你需要自行安装项目依赖，核心依赖包括：

- `langchain`
- `langgraph`
- `langchain-community`
- `langchain-chroma`
- `chromadb`

如果你使用的是通义模型，还需要确保相关 SDK 与鉴权配置可用。

### 2. Configure Model

模型配置位于：

- [model.py](D:/work/code/ai/agent/config/model.py)

当前项目通过 `config/model.py` 配置聊天模型和 embedding 模型。

建议在发布到 GitHub 前处理好 API Key，不要把真实密钥直接提交到仓库。

更合适的做法是改成从环境变量读取，例如：

```python
api_key = os.getenv("DASHSCOPE_API_KEY")
```

### 3. Prepare Knowledge Base

知识库文件放在：

- `agent/data/`

项目启动时会初始化向量库，并将知识文件写入 Chroma 持久化目录：

- `agent/rag/chroma_db/`

### 4. Run Demo

在 `agent` 目录下执行：

```bash
python test.py
```

当前测试入口会创建 `ReactAgent`，并通过流式方式输出回答。

## Key Modules

### `agent/react_agent.py`

Agent 的主入口，负责：

- 创建模型
- 注册工具
- 注册 middleware
- 以流式方式执行对话

### `agent/middleware.py`

中间件负责：

- 监控工具调用
- 根据上下文切换 system prompt
- 为后续调试扩展打印 prompt 或日志提供入口

### `rag/rag_service.py`

RAG 服务层，负责：

- 调用向量检索器获取相关文档
- 组装 `context`
- 使用 prompt + model 生成总结内容

### `rag/vector_store.py`

向量库层，负责：

- 初始化 Chroma
- 文本/文件入库
- 文档切分
- 检索器生成
- md5 去重

### `tools/custom_tools.py`

工具层，负责：

- 封装 Agent 可调用的工具
- 提供外部数据查询能力
- 为特定业务场景提供上下文触发工具

## Development Suggestions

如果你计划继续扩展这个项目，建议按下面的顺序推进：

1. 先明确 Agent 的业务目标和工具调用链
2. 再补充 RAG 数据和向量库能力
3. 然后增加业务工具
4. 最后用 middleware 处理 prompt 切换、日志和调试信息

这样更容易控制复杂度，也更方便定位问题。

## Current Notes

当前项目更偏向教学和实验性质，适合用于：

- 学习 LangChain Agent 的基本组织方式
- 学习工具调用与 ReAct 流程
- 学习基于 Chroma 的本地 RAG
- 学习 middleware 在 prompt 切换中的使用方式

如果要进一步工程化，建议继续补充：

- 依赖清单 `requirements.txt`
- 环境变量配置说明 `.env.example`
- 更稳定的异常处理
- 更完整的测试用例
- 更明确的日志与调试输出

