from pydantic import BaseModel, ConfigDict, Field


class Requirement(BaseModel):

    model_config = ConfigDict(
        strict=True,
        extra="forbid"
    )

    rule_id: str = Field(min_length=1)

    description: str = Field(min_length=1)

    source_document: str

    source_section: str

    priority: str

