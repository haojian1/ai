from typing import Any
from config.model import DEFAULT_MODEL, MODEL_CONFIG, DEFAULT_EMBEDDING_MODEL
from langchain_community.embeddings import DashScopeEmbeddings

# 通常_开头指的是私有函数
def _build_tongyi_model(config: dict[str, Any]) -> Any:
    from langchain_community.chat_models.tongyi import ChatTongyi

    api_key = config.get("api_key")
    if not api_key:
        raise ValueError(
            "Missing api_key for Tongyi model. Set it in `agent/config/model.py` "
            "or DASHSCOPE_API_KEY."
        )

    return ChatTongyi(
        model=config["model"],
        api_key=api_key,
        temperature=config.get("temperature", 0.7),
    )


def create_model(model_name: str | None = None) -> Any:
    """
    Create a LangChain chat model from agent/config/model.py.

    Args:
        model_name: Config key in MODEL_CONFIG. If omitted, DEFAULT_MODEL is used.
    """
    target_model = model_name or DEFAULT_MODEL

    if target_model not in MODEL_CONFIG:
        raise ValueError(
            f"Model `{target_model}` is not defined in agent/config/model.py. "
            f"Available models: {', '.join(MODEL_CONFIG.keys())}"
        )

    config = MODEL_CONFIG[target_model]

    return _build_tongyi_model(config)


def create_embedding(model_name: str | None = None):
    target_model = model_name or DEFAULT_EMBEDDING_MODEL

    if target_model not in MODEL_CONFIG:
        raise ValueError(
            f"Model `{target_model}` is not defined in agent/config/model.py. "
            f"Available models: {', '.join(MODEL_CONFIG.keys())}"
        )

    config = MODEL_CONFIG[target_model]

    return DashScopeEmbeddings(
            model=config['model'],
            dashscope_api_key=config['api_key'],
        )

