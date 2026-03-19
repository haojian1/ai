from langchain.agents import create_agent
from langchain_community.chat_models.tongyi import ChatTongyi
from langchain.tools import tool
from agent.react_agent import ReactAgent

# @tool(description="这个工具用于获得当前的天气，得到字符串类型的输出")
# def get_weather() -> str:
#     return "今天是大晴天，温度为29度"

# agent = create_agent(
#     model = ChatTongyi(model = "qwen3-max", api_key= "sk-3eba42e465504d248effb2402bb8ac07"),
#     tools = [get_weather],
#     system_prompt = "你是一个系统助手，严格遵循ReAct流程，按照[思考-行动-观察-在思考]的流程解决问题"
# )

# data = {
#     "messages" : [
#         {"role" : "user","content" : "我希望知道今天的天气"}
#     ]
# }
# agent.invoke
# for chunk in agent.stream(data):
#     print(chunk)
#     print("--------------------------")


agent = ReactAgent()
for chunk in agent.execute_stream("我需要怎么使用扫地机器人"):
    print(chunk, end="", flush = True)
