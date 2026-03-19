# rag服务类，这个类中需要实现一个方法，该方法传入query，得到结果，然后将这个方法注册为agent的一个tool
# 在rag中，需要有一个prompt_template，来将rag检索到的内容封进去
# 既然要得到结果，肯定是需要构造出一个chain
from __future__ import annotations


from config.prompt import rag_summarize_prompt
from langchain_core.output_parsers import StrOutputParser
from langchain_core.prompts import PromptTemplate
from rag.vector_store import VectorStoreService
from model.factory import create_model

# 用于调试
def print_prompt(prompt : str):
        print(prompt)
        return prompt

# 准确来说叫做总结服务类，目的是从已有资料中做出总结
class RagService:
    def __init__(
        self
    ) -> None:
        self.vectorStoreService = VectorStoreService()
        self.retriever = self.vectorStoreService.get_strieve()
        self.model = create_model()
        self.prompt = PromptTemplate.from_template(rag_summarize_prompt)
        self.chain = self._init_chain()

    def _init_chain(self):
        chain = self.prompt | print_prompt | self.model | StrOutputParser() # StrOutputParser()将返回结果解析为字符串
        return chain
    
    def summarize(self, question: str) -> str:
        # 需要注意的是，retriever检索器得到的是list[Document]
        context_docs = self.retriever.invoke(question)

        # 组装参考资料
        context = ""
        counter = 0
        for doc in context_docs:
            counter += 1
            context += f"【参考资料{counter}】: 参考资料：{doc.page_content} | 参考元数据：{doc.metadata}\n"

        return self.chain.invoke(
            {
                "question": question,
                "context": context,
            }
        )         