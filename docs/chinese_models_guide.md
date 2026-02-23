# 国产模型配置指南

AgentGen 支持主流国产大语言模型，通过配置 API Key 即可使用。

## 支持的国产模型

| 厂商 | 模型系列 | 获取 API Key |
|------|---------|-------------|
| 阿里云 | 通义千问 (Qwen) | https://dashscope.console.aliyun.com/apiKey |
| 深度求索 | DeepSeek | https://platform.deepseek.com/api_keys |
| 智谱 AI | GLM | https://open.bigmodel.cn/usercenter/apikeys |
| 月之暗面 | Kimi | https://platform.moonshot.cn/console/api-keys |
| MiniMax | ABAB | https://platform.minimaxi.com/user-center/basic-information/interface-key |

## 配置方法

### 方法一：使用 GUI 界面（推荐）

1. 启动 GUI：`agentgen-gui`
2. 切换到"模型配置"选项卡
3. 选择模型提供商
4. 输入 API Key
5. 点击"保存配置"

### 方法二：配置文件

在用户目录下创建配置文件 `~/.agentgen/config.json`：

```json
{
  "aliyun": {
    "api_key": "your-aliyun-api-key"
  },
  "deepseek": {
    "api_key": "your-deepseek-api-key"
  },
  "zhipu": {
    "api_key": "your-zhipu-api-key"
  },
  "kimi": {
    "api_key": "your-kimi-api-key"
  },
  "minimax": {
    "api_key": "your-minimax-api-key"
  }
}
```

## 各模型默认配置

### 阿里云通义千问

```yaml
provider: aliyun
base_url: https://dashscope.aliyuncs.com/compatible-mode/v1
models:
  - qwen-turbo      # 速度快，成本低
  - qwen-plus       # 性能均衡（默认）
  - qwen-max        # 最强性能
  - qwen-max-longcontext  # 长文本处理
```

**推荐场景**：
- `qwen-turbo`: 简单问答、实时交互
- `qwen-plus`: 通用场景、复杂任务
- `qwen-max`: 高难度推理、专业领域

### 深度求索 DeepSeek

```yaml
provider: deepseek
base_url: https://api.deepseek.com
models:
  - deepseek-chat    # 对话模型（默认）
  - deepseek-coder   # 代码专用
```

**推荐场景**：
- `deepseek-chat`: 通用对话、内容创作
- `deepseek-coder`: 代码生成、代码解释

**价格优势**：DeepSeek 以超高性价比著称，适合预算有限的场景。

### 智谱 AI GLM

```yaml
provider: zhipu
base_url: https://open.bigmodel.cn/api/paas/v4
models:
  - glm-4           # 最强性能（默认）
  - glm-4-flash     # 快速响应
  - glm-3-turbo     # 经济实惠
```

**推荐场景**：
- `glm-4`: 复杂任务、专业领域
- `glm-4-flash`: 快速交互、简单任务
- `glm-3-turbo`: 大规模调用、成本敏感

### 月之暗面 Kimi

```yaml
provider: kimi
base_url: https://api.moonshot.cn/v1
models:
  - moonshot-v1-8k     # 标准版
  - moonshot-v1-32k    # 长文本版（默认）
  - moonshot-v1-128k   # 超长文本版
```

**推荐场景**：
- `moonshot-v1-8k`: 日常对话、文档处理
- `moonshot-v1-32k`: 长文档分析、论文阅读
- `moonshot-v1-128k`: 书籍分析、法律文档

**特色**：Kimi 以超长上下文窗口著称，适合处理长文档。

### MiniMax

```yaml
provider: minimax
base_url: https://api.minimax.chat/v1
models:
  - abab6.5-chat    # 通用对话（默认）
  - abab6.5s-chat   # 快速版
  - abab6.5t-chat   # 专业版
```

**推荐场景**：
- `abab6.5-chat`: 通用场景
- `abab6.5s-chat`: 实时交互
- `abab6.5t-chat`: 专业领域任务

## 自定义模型配置

AgentGen 支持任何兼容 OpenAI API 格式的模型服务。

### 使用本地模型（Ollama）

```yaml
provider: local
base_url: http://localhost:11434/v1
api_key: ollama  # Ollama 默认不需要 API Key
models:
  - llama3
  - qwen2
  - mistral
```

### 使用其他兼容服务

```yaml
provider: custom
base_url: https://your-api-server.com/v1
api_key: your-api-key
models:
  - your-model-name
```

## 模型选择建议

### 按场景选择

| 场景 | 推荐模型 | 理由 |
|------|---------|------|
| 客服问答 | Kimi / Qwen-Plus | 响应准确、成本适中 |
| 代码生成 | DeepSeek-Coder | 代码能力专业 |
| 长文档分析 | Kimi-128k | 超长上下文 |
| 实时交互 | Qwen-Turbo / GLM-Flash | 响应速度快 |
| 复杂推理 | GLM-4 / Qwen-Max | 推理能力强 |
| 成本控制 | DeepSeek / GLM-3-Turbo | 价格低廉 |

### 按预算选择

| 预算 | 推荐方案 |
|------|---------|
| 免费试用 | 各平台新用户额度 |
| 低成本 | DeepSeek、GLM-3-Turbo |
| 中等预算 | Qwen-Plus、Kimi-32k |
| 高性能 | GLM-4、Qwen-Max |

## 获取 API Key 步骤（以阿里云为例）

1. 访问 https://dashscope.console.aliyun.com/
2. 登录/注册阿里云账号
3. 进入"API-KEY 管理"页面
4. 点击"创建新的 API-KEY"
5. 复制生成的 API Key
6. 在 AgentGen 中配置

## 常见问题

### Q: API Key 安全吗？

A: API Key 仅保存在本地配置文件中，不会上传到任何服务器。

### Q: 如何切换模型？

A: 在 GUI 的"模型配置"选项卡中选择不同的提供商即可。

### Q: 可以混合使用多个模型吗？

A: 当前版本支持为不同智能体配置不同模型。

### Q: 国内访问有问题？

A: 所有国产模型均提供国内 API 端点，访问速度快。

### Q: 如何查看用量？

A: 登录各模型平台的控制台查看 API 调用统计。

## 费用参考（2024 年）

| 模型 | 输入价格 (元/1K tokens) | 输出价格 (元/1K tokens) |
|------|----------------------|----------------------|
| Qwen-Turbo | 0.002 | 0.006 |
| Qwen-Plus | 0.004 | 0.012 |
| DeepSeek-Chat | 0.001 | 0.002 |
| GLM-4 | 0.1 | 0.1 |
| Kimi-32k | 0.024 | 0.024 |
| MiniMax | 0.015 | 0.015 |

*注：价格可能变动，请以官方公布为准*

## 相关链接

- [阿里云 DashScope 文档](https://help.aliyun.com/zh/dashscope/)
- [DeepSeek API 文档](https://platform.deepseek.com/api-docs/)
- [智谱 AI API 文档](https://open.bigmodel.cn/dev/api)
- [Kimi API 文档](https://platform.moonshot.cn/docs)
- [MiniMax API 文档](https://platform.minimaxi.com/document)
