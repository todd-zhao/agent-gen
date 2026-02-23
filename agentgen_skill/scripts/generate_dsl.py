"""
Dify DSL Generator using CherryIn API

This script generates Dify-compatible DSL files from user requirements
using the CherryIn LLM API.
"""

import sys

# Fix Windows console encoding
if sys.platform == 'win32':
    try:
        sys.stdout.reconfigure(encoding='utf-8')
        sys.stderr.reconfigure(encoding='utf-8')
    except Exception:
        pass

import httpx
import json
import os
import sys
from pathlib import Path
from datetime import datetime
from typing import Optional


# Default CherryIn configuration
DEFAULT_BASE_URL = "https://open.cherryin.ai/v1"
DEFAULT_MODEL = "agent/deepseek-v3.2(free)"

# Configuration file path
CONFIG_DIR = Path.home() / ".agentgen"
CONFIG_FILE = CONFIG_DIR / "config.json"


# ============== Configuration Management ==============

def load_config() -> dict:
    """Load configuration from state file"""
    if CONFIG_FILE.exists():
        try:
            with open(CONFIG_FILE, "r", encoding="utf-8") as f:
                return json.load(f)
        except (json.JSONDecodeError, IOError):
            return {}
    return {}


def save_config(config: dict) -> None:
    """Save configuration to state file"""
    CONFIG_DIR.mkdir(parents=True, exist_ok=True)
    with open(CONFIG_FILE, "w", encoding="utf-8") as f:
        json.dump(config, f, ensure_ascii=False, indent=2)


def is_configured() -> bool:
    """Check if API key is configured"""
    config = load_config()
    return config.get("api_key_configured", False) is True


def get_api_key() -> Optional[str]:
    """Get API key from environment variable"""
    return os.environ.get("CHERRYIN_API_KEY")


def setup_config(
    api_key: Optional[str] = None,
    base_url: str = DEFAULT_BASE_URL,
    model: str = DEFAULT_MODEL,
) -> dict:
    """
    Setup and save configuration.

    Args:
        api_key: CherryIn API key
        base_url: API base URL
        model: Model name

    Returns:
        Configuration dict
    """
    api_key = api_key or get_api_key()

    if not api_key:
        raise ValueError(
            "API key is required. Provide it as argument or set CHERRYIN_API_KEY environment variable."
        )

    # Verify API key works
    print("Verifying API key...")
    try:
        response = httpx.post(
            f"{base_url}/chat/completions",
            headers={
                "Content-Type": "application/json",
                "Authorization": f"Bearer {api_key}"
            },
            json={
                "model": model,
                "messages": [
                    {"role": "system", "content": "You are a helpful assistant."},
                    {"role": "user", "content": "Hi"}
                ],
                "max_tokens": 10
            },
            timeout=30
        )
        if response.status_code != 200:
            raise RuntimeError(f"API verification failed: {response.text}")
        print("API key verified successfully!")
    except Exception as e:
        raise RuntimeError(f"Failed to verify API key: {e}")

    # Save configuration
    config = {
        "api_key_configured": True,
        "base_url": base_url,
        "model": model,
        "configured_at": datetime.now().isoformat()
    }
    save_config(config)

    return config


def check_and_setup_config(
    api_key: Optional[str] = None,
    base_url: str = DEFAULT_BASE_URL,
    model: str = DEFAULT_MODEL,
) -> dict:
    """
    Check configuration and setup if needed.

    This is the main entry point for configuration management.

    Args:
        api_key: CherryIn API key (optional, will check env var)
        base_url: API base URL
        model: Model name

    Returns:
        Configuration dict

    Raises:
        ValueError: If no API key available and interactive not possible
    """
    # Check if already configured
    if is_configured():
        config = load_config()
        # If user provides new values, update config
        if api_key or base_url != DEFAULT_BASE_URL or model != DEFAULT_MODEL:
            return setup_config(api_key, base_url, model)
        return config

    # Try to get from environment variable
    env_api_key = get_api_key()
    if env_api_key:
        return setup_config(env_api_key, base_url, model)

    # Try provided api_key
    if api_key:
        return setup_config(api_key, base_url, model)

    # Not configured
    raise ValueError(
        "API key not configured. Please either:\n"
        "1. Set CHERRYIN_API_KEY environment variable\n"
        "2. Run: python generate_dsl.py --setup\n"
    )


def run_setup_interactive():
    """Run interactive setup"""
    print("=" * 50)
    print("AgentGen Setup")
    print("=" * 50)
    print()

    # Get API key
    api_key = get_api_key()
    if not api_key:
        print("Please enter your CherryIn API key:")
        print("(Get it from https://open.cherryin.ai)")
        api_key = input("> ").strip()

    if not api_key:
        print("Error: API key is required", file=sys.stderr)
        sys.exit(1)

    # Get optional parameters
    print("\nCustom configuration (press Enter to use defaults):")

    base_url_input = input(f"Base URL [{DEFAULT_BASE_URL}]: ").strip()
    base_url = base_url_input or DEFAULT_BASE_URL

    model_input = input(f"Model [{DEFAULT_MODEL}]: ").strip()
    model = model_input or DEFAULT_MODEL

    # Setup
    try:
        config = setup_config(api_key, base_url, model)
        print(f"\nConfiguration saved to: {CONFIG_FILE}")
        print(f"  Base URL: {config['base_url']}")
        print(f"  Model: {config['model']}")
        print(f"  Configured at: {config['configured_at']}")
    except Exception as e:
        print(f"Error: {e}", file=sys.stderr)
        sys.exit(1)


def print_config_status():
    """Print current configuration status"""
    config = load_config()

    print("=" * 50)
    print("AgentGen Configuration Status")
    print("=" * 50)

    if is_configured():
        print(f"Status: Configured")
        print(f"Base URL: {config.get('base_url', DEFAULT_BASE_URL)}")
        print(f"Model: {config.get('model', DEFAULT_MODEL)}")
        print(f"Configured at: {config.get('configured_at', 'Unknown')}")
    else:
        print("Status: Not configured")
        print()
        print("To configure, run:")
        print("  python generate_dsl.py --setup")
        print()
        print("Or set CHERRYIN_API_KEY environment variable")


# ============== DSL Generator ==============

class CherryInClient:
    """CherryIn API client for generating Dify DSL"""

    def __init__(self, config: Optional[dict] = None):
        """
        Initialize client with configuration.

        Args:
            config: Configuration dict (will load from file if not provided)
        """
        # Load config if not provided
        if config is None:
            config = check_and_setup_config()

        # Get API key from environment (for security)
        self.api_key = get_api_key()
        if not self.api_key:
            raise ValueError(
                "API key not found. Please set CHERRYIN_API_KEY environment variable "
                "or run setup first."
            )

        self.base_url = config.get("base_url", DEFAULT_BASE_URL)
        self.model = config.get("model", DEFAULT_MODEL)

    def generate_dify_dsl(self, requirements: str, output_format: str = "yaml") -> str:
        """
        Generate Dify DSL from requirements.

        Args:
            requirements: User's agent/workflow requirements
            output_format: Output format - "yaml" or "json"

        Returns:
            Generated DSL in specified format
        """
        prompt = self._build_prompt(requirements, output_format)

        messages = [
            {"role": "system", "content": "你是 Dify 工作流设计专家，返回标准格式的 DSL。"},
            {"role": "user", "content": prompt}
        ]

        response = httpx.post(
            f"{self.base_url}/chat/completions",
            headers={
                "Content-Type": "application/json",
                "Authorization": f"Bearer {self.api_key}"
            },
            json={
                "model": self.model,
                "messages": messages,
                "temperature": 0.7,
                "max_tokens": 4096
            },
            timeout=120
        )

        if response.status_code != 200:
            raise RuntimeError(f"API call failed: {response.text}")

        result = response.json()
        content = result["choices"][0]["message"]["content"]

        # Extract YAML/JSON from response
        return self._extract_dsl(content, output_format)

    def _build_prompt(self, requirements: str, output_format: str) -> str:
        """Build the prompt for DSL generation"""
        format_instructions = (
            "返回 YAML 格式" if output_format == "yaml" else "返回 JSON 格式"
        )

        return f"""你是一个 Dify 工作流设计专家。请根据以下需求生成 Dify DSL ({format_instructions})：

## 需求描述
{requirements}

## Dify DSL 规范（版本 0.5.0）

### 基本结构
```yaml
version: "0.5.0"
kind: app
app:
  name: 应用名称
  description: 应用描述
  icon: 🤖
  mode: workflow  # 或 advanced-chat
workflow:
  graph:
    nodes: []
    edges: []
```

### 支持的节点类型
- **start**: 开始节点，定义输入变量
- **llm**: LLM 处理节点，需要配置 model 和 prompt_template
- **knowledge-retrieval**: 知识库检索
- **question-classifier**: 问题分类
- **if-else**: 条件分支
- **code**: 代码执行（python3/javascript）
- **template-transform**: 模板转换（Jinja2）
- **answer**: 回答节点
- **http-request**: HTTP 请求
- **end**: 结束节点

### 节点配置示例

LLM 节点：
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
    prompt_template:
      - role: system
        text: 你是一个有用的助手。
      - role: user
        text: "{{{{#sys.query#}}}}"
```

请生成完整、有效的 Dify DSL，可以直接导入 Dify 平台使用。"""

    def _extract_dsl(self, content: str, output_format: str) -> str:
        """Extract DSL from response content"""
        # Handle markdown code blocks
        if f"```{output_format}" in content:
            start = content.find(f"```{output_format}") + len(f"```{output_format}")
            end = content.find("```", start)
            return content[start:end].strip()
        elif "```yaml" in content:
            start = content.find("```yaml") + 7
            end = content.find("```", start)
            return content[start:end].strip()
        elif "```json" in content:
            start = content.find("```json") + 7
            end = content.find("```", start)
            return content[start:end].strip()
        elif "```" in content:
            start = content.find("```") + 3
            end = content.find("```", start)
            return content[start:end].strip()

        # Return as-is if no code block
        return content.strip()

    def save_dsl(self, dsl_content: str, output_path: str) -> None:
        """Save DSL to file"""
        suffix = ".yml" if output_path.endswith((".yaml", ".yml")) else ".json"
        if not output_path.endswith(suffix):
            output_path += suffix

        with open(output_path, "w", encoding="utf-8") as f:
            f.write(dsl_content)

        print(f"DSL saved to: {output_path}")


# ============== CLI Entry Point ==============

def main():
    """CLI entry point"""
    import argparse

    parser = argparse.ArgumentParser(
        description="Generate Dify DSL using CherryIn API"
    )
    parser.add_argument(
        "requirements",
        nargs="?",
        help="Agent/workflow requirements description"
    )
    parser.add_argument(
        "--setup",
        action="store_true",
        help="Run interactive setup"
    )
    parser.add_argument(
        "--status",
        action="store_true",
        help="Show configuration status"
    )
    parser.add_argument(
        "--api-key", "-k",
        help="CherryIn API key (or use CHERRYIN_API_KEY env var)"
    )
    parser.add_argument(
        "--model", "-m",
        default=None,
        help=f"Model name (default: {DEFAULT_MODEL})"
    )
    parser.add_argument(
        "--base-url",
        default=None,
        help=f"API base URL (default: {DEFAULT_BASE_URL})"
    )
    parser.add_argument(
        "--output", "-o",
        help="Output file path"
    )
    parser.add_argument(
        "--format", "-f",
        choices=["yaml", "json"],
        default="yaml",
        help="Output format (default: yaml)"
    )

    args = parser.parse_args()

    # Handle setup/status commands
    if args.setup:
        run_setup_interactive()
        return

    if args.status:
        print_config_status()
        return

    # Check configuration
    try:
        config = check_and_setup_config(
            api_key=args.api_key,
            base_url=args.base_url or DEFAULT_BASE_URL,
            model=args.model or DEFAULT_MODEL,
        )
    except ValueError as e:
        print(f"Error: {e}", file=sys.stderr)
        print("\nRun 'python generate_dsl.py --setup' to configure", file=sys.stderr)
        sys.exit(1)

    # Get requirements from argument or stdin
    requirements = args.requirements
    if not requirements:
        print("Enter your agent/workflow requirements:")
        requirements = sys.stdin.read().strip()

    if not requirements:
        print("Error: Requirements cannot be empty", file=sys.stderr)
        sys.exit(1)

    # Create client and generate DSL
    try:
        client = CherryInClient(config)
        dsl = client.generate_dify_dsl(requirements, args.format)

        if args.output:
            client.save_dsl(dsl, args.output)
        else:
            print(dsl)

    except Exception as e:
        print(f"Error: {e}", file=sys.stderr)
        sys.exit(1)


if __name__ == "__main__":
    main()
