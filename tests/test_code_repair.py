
from unittest.mock import Mock

import pytest

from agents.coder import CodingAgent
from schemas.task_schema import TaskPlan
from schemas.code_schema import GeneratedFile
from main import normalize_input


def make_plan():

    return TaskPlan(
        project_name="Student Manager",
        description="SQLite student manager",
        language="Python",
        complexity="intermediate",
        dependencies=[],
        steps=["Create CLI"],
        files=[
            {
                "path": "cli.py",
                "purpose": "Command line interface"
            }
        ],
        entry_point="cli.py",
        testing_strategy=["Test CLI"],
        expected_output="Student records"
    )


def test_unclosed_bracket_repair():

    llm = Mock()

    broken = 'menu = ["Add", "Delete"'
    fixed = 'menu = ["Add", "Delete"]'

    llm.generate_structured.side_effect = [
        GeneratedFile(
            path="cli.py",
            content=broken
        ),
        GeneratedFile(
            path="cli.py",
            content=fixed
        )
    ]

    plan = make_plan()

    agent = CodingAgent(llm)

    result = agent.generate_file(
        plan,
        plan.files[0],
        {}
    )

    assert result.content == fixed
    assert llm.generate_structured.call_count == 2

    repair_prompt = (
        llm.generate_structured.call_args_list[1]
        .kwargs["prompt"]
    )

    assert broken in repair_prompt
    assert "REPAIR MODE" in repair_prompt


def test_wrong_path_repair():

    llm = Mock()

    llm.generate_structured.side_effect = [
        GeneratedFile(
            path="wrong.py",
            content="pass"
        ),
        GeneratedFile(
            path="cli.py",
            content="pass"
        )
    ]

    plan = make_plan()

    result = CodingAgent(llm).generate_file(
        plan,
        plan.files[0],
        {}
    )

    assert result.path == "cli.py"


def test_permanent_syntax_failure():

    llm = Mock()

    llm.generate_structured.return_value = (
        GeneratedFile(
            path="cli.py",
            content="items = ["
        )
    )

    plan = make_plan()

    with pytest.raises(RuntimeError):

        CodingAgent(llm).generate_file(
            plan,
            plan.files[0],
            {}
        )


@pytest.mark.parametrize(
    "value",
    [
        "yes",
        "YES",
        " yes ",
        "Yes",
        "yes\u200b",
        "ｙｅｓ"
    ]
)
def test_confirmation_normalization(value):

    assert normalize_input(value) == "yes"
