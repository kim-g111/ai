from typing import TypedDict, NotRequired


class AgentState(TypedDict):
    requirement: str
    rule_id: NotRequired[str]
    test_cases: NotRequired[list[dict]]