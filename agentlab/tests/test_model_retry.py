import httpx
import pytest

import ollama_graph_demo as demo
from langchain_core.messages import AIMessage

from app.schemas import requirement


class FakeOllama:

    def __init__(self):
        self.calls = 0

    def invoke(self, messages):
        self.calls += 1
        raise httpx.ConnectError("模拟 Ollama 连接失败")

class FakeBugModel:

    def __init__(self):
        self.calls = 0

    def invoke(self, messages):
        self.calls += 1

        raise RuntimeError(
            "模拟程序缺陷"
        )

#============================所有次数都失败的场景==============================
def test_model_retry_exhausted(monkeypatch):

    # 1. 创建 FakeOllama 对象
    fake_model = FakeOllama()
    # 2. 使用 monkeypatch 替换 structured_llm
    monkeypatch.setattr(demo, "structured_llm", fake_model)

    # 3. 创建初始 State
    state = {
        "requirement": "订单创建后15分钟未支付，系统自动关闭订单。",
        "attempt_count": 0,
        "max_attempts": 3
    }

    # 4. 执行完整 LangGraph
    # result = ...
    result = demo.graph.invoke(state)

    # 5. 验证真实调用次数为3
    assert fake_model.calls == 3

    # 6. 验证最终 attempt_count 为3
    assert result["attempt_count"] == 3

    # 7. 验证 model_ok 为 False
    assert result["model_ok"] is False

    # 8. 验证 status 为“模型处理失败”
    assert result["model_error"] == "模拟 Ollama 连接失败"

    # 验证最终任务状态
    assert result["status"] == "模型处理失败"

#=============================不可重试的失败的场景==================================
def test_unexpected_error_not_retried(monkeypatch):

    # 1. 创建 FakeBugModel 实例
    fake_model = FakeBugModel()
    # 2. 使用 monkeypatch 替换 structured_llm
    monkeypatch.setattr(demo, "structured_llm", fake_model)
    # 3. 准备初始 State
    state = {
        "requirement": "订单创建后15分钟未支付自动关闭。",
        "attempt_count": 0,
        "max_attempts": 3
    }

    # 4. 使用 pytest.raises 验证 graph.invoke()
    with pytest.raises(RuntimeError,match="模拟程序缺陷"):
        demo.graph.invoke(state)
    #    会抛出 RuntimeError
    # 5. 验证 FakeBugModel 实际只被调用1次
    assert fake_model.calls == 1
