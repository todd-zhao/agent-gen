"""
LLM 增强功能示例

演示如何使用大模型来智能分析需求、生成提示词
"""

import sys
if sys.platform == 'win32':
    sys.stdout.reconfigure(encoding='utf-8')

from agentgen import SmartAgentBuilder, create_client, create_smart_agent
from agentgen.core.configurator import AgentConfig


def example_smart_analysis():
    """示例 1：使用 LLM 智能分析需求"""
    print("=" * 60)
    print("示例 1: LLM 智能需求分析")
    print("=" * 60)
    
    # 注意：需要替换为真实的 API Key
    API_KEY = "your-api-key-here"
    PROVIDER = "aliyun"  # 或 deepseek, zhipu, kimi, minimax
    
    try:
        # 创建智能构建器
        builder = SmartAgentBuilder()
        
        # 创建 LLM 客户端
        llm_client = create_client(
            provider=PROVIDER,
            api_key=API_KEY,
            model="qwen-plus",
        )
        builder.llm_client = llm_client
        
        # 分析需求
        description = "我需要一个客服助手，能够回答用户关于产品使用的问题，最好能连接知识库"
        
        print(f"\n用户需求：{description}")
        print("\n正在分析...\n")
        
        analysis = builder.analyze_requirement(description)
        
        # 显示分析结果
        print(f"✅ 分析完成！")
        print(f"\n📋 分析结果：")
        print(f"  名称：{analysis.name}")
        print(f"  类型：{analysis.app_type}")
        print(f"  推荐模型：{analysis.suggested_provider}/{analysis.suggested_model}")
        print(f"  推荐理由：{analysis.reason}")
        print(f"\n🔧 功能需求：")
        print(f"  - 知识库：{'✓' if analysis.needs_knowledge_base else '✗'}")
        print(f"  - 网络搜索：{'✓' if analysis.needs_web_search else '✗'}")
        print(f"  - 代码执行：{'✓' if analysis.needs_code_execution else '✗'}")
        print(f"\n📝 系统提示词：")
        print(f"  {analysis.system_prompt[:100]}...")
        print(f"\n💡 分析详情：{analysis.analysis_details[:200]}...")
        
    except Exception as e:
        print(f"⚠️  需要配置 API Key 才能运行此示例")
        print(f"错误：{e}")


def example_prompt_generation():
    """示例 2：使用 LLM 生成提示词"""
    print("\n" + "=" * 60)
    print("示例 2: LLM 生成提示词")
    print("=" * 60)
    
    API_KEY = "your-api-key-here"
    PROVIDER = "aliyun"
    
    try:
        llm_client = create_client(PROVIDER, API_KEY)
        
        from agentgen.llm.prompt_optimizer import PromptOptimizer
        optimizer = PromptOptimizer(llm_client)
        
        print("\n正在生成提示词...\n")
        
        result = optimizer.generate(
            name="代码审查助手",
            description="帮助开发者审查代码质量",
            app_type="chatbot",
            requirements=[
                "分析代码中的潜在问题",
                "提供改进建议",
                "遵循最佳实践",
            ],
            expected_outcome="详细的代码审查报告和改进建议",
            target_user="软件开发者",
        )
        
        print(f"✅ 提示词生成完成！")
        print(f"\n📝 系统提示词：")
        print(f"  {result['system_prompt']}")
        print(f"\n📄 提示词模板：")
        print(f"  {result['prompt_template']}")
        
    except Exception as e:
        print(f"⚠️  需要配置 API Key 才能运行此示例")
        print(f"错误：{e}")


def example_prompt_optimization():
    """示例 3：优化现有提示词"""
    print("\n" + "=" * 60)
    print("示例 3: LLM 优化提示词")
    print("=" * 60)
    
    API_KEY = "your-api-key-here"
    PROVIDER = "aliyun"
    
    try:
        llm_client = create_client(PROVIDER, API_KEY)
        
        from agentgen.llm.prompt_optimizer import PromptOptimizer
        optimizer = PromptOptimizer(llm_client)
        
        # 原始提示词
        original_system = "你是一个客服助手。"
        original_template = "用户问题：{{#sys.query#}}"
        
        print(f"\n原始系统提示词：{original_system}")
        print(f"原始提示词模板：{original_template}")
        print("\n正在优化...\n")
        
        result = optimizer.refine(
            system_prompt=original_system,
            prompt_template=original_template,
            feedback="请使提示词更加专业，增强同理心，提高回答质量",
        )
        
        print(f"✅ 优化完成！")
        print(f"\n📝 优化后的系统提示词：")
        print(f"  {result['system_prompt']}")
        print(f"\n📄 优化后的提示词模板：")
        print(f"  {result['prompt_template']}")
        print(f"\n💡 改进说明：")
        print(f"  {result.get('improvements', '')}")
        
    except Exception as e:
        print(f"⚠️  需要配置 API Key 才能运行此示例")
        print(f"错误：{e}")


def example_smart_build():
    """示例 4：智能构建完整 Agent"""
    print("\n" + "=" * 60)
    print("示例 4: 智能构建完整 Agent")
    print("=" * 60)
    
    API_KEY = "your-api-key-here"
    PROVIDER = "aliyun"
    
    try:
        description = "创建一个数据分析助手，能够帮助用户分析销售数据，生成可视化报告"
        
        print(f"\n用户需求：{description}")
        print("\n正在智能构建...\n")
        
        # 使用便捷函数
        dsl = create_smart_agent(
            description=description,
            provider=PROVIDER,
            api_key=API_KEY,
            # output_path="examples/smart_agent.yml",  # 取消注释以保存文件
        )
        
        print(f"✅ Agent 构建完成！")
        print(f"\n📋 配置信息：")
        print(f"  类型：{dsl.kind}")
        print(f"  名称：{dsl.app.get('name', 'N/A')}")
        if dsl.conversation:
            print(f"  模型：{dsl.conversation.model.name}")
            print(f"  系统提示词：{dsl.conversation.system_prompt[:50]}...")
        
    except Exception as e:
        print(f"⚠️  需要配置 API Key 才能运行此示例")
        print(f"错误：{e}")


def example_quick_chat():
    """示例 5：快速使用 LLM"""
    print("\n" + "=" * 60)
    print("示例 5: 快速使用 LLM")
    print("=" * 60)
    
    API_KEY = "your-api-key-here"
    PROVIDER = "aliyun"
    
    try:
        from agentgen import quick_chat
        
        print("\n正在询问 LLM...\n")
        
        response = quick_chat(
            provider=PROVIDER,
            api_key=API_KEY,
            user_prompt="如何用 Python 读取 Excel 文件？",
            system_prompt="你是一个专业的 Python 编程助手。",
            model="qwen-plus",
        )
        
        print(f"✅ 回复：\n{response}")
        
    except Exception as e:
        print(f"⚠️  需要配置 API Key 才能运行此示例")
        print(f"错误：{e}")


def example_without_llm():
    """示例 6：不使用 LLM 的传统方式"""
    print("\n" + "=" * 60)
    print("示例 6: 传统方式（不使用 LLM）")
    print("=" * 60)
    
    from agentgen import AgentBuilder
    
    builder = AgentBuilder()
    
    # 快速构建
    dsl = builder.build("创建一个翻译助手")
    
    print(f"✅ Agent 构建完成！")
    print(f"  类型：{dsl.kind}")
    print(f"  名称：{dsl.app.get('name', 'N/A')}")


def main():
    """运行所有示例"""
    print("\n🤖 AgentGen LLM 增强功能示例\n")
    print("注意：以下示例需要配置 API Key 才能运行")
    print("请在代码中替换 'your-api-key-here' 为真实的 API Key\n")
    
    # 示例 6 不需要 API Key
    example_without_llm()
    
    # 其他示例需要 API Key
    print("\n" + "=" * 60)
    print("以下示例需要配置 API Key")
    print("=" * 60)
    
    # 取消注释并配置 API Key 后运行
    # example_smart_analysis()
    # example_prompt_generation()
    # example_prompt_optimization()
    # example_smart_build()
    # example_quick_chat()
    
    print("\n" + "=" * 60)
    print("所有示例运行完成！")
    print("=" * 60)
    print("\n💡 提示：")
    print("1. 配置 API Key 后取消注释运行更多示例")
    print("2. 支持的模型提供商：aliyun, deepseek, zhipu, kimi, minimax")
    print("3. 详见 docs/chinese_models_guide.md")


if __name__ == "__main__":
    main()
