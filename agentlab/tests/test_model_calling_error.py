import httpx

from agentlab.tests import ollama_graph_demo as demo

class FakeTimeoutOllama:
    def __init__(self):
        self.calls = 0
    def invoke(self, message):
        self.calls += 1

        raise httpx.ReadTimeout("模拟 Ollama 响应超时")

def test_model_timeout_retry_exhausted(monkeypatch):

    fake_model = FakeTimeoutOllama()

    monkeypatch.setattr(
        demo,
        "structured_llm",
        fake_model
    )

    state = {
        "trace_id": "test-timeout-001",
        "requirement": "订单创建后15分钟未支付，系统自动关闭订单。",
        "attempt_count": 0,
        "max_attempts": 3
    }

    result = demo.graph.invoke(state)
    print("实际结果为：", result)
    # 验证实际调用次数
    assert fake_model.calls == 3

    # 验证 State 记录的调用次数
    assert result["attempt_count"] == 3

    # 验证模型最终调用失败
    assert result["model_ok"] is False

    # 验证异常类型
    assert result["model_error_type"] == "timeout"

    # 验证重试类型为可重试
    assert result["retryable"] is True

    # 验证实际调用次数已经达到最大次数
    assert result["attempt_count"] == result["max_attempts"]
    # 验证最终状态
    assert result["status"] == "模型处理失败"