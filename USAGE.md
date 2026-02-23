# AgentGen 使用指南

## 快速开始

### 1. 安装

```bash
cd D:\coding\AgentGen
pip install -e .
```

### 2. 命令行使用

```bash
# 查看帮助
agentgen --help

# 生成一个简单的问答助手
agentgen generate "创建一个客服问答助手" -o output.yml

# 生成带详细信息的 DSL
agentgen generate "创建一个能够搜索最新信息的助手" -o search.yml --verbose

# 验证 DSL 文件
agentgen validate output.yml

# 转换格式
agentgen convert output.yml -f json -o output.json
```

### 3. Python API 使用

```python
from agentgen import AgentBuilder, create_agent

# 方式一：使用便捷函数
dsl_file = create_agent(
    "创建一个客服问答助手",
    output_path="customer_service.yml"
)

# 方式二：使用 AgentBuilder 类
builder = AgentBuilder()

# 完整流程
dsl_file = builder.build_and_export(
    "创建一个数据分析工作流",
    output_path="analysis.yml"
)

# 分步操作
intent = builder.parse_intent("创建翻译助手")
print(f"应用类型：{intent.app_type}")
print(f"任务类型：{intent.task_type}")

dsl = builder.generate()
yaml_content = builder.export(dsl)
```

## 支持的智能体类型

### 应用类型

| 类型 | 描述 | 适用场景 |
|------|------|----------|
| chatbot | 对话型应用 | 简单问答、咨询、聊天 |
| workflow | 工作流应用 | 多步骤处理、自动化流程 |

### 任务类型

| 类型 | 描述 | 关键词示例 |
|------|------|------------|
| qa | 问答 | 问答、回答问题、咨询 |
| text_generation | 文本生成 | 生成、写作、创作 |
| data_processing | 数据处理 | 处理数据、转换、格式化 |
| web_search | 网络搜索 | 搜索、查询、联网 |
| code_generation | 代码生成 | 代码、编程、开发 |
| translation | 翻译 | 翻译、语种 |
| analysis | 分析 | 分析、评估、审查 |
| classification | 分类 | 分类、归类、判断类型 |
| extraction | 信息抽取 | 抽取、提取、识别 |
| summary | 摘要 | 摘要、总结、概述 |

### 功能需求

| 功能 | 描述 | 关键词示例 |
|------|------|------------|
| knowledge_base | 知识库检索 | 知识库、文档、资料 |
| web_search | 网络搜索 | 搜索、联网、实时 |
| code_execution | 代码执行 | 执行代码、运行、计算 |
| http_request | HTTP 请求 | API、接口、HTTP |
| file_processing | 文件处理 | 文件、文档、PDF |
| classification | 问题分类 | 分类、分流、路由 |
| iteration | 循环迭代 | 循环、批量、列表 |

## 示例

### 示例 1：客服问答助手

```bash
agentgen generate "创建一个客服问答助手，能够基于知识库回答用户关于产品使用的问题" -o customer_service.yml
```

生成的 DSL 包含：
- 对话模式配置
- 知识库集成
- 问答提示词模板
- 推荐问题

### 示例 2：网络搜索助手

```bash
agentgen generate "创建一个能够搜索最新信息的助手，可以联网查询实时数据" -o search_assistant.yml
```

生成的 DSL 包含：
- 网络搜索工具配置
- 实时数据查询能力
- 信息整合提示词

### 示例 3：代码生成助手

```bash
agentgen generate "创建一个代码生成助手，帮助开发者编写 Python 代码" -o code_assistant.yml
```

生成的 DSL 包含：
- 代码生成提示词
- 编程相关配置
- 代码示例输出

### 示例 4：数据分析工作流

```bash
agentgen generate "创建一个数据分析工作流，首先处理输入数据，然后进行分析，最后生成报告" -o analysis_workflow.yml
```

生成的 DSL 包含：
- 多节点工作流
- 数据处理流程
- 分析报告生成

## DSL 文件结构

### 对话型应用 (Chatbot)

```yaml
version: 1.0.0
kind: chatbot
app:
  name: 应用名称
  description: 应用描述
  mode: chat
conversation:
  name: 应用名称
  description: 应用描述
  icon: 🤖
  model:
    provider: openai
    name: gpt-4
    temperature: 0.7
  prompt_template: 提示词模板
  system_prompt: 系统提示词
  variables:
    - variable: sys.query
      label: 用户输入
      type: string
  knowledge_base_ids: []
  tools: []
  opening_statement: 开场白
  suggested_questions: []
```

### 工作流应用 (Workflow)

```yaml
version: 1.0.0
kind: workflow
app:
  name: 工作流名称
  description: 工作流描述
  mode: workflow
workflow:
  name: 工作流名称
  description: 工作流描述
  icon: 🤖
  graph:
    nodes:
      - id: start_xxx
        type: start
        title: 开始
      - id: llm_xxx
        type: llm
        title: AI 处理
      - id: end_xxx
        type: end
        title: 结束
    edges:
      - source: start_xxx
        target: llm_xxx
```

## 导入到 Dify

1. 使用 AgentGen 生成 DSL 文件
   ```bash
   agentgen generate "创建一个客服问答助手" -o output.yml
   ```

2. 登录 Dify 平台

3. 进入应用管理页面

4. 点击"导入 DSL"按钮

5. 选择生成的 `.yml` 文件

6. 确认导入

7. 在 Dify 中编辑和发布应用

## 高级用法

### 自定义模型配置

```python
from agentgen import AgentBuilder
from agentgen.models import ModelConfig

builder = AgentBuilder()
intent = builder.parse_intent("创建翻译助手")

# 修改模型配置
intent.model_provider = "anthropic"
intent.model_name = "claude-3"

dsl = builder.generate()
builder.export(dsl, output_path="custom_model.yml")
```

### 批量生成

```python
from agentgen import create_agent

descriptions = [
    "创建一个客服问答助手",
    "创建一个数据分析助手",
    "创建一个代码生成助手",
]

for desc in descriptions:
    create_agent(desc, output_path=f"{desc[:4]}.yml")
```

### 验证 DSL

```python
from agentgen import AgentBuilder

builder = AgentBuilder()
dsl = builder.build("创建问答助手")

from agentgen.exporters import DSLExporter
exporter = DSLExporter()

is_valid, errors = exporter.validate(dsl)
if not is_valid:
    print("验证失败:")
    for error in errors:
        print(f"  - {error}")
```

## 故障排除

### 编码问题

如果在 Windows 命令行遇到编码问题，请确保：
1. 命令行使用 UTF-8 编码
2. 设置环境变量：`set PYTHONIOENCODING=utf-8`

### DSL 导入失败

如果导入 Dify 失败：
1. 检查 DSL 格式是否正确
2. 使用 `agentgen validate` 验证文件
3. 确保 Dify 版本兼容

### 意图识别不准确

如果意图识别不准确：
1. 尝试更详细的描述
2. 使用明确的关键词（如"工作流"、"对话"等）
3. 手动调整生成的配置

## 项目结构

```
agentgen/
├── __init__.py           # 包入口
├── cli.py                # CLI 入口
├── core/
│   ├── agent_builder.py  # 智能体构建器
│   └── intent_parser.py  # 意图解析器
├── models/
│   └── dify_dsl.py       # Dify DSL 数据模型
├── generators/
│   └── workflow_generator.py  # 工作流生成器
├── exporters/
│   └── dsl_exporter.py   # DSL 导出器
└── templates/            # 模板目录（预留）
```

## 贡献

欢迎提交 Issue 和 Pull Request 来改进 AgentGen！
