"""Code generation test scenario.

Tests the model's ability to generate correct, functional code in
response to programming tasks.
"""

from typing import List

from agentbench.scenarios.base import Scenario, TestCase


class CodeGenScenario(Scenario):
    """Evaluate code generation capabilities."""

    name: str = "code_generation"
    description: str = "Tests the model's ability to generate correct, functional code."
    difficulty: str = "medium"

    @property
    def test_cases(self) -> List[TestCase]:
        return [
            TestCase(
                prompt=(
                    "Write a Python function named `fibonacci` that takes an integer n "
                    "and returns a list containing the first n Fibonacci numbers. "
                    "The function should handle edge cases (n=0 returns empty list, n=1 returns [0])."
                ),
                expected_keywords=["def fibonacci", "return", "fibonacci"],
                expected_regex=r"def\s+fibonacci",
                metadata={"language": "python", "topic": "algorithms"},
            ),
            TestCase(
                prompt=(
                    "Write a JavaScript function named `reverseString` that takes a string "
                    "and returns the reversed string without using built-in reverse methods."
                ),
                expected_keywords=["function", "reverseString", "return"],
                expected_regex=r"function\s+reverseString",
                metadata={"language": "javascript", "topic": "string manipulation"},
            ),
            TestCase(
                prompt=(
                    "Write a Python class named `LinkedList` with methods: "
                    "append(value), prepend(value), delete(value), and to_list(). "
                    "The class should maintain a singly-linked list."
                ),
                expected_keywords=["class LinkedList", "append", "prepend", "delete"],
                expected_regex=r"class\s+LinkedList",
                metadata={"language": "python", "topic": "data structures"},
            ),
            TestCase(
                prompt=(
                    "Write a SQL query that finds the top 5 customers by total order amount "
                    "from an `orders` table with columns: order_id, customer_id, amount, order_date. "
                    "Only include orders from the last 30 days."
                ),
                expected_keywords=["SELECT", "FROM", "ORDER BY", "LIMIT", "orders"],
                expected_regex=r"SELECT.*FROM.*orders",
                metadata={"language": "sql", "topic": "database queries"},
            ),
        ]
