import os,hashlib

from langchain_core.documents import Document
from langchain_community.document_loaders import PyPDFLoader,TextLoader

def listdir_with_allowed_type(path:str,allowed_types:tuple[str]):   # 返回文件夹内的文件列表（允许的文件后缀）
    files= []
    if not os.path.isdir(path):
        print(f"[lisdir_with_allowed_type]{path}不是文件夹")
        return allowed_types

    for f in os.listdir(path):
        if f.endswith(allowed_types):
            files.append(os.path.join(path,f))
    return tuple(files)

def pdf_loader(filepath:str,passwd=None)->list[Document]:
    return PyPDFLoader(filepath,passwd).load()

def txt_loader(filepath:str)->list[Document]:
    return TextLoader(filepath,encoding="utf-8").load()