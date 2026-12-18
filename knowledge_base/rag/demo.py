# -*- coding: utf-8 -*-
"""
RAG 检索自测示例。

运行方式（在 knowledge_base 目录下）：
    python -m rag.demo
或：
    python rag/demo.py
"""
import pathlib
import sys

# 允许直接 `python rag/demo.py` 运行：把 knowledge_base 根目录加入模块搜索路径
KB_ROOT = pathlib.Path(__file__).resolve().parent.parent
if str(KB_ROOT) not in sys.path:
    sys.path.insert(0, str(KB_ROOT))

from rag.retriever import KnowledgeRetriever  # noqa: E402


def main():
    retriever = KnowledgeRetriever()
    print(f"已加载检索单元：{len(retriever.chunks)} 个\n")

    queries = [
        ("java_backend", "HashMap 底层结构和线程安全问题"),
        ("java_backend", "线程池核心参数和拒绝策略"),
        ("web_frontend", "事件循环 宏任务 微任务 执行顺序"),
        ("web_frontend", "页面白屏怎么排查"),
        (None, "缓存穿透 击穿 雪崩 区别"),
    ]

    for job, query in queries:
        print("=" * 70)
        print(f"岗位：{job or '通用'}｜提问：{query}")
        hits = retriever.search(query, job_type=job, top_k=3)
        for hit in hits:
            print(f"  · [{hit['score']:.3f}] {hit['doc_type']}/{hit['job_code']} {hit['title'][:38]}")
        context = retriever.build_context(hits)
        print("  上下文预览：", context[:120].replace("\n", " "), "...")
        print()


if __name__ == "__main__":
    main()
