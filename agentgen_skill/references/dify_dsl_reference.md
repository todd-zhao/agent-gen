# Dify DSL Reference Guide

This document provides detailed reference for Dify DSL (Domain Specific Language) format version 0.5.0.

## Overview

Dify DSL is a YAML/JSON format used to define AI applications (workflows and chatbots) in the Dify platform.

## Basic Structure

```yaml
version: "0.5.0"
kind: app
app:
  name: Application Name
  description: Application description
  icon: 🤖
  icon_background: "#2563EB"
  mode: workflow  # or advanced-chat
workflow:
  graph:
    nodes: []
    edges: []
```

## Application Modes

| Mode | Description |
|------|-------------|
| `workflow` | Workflow-based application with visual node editor |
| `advanced-chat` | Chat-based application with complex conversation flow |

## Node Types

### 1. Start Node (`start`)

The entry point of a workflow.

```yaml
- id: start
  data:
    type: start
    title: 开始
    variables:
      - variable: sys.query
        label: 用户输入
        type: string
        required: true
```

### 2. LLM Node (`llm`)

AI model processing node.

```yaml
- id: llm
  data:
    type: llm
    title: AI 处理
    model:
      provider: openai
      name: gpt-4
      mode: chat
      temperature: 0.7
      top_p: 1.0
      max_tokens: 2048
    prompt_template:
      - role: system
        text: 你是一个有用的AI助手。
      - role: user
        text: "{{#sys.query#}}"
    context:
      enabled: false
    vision:
      enabled: false
```

### 3. Knowledge Retrieval Node (`knowledge-retrieval`)

Retrieve information from knowledge bases.

```yaml
- id: retrieval
  data:
    type: knowledge-retrieval
    title: 知识库检索
    query_variable: sys.query
    knowledge_base_ids:
      - kb_xxx
    retrieval_mode: hybrid
    top_k: 3
    score_threshold: 0.5
```

### 4. Question Classifier Node (`question-classifier`)

Classify user queries.

```yaml
- id: classifier
  data:
    type: question-classifier
    title: 问题分类
    query_variable: sys.query
    classes:
      - name: 技术问题
        prompt: 这是一个技术相关的问题
      - name: 销售咨询
        prompt: 这是一个销售相关的问题
    model:
      provider: openai
      name: gpt-4
```

### 5. If-Else Node (`if-else`)

Conditional branching.

```yaml
- id: conditional
  data:
    type: if-else
    title: 条件判断
    conditions:
      - comparison_operator: contains
        value: 帮助
        variable: sys.query
    logical_operator: and
```

### 6. Code Node (`code`)

Execute custom code.

```yaml
- id: code
  data:
    type: code
    title: 数据处理
    language: python3
    code: |
      result = {
          "processed": input_text.upper()
      }
    inputs:
      - variable: input_text
        type: string
    outputs:
      - variable: result
        type: object
```

### 7. Template Transform Node (`template-transform`)

Format output using Jinja2 templates.

```yaml
- id: template
  data:
    type: template-transform
    title: 模板转换
    template: |
      您好！{{ name }}。
      您的订单 {{ order_id }} 已经 {{ status }}。
    variables:
      - name
      - order_id
      - status
```

### 8. Answer Node (`answer`)

Output the final response.

```yaml
- id: answer
  data:
    type: answer
    title: 回答
    answer: "{{#llm.text#}}"
```

### 9. HTTP Request Node (`http-request`)

Call external APIs.

```yaml
- id: http
  data:
    type: http-request
    title: 调用API
    method: GET
    url: https://api.example.com/data
    headers:
      Authorization: Bearer {{api_key}}
    params:
      key: value
    timeout: 30
```

### 10. End Node (`end`)

Terminate the workflow.

```yaml
- id: end
  data:
    type: end
    title: 结束
    outputs:
      - variable: result
        label: 结果
        type: string
```

## Edges

Connect nodes to define the flow.

```yaml
edges:
  - source: start
    target: llm
  - source: llm
    target: answer
```

For conditional branches:

```yaml
edges:
  - source: conditional
    target: branch_a
    source_handle: "true"
  - source: conditional
    target: branch_b
    source_handle: "false"
```

## Model Providers

Dify supports various model providers:

| Provider | Model Name Example |
|----------|-------------------|
| openai | gpt-4, gpt-3.5-turbo |
| anthropic | claude-3-opus, claude-3-sonnet |
| azure-openai | gpt-4, gpt-35-turbo |
| aliyun | qwen-turbo, qwen-plus, qwen-max |
| deepseek | deepseek-chat, deepseek-coder |
| zhipu | glm-4, glm-3-turbo |

## Variable Syntax

Reference variables in templates:

| Syntax | Description |
|--------|-------------|
| `{{#node_id.field#}}` | Reference node output |
| `{{#sys.query#}}` | User input |
| `{{#sys.files#}}` | User uploaded files |

## Example: Complete Workflow

```yaml
version: "0.5.0"
kind: app
app:
  name: 智能客服
  description: 基于知识库的智能客服机器人
  icon: 💁
  mode: workflow
workflow:
  graph:
    nodes:
      - id: start
        data:
          type: start
          title: 开始
          variables:
            - variable: sys.query
              label: 用户问题
              type: string
              required: true

      - id: retrieval
        data:
          type: knowledge-retrieval
          title: 知识库检索
          query_variable: sys.query
          knowledge_base_ids:
            - kb_abc123
          retrieval_mode: hybrid
          top_k: 3

      - id: llm
        data:
          type: llm
          title: 生成回答
          model:
            provider: openai
            name: gpt-3.5-turbo
            mode: chat
            temperature: 0.7
          prompt_template:
            - role: system
              text: |
                你是一个专业的客服助手。请根据知识库中的信息回答用户的问题。
                如果知识库中没有相关信息，请如实告知用户。
            - role: user
              text: |
                用户问题：{{#sys.query#}}

                知识库信息：
                {{#retrieval.text#}}

                请根据以上信息回答用户问题。
          context:
            enabled: false

      - id: answer
        data:
          type: answer
          title: 最终回答
          answer: "{{#llm.text#}}"

    edges:
      - source: start
        target: retrieval
      - source: retrieval
        target: llm
      - source: llm
        target: answer
```

## Import to Dify

1. Generate the DSL file (YAML or JSON)
2. Open Dify dashboard
3. Go to "Studio" -> "Import DSL"
4. Upload the DSL file
5. The workflow/chatbot will be created automatically
