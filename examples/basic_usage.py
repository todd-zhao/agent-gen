"""
示例脚本 - 演示如何使用 AgentGen API
"""

import sys
# 设置控制台编码为 UTF-8
if sys.platform == 'win32':
    sys.stdout.reconfigure(encoding='utf-8')

from agentgen import AgentBuilder, create_agent


def example_basic_usage():
    """基础使用示例"""
    print("=" * 50)
    print("示例 1: 基础使用 - 创建客服问答助手")
    print("=" * 50)
    
    builder = AgentBuilder()
    
    # 解析意图
    intent = builder.parse_intent("创建一个客服问答助手，能够回答用户关于产品使用的问题")
    
    print(f"应用类型：{intent.app_type.value}")
    print(f"任务类型：{intent.task_type.value}")
    print(f"名称：{intent.name}")
    print(f"需要知识库：{intent.needs_knowledge_base}")
    print()
    
    # 生成 DSL
    dsl = builder.generate()
    print(f"DSL 类型：{dsl.kind}")
    print(f"应用名称：{dsl.app.get('name', 'N/A')}")
    print()


def example_generate_and_export():
    """生成并导出示例"""
    print("=" * 50)
    print("示例 2: 生成并导出 DSL 文件")
    print("=" * 50)
    
    output_file = create_agent(
        "创建一个能够搜索最新信息的助手，可以联网查询实时数据",
        output_path="examples/search_assistant.yml"
    )
    print(f"DSL 文件已生成：{output_file}")
    print()


def example_workflow():
    """工作流示例"""
    print("=" * 50)
    print("示例 3: 创建数据分析工作流")
    print("=" * 50)
    
    builder = AgentBuilder()
    
    description = "创建一个数据分析工作流，首先处理输入数据，然后进行分析，最后生成报告"
    intent = builder.parse_intent(description)
    
    print(f"应用类型：{intent.app_type.value}")
    print(f"任务类型：{intent.task_type.value}")
    print(f"需要代码执行：{intent.needs_code_execution}")
    print()
    
    dsl = builder.generate()
    print(f"工作流名称：{dsl.workflow.name if dsl.workflow else 'N/A'}")
    if dsl.workflow and dsl.workflow.graph:
        print(f"节点数量：{len(dsl.workflow.graph.nodes)}")
        print(f"边数量：{len(dsl.workflow.graph.edges)}")
    print()


def example_chatbot():
    """对话机器人示例"""
    print("=" * 50)
    print("示例 4: 创建对话机器人")
    print("=" * 50)
    
    builder = AgentBuilder()
    
    description = "创建一个翻译助手，可以帮助用户翻译各种语言"
    intent = builder.parse_intent(description)
    
    print(f"应用类型：{intent.app_type.value}")
    print(f"任务类型：{intent.task_type.value}")
    print()
    
    dsl = builder.generate()
    print(f"DSL 类型：{dsl.kind}")
    if dsl.conversation:
        print(f"对话流名称：{dsl.conversation.name}")
        print(f"模型：{dsl.conversation.model.name}")
    print()


def example_verbose_output():
    """详细输出示例"""
    print("=" * 50)
    print("示例 5: 详细输出模式")
    print("=" * 50)
    
    builder = AgentBuilder()
    
    description = "创建一个代码生成助手，帮助开发者编写 Python 代码，需要执行代码测试运行结果"
    intent = builder.parse_intent(description)
    
    print("意图解析结果:")
    print(f"  应用类型：{intent.app_type.value}")
    print(f"  任务类型：{intent.task_type.value}")
    print(f"  名称：{intent.name}")
    print(f"  描述：{intent.description}")
    print()
    print("功能需求:")
    print(f"  知识库检索：{'✓' if intent.needs_knowledge_base else '✗'}")
    print(f"  网络搜索：{'✓' if intent.needs_web_search else '✗'}")
    print(f"  代码执行：{'✓' if intent.needs_code_execution else '✗'}")
    print(f"  HTTP 请求：{'✓' if intent.needs_http_request else '✗'}")
    print(f"  文件处理：{'✓' if intent.needs_file_processing else '✗'}")
    print(f"  问题分类：{'✓' if intent.needs_classification else '✗'}")
    print()
    
    # 生成 DSL
    dsl = builder.generate()
    yaml_content = builder.export(dsl, format="yaml")
    print("生成的 DSL (前 500 字符):")
    print(yaml_content[:500])
    print("...")
    print()


def main():
    """运行所有示例"""
    print("\n🤖 AgentGen 示例演示\n")
    
    example_basic_usage()
    example_generate_and_export()
    example_workflow()
    example_chatbot()
    example_verbose_output()
    
    print("=" * 50)
    print("所有示例运行完成！")
    print("=" * 50)


if __name__ == "__main__":
    main()
