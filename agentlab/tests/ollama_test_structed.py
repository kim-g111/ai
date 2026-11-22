
from langchain_ollama import ChatOllama
from pydantic import BaseModel, ConfigDict, Field


# 1. 创建模型对象
llm = ChatOllama(
    model="qwen3.5:9b",
    base_url="http://127.0.0.1:11434",
    temperature=0
)
# 2. 配置pydantic类
class ModelValidate(BaseModel):
    model_config = ConfigDict(
        strict=True,
        extra='forbid'
    )
    rule_id:str = Field(min_length=1)
    description: str = Field(min_length=1)
    evidence: str = Field(min_length=1)
# 3. 调用模型
response = llm.with_structured_output(
    ModelValidate,
    method="json_schema",
    include_raw=True
)
schema = ModelValidate.model_json_schema()
result = response.invoke("给我擦皮鞋")
#result = ModelValidate.model_validate(response.content)
# 3. 查看返回值
print("返回对象：", schema)
print(result["raw"])
print(result["parsed"])
print(result["parsing_error"])