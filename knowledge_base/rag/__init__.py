"""RAG 检索模块：从本地题库与 Markdown 知识库中检索相关片段，供后端拼入大模型 Prompt。"""
from .retriever import KnowledgeRetriever  # noqa: F401
