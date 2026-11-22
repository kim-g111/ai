import pytest
from app.schemas.test_case import TestCase
from pydantic import ValidationError
from app.schemas.requirement import Requirement


def test_requirement_valid():

    data = {
        "rule_id": "BR-001",
        "description": "订单超时关闭",
        "source_document": "order_prd_v1",
        "source_section": "3.1",
        "priority": "P0"
    }

    requirement = Requirement.model_validate(data)

    assert requirement.rule_id == "BR-001"


def test_requirement_empty_rule_id():

    data = {
        "rule_id": "",
        "description": "订单超时关闭",
        "source_document": "order_prd_v1",
        "source_section": "3.1",
        "priority": "P0"
    }

    with pytest.raises(ValidationError):
        Requirement.model_validate(data)
def test_create_testcase_success():
    data = {
        "case_id":"001",
        "rule_id":"001",
        "title":"title",
        "preconditions":["先吃饭","再睡觉"],
        "steps":["创建订单", "等待超过15分钟", "查询订单状态"],
        "expected_result":"查询订单状态成功"
    }
    requirement = TestCase.model_validate(data)
    assert requirement.case_id == "001"
    assert requirement.rule_id == "001"
    assert len(requirement.steps) >= 3
def test_create_testcase_invalid_title():
    data = {
        "case_id": "001",
        "rule_id": "001",
        "title": "",
        "preconditions": ["先吃饭", "再睡觉"],
        "steps":["创建订单", "等待超过15分钟", "查询订单状态"],
        "expected_result": "hahah"
    }
    with pytest.raises(ValidationError) as exc_info:
        TestCase.model_validate(data)
    errors = exc_info.value.errors()

    print(errors[0]["loc"][0] == "title")

def test_TC003():
    data = {
        "case_id": "001",
        "rule_id": "001",
        "title": "",
        "preconditions": ["先吃饭", "再睡觉"],
        "steps": [],
    }
    with pytest.raises(ValidationError):
        TestCase.model_validate(data)

def test_TC004():
    data = {
        "case_id": "001",
        "rule_id": "001",
        "title": "",
        "preconditions": ["先吃饭", "再睡觉"],
        "steps": [],
        "expected_result": "hahah",
        "unknown_field": "abc"
    }
    with pytest.raises(ValidationError):
        TestCase.model_validate(data)