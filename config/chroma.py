DEFAULT_COLLECTION_NAME = "rag_db"
persist_directory = "rag/chroma_db"
md5_file = "rag/md5_file.txt"

similarity_threshold = 3

# rag知识库
knowledge_folder = "data"
allow_knowledge_file_type = ("txt", "pdf")

# 分割器

# 按什么顺序切分文本,它会优先尝试用前面的分隔符切，如果切不出合适大小，再继续用后面的。
separators = ["\n\n", "\n", "。", "！", "？", ".", " ", ""]
# 每个文本块的最大长度
chunk_size = 500
# 相邻两个文本块之间，重复保留多少内容
chunk_overlap = 100

