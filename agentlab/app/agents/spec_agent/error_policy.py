# 负责判断异常属于什么类型，以及是否允许重试

import httpx


def classify_model_error(exc: Exception):

    # 1. 如果是 ConnectError，可重试
    # 返回连接错误分类信息
    if isinstance(exc, httpx.ConnectError):
        return{
            "error_type": "connection_error",
            "retryable": True
        }
    # 2. 如果是 TimeoutException，可重试
    # 返回超时错误分类信息
    if isinstance(exc, httpx.TimeoutException):
        return{
            "error_type": "timeout",
            "retryable": True
        }
    # 3. 如果是不认识的异常
    # 返回 None，不希望把无法识别的异常直接当成可重试故障，需要人工判断
    if isinstance(exc, RuntimeError):
        return None