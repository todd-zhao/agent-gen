"""
Dify DSL 数据模型定义

基于 Dify 平台的 DSL 格式规范，定义工作流和对话流的数据结构
"""

from __future__ import annotations

from enum import Enum
from typing import Any, Optional
from pydantic import BaseModel, Field


class NodeType(str, Enum):
    """Dify 工作流节点类型"""
    START = "start"
    END = "end"
    LLM = "llm"
    KNOWLEDGE_RETRIEVAL = "knowledge-retrieval"
    QUESTION_CLASSIFIER = "question-classifier"
    IF_ELSE = "if-else"
    CODE = "code"
    TEMPLATE_TRANSFORM = "template-transform"
    ANSWER = "answer"
    TOOL = "tool"
    HTTP_REQUEST = "http-request"
    VARIABLE_AGGREGATOR = "variable-aggregator"
    LOOP = "loop"
    ITERATION = "iteration"
    PARAMETER_EXTRACTOR = "parameter-extractor"
    DOCUMENT_EXTRACTOR = "document-extractor"
    LIST_OPERATOR = "list-operator"
    ASSIGNER = "assigner"


class VariableType(str, Enum):
    """变量类型"""
    STRING = "string"
    NUMBER = "number"
    BOOLEAN = "boolean"
    OBJECT = "object"
    ARRAY_STRING = "array[string]"
    ARRAY_NUMBER = "array[number]"
    ARRAY_OBJECT = "array[object]"
    FILE = "file"
    ARRAY_FILE = "array[file]"


class ModelConfig(BaseModel):
    """LLM 模型配置"""
    provider: str = Field(default="openai", description="模型提供商")
    name: str = Field(default="gpt-4", description="模型名称")
    mode: str = Field(default="chat", description="模型模式：chat/completion")
    temperature: float = Field(default=0.7, ge=0, le=2, description="温度参数")
    top_p: float = Field(default=1.0, ge=0, le=1, description="Top-P 参数")
    presence_penalty: float = Field(default=0.0, ge=-2, le=2, description="存在惩罚")
    frequency_penalty: float = Field(default=0.0, ge=-2, le=2, description="频率惩罚")
    max_tokens: int = Field(default=2048, gt=0, description="最大 token 数")
    response_format: Optional[str] = Field(default=None, description="响应格式")


class Variable(BaseModel):
    """变量定义"""
    variable: str = Field(..., description="变量名")
    label: str = Field(..., description="变量标签")
    type: VariableType = Field(default=VariableType.STRING, description="变量类型")
    required: bool = Field(default=True, description="是否必填")
    description: str = Field(default="", description="变量描述")
    default: Optional[Any] = Field(default=None, description="默认值")
    options: Optional[list[str]] = Field(default=None, description="选项列表（用于 select 类型）")


class StartNode(BaseModel):
    """开始节点配置"""
    title: str = Field(default="开始", description="节点标题")
    variables: list[Variable] = Field(default_factory=list, description="输入变量列表")


class EndNode(BaseModel):
    """结束节点配置"""
    title: str = Field(default="结束", description="节点标题")
    outputs: list[Variable] = Field(default_factory=list, description="输出变量列表")


class LLMNode(BaseModel):
    """LLM 节点配置"""
    title: str = Field(default="LLM", description="节点标题")
    context: list[dict[str, Any]] = Field(default_factory=list, description="上下文变量")
    model: ModelConfig = Field(default_factory=ModelConfig, description="模型配置")
    prompt_template: str = Field(default="", description="提示词模板")
    system_prompt: Optional[str] = Field(default=None, description="系统提示词")
    vision: dict[str, Any] = Field(default_factory=lambda: {"enabled": False}, description="视觉配置")


class KnowledgeRetrievalNode(BaseModel):
    """知识检索节点配置"""
    title: str = Field(default="知识检索", description="节点标题")
    query_variable: str = Field(..., description="查询变量")
    knowledge_base_ids: list[str] = Field(default_factory=list, description="知识库 ID 列表")
    retrieval_mode: str = Field(default="hybrid", description="检索模式：hybrid/semantic/bm25")
    top_k: int = Field(default=5, ge=1, le=20, description="返回结果数量")
    score_threshold: float = Field(default=0.5, ge=0, le=1, description="分数阈值")


class QuestionClassifierNode(BaseModel):
    """问题分类节点配置"""
    title: str = Field(default="问题分类", description="节点标题")
    query_variable: str = Field(default="sys.query", description="查询变量")
    classes: list[dict[str, Any]] = Field(default_factory=list, description="分类定义")
    model: ModelConfig = Field(default_factory=ModelConfig, description="模型配置")


class IfElseNode(BaseModel):
    """条件分支节点配置"""
    title: str = Field(default="条件判断", description="节点标题")
    conditions: list[dict[str, Any]] = Field(default_factory=list, description="条件列表")
    logical_operator: str = Field(default="and", description="逻辑运算符：and/or")


class CodeNode(BaseModel):
    """代码执行节点配置"""
    title: str = Field(default="代码执行", description="节点标题")
    language: str = Field(default="python3", description="编程语言：python3/javascript")
    code: str = Field(default="", description="代码内容")
    inputs: list[Variable] = Field(default_factory=list, description="输入变量")
    outputs: list[Variable] = Field(default_factory=list, description="输出变量")


class TemplateTransformNode(BaseModel):
    """模板转换节点配置"""
    title: str = Field(default="模板转换", description="节点标题")
    template: str = Field(default="", description="Jinja2 模板")
    variables: list[str] = Field(default_factory=list, description="变量列表")


class AnswerNode(BaseModel):
    """回答节点配置"""
    title: str = Field(default="回答", description="节点标题")
    answer: str = Field(default="", description="回答内容（支持变量引用）")


class ToolNode(BaseModel):
    """工具节点配置"""
    title: str = Field(default="工具调用", description="节点标题")
    provider_type: str = Field(..., description="工具提供商类型")
    provider_id: str = Field(..., description="工具提供商 ID")
    tool_name: str = Field(..., description="工具名称")
    tool_parameters: dict[str, Any] = Field(default_factory=dict, description="工具参数")


class HttpRequestNode(BaseModel):
    """HTTP 请求节点配置"""
    title: str = Field(default="HTTP 请求", description="节点标题")
    method: str = Field(default="GET", description="HTTP 方法")
    url: str = Field(default="", description="请求 URL")
    headers: dict[str, str] = Field(default_factory=dict, description="请求头")
    params: dict[str, Any] = Field(default_factory=dict, description="查询参数")
    body: Optional[str] = Field(default=None, description="请求体")
    timeout: int = Field(default=30, ge=1, le=300, description="超时时间（秒）")


class NodeConfig(BaseModel):
    """节点配置（联合类型）"""
    id: str = Field(..., description="节点 ID")
    type: NodeType = Field(..., description="节点类型")
    title: str = Field(..., description="节点标题")
    
    # 各类型节点的具体配置
    start: Optional[StartNode] = Field(default=None, description="开始节点配置")
    end: Optional[EndNode] = Field(default=None, description="结束节点配置")
    llm: Optional[LLMNode] = Field(default=None, description="LLM 节点配置")
    knowledge_retrieval: Optional[KnowledgeRetrievalNode] = Field(default=None, description="知识检索节点配置")
    question_classifier: Optional[QuestionClassifierNode] = Field(default=None, description="问题分类节点配置")
    if_else: Optional[IfElseNode] = Field(default=None, description="条件分支节点配置")
    code: Optional[CodeNode] = Field(default=None, description="代码执行节点配置")
    template_transform: Optional[TemplateTransformNode] = Field(default=None, description="模板转换节点配置")
    answer: Optional[AnswerNode] = Field(default=None, description="回答节点配置")
    tool: Optional[ToolNode] = Field(default=None, description="工具节点配置")
    http_request: Optional[HttpRequestNode] = Field(default=None, description="HTTP 请求节点配置")


class Edge(BaseModel):
    """边（节点连接）配置"""
    id: str = Field(..., description="边 ID")
    source: str = Field(..., description="源节点 ID")
    target: str = Field(..., description="目标节点 ID")
    source_handle: Optional[str] = Field(default=None, description="源节点句柄（用于分支）")
    target_handle: Optional[str] = Field(default=None, description="目标节点句柄")


class WorkflowGraph(BaseModel):
    """工作流图配置"""
    nodes: list[NodeConfig] = Field(default_factory=list, description="节点列表")
    edges: list[Edge] = Field(default_factory=list, description="边列表")


class WorkflowConfig(BaseModel):
    """工作流配置"""
    name: str = Field(..., description="工作流名称")
    description: str = Field(default="", description="工作流描述")
    icon: str = Field(default="🤖", description="图标")
    graph: WorkflowGraph = Field(default_factory=WorkflowGraph, description="工作流图")
    features: dict[str, Any] = Field(default_factory=dict, description="特性配置")


class ConversationConfig(BaseModel):
    """对话流配置"""
    name: str = Field(..., description="应用名称")
    description: str = Field(default="", description="应用描述")
    icon: str = Field(default="🤖", description="图标")
    model: ModelConfig = Field(default_factory=ModelConfig, description="模型配置")
    prompt_template: str = Field(default="", description="提示词模板")
    system_prompt: Optional[str] = Field(default=None, description="系统提示词")
    variables: list[Variable] = Field(default_factory=list, description="对话变量")
    knowledge_base_ids: list[str] = Field(default_factory=list, description="知识库 ID 列表")
    tools: list[dict[str, Any]] = Field(default_factory=list, description="工具列表")
    opening_statement: Optional[str] = Field(default=None, description="开场白")
    suggested_questions: list[str] = Field(default_factory=list, description="推荐问题")


class DifyDSL(BaseModel):
    """Dify DSL 根模型（兼容 Dify 0.5.0）"""
    version: str = Field(default="0.5.0", description="DSL 版本")
    kind: str = Field(default="app", description="类型标识")
    app: dict[str, Any] = Field(default_factory=dict, description="应用配置")
    workflow: Optional[WorkflowConfig] = Field(default=None, description="工作流配置")
    conversation: Optional[ConversationConfig] = Field(default=None, description="对话流配置（用于 0.5.0 的 advanced-chat 模式）")
    
    class Config:
        """Pydantic 配置"""
        use_enum_values = True
    
    def to_yaml(self) -> str:
        """导出为 YAML 格式（Dify 0.5.0 兼容）"""
        import yaml
        data = self._prepare_for_050()
        return yaml.dump(
            data,
            default_flow_style=False,
            allow_unicode=True,
            sort_keys=False,
        )
    
    def to_dict(self) -> dict[str, Any]:
        """导出为字典（Dify 0.5.0 兼容）"""
        return self._prepare_for_050()
    
    def _prepare_for_050(self) -> dict[str, Any]:
        """准备 Dify 0.5.0 兼容的数据结构"""
        data = {
            "version": "0.5.0",
            "kind": "app",
            "app": self.app.copy() if isinstance(self.app, dict) else {},
        }
        
        # 确保 app 有必要的字段
        if "name" not in data["app"]:
            if self.workflow:
                data["app"]["name"] = self.workflow.name
            elif self.conversation:
                data["app"]["name"] = self.conversation.name
            else:
                data["app"]["name"] = "AI Agent"
        
        if "description" not in data["app"]:
            data["app"]["description"] = ""
        if "icon" not in data["app"]:
            data["app"]["icon"] = "🤖"
        if "icon_background" not in data["app"]:
            data["app"]["icon_background"] = "#2563EB"
        
        # 设置模式
        if self.workflow:
            data["app"]["mode"] = "workflow"
            data["workflow"] = self._convert_workflow_to_050_graph()
        elif self.conversation:
            data["app"]["mode"] = "advanced-chat"
            data["workflow"] = self._convert_conversation_to_workflow()
        
        return data
    
    def _convert_workflow_to_050_graph(self) -> dict:
        """将工作流配置转换为 0.5.0 的 graph 格式"""
        if not self.workflow or not self.workflow.graph:
            return {"nodes": [], "edges": []}
        
        nodes = []
        edges = []
        
        for node in self.workflow.graph.nodes:
            node_data = {
                "id": node.id,
                "data": {
                    "type": node.type.value,
                    "title": node.title,
                }
            }
            
            # 根据节点类型添加具体配置
            if node.type.value == "start" and node.start:
                node_data["data"]["variables"] = [
                    {
                        "variable": v.variable,
                        "label": v.label,
                        "type": v.type.value if hasattr(v.type, 'value') else str(v.type),
                        "required": v.required,
                    }
                    for v in node.start.variables
                ]
            elif node.type.value == "llm" and node.llm:
                node_data["data"]["model"] = {
                    "name": node.llm.model.name,
                    "provider": node.llm.model.provider,
                    "mode": node.llm.model.mode,
                    "temperature": node.llm.model.temperature,
                    "top_p": node.llm.model.top_p,
                    "max_tokens": node.llm.model.max_tokens,
                }
                node_data["data"]["prompt_template"] = [
                    {"role": "system", "text": node.llm.system_prompt or ""},
                    {"role": "user", "text": node.llm.prompt_template or ""},
                ]
                node_data["data"]["context"] = {"enabled": False}
            elif node.type.value == "end" and node.end:
                node_data["data"]["outputs"] = [
                    {
                        "variable": v.variable,
                        "label": v.label,
                        "type": v.type.value if hasattr(v.type, 'value') else str(v.type),
                    }
                    for v in node.end.outputs
                ]
            elif node.type.value == "answer" and node.answer:
                node_data["data"]["answer"] = node.answer.answer
            
            nodes.append(node_data)
        
        for edge in self.workflow.graph.edges:
            edges.append({
                "source": edge.source,
                "target": edge.target,
            })
        
        return {"nodes": nodes, "edges": edges}
    
    def _convert_conversation_to_workflow(self) -> dict:
        """将对话配置转换为 0.5.0 的 workflow 格式"""
        if not self.conversation:
            return {"graph": {"nodes": [], "edges": []}}
        
        conv = self.conversation
        
        # 创建节点
        nodes = [
            {
                "id": "start",
                "data": {
                    "type": "start",
                    "title": "开始",
                    "variables": [],
                }
            },
            {
                "id": "llm",
                "data": {
                    "type": "llm",
                    "title": "AI 响应",
                    "model": {
                        "name": conv.model.name,
                        "provider": conv.model.provider,
                        "mode": conv.model.mode,
                        "temperature": conv.model.temperature,
                        "top_p": conv.model.top_p,
                        "max_tokens": conv.model.max_tokens,
                    },
                    "prompt_template": [
                        {"role": "system", "text": conv.system_prompt or "You are a helpful assistant."},
                        {"role": "user", "text": conv.prompt_template or "{{#sys.query#}}"},
                    ],
                    "context": {
                        "enabled": len(conv.knowledge_base_ids) > 0,
                        "variable": "context",
                    } if conv.knowledge_base_ids else {"enabled": False},
                }
            },
            {
                "id": "answer",
                "data": {
                    "type": "answer",
                    "title": "回答",
                    "answer": "{{#llm.text#}}",
                }
            },
        ]
        
        # 创建边
        edges = [
            {"source": "start", "target": "llm"},
            {"source": "llm", "target": "answer"},
        ]
        
        return {
            "graph": {
                "nodes": nodes,
                "edges": edges,
            }
        }
