from agentlab.app.agents.spec_agent.error_policy import classify_model_error
import httpx


################################之前写的测试classify_model_error方法过于复杂##########################
# class BuildConnectError:
#
#     def invoke(self):
#         raise httpx.ConnectError("模拟 Ollama 连接失败")
# # 验证连接超时失败
#
# class BuildTimeoutError:
#
#     def invoke(self):
#         raise httpx.TimeoutException("连接超时失败")
#
# class BuildRuntimeError:
#
#     def invoke(self):
#         raise RuntimeError("连接超时失败")
#
# def test_classify_model_connect_error():
#     try:
#         BuildConnectError.invoke(self=BuildConnectError())
#     except Exception as e:
#         result = classify_model_error(e)
#         assert result["retryable"]
#         assert result["error_type"] == "connection_error"
#
# def test_classify_model_timeout_error():
#     try:
#         BuildTimeoutError.invoke(self=BuildTimeoutError())
#     except Exception as e:
#         result = classify_model_error(e)
#         assert result["retryable"]
#         assert result["error_type"] == "timeout"
#
# def test_classify_model_runtime_error():
#     try:
#         BuildRuntimeError.invoke(self=BuildRuntimeError())
#     except Exception as e:
#         result = classify_model_error(e)
#         assert result is None

############################新的方法####################################
import httpx

from agentlab.app.agents.spec_agent.error_policy import classify_model_error


# 1. 验证连接异常
def test_classify_model_connect_error():

    error = httpx.ConnectError("模拟 Ollama 连接失败")

    result = classify_model_error(error)

    assert result["retryable"] is True
    assert result["error_type"] == "connection_error"


# 2. 验证超时异常
def test_classify_model_timeout_error():

    error = httpx.TimeoutException("连接超时失败")

    result = classify_model_error(error)

    assert result["retryable"] is True
    assert result["error_type"] == "timeout"


# 3. 验证未知异常
def test_classify_model_runtime_error():

    error = RuntimeError("模拟程序缺陷")

    result = classify_model_error(error)

    assert result is None