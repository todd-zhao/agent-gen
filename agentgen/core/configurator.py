"""
交互式配置模块

提供用户友好的配置界面，支持大模型选择、提示词编写等功能
"""

from __future__ import annotations

import sys
from dataclasses import dataclass, field
from typing import Optional


@dataclass
class ModelProvider:
    """模型提供商配置"""
    id: str
    name: str
    models: list[str]
    default_model: str


# 预定义的模型提供商配置
MODEL_PROVIDERS = {
    "openai": ModelProvider(
        id="openai",
        name="OpenAI",
        models=["gpt-4", "gpt-4-turbo", "gpt-3.5-turbo", "gpt-4o", "gpt-4o-mini"],
        default_model="gpt-4",
    ),
    "anthropic": ModelProvider(
        id="anthropic",
        name="Anthropic",
        models=["claude-3-opus", "claude-3-sonnet", "claude-3-haiku", "claude-3-5-sonnet"],
        default_model="claude-3-sonnet",
    ),
    "azure": ModelProvider(
        id="azure",
        name="Azure OpenAI",
        models=["gpt-4", "gpt-35-turbo"],
        default_model="gpt-4",
    ),
    "zhipu": ModelProvider(
        id="zhipu",
        name="智谱 AI",
        models=["glm-4", "glm-3-turbo", "glm-4-flash"],
        default_model="glm-4",
    ),
    "baichuan": ModelProvider(
        id="baichuan",
        name="百川智能",
        models=["Baichuan2-53B", "Baichuan2-Turbo", "Baichuan3-Turbo"],
        default_model="Baichuan2-Turbo",
    ),
    "aliyun": ModelProvider(
        id="aliyun",
        name="阿里云通义",
        models=["qwen-turbo", "qwen-plus", "qwen-max"],
        default_model="qwen-plus",
    ),
    "local": ModelProvider(
        id="local",
        name="本地模型 (Ollama)",
        models=["llama2", "llama3", "mistral", "qwen2"],
        default_model="llama2",
    ),
}


@dataclass
class AgentConfig:
    """智能体配置"""
    # 基本信息
    name: str = ""
    description: str = ""
    icon: str = "🤖"
    
    # 模型配置
    model_provider: str = "openai"
    model_name: str = "gpt-4"
    temperature: float = 0.7
    max_tokens: int = 2048
    top_p: float = 1.0
    
    # 提示词配置
    system_prompt: str = "你是一个有用的 AI 助手。"
    prompt_template: str = ""
    
    # 功能配置
    app_type: str = "chatbot"  # chatbot 或 workflow
    needs_knowledge_base: bool = False
    needs_web_search: bool = False
    needs_code_execution: bool = False
    needs_http_request: bool = False
    
    # 对话配置
    opening_statement: str = ""
    suggested_questions: list[str] = field(default_factory=list)
    
    # 高级配置
    enable_context: bool = True
    enable_memory: bool = True
    max_history_turns: int = 10


class InteractiveConfigurator:
    """
    交互式配置器
    
    提供命令行交互界面，引导用户完成智能体配置
    """
    
    def __init__(self):
        self.config = AgentConfig()
    
    def configure(self) -> AgentConfig:
        """
        启动配置流程
        
        Returns:
            AgentConfig: 配置结果
        """
        print("\n🤖 AgentGen 智能体配置向导")
        print("=" * 50)
        
        self._configure_basic_info()
        self._configure_model()
        self._configure_prompts()
        self._configure_features()
        self._configure_conversation()
        
        print("\n" + "=" * 50)
        print("✅ 配置完成！")
        self._print_summary()
        
        return self.config
    
    def _configure_basic_info(self) -> None:
        """配置基本信息"""
        print("\n📋 第一步：基本信息")
        print("-" * 30)
        
        # 名称
        name = self._input_with_default(
            "智能体名称",
            self.config.name or "AI 助手"
        )
        self.config.name = name
        
        # 描述
        description = self._input_with_default(
            "智能体描述",
            self.config.description or "一个有用的 AI 助手"
        )
        self.config.description = description
        
        # 图标
        print("\n可选图标：🤖 ✍️ 📊 🔍 💻 🌐 📈 🏷️ 📥 📝")
        icon = self._input_with_default("图标", "🤖")
        self.config.icon = icon
    
    def _configure_model(self) -> None:
        """配置模型"""
        print("\n🧠 第二步：选择大模型")
        print("-" * 30)
        
        # 显示提供商列表
        print("\n可用的模型提供商：")
        providers = list(MODEL_PROVIDERS.values())
        for i, provider in enumerate(providers, 1):
            print(f"  {i}. {provider.name} ({provider.id})")
        
        # 选择提供商
        while True:
            try:
                choice = input("\n请选择模型提供商 [1]: ").strip()
                if not choice:
                    choice = "1"
                idx = int(choice) - 1
                if 0 <= idx < len(providers):
                    provider = providers[idx]
                    break
                print("❌ 无效选择，请重新输入")
            except ValueError:
                print("❌ 请输入数字")
        
        self.config.model_provider = provider.id
        
        # 显示模型列表
        print(f"\n{provider.name} 可用模型：")
        for i, model in enumerate(provider.models, 1):
            print(f"  {i}. {model}")
        
        # 选择模型
        while True:
            try:
                choice = input(f"\n请选择模型 [{provider.default_model}]: ").strip()
                if not choice:
                    self.config.model_name = provider.default_model
                    break
                idx = int(choice) - 1
                if 0 <= idx < len(provider.models):
                    self.config.model_name = provider.models[idx]
                    break
                # 允许直接输入模型名
                self.config.model_name = choice
                break
            except ValueError:
                print("❌ 请输入数字")
        
        # 配置温度参数
        print("\n温度参数 (temperature) 控制输出的随机性：")
        print("  0.0 = 确定性最高，0.7 = 平衡，1.0 = 最随机")
        temp = self._input_with_float("温度参数", 0.7, 0.0, 2.0)
        self.config.temperature = temp
        
        # 配置最大 token 数
        max_tokens = self._input_with_int("最大 Token 数", 2048, 100, 32000)
        self.config.max_tokens = max_tokens
    
    def _configure_prompts(self) -> None:
        """配置提示词"""
        print("\n📝 第三步：编写提示词")
        print("-" * 30)
        
        print("\n系统提示词 (System Prompt)：")
        print("用于设定 AI 的角色和行为准则")
        print("输入多行内容，空行结束：")
        
        lines = []
        while True:
            line = input()
            if line == "":
                if lines:
                    break
                continue
            lines.append(line)
        
        if lines:
            self.config.system_prompt = "\n".join(lines)
        
        print("\n提示词模板 (Prompt Template)：")
        print("用于定义用户输入的处理方式，留空使用默认模板")
        print("可用变量：{{#sys.query#}} - 用户输入，{{#context#}} - 上下文")
        print("输入多行内容，空行结束：")
        
        lines = []
        while True:
            line = input()
            if line == "":
                break
            lines.append(line)
        
        if lines:
            self.config.prompt_template = "\n".join(lines)
        else:
            # 使用默认模板
            self.config.prompt_template = "请根据以下信息响应用户：\n\n{{#context#}}\n\n用户：{{#sys.query#}}\n\n助手："
    
    def _configure_features(self) -> None:
        """配置功能"""
        print("\n🔧 第四步：配置功能")
        print("-" * 30)
        
        features = [
            ("knowledge_base", "知识库检索", "是否需要从知识库检索信息"),
            ("web_search", "网络搜索", "是否需要联网搜索实时信息"),
            ("code_execution", "代码执行", "是否需要执行代码"),
            ("http_request", "HTTP 请求", "是否需要调用外部 API"),
        ]
        
        for attr, name, desc in features:
            print(f"\n{name}: {desc}")
            choice = input(f"  启用 {name}? [y/N]: ").strip().lower()
            setattr(self.config, f"needs_{attr}", choice in ["y", "yes", "1"])
        
        # 应用类型
        print("\n应用类型：")
        print("  1. 对话型 (Chatbot) - 适合问答、聊天场景")
        print("  2. 工作流型 (Workflow) - 适合多步骤处理场景")
        
        while True:
            choice = input("请选择应用类型 [1]: ").strip()
            if not choice:
                choice = "1"
            if choice == "1":
                self.config.app_type = "chatbot"
                break
            elif choice == "2":
                self.config.app_type = "workflow"
                break
            print("❌ 无效选择")
    
    def _configure_conversation(self) -> None:
        """配置对话设置"""
        print("\n💬 第五步：对话设置")
        print("-" * 30)
        
        # 开场白
        print("\n开场白（可选）：")
        opening = input("  输入开场白，留空跳过：").strip()
        if opening:
            self.config.opening_statement = opening
        
        # 推荐问题
        print("\n推荐问题（可选，每行一个，空行结束）：")
        questions = []
        while True:
            q = input("  > ")
            if q == "":
                break
            questions.append(q)
        
        if questions:
            self.config.suggested_questions = questions
        else:
            # 使用默认推荐问题
            self.config.suggested_questions = [
                "你能帮我做什么？",
                "如何使用这个功能？",
                "有什么使用建议吗？",
            ]
    
    def _print_summary(self) -> None:
        """打印配置摘要"""
        print(f"\n📋 配置摘要：")
        print(f"  名称：{self.config.name}")
        print(f"  描述：{self.config.description}")
        print(f"  图标：{self.config.icon}")
        print(f"  模型：{self.config.model_provider}/{self.config.model_name}")
        print(f"  温度：{self.config.temperature}")
        print(f"  最大 Token: {self.config.max_tokens}")
        print(f"  应用类型：{self.config.app_type}")
        print(f"  功能：")
        print(f"    - 知识库：{'✓' if self.config.needs_knowledge_base else '✗'}")
        print(f"    - 网络搜索：{'✓' if self.config.needs_web_search else '✗'}")
        print(f"    - 代码执行：{'✓' if self.config.needs_code_execution else '✗'}")
        print(f"    - HTTP 请求：{'✓' if self.config.needs_http_request else '✗'}")
    
    def _input_with_default(self, prompt: str, default: str) -> str:
        """带默认值的输入"""
        value = input(f"  {prompt} [{default}]: ").strip()
        return value if value else default
    
    def _input_with_float(self, prompt: str, default: float, min_val: float, max_val: float) -> float:
        """带范围验证的浮点数输入"""
        while True:
            value = input(f"  {prompt} [{default}]: ").strip()
            if not value:
                return default
            try:
                num = float(value)
                if min_val <= num <= max_val:
                    return num
                print(f"❌ 请输入 {min_val}-{max_val} 之间的数字")
            except ValueError:
                print("❌ 请输入有效的数字")
    
    def _input_with_int(self, prompt: str, default: int, min_val: int, max_val: int) -> int:
        """带范围验证的整数输入"""
        while True:
            value = input(f"  {prompt} [{default}]: ").strip()
            if not value:
                return default
            try:
                num = int(value)
                if min_val <= num <= max_val:
                    return num
                print(f"❌ 请输入 {min_val}-{max_val} 之间的数字")
            except ValueError:
                print("❌ 请输入有效的整数")


class PromptTemplateManager:
    """
    提示词模板管理器
    
    提供预定义的提示词模板，支持模板保存和加载
    """
    
    # 预定义的提示词模板
    TEMPLATES = {
        "qa": {
            "name": "问答助手",
            "system_prompt": "你是一个专业的问答助手，擅长根据提供的信息准确回答用户问题。",
            "prompt_template": "请根据以下信息回答用户的问题：\n\n{{#context#}}\n\n用户问题：{{#sys.query#}}\n\n请提供准确、详细的回答。",
        },
        "customer_service": {
            "name": "客服助手",
            "system_prompt": "你是公司的客服代表，负责解答客户问题，处理投诉和建议。请保持专业、友好的态度。",
            "prompt_template": "客户咨询：{{#sys.query#}}\n\n相关信息：{{#context#}}\n\n请以专业、友好的态度回复客户。",
        },
        "code_assistant": {
            "name": "代码助手",
            "system_prompt": "你是一个专业的程序员，擅长编写清晰、高效、可维护的代码。你会提供代码示例和详细解释。",
            "prompt_template": "编程需求：{{#sys.query#}}\n\n请生成完整、可运行的代码，并附带必要的注释说明。",
        },
        "translator": {
            "name": "翻译助手",
            "system_prompt": "你是一个专业的翻译，擅长提供准确、流畅、符合语境的翻译。你会保留原文的格式和语气。",
            "prompt_template": "请将以下内容翻译成目标语言：\n\n原文：{{#sys.query#}}\n\n请提供准确、流畅的翻译。",
        },
        "analyst": {
            "name": "数据分析助手",
            "system_prompt": "你是一个数据分析专家，擅长分析数据、提供洞察和建议。",
            "prompt_template": "分析需求：{{#sys.query#}}\n\n数据/背景：{{#context#}}\n\n请提供详细的分析结果和洞察。",
        },
        "writer": {
            "name": "写作助手",
            "system_prompt": "你是一个优秀的内容创作者，擅长生成高质量、有吸引力的文本内容。",
            "prompt_template": "写作需求：{{#sys.query#}}\n\n请生成符合要求的高质量内容。",
        },
    }
    
    @classmethod
    def list_templates(cls) -> list[str]:
        """列出所有模板名称"""
        return list(cls.TEMPLATES.keys())
    
    @classmethod
    def get_template(cls, name: str) -> Optional[dict]:
        """获取指定模板"""
        return cls.TEMPLATES.get(name)
    
    @classmethod
    def show_templates(cls) -> None:
        """显示所有模板"""
        print("\n可用的提示词模板：")
        print("-" * 30)
        for key, template in cls.TEMPLATES.items():
            print(f"  {key}: {template['name']}")
    
    @classmethod
    def apply_template(cls, config: AgentConfig, template_name: str) -> bool:
        """
        应用模板到配置
        
        Args:
            config: 智能体配置
            template_name: 模板名称
            
        Returns:
            是否成功应用
        """
        template = cls.get_template(template_name)
        if template:
            config.system_prompt = template["system_prompt"]
            config.prompt_template = template["prompt_template"]
            return True
        return False
