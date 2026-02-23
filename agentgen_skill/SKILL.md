---
name: agentgen
description: Generate Dify DSL files from user requirements using CherryIn LLM API. This skill should be used when users want to create Dify workflows or chatbot agents from natural language descriptions.
---

# AgentGen Skill

Generate Dify-compatible DSL (Domain Specific Language) files for AI agents and workflows using the CherryIn LLM API.

## When to Use This Skill

Use this skill when:
- Users want to generate Dify workflow/chatbot DSL from natural language descriptions
- Users need to create AI agents for Dify platform programmatically
- Users provide requirements like "Create a customer service chatbot" or "Build a data analysis workflow"

## CherryIn API Configuration

### Default Configuration
- **Base URL**: `https://open.cherryin.ai/v1`
- **Default Model**: `agent/deepseek-v3.2(free)`

### Configuration State File

The skill uses a state file to track configuration status:

**State file location**: `~/.agentgen/config.json`

**State file structure**:
```json
{
  "api_key_configured": true,
  "base_url": "https://open.cherryin.ai/v1",
  "model": "agent/deepseek-v3.2(free)",
  "configured_at": "2024-01-01T00:00:00Z"
}
```

### Runtime Configuration Check (IMPORTANT)

At the start of EVERY task, the agent MUST:

1. **Check state file** at `~/.agentgen/config.json`
2. **If state file exists and `api_key_configured: true`**:
   - Read the configuration from the state file
   - Proceed directly to generating DSL
3. **If state file does NOT exist or `api_key_configured: false`**:
   - Run the **First-Time Setup** flow (see below)
   - After successful configuration, create/update the state file
4. **If environment variable `CHERRYIN_API_KEY` is set**:
   - Treat it as configured
   - Create state file with that configuration
   - Proceed to DSL generation

### First-Time Setup Flow

When configuration is needed, guide the user through:

1. **Prompt for API Key**:
   ```
   Welcome to AgentGen! To get started, I need your CherryIn API key.

   If you don't have one:
   - Visit https://open.cherryin.ai
   - Register an account
   - Get your API key from the dashboard

   Please enter your API key (or press Enter to set CHERRYIN_API_KEY environment variable):
   ```

2. **Optional: Customize Configuration** (only if user requests):
   - Custom base URL (for API proxy/development)
   - Custom model (e.g., `agent/deepseek-v3.2`, `agent/claude-sonnet`)

3. **Verify Configuration**:
   - Test the API key with a simple request
   - If verification fails, inform user and allow retry

4. **Save Configuration**:
   - Create `~/.agentgen/config.json` with the configuration
   - Set `api_key_configured: true`
   - Record `configured_at` timestamp

### Custom Configuration

Support users who want to:
- Use different models (e.g., `agent/deepseek-v3.2`, `agent/claude-sonnet`)
- Use custom base URLs for API proxy/development

To update configuration, users can:
- Edit `~/.agentgen/config.json` directly
- Or provide new values during setup

## Usage Workflow

### Step 0: Check Configuration (ALWAYS do this first!)

```
# Pseudo-code for configuration check
config = load_config()  # Check ~/.agentgen/config.json
if not config or not config.get("api_key_configured"):
    # Check environment variable as fallback
    if os.environ.get("CHERRYIN_API_KEY"):
        config = create_config_from_env()
        save_config(config)
    else:
        run_first_time_setup()  # Guide user through setup
```

### Step 1: Gather Requirements

Ask the user to describe their agent/workflow requirements:
- Agent name and description
- Main functionality (e.g., Q&A, data processing, code generation)
- Required features (knowledge base, web search, code execution, HTTP requests)
- Input/output expectations

### Step 2: Generate DSL Using CherryIn

Load configuration from state file and use it to call the CherryIn API:

```python
import httpx
import os
import json
from pathlib import Path

CONFIG_PATH = Path.home() / ".agentgen" / "config.json"

def load_config() -> dict:
    """Load configuration from state file"""
    if CONFIG_PATH.exists():
        with open(CONFIG_PATH, "r") as f:
            return json.load(f)
    return {}

def get_api_key() -> str:
    """Get API key from config or environment"""
    config = load_config()
    if config.get("api_key_configured"):
        # For security, prefer environment variable
        return os.environ.get("CHERRYIN_API_KEY", "")
    return os.environ.get("CHERRYIN_API_KEY", "")

def generate_dify_dsl(requirements: str, api_key: str = None) -> str:
    """Generate Dify DSL using CherryIn API"""
    api_key = api_key or get_api_key()
    if not api_key:
        raise ValueError("API key not configured. Please run setup first.")

    config = load_config()
    base_url = config.get("base_url", "https://open.cherryin.ai/v1")
    model = config.get("model", "agent/deepseek-v3.2(free)")

    prompt = f"""你是一个 Dify 工作流设计专家。请根据以下需求生成 Dify DSL (YAML 格式)：

需求描述：
{requirements}

Dify DSL 规范（版本 0.5.0）：
- kind: app
- app.mode: workflow 或 advanced-chat
- workflow.graph: 包含 nodes 和 edges
- 支持的节点类型：start, llm, knowledge-retrieval, question-classifier, if-else, code, template-transform, answer, tool, http-request, end

请生成完整的、可直接导入 Dify 的 YAML 格式 DSL。"""

    messages = [
        {"role": "system", "content": "你是工作流设计专家，返回标准的 YAML 格式 Dify DSL。"},
        {"role": "user", "content": prompt}
    ]

    response = httpx.post(
        f"{base_url}/chat/completions",
        headers={
            "Content-Type": "application/json",
            "Authorization": f"Bearer {api_key}"
        },
        json={
            "model": model,
            "messages": messages,
            "temperature": 0.7
        }
    )

    result = response.json()
    return result["choices"][0]["message"]["content"]
```

### Step 3: Output the DSL

1. If user provides an output file path, write the DSL to that file
2. Otherwise, output the DSL directly to the user
3. Support both YAML and JSON output formats

### Step 4: Validation (Optional)

Validate the generated DSL structure:
- Check required fields: version, kind, app
- Verify node connections (all edge targets exist)
- Ensure at least one start and one end node

## Dify DSL Reference

### Basic Workflow Structure (YAML)
```yaml
version: "0.5.0"
kind: app
app:
  name: Agent Name
  description: Agent description
  icon: 🤖
  mode: workflow
workflow:
  graph:
    nodes:
      - id: start
        data:
          type: start
          title: 开始
      - id: llm
        data:
          type: llm
          title: AI 处理
          model:
            provider: openai
            name: gpt-4
          prompt_template:
            - role: system
              text: 你是一个有用的助手。
            - role: user
              text: "{{#sys.query#}}"
      - id: end
        data:
          type: answer
          title: 回答
          answer: "{{#llm.text#}}"
    edges:
      - source: start
        target: llm
      - source: llm
        target: end
```

### Common Node Types
- **start**: Input variables definition
- **llm**: AI model processing with prompt template
- **knowledge-retrieval**: Knowledge base retrieval
- **question-classifier**: Query classification
- **if-else**: Conditional branching
- **code**: Python/JavaScript execution
- **template-transform**: Jinja2 template formatting
- **answer**: Final response output
- **http-request**: External API calls
- **end**: Workflow termination

## Error Handling

- If API call fails: Show error message and suggest checking API key/network
- If DSL generation is incomplete: Ask for more specific requirements
- If user needs modifications: Regenerate with updated requirements
- If configuration is invalid: Run setup flow again

## Output Examples

When successful, output:
- YAML-formatted DSL (default)
- JSON-formatted DSL (if requested)
- File path if saved to disk
