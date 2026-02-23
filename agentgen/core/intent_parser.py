"""
意图解析器

分析用户意图，提取构建智能体所需的关键信息
"""

from __future__ import annotations

import re
from dataclasses import dataclass, field
from enum import Enum
from typing import Optional


class AppType(str, Enum):
    """应用类型"""
    CHATBOT = "chatbot"  # 对话型应用
    WORKFLOW = "workflow"  # 工作流应用


class TaskType(str, Enum):
    """任务类型"""
    QA = "qa"  # 问答
    TEXT_GENERATION = "text_generation"  # 文本生成
    DATA_PROCESSING = "data_processing"  # 数据处理
    WEB_SEARCH = "web_search"  # 网络搜索
    CODE_GENERATION = "code_generation"  # 代码生成
    TRANSLATION = "translation"  # 翻译
    ANALYSIS = "analysis"  # 分析
    CLASSIFICATION = "classification"  # 分类
    EXTRACTION = "extraction"  # 信息抽取
    SUMMARY = "summary"  # 摘要
    CUSTOM = "custom"  # 自定义


@dataclass
class IntentResult:
    """意图解析结果"""
    app_type: AppType = AppType.CHATBOT
    task_type: TaskType = TaskType.CUSTOM
    name: str = ""
    description: str = ""
    
    # 功能需求
    needs_knowledge_base: bool = False
    needs_web_search: bool = False
    needs_code_execution: bool = False
    needs_http_request: bool = False
    needs_file_processing: bool = False
    needs_classification: bool = False
    needs_iteration: bool = False
    
    # 输入输出
    input_variables: list[str] = field(default_factory=list)
    output_format: str = ""
    
    # 模型偏好
    model_provider: str = "openai"
    model_name: str = "gpt-4"
    
    # 原始描述
    original_description: str = ""
    
    # 解析出的额外信息
    extra_info: dict = field(default_factory=dict)


class IntentParser:
    """
    意图解析器
    
    通过分析用户描述，提取构建智能体所需的关键信息
    """
    
    # 关键词映射
    KEYWORD_PATTERNS = {
        # 应用类型关键词
        "workflow": [
            r"工作流", r"流程", r"自动化", r"多步骤", r"顺序", r"管道",
            r"workflow", r"pipeline", r"automation"
        ],
        "chatbot": [
            r"对话", r"聊天", r"客服", r"助手", r"咨询",
            r"chat", r"conversation", r"assistant", r"bot"
        ],
        
        # 任务类型关键词
        "qa": [
            r"问答", r"回答问题", r"咨询", r"faq", r"常见问题"
        ],
        "text_generation": [
            r"生成", r"写作", r"创作", r"撰写", r"编写内容",
            r"write", r"generate", r"create"
        ],
        "data_processing": [
            r"处理数据", r"数据转换", r"格式化", r"清洗",
            r"process", r"transform", r"format"
        ],
        "web_search": [
            r"搜索", r"查询", r"联网", r"网络", r"查找信息",
            r"search", r"lookup", r"find information"
        ],
        "code_generation": [
            r"代码", r"编程", r"开发", r"脚本",
            r"code", r"program", r"script", r"develop"
        ],
        "translation": [
            r"翻译", r"语种", r"语言转换",
            r"translate", r"translation"
        ],
        "analysis": [
            r"分析", r"评估", r"审查",
            r"analyze", r"analysis", r"review"
        ],
        "classification": [
            r"分类", r"归类", r"判断类型",
            r"classify", r"classification", r"categorize"
        ],
        "extraction": [
            r"抽取", r"提取", r"识别信息",
            r"extract", r"extraction", r"identify"
        ],
        "summary": [
            r"摘要", r"总结", r"概述", r"提炼",
            r"summary", r"summarize", r"summarization"
        ],
        
        # 功能需求关键词
        "knowledge_base": [
            r"知识库", r"文档", r"资料", r"手册", r"内部数据",
            r"knowledge", r"document", r"manual"
        ],
        "web_search": [
            r"搜索", r"联网", r"实时", r"最新", r"上网",
            r"search", r"online", r"web", r"internet"
        ],
        "code_execution": [
            r"执行代码", r"运行代码", r"计算", r"脚本执行",
            r"execute code", r"run code", r"compute"
        ],
        "http_request": [
            r"API", r"接口", r"HTTP", r"请求", r"调用服务",
            r"api", r"http", r"request", r"service"
        ],
        "file_processing": [
            r"文件", r"文档", r"PDF", r"Excel", r"Word", r"上传",
            r"file", r"document", r"upload", r"pdf", r"excel"
        ],
        "classification": [
            r"分类", r"分流", r"路由", r"判断类型",
            r"classify", r"route", r"categorize"
        ],
        "iteration": [
            r"循环", r"迭代", r"批量", r"逐个", r"列表处理",
            r"loop", r"iterate", r"batch", r"list"
        ],
    }
    
    # 输入变量模式
    INPUT_PATTERNS = [
        r"输入.*?[:：]\s*(.+?)(?:[,.，。]|$)",
        r"需要.*?[:：]\s*(.+?)(?:[,.，。]|$)",
        r"参数.*?[:：]\s*(.+?)(?:[,.，。]|$)",
        r"提供.*?[:：]\s*(.+?)(?:[,.，。]|$)",
    ]
    
    # 模型偏好模式
    MODEL_PATTERNS = {
        "openai": [r"gpt[-_]?4", r"gpt[-_]?3", r"openai", r"chatgpt"],
        "anthropic": [r"claude", r"anthropic"],
        "azure": [r"azure", r"azure openai"],
        "local": [r"本地", r"ollama", r"llama", r"本地模型"],
    }
    
    def parse(self, description: str) -> IntentResult:
        """
        解析用户描述，提取意图信息
        
        Args:
            description: 用户描述文本
            
        Returns:
            IntentResult: 解析结果
        """
        result = IntentResult(original_description=description)
        text = description.lower()
        text_zh = description
        
        # 1. 检测应用类型
        result.app_type = self._detect_app_type(text, text_zh)
        
        # 2. 检测任务类型
        result.task_type = self._detect_task_type(text, text_zh)
        
        # 3. 检测功能需求
        self._detect_features(result, text, text_zh)
        
        # 4. 提取输入变量
        result.input_variables = self._extract_input_variables(description)
        
        # 5. 提取输出格式
        result.output_format = self._extract_output_format(description)
        
        # 6. 检测模型偏好
        self._detect_model_preference(result, text, text_zh)
        
        # 7. 生成名称和描述
        result.name = self._generate_name(result, description)
        result.description = self._generate_description(result, description)
        
        return result
    
    def _detect_app_type(self, text: str, text_zh: str) -> AppType:
        """检测应用类型"""
        workflow_score = 0
        chatbot_score = 0
        
        # 检查工作流关键词
        for pattern in self.KEYWORD_PATTERNS.get("workflow", []):
            if re.search(pattern, text, re.IGNORECASE) or re.search(pattern, text_zh, re.IGNORECASE):
                workflow_score += 1
        
        # 检查对话机器人关键词
        for pattern in self.KEYWORD_PATTERNS.get("chatbot", []):
            if re.search(pattern, text, re.IGNORECASE) or re.search(pattern, text_zh, re.IGNORECASE):
                chatbot_score += 1
        
        # 多步骤/流程性描述倾向于工作流
        if re.search(r"首先.*然后.*最后", text_zh) or re.search(r"first.*then.*finally", text):
            workflow_score += 2
        
        return AppType.WORKFLOW if workflow_score >= chatbot_score else AppType.CHATBOT
    
    def _detect_task_type(self, text: str, text_zh: str) -> TaskType:
        """检测任务类型"""
        scores = {}
        
        for task_type, patterns in self.KEYWORD_PATTERNS.items():
            if task_type in ["workflow", "chatbot", "knowledge_base", "web_search", 
                           "code_execution", "http_request", "file_processing", 
                           "classification", "iteration"]:
                continue
            
            score = 0
            for pattern in patterns:
                if re.search(pattern, text, re.IGNORECASE) or re.search(pattern, text_zh, re.IGNORECASE):
                    score += 1
            if score > 0:
                scores[task_type] = score
        
        if not scores:
            return TaskType.CUSTOM
        
        best_match = max(scores, key=scores.get)
        return TaskType(best_match)
    
    def _detect_features(self, result: IntentResult, text: str, text_zh: str) -> None:
        """检测功能需求"""
        feature_mapping = {
            "needs_knowledge_base": "knowledge_base",
            "needs_web_search": "web_search",
            "needs_code_execution": "code_execution",
            "needs_http_request": "http_request",
            "needs_file_processing": "file_processing",
            "needs_classification": "classification",
            "needs_iteration": "iteration",
        }
        
        for attr, keyword_key in feature_mapping.items():
            patterns = self.KEYWORD_PATTERNS.get(keyword_key, [])
            for pattern in patterns:
                if re.search(pattern, text, re.IGNORECASE) or re.search(pattern, text_zh, re.IGNORECASE):
                    setattr(result, attr, True)
                    break
    
    def _extract_input_variables(self, description: str) -> list[str]:
        """提取输入变量"""
        variables = []
        
        for pattern in self.INPUT_PATTERNS:
            matches = re.findall(pattern, description, re.IGNORECASE)
            for match in matches:
                # 分割多个变量
                items = re.split(r"[,，;；]", match)
                for item in items:
                    item = item.strip()
                    if item and len(item) < 50:  # 过滤过长的匹配
                        variables.append(item)
        
        return list(set(variables))
    
    def _extract_output_format(self, description: str) -> str:
        """提取输出格式要求"""
        patterns = [
            r"输出.*?[:：]\s*(.+?)(?:[,.，。]|$)",
            r"格式.*?[:：]\s*(.+?)(?:[,.，。]|$)",
            r"以.*?格式 (?:输出 | 返回)",
            r"output.*?[:：]\s*(.+?)(?:[,.，。]|$)",
            r"format.*?[:：]\s*(.+?)(?:[,.，。]|$)",
        ]
        
        for pattern in patterns:
            match = re.search(pattern, description, re.IGNORECASE)
            if match:
                return match.group(1).strip()
        
        return ""
    
    def _detect_model_preference(self, result: IntentResult, text: str, text_zh: str) -> None:
        """检测模型偏好"""
        for provider, patterns in self.MODEL_PATTERNS.items():
            for pattern in patterns:
                if re.search(pattern, text, re.IGNORECASE) or re.search(pattern, text_zh, re.IGNORECASE):
                    result.model_provider = provider
                    # 尝试提取具体模型名
                    model_match = re.search(rf"{pattern}.*?(\d+\.?\d*)", text, re.IGNORECASE)
                    if model_match:
                        result.model_name = f"{provider}-{model_match.group(1)}"
                    return
    
    def _generate_name(self, result: IntentResult, description: str) -> str:
        """生成应用名称"""
        # 尝试从描述中提取名称
        patterns = [
            r"构建一个 (.+?)(?:智能体 | 助手 | 应用 | 系统|bot)",
            r"创建一个 (.+?)(?:智能体 | 助手 | 应用 | 系统|bot)",
            r"make a (.+?)(?:agent|assistant|bot|app)",
            r"build a (.+?)(?:agent|assistant|bot|app)",
        ]
        
        for pattern in patterns:
            match = re.search(pattern, description, re.IGNORECASE)
            if match:
                name = match.group(1).strip()
                if len(name) <= 30:
                    return name
        
        # 默认名称
        if result.task_type != TaskType.CUSTOM:
            return f"{result.task_type.value.title()} Agent"
        return "AI Agent"
    
    def _generate_description(self, result: IntentResult, description: str) -> str:
        """生成应用描述"""
        # 截取原始描述的前 100 个字符作为描述
        if len(description) <= 100:
            return description
        return description[:100] + "..."
