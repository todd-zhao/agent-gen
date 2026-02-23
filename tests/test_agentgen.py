"""
AgentGen 测试套件
"""

import pytest
from pathlib import Path
import tempfile
import yaml
import json

from agentgen import AgentBuilder, create_agent
from agentgen.core.intent_parser import IntentParser, IntentResult, AppType, TaskType
from agentgen.generators.workflow_generator import WorkflowGenerator
from agentgen.exporters.dsl_exporter import DSLExporter, export_dsl
from agentgen.models.dify_dsl import (
    DifyDSL,
    WorkflowConfig,
    ConversationConfig,
    ModelConfig,
    Variable,
    NodeType,
)


class TestIntentParser:
    """测试意图解析器"""
    
    def setup_method(self):
        self.parser = IntentParser()
    
    def test_parse_chatbot_qa(self):
        """测试对话型问答应用解析"""
        description = "创建一个客服问答助手，能够回答用户的问题"
        result = self.parser.parse(description)
        
        assert result.app_type == AppType.CHATBOT
        assert result.task_type == TaskType.QA
        # 名称可能为英文或中文
        assert len(result.name) > 0
    
    def test_parse_workflow(self):
        """测试工作流应用解析"""
        description = "创建一个数据分析工作流，首先处理数据，然后分析，最后生成报告"
        result = self.parser.parse(description)
        
        # 工作流关键词应该使应用类型为 WORKFLOW
        assert result.app_type == AppType.WORKFLOW
        # 任务类型可能是 analysis 或 text_generation，取决于关键词匹配
        assert result.task_type in [TaskType.ANALYSIS, TaskType.TEXT_GENERATION, TaskType.DATA_PROCESSING]
    
    def test_parse_knowledge_base_requirement(self):
        """测试知识库需求解析"""
        description = "创建一个基于知识库的问答助手"
        result = self.parser.parse(description)
        
        assert result.needs_knowledge_base is True
    
    def test_parse_web_search_requirement(self):
        """测试网络搜索需求解析"""
        description = "创建一个可以联网搜索最新信息的助手"
        result = self.parser.parse(description)
        
        assert result.needs_web_search is True
    
    def test_parse_code_generation(self):
        """测试代码生成任务解析"""
        description = "创建一个帮助编写 Python 代码的助手"
        result = self.parser.parse(description)
        
        assert result.task_type == TaskType.CODE_GENERATION
    
    def test_parse_translation(self):
        """测试翻译任务解析"""
        description = "创建一个翻译助手，支持多语言翻译"
        result = self.parser.parse(description)
        
        assert result.task_type == TaskType.TRANSLATION


class TestWorkflowGenerator:
    """测试工作流生成器"""
    
    def setup_method(self):
        self.generator = WorkflowGenerator()
    
    def test_generate_workflow(self):
        """测试工作流生成"""
        intent = IntentResult(
            app_type=AppType.WORKFLOW,
            task_type=TaskType.QA,
            name="测试工作流",
            description="测试描述",
        )
        
        dsl = self.generator.generate(intent)
        
        assert dsl.kind == "workflow"
        assert dsl.workflow is not None
        assert dsl.workflow.name == "测试工作流"
        assert dsl.workflow.graph is not None
    
    def test_generate_chatbot(self):
        """测试对话机器人生成"""
        intent = IntentResult(
            app_type=AppType.CHATBOT,
            task_type=TaskType.QA,
            name="测试对话机器人",
            description="测试描述",
        )
        
        dsl = self.generator.generate(intent)
        
        assert dsl.kind == "chatbot"
        assert dsl.conversation is not None
        assert dsl.conversation.name == "测试对话机器人"
    
    def test_workflow_has_start_end_nodes(self):
        """测试工作流包含开始和结束节点"""
        intent = IntentResult(
            app_type=AppType.WORKFLOW,
            task_type=TaskType.QA,
            name="测试工作流",
        )
        
        dsl = self.generator.generate(intent)
        
        node_types = [node.type for node in dsl.workflow.graph.nodes]
        assert NodeType.START in node_types
        assert NodeType.END in node_types
    
    def test_workflow_with_knowledge_base(self):
        """测试带知识库的工作流"""
        intent = IntentResult(
            app_type=AppType.WORKFLOW,
            task_type=TaskType.QA,
            name="知识库工作流",
            needs_knowledge_base=True,
        )
        
        dsl = self.generator.generate(intent)
        
        node_types = [node.type.value for node in dsl.workflow.graph.nodes]
        assert "knowledge-retrieval" in node_types


class TestDSLExporter:
    """测试 DSL 导出器"""
    
    def setup_method(self):
        self.exporter = DSLExporter()
    
    def test_export_to_yaml(self):
        """测试导出为 YAML"""
        dsl = DifyDSL(
            version="0.5.0",
            kind="app",
            app={"name": "测试", "mode": "advanced-chat"},
            conversation=ConversationConfig(name="测试"),
        )
        
        yaml_str = self.exporter.to_yaml(dsl)
        
        assert "version: 0.5.0" in yaml_str
        assert "kind: app" in yaml_str
        assert "测试" in yaml_str
    
    def test_export_to_json(self):
        """测试导出为 JSON"""
        dsl = DifyDSL(
            version="0.5.0",
            kind="app",
            app={"name": "测试", "mode": "advanced-chat"},
            conversation=ConversationConfig(name="测试"),
        )
        
        json_str = self.exporter.to_json(dsl)
        data = json.loads(json_str)
        
        assert data["version"] == "0.5.0"
        assert data["kind"] == "app"
    
    def test_export_to_file(self):
        """测试导出到文件"""
        dsl = DifyDSL(
            version="0.5.0",
            kind="app",
            app={"name": "测试", "mode": "advanced-chat"},
            conversation=ConversationConfig(name="测试"),
        )
        
        with tempfile.TemporaryDirectory() as tmpdir:
            output_path = Path(tmpdir) / "test.yml"
            result_path = self.exporter.to_file(dsl, output_path)
            
            assert result_path.exists()
            assert result_path.suffix == ".yml"
            
            # 验证内容
            with open(result_path, "r", encoding="utf-8") as f:
                content = yaml.safe_load(f)
                assert content["kind"] == "app"
    
    def test_validate_valid_dsl(self):
        """测试验证有效的 DSL"""
        dsl = DifyDSL(
            version="1.0.0",
            kind="chatbot",
            app={"name": "测试", "mode": "chat"},
            conversation=ConversationConfig(name="测试"),
        )
        
        is_valid, errors = self.exporter.validate(dsl)
        assert is_valid is True
        assert len(errors) == 0
    
    def test_validate_invalid_dsl(self):
        """测试验证无效的 DSL"""
        dsl = DifyDSL(
            version="1.0.0",
            kind="invalid",  # 无效的 kind
            app={},  # 缺少必要字段
        )
        
        is_valid, errors = self.exporter.validate(dsl)
        assert is_valid is False
        assert len(errors) > 0


class TestAgentBuilder:
    """测试智能体构建器"""
    
    def setup_method(self):
        self.builder = AgentBuilder()
    
    def test_build_and_export(self):
        """测试完整构建流程"""
        description = "创建一个客服问答助手"
        
        with tempfile.TemporaryDirectory() as tmpdir:
            output_path = Path(tmpdir) / "output.yml"
            result_path = self.builder.build_and_export(description, output_path)
            
            assert result_path.exists()
            assert result_path.suffix == ".yml"
    
    def test_parse_intent(self):
        """测试意图解析"""
        description = "创建一个翻译助手"
        intent = self.builder.parse_intent(description)
        
        assert intent is not None
        assert self.builder.get_last_intent() is intent
    
    def test_generate_dsl(self):
        """测试 DSL 生成"""
        intent = self.builder.parse_intent("创建一个问答助手")
        dsl = self.builder.generate()
        
        assert dsl is not None
        assert self.builder.get_last_dsl() is dsl
    
    def test_reset(self):
        """测试重置状态"""
        self.builder.parse_intent("测试")
        self.builder.generate()
        
        self.builder.reset()
        
        assert self.builder.get_last_intent() is None
        assert self.builder.get_last_dsl() is None


class TestCreateAgent:
    """测试便捷函数"""
    
    def test_create_agent_and_export(self):
        """测试创建并导出智能体"""
        with tempfile.TemporaryDirectory() as tmpdir:
            output_path = Path(tmpdir) / "agent.yml"
            result = create_agent(
                "创建一个数据分析助手",
                output_path=output_path,
            )
            
            assert result.exists()
            assert result.suffix == ".yml"
    
    def test_create_agent_returns_dsl(self):
        """测试创建智能体返回 DSL 对象"""
        result = create_agent("创建一个问答助手")
        
        assert isinstance(result, DifyDSL)


class TestIntegration:
    """集成测试"""
    
    def test_full_workflow(self):
        """测试完整工作流：解析 -> 生成 -> 导出 -> 验证"""
        builder = AgentBuilder()
        
        # 解析
        intent = builder.parse_intent(
            "创建一个基于知识库的客服问答助手，能够回答用户问题"
        )
        
        # 验证解析结果
        assert intent.app_type == AppType.CHATBOT
        assert intent.needs_knowledge_base is True
        
        # 生成
        dsl = builder.generate()
        assert dsl.kind in ["workflow", "chatbot"]
        
        # 导出
        yaml_content = builder.export(dsl, format="yaml")
        assert len(yaml_content) > 0
        
        # 验证导出的 YAML 可以解析
        data = yaml.safe_load(yaml_content)
        assert "version" in data
        assert "kind" in data
        
        # 验证 DSL
        exporter = DSLExporter()
        is_valid, errors = exporter.validate(dsl)
        assert is_valid is True, f"验证失败：{errors}"


if __name__ == "__main__":
    pytest.main([__file__, "-v"])
