"""
需求分析器

使用 LLM 分析用户需求，提取详细的配置信息
"""

from __future__ import annotations

import json
from typing import Optional
from dataclasses import dataclass

from agentgen.llm.client import LLMClient, Message


@dataclass
class AnalysisResult:
    """分析结果"""
    # 基本信息
    name: str
    description: str
    icon: str
    
    # 应用类型
    app_type: str  # chatbot 或 workflow
    
    # 模型配置
    suggested_provider: str
    suggested_model: str
    reason: str
    
    # 功能需求
    needs_knowledge_base: bool
    needs_web_search: bool
    needs_code_execution: bool
    needs_http_request: bool
    needs_iteration: bool
    needs_classification: bool
    
    # 输入输出
    input_variables: list[str]
    output_format: str
    
    # 提示词
    system_prompt: str
    prompt_template: str
    
    # 对话配置
    opening_statement: str
    suggested_questions: list[str]
    
    # 工作流节点（如果是工作流类型）
    workflow_nodes: list[dict]
    
    # 分析详情
    analysis_details: str


class RequirementAnalyzer:
    """
    需求分析器
    
    使用 LLM 深入分析用户需求，生成详细的配置方案
    """
    
    # 分析提示词模板
    ANALYSIS_PROMPT = """你是一个专业的 AI 应用架构师，负责分析用户需求并设计智能体配置方案。

请分析以下用户需求，并生成详细的配置方案：

用户需求：{user_requirement}

请按照以下 JSON 格式返回分析结果：

```json
{{
    "name": "智能体名称（简洁明了）",
    "description": "智能体描述（50 字以内）",
    "icon": "图标 emoji",
    "app_type": "chatbot 或 workflow",
    "suggested_provider": "推荐的模型提供商（aliyun/deepseek/zhipu/kimi/minimax）",
    "suggested_model": "推荐的具体模型",
    "reason": "推荐该模型的理由",
    "needs_knowledge_base": true/false,
    "needs_web_search": true/false,
    "needs_code_execution": true/false,
    "needs_http_request": true/false,
    "needs_iteration": true/false,
    "needs_classification": true/false,
    "input_variables": ["变量 1", "变量 2"],
    "output_format": "期望的输出格式描述",
    "system_prompt": "系统提示词（设定 AI 角色和行为准则）",
    "prompt_template": "提示词模板（使用{{{{#sys.query#}}}}表示用户输入，{{{{#context#}}}}表示上下文）",
    "opening_statement": "开场白（对话型应用）",
    "suggested_questions": ["推荐问题 1", "推荐问题 2", "推荐问题 3"],
    "workflow_nodes": [
        {{
            "type": "节点类型（start/llm/knowledge_retrieval/code/http_request/answer/end）",
            "title": "节点标题",
            "description": "节点功能描述"
        }}
    ],
    "analysis_details": "详细的分析说明，包括设计思路和关键考虑因素"
}}
```

注意：
1. 确保 JSON 格式正确，可以被直接解析
2. 系统提示词要清晰定义 AI 的角色、职责和行为准则
3. 提示词模板要合理使用变量
4. 工作流节点要符合逻辑顺序
5. 根据任务特点推荐最合适的国产模型
"""

    def __init__(self, llm_client: LLMClient):
        """
        初始化分析器
        
        Args:
            llm_client: LLM 客户端
        """
        self.llm_client = llm_client
    
    def analyze(self, user_requirement: str) -> AnalysisResult:
        """
        分析用户需求
        
        Args:
            user_requirement: 用户需求描述
            
        Returns:
            AnalysisResult: 分析结果
        """
        # 构建提示词
        prompt = self.ANALYSIS_PROMPT.format(
            user_requirement=user_requirement
        )
        
        # 调用 LLM
        response = self.llm_client.chat_completion(
            system_prompt="你是一个专业的 AI 应用架构师，擅长分析用户需求并设计最优的智能体配置方案。请返回标准的 JSON 格式。",
            user_prompt=prompt,
        )
        
        # 解析 JSON 结果
        content = response.content.strip()
        
        # 尝试提取 JSON（处理可能的 markdown 格式）
        json_str = self._extract_json(content)
        
        try:
            data = json.loads(json_str)
        except json.JSONDecodeError as e:
            raise ValueError(f"解析分析结果失败：{e}\n原始内容：{content}")
        
        return self._parse_result(data)
    
    def _extract_json(self, content: str) -> str:
        """从内容中提取 JSON"""
        # 处理 markdown 代码块
        if "```json" in content:
            start = content.find("```json") + 7
            end = content.find("```", start)
            return content[start:end].strip()
        elif "```" in content:
            start = content.find("```") + 3
            end = content.find("```", start)
            return content[start:end].strip()
        
        # 尝试直接解析
        return content.strip()
    
    def _parse_result(self, data: dict) -> AnalysisResult:
        """解析结果数据"""
        return AnalysisResult(
            name=data.get("name", "AI 助手"),
            description=data.get("description", ""),
            icon=data.get("icon", "🤖"),
            app_type=data.get("app_type", "chatbot"),
            suggested_provider=data.get("suggested_provider", "aliyun"),
            suggested_model=data.get("suggested_model", "qwen-plus"),
            reason=data.get("reason", ""),
            needs_knowledge_base=data.get("needs_knowledge_base", False),
            needs_web_search=data.get("needs_web_search", False),
            needs_code_execution=data.get("needs_code_execution", False),
            needs_http_request=data.get("needs_http_request", False),
            needs_iteration=data.get("needs_iteration", False),
            needs_classification=data.get("needs_classification", False),
            input_variables=data.get("input_variables", []),
            output_format=data.get("output_format", ""),
            system_prompt=data.get("system_prompt", "你是一个有用的 AI 助手。"),
            prompt_template=data.get("prompt_template", ""),
            opening_statement=data.get("opening_statement", ""),
            suggested_questions=data.get("suggested_questions", []),
            workflow_nodes=data.get("workflow_nodes", []),
            analysis_details=data.get("analysis_details", ""),
        )
    
    def analyze_streaming(
        self,
        user_requirement: str,
        callback: callable = None,
    ) -> AnalysisResult:
        """
        流式分析用户需求
        
        Args:
            user_requirement: 用户需求描述
            callback: 接收流式输出的回调函数
            
        Returns:
            AnalysisResult: 分析结果
        """
        prompt = self.ANALYSIS_PROMPT.format(
            user_requirement=user_requirement
        )
        
        # 流式调用
        full_content = ""
        for chunk in self.llm_client.chat_completion(
            system_prompt="你是一个专业的 AI 应用架构师。请返回标准的 JSON 格式。",
            user_prompt=prompt,
            stream=True,
        ):
            full_content += chunk
            if callback:
                callback(chunk)
        
        # 解析结果
        json_str = self._extract_json(full_content)
        data = json.loads(json_str)
        
        return self._parse_result(data)
