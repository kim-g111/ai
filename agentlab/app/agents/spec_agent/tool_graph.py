from langchain_core.tools import tool
from langchain_core.messages import HumanMessage, AIMessage, ToolMessage

from langchain_ollama import ChatOllama

from langgraph.graph import StateGraph, START, MessagesState
from langgraph.prebuilt import ToolNode, tools_condition

from app.agents.spec_agent.tools.order_rules import (query_order_rules)
# ========================================
# 1. 定义业务工具
# ========================================

@tool
def check_rule_evidence(
    requirement: str,
    evidence: str
) -> dict:
    """检查证据是否逐字存在于原始需求中。"""

    valid = bool(evidence.strip()) and evidence in requirement

    return {
        "valid": valid,
        "reason": (
            "证据校验通过"
            if valid
            else "证据不在原始需求中"
        )
    }


# ========================================
# 2. 创建模型
# ========================================

llm = ChatOllama(
    model="qwen3.5:9b",
    base_url="http://127.0.0.1:11434",
    temperature=0,
    reasoning=False
)


# ========================================
# 3. 注册工具
# ========================================
print("步骤1：开始绑定工具")

tools = [check_rule_evidence, query_order_rules]

llm_with_tools = llm.bind_tools(tools)

print("步骤2：工具绑定完成")
# ========================================
# 4. 定义 Agent 节点
# ========================================

def agent_node(state: MessagesState):

    response = llm_with_tools.invoke(
        state["messages"]
    )
    print("步骤3：模型调用完成")
    return {
        "messages": [response]
    }


# ========================================
# 5. 创建 LangGraph
# ========================================

builder = StateGraph(MessagesState)

builder.add_node(
    "agent",
    agent_node
)

builder.add_node(
    "tools",
    ToolNode(tools)
)


# ========================================
# 6. 配置节点之间的关系
# ========================================

builder.add_edge(
    START,
    "agent"
)

builder.add_conditional_edges(
    "agent",
    tools_condition
)

builder.add_edge(
    "tools",
    "agent"
)


# ========================================
# 7. 编译
# ========================================

graph = builder.compile()


# ========================================
# 8. 执行
# ========================================

if __name__ == "__main__":

    result = graph.invoke(
        {
            "messages": [
                (
                    "user",
                    "请使用 query_order_rules 工具，"
                    "查询关键词为“订单”的已有业务规则，"
                    "并总结查询结果。"
                )
            ]
        },
        config={
            "recursion_limit": 8
        }
    )

    print("\n========== 执行消息 ==========")

    for message in result["messages"]:

        print("\n消息类型：", type(message).__name__)

        print("消息内容：", message.content)

        if isinstance(message, AIMessage):

            print("工具调用：", message.tool_calls)

        if isinstance(message, ToolMessage):

            print("工具调用ID：", message.tool_call_id)
