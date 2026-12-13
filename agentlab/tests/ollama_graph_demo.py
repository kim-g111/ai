import uuid

import httpx

import time

from typing import TypedDict, NotRequired

import logging

from pydantic import BaseModel, ConfigDict, Field

from langchain_ollama import ChatOllama

from langgraph.graph import StateGraph, START, END

from validators import *

from app.agents.spec_agent.error_policy import classify_model_error
# ========================================
# 1. 定义业务规则的数据模型
# ========================================

logger = logging.getLogger(__name__)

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


# ========================================
# 2. 定义 LangGraph State
# ========================================

class AgentState(TypedDict):

    requirement: str
    rules: NotRequired[list[dict]]

    validation_ok: NotRequired[bool]
    validation_error: NotRequired[str]
    status: NotRequired[str]
    # 模型调用状态
    attempt_count: NotRequired[int]
    max_attempts: NotRequired[int]
    model_ok: NotRequired[bool]
    model_error: NotRequired[str]
    model_error_type: NotRequired[str]
    # 是否允许重试
    retryable: NotRequired[bool]
    # 日志的trace_id
    trace_id: NotRequired[str]
    # 增加记录delay的时间
    last_retry_delay_seconds: NotRequired[float]
    # 增加限制当前进程的执行时间
    deadline_monotonic: NotRequired[float]
# ========================================
# 3. 创建本地大模型对象
# ========================================

llm = ChatOllama(
    model="qwen3.5:9b",
    base_url="http://127.0.0.1:11434",
    temperature=0,
    reasoning=False,
    num_ctx=4096,

    client_kwargs = {
        "timeout": httpx.Timeout(
            connect=5.0,
            read=120.0,
            write=10.0,
            pool=5.0
        )
    }
)


# ========================================
# 4. 创建结构化模型
# ========================================

structured_llm = llm.with_structured_output(
    RuleExtraction,
    method="json_schema",
    include_raw=True
)


# ========================================
# 5. 定义业务规则提取节点
# ========================================

def extract_rules(state: AgentState):
    deadline = state.get("deadline_monotonic")
    attempt_count = state.get("attempt_count", 0) #后续加入
    max_attempts = state.get("max_attempts", 3)
    requirement = state["requirement"]

    messages = [
        (
            "system",
            """
你是一名企业软件需求分析工程师。

请从用户提供的需求中提取业务规则。

要求：

1. 只能提取原文中明确支持的业务规则。
2. 不允许编造不存在的业务条件。
3. rule_id 从 BR-001 开始依次编号。
4. description 是业务规则描述。
5. evidence 必须直接引用原文。
6. 按指定数据结构输出。
"""
        ),
        (
            "human",
            requirement
        )
    ]

    # 如果已经超过截止时间，不再发起模型调用
    if deadline is not None and now_monotonic() >= deadline:
        return {
            "rules": [],
            "attempt_count": attempt_count,
            "model_ok": False,
            "retryable": False,
            "model_error": "任务时间预算已耗尽",
            "model_error_type": "time_budget_exhausted"
        }
    # 超过最大次数不应重试
    if attempt_count >= max_attempts:
        return {
            "rules": [],
            "attempt_count": attempt_count,
            "model_error": "模型调用失败",
            "model_ok": False,
            "retryable": False
        }
    attempt_count += 1
    # 调用本地模型
    try:
        response = structured_llm.invoke(messages)
    except Exception as e:
        error_info = classify_model_error(e)
        if error_info is None:
            raise
        logger.warning(
            "llm_call_failed trace_id=%s attempt=%d max_attempts=%d error_type=%s",
            state.get("trace_id","untracked"),
            attempt_count,
            max_attempts,
            error_info["error_type"]
            )
        return {
            "rules": [],
            "attempt_count": attempt_count,
            "model_error": str(e),
            "model_ok": False,
            "retryable": error_info["retryable"],
            "model_error_type": error_info["error_type"],
        }
    # 此处if不能同时用return，否则程序无法进入下方
    # 节点内返回的值，需要更新到langGraph状态中，需要返回字典类型
    # ===================关于获取模型处理失败写错的地方======================
    # if response["raw"] is None:
    #     state["model_ok"] = False
    #     state["model_error"] = "调用模型失败"
    #     return {
    #         "model_ok":False,
    #         "attempt_count":attempt_count,
    #         "model_error":"调用模型失败"
    #     }
    # else:
    #     return{
    #         "model_ok":True,
    #         "attempt_count":attempt_count,
    #         "rules":response["parsed"]
    #     }
    # =====================再次书写============================


    # 查看原始模型响应
    print("\n========== 原始模型响应 ==========")
    if response["raw"] is None:
        print("未获取到原始的模型相应")
    else:
        print(response["raw"].content)

    # 查看解析错误
    print("\n========== 解析错误 ==========")

    print(response["parsing_error"])

    # 获取解析后的 Pydantic 对象
    parsed = response["parsed"]
    if parsed is None:
        logger.warning(
            "llm_call_failed trace_id=%s attempt=%d max_attempts=%d parsing_error_info=%s",
            state.get("trace_id", "untracked"),
            attempt_count,
            max_attempts,
            response["parsing_error"]
        )
        return {
            "attempt_count": attempt_count,
            "model_error": str(response["parsing_error"]),
            "model_ok": False,
            "rules": [],
            "retryable": True
        }


    print("\n========== Pydantic解析结果 ==========\n,",type(parsed))

    print(parsed.rules)

    # 转换为普通字典
    rules = [
        rule.model_dump()
        for rule in parsed.rules
    ]

    # 返回 LangGraph State 更新
    return {
        "rules": rules,
        "attempt_count": attempt_count,
        "model_ok": True,
        "retryable": False,

        "model_error": "",
        "model_error_type": "",
        "model_error": ""
    }

def now_monotonic() -> float:
    return time.monotonic()

# 判断extract_rules后应该走向哪一步
def route_after_extract(state: AgentState):
    max_times = state["max_attempts"]

    # 根据模型调用状态和重试策略
    if state["model_ok"] == True:
        return "validate"

    if state["retryable"] == False:
        return "model_error"

    if state["attempt_count"] < max_times:
        deadline = state.get("deadline_monotonic")

        # 没有配置总预算时，保留原来的重试行为
        if deadline is None:
            return "retry"
        remaining = deadline - now_monotonic()
        delay = calculate_retry_delay(
            state["attempt_count"]
        )
        if remaining <= delay:
            return "model_error"
        return "retry"

    # 返回 validate、retry 或 model_error
    return "model_error"

def model_error_handler(state:AgentState):

    logger.error(
        "model_processing_failed trace_id=%s attempts=%d error_type=%s",
        state.get("trace_id","untracked"),
        state["attempt_count"],
        # 增加trace_Id

        # 如果state存在model_error_type，那就读取它，否则返回unknown
        state.get("model_error_type", "unknown")
    )
    return {
        "status": "模型处理失败"
    }

def sleep_before_retry(seconds: float) -> None:
    time.sleep(seconds)

def calculate_retry_delay(attempt_count: int) -> float:

    return min(
        0.5 * (2 ** (attempt_count - 1)),
        2.0
    )

def retry_wait_node(state: AgentState):

    attempt_count = state["attempt_count"]

    delay = calculate_retry_delay(attempt_count)

    sleep_before_retry(delay)

    return {
        "last_retry_delay_seconds": delay
    }

def validate_rules_node(state: AgentState):

    requirement = state["requirement"]

    try:
        parsed = RuleExtraction.model_validate({
            "rules": state["rules"]
        })

        validate_business_rules(requirement, parsed)

        return {
            "validation_ok": True,
            "validation_error": ""
        }

    except ValueError as e:

        return {
            "validation_ok": False,
            "validation_error": str(e)
        }



def choose_next(state: AgentState):
    if state["validation_ok"]:
        return "success"
    else:
        return "failure"

def success_handler(state: AgentState):
    return {
        "status": "业务规则校验成功"
    }

def error_handler(state: AgentState):
    return {
        "status": f'业务规则校验失败，失败原因:{state["validation_error"]}'
    }

# ========================================
# 6. 构建 LangGraph
# ========================================
#注册业务节点
builder = StateGraph(AgentState)
builder.add_node("extract_rules", extract_rules)
builder.add_node("validate_rules", validate_rules_node)
builder.add_node("error_handler", error_handler)
builder.add_node("success_handler", success_handler)
builder.add_node("model_error_handler", model_error_handler)
builder.add_node("retry_wait",retry_wait_node)
builder.add_edge("retry_wait","extract_rules")
builder.add_edge(START, 'extract_rules')
builder.add_edge('model_error_handler',END)
builder.add_edge('error_handler',END)
builder.add_edge('success_handler',END)
builder.add_conditional_edges('validate_rules',
                              choose_next,
                              {
                                  "success":"success_handler",
                                  "failure":"error_handler"
                              })
builder.add_conditional_edges(
    "extract_rules",
    route_after_extract,
    {
        "validate":"validate_rules",
        "retry":"retry_wait",
        "model_error":"model_error_handler"
    }
)
graph = builder.compile()


# ========================================
# 7. 执行工作流
# ========================================

if __name__ == "__main__":

    state = {
        "trace_id": uuid.uuid4().hex,
        "requirement": "订单创建后15分钟未支付，系统自动关闭订单。",
        "attempt_count": 0,
        "max_attempts": 3,
        "deadline_monotonic": time.monotonic() + 10
    }

    result = graph.invoke(state)

    print("\n========== 最终State ==========")

    print(result)