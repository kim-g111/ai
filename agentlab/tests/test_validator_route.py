from unittest import result

from tests.ollama_graph_demo import AgentState
from app.schemas import requirement
from ollama_graph_demo import (
    validate_rules_node,
    choose_next,
)


def test_validation_failure():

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


    # 第一步：执行校验节点
    result = validate_rules_node(state)

    # 第二步：验证校验失败
    assert result["validation_ok"] is False

    # 第三步：验证错误原因
    assert "时间不一致" in result["validation_error"]

    # 第四步：将节点更新合并到 State
    updated_state = {**state, **result}

    # 第五步：验证路由选择
    assert choose_next(updated_state) == "failure"

def test_validation_success():
        # 1. 创建正确的 state
        # 原始需求：订单创建后15分钟未支付，系统自动关闭订单
        state = {
            "requirement": "订单创建后15分钟未支付，系统自动关闭订单",
            "rules": [
                {
                    "rule_id": "BR-002",
                    "description": "订单创建后15分钟未支付，系统自动关闭订单",
                    "evidence": "订单创建后15分钟未支付，系统自动关闭订单"
                }
            ]
        }
        # 2. rules 中的 description 和 evidence 时间一致
        # 3. 调用 validate_rules_node()
        result = validate_rules_node(state)
        # 4. 使用 assert 验证 validation_ok 为 True
        assert result["validation_ok"] is True
        # 5. 合并 State 更新
        updated_state = {**state, **result}
        # 6. 使用 assert 验证 choose_next() 返回 "success"
        assert choose_next(updated_state) == "success"