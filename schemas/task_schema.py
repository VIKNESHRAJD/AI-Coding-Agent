
from typing import Literal
from pydantic import BaseModel, Field


class FilePlan(BaseModel):

    path: str = Field(min_length=1)
    purpose: str = Field(min_length=1)


class TaskPlan(BaseModel):

    project_name: str = Field(min_length=1)

    description: str = Field(min_length=1)

    language: Literal["Python"]

    complexity: Literal[
        "beginner",
        "intermediate",
        "advanced"
    ]

    dependencies: list[str] = Field(
        default_factory=list
    )

    steps: list[str] = Field(min_length=1)

    files: list[FilePlan] = Field(min_length=1)

    entry_point: str = Field(min_length=1)

    testing_strategy: list[str] = Field(
        min_length=1
    )

    expected_output: str = Field(min_length=1)

