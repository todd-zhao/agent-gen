"""
智能 Agent 构建器

整合 LLM 分析能力的 Agent 构建器
"""

from __future__ import annotations

from pathlib import Path
from typing import Optional, Union, Callable

from agentgen.core.agent_builder import AgentBuilder
from agentgen.core.configurator import AgentConfig
from agentgen.llm.client import LLMClient, create_client
from agentgen.llm.analyzer import RequirementAnalyzer, AnalysisResult
from agentgen.llm.prompt_optimizer import PromptOptimizer
from agentgen.models.dify_dsl import DifyDSL


class SmartAgentBuilder(AgentBuilder):
    """
    智能 Agent 构建器
    
    在传统构建器基础上，增加 LLM 分析能力：
    - 智能需求分析
    - 自动提示词生成
    - 工作流智能设计
    """
    
    def __init__(
        self,
        llm_client: Optional[LLMClient] = None,
        auto_validate: bool = True,
    ):
        """
        初始化智能构建器
        
        Args:
            llm_client: LLM 客户端（可选）
            auto_validate: 是否自动验证 DSL
        """
        super().__init__(auto_validate)
        self.llm_client = llm_client
        self._analyzer: Optional[RequirementAnalyzer] = None
        self._optimizer: Optional[PromptOptimizer] = None
        self._last_analysis: Optional[AnalysisResult] = None
    
    @property
    def analyzer(self) -> Optional[RequirementAnalyzer]:
        """获取分析器"""
        if self.llm_client and not self._analyzer:
            self._analyzer = RequirementAnalyzer(self.llm_client)
        return self._analyzer
    
    @property
    def optimizer(self) -> Optional[PromptOptimizer]:
        """获取优化器"""
        if self.llm_client and not self._optimizer:
            self._optimizer = PromptOptimizer(self.llm_client)
        return self._optimizer
    
    def analyze_requirement(self, description: str) -> AnalysisResult:
        """
        使用 LLM 分析需求
        
        Args:
            description: 用户需求描述
            
        Returns:
            AnalysisResult: 分析结果
            
        Raises:
            ValueError: 未配置 LLM 客户端
        """
        if not self.analyzer:
            raise ValueError("请先配置 LLM 客户端")
        
        analysis = self.analyzer.analyze(description)
        self._last_analysis = analysis
        return analysis
    
    def build_smart(
        self,
        description: str,
        output_path: Optional[Union[str, Path]] = None,
        format: str = "yaml",
        use_llm: bool = True,
    ) -> Union[DifyDSL, Path]:
        """
        智能构建 Agent
        
        Args:
            description: 用户需求描述
            output_path: 输出文件路径
            format: 输出格式
            use_llm: 是否使用 LLM 分析
            
        Returns:
            DifyDSL 对象或文件路径
        """
        if use_llm and self.analyzer:
            # 使用 LLM 分析
            analysis = self.analyze_requirement(description)
            
            # 根据分析结果创建配置
            config = AgentConfig(
                name=analysis.name,
                description=analysis.description,
                icon=analysis.icon,
                model_provider=analysis.suggested_provider,
                model_name=analysis.suggested_model,
                system_prompt=analysis.system_prompt,
                prompt_template=analysis.prompt_template,
                app_type=analysis.app_type,
                needs_knowledge_base=analysis.needs_knowledge_base,
                needs_web_search=analysis.needs_web_search,
                needs_code_execution=analysis.needs_code_execution,
                needs_http_request=analysis.needs_http_request,
                opening_statement=analysis.opening_statement,
                suggested_questions=analysis.suggested_questions,
            )
            
            # 生成 DSL
            dsl = self.from_config(config)
        else:
            # 使用传统方式
            dsl = self.build(description, output_path=None, format=format)
        
        # 导出
        if output_path:
            return self.export(dsl, output_path, format)
        
        return dsl
    
    def optimize_prompts(
        self,
        config: AgentConfig,
        feedback: str = "",
    ) -> AgentConfig:
        """
        优化提示词
        
        Args:
            config: 配置对象
            feedback: 优化反馈
            
        Returns:
            优化后的配置
        """
        if not self.optimizer:
            return config
        
        # 优化提示词
        result = self.optimizer.refine(
            system_prompt=config.system_prompt,
            prompt_template=config.prompt_template,
            feedback=feedback,
        )
        
        # 更新配置
        config.system_prompt = result.get("system_prompt", config.system_prompt)
        config.prompt_template = result.get("prompt_template", config.prompt_template)
        
        return config
    
    def evaluate_prompts(
        self,
        config: AgentConfig,
        scenario: str = "",
    ) -> dict:
        """
        评估提示词
        
        Args:
            config: 配置对象
            scenario: 使用场景
            
        Returns:
            评估结果
        """
        if not self.optimizer:
            return {"error": "未配置 LLM 客户端"}
        
        return self.optimizer.evaluate(
            system_prompt=config.system_prompt,
            prompt_template=config.prompt_template,
            scenario=scenario or config.description,
        )
    
    def quick_create(
        self,
        description: str,
        provider: str,
        api_key: str,
        output_path: Optional[Union[str, Path]] = None,
    ) -> Union[DifyDSL, Path]:
        """
        快速创建 Agent
        
        自动配置 LLM 并生成
        
        Args:
            description: 用户需求描述
            provider: 模型提供商
            api_key: API Key
            output_path: 输出文件路径
            
        Returns:
            DifyDSL 对象或文件路径
        """
        # 创建 LLM 客户端
        self.llm_client = create_client(provider, api_key)
        
        # 智能构建
        return self.build_smart(description, output_path)


def create_smart_agent(
    description: str,
    provider: Optional[str] = None,
    api_key: Optional[str] = None,
    output_path: Optional[Union[str, Path]] = None,
    use_llm: bool = True,
) -> Union[DifyDSL, Path]:
    """
    便捷函数：创建智能 Agent
    
    Args:
        description: 用户需求描述
        provider: 模型提供商（可选）
        api_key: API Key（可选）
        output_path: 输出文件路径
        use_llm: 是否使用 LLM 分析
        
    Returns:
        DifyDSL 对象或文件路径
    """
    builder = SmartAgentBuilder()
    
    # 如果提供了 LLM 配置，使用智能构建
    if provider and api_key and use_llm:
        return builder.quick_create(description, provider, api_key, output_path)
    
    # 否则使用传统方式
    return builder.build(description, output_path)


class LLMAnalysisStream:
    """
    LLM 分析流式输出
    
    用于在 GUI 中显示分析进度
    """
    
    def __init__(
        self,
        builder: SmartAgentBuilder,
        description: str,
        callback: Optional[Callable[[str], None]] = None,
    ):
        """
        初始化流
        
        Args:
            builder: 智能构建器
            description: 用户需求
            callback: 接收流式输出的回调
        """
        self.builder = builder
        self.description = description
        self.callback = callback
        self.chunks = []
    
    def start(self) -> AnalysisResult:
        """
        开始分析
        
        Returns:
            AnalysisResult: 分析结果
        """
        if not self.builder.analyzer:
            raise ValueError("未配置 LLM 客户端")
        
        def on_chunk(chunk: str):
            self.chunks.append(chunk)
            if self.callback:
                self.callback(chunk)
        
        return self.builder.analyzer.analyze_streaming(
            self.description,
            callback=on_chunk,
        )
