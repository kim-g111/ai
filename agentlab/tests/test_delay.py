
from agentlab.tests import ollama_graph_demo as demo
import httpx
class FakeTimeoutOllama:
    def __init__(self):
        self.calls = 0
    def invoke(self, message):
        self.calls += 1
        raise httpx.TimeoutException("模拟 Ollama 连接失败")



def test_model_retry_backoff(monkeypatch):
    delays = []

    def fake_sleep(seconds):
        delays.append(seconds)
    fake_model = FakeTimeoutOllama()
    monkeypatch.setattr(
        demo,
        "sleep_before_retry",
        fake_sleep
    )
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
    print("===========:",type(result["last_retry_delay_seconds"]))
    assert delays == [0.5, 1.0]
    assert fake_model.calls == 3
    assert result["last_retry_delay_seconds"] == 1.0
    assert result["status"] == "模型处理失败"