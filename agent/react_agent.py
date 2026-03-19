from typing import Any, Iterable

from langchain.agents import create_agent

from config.prompt import system_prompt
from model.factory import create_model
from tools.custom_tools import *
from agent.middleware import  *


class ReactAgent:
    """
    ReAct flow:
    Thought -> Action -> Observation -> Thought -> Final Answer
    """

    def __init__(
        self,
        model_name: str = "qwen3-max",
        tools: Iterable[Any] | None = None,
        system_prompt: str | None = None,
        middleware: list[Any] | None = None,
    ) -> None:
        self.agent = create_agent(
            model = create_model(model_name),
            tools = [rag_summarize, get_weather, get_user_location, get_user_id, get_current_month, fill_context_for_report, fetch_external_data],
            system_prompt = system_prompt,
            middleware = [monitor_tool, report_prompt_switch, get_prompt],
        )

    # 可以增加add tool 和 middleware的函数

    # 调用该函数时使用循环语句
    def execute_stream(self, user_input: str) -> Any:
        payload = {
            "messages": [
                {"role": "user","content": user_input}
            ]
        }
        # stream_mode = "values"按步骤吐出结果值，并且指定初始context为false，当为true时切换prompt_template
        for chunk in self.agent.stream(payload, stream_mode = "values", context = {"report": False}):
            message = chunk["messages"][-1]
            if message.content:
                yield message.content + "\n"
            
    
'''
返回内容示例
{'messages': 
[
    HumanMessage(content='你是哪位', 
    additional_kwargs={}, 
    response_metadata={}, 
    id='3b8c8eb1-ea09-4b40-8546-0d85e2591207'), 

    AIMessage(
    content='....', 
    additional_kwargs={}, 
    response_metadata={'model_name': 'qwen3-max', 'finish_reason': 'stop', 'request_id': 'f9a7ed75-4074-4dd1-b882-ee25cb9ceff3', 'token_usage': {'input_tokens': 11, 'output_tokens': 69, 'prompt_tokens_details': {'cached_tokens': 0}, 'total_tokens': 80}}, 
    id='lc_run--019cfafb-23ad-7bf0-a91d-768980886756-0', 
    tool_calls=[], 
    invalid_tool_calls=[])
]}
'''