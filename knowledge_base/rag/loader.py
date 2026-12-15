# -*- coding: utf-8 -*-
"""
知识库与题库加载器：把本地 Markdown 知识库和结构化题库切分成检索单元（chunk）。
"""
import json
import pathlib
import re

# knowledge_base 根目录（rag 的上一级）
KB_ROOT = pathlib.Path(__file__).resolve().parent.parent
KNOWLEDGE_DIR = KB_ROOT / "knowledge"
QUESTION_FILE = KB_ROOT / "questions" / "question_bank.json"


def _split_markdown_paragraphs(md_text: str):
    """按空行把 Markdown 切成 (title, paragraph) 列表。标题行并入其后段落。"""
    paragraphs = []
    current_title = ""
    buf = []
    for line in md_text.splitlines():
        stripped = line.strip()
        if stripped.startswith("#"):
            if buf:
                paragraphs.append((current_title, " ".join(buf).strip()))
                buf = []
            current_title = stripped.lstrip("# ").strip()
            continue
        if not stripped:
            if buf:
                paragraphs.append((current_title, " ".join(buf).strip()))
                buf = []
            continue
        buf.append(stripped)
    if buf:
        paragraphs.append((current_title, " ".join(buf).strip()))
    return [(t, p) for t, p in paragraphs if p]


def _load_knowledge_chunks():
    chunks = []
    if not KNOWLEDGE_DIR.exists():
        return chunks
    idx = 0
    for md_path in sorted(KNOWLEDGE_DIR.rglob("*.md")):
        rel = md_path.relative_to(KB_ROOT).as_posix()
        job_code = md_path.parent.name if md_path.parent.parent.name == "knowledge" else None
        text = md_path.read_text(encoding="utf-8")
        for title, para in _split_markdown_paragraphs(text):
            chunks.append({
                "id": f"kb-{idx}",
                "doc_type": "knowledge",
                "job_code": job_code,
                "category": None,
                "source": rel,
                "title": title,
                "content": para,
            })
            idx += 1
    return chunks


def _load_question_chunks():
    chunks = []
    if not QUESTION_FILE.exists():
        return chunks
    bank = json.loads(QUESTION_FILE.read_text(encoding="utf-8"))
    idx = 0
    for job in bank.get("jobs", []):
        job_code = job["job_code"]
        for q in job["questions"]:
            content = f"题目：{q['question']}\n考点：{q['points']}\n参考答案要点：{q['reference']}"
            chunks.append({
                "id": f"qb-{idx}",
                "doc_type": "question",
                "job_code": job_code,
                "category": q["category"],
                "source": QUESTION_FILE.relative_to(KB_ROOT).as_posix(),
                "title": q["question"],
                "content": content,
                "question": q["question"],
                "points": q["points"],
                "reference": q["reference"],
                "difficulty": q["difficulty"],
            })
            idx += 1
    return chunks


def load_chunks():
    """返回全部检索单元。"""
    return _load_knowledge_chunks() + _load_question_chunks()
