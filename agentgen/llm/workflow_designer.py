"""
工作流设计器

使用 LLM 设计工作流结构
"""

from __future__ import annotations

import json
from typing import Optional
from dataclasses import dataclass

from agentgen.llm.client import LLMClient


@dataclass
class WorkflowDesign:
    """工作流设计结果"""
    name: str
    description: str
    nodes: list[dict]
    edges: list[dict]
    design_rationale: str
    optimization_suggestions: list[str]


class WorkflowDesigner:
    """
    工作流设计器
    
    使用 LLM 设计最优的工作流结构
    """
    
    # 设计工作流的提示词
    DESIGN_PROMPT = """你是一个工作流设计专家，负责设计高效的 AI 工作流。

请根据以下需求设计工作流：

**应用名称**：{name}
**应用描述**：{description}
**功能需求**：
{requirements}
**输入**：{inputs}
**期望输出**：{output}

请设计一个合理的工作流，包含以下信息：

```json
{{
    "name": "工作流名称",
    "description": "工作流描述",
    "nodes": [
        {{
            "id": "节点 ID（英文，如 start, llm, kb_retrieval）",
            "type": "节点类型（start/llm/knowledge_retrieval/question_classifier/if_else/code/template_transform/answer/tool/http_request/end）",
            "title": "节点标题（中文）",
            "description": "节点功能描述",
            "config": {{
                // 节点特定配置
            }}
        }}
    ],
    "edges": [
        {{
            "source": "源节点 ID",
            "target": "目标节点 ID"
        }}
    ],
    "design_rationale": "设计思路和理由",
    "optimization_suggestions": ["优化建议 1", "优化建议 2"]
}}
```

节点类型说明：
- start: 开始节点，接收输入
- llm: LLM 处理节点，进行 AI 推理
- knowledge_retrieval: 知识检索节点，从知识库检索信息
- question_classifier: 问题分类节点，判断问题类型
- if_else: 条件分支节点，根据条件分流
- code: 代码执行节点，运行代码
- template_transform: 模板转换节点，格式化输出
- answer: 回答节点，输出最终结果
- tool: 工具调用节点，调用外部工具
- http_request: HTTP 请求节点，调用 API
- end: 结束节点，输出结果

设计原则：
1. 节点数量适中，避免过于复杂
2. 逻辑清晰，数据流向明确
3. 充分利用各节点的优势
4. 考虑异常处理和边界情况
5. 优先使用国产模型兼容的节点类型
"""

    # 优化工作流的提示词
    OPTIMIZE_PROMPT = """请优化以下工作流设计：

**原始设计**：
{workflow_design}

**使用反馈**：
{feedback}

请从以下角度进行优化：
1. 简化不必要的节点
2. 优化节点间的连接逻辑
3. 提高执行效率
4. 增强鲁棒性

返回优化后的 JSON 设计。"""

    def __init__(self, llm_client: LLMClient):
        """
        初始化设计器
        
        Args:
            llm_client: LLM 客户端
        """
        self.llm_client = llm_client
    
    def design(
        self,
        name: str,
        description: str,
        requirements: list[str],
        inputs: list[str],
        output: str,
    ) -> WorkflowDesign:
        """
        设计工作流
        
        Args:
            name: 应用名称
            description: 应用描述
            requirements: 功能需求列表
            inputs: 输入列表
            output: 期望输出
            
        Returns:
            WorkflowDesign: 设计结果
        """
        prompt = self.DESIGN_PROMPT.format(
            name=name,
            description=description,
            requirements="\n".join(f"- {r}" for r in requirements),
            inputs=", ".join(inputs) if inputs else "用户查询",
            output=output,
        )
        
        response = self.llm_client.chat_completion(
            system_prompt="你是工作流设计专家，返回标准的 JSON 格式。确保节点类型是 Dify 支持的。",
            user_prompt=prompt,
        )
        
        content = response.content.strip()
        json_str = self._extract_json(content)
        
        try:
            data = json.loads(json_str)
        except json.JSONDecodeError as e:
            raise ValueError(f"解析工作流设计失败：{e}")
        
        return WorkflowDesign(
            name=data.get("name", name),
            description=data.get("description", description),
            nodes=data.get("nodes", []),
            edges=data.get("edges", []),
            design_rationale=data.get("design_rationale", ""),
            optimization_suggestions=data.get("optimization_suggestions", []),
        )
    
    def optimize(
        self,
        workflow_design: WorkflowDesign,
        feedback: str = "",
    ) -> WorkflowDesign:
        """
        优化工作流
        
        Args:
            workflow_design: 原始设计
            feedback: 使用反馈
            
        Returns:
            WorkflowDesign: 优化后的设计
        """
        # 将设计转换为字符串
        design_str = json.dumps({
            "name": workflow_design.name,
            "description": workflow_design.description,
            "nodes": workflow_design.nodes,
            "edges": workflow_design.edges,
        }, ensure_ascii=False, indent=2)
        
        prompt = self.OPTIMIZE_PROMPT.format(
            workflow_design=design_str,
            feedback=feedback or "请从效率和简洁性角度进行优化",
        )
        
        response = self.llm_client.chat_completion(
            system_prompt="你是工作流优化专家，返回标准的 JSON 格式。",
            user_prompt=prompt,
        )
        
        content = response.content.strip()
        json_str = self._extract_json(content)
        data = json.loads(json_str)
        
        return WorkflowDesign(
            name=data.get("name", workflow_design.name),
            description=data.get("description", workflow_design.description),
            nodes=data.get("nodes", []),
            edges=data.get("edges", []),
            design_rationale=data.get("design_rationale", ""),
            optimization_suggestions=data.get("optimization_suggestions", []),
        )
    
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
        
        return content.strip()
    
    def quick_design(
        self,
        task_description: str,
        app_type: str = "workflow",
    ) -> WorkflowDesign:
        """
        快速设计工作流
        
        Args:
            task_description: 任务描述
            app_type: 应用类型
            
        Returns:
            WorkflowDesign: 设计结果
        """
        prompt = f"""请为以下任务快速设计一个工作流：

**任务描述**：{task_description}
**应用类型**：{app_type}

返回简化的 JSON 格式，包含 nodes 和 edges 即可。

```json
{{
    "name": "应用名称",
    "description": "应用描述",
    "nodes": [
        {{"id": "start", "type": "start", "title": "开始"}},
        {{"id": "llm", "type": "llm", "title": "AI 处理"}},
        {{"id": "end", "type": "end", "title": "结束"}}
    ],
    "edges": [
        {{"source": "start", "target": "llm"}},
        {{"source": "llm", "target": "end"}}
    ]
}}
```"""
        
        response = self.llm_client.chat_completion(
            system_prompt="你是工作流设计专家，返回标准的 JSON 格式。",
            user_prompt=prompt,
        )
        
        content = response.content.strip()
        json_str = self._extract_json(content)
        data = json.loads(json_str)
        
        return WorkflowDesign(
            name=data.get("name", "AI 工作流"),
            description=data.get("description", ""),
            nodes=data.get("nodes", []),
            edges=data.get("edges", []),
            design_rationale="",
            optimization_suggestions=[],
        )
