from langgraph.graph import StateGraph, START, END
from ollama_graph_demo import *

def test_graph_failure():
    # 1. 创建测试工作流

    builder = StateGraph(AgentState)
    builder.add_node("validate_rules", validate_rules_node)
    builder.add_node("error_handler", error_handler)
    builder.add_node("success_handler", success_handler)
    builder.add_edge(START, 'validate_rules')
    builder.add_edge("success_handler", END)
    builder.add_edge("error_handler", END)
    builder.add_conditional_edges('validate_rules',
                                  choose_next,
                                  {
                                      "success": "success_handler",
                                      "failure": "error_handler"
                                  })
    graph = builder.compile()
    # 2. 准备错误的业务规则
    state = {
        "requirement": "订单创建后15分钟未支付，系统自动关闭订单。",
        "rules": [
            {
                "rule_id": "BR-001",
                "description": "订单创建后30分钟未支付，系统自动关闭订单。",
                "evidence": "订单创建后15分钟未支付，系统自动关闭订单。"
            }
        ]
    }

    # 3. 执行 graph.invoke()
    result = graph.invoke(state)    # 4. 验证 validation_ok 为 False
    assert result["validation_ok"] == False
    # 5. 验证 validation_error 包含“时间不一致”
    assert "时间不一致" in result["validation_error"]
    # 6. 验证 status 为“业务规则校验失败”
    assert result["status"].startswith("业务规则校验失败")