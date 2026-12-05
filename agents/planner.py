
from core.llm_engine import LLMEngine
from core.logger import get_logger
from core.config import Config
from core.file_manager import validate_path

from schemas.task_schema import TaskPlan
from prompts.system_prompts import (
    PLANNER_SYSTEM_PROMPT
)

import re


class PlannerAgent:

    def __init__(self, llm=None):

        self.llm = llm or LLMEngine()
        self.logger = get_logger("PlannerAgent")

    def validate_project_plan(self, plan):

        paths = [
            validate_path(file.path)
            for file in plan.files
        ]

        if not 1 <= len(paths) <= 12:
            raise ValueError(
                "Generate between 1 and 12 Python files."
            )

        if len(paths) != len(set(paths)):
            raise ValueError(
                "Duplicate file paths detected."
            )

        entry_point = validate_path(
            plan.entry_point
        )

        if entry_point not in paths:
            raise ValueError(
                "Entry point must be a planned file."
            )

        for path in paths:

            if any(
                other.startswith(path + "/")
                for other in paths
            ):
                raise ValueError(
                    "Conflicting file paths detected."
                )

        for dependency in plan.dependencies:

            if not re.fullmatch(
                r"[A-Za-z0-9][A-Za-z0-9_.-]*"
                r"(?:==[A-Za-z0-9][A-Za-z0-9_.+-]*)?",
                dependency
            ):
                raise ValueError(
                    f"Invalid dependency: {dependency}"
                )

        return plan

    def create_plan(self, task):

        task = task.strip()

        if not task:
            raise ValueError(
                "Task cannot be empty."
            )

        self.logger.info(
            "Creating implementation plan"
        )

        feedback = ""
        last_error = None

        for attempt in range(
            1, Config.MAX_RETRIES + 1
        ):

            prompt = f"""
Original user task:
{task}

Generate only Python .py source files.

Create databases and other runtime
files using Python code.

Validation feedback:
{feedback}

Correct any previous planning errors.
"""

            try:

                plan = self.llm.generate_structured(
                    prompt=prompt,
                    schema=TaskPlan,
                    system=PLANNER_SYSTEM_PROMPT
                )

                self.validate_project_plan(plan)

                self.logger.info(
                    "Plan validated on attempt %s",
                    attempt
                )

                return plan

            except (ValueError, RuntimeError) as error:

                last_error = error

                feedback = (
                    f"Previous plan was rejected: {error}. "
                    "Use only safe Python .py files. "
                    "Create databases and other files "
                    "dynamically at runtime."
                )

                self.logger.warning(
                    "Planning attempt %s failed: %s",
                    attempt,
                    error
                )

        raise RuntimeError(
            "Unable to create a valid project plan. "
            f"Last error: {last_error}"
        )

    def clear_history(self):

        self.llm.clear_history()
