import httpx
import ollama_graph_demo as demo
from langchain_core.messages import AIMessage
import logging

class FakeOllama:

    def __init__(self):
        self.calls = 0

    def invoke(self, messages):
        self.calls += 1
        if self.calls == 1:
            raise httpx.ConnectError("模拟 Ollama 连接失败")
        if self.calls == 2:
            parsed = demo.RuleExtraction(
                rules=[
                    demo.BusinessRule(
                        rule_id="BR-001",
                        description="订单创建后15分钟未支付，系统自动关闭订单。",
                        evidence="订单创建后15分钟未支付，系统自动关闭订单。"
                    )
                ]
            )

            return {
                "raw": AIMessage(
                    content=parsed.model_dump_json()
                ),
                "parsed": parsed,
                "parsing_error": None
            }
        raise AssertionError("模型被意外调用超过2次")

def test_model_retry_then_success(monkeypatch,caplog):
    # 1. 创建假模型
    fake_model = FakeOllama()
    # 2. 替换真实模型
    monkeypatch.setattr(demo, "structured_llm", fake_model)
    # 3. 初始化 State
    state = {
        "requirement":"订单创建后15分钟未支付，系统自动关闭订单。",
        "attempt_count": 0,
        "max_attempts": 3
    }
    # 4. 执行完整工作流
    with caplog.at_level(logging.WARNING):
        result = demo.graph.invoke(state)
    # 捕获warning级别的日志
    records_warning = [
        record
        for record in caplog.records
        if record.levelno == logging.WARNING
    ]
    # 捕获error级别的日志
    records_error = [
        record
        for record in caplog.records
        if record.levelno == logging.ERROR
    ]
    # 5. 实际调用两次
    assert fake_model.calls == 2
    # 6. State 记录两次调用
    assert result["attempt_count"] == 2
    # 7. 模型处理成功
    assert result["model_ok"] is True
    # 8. 第一次失败的错误已清除
    assert result["model_error"] == ""
    # 9. 不再需要重试
    assert result["retryable"] is False
    # 10. 业务规则校验成功
    assert result["validation_ok"] is True
    # 11. 最终任务成功
    assert result["status"] == "业务规则校验成功"
    # 12. warning日志的数量为1
    assert len(records_warning) ==1
    # 13， error日志数量为0
<<<<<<< HEAD
    assert len(records_error) == 0
    # 14. error_type为空
    assert result["model_error_type"] == ""
=======
    assert len(records_error) == 0
>>>>>>> origin/master
