from typing import TypedDict, NotRequired
from langgraph.graph import StateGraph, START, END


class AgentState(TypedDict):
    requirement: str
    rule_id: NotRequired[str]
    status: NotRequired[str]


def extract_rule(state: AgentState):

    print("① extract_rule 收到：", state)

    requirement = state["requirement"]

    if "订单" in requirement:
        return {"rule_id": "BR-001"}

    return {"rule_id": "BR-002"}


def update_status(state: AgentState):

    print("② update_status 收到：", state)

    rule_id = state["rule_id"]

    if rule_id == "BR-001":
        return {"status": "订单业务规则分析完成"}

    elif rule_id == "BR-002":
        return {"status": "用户业务规则分析完成"}

    return {"status": "未知业务规则"}


builder = StateGraph(AgentState)

builder.add_node("extract_rule", extract_rule)
builder.add_node("update_status", update_status)

builder.add_edge(START, "extract_rule")
builder.add_edge("extract_rule", "update_status")
builder.add_edge("update_status", END)

graph = builder.compile()


result = graph.invoke({
    "requirement": "用户只能查看自己的个人资料"
})
print("③ 最终结果：", result)