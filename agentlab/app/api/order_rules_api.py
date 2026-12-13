from fastapi import FastAPI, Query

from app.schemas.order_rules import (
    OrderRule,
    RuleSearchResponse
)


app = FastAPI(
    title="AgentLab Order Rules API"
)


# 第一版使用内存数据
# 后续替换为 PostgreSQL
ORDER_RULES = [
    OrderRule(
        rule_id="BR-101",
        description="订单创建后15分钟未支付，系统自动关闭订单。"
    ),

    OrderRule(
        rule_id="BR-102",
        description="订单关闭后，不允许再次支付。"
    ),

    OrderRule(
        rule_id="BR-103",
        description="优惠券不可叠加使用。"
    ),
    OrderRule(
        rule_id="BR-101",
        description="订单创建后15分钟未支付，系统自动关闭订单。"
    )
]


@app.get(
    "/api/v1/rules",
    response_model=RuleSearchResponse
)
def search_order_rules(
    keyword: str = Query(
        min_length=1,
        max_length=50
    )
):

    matched_rules = [
        rule
        for rule in ORDER_RULES
        if keyword in rule.description
    ]

    return RuleSearchResponse(
        rules=matched_rules
    )