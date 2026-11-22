from langgraph.graph import StateGraph, START, END
from app.agents.spec_agent.state import AgentState


def extract_rule(state: AgentState):
    print("正在提取业务规则")

    return {
        "rule_id": "BR-001"
    }