"""
提示词优化器

使用 LLM 生成和优化提示词
"""

from __future__ import annotations

from typing import Optional

from agentgen.llm.client import LLMClient


class PromptOptimizer:
    """
    提示词优化器
    
    使用 LLM 生成高质量的提示词
    """
    
    # 优化提示词的系统提示词
    OPTIMIZE_SYSTEM_PROMPT = """你是一个专业的提示词工程师，擅长编写高质量的 AI 提示词。

你的任务是：
1. 根据用户需求生成专业的系统提示词
2. 设计清晰有效的提示词模板
3. 确保提示词能够引导 AI 产生最佳输出

好的系统提示词应该：
- 清晰定义 AI 的角色和职责
- 说明行为准则和约束条件
- 提供必要的背景信息
- 简洁明了，避免歧义

好的提示词模板应该：
- 合理使用变量（{{{{#sys.query#}}}}表示用户输入，{{{{#context#}}}}表示上下文）
- 结构清晰，逻辑连贯
- 包含必要的指令和示例
- 适应不同的输入场景"""

    # 生成提示词的提示词
    GENERATE_PROMPT = """请根据以下需求生成系统提示词和提示词模板：

**应用信息**：
- 名称：{name}
- 描述：{description}
- 类型：{app_type}
- 目标用户：{target_user}

**功能需求**：
{requirements}

**期望效果**：
{expected_outcome}

请生成：
1. 系统提示词（System Prompt）：设定 AI 的角色、职责和行为准则
2. 提示词模板（Prompt Template）：定义如何处理用户输入

输出格式：
```
SYSTEM_PROMPT:
[你的系统提示词]

PROMPT_TEMPLATE:
[你的提示词模板]
```"""

    # 优化提示词的提示词
    REFINE_PROMPT = """请优化以下提示词，使其更加清晰、有效：

**原始系统提示词**：
{system_prompt}

**原始提示词模板**：
{prompt_template}

**用户反馈/改进方向**：
{feedback}

请提供优化后的版本，并说明改进的理由。

输出格式：
```
OPTIMIZED_SYSTEM_PROMPT:
[优化后的系统提示词]

OPTIMIZED_PROMPT_TEMPLATE:
[优化后的提示词模板]

IMPROVEMENTS:
[改进说明]
```"""

    # 评估提示词的提示词
    EVALUATE_PROMPT = """请评估以下提示词的质量：

**系统提示词**：
{system_prompt}

**提示词模板**：
{prompt_template}

**使用场景**：
{scenario}

请从以下维度进行评估（1-10 分）：
1. 清晰度：提示词是否清晰无歧义
2. 完整性：是否包含必要的信息
3. 可操作性：AI 是否能够根据提示词执行任务
4. 适应性：是否能处理不同的输入场景
5. 效率：是否简洁高效

并给出具体的改进建议。

输出格式：
```
SCORES:
- 清晰度：X/10
- 完整性：X/10
- 可操作性：X/10
- 适应性：X/10
- 效率：X/10
- 总分：X/10

FEEDBACK:
[具体反馈和改进建议]
```"""

    def __init__(self, llm_client: LLMClient):
        """
        初始化优化器
        
        Args:
            llm_client: LLM 客户端
        """
        self.llm_client = llm_client
    
    def generate(
        self,
        name: str,
        description: str,
        app_type: str,
        requirements: list[str],
        expected_outcome: str,
        target_user: str = "普通用户",
    ) -> dict:
        """
        生成提示词
        
        Args:
            name: 应用名称
            description: 应用描述
            app_type: 应用类型
            requirements: 功能需求列表
            expected_outcome: 期望效果
            target_user: 目标用户
            
        Returns:
            包含 system_prompt 和 prompt_template 的字典
        """
        prompt = self.GENERATE_PROMPT.format(
            name=name,
            description=description,
            app_type=app_type,
            requirements="\n".join(f"- {r}" for r in requirements),
            expected_outcome=expected_outcome,
            target_user=target_user,
        )
        
        response = self.llm_client.chat_completion(
            system_prompt=self.OPTIMIZE_SYSTEM_PROMPT,
            user_prompt=prompt,
        )
        
        return self._parse_response(response.content)
    
    def refine(
        self,
        system_prompt: str,
        prompt_template: str,
        feedback: str = "",
    ) -> dict:
        """
        优化提示词
        
        Args:
            system_prompt: 原始系统提示词
            prompt_template: 原始提示词模板
            feedback: 用户反馈或改进方向
            
        Returns:
            包含优化后提示词和改进说明的字典
        """
        prompt = self.REFINE_PROMPT.format(
            system_prompt=system_prompt,
            prompt_template=prompt_template,
            feedback=feedback or "请从清晰度、有效性、简洁性角度进行优化",
        )
        
        response = self.llm_client.chat_completion(
            system_prompt=self.OPTIMIZE_SYSTEM_PROMPT,
            user_prompt=prompt,
        )
        
        result = self._parse_response(response.content)
        result["improvements"] = self._extract_section(response.content, "IMPROVEMENTS")
        
        return result
    
    def evaluate(
        self,
        system_prompt: str,
        prompt_template: str,
        scenario: str,
    ) -> dict:
        """
        评估提示词
        
        Args:
            system_prompt: 系统提示词
            prompt_template: 提示词模板
            scenario: 使用场景
            
        Returns:
            包含评分和反馈的字典
        """
        prompt = self.EVALUATE_PROMPT.format(
            system_prompt=system_prompt,
            prompt_template=prompt_template,
            scenario=scenario,
        )
        
        response = self.llm_client.chat_completion(
            system_prompt=self.OPTIMIZE_SYSTEM_PROMPT,
            user_prompt=prompt,
        )
        
        content = response.content
        return {
            "scores": self._parse_scores(content),
            "feedback": self._extract_section(content, "FEEDBACK"),
        }
    
    def _parse_response(self, content: str) -> dict:
        """解析响应内容"""
        system_prompt = self._extract_section(content, "SYSTEM_PROMPT") or \
                       self._extract_section(content, "OPTIMIZED_SYSTEM_PROMPT")
        prompt_template = self._extract_section(content, "PROMPT_TEMPLATE") or \
                         self._extract_section(content, "OPTIMIZED_PROMPT_TEMPLATE")
        
        return {
            "system_prompt": system_prompt or "",
            "prompt_template": prompt_template or "",
        }
    
    def _extract_section(self, content: str, section_name: str) -> str:
        """提取指定章节内容"""
        markers = [f"{section_name}:", f"**{section_name}**:", f"### {section_name}"]
        
        for marker in markers:
            if marker in content:
                start = content.find(marker) + len(marker)
                # 查找下一个章节标记
                next_markers = ["\n\n**", "\n\n###", "\n\n```", "\n\nSCORES:", "\n\nFEEDBACK:"]
                end = len(content)
                for nm in next_markers:
                    pos = content.find(nm, start)
                    if pos != -1 and pos < end:
                        end = pos
                
                return content[start:end].strip()
        
        return ""
    
    def _parse_scores(self, content: str) -> dict:
        """解析评分"""
        scores = {}
        for line in content.split("\n"):
            if "/" in line and ":" in line:
                parts = line.split(":")
                if len(parts) == 2:
                    try:
                        score_str = parts[1].strip().split("/")[0]
                        scores[parts[0].strip()] = int(score_str)
                    except (ValueError, IndexError):
                        continue
        return scores
    
    def quick_optimize(
        self,
        task_description: str,
        role: str = "有用的 AI 助手",
    ) -> tuple[str, str]:
        """
        快速生成提示词
        
        Args:
            task_description: 任务描述
            role: AI 角色设定
            
        Returns:
            (system_prompt, prompt_template) 元组
        """
        prompt = f"""请为以下任务生成简洁的系统提示词和提示词模板：

**任务描述**：{task_description}
**AI 角色**：{role}

要求：
1. 系统提示词简洁明了（50 字以内）
2. 提示词模板包含必要的变量引用

直接返回结果，格式：
SYSTEM_PROMPT: [内容]
PROMPT_TEMPLATE: [内容]"""

        response = self.llm_client.chat_completion(
            system_prompt="你是提示词专家，生成简洁有效的提示词。",
            user_prompt=prompt,
        )
        
        content = response.content
        system_prompt = self._extract_section(content, "SYSTEM_PROMPT")
        prompt_template = self._extract_section(content, "PROMPT_TEMPLATE")
        
        return system_prompt or "你是一个有用的 AI 助手。", prompt_template or "{{#sys.query#}}"
