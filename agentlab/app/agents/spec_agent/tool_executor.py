import random
from typing import Any
from collections.abc import Callable
import logging
import time

def calculate_retry_delay(count: int) -> float:
    return min(0.5 * 2.0 ** count, 2.0)

def calculate_remaining_time(
    deadline: float,
    current_time: float
) -> float:
    # if current_time < deadline:
    #     remaining_time = deadline - current_time
    #     return remaining_time
    # else:
    #     return 0.0
    return max(0.0, deadline - current_time)

def can_wait_before_retry(
    remaining: float,
    delay: float
) -> bool:
    return remaining > delay

def execute_tool(func:Callable[..., Any], *args, time_budget: float = 8.0, clock_fn: Callable[[], float] = time.monotonic, error_classifier: Callable[[Exception], dict | None], sleep_fn: Callable[[float], None] = time.sleep, uniform_fn: Callable[[float, float], float] = random.uniform, max_attempts=3, **kwargs):
    if time_budget <= 0:
        raise ValueError("time_budget must be greater than 0")
    if max_attempts < 1:
        raise ValueError("max_attempts must be greater than 0")
    deadline = clock_fn() + time_budget
    for count in range(max_attempts):
        current_time = clock_fn()
        remaining_time = calculate_remaining_time(deadline, current_time)
        if remaining_time <= 0:
            raise TimeoutError("工具执行时间预算已耗尽")
        try:
            return func(*args, **kwargs)
        except Exception as exc:
            error_info = error_classifier(exc)
            current_time = clock_fn()
            remaining_time = calculate_remaining_time(deadline, current_time)
            if error_info is None or error_info["retryable"] == False or count == max_attempts - 1 or remaining_time <= 0:
                raise
            else:
                logging.warning(exc)
            max_delay_time = calculate_retry_delay(count)
            delay = uniform_fn(0, max_delay_time)
            # 对于具有时效性的数据，尽量在真正使用它之前获取最新值。
            current_time = clock_fn()
            remaining_time = calculate_remaining_time(deadline, current_time)
            if not can_wait_before_retry(remaining_time, delay):
                raise
            sleep_fn(delay)
