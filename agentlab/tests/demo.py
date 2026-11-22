import os

from dotenv import load_dotenv

from typing import TypedDict, NotRequired

from pydantic import BaseModel, ConfigDict, Field

from langchain_ollama import ChatOllama

from langgraph.graph import StateGraph, START, END
class AgentState(TypedDict):
    requirement: str
    rule_id: NotRequired[str]
    status: NotRequired[str]
    validation_ok: NotRequired[bool]
    error_handler: NotRequired[bool]
    success_handler: NotRequired[bool]

class BusinessRule(BaseModel):
    model_config = ConfigDict(
        strict = True,
        extra = "forbid"
    )
    requirement: str = Field(min_length=1)
    rule_id: str = Field(min_length=1)

class Hand(BaseModel):
    rules: list[BusinessRule] = Field(min_length=1)

def choose_next(state: AgentState):
    if state["validation_ok"]:
        return "success"
    else:
        return "failure"




builder = StateGraph(AgentState)
builder.add_node(START)
builder.add_node("extract_rules", extract_rules)
builder.add_node("validate_rules", validate_rules_node)
builder.add_node(END)
builder.add_edge(START, 'extract_rules')
builder.add_edge('extract_rules','validate_rules')
builder.add_edge('validate_rules','success_handler')
builder.add_edge('validate_rules','error_handler')
builder.add_edge('error_handler',END)
builder.add_edge('success_handler',END)
builder.add_conditional_edges('validate_rules',
                              choose_next,
                              {
                                  "success":"success_handler",
                                  "failure":"error_handler"
                              })
graph = builder.compile()

def validate_rules_node
def success_handler
def error_handler
