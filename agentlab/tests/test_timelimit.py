import httpx
from tests import ollama_graph_demo as demo
class FakeClock:

    def __init__(self):
        self.current = 100.0

    def now(self):
        return self.current

    def sleep(self, seconds):
        self.current += seconds

class FakeSlowOllama:

    def __init__(self, clock):
        self.clock = clock
        self.calls = 0

    def invoke(self, messages):

        self.calls += 1

        # 模拟模型调用消耗1.8秒
        self.clock.sleep(1.8)

        raise httpx.ReadTimeout(
            "模拟 Ollama 响应超时"
        )
def test_time_budget_stops_retry(monkeypatch):

    clock = FakeClock()

    fake_model = FakeSlowOllama(clock)

    monkeypatch.setattr(
        demo,
        "now_monotonic",
        clock.now
    )

    monkeypatch.setattr(
        demo,
        "sleep_before_retry",
        clock.sleep
    )

    monkeypatch.setattr(
        demo,
        "structured_llm",
        fake_model
    )

    state = {
        "trace_id": "test-budget-001",
        "requirement": "订单创建后15分钟未支付，系统自动关闭订单。",
        "attempt_count": 0,
        "max_attempts": 3,

        # 从当前模拟时间开始，只有2秒预算
        "deadline_monotonic": clock.now() + 2.0
    }

    result = demo.graph.invoke(state)

    # 不应该进行第二次模型调用
    assert fake_model.calls == 1

    # 实际调用次数也只能是1
    assert result["attempt_count"] == 1

    # 模型最终处理失败
    assert result["model_ok"] is False

    assert result["status"] == "模型处理失败"

    # 验证调用时间消耗
    assert abs(clock.now() - 101.8) < 1e-9

