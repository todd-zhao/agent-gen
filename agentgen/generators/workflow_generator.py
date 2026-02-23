"""
工作流生成器

根据意图解析结果生成 Dify 工作流/对话流配置
"""

from __future__ import annotations

import uuid
from typing import Optional

from agentgen.core.intent_parser import IntentResult, AppType, TaskType
from agentgen.core.configurator import AgentConfig
from agentgen.models.dify_dsl import (
    DifyDSL,
    WorkflowConfig,
    ConversationConfig,
    ModelConfig,
    Variable,
    VariableType,
    StartNode,
    EndNode,
    LLMNode,
    KnowledgeRetrievalNode,
    QuestionClassifierNode,
    IfElseNode,
    CodeNode,
    AnswerNode,
    ToolNode,
    HttpRequestNode,
    NodeConfig,
    Edge,
    WorkflowGraph,
    NodeType,
)


def generate_node_id(prefix: str = "node") -> str:
    """生成节点 ID"""
    return f"{prefix}_{uuid.uuid4().hex[:8]}"


class WorkflowGenerator:
    """
    工作流生成器
    
    根据用户意图生成 Dify 兼容的工作流或对话流配置
    """
    
    # 任务类型到提示词模板的映射
    PROMPT_TEMPLATES = {
        TaskType.QA: """请根据以下信息回答用户的问题：

{{#context#}}

用户问题：{{#sys.query#}}

请提供准确、详细的回答。""",
        
        TaskType.TEXT_GENERATION: """请根据以下要求生成内容：

{{#context#}}

生成要求：{{#sys.query#}}

请生成符合要求的高质量内容。""",
        
        TaskType.DATA_PROCESSING: """请处理以下数据：

输入数据：{{#sys.query#}}

{{#context#}}

请按照要求处理并输出结果。""",
        
        TaskType.WEB_SEARCH: """请根据搜索结果回答用户问题：

搜索查询：{{#sys.query#}}

搜索结果：{{#context#}}

请综合搜索结果，提供准确的回答。""",
        
        TaskType.CODE_GENERATION: """请根据以下要求生成代码：

需求描述：{{#sys.query#}}

{{#context#}}

请生成完整、可运行的代码，并附带必要的注释说明。""",
        
        TaskType.TRANSLATION: """请将以下内容翻译成目标语言：

原文：{{#sys.query#}}

{{#context#}}

请提供准确、流畅的翻译。""",
        
        TaskType.ANALYSIS: """请对以下内容进行分析：

分析对象：{{#sys.query#}}

{{#context#}}

请提供详细、深入的分析结果。""",
        
        TaskType.CLASSIFICATION: """请对以下内容进行分类：

待分类内容：{{#sys.query#}}

{{#context#}}

请判断其类别并说明理由。""",
        
        TaskType.EXTRACTION: """请从以下内容中提取信息：

源内容：{{#sys.query#}}

{{#context#}}

请提取关键信息并结构化输出。""",
        
        TaskType.SUMMARY: """请对以下内容进行摘要：

原文：{{#sys.query#}}

{{#context#}}

请提炼核心要点，生成简洁的摘要。""",
        
        TaskType.CUSTOM: """请处理用户的请求：

请求内容：{{#sys.query#}}

{{#context#}}

请提供合适的响应。""",
    }
    
    def generate(self, intent: IntentResult) -> DifyDSL:
        """
        根据意图生成 DSL 配置

        Args:
            intent: 意图解析结果

        Returns:
            DifyDSL: Dify DSL 配置
        """
        if intent.app_type == AppType.WORKFLOW:
            return self._generate_workflow(intent)
        else:
            return self._generate_chatbot(intent)
    
    def generate_from_config(self, config: AgentConfig) -> DifyDSL:
        """从配置生成 DSL"""
        if config.app_type == "workflow":
            return self._generate_workflow_from_config(config)
        else:
            return self._generate_chatbot_from_config(config)
    
    def generate_chatbot_from_config(self, config: AgentConfig) -> DifyDSL:
        """从配置生成对话机器人 DSL"""
        # 构建工具列表
        tools = []
        
        if config.needs_web_search:
            tools.append({
                "provider_type": "builtin",
                "provider_id": "builtin",
                "tool_name": "web_search",
            })
        
        if config.needs_http_request:
            tools.append({
                "provider_type": "builtin",
                "provider_id": "builtin",
                "tool_name": "http_request",
            })
        
        # 使用配置的提示词模板
        prompt_template = config.prompt_template or "请根据以下信息响应用户：\n\n{{#context#}}\n\n用户：{{#sys.query#}}\n\n助手："
        
        conversation = ConversationConfig(
            name=config.name,
            description=config.description,
            icon=config.icon,
            model=ModelConfig(
                provider=config.model_provider,
                name=config.model_name,
                temperature=config.temperature,
                max_tokens=config.max_tokens,
                top_p=config.top_p,
            ),
            prompt_template=prompt_template,
            system_prompt=config.system_prompt,
            variables=[
                Variable(
                    variable="sys.query",
                    label="用户输入",
                    type=VariableType.STRING,
                    required=True,
                )
            ],
            knowledge_base_ids=["kb_placeholder"] if config.needs_knowledge_base else [],
            tools=tools,
            opening_statement=config.opening_statement or None,
            suggested_questions=config.suggested_questions,
        )
        
        return DifyDSL(
            version="0.5.0",
            kind="app",
            app={
                "name": config.name,
                "description": config.description,
                "mode": "advanced-chat",
                "icon": config.icon,
            },
            conversation=conversation,
        )
    
    def _generate_workflow_from_config(self, config: AgentConfig) -> DifyDSL:
        """从配置生成工作流 DSL"""
        nodes = []
        edges = []
        
        # 1. 创建开始节点
        start_node = self._create_start_node_from_config(config)
        nodes.append(start_node)
        prev_node_id = start_node.id
        
        # 2. 根据功能需求添加节点
        if config.needs_knowledge_base:
            kb_node = self._create_knowledge_retrieval_node_from_config(config)
            nodes.append(kb_node)
            edges.append(Edge(
                id=generate_node_id("edge"),
                source=prev_node_id,
                target=kb_node.id,
            ))
            prev_node_id = kb_node.id
        
        if config.needs_web_search:
            search_node = self._create_web_search_node_from_config(config)
            nodes.append(search_node)
            edges.append(Edge(
                id=generate_node_id("edge"),
                source=prev_node_id,
                target=search_node.id,
            ))
            prev_node_id = search_node.id
        
        if config.needs_http_request:
            http_node = self._create_http_request_node_from_config(config)
            nodes.append(http_node)
            edges.append(Edge(
                id=generate_node_id("edge"),
                source=prev_node_id,
                target=http_node.id,
            ))
            prev_node_id = http_node.id
        
        # 3. 创建 LLM 处理节点
        llm_node = self._create_llm_node_from_config(config)
        nodes.append(llm_node)
        edges.append(Edge(
            id=generate_node_id("edge"),
            source=prev_node_id,
            target=llm_node.id,
        ))
        prev_node_id = llm_node.id
        
        # 4. 创建结束节点
        end_node = self._create_end_node_from_config(config)
        nodes.append(end_node)
        edges.append(Edge(
            id=generate_node_id("edge"),
            source=prev_node_id,
            target=end_node.id,
        ))
        
        workflow = WorkflowConfig(
            name=config.name,
            description=config.description,
            icon=config.icon,
            graph=WorkflowGraph(nodes=nodes, edges=edges),
        )
        
        return DifyDSL(
            version="0.5.0",
            kind="app",
            app={
                "name": config.name,
                "description": config.description,
                "mode": "workflow",
                "icon": config.icon,
            },
            workflow=workflow,
        )
    
    def _generate_workflow(self, intent: IntentResult) -> DifyDSL:
        """生成工作流应用"""
        nodes = []
        edges = []
        
        # 1. 创建开始节点
        start_node = self._create_start_node(intent)
        nodes.append(start_node)
        prev_node_id = start_node.id
        
        # 2. 根据功能需求添加节点
        if intent.needs_knowledge_base:
            kb_node = self._create_knowledge_retrieval_node(intent)
            nodes.append(kb_node)
            edges.append(Edge(
                id=generate_node_id("edge"),
                source=prev_node_id,
                target=kb_node.id,
            ))
            prev_node_id = kb_node.id
        
        if intent.needs_classification:
            class_node = self._create_classification_node(intent)
            nodes.append(class_node)
            edges.append(Edge(
                id=generate_node_id("edge"),
                source=prev_node_id,
                target=class_node.id,
            ))
            prev_node_id = class_node.id
        
        if intent.needs_web_search:
            search_node = self._create_web_search_node(intent)
            nodes.append(search_node)
            edges.append(Edge(
                id=generate_node_id("edge"),
                source=prev_node_id,
                target=search_node.id,
            ))
            prev_node_id = search_node.id
        
        if intent.needs_http_request:
            http_node = self._create_http_request_node(intent)
            nodes.append(http_node)
            edges.append(Edge(
                id=generate_node_id("edge"),
                source=prev_node_id,
                target=http_node.id,
            ))
            prev_node_id = http_node.id
        
        # 3. 创建 LLM 处理节点
        llm_node = self._create_llm_node(intent)
        nodes.append(llm_node)
        edges.append(Edge(
            id=generate_node_id("edge"),
            source=prev_node_id,
            target=llm_node.id,
        ))
        prev_node_id = llm_node.id
        
        # 4. 创建结束节点
        end_node = self._create_end_node(intent)
        nodes.append(end_node)
        edges.append(Edge(
            id=generate_node_id("edge"),
            source=prev_node_id,
            target=end_node.id,
        ))
        
        workflow = WorkflowConfig(
            name=intent.name,
            description=intent.description,
            icon=self._get_icon_for_task(intent.task_type),
            graph=WorkflowGraph(nodes=nodes, edges=edges),
        )
        
        return DifyDSL(
            version="1.0.0",
            kind="workflow",
            app={
                "name": intent.name,
                "description": intent.description,
                "mode": "workflow",
            },
            workflow=workflow,
        )
    
    def _generate_chatbot(self, intent: IntentResult) -> DifyDSL:
        """生成对话机器人应用"""
        # 构建工具列表
        tools = []
        
        if intent.needs_web_search:
            tools.append({
                "provider_type": "builtin",
                "provider_id": "builtin",
                "tool_name": "web_search",
            })
        
        if intent.needs_http_request:
            tools.append({
                "provider_type": "builtin",
                "provider_id": "builtin",
                "tool_name": "http_request",
            })
        
        conversation = ConversationConfig(
            name=intent.name,
            description=intent.description,
            icon=self._get_icon_for_task(intent.task_type),
            model=ModelConfig(
                provider=intent.model_provider,
                name=intent.model_name,
            ),
            prompt_template=self.PROMPT_TEMPLATES.get(intent.task_type, self.PROMPT_TEMPLATES[TaskType.CUSTOM]),
            system_prompt=self._get_system_prompt(intent),
            variables=[
                Variable(
                    variable="sys.query",
                    label="用户输入",
                    type=VariableType.STRING,
                    required=True,
                )
            ],
            knowledge_base_ids=["kb_placeholder"] if intent.needs_knowledge_base else [],
            tools=tools,
            opening_statement=self._get_opening_statement(intent),
            suggested_questions=self._get_suggested_questions(intent),
        )
        
        return DifyDSL(
            version="1.0.0",
            kind="chatbot",
            app={
                "name": intent.name,
                "description": intent.description,
                "mode": "chat",
            },
            conversation=conversation,
        )
    
    def _create_start_node(self, intent: IntentResult) -> NodeConfig:
        """创建开始节点（0.5.0 格式）"""
        variables = [
            Variable(
                variable="sys.query",
                label="用户输入",
                type=VariableType.STRING,
                required=True,
                description="用户的查询或请求",
            )
        ]

        # 添加额外的输入变量
        for var_name in intent.input_variables:
            variables.append(Variable(
                variable=var_name.lower().replace(" ", "_"),
                label=var_name,
                type=VariableType.STRING,
                required=False,
            ))

        return NodeConfig(
            id=generate_node_id("start"),
            type=NodeType.START,
            title="开始",
            start=StartNode(
                title="开始",
                variables=variables,
            ),
        )
    
    def _create_start_node_from_config(self, config: AgentConfig) -> NodeConfig:
        """从配置创建开始节点"""
        variables = [
            Variable(
                variable="sys.query",
                label="用户输入",
                type=VariableType.STRING,
                required=True,
                description="用户的查询或请求",
            )
        ]
        
        return NodeConfig(
            id=generate_node_id("start"),
            type=NodeType.START,
            title="开始",
            start=StartNode(
                title="开始",
                variables=variables,
            ),
        )
    
    def _create_end_node_from_config(self, config: AgentConfig) -> NodeConfig:
        """从配置创建结束节点"""
        return NodeConfig(
            id=generate_node_id("end"),
            type=NodeType.END,
            title="结束",
            end=EndNode(
                title="结束",
                outputs=[
                    Variable(
                        variable="result",
                        label="处理结果",
                        type=VariableType.STRING,
                        description="工作流的最终输出结果",
                    )
                ],
            ),
        )
    
    def _create_llm_node_from_config(self, config: AgentConfig) -> NodeConfig:
        """从配置创建 LLM 节点"""
        return NodeConfig(
            id=generate_node_id("llm"),
            type=NodeType.LLM,
            title="AI 处理",
            llm=LLMNode(
                title="AI 处理",
                context=[],
                model=ModelConfig(
                    provider=config.model_provider,
                    name=config.model_name,
                    temperature=config.temperature,
                    max_tokens=config.max_tokens,
                    top_p=config.top_p,
                ),
                prompt_template=config.prompt_template,
                system_prompt=config.system_prompt,
            ),
        )
    
    def _create_knowledge_retrieval_node_from_config(self, config: AgentConfig) -> NodeConfig:
        """从配置创建知识检索节点"""
        return NodeConfig(
            id=generate_node_id("kb"),
            type=NodeType.KNOWLEDGE_RETRIEVAL,
            title="知识检索",
            knowledge_retrieval=KnowledgeRetrievalNode(
                title="知识检索",
                query_variable="sys.query",
                knowledge_base_ids=["kb_placeholder"],
                retrieval_mode="hybrid",
                top_k=5,
                score_threshold=0.5,
            ),
        )
    
    def _create_web_search_node_from_config(self, config: AgentConfig) -> NodeConfig:
        """从配置创建网络搜索节点"""
        return NodeConfig(
            id=generate_node_id("search"),
            type=NodeType.TOOL,
            title="网络搜索",
            tool=ToolNode(
                title="网络搜索",
                provider_type="builtin",
                provider_id="builtin",
                tool_name="web_search",
                tool_parameters={
                    "query": "{{#sys.query#}}",
                },
            ),
        )
    
    def _create_http_request_node_from_config(self, config: AgentConfig) -> NodeConfig:
        """从配置创建 HTTP 请求节点"""
        return NodeConfig(
            id=generate_node_id("http"),
            type=NodeType.HTTP_REQUEST,
            title="API 调用",
            http_request=HttpRequestNode(
                title="API 调用",
                method="GET",
                url="https://api.example.com/endpoint",
                headers={"Content-Type": "application/json"},
                params={"query": "{{#sys.query#}}"},
                timeout=30,
            ),
        )
    
    def _create_end_node(self, intent: IntentResult) -> NodeConfig:
        """创建结束节点（0.5.0 格式）"""
        return NodeConfig(
            id=generate_node_id("end"),
            type=NodeType.END,
            title="结束",
            end=EndNode(
                title="结束",
                outputs=[
                    Variable(
                        variable="result",
                        label="处理结果",
                        type=VariableType.STRING,
                        description="工作流的最终输出结果",
                    )
                ],
            ),
        )
    
    def _create_llm_node(self, intent: IntentResult) -> NodeConfig:
        """创建 LLM 节点（0.5.0 格式）"""
        prompt_template = self.PROMPT_TEMPLATES.get(intent.task_type, self.PROMPT_TEMPLATES[TaskType.CUSTOM])
        
        return NodeConfig(
            id=generate_node_id("llm"),
            type=NodeType.LLM,
            title="AI 处理",
            llm=LLMNode(
                title="AI 处理",
                context=[],
                model=ModelConfig(
                    provider=intent.model_provider,
                    name=intent.model_name,
                    temperature=0.7,
                ),
                prompt_template=prompt_template,
                system_prompt=self._get_system_prompt(intent),
            ),
        )
    
    def _create_knowledge_retrieval_node(self, intent: IntentResult) -> NodeConfig:
        """创建知识检索节点"""
        return NodeConfig(
            id=generate_node_id("kb"),
            type=NodeType.KNOWLEDGE_RETRIEVAL,
            title="知识检索",
            knowledge_retrieval=KnowledgeRetrievalNode(
                title="知识检索",
                query_variable="sys.query",
                knowledge_base_ids=["kb_placeholder"],
                retrieval_mode="hybrid",
                top_k=5,
                score_threshold=0.5,
            ),
        )
    
    def _create_classification_node(self, intent: IntentResult) -> NodeConfig:
        """创建问题分类节点"""
        return NodeConfig(
            id=generate_node_id("class"),
            type=NodeType.QUESTION_CLASSIFIER,
            title="问题分类",
            question_classifier=QuestionClassifierNode(
                title="问题分类",
                query_variable="sys.query",
                classes=[
                    {"name": "category_1", "id": "cat1"},
                    {"name": "category_2", "id": "cat2"},
                    {"name": "other", "id": "other"},
                ],
                model=ModelConfig(
                    provider=intent.model_provider,
                    name=intent.model_name,
                ),
            ),
        )
    
    def _create_web_search_node(self, intent: IntentResult) -> NodeConfig:
        """创建网络搜索节点（使用工具节点模拟）"""
        return NodeConfig(
            id=generate_node_id("search"),
            type=NodeType.TOOL,
            title="网络搜索",
            tool=ToolNode(
                title="网络搜索",
                provider_type="builtin",
                provider_id="builtin",
                tool_name="web_search",
                tool_parameters={
                    "query": "{{#sys.query#}}",
                },
            ),
        )
    
    def _create_http_request_node(self, intent: IntentResult) -> NodeConfig:
        """创建 HTTP 请求节点"""
        return NodeConfig(
            id=generate_node_id("http"),
            type=NodeType.HTTP_REQUEST,
            title="API 调用",
            http_request=HttpRequestNode(
                title="API 调用",
                method="GET",
                url="https://api.example.com/endpoint",
                headers={"Content-Type": "application/json"},
                params={"query": "{{#sys.query#}}"},
                timeout=30,
            ),
        )
    
    def _get_system_prompt(self, intent: IntentResult) -> str:
        """获取系统提示词"""
        base_prompts = {
            TaskType.QA: "你是一个专业的问答助手，擅长根据提供的信息准确回答用户问题。",
            TaskType.TEXT_GENERATION: "你是一个优秀的内容创作者，擅长生成高质量、有吸引力的文本内容。",
            TaskType.DATA_PROCESSING: "你是一个数据处理专家，擅长分析和转换各种格式的数据。",
            TaskType.WEB_SEARCH: "你是一个信息检索助手，擅长整合网络搜索结果为用户提供准确答案。",
            TaskType.CODE_GENERATION: "你是一个专业的程序员，擅长编写清晰、高效、可维护的代码。",
            TaskType.TRANSLATION: "你是一个专业的翻译，擅长提供准确、流畅、符合语境的翻译。",
            TaskType.ANALYSIS: "你是一个分析专家，擅长深入分析问题并提供有价值的洞察。",
            TaskType.CLASSIFICATION: "你是一个分类专家，擅长准确判断内容的类别。",
            TaskType.EXTRACTION: "你是一个信息抽取专家，擅长从文本中提取关键信息。",
            TaskType.SUMMARY: "你是一个摘要专家，擅长提炼核心要点并生成简洁的摘要。",
            TaskType.CUSTOM: "你是一个有用的 AI 助手，擅长帮助用户完成各种任务。",
        }
        
        return base_prompts.get(intent.task_type, base_prompts[TaskType.CUSTOM])
    
    def _get_icon_for_task(self, task_type: TaskType) -> str:
        """根据任务类型获取图标"""
        icons = {
            TaskType.QA: "🤖",
            TaskType.TEXT_GENERATION: "✍️",
            TaskType.DATA_PROCESSING: "📊",
            TaskType.WEB_SEARCH: "🔍",
            TaskType.CODE_GENERATION: "💻",
            TaskType.TRANSLATION: "🌐",
            TaskType.ANALYSIS: "📈",
            TaskType.CLASSIFICATION: "🏷️",
            TaskType.EXTRACTION: "📥",
            TaskType.SUMMARY: "📝",
            TaskType.CUSTOM: "🤖",
        }
        return icons.get(task_type, "🤖")
    
    def _get_opening_statement(self, intent: IntentResult) -> str:
        """获取开场白"""
        openings = {
            TaskType.QA: "您好！我是问答助手，有什么我可以帮您的吗？",
            TaskType.TEXT_GENERATION: "您好！我可以帮您创作各种类型的内容，请告诉我您的需求。",
            TaskType.DATA_PROCESSING: "您好！我可以帮您处理和分析数据，请提供您的数据。",
            TaskType.WEB_SEARCH: "您好！我可以帮您搜索网络信息，请问您想了解什么？",
            TaskType.CODE_GENERATION: "您好！我是编程助手，可以帮您编写代码，请描述您的需求。",
            TaskType.TRANSLATION: "您好！我可以帮您翻译各种语言，请提供需要翻译的内容。",
            TaskType.ANALYSIS: "您好！我可以帮您进行深入分析，请提供需要分析的内容。",
            TaskType.CLASSIFICATION: "您好！我可以帮您对内容进行分类，请提供需要分类的内容。",
            TaskType.EXTRACTION: "您好！我可以帮您提取关键信息，请提供需要处理的文本。",
            TaskType.SUMMARY: "您好！我可以帮您生成摘要，请提供需要总结的内容。",
            TaskType.CUSTOM: "您好！我是 AI 助手，有什么可以帮您的吗？",
        }
        return openings.get(intent.task_type, openings[TaskType.CUSTOM])
    
    def _get_suggested_questions(self, intent: IntentResult) -> list[str]:
        """获取推荐问题"""
        questions_map = {
            TaskType.QA: [
                "你能解释一下什么是人工智能吗？",
                "如何学习 Python 编程？",
                "什么是机器学习？",
            ],
            TaskType.TEXT_GENERATION: [
                "帮我写一篇关于科技发展的文章",
                "创作一首关于春天的诗歌",
                "写一个产品推广文案",
            ],
            TaskType.CODE_GENERATION: [
                "用 Python 写一个快速排序算法",
                "创建一个简单的网页计算器",
                "写一个 API 接口示例",
            ],
            TaskType.TRANSLATION: [
                "把这句话翻译成英文",
                "帮我翻译这段技术文档",
                "这句话用日语怎么说",
            ],
            TaskType.ANALYSIS: [
                "分析一下这个数据集的特点",
                "评估一下这个方案的可行性",
                "分析一下市场趋势",
            ],
        }
        return questions_map.get(intent.task_type, [
            "你能帮我做什么？",
            "如何使用这个功能？",
            "有什么使用建议吗？",
        ])
