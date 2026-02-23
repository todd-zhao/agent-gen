"""
AgentBuilder - 智能体构建器

整合意图解析、工作流生成和 DSL 导出的核心类
"""

from __future__ import annotations

from pathlib import Path
from typing import Optional, Union

from agentgen.core.intent_parser import IntentParser, IntentResult
from agentgen.core.configurator import AgentConfig, MODEL_PROVIDERS
from agentgen.generators.workflow_generator import WorkflowGenerator
from agentgen.exporters.dsl_exporter import DSLExporter, export_dsl
from agentgen.models.dify_dsl import DifyDSL


class AgentBuilder:
    """
    智能体构建器
    
    通过用户描述自动生成 Dify 平台可用的智能体工作流/对话流 DSL 文件
    
    使用示例:
        >>> builder = AgentBuilder()
        >>> # 构建并导出
        >>> dsl_file = builder.build_and_export("创建一个客服问答助手")
        >>> # 或者分步骤操作
        >>> intent = builder.parse_intent("创建一个客服问答助手")
        >>> dsl = builder.generate(intent)
        >>> export_dsl(dsl, "output.yml")
    """
    
    def __init__(self, auto_validate: bool = True):
        """
        初始化构建器
        
        Args:
            auto_validate: 是否自动验证生成的 DSL
        """
        self.intent_parser = IntentParser()
        self.workflow_generator = WorkflowGenerator()
        self.exporter = DSLExporter()
        self.auto_validate = auto_validate
        self._last_intent: Optional[IntentResult] = None
        self._last_dsl: Optional[DifyDSL] = None
        self._last_config: Optional[AgentConfig] = None
    
    def parse_intent(self, description: str) -> IntentResult:
        """
        解析用户意图
        
        Args:
            description: 用户描述文本
            
        Returns:
            IntentResult: 意图解析结果
        """
        intent = self.intent_parser.parse(description)
        self._last_intent = intent
        return intent
    
    def from_config(self, config: AgentConfig) -> DifyDSL:
        """
        从配置生成 DSL
        
        Args:
            config: 智能体配置
            
        Returns:
            DifyDSL: Dify DSL 配置
        """
        self._last_config = config
        
        # 根据配置创建 DSL
        app_config = {
            "name": config.name,
            "description": config.description,
            "icon": config.icon,
        }
        
        if config.app_type == "workflow":
            app_config["mode"] = "workflow"
            # 生成工作流
            dsl = self.workflow_generator.generate_from_config(config)
            dsl.app = app_config
        else:
            app_config["mode"] = "advanced-chat"
            # 生成对话流
            dsl = self.workflow_generator.generate_chatbot_from_config(config)
            dsl.app = app_config
        
        self._last_dsl = dsl
        return dsl
    
    def generate(self, intent: Optional[IntentResult] = None) -> DifyDSL:
        """
        生成 DSL 配置
        
        Args:
            intent: 意图解析结果，如不提供则使用最近一次解析结果
            
        Returns:
            DifyDSL: Dify DSL 配置
            
        Raises:
            ValueError: 未提供 intent 且没有最近的解析结果
        """
        if intent is None:
            if self._last_intent is None:
                raise ValueError("请提供 intent 参数或先调用 parse_intent()")
            intent = self._last_intent
        
        dsl = self.workflow_generator.generate(intent)
        self._last_dsl = dsl
        return dsl
    
    def export(
        self,
        dsl: Optional[DifyDSL] = None,
        output_path: Union[str, Path, None] = None,
        format: Optional[str] = None,
    ) -> Union[str, Path]:
        """
        导出 DSL
        
        Args:
            dsl: DSL 对象，如不提供则使用最近一次生成的结果
            output_path: 输出文件路径，如不提供则返回字符串
            format: 输出格式（yaml/json）
            
        Returns:
            如果 output_path 为 None，返回格式化的字符串；否则返回文件路径
            
        Raises:
            ValueError: 未提供 dsl 且没有最近生成的结果
        """
        if dsl is None:
            if self._last_dsl is None:
                raise ValueError("请提供 dsl 参数或先调用 generate()")
            dsl = self._last_dsl
        
        # 验证
        if self.auto_validate:
            is_valid, errors = self.exporter.validate(dsl)
            if not is_valid:
                error_msg = "DSL 验证失败:\n" + "\n".join(f"  - {e}" for e in errors)
                raise ValueError(error_msg)
        
        if output_path is None:
            format = (format or "yaml").lower()
            if format == "json":
                return self.exporter.to_json(dsl)
            return self.exporter.to_yaml(dsl)
        
        return self.exporter.to_file(dsl, output_path, format)
    
    def build(
        self,
        description: str,
        output_path: Optional[Union[str, Path]] = None,
        format: Optional[str] = None,
    ) -> Union[DifyDSL, Path]:
        """
        完整构建流程：解析 -> 生成 -> (可选导出)
        
        Args:
            description: 用户描述文本
            output_path: 输出文件路径，如不提供则只返回 DSL 对象
            format: 输出格式（yaml/json）
            
        Returns:
            如果 output_path 为 None，返回 DifyDSL 对象；否则返回文件路径
        """
        # 解析意图
        intent = self.parse_intent(description)
        
        # 生成 DSL
        dsl = self.generate(intent)
        
        # 导出
        if output_path is not None:
            return self.export(dsl, output_path, format)
        
        return dsl
    
    def build_and_export(
        self,
        description: str,
        output_path: Union[str, Path],
        format: Optional[str] = None,
        validate: bool = True,
    ) -> Path:
        """
        构建并导出到文件
        
        Args:
            description: 用户描述文本
            output_path: 输出文件路径
            format: 输出格式（yaml/json）
            validate: 是否验证 DSL
            
        Returns:
            输出文件路径
        """
        old_validate = self.auto_validate
        self.auto_validate = validate
        
        try:
            result = self.build(description, output_path, format)
            return result if isinstance(result, Path) else Path(str(result))
        finally:
            self.auto_validate = old_validate
    
    def get_last_intent(self) -> Optional[IntentResult]:
        """获取最近一次解析的意图"""
        return self._last_intent
    
    def get_last_dsl(self) -> Optional[DifyDSL]:
        """获取最近一次生成的 DSL"""
        return self._last_dsl
    
    def reset(self) -> None:
        """重置状态"""
        self._last_intent = None
        self._last_dsl = None


def create_agent(
    description: str,
    output_path: Optional[Union[str, Path]] = None,
    format: str = "yaml",
    validate: bool = True,
) -> Union[DifyDSL, Path]:
    """
    便捷函数：创建智能体
    
    Args:
        description: 用户描述文本
        output_path: 输出文件路径，如不提供则返回 DSL 对象
        format: 输出格式（yaml/json）
        validate: 是否验证 DSL
        
    Returns:
        DifyDSL 对象或文件路径
    """
    builder = AgentBuilder(auto_validate=validate)
    return builder.build(description, output_path, format)
