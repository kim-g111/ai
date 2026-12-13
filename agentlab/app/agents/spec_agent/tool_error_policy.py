from json import JSONDecodeError

import httpx
from pydantic import ValidationError


def classify_tool_error(exc: Exception) -> dict | None:
    # 判断异常所属类型，如果属于HTTPStatusError，进一步读取状态码，根据业务规则确定异常分类处理的方式，返回字典分类
    if isinstance(exc, httpx.ConnectError):
        return {
            "error_type": "connection_error",
            "retryable": True,
            "status_code": None
        }
    elif isinstance(exc, httpx.ReadTimeout):
        return {
            "error_type": "timeout",
            "retryable": True,
            "status_code": None
        }
    elif isinstance(exc, httpx.HTTPStatusError):
        if exc.response.status_code == 503:   # 这里的exc.response是哪里获取到的？
            return {
                "error_type": "service_unavailable",
                "retryable": True,
                "status_code": exc.response.status_code,
                "retry_after": 5
            }
        elif exc.response.status_code == 403:
            return {
                "error_type": "permission_denied",
                "retryable": False,
                "status_code": exc.response.status_code
            }
        elif exc.response.status_code == 429:
            return {
                "error_type": "rate_limit",
                "retryable": True,
                "status_code": exc.response.status_code,
                "retry_after": 5
            }
    elif isinstance(exc, JSONDecodeError):
        return {
            "error_type": "json_decode_error",
            "retryable": False,
            "status_code": None
        }
    elif isinstance(exc, ValidationError):
        return {
            "error_type": "schema_validation_error",
            "retryable": False,
            "status_code": None
        }
    # 如果所有类型均不匹配，返回None
    return None

