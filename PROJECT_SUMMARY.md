# AgentGen 项目总结

## 项目概述

AgentGen 是一个构建智能体的元智能体，能够根据用户配置自动生成 Dify 平台可用的工作流/对话流 DSL 文件。

## 已完成功能

### 1. 核心功能

| 模块 | 功能 | 状态 |
|------|------|------|
| 意图解析器 | 分析用户需求，识别应用类型 | ✅ |
| 工作流生成器 | 生成 Dify 兼容的工作流配置 | ✅ |
| DSL 导出器 | 导出 YAML/JSON格式 | ✅ |
| 配置验证器 | 验证 DSL 有效性 | ✅ |

### 2. 用户界面

| 界面类型 | 描述 | 状态 |
|---------|------|------|
| GUI 图形界面 | 基于 tkinter 的友好界面 | ✅ |
| CLI 交互模式 | 命令行问答式配置 | ✅ |
| CLI 命令 | 快速生成命令 | ✅ |
| Python API | 程序化调用接口 | ✅ |

### 3. 模型支持

| 类别 | 支持情况 |
|------|---------|
| 国产模型 | 阿里云 Qwen、DeepSeek、智谱 GLM、Kimi、MiniMax |
| 国际模型 | OpenAI、Anthropic、Azure |
| 本地模型 | Ollama 兼容服务 |
| 自定义模型 | 支持 OpenAI API 格式的任何服务 |

### 4. 配置功能

| 配置项 | 说明 |
|--------|------|
| 模型选择 | 提供商、模型名、温度、最大 Token |
| Base URL | 支持自定义 API 端点 |
| API Key | 安全存储，本地配置 |
| 提示词 | 系统提示词、回复模板 |
| 功能 | 知识库、网络搜索、代码执行、HTTP 请求 |
| 对话 | 开场白、推荐问题 |

### 5. 预定义模板

| 模板 | 用途 |
|------|------|
| qa | 问答助手 |
| customer_service | 客服助手 |
| code_assistant | 代码助手 |
| translator | 翻译助手 |
| analyst | 数据分析助手 |
| writer | 写作助手 |

## 项目结构

```
AgentGen/
├── agentgen/
│   ├── __init__.py           # 包入口
│   ├── cli.py                # CLI 入口
│   ├── gui.py                # GUI 界面（新增）
│   ├── core/
│   │   ├── agent_builder.py  # 智能体构建器
│   │   ├── intent_parser.py  # 意图解析器
│   │   └── configurator.py   # 交互配置器（新增）
│   ├── models/
│   │   └── dify_dsl.py       # Dify DSL 数据模型
│   ├── generators/
│   │   └── workflow_generator.py  # 工作流生成器
│   └── exporters/
│       └── dsl_exporter.py   # DSL 导出器
├── examples/
│   ├── basic_usage.py        # 基础示例
│   ├── interactive_config.py # 交互配置示例
│   └── *.yml                 # 示例 DSL 文件
├── tests/
│   └── test_agentgen.py      # 测试套件（22 个测试）
├── docs/
│   └── chinese_models_guide.md  # 国产模型指南（新增）
├── pyproject.toml
├── README.md
├── QUICKSTART.md             # 快速开始（新增）
├── USAGE.md                  # 使用手册
└── run_gui.py                # GUI 启动脚本（新增）
```

## 使用方式

### GUI 方式（推荐）
```bash
agentgen-gui
```

### CLI 方式
```bash
# 快速生成
agentgen generate "创建客服助手" -o output.yml

# 交互配置
agentgen config -o my_agent.yml
```

### Python API
```python
from agentgen import AgentBuilder, AgentConfig

config = AgentConfig(
    name="客服助手",
    model_provider="aliyun",
    model_name="qwen-plus",
)

builder = AgentBuilder()
dsl = builder.from_config(config)
builder.export(dsl, "output.yml")
```

## 技术特点

1. **Dify 0.5.0 兼容** - 生成的 DSL 完全兼容 Dify 0.5.0 版本
2. **国产模型优先** - 默认配置 5 家主流国产模型
3. **灵活配置** - 支持 Base URL 和 API Key 自定义
4. **多界面支持** - GUI、CLI、API 三种使用方式
5. **模板系统** - 6 种预定义提示词模板
6. **实时预览** - GUI 支持 DSL 实时预览

## 测试覆盖

- ✅ 意图解析测试（6 个测试）
- ✅ 工作流生成测试（4 个测试）
- ✅ DSL 导出测试（5 个测试）
- ✅ AgentBuilder 测试（4 个测试）
- ✅ 集成测试（3 个测试）

总计：**22 个测试用例，全部通过**

## 输出示例

生成的 DSL 文件（Dify 0.5.0 格式）：

```yaml
version: 0.5.0
kind: app
app:
  name: 客服助手
  description: 专业的客服代表
  mode: advanced-chat
  icon: 💁
  icon_background: '#2563EB'
workflow:
  graph:
    nodes:
    - id: start
      data:
        type: start
        title: 开始
    - id: llm
      data:
        type: llm
        title: AI 响应
        model:
          name: qwen-plus
          provider: aliyun
        prompt_template:
        - role: system
          text: 你是公司的客服代表
        - role: user
          text: 客户咨询：{{#sys.query#}}
    - id: answer
      data:
        type: answer
        answer: '{{#llm.text#}}'
    edges:
    - source: start
      target: llm
    - source: llm
      target: answer
```

## 后续优化建议

1. **模型测试** - 添加实际 API 调用测试
2. **更多模板** - 扩展提示词模板库
3. **批量生成** - 支持批量生成多个智能体
4. **版本管理** - DSL 配置版本控制
5. **云端同步** - 配置云端同步功能
6. **插件系统** - 支持自定义节点类型

## 相关资源

- [快速开始](QUICKSTART.md)
- [使用手册](USAGE.md)
- [国产模型指南](docs/chinese_models_guide.md)
- [Dify 官方文档](https://docs.dify.ai/)

## 许可证

MIT License
