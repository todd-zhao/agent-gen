# LLM 集成指南

AgentGen 现已集成大模型能力，可以智能分析需求、生成提示词、设计工作流。

## 新增功能

### 1. LLM 客户端

支持多种国产大模型的统一 API 接口：

```python
from agentgen import create_client, quick_chat

# 方式 1：快速使用
response = quick_chat(
    provider="aliyun",
    api_key="your-api-key",
    user_prompt="如何学习 Python？",
    model="qwen-plus",
)
print(response)

# 方式 2：使用客户端
client = create_client("aliyun", "api-key", model="qwen-plus")
response = client.chat_completion(
    system_prompt="你是一个 Python 导师",
    user_prompt="如何入门 Python？",
)
print(response.content)
```

### 2. 智能需求分析

使用 LLM 深度分析用户需求：

```python
from agentgen import SmartAgentBuilder, create_client

# 创建智能构建器
builder = SmartAgentBuilder()
builder.llm_client = create_client("aliyun", "api-key")

# 分析需求
analysis = builder.analyze_requirement(
    "我需要一个客服助手，能回答产品使用问题，连接知识库"
)

print(f"应用类型：{analysis.app_type}")
print(f"推荐模型：{analysis.suggested_model}")
print(f"系统提示词：{analysis.system_prompt}")
```

### 3. 提示词生成与优化

自动生成和优化提示词：

```python
from agentgen.llm import PromptOptimizer

optimizer = PromptOptimizer(llm_client)

# 生成提示词
result = optimizer.generate(
    name="代码审查助手",
    description="帮助开发者审查代码",
    requirements=["分析代码问题", "提供改进建议"],
)

print(result["system_prompt"])
print(result["prompt_template"])

# 优化提示词
refined = optimizer.refine(
    system_prompt="你是客服助手",
    prompt_template="用户：{{#sys.query#}}",
    feedback="请更专业，更有同理心",
)
```

### 4. 智能构建 Agent

一键智能生成完整 Agent：

```python
from agentgen import create_smart_agent

# 智能构建（使用 LLM 分析）
dsl = create_smart_agent(
    description="创建数据分析助手，分析销售数据生成报告",
    provider="aliyun",
    api_key="your-api-key",
    output_path="smart_agent.yml",
)
```

## 支持的模型提供商

| 提供商 | 标识 | 默认模型 |
|--------|------|----------|
| 阿里云通义千问 | aliyun | qwen-plus |
| 深度求索 | deepseek | deepseek-chat |
| 智谱 AI | zhipu | glm-4 |
| 月之暗面 | kimi | moonshot-v1-32k |
| MiniMax | minimax | abab6.5-chat |

## 使用场景

### 场景 1：快速原型设计

当你需要快速创建一个 Agent 原型时：

```python
from agentgen import create_smart_agent

# 一句话生成
create_smart_agent(
    "创建翻译助手",
    provider="kimi",
    api_key="your-kimi-key",
    output_path="translator.yml",
)
```

### 场景 2：精细化设计

当你需要精细控制 Agent 行为时：

```python
from agentgen import SmartAgentBuilder, create_client

builder = SmartAgentBuilder()
builder.llm_client = create_client("aliyun", "api-key")

# 详细分析
analysis = builder.analyze_requirement("创建专业的法律文档分析助手")

# 根据分析结果手动调整配置
# ...

# 生成 DSL
dsl = builder.from_config(config)
```

### 场景 3：提示词优化

当你需要优化现有提示词时：

```python
from agentgen.llm import PromptOptimizer

optimizer = PromptOptimizer(llm_client)

# 评估
evaluation = optimizer.evaluate(
    system_prompt="...",
    prompt_template="...",
    scenario="客服场景",
)
print(f"评分：{evaluation['scores']}")
print(f"建议：{evaluation['feedback']}")

# 优化
refined = optimizer.refine(
    system_prompt=original_system,
    prompt_template=original_template,
    feedback=evaluation['feedback'],
)
```

## 最佳实践

### 1. 选择合适的模型

| 场景 | 推荐模型 | 理由 |
|------|---------|------|
| 通用对话 | Qwen-Plus / GLM-4 | 性能均衡 |
| 代码相关 | DeepSeek-Coder | 专业能力强 |
| 长文档 | Kimi-128k | 上下文窗口大 |
| 成本控制 | DeepSeek / Qwen-Turbo | 价格低 |

### 2. 提示词设计原则

**好的系统提示词**：
```
你是专业的客服代表，负责解答产品使用问题。
- 保持耐心和专业
- 提供清晰、具体的答案
- 必要时引导用户查看更多信息
```

**好的提示词模板**：
```
客户咨询：{{#sys.query#}}

相关产品文档：{{#context#}}

请以专业、友好的态度回复客户，提供具体的解决方案。
```

### 3. 工作流设计

简单场景（对话型）：
```
开始 → LLM 处理 → 回答
```

复杂场景（工作流型）：
```
开始 → 问题分类 → [简单问题→LLM→回答]
              → [复杂问题→知识检索→LLM→回答]
```

## API Key 管理

### 环境变量方式

创建 `.env` 文件：
```bash
ALIYUN_API_KEY=your-aliyun-key
DEEPSEEK_API_KEY=your-deepseek-key
```

代码中使用：
```python
import os
from dotenv import load_dotenv

load_dotenv()
api_key = os.getenv("ALIYUN_API_KEY")
```

### 配置文件方式

创建 `~/.agentgen/config.json`：
```json
{
  "aliyun": {"api_key": "your-key"},
  "deepseek": {"api_key": "your-key"}
}
```

## 流式输出

支持流式输出，实时显示分析过程：

```python
from agentgen.core.smart_builder import LLMAnalysisStream

builder = SmartAgentBuilder()
builder.llm_client = create_client("aliyun", "api-key")

def on_chunk(chunk):
    print(chunk, end="", flush=True)

stream = LLMAnalysisStream(builder, "创建客服助手", callback=on_chunk)
analysis = stream.start()
```

## 错误处理

```python
from agentgen.llm import LLMError

try:
    response = client.chat_completion("...", "...")
except LLMError as e:
    print(f"LLM 请求失败：{e}")
except Exception as e:
    print(f"其他错误：{e}")
```

## 性能优化

### 1. 复用客户端

```python
# 推荐：复用客户端
client = create_client("aliyun", "api-key")
for task in tasks:
    response = client.chat_completion("...", "...")

# 不推荐：每次都创建新客户端
for task in tasks:
    client = create_client("aliyun", "api-key")
    response = client.chat_completion("...", "...")
```

### 2. 批量处理

```python
# 使用适当的 max_tokens
client = create_client("aliyun", "api-key", max_tokens=2048)

# 设置合理的超时
client = create_client("aliyun", "api-key", timeout=60)
```

## 示例代码

完整示例请参考：
- `examples/llm_enhanced.py` - LLM 功能示例
- `examples/smart_builder.py` - 智能构建器示例

## 下一步

1. 配置你的 API Key
2. 运行 `examples/llm_enhanced.py` 体验功能
3. 尝试用智能构建器创建你的第一个 Agent
4. 根据需要调整和优化提示词

## 相关资源

- [国产模型配置指南](docs/chinese_models_guide.md)
- [提示词最佳实践](docs/prompt_best_practices.md)
- [API 参考文档](https://github.com/your-org/agentgen/wiki/LLM-API)
