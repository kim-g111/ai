from pydantic import BaseModel, ConfigDict, Field


class OrderRule(BaseModel):

    model_config = ConfigDict(
        extra="forbid"
    )

    rule_id: str = Field(min_length=1)

    description: str = Field(min_length=1)


class RuleSearchResponse(BaseModel):

    rules: list[OrderRule]