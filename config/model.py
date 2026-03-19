import os

DEFAULT_MODEL = "qwen3-max"
DEFAULT_EMBEDDING_MODEL = "text-embedding-v4"

MODEL_CONFIG = {
    "qwen3-max": {
        "provider": "tongyi", # 供应商
        "model": "qwen3-max", # 模型名
        "api_key": "sk-3eba42e465504d248effb2402bb8ac07",
        "temperature": 0.7, # 模型输出的随机性，值越低输出越保守，越高越发散
    },
    "text-embedding-v4":{
        "provider": "tongyi", # 供应商
        "model": "text-embedding-v4", # 模型名
        "api_key": "sk-3eba42e465504d248effb2402bb8ac07",
    }
}
