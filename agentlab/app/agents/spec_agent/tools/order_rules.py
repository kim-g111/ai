import httpx
from app.agents.spec_agent.tool_executor import execute_tool
from langchain_core.tools import tool
from app.agents.spec_agent.tool_error_policy import classify_tool_error
from app.schemas.order_rules import RuleSearchResponse
# 为什么不在工具层直接处理请求异常？工具层可能会有三个方面需要使用：
#  1、agent工具：需要将异常转换为结构化的失败结果。
#  2、自动化测试工具需要将异常直接抛出
#  3、后台任务对工具层的要求可能是希望等待一段时间后重新执行

def fetch_order_rules(
    keyword: str,
    client: httpx.Client
) -> list[dict]:
    response = client.get(
        "/api/v1/rules",
        params={
            "keyword": keyword
        }
    )
    response.raise_for_status()
    parsed = RuleSearchResponse.model_validate(
        response.json()
    )
    print(type(parsed))
    rules = []
    for rule in parsed.rules:
        rule = rule.model_dump()
        rules.append(rule)
    return rules


@tool
def query_order_rules(keyword: str) -> dict:
    """根据关键词，通过订单规则服务查询已有业务规则。"""

    with httpx.Client(
        base_url="http://127.0.0.1:8000",
        timeout=5.0,
        trust_env=False
    ) as client:
        try:
            print("1. 开始执行 fetch_order_rules")
            result = execute_tool(fetch_order_rules,keyword, client, error_classifier=classify_tool_error)
            return {
                "ok": True,
                "rules": result,
                "error": None
            }
        except Exception as e:
            error_info = classify_tool_error(e)
            if error_info is None:
                raise
            return {
                "ok": False,
                "rules": None,
                "error": error_info
            }
if __name__ == "__main__":
    result = query_order_rules.invoke({
        "keyword": "订单"
    })

    print(result)