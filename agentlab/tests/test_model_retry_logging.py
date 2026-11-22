import ollama_graph_demo as demo

import httpx
import logging

class FakeOllama:

    def __init__(self):
        self.calls = 0

    def invoke(self, messages):
        self.calls += 1
        raise httpx.ConnectError("模拟 Ollama 连接失败")

def test_model_retry_logging(monkeypatch, caplog):

    # 1. 创建连续连接失败的 FakeOllama
    fake_ollama = FakeOllama()
    # 2. monkeypatch 替换模型
    monkeypatch.setattr(demo,"structured_llm", fake_ollama)
    # 3. 创建初始 State
    state = {
        "requirement":"下订单后15分钟未结束，结束订单",
        "max_attempts":3
    }
    # 4. 在 caplog.at_level(logging.WARNING) 内执行 graph.invoke()
    with caplog.at_level(logging.WARNING):
        result = demo.graph.invoke(state)
        print("\n",caplog.records)
    #5. 检查是否存在三条 llm_call_failed 日志
    records = [
        record
        for record in caplog.records
        if "llm_call_failed" in record.getMessage()
        # 对日志来源进行进一步筛选
           and record.name == demo.__name__
    ]
    print("---\n",records[0])

    # 验证三次的失败类型是否都是connection_error
    for record in records:
        assert "error_type=connection_error" in record.getMessage()

    # 验证一共输出了三次日志
    assert len(records) == 3

    # 6. 检查日志中是否包含 attempt=1、attempt=2、attempt=3
    assert "attempt=1" in records[0].getMessage()
    assert "attempt=2" in records[1].getMessage()
    assert "attempt=3" in records[2].getMessage()

    # 记录state记录的调用次数
    assert result["attempt_count"] == 3

    # 记录实际执行的次数
    assert fake_ollama.calls == 3

    # 7. 检查最终 State 是否为模型处理失败
    assert result["status"] == "模型处理失败"