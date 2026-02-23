# AgentGen 快速开始指南

## 安装

```bash
# 进入项目目录
cd D:\coding\AgentGen

# 安装依赖
pip install -e .
```

## 使用方式

### 方式一：GUI 图形界面（推荐新手）

```bash
# 启动 GUI
agentgen-gui

# 或者
python run_gui.py
```

**使用步骤**：

1. **配置模型**
   - 打开"模型配置"选项卡
   - 选择模型提供商（如阿里云通义千问）
   - 输入 API Key（从对应平台获取）

2. **设置基本信息**
   - 输入智能体名称（如"客服助手"）
   - 填写描述
   - 选择图标

3. **编写提示词**
   - 可选择预定义模板快速开始
   - 或自定义系统提示词和回复模板

4. **配置功能**
   - 根据需要启用知识库、网络搜索等功能
   - 设置开场白和推荐问题

5. **生成并导出**
   - 点击"预览 DSL"查看配置
   - 点击"生成并保存"导出文件
   - 将生成的 YAML 文件导入 Dify 平台

### 方式二：命令行交互模式

```bash
# 启动交互配置向导
agentgen config -o my_agent.yml
```

然后根据提示逐步配置：
- 基本信息
- 模型选择
- 提示词编写
- 功能配置
- 对话设置

### 方式三：命令行快速生成

```bash
# 一句话生成智能体
agentgen generate "创建一个客服问答助手" -o output.yml

# 带详细信息
agentgen generate "创建一个代码生成助手" -o code.yml --verbose
```

### 方式四：Python API

```python
from agentgen import AgentBuilder, AgentConfig

# 创建配置
config = AgentConfig(
    name="客服助手",
    description="专业的客服代表",
    model_provider="aliyun",
    model_name="qwen-plus",
    system_prompt="你是公司的客服代表，负责解答客户问题。",
    prompt_template="客户咨询：{{#sys.query#}}\n\n请专业地回复客户。",
)

# 生成 DSL
builder = AgentBuilder()
dsl = builder.from_config(config)

# 导出文件
builder.export(dsl, "customer_service.yml")
```

## 获取 API Key

### 阿里云通义千问
1. 访问：https://dashscope.console.aliyun.com/apiKey
2. 登录/注册阿里云账号
3. 创建 API Key
4. 复制并配置到 AgentGen

### 深度求索 DeepSeek
1. 访问：https://platform.deepseek.com/api_keys
2. 注册/登录
3. 创建 API Key

### 智谱 AI GLM
1. 访问：https://open.bigmodel.cn/usercenter/apikeys
2. 注册/登录
3. 创建 API Key

### 月之暗面 Kimi
1. 访问：https://platform.moonshot.cn/console/api-keys
2. 注册/登录
3. 创建 API Key

### MiniMax
1. 访问：https://platform.minimaxi.com/user-center/basic-information/interface-key
2. 注册/登录
3. 创建 API Key

## 导入到 Dify

1. 使用 AgentGen 生成 DSL 文件（.yml 格式）
2. 登录 Dify 平台
3. 进入"应用管理"
4. 点击"导入 DSL"
5. 选择生成的 YAML 文件
6. 确认导入
7. 在 Dify 中编辑和发布

## 示例

### 示例 1：客服问答助手

```bash
agentgen generate "创建一个客服问答助手，能够基于知识库回答用户问题" -o customer_service.yml
```

### 示例 2：代码生成助手

```bash
agentgen generate "创建一个代码生成助手，帮助开发者编写 Python 代码" -o code_assistant.yml
```

### 示例 3：数据分析工作流

```bash
agentgen generate "创建一个数据分析工作流，首先处理数据，然后分析，最后生成报告" -o analysis.yml
```

## 常见问题

### Q: GUI 无法启动？
A: 确保已安装 tkinter：`pip install tk`（Linux 可能需要 `sudo apt install python3-tk`）

### Q: 生成的 DSL 无法导入 Dify？
A: 确保 Dify 版本为 0.5.0 或更高版本

### Q: 如何使用自定义模型？
A: 在 GUI 的"模型配置"中填写自定义的 Base URL 和 API Key

### Q: API Key 安全吗？
A: API Key 仅保存在本地，不会上传

## 下一步

- 查看 [国产模型配置指南](docs/chinese_models_guide.md) 了解各模型特点
- 查看 [使用手册](USAGE.md) 了解高级功能
- 尝试不同的提示词模板优化效果
