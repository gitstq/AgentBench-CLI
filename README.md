# AgentBench-CLI

Lightweight Terminal AI Agent Skill Testing & Benchmark Engine.

## Features

- Pure Python implementation, zero external dependencies
- Multi-LLM backend support (OpenAI, Claude, GLM)
- 10+ built-in test scenarios
- TUI interactive dashboard
- Multi-format report output (JSON/CSV/Markdown/HTML)
- Complete CLI interface

## Installation

```bash
pip install -e .
```

## Usage

```bash
# Run all tests
agentbench run --model gpt-4 --api-key YOUR_KEY --provider openai

# Run specific scenarios
agentbench run --model gpt-4 --api-key YOUR_KEY --scenarios code_generation,math

# List available scenarios
agentbench list

# Compare two reports
agentbench compare report1.json report2.json

# View report in dashboard
agentbench dashboard --report report.json
```

## License

MIT
