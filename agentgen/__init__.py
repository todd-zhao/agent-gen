"""
AgentGen - 构建智能体的元智能体

自动生成 Dify 平台可用的工作流/对话流 DSL 文件
"""

__version__ = "0.2.0"
__author__ = "AgentGen Team"

from agentgen.core import AgentBuilder
from agentgen.core.agent_builder import create_agent
from agentgen.core.smart_builder import SmartAgentBuilder, create_smart_agent
from agentgen.core.configurator import InteractiveConfigurator, AgentConfig, PromptTemplateManager
from agentgen.llm import create_client, quick_chat, LLMClient
from agentgen.models import DifyDSL, WorkflowConfig, ConversationConfig

__all__ = [
    # Builders
    "AgentBuilder",
    "SmartAgentBuilder",
    "create_agent",
    "create_smart_agent",
    
    # Config
    "InteractiveConfigurator",
    "AgentConfig",
    "PromptTemplateManager",
    
    # LLM
    "create_client",
    "quick_chat",
    "LLMClient",
    
    # Models
    "DifyDSL",
    "WorkflowConfig",
    "ConversationConfig",
]
