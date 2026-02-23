# AgentGen

**构建智能体的元智能体** - 根据用户描述自动生成 Dify 平台可用的工作流/对话流 DSL 文件

## 功能特点

- 🎯 **意图识别** - 自动分析用户需求，识别应用类型和功能需求
- 🔧 **工作流生成** - 根据意图生成完整的工作流或对话流配置
- 📄 **DSL 导出** - 支持导出为 YAML/JSON 格式，可直接导入 Dify 平台
- 🚀 **CLI 工具** - 命令行界面，方便集成到自动化流程
- 📦 **Python API** - 简洁的 Python API，支持程序化调用
- 💬 **交互模式** - 交互式配置向导，支持大模型选择和提示词编写
- 📋 **模板管理** - 预定义多种提示词模板，快速应用
- 🖥️ **GUI 界面** - 图形用户界面，普通用户也能轻松使用
- 🧠 **LLM 增强** - 集成大模型能力，智能分析需求、生成提示词、设计工作流

## 安装

```bash
# 从源码安装
pip install -e .

# 开发模式安装（包含开发依赖）
pip install -e ".[dev]"
```

## 快速开始

### GUI 图形界面（推荐）

```bash
# 启动 GUI
agentgen-gui

# 或者
python run_gui.py
```

![GUI 界面](docs/gui.png)

### 命令行使用

```bash
# 生成一个简单的问答助手
agentgen generate "创建一个客服问答助手，能够回答用户关于产品使用的问题" -o customer_service.yml

# 生成一个带网络搜索功能的助手
agentgen generate "创建一个能够搜索最新信息的助手，可以联网查询实时数据" -o search_assistant.yml

# 生成一个代码生成助手
agentgen generate "创建一个代码生成助手，帮助开发者编写 Python 代码" -o code_assistant.json --format json

# 显示详细信息
agentgen generate "创建数据分析工作流" --verbose

# 验证 DSL 文件
agentgen validate customer_service.yml

# 转换格式
agentgen convert input.yml -f json -o output.json

# 🆕 交互模式配置智能体
agentgen config -o my_agent.yml
```

### 🆕 LLM 智能构建

```python
from agentgen import create_smart_agent

# 使用 LLM 智能分析并生成
dsl = create_smart_agent(
    description="创建数据分析助手，分析销售数据生成报告",
    provider="aliyun",
    api_key="your-api-key",
    output_path="smart_agent.yml",
)
```

详见 [LLM 集成指南](docs/llm_integration_guide.md)

```python
from agentgen import AgentBuilder, create_agent

# 方式一：使用便捷函数
dsl_file = create_agent(
    "创建一个客服问答助手",
    output_path="customer_service.yml"
)

# 方式二：使用 AgentBuilder
builder = AgentBuilder()

# 完整流程
dsl_file = builder.build_and_export(
    "创建一个能够搜索最新信息的助手",
    output_path="search_assistant.yml"
)

# 分步操作
# 1. 解析意图
intent = builder.parse_intent("创建数据分析工作流")
print(f"应用类型：{intent.app_type}")
print(f"任务类型：{intent.task_type}")
print(f"需要知识库：{intent.needs_knowledge_base}")

# 2. 生成 DSL
dsl = builder.generate()

# 3. 导出
yaml_content = builder.export(dsl)  # 返回字符串
builder.export(dsl, output_path="output.yml")  # 导出到文件

# 🆕 方式三：使用交互模式
from agentgen import InteractiveConfigurator, PromptTemplateManager

# 启动配置向导
configurator = InteractiveConfigurator()
config = configurator.configure()

# 应用预定义模板
PromptTemplateManager.show_templates()
PromptTemplateManager.apply_template(config, "code_assistant")

# 生成 DSL
dsl = builder.from_config(config)
builder.export(dsl, output_path="configured_agent.yml")
```

## 支持的智能体类型

### 应用类型
- **对话型 (Chatbot)** - 适用于简单问答、咨询场景
- **工作流型 (Workflow)** - 适用于多步骤、自动化流程场景

### 任务类型
| 类型 | 描述 | 图标 |
|------|------|------|
| 问答 (QA) | 回答用户问题 | 🤖 |
| 文本生成 | 创作文章、文案等 | ✍️ |
| 数据处理 | 数据转换、格式化 | 📊 |
| 网络搜索 | 联网查询信息 | 🔍 |
| 代码生成 | 编写代码 | 💻 |
| 翻译 | 多语言翻译 | 🌐 |
| 分析 | 数据分析、评估 | 📈 |
| 分类 | 内容分类 | 🏷️ |
| 信息抽取 | 提取关键信息 | 📥 |
| 摘要 | 生成内容摘要 | 📝 |

### 功能需求
- 📚 知识库检索
- 🔍 网络搜索
- 💻 代码执行
- 🌐 HTTP/API 调用
- 📁 文件处理
- 🏷️ 问题分类
- 🔄 循环迭代

## 示例

### 示例 1：客服问答助手

```bash
agentgen generate "创建一个客服问答助手，能够基于知识库回答用户关于产品使用的问题，需要支持知识库检索" -o customer_service.yml
```

生成的 DSL 文件包含：
- 开始节点（接收用户问题）
- 知识检索节点（从知识库检索相关信息）
- LLM 处理节点（基于检索结果生成回答）
- 结束节点（输出回答）

### 示例 2：网络搜索助手

```bash
agentgen generate "创建一个能够搜索最新信息的助手，可以联网查询实时数据并整合搜索结果回答用户" -o search_assistant.yml
```

### 示例 3：数据分析工作流

```bash
agentgen generate "创建一个数据分析工作流，首先处理输入数据，然后进行分析，最后生成可视化报告" -o analysis_workflow.yml
```

### 示例 4：代码生成助手

```bash
agentgen generate "创建一个代码生成助手，帮助开发者编写 Python 代码，能够执行代码测试运行结果" -o code_assistant.yml
```

## 输出 DSL 格式

AgentGen 生成的 DSL 文件符合 Dify 平台规范，可以直接导入使用。

### YAML 格式示例

```yaml
version: 1.0.0
kind: workflow
app:
  name: 客服问答助手
  description: 能够基于知识库回答用户问题
  mode: workflow
workflow:
  name: 客服问答助手
  description: 能够基于知识库回答用户问题
  icon: 🤖
  graph:
    nodes:
      - id: start_xxxxx
        type: start
        title: 开始
        # ... 节点配置
    edges:
      - id: edge_xxxxx
        source: start_xxxxx
        target: kb_xxxxx
        # ... 边配置
```

## CLI 命令参考

```
agentgen          显示帮助信息
agentgen generate 生成 DSL 文件
agentgen convert  转换 DSL 文件格式
agentgen validate 验证 DSL 文件
agentgen demo     运行示例演示
```

### generate 命令选项

```
-o, --output PATH       输出文件路径
-f, --format [yaml|json] 输出格式（默认：yaml）
--validate/--no-validate 是否验证 DSL（默认：验证）
-V, --verbose           显示详细信息
```

## 导入到 Dify

1. 使用 AgentGen 生成 DSL 文件
2. 登录 Dify 平台
3. 进入应用管理页面
4. 点击"导入 DSL"
5. 选择生成的 `.yml` 或 `.json` 文件
6. 确认导入

## 开发

### 运行测试

```bash
pytest tests/
```

### 代码格式化

```bash
black agentgen/
ruff check agentgen/
```

### 类型检查

```bash
mypy agentgen/
```

## 项目结构

```
agentgen/
├── __init__.py           # 包入口
├── cli.py                # CLI 入口
├── core/
│   ├── __init__.py
│   ├── agent_builder.py  # 智能体构建器
│   └── intent_parser.py  # 意图解析器
├── models/
│   ├── __init__.py
│   └── dify_dsl.py       # Dify DSL 数据模型
├── generators/
│   ├── __init__.py
│   └── workflow_generator.py  # 工作流生成器
└── exporters/
    ├── __init__.py
    └── dsl_exporter.py   # DSL 导出器
```

## 许可证

MIT License

## 贡献

欢迎提交 Issue 和 Pull Request！
