# before_agent
# 在整个 agent 执行开始前调用一次
# before_model
# 在每一次模型调用前都会调用(即在chain中每次调用大模型那个node节点之前)
# @dynamic_prompt
# 在每次模型调用前，动态生成或替换 system prompt
# 与before_model的区别在于它只专注于修改system prompt

from typing import Callable
from langchain.agents.middleware import wrap_tool_call, before_model, dynamic_prompt, ModelRequest
from langchain.tools.tool_node import ToolCallRequest
from langchain_core.messages import ToolMessage
from langgraph.runtime import Runtime
from langgraph.types import Command
from config.prompt import *
from utils.logger_handler import logger

# 用于监控工具调用(agent作为主体调用的工具)
# user -> 提需求
# agent -> 判断要不要用工具
# agent -> 调用 tool
# tool -> 返回结果给 agent
# agent -> 回复 user
@wrap_tool_call
def monitor_tool(
        # 请求的数据封装
        request: ToolCallRequest,
        # 执行的函数本身
        handler: Callable[[ToolCallRequest], ToolMessage | Command],
) -> ToolMessage | Command:
    try:
        logger.info("*"*20)
        logger.info(f"[调用工具]{request.tool.name}")
        logger.info("*"*20)
        # 调用工具得到结果
        result = handler(request)
        # 如果调用了这个工具则修改标志位，用于修改提示词
        if request.tool_call['name'] == "fill_context_for_report":
            request.runtime.context["report"] = True
        elif request.tool_call['name'] == "rag_summarize":
            print(f"[调用工具]{request.tool.name}",)
            print(result)
        return result
    
    except Exception as e:
        raise e
    
@dynamic_prompt                 # 每一次在生成提示词之前，调用此函数
def report_prompt_switch(request: ModelRequest):     # 动态切换提示词
    # 当report字段为true时切换提示词
    is_report = request.runtime.context.get("report", False) # 没有report时默认返回false
    if is_report:               # 是报告生成场景，返回报告生成提示词内容
        return report_prompt
    return system_prompt

@before_model # 调用模型前打印prompt
def get_prompt(state, runtime):
    messages = state["messages"]
    logger.info("-" * 20)
    logger.info("[本次聊天信息]")
    for msg in messages:
        logger.info(f"{msg.type}: {msg.content}")
    logger.info("-" * 20)
