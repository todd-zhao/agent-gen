"""
DSL 导出器

将生成的配置导出为 Dify 兼容的 DSL 文件
"""

from __future__ import annotations

import json
from pathlib import Path
from typing import Optional, Union

import yaml

from agentgen.models.dify_dsl import DifyDSL


class DSLExporter:
    """
    DSL 导出器
    
    支持将 DifyDSL 对象导出为 YAML 或 JSON 格式
    """
    
    def __init__(self, indent: int = 2, ensure_ascii: bool = False):
        """
        初始化导出器
        
        Args:
            indent: YAML/JSON 缩进空格数
            ensure_ascii: JSON 输出是否转义非 ASCII 字符
        """
        self.indent = indent
        self.ensure_ascii = ensure_ascii
    
    def to_yaml(self, dsl: DifyDSL) -> str:
        """
        导出为 YAML 格式字符串
        
        Args:
            dsl: DifyDSL 对象
            
        Returns:
            YAML 格式字符串
        """
        data = self._prepare_data(dsl)
        return yaml.dump(
            data,
            default_flow_style=False,
            allow_unicode=True,
            sort_keys=False,
            indent=self.indent,
            Dumper=yaml.SafeDumper,
        )
    
    def to_json(self, dsl: DifyDSL, pretty: bool = True) -> str:
        """
        导出为 JSON 格式字符串
        
        Args:
            dsl: DifyDSL 对象
            pretty: 是否格式化输出
            
        Returns:
            JSON 格式字符串
        """
        data = self._prepare_data(dsl)
        if pretty:
            return json.dumps(
                data,
                indent=self.indent,
                ensure_ascii=self.ensure_ascii,
            )
        return json.dumps(data, ensure_ascii=self.ensure_ascii)
    
    def to_file(
        self,
        dsl: DifyDSL,
        path: Union[str, Path],
        format: Optional[str] = None,
    ) -> Path:
        """
        导出到文件
        
        Args:
            dsl: DifyDSL 对象
            path: 输出文件路径
            format: 输出格式（yaml/json），默认根据文件扩展名自动判断
            
        Returns:
            输出文件路径
            
        Raises:
            ValueError: 无法确定输出格式时抛出
        """
        path = Path(path)
        
        # 自动检测格式
        if format is None:
            suffix = path.suffix.lower()
            if suffix in [".yaml", ".yml"]:
                format = "yaml"
            elif suffix == ".json":
                format = "json"
            else:
                format = "yaml"  # 默认使用 YAML
        
        format = format.lower()
        
        # 确保目录存在
        path.parent.mkdir(parents=True, exist_ok=True)
        
        # 导出内容
        if format == "yaml":
            content = self.to_yaml(dsl)
            # 确保使用 .yml 扩展名
            if path.suffix.lower() == ".json":
                path = path.with_suffix(".yml")
        elif format == "json":
            content = self.to_json(dsl)
            # 确保使用 .json 扩展名
            if path.suffix.lower() in [".yaml", ".yml"]:
                path = path.with_suffix(".json")
        else:
            raise ValueError(f"不支持的输出格式：{format}")
        
        # 写入文件
        with open(path, "w", encoding="utf-8") as f:
            f.write(content)
        
        return path
    
    def _prepare_data(self, dsl: DifyDSL) -> dict:
        """
        准备导出数据
        
        Args:
            dsl: DifyDSL 对象
            
        Returns:
            字典格式数据
        """
        return dsl.to_dict()
    
    def validate(self, dsl: DifyDSL) -> tuple[bool, list[str]]:
        """
        验证 DSL 配置的有效性
        
        Args:
            dsl: DifyDSL 对象
            
        Returns:
            (是否有效，错误信息列表)
        """
        errors = []
        
        # 检查版本
        if not dsl.version:
            errors.append("缺少 version 字段")
        
        # 检查 kind (支持 0.5.0 和旧版本)
        if not dsl.kind:
            errors.append("缺少 kind 字段")
        elif dsl.kind not in ["workflow", "chatbot", "app"]:
            errors.append(f"无效的 kind 值：{dsl.kind}，应为 workflow、chatbot 或 app")
        
        # 检查 app 配置
        if not dsl.app:
            errors.append("缺少 app 配置")
        else:
            if "name" not in dsl.app:
                errors.append("app 配置缺少 name 字段")
            if "mode" not in dsl.app:
                errors.append("app 配置缺少 mode 字段")
        
        # 根据 kind 检查相应配置
        if dsl.kind in ["workflow", "app"]:
            # 0.5.0 使用 workflow 或 app 类型
            if dsl.workflow and dsl.app.get("mode") == "workflow":
                errors.extend(self._validate_workflow(dsl.workflow))
            elif dsl.conversation and dsl.app.get("mode") == "advanced-chat":
                errors.extend(self._validate_conversation(dsl.conversation))
        elif dsl.kind == "chatbot":
            if not dsl.conversation:
                errors.append("chatbot 类型缺少 conversation 配置")
            else:
                errors.extend(self._validate_conversation(dsl.conversation))
        
        return len(errors) == 0, errors
    
    def _validate_workflow(self, workflow) -> list[str]:
        """验证工作流配置"""
        errors = []
        
        if not workflow.name:
            errors.append("工作流缺少 name 字段")
        
        if not workflow.graph:
            errors.append("工作流缺少 graph 配置")
        else:
            nodes = workflow.graph.nodes
            edges = workflow.graph.edges
            
            if not nodes:
                errors.append("工作流缺少节点")
            else:
                # 检查是否有开始和结束节点
                node_types = [node.type.value for node in nodes]
                if "start" not in node_types:
                    errors.append("工作流缺少 start 节点")
                if "end" not in node_types:
                    errors.append("工作流缺少 end 节点")
            
            if not edges and len(nodes) > 1:
                errors.append("多节点工作流缺少 edges 连接")
        
        return errors
    
    def _validate_conversation(self, conversation) -> list[str]:
        """验证对话流配置"""
        errors = []
        
        if not conversation.name:
            errors.append("对话流缺少 name 字段")
        
        if not conversation.model:
            errors.append("对话流缺少 model 配置")
        
        return errors


def export_dsl(
    dsl: DifyDSL,
    output_path: Union[str, Path],
    format: Optional[str] = None,
    validate: bool = True,
) -> Path:
    """
    便捷函数：导出 DSL 到文件
    
    Args:
        dsl: DifyDSL 对象
        output_path: 输出文件路径
        format: 输出格式（yaml/json）
        validate: 是否先验证 DSL
        
    Returns:
        输出文件路径
        
    Raises:
        ValueError: DSL 验证失败或格式不支持
    """
    exporter = DSLExporter()
    
    # 验证
    if validate:
        is_valid, errors = exporter.validate(dsl)
        if not is_valid:
            error_msg = "DSL 验证失败:\n" + "\n".join(f"  - {e}" for e in errors)
            raise ValueError(error_msg)
    
    return exporter.to_file(dsl, output_path, format)
