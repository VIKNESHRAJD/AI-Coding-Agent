from pydantic import BaseModel, Field, ConfigDict

class GeneratedFile(BaseModel):
    model_config = ConfigDict(extra='forbid')
    path: str = Field(min_length=1, max_length=240)
    content: str = Field(min_length=1, max_length=100000)
