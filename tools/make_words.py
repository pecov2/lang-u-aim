#!/usr/bin/env python3
"""英語の100語(data/words/en.tsv)をもとに、ほかの言語の単語ファイルを作る。

使い方: python3 tools/make_words.py <言語> <素材ファイル>
素材ファイル: 1行 = 絵(英語のキー)|ことば|発音|例文|例文の中での形
意味・品詞・例文の訳は en.tsv のものを使い、下の OVERRIDE で言語ごとに上書きする。
"""
import os, sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
ALL = {"head": {"t": "頭が痛いです。"}}
OVERRIDE = {
    "es": {"time": {"m": "時刻・〜時"}, "hot": {"m": "暑い", "t": "今日はとても暑い日です。"}, "old": {"m": "古い(歴史がある)"},
           "hungry": {"m": "お腹がすく"}, "know": {"m": "知っている(人・場所を)"}},
    "fr": {"live": {"m": "住む"}, "time": {"m": "時刻・〜時"}, "hungry": {"m": "お腹がすく"}, "know": {"m": "知っている(人・場所を)"}, "eye": {"m": "目(複数形は les yeux)"}},
    "de": {"live": {"m": "住む"}, "time": {"m": "時計・〜時"}, "walk": {"m": "歩いて行く"}, "take": {"m": "持っていく"}, "know": {"m": "知っている(人・場所を)"},
           "teacher": {"m": "先生・教師"}},
    "it": {"time": {"m": "時刻・〜時"}, "hungry": {"m": "お腹がすく"}, "money": {"m": "お金"}, "know": {"m": "知っている(人・場所を)"},
           "teacher": {"t": "私たちの英語の先生はカナダ人です。"}},
    "ko": {"open": {"m": "(本などを)開く"}, "cold": {"m": "冷たい"}, "new": {"m": "新しい〜"}, "train": {"m": "電車"},
           "time": {"t": "すみません、今の時間を教えてもらえますか？"}, "speak": {"t": "英語で話せますか？"},
           "teacher": {"t": "私たちの英語の先生はカナダ人です。"}},
    "zh": {"live": {"m": "住む"}, "cold": {"m": "冷たい・涼しい"}, "train": {"m": "電車"}, "day": {"m": "1日"}, "sleep": {"m": "眠る"},
           "cook": {"m": "料理する・ご飯を作る"}, "teacher": {"t": "私たちの英語の先生はカナダ人です。"}},
}


def main(lang, src):
    en = {}
    for ln in open(os.path.join(ROOT, "data", "words", "en.tsv"), encoding="utf-8"):
        if ln.startswith("#") or not ln.strip():
            continue
        c = ln.rstrip("\n").split("\t") + [""] * 7
        en[c[0]] = {"m": c[2], "p": c[3], "t": c[5]}
    out = ["# ことば\t発音\t意味\t品詞\t例文\t例文の訳\t例文の中での形\t絵(英語のキー)\n"]
    seen = set()
    for i, ln in enumerate(open(src, encoding="utf-8"), 1):
        if not ln.strip():
            continue
        key, word, pron, ex, form = [x.strip() for x in ln.rstrip("\n").split("|")]
        if key not in en:
            sys.exit(f"{src} {i}行目: {key} は en.tsv にありません")
        if form not in ex:
            sys.exit(f"{src} {i}行目: 形「{form}」が例文に入っていません")
        if word in seen:
            sys.exit(f"{src} {i}行目: 「{word}」が2回出てきます")
        seen.add(word)
        d = dict(en[key]); d.update(ALL.get(key, {})); d.update(OVERRIDE.get(lang, {}).get(key, {}))
        out.append("\t".join([word, pron, d["m"], d["p"], ex, d["t"], form, key]) + "\n")
    if len(out) - 1 != len(en):
        sys.exit(f"{len(out)-1}語しかありません({len(en)}語必要)")
    open(os.path.join(ROOT, "data", "words", f"{lang}.tsv"), "w", encoding="utf-8").writelines(out)
    print(f"data/words/{lang}.tsv: {len(out)-1}語")


if __name__ == "__main__":
    main(sys.argv[1], sys.argv[2])
