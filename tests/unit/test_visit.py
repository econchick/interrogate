# Copyright 2020-2024 Lynn Root
"""Unit tests for interrogate/visit.py module"""

import ast
import textwrap

import pytest

from interrogate import config, visit


@pytest.mark.parametrize(
    "source,expected_nested",
    (
        (
            """
            def outer():
                def inner():
                    pass
            """,
            {"outer": False, "inner": True},
        ),
        (
            """
            def outer():
                async def inner():
                    pass
            """,
            {"outer": False, "inner": True},
        ),
        (
            """
            async def outer():
                def inner():
                    pass
            """,
            {"outer": False, "inner": True},
        ),
        (
            """
            async def outer():
                async def inner():
                    pass
            """,
            {"outer": False, "inner": True},
        ),
        (
            """
            class MyClass:
                async def method(self):
                    def inner():
                        pass
            """,
            {"MyClass": False, "method": False, "inner": True},
        ),
        (
            """
            class MyClass:
                async def method(self):
                    async def inner():
                        pass
            """,
            {"MyClass": False, "method": False, "inner": True},
        ),
    ),
)
def test_nested_functions_and_coroutines(source, expected_nested):
    """Detect nested functions and coroutines across sync and async defs."""
    tree = ast.parse(textwrap.dedent(source))
    visitor = visit.CoverageVisitor(
        filename="sample.py", config=config.InterrogateConfig()
    )
    visitor.visit(tree)

    actual = {
        node.name: node.is_nested_func
        for node in visitor.nodes
        if node.node_type != "Module"
    }
    assert expected_nested == actual
