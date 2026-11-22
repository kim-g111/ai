import ollama_graph_demo as demo
import httpx
import logging

class FakeOllama:

    def __init__(self):
        self.calls = 0

    def invoke(self, messages):
        self.calls += 1
        raise httpx.ConnectError("模拟Ollama连接失败")

def test_trace_id_consistency(monkeypatch, caplog):

    # 1. 创建连续连接失败的 FakeOllama
    fake_ollama = FakeOllama()
    # 2. monkeypatch 替换模型
    monkeypatch.setattr(demo,"structured_llm", fake_ollama)
    # 3. 创建初始 State
    state = {
        "trace_id": "test-request-001",
        "requirement": "订单创建后15分钟未支付，系统自动关闭订单。",
        "max_attempts": 3
    }
    # 4. 在 caplog.at_level(logging.WARNING) 内执行 graph.invoke()
    with caplog.at_level(logging.WARNING):
        result = demo.graph.invoke(state)
    #5. 检查是否存在三条 llm_call_failed 日志
    records_warning = [
        record
        for record in caplog.records
        if record.levelno == logging.WARNING
        # 对日志来源进行进一步筛选
           and record.name == demo.__name__
           and "llm_call_failed" in record.getMessage()
    ]

    # 检测三次warning日志中的trace_id
    for record in records_warning:
        assert "trace_id=test-request-001" in record.getMessage()

    records_error = [
        record
        for record in caplog.records
        if record.levelno == logging.ERROR
           and record.name == demo.__name__
           and "model_processing_failed" in record.getMessage()
    ]

    # 检测最终error日志中的trace_id
    for record in records_error:
        assert "trace_id=test-request-001" in record.getMessage()

    # 验证三次的失败类型是否都是connection_error
    for record in records_warning:
        assert "error_type=connection_error" in record.getMessage()

    # 验证一共输出了三次warnning日志
    assert len(records_warning) == 3

    #验证一共输出了一次error日志
    assert len(records_error) == 1
    # 6. 检查日志中是否包含 attempt=1、attempt=2、attempt=3
    assert "attempt=1" in records_warning[0].getMessage()
    assert "attempt=2" in records_warning[1].getMessage()
    assert "attempt=3" in records_warning[2].getMessage()

    # 记录state记录的调用次数
    assert result["attempt_count"] == 3

    # 记录实际执行的次数
    assert fake_ollama.calls == 3

    # 记录ERROR 日志中的 attempts
    assert "attempts=3" in records_error[0].getMessage()

    # 记录ERROR日志中的error_type
    assert "error_type=connection_error" in records_error[0].getMessage()

    # 最终失败时应该记录失败的原因
    assert "模拟Ollama连接失败" in result["model_error"]

    # 7. 检查最终 State 是否为模型处理失败
    assert result["status"] == "模型处理失败"

    # 8. 检查最终的trace_Id
    assert result["trace_id"] == "test-request-001"