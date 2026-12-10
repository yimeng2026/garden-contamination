# -*- coding: utf-8 -*-
"""LLM 评测污染检查器（K2 · J3 泄露检查向大模型评测的推广）。

检查评测集与（可能构成训练数据的）参考语料之间的 n-gram 重叠：
  - 13-gram 词级重叠（GPT-3 论文的污染检测口径）；
  - 命中条目逐条报告（评测题 id、重叠片段长度）。

诚实边界：n-gram 只能抓**字面污染**；语义改写/翻译污染需要嵌入或人工抽查，
本工具输出必须标注此边界。
"""
import argparse
import json
import re


def word_ngrams(text, n=13):
    ws = re.findall(r"[\w']+", (text or "").lower())
    if len(ws) < n:
        return set()
    return {tuple(ws[i:i + n]) for i in range(len(ws) - n + 1)}


def load(path, text_col="text"):
    rows = []
    for line in open(path, encoding="utf-8"):
        line = line.strip()
        if not line:
            continue
        r = json.loads(line)
        rows.append({"id": r.get("id", len(rows)), "text": r.get(text_col, ""),
                     "grams": word_ngrams(r.get(text_col, ""))})
    return rows


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--eval", required=True, help="评测集 jsonl（每行含 text）")
    ap.add_argument("--corpus", required=True, help="参考语料 jsonl（可能构成训练数据）")
    ap.add_argument("--n", type=int, default=13)
    ap.add_argument("--max-report", type=int, default=10)
    a = ap.parse_args()
    ev, co = load(a.eval), load(a.corpus)
    corpus_grams = set()
    for r in co:
        corpus_grams |= r["grams"]
    hits = []
    for r in ev:
        hit = r["grams"] & corpus_grams
        if hit:
            hits.append({"eval_id": r["id"], "overlapping_13grams": len(hit),
                         "example": " ".join(sorted(hit)[0])[:120]})
    verdict = "未通过" if hits else "通过"
    print(json.dumps({"verdict": verdict, "eval_n": len(ev), "corpus_n": len(co),
                      "contaminated_items": len(hits), "samples": hits[:a.max_report],
                      "boundary": "n-gram 只抓字面污染；语义改写需嵌入/人工抽查"},
                     ensure_ascii=False, indent=1))


if __name__ == "__main__":
    main()
