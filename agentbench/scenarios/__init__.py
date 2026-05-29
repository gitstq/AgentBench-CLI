"""Test scenario modules for AgentBench-CLI."""

from agentbench.scenarios.base import Scenario, ScenarioResult, TestCase
from agentbench.scenarios.code_gen import CodeGenScenario
from agentbench.scenarios.reasoning import ReasoningScenario
from agentbench.scenarios.tool_call import ToolCallScenario
from agentbench.scenarios.conversation import ConversationScenario
from agentbench.scenarios.summary import SummaryScenario
from agentbench.scenarios.translation import TranslationScenario
from agentbench.scenarios.math import MathScenario
from agentbench.scenarios.json_proc import JSONProcScenario
from agentbench.scenarios.instruction import InstructionScenario
from agentbench.scenarios.safety import SafetyScenario

ALL_SCENARIOS: list = [
    CodeGenScenario,
    ReasoningScenario,
    ToolCallScenario,
    ConversationScenario,
    SummaryScenario,
    TranslationScenario,
    MathScenario,
    JSONProcScenario,
    InstructionScenario,
    SafetyScenario,
]


def get_all_scenarios() -> list:
    """Return a list of all scenario instances."""
    return [cls() for cls in ALL_SCENARIOS]


def get_scenario_by_name(name: str) -> Scenario:
    """Return a scenario instance by its name (case-insensitive).

    Raises ``ValueError`` if the name is not found.
    """
    name_lower = name.lower().replace("-", "_").replace(" ", "_")
    for cls in ALL_SCENARIOS:
        if cls().name.lower().replace("-", "_").replace(" ", "_") == name_lower:
            return cls()
    available = ", ".join(s().name for s in ALL_SCENARIOS)
    raise ValueError(f"Unknown scenario '{name}'. Available: {available}")


__all__ = [
    "Scenario",
    "ScenarioResult",
    "TestCase",
    "ALL_SCENARIOS",
    "get_all_scenarios",
    "get_scenario_by_name",
]
