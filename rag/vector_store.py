import hashlib
from typing import Any
from pathlib import Path
import os

from langchain_chroma import Chroma
from langchain_community.embeddings import DashScopeEmbeddings
from langchain_core.documents import Document
from langchain_text_splitters import RecursiveCharacterTextSplitter
from config.model import MODEL_CONFIG
from config.chroma import *
from model.factory import create_embedding
from utils.path_utils import get_absolute_path
from utils.file_handler import *
from utils.logger_handler import logger

class VectorStoreService:
    def __init__(
        self,
        embedding_name: Any | None = None,
    ) -> None:
        self.embedding = create_embedding(embedding_name)
        self.collection_name = DEFAULT_COLLECTION_NAME
        self.persist_directory = get_absolute_path(persist_directory)
        os.makedirs(self.persist_directory, exist_ok=True)
        
        self.splitter = RecursiveCharacterTextSplitter(
            separators= separators,
            chunk_size= chunk_size,
            chunk_overlap= chunk_overlap,
            length_function = len,
        )

        self.vector_store = Chroma(
            collection_name=self.collection_name,
            embedding_function=self.embedding,
            persist_directory=self.persist_directory,
        )

        # 将相关文件初始化进入chroma
        self.load_document()

    # 计算文件的md5
    def get_file_md5(self, filepath: str) -> str:
        md5_obj = hashlib.md5()
        with open(filepath, "rb") as f:
            for chunk in iter(lambda: f.read(8192), b""):
                md5_obj.update(chunk)
        return md5_obj.hexdigest()

    def check_md5(self, content_md5: str) -> bool:
        with open(get_absolute_path(md5_file), "r", encoding="utf-8") as file: 
            # 匹配则返回true
            return any(content_md5 == line.strip() for line in file)

    def save_md5(self, content_md5: str) -> None:
        with open(get_absolute_path(md5_file), "a", encoding="utf-8") as file:
            file.write(content_md5 + "\n")

    def get_strieve(self):
        # 把底层vector_store包装成一个“检索器”对象
        return self.vector_store.as_retriever(
            # 表示检索时传给底层搜索函数的参数 k 表示“返回前几个最相似的文档片段”
            search_kwargs={
                "k": similarity_threshold
            }
        )
    
    def get_file_documents(self, read_path: str):
        if read_path.endswith("txt"):
            return txt_loader(read_path)

        if read_path.endswith("pdf"):
            return pdf_loader(read_path)

        return []

    def load_document(self):
        """
        从数据文件夹内读取数据文件，转为向量存入向量库
        要计算文件的MD5做去重
        :return: None
        """

        allowed_files_path: list[str] = listdir_with_allowed_type(
            get_absolute_path(knowledge_folder),
            tuple(allow_knowledge_file_type),
        )

        for path in allowed_files_path:
            # 获取文件的MD5
            md5_hex = self.get_file_md5(path)
            if self.check_md5(md5_hex):
                logger.info(f"[加载知识库]{path}内容已经存在知识库内，跳过")
                continue
            try:
                documents: list[Document] = self.get_file_documents(path)
                if not documents:
                    logger.warning(f"[加载知识库]{path}内没有有效文本内容，跳过")
                    continue

                split_document: list[Document] = self.splitter.split_documents(documents)

                if not split_document:
                    logger.warning(f"[加载知识库]{path}分片后没有有效文本内容，跳过")
                    continue

                # 将内容存入向量库
                self.vector_store.add_documents(split_document)

                # 记录这个已经处理好的文件的md5，避免下次重复加载
                self.save_md5(md5_hex)

                logger.info(f"[加载知识库]{path} 内容加载成功")
            except Exception as e:
                # exc_info为True会记录详细的报错堆栈，如果为False仅记录报错信息本身
                logger.error(f"[加载知识库]{path}加载失败：{str(e)}", exc_info=True)
                continue   
        
