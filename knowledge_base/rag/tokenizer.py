# -*- coding: utf-8 -*-
"""
轻量分词工具（纯 Python，无第三方依赖）。

- 英文单词、数字、下划线标识符按整体提取；
- 中文按单字 + 二元组（bigram）切分，提升中文短语匹配；
- 统一转小写，过滤纯标点与空白。
"""
import re

_EN_RE = re.compile(r"[a-zA-Z0-9_]+")
_CN_RE = re.compile(r"[一-鿿]")
# 常见无意义停用字，避免噪声 bigram
_STOP = {"的", "了", "和", "是", "在", "与", "及", "或", "等", "中", "对", "把", "被", "让", "我们", "你", "我", "他"}


def _cn_bigrams(chars):
    grams = []
    for i, ch in enumerate(chars):
        if ch in _STOP:
            continue
        if i + 1 < len(chars):
            grams.append(ch + chars[i + 1])
        else:
            grams.append(ch)
    return grams


def tokenize(text: str):
    """把一段文本切分成 token 列表。"""
    if not text:
        return []
    text = text.lower()
    tokens = []
    # 英文 / 数字
    tokens.extend(_EN_RE.findall(text))
    # 中文片段
    for cn_block in re.findall(r"[一-鿿]+", text):
        chars = list(cn_block)
        tokens.extend(_cn_bigrams(chars))
    return [t for t in tokens if t.strip()]
