import pytest
from pydantic import BaseModel, ConfigDict, Field
from pydantic import ValidationError


class TestCase(BaseModel):
    model_config = ConfigDict(
        strict = True,
        extra = "forbid"
    )
    case_id:str = Field(min_length=1)
    rule_id:str = Field(min_length=1)
    title:str = Field(min_length=1)
    preconditions:list[str]
    steps:list[str] = Field(min_length=1)
    expected_result:str = Field(min_length=1)
