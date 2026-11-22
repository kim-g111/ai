from typing import TypedDict, NotRequired

from langgraph.graph import StateGraph, START, END


class AgentState(TypedDict):
    requirement: str
    rule_id: NotRequired[str]
    status: NotRequired[str]


def extract_rule(state: AgentState):

    requirement = state["requirement"]

    if "订单" in requirement:
        return {"rule_id": "BR-001"}

    return {"rule_id": "BR-002"}


def update_status(state: AgentState):

    rule_id = state["rule_id"]

    if rule_id == "BR-001":
        return {"status": "订单业务规则分析完成"}

    if rule_id == "BR-002":
        return {"status": "用户业务规则分析完成"}

    return {"status": "未知业务规则"}


# 创建图
builder = StateGraph(AgentState)

# 注册节点
builder.add_node("extract_rule", extract_rule)
builder.add_node("update_status", update_status)

# 定义执行关系
builder.add_edge(START, "extract_rule")
builder.add_edge("extract_rule", "update_status")
builder.add_edge("update_status", END)

# 编译
graph = builder.compile()


# 观察每个节点返回的更新
for event in graph.stream(
    {
        "requirement": "用户只能查看自己的个人资料"
    },
    stream_mode="values"
):
    print("执行事件：", event)