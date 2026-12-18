# -*- coding: utf-8 -*-
"""
基础 RAG 检索器：基于 TF-IDF 与余弦相似度，从本地知识库 / 题库中检索相关片段。

纯 Python 标准库实现，不依赖 sklearn / jieba，便于后端直接 import 使用。

示例：
    from rag.retriever import KnowledgeRetriever

    retriever = KnowledgeRetriever()
    hits = retriever.search("HashMap 底层原理", job_type="java_backend", top_k=3)
    context = retriever.build_context(hits)
"""
import math
from collections import Counter

from .loader import load_chunks
from .tokenizer import tokenize


class KnowledgeRetriever:
    def __init__(self, chunks=None):
        self.chunks = chunks if chunks is not None else load_chunks()
        self._build_index()

    def _build_index(self):
        # 统计文档频率 df 与词频
        self.df = Counter()
        self.doc_tf = []
        self.doc_tokens = []
        for chunk in self.chunks:
            tokens = tokenize(chunk["content"] + " " + chunk.get("title", ""))
            self.doc_tokens.append(tokens)
            tf = Counter(tokens)
            self.doc_tf.append(tf)
            for word in tf:
                self.df[word] += 1

        n_docs = len(self.chunks)
        # idf = log((N+1)/(df+1)) + 1
        self.idf = {
            word: math.log((n_docs + 1) / (df + 1)) + 1.0
            for word, df in self.df.items()
        }
        # 预计算每个文档的稀疏 TF-IDF 向量与范数
        self.doc_vecs = []
        self.doc_norms = []
        for tf in self.doc_tf:
            vec = {}
            for word, count in tf.items():
                vec[word] = (1 + math.log(count)) * self.idf.get(word, 1.0)
            self.doc_vecs.append(vec)
            norm = math.sqrt(sum(w * w for w in vec.values()))
            self.doc_norms.append(norm)

    def _query_vec(self, query: str):
        tf = Counter(tokenize(query))
        vec = {}
        for word, count in tf.items():
            vec[word] = (1 + math.log(count)) * self.idf.get(word, 1.0)
        norm = math.sqrt(sum(w * w for w in vec.values()))
        return vec, norm

    def search(self, query: str, job_type: str = None, doc_type: str = None,
               category: str = None, top_k: int = 3):
        """
        检索相关片段。

        :param query: 用户问题 / 关键词
        :param job_type: 只检索指定岗位（java_backend / web_frontend）；通用片段也会保留
        :param doc_type: knowledge 或 question
        :param category: 题型过滤（technical/project/scenario/behavioral）
        :param top_k: 返回条数
        :return: 命中片段列表，按相似度从高到低
        """
        q_vec, q_norm = self._query_vec(query)
        if q_norm == 0:
            return []

        scored = []
        for i, chunk in enumerate(self.chunks):
            if job_type and chunk["job_code"] and chunk["job_code"] != job_type:
                continue
            if doc_type and chunk["doc_type"] != doc_type:
                continue
            if category and chunk.get("category") != category:
                continue

            vec = self.doc_vecs[i]
            # 点积
            dot = 0.0
            for word, weight in q_vec.items():
                if word in vec:
                    dot += weight * vec[word]
            denom = q_norm * self.doc_norms[i]
            score = dot / denom if denom > 0 else 0.0
            if score > 0:
                scored.append((score, i))

        scored.sort(key=lambda x: x[0], reverse=True)
        results = []
        for score, i in scored[:top_k]:
            item = dict(self.chunks[i])
            item["score"] = round(score, 4)
            results.append(item)
        return results

    @staticmethod
    def build_context(hits, max_items: int = 3) -> str:
        """把检索命中片段拼成可注入 Prompt 的上下文文本。"""
        parts = []
        for idx, hit in enumerate(hits[:max_items], 1):
            title = hit.get("title") or hit["source"]
            parts.append(f"[资料 {idx}]（{hit['job_code'] or '通用'} · {hit['doc_type']}）{title}\n{hit['content']}")
        return "\n\n".join(parts)

    def retrieve_context(self, query: str, job_type: str = None, top_k: int = 3) -> str:
        """便捷方法：直接返回检索拼接后的上下文文本。"""
        hits = self.search(query, job_type=job_type, top_k=top_k)
        return self.build_context(hits, max_items=top_k)
