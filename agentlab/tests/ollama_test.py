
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
response = llm.invoke("""
请提取下面的业务规则：

订单创建后15分钟未支付，系统自动关闭订单。

要求：
只返回JSON。
必须包含rule_id和description及evidence三个字段。
""")
#result = ModelValidate.model_validate(response.content)
# 3. 查看返回值
print("返回对象：", type(response))
print("模型回答：", response.model_dump())