#!/usr/bin/env python3
"""辞書の検索用に、日本語の意味の読み(ひらがな)を data/words/yomi.tsv に書き出す。
使うとき: pip install sudachipy sudachidict_core && python3 tools/make_yomi.py
単語を足したときだけ動かす(なくてもサイトは作れる。足りない語は、かなで検索できないだけ)。"""
import os, re, sys
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, ROOT)
import build
from sudachipy import dictionary, tokenizer

T = dictionary.Dictionary().create()
MODE = tokenizer.Tokenizer.SplitMode.C
FIX = {"明日": "あした", "昨日": "きのう", "今日": "きょう", "私": "わたし", "母": "はは", "父": "ちち", "一人": "ひとり", "二人": "ふたり", "大人": "おとな", "鼻": "はな", "米": "こめ", "辛い": "からい つらい",
       "空": "そら", "市場": "いちば しじょう", "家": "いえ うち", "開く": "ひらく あく", "入る": "はいる いる", "行う": "おこなう", "上": "うえ", "下": "した", "中": "なか", "外": "そと", "何": "なに", "日本": "にほん", "人": "ひと", "魚": "さかな", "主人": "しゅじん", "角": "かど つの"}


def hira(s):
    return "".join(chr(ord(c) - 96) if "ァ" <= c <= "ヶ" else c for c in s)


def yomi(t):
    if t in FIX:
        return FIX[t]
    return hira("".join(m.reading_form() if re.search(r"[一-龥々ァ-ヶ]", m.surface()) and m.reading_form() else m.surface() for m in T.tokenize(t, MODE)))


sets = build.load_wordsets()
terms = {}
for ws in sets.values():
    for w in ws:
        for t in build.gloss_terms(w["m"]):
            terms.setdefault(t, None)
out = []
for t in sorted(terms):
    y = yomi(t)
    if y and y != t:
        out.append(f"{t}\t{y}\n")
open(os.path.join(ROOT, "data", "words", "yomi.tsv"), "w", encoding="utf-8").writelines(out)
print(len(terms), len(out))
