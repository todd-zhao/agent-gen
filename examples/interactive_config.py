"""
交互式配置示例 - 演示如何使用配置器创建智能体
"""

import sys
if sys.platform == 'win32':
    sys.stdout.reconfigure(encoding='utf-8')

from agentgen import AgentBuilder, InteractiveConfigurator, PromptTemplateManager


def example_interactive_config():
    """示例：使用交互式配置器"""
    print("=" * 50)
    print("示例：交互式配置智能体")
    print("=" * 50)
    
    # 创建配置器
    configurator = InteractiveConfigurator()
    
    # 启动配置流程
    config = configurator.configure()
    
    # 显示可用模板
    print("\n📋 可用的提示词模板：")
    PromptTemplateManager.show_templates()
    
    # 应用模板（可选）
    template_name = input("\n输入模板名称应用（留空跳过）：").strip()
    if template_name:
        if PromptTemplateManager.apply_template(config, template_name):
            print(f"✅ 已应用模板：{template_name}")
        else:
            print(f"❌ 模板不存在：{template_name}")
    
    # 生成 DSL
    print("\n正在生成 DSL...")
    builder = AgentBuilder()
    dsl = builder.from_config(config)
    
    # 导出
    output_path = builder.export(dsl, "examples/configured_agent.yml", "yaml")
    print(f"✅ DSL 文件已生成：{output_path}")
    
    # 显示配置摘要
    print("\n📋 配置摘要：")
    print(f"  名称：{config.name}")
    print(f"  模型：{config.model_provider}/{config.model_name}")
    print(f"  应用类型：{config.app_type}")
    print(f"  系统提示词：{config.system_prompt[:50]}...")


def example_quick_config():
    """示例：快速配置"""
    print("\n" + "=" * 50)
    print("示例：快速配置智能体")
    print("=" * 50)
    
    from agentgen.core.configurator import AgentConfig
    
    # 创建配置
    config = AgentConfig(
        name="客服助手",
        description="专业的客服代表，解答客户问题",
        icon="💁",
        model_provider="openai",
        model_name="gpt-4",
        temperature=0.7,
        system_prompt="你是公司的客服代表，负责解答客户问题，处理投诉和建议。请保持专业、友好的态度。",
        prompt_template="客户咨询：{{#sys.query#}}\n\n相关信息：{{#context#}}\n\n请以专业、友好的态度回复客户。",
        app_type="chatbot",
        needs_knowledge_base=True,
        opening_statement="您好！我是客服助手，有什么可以帮您？",
        suggested_questions=[
            "产品如何使用？",
            "如何申请退款？",
            "发货时间是多久？",
        ],
    )
    
    # 生成 DSL
    builder = AgentBuilder()
    dsl = builder.from_config(config)
    
    # 导出
    output_path = builder.export(dsl, "examples/customer_service_quick.yml", "yaml")
    print(f"✅ DSL 文件已生成：{output_path}")


def example_use_template():
    """示例：使用预定义模板"""
    print("\n" + "=" * 50)
    print("示例：使用预定义模板")
    print("=" * 50)
    
    from agentgen.core.configurator import AgentConfig
    
    # 创建基础配置
    config = AgentConfig(
        name="代码助手",
        description="帮助开发者编写代码",
        icon="💻",
        model_provider="anthropic",
        model_name="claude-3-sonnet",
        app_type="chatbot",
    )
    
    # 应用代码助手模板
    if PromptTemplateManager.apply_template(config, "code_assistant"):
        print("✅ 已应用代码助手模板")
    
    # 显示应用的提示词
    print(f"\n系统提示词：\n{config.system_prompt}")
    print(f"\n提示词模板：\n{config.prompt_template}")
    
    # 生成 DSL
    builder = AgentBuilder()
    dsl = builder.from_config(config)
    
    # 导出
    output_path = builder.export(dsl, "examples/code_assistant_template.yml", "yaml")
    print(f"\n✅ DSL 文件已生成：{output_path}")


def example_model_selection():
    """示例：选择不同的模型提供商"""
    print("\n" + "=" * 50)
    print("示例：选择模型提供商")
    print("=" * 50)
    
    from agentgen.core.configurator import MODEL_PROVIDERS, AgentConfig
    
    # 显示可用提供商
    print("\n可用的模型提供商：")
    for provider in MODEL_PROVIDERS.values():
        print(f"  {provider.name} ({provider.id})")
        print(f"    模型：{', '.join(provider.models[:3])}...")
    
    # 创建使用不同模型的配置
    configs = [
        AgentConfig(
            name="OpenAI 助手",
            model_provider="openai",
            model_name="gpt-4o",
        ),
        AgentConfig(
            name="Claude 助手",
            model_provider="anthropic",
            model_name="claude-3-5-sonnet",
        ),
        AgentConfig(
            name="智谱助手",
            model_provider="zhipu",
            model_name="glm-4",
        ),
        AgentConfig(
            name="本地模型助手",
            model_provider="local",
            model_name="llama3",
        ),
    ]
    
    for i, config in enumerate(configs, 1):
        print(f"\n{i}. {config.name}: {config.model_provider}/{config.model_name}")


def main():
    """运行示例"""
    print("\n🤖 AgentGen 配置示例\n")
    
    # 示例 1：使用模板
    example_use_template()
    
    # 示例 2：快速配置
    example_quick_config()
    
    # 示例 3：模型选择
    example_model_selection()
    
    # 示例 4：交互式配置（需要用户输入）
    # 取消注释以启用
    # example_interactive_config()
    
    print("\n" + "=" * 50)
    print("所有示例运行完成！")
    print("=" * 50)
    print("\n💡 提示：运行 'agentgen config -o output.yml' 启动交互模式")


if __name__ == "__main__":
    main()
