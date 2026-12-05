
import json

import pytest

from unittest.mock import Mock, patch
from pydantic import ValidationError

from schemas.task_schema import TaskPlan
from agents.planner import PlannerAgent
from core.llm_engine import LLMEngine


def sample_plan():

    return {
        "project_name": "Calculator",
        "description": "Simple calculator",
        "language": "Python",
        "complexity": "beginner",
        "dependencies": [],
        "steps": [
            "Implement arithmetic functions"
        ],
        "files": [
            {
                "path": "main.py",
                "purpose": "Main application"
            }
        ],
        "entry_point": "main.py",
        "testing_strategy": [
            "Test addition"
        ],
        "expected_output": "Calculation result"
    }


def test_valid_schema():

    plan = TaskPlan.model_validate(
        sample_plan()
    )

    assert plan.language == "Python"


def test_invalid_complexity():

    data = sample_plan()
    data["complexity"] = "unknown"

    with pytest.raises(ValidationError):

        TaskPlan.model_validate(data)


def test_missing_project_name():

    data = sample_plan()
    del data["project_name"]

    with pytest.raises(ValidationError):

        TaskPlan.model_validate(data)


def test_empty_steps():

    data = sample_plan()
    data["steps"] = []

    with pytest.raises(ValidationError):

        TaskPlan.model_validate(data)


def test_planner():

    mock_llm = Mock()

    mock_llm.generate_structured.return_value = (
        TaskPlan.model_validate(sample_plan())
    )

    planner = PlannerAgent(llm=mock_llm)

    result = planner.create_plan(
        "Create calculator"
    )

    assert result.project_name == "Calculator"

    mock_llm.generate_structured.assert_called_once()


def test_empty_task():

    planner = PlannerAgent(llm=Mock())

    with pytest.raises(ValueError):

        planner.create_plan("")


def test_invalid_response_retry():

    engine = LLMEngine()

    with patch.object(
        engine,
        "generate",
        side_effect=[
            "invalid JSON",
            json.dumps(sample_plan())
        ]
    ) as mocked_generate:

        result = engine.generate_structured(
            prompt="Create calculator",
            schema=TaskPlan
        )

        assert result.project_name == "Calculator"

        assert mocked_generate.call_count == 2


def test_history():

    engine = LLMEngine()

    with patch.object(
        engine,
        "generate",
        return_value=json.dumps(sample_plan())
    ):

        engine.generate_structured(
            prompt="Create calculator",
            schema=TaskPlan
        )

        assert len(engine.history) == 1

        engine.clear_history()

        assert len(engine.history) == 0
