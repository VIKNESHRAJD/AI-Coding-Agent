
from core.llm_engine import LLMEngine
from core.logger import get_logger

from schemas.task_schema import TaskPlan
from prompts.system_prompts import (
    PLANNER_SYSTEM_PROMPT
)


class PlannerAgent:

    def __init__(self, llm=None):

        self.llm = llm or LLMEngine()

        self.logger = get_logger("PlannerAgent")

    def create_plan(self, task):

        task = task.strip()

        if not task:
            raise ValueError(
                "Task cannot be empty"
            )

        self.logger.info(
            "Creating implementation plan"
        )

        plan = self.llm.generate_structured(
            prompt=task,
            schema=TaskPlan,
            system=PLANNER_SYSTEM_PROMPT
        )

        self.logger.info("Plan validated")

        return plan

    def clear_history(self):

        self.llm.clear_history()
