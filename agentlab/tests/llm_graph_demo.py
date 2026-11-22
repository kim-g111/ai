import os

from dotenv import load_dotenv

from typing import TypedDict, NotRequired

from pydantic import BaseModel, ConfigDict, Field

from langchain_ollama import ChatOllama

from langgraph.graph import StateGraph, START, END
import json

# ==================================
# 第一步：读取环境变量
# ==================================

load_dotenv()

api_key = os.getenv("OPENAI_API_KEY")
model_name = os.getenv("MODEL_NAME")
base_url = os.getenv("OPENAI_BASE_URL")

if not api_key or not model_name:
    raise RuntimeError(
        "请在 .env 中配置 OPENAI_API_KEY 和 MODEL_NAME"
    )


# ==================================
# 第二步：定义模型输出结构
# ==================================

class BusinessRule(BaseModel):

    model_config = ConfigDict(
        strict=True,
        extra="forbid"
    )

    rule_id: str = Field(min_length=1)

    description: str = Field(min_length=1)

    evidence: str = Field(min_length=1)


class RuleExtraction(BaseModel):

    rules: list[BusinessRule] = Field(min_length=1)


# ==================================
# 第三步：定义 LangGraph State
# ==================================

class AgentState(TypedDict):

    requirement: str

    rules: NotRequired[list[dict]]


# ==================================
# 第四步：创建大模型对象
# ==================================

model_config = {
    "model": model_name,
    "api_key": api_key,
    "timeout": 30,
    "max_retries": 1
}

if base_url:
    model_config["base_url"] = base_url
    model_config["use_responses_api"] = False

llm = ChatOpenAI(**model_config)


# ==================================
# 第五步：定义 LangGraph 节点
# ==================================

def extract_rules(state: AgentState):

    requirement = state["requirement"]

    messages = [
        (
            "system",
            """
你是一名企业软件需求分析工程师。

请从用户提供的需求中提取业务规则。

要求：
1. 只提取原文明确支持的业务规则。
2. 不允许编造原文不存在的业务约束。
3. 为每条规则生成 rule_id，从 BR-001 开始。
4. description 是规则描述。
5. evidence 必须是原文中支持该规则的文字。
6. 只输出合法 JSON，不要输出 Markdown。

输出格式：

{
  "rules": [
    {
      "rule_id": "BR-001",
      "description": "业务规则描述",
      "evidence": "原文依据"
    }
  ]
}
"""
        ),
        (
            "human",
            requirement
        )
    ]

    # 调用大模型
    response = llm.invoke(messages)

    print("模型返回对象类型：", type(response).__name__)

    print("模型原始输出：", response.content)

    # 检查模型返回内容类型
    if not isinstance(response.content, str):
        raise TypeError("模型没有返回文本内容")

    # 使用 Pydantic 校验模型输出
    parsed = RuleExtraction.model_validate_json(
        response.content
    )

    # 将 Pydantic 模型转换成普通字典
    rules = [
        rule.model_dump()
        for rule in parsed.rules
    ]

    # 返回状态更新
    return {
        "rules": rules
    }


# ==================================
# 第六步：构建 LangGraph
# ==================================

builder = StateGraph(AgentState)

builder.add_node("extract_rules", extract_rules)

builder.add_edge(START, "extract_rules")

builder.add_edge("extract_rules", END)

graph = builder.compile()


# ==================================
# 第七步：执行 Agent
# ==================================

if __name__ == "__main__":

    result = graph.invoke({
        "requirement": """
普通用户只能查看自己的订单。
管理员可以查看所有用户的订单。
"""
    })

    print("最终 State：", result)