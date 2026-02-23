"""
AgentGen CLI

命令行接口，用于生成 Dify 智能体 DSL 文件
"""

import sys
from pathlib import Path
from typing import Optional

import click

# 设置控制台编码为 UTF-8
if sys.platform == 'win32':
    sys.stdout.reconfigure(encoding='utf-8')
    sys.stderr.reconfigure(encoding='utf-8')

from agentgen import __version__
from agentgen.core.agent_builder import AgentBuilder, create_agent
from agentgen.exporters.dsl_exporter import DSLExporter


@click.group(invoke_without_command=True)
@click.option("--version", "-v", is_flag=True, help="显示版本号")
@click.pass_context
def main(ctx: click.Context, version: bool) -> None:
    """
    AgentGen - 构建智能体的元智能体
    
    根据用户描述自动生成 Dify 平台可用的工作流/对话流 DSL 文件
    """
    if version:
        click.echo(f"AgentGen version {__version__}")
        ctx.exit()
    
    if ctx.invoked_subcommand is None:
        click.echo(ctx.get_help())


@main.command()
@click.argument("description")
@click.option(
    "--output", "-o",
    type=click.Path(),
    default=None,
    help="输出文件路径（默认输出到控制台）",
)
@click.option(
    "--format", "-f",
    type=click.Choice(["yaml", "json"]),
    default="yaml",
    help="输出格式（默认：yaml）",
)
@click.option(
    "--validate/--no-validate",
    default=True,
    help="是否验证生成的 DSL（默认：验证）",
)
@click.option(
    "--verbose", "-V",
    is_flag=True,
    help="显示详细信息",
)
def generate(
    description: str,
    output: Optional[str],
    format: str,
    validate: bool,
    verbose: bool,
) -> None:
    """
    根据描述生成 Dify DSL 文件
    
    DESCRIPTION: 智能体描述，例如："创建一个客服问答助手"
    """
    builder = AgentBuilder(auto_validate=validate)
    
    try:
        if verbose:
            click.echo("正在解析意图...", err=True)
        
        intent = builder.parse_intent(description)
        
        if verbose:
            click.echo(f"  应用类型：{intent.app_type.value}", err=True)
            click.echo(f"  任务类型：{intent.task_type.value}", err=True)
            click.echo(f"  名称：{intent.name}", err=True)
            click.echo(f"  功能需求:", err=True)
            if intent.needs_knowledge_base:
                click.echo("    - 知识库检索", err=True)
            if intent.needs_web_search:
                click.echo("    - 网络搜索", err=True)
            if intent.needs_code_execution:
                click.echo("    - 代码执行", err=True)
            if intent.needs_http_request:
                click.echo("    - HTTP 请求", err=True)
            click.echo("正在生成 DSL...", err=True)
        
        dsl = builder.generate()
        
        if output:
            output_path = builder.export(dsl, output, format)
            click.echo(f"✓ DSL 文件已生成：{output_path}")
        else:
            content = builder.export(dsl, format=format)
            click.echo(content)
    
    except ValueError as e:
        click.echo(f"错误：{e}", err=True, color=True)
        sys.exit(1)
    except Exception as e:
        click.echo(f"发生错误：{e}", err=True, color=True)
        sys.exit(1)


@main.command()
@click.argument("input_file", type=click.Path(exists=True))
@click.option(
    "--output", "-o",
    type=click.Path(),
    default=None,
    help="输出文件路径（默认转换格式后输出到控制台）",
)
@click.option(
    "--format", "-f",
    type=click.Choice(["yaml", "json"]),
    default=None,
    help="输出格式（默认根据输入文件转换）",
)
def convert(
    input_file: str,
    output: Optional[str],
    format: Optional[str],
) -> None:
    """
    转换 DSL 文件格式（YAML <-> JSON）
    
    INPUT_FILE: 输入的 DSL 文件路径
    """
    import yaml
    
    input_path = Path(input_file)
    
    try:
        # 读取输入文件
        with open(input_path, "r", encoding="utf-8") as f:
            if input_path.suffix.lower() in [".yaml", ".yml"]:
                data = yaml.safe_load(f)
            else:
                import json
                data = json.load(f)
        
        # 确定输出格式
        if format is None:
            format = "json" if input_path.suffix.lower() in [".yaml", ".yml"] else "yaml"
        
        exporter = DSLExporter()
        
        # 从字典重建 DifyDSL 对象（简化处理，直接操作数据）
        if output:
            output_path = Path(output)
            if format == "yaml":
                content = yaml.dump(data, default_flow_style=False, allow_unicode=True, sort_keys=False)
                output_path = output_path.with_suffix(".yml")
            else:
                import json
                content = json.dumps(data, indent=2, ensure_ascii=False)
                output_path = output_path.with_suffix(".json")
            
            output_path.parent.mkdir(parents=True, exist_ok=True)
            with open(output_path, "w", encoding="utf-8") as f:
                f.write(content)
            
            click.echo(f"✓ 文件已转换：{output_path}")
        else:
            if format == "yaml":
                content = yaml.dump(data, default_flow_style=False, allow_unicode=True, sort_keys=False)
            else:
                import json
                content = json.dumps(data, indent=2, ensure_ascii=False)
            click.echo(content)
    
    except Exception as e:
        click.echo(f"错误：{e}", err=True, color=True)
        sys.exit(1)


@main.command()
@click.argument("dsl_file", type=click.Path(exists=True))
@click.option(
    "--strict", "-s",
    is_flag=True,
    help="严格模式：任何警告都视为错误",
)
def validate(dsl_file: str, strict: bool) -> None:
    """
    验证 DSL 文件的有效性
    
    DSL_FILE: DSL 文件路径
    """
    import yaml
    
    dsl_path = Path(dsl_file)
    
    try:
        # 读取文件
        with open(dsl_path, "r", encoding="utf-8") as f:
            if dsl_path.suffix.lower() in [".yaml", ".yml"]:
                data = yaml.safe_load(f)
            else:
                import json
                data = json.load(f)
        
        exporter = DSLExporter()
        
        # 基本验证
        errors = []
        warnings = []
        
        if "version" not in data:
            warnings.append("缺少 version 字段")
        if "kind" not in data:
            errors.append("缺少 kind 字段")
        elif data["kind"] not in ["workflow", "chatbot"]:
            errors.append(f"无效的 kind 值：{data['kind']}")
        if "app" not in data:
            errors.append("缺少 app 配置")
        elif "name" not in data["app"]:
            warnings.append("app 配置缺少 name 字段")
        
        # 输出结果
        if errors:
            click.echo("❌ 验证失败:", fg="red", err=True)
            for error in errors:
                click.echo(f"  - {error}", fg="red", err=True)
            sys.exit(1)
        elif warnings:
            if strict:
                click.echo("❌ 验证失败（严格模式）:", fg="red", err=True)
                for warning in warnings:
                    click.echo(f"  - {warning}", fg="yellow", err=True)
                sys.exit(1)
            else:
                click.echo("⚠️  验证通过，但有警告:", fg="yellow")
                for warning in warnings:
                    click.echo(f"  - {warning}", fg="yellow")
        else:
            click.echo("✓ 验证通过", fg="green")
    
    except yaml.YAMLError as e:
        click.echo(f"❌ YAML 解析错误：{e}", fg="red", err=True)
        sys.exit(1)
    except Exception as e:
        click.echo(f"❌ 错误：{e}", fg="red", err=True)
        sys.exit(1)


@main.command()
@click.option(
    "--interactive", "-i",
    is_flag=True,
    help="交互模式",
)
def demo(interactive: bool) -> None:
    """
    运行示例演示
    """
    examples = [
        {
            "name": "客服问答助手",
            "description": "创建一个客服问答助手，能够回答用户关于产品使用的问题，需要知识库支持",
        },
        {
            "name": "网络搜索助手",
            "description": "创建一个能够搜索最新信息的助手，可以联网查询实时数据",
        },
        {
            "name": "代码生成助手",
            "description": "创建一个代码生成助手，帮助开发者编写 Python 代码",
        },
        {
            "name": "数据分析工作流",
            "description": "创建一个数据分析工作流，首先处理输入数据，然后进行分析，最后生成报告",
        },
    ]
    
    if interactive:
        click.echo("🤖 AgentGen 交互演示")
        click.echo("=" * 40)
        click.echo("请选择一个示例或输入自己的描述：")
        click.echo()
        
        for i, example in enumerate(examples, 1):
            click.echo(f"  {i}. {example['name']}")
        click.echo(f"  {len(examples) + 1}. 输入自己的描述")
        click.echo()
        
        choice = click.prompt("请选择", type=int, default=1)
        
        if choice == len(examples) + 1:
            description = click.prompt("请输入智能体描述")
        elif 1 <= choice <= len(examples):
            description = examples[choice - 1]["description"]
            click.echo(f"\n使用示例：{examples[choice - 1]['name']}")
            click.echo(f"描述：{description}")
        else:
            click.echo("无效选择", err=True)
            return
        
        click.echo("\n" + "=" * 40)
        click.echo("生成结果:\n")
        
        # 生成并输出
        generate.callback(description, None, "yaml", True, True)
    else:
        click.echo("🤖 AgentGen 示例演示")
        click.echo("=" * 40)
        
        for example in examples:
            click.echo(f"\n📋 示例：{example['name']}")
            click.echo(f"描述：{example['description']}")
            click.echo("-" * 40)
            
            builder = AgentBuilder(auto_validate=True)
            intent = builder.parse_intent(example["description"])
            
            click.echo(f"  应用类型：{intent.app_type.value}")
            click.echo(f"  任务类型：{intent.task_type.value}")
            click.echo(f"  知识库：{'是' if intent.needs_knowledge_base else '否'}")
            click.echo(f"  网络搜索：{'是' if intent.needs_web_search else '否'}")
            click.echo()


@main.command("config")
@click.option(
    "--output", "-o",
    type=click.Path(),
    required=True,
    help="输出 DSL 文件路径",
)
@click.option(
    "--format", "-f",
    type=click.Choice(["yaml", "json"]),
    default="yaml",
    help="输出格式（默认：yaml）",
)
def configure(output: str, format: str) -> None:
    """
    交互模式配置智能体
    
    通过交互式问答引导用户完成智能体配置
    """
    from agentgen.core import InteractiveConfigurator, PromptTemplateManager
    from agentgen.core.agent_builder import AgentBuilder
    
    try:
        # 启动配置向导
        configurator = InteractiveConfigurator()
        config = configurator.configure()
        
        # 询问是否使用模板
        click.echo("\n📋 提示词模板：")
        click.echo("是否使用预定义的提示词模板？")
        click.echo("  y - 查看并选择模板")
        click.echo("  n - 使用当前配置")
        
        choice = click.prompt("请选择", default="n").strip().lower()
        
        if choice in ["y", "yes"]:
            PromptTemplateManager.show_templates()
            template_name = click.prompt("输入模板名称", default="")
            if template_name:
                if PromptTemplateManager.apply_template(config, template_name):
                    click.echo(f"✅ 已应用模板：{template_name}")
                else:
                    click.echo(f"❌ 模板不存在：{template_name}")
        
        # 生成 DSL
        click.echo("\n正在生成 DSL...")
        builder = AgentBuilder()
        dsl = builder.from_config(config)
        
        # 导出
        output_path = builder.export(dsl, output, format)
        click.echo(f"✅ DSL 文件已生成：{output_path}")
        
    except Exception as e:
        click.echo(f"❌ 错误：{e}", err=True, color=True)
        sys.exit(1)


if __name__ == "__main__":
    main()
