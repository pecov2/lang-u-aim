#!/usr/bin/env python3
"""2501〜5000語の追加(1回100語)を確かめて、データに入れる。

使い方:
  python3 tools/check5k.py 26          # 確かめるだけ
  python3 tools/check5k.py 26 --apply  # 問題がなければ en.tsv と各言語の素材に追加し、tsv を作り直す

素材:
  data/words/src/plan5k.txt          回ごとの100語(順番もこのとおり)
  data/words/src/en-addNN.txt        キー|発音|意味|品詞|例文|例文の訳|形
  data/words/src/b5k/tNN.txt         キー ¦ ko ¦ zh ¦ es ¦ fr ¦ de ¦ it ¦ hi ¦ ar ¦ ru ¦ pt
                                     (それぞれ ことば|発音|例文|形)
  data/words/src/b5k/lvNN.txt        キー|レベル(1〜5 か -)|テーマ
"""
import os, re, sys, subprocess, unicodedata

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SRC = os.path.join(ROOT, "data", "words", "src")
LANGS = ["ko", "zh", "es", "fr", "de", "it", "hi", "ar", "ru", "pt"]
CJK = {"ko", "zh"}
THEMES = set("an pl wx tm fd bd pp hm cl sc tr pc sp ar fa ab ps vb ad ss".split())
ART = {
    "es": r"^(el|la|los|las|un|una)\s+", "fr": r"^(le|la|les|l'|un|une)\s*", "de": r"^(der|die|das|ein|eine)\s+",
    "it": r"^(il|lo|la|i|gli|le|l'|un|una)\s*", "pt": r"^(o|a|os|as|um|uma)\s+",
}


def isletter(ch):
    return unicodedata.category(ch).startswith("L")


def found(form, ex, cjk):
    """クイズと同じ考え方: 前後が文字でないところに form がある(大文字小文字は無視)。"""
    if form not in ex:  # make_words.py と同じく、大文字小文字もそのまま入っていること
        return False
    if cjk:
        return True
    lf, le = form.lower(), ex.lower()
    i = le.find(lf)
    while i >= 0:
        a = i == 0 or not isletter(le[i - 1])
        j = i + len(lf)
        b = j >= len(le) or not isletter(le[j])
        if a and b:
            return True
        i = le.find(lf, i + 1)
    return False


def found_en(word, form, ex):
    if form:
        return found(form, ex, False)
    le, lw = ex.lower(), word.lower()
    i = le.find(lw)
    while i >= 0:
        if i == 0 or not isletter(le[i - 1]):
            return True
        i = le.find(lw, i + 1)
    return False


def norm(lang, w):
    w = re.sub(r"\(.*?\)|（.*?）", "", w).strip()
    if lang in ART:
        w = re.sub(ART[lang], "", w, flags=re.I)
    return w.strip().lower()


def plan(n):
    for ln in open(os.path.join(SRC, "plan5k.txt"), encoding="utf-8"):
        if ln.startswith(f"{n}:"):
            return ln.split(":", 1)[1].strip().split("|")
    sys.exit(f"plan5k.txt に {n} がありません")


def main():
    n = int(sys.argv[1]); apply = "--apply" in sys.argv
    keys = plan(n)
    bad = []
    en_keys = [ln.split("\t")[0] for ln in open(os.path.join(ROOT, "data/words/en.tsv"), encoding="utf-8") if not ln.startswith("#")]
    already = n * 100 <= len(en_keys) - 1 and keys[0] in en_keys
    # --- 英語 ---
    en = [l.rstrip("\n").split("|") for l in open(os.path.join(SRC, f"en-add{n}.txt"), encoding="utf-8") if l.strip()]
    if [r[0] for r in en] != keys:
        for i, (a, b) in enumerate(zip([r[0] for r in en], keys)):
            if a != b:
                bad.append(f"en 順番 {i+1}: {a} / 計画 {b}"); break
        if len(en) != len(keys):
            bad.append(f"en 行数 {len(en)}")
    for r in en:
        if len(r) != 7:
            bad.append(f"en 欄の数 {r[0]} {len(r)}"); continue
        k, pr, m, p, ex, tr, fm = r
        if p not in ("n", "v", "a", "d"):
            bad.append(f"en 品詞 {k} {p}")
        if not (pr and m and ex and tr):
            bad.append(f"en 空欄 {k}")
        if not found_en(k, fm, ex):
            bad.append(f"en 例文に形がない {k} [{fm}] {ex}")
        if k in en_keys and not already:
            bad.append(f"en すでにある {k}")
    # --- レベル・テーマ ---
    lv = [l.rstrip("\n").split("|") for l in open(os.path.join(SRC, "b5k", f"lv{n}.txt"), encoding="utf-8") if l.strip()]
    if [r[0] for r in lv] != keys:
        bad.append("lv の並びが計画と違う")
    for r in lv:
        if len(r) != 3 or r[1] not in ("1", "2", "3", "4", "5", "-") or r[2] not in THEMES:
            bad.append(f"lv {r}")
    # --- ほかの言語 ---
    rows = [l.rstrip("\n") for l in open(os.path.join(SRC, "b5k", f"t{n}.txt"), encoding="utf-8") if l.strip()]
    out = {l: [] for l in LANGS}
    seen = {}
    for l in LANGS:
        seen[l] = {}
        for x in open(os.path.join(SRC, f"{l}.txt"), encoding="utf-8"):
            p = x.rstrip("\n").split("|")
            if len(p) > 1 and not (already and p[0] in keys):
                seen[l].setdefault(norm(l, p[1]), p[0])
    if len(rows) != len(keys):
        bad.append(f"t 行数 {len(rows)}")
    for i, ln in enumerate(rows):
        parts = [x.strip() for x in ln.split("¦")]
        key = parts[0]
        if i < len(keys) and key != keys[i]:
            bad.append(f"t 順番 {i+1}: {key} / 計画 {keys[i]}"); break
        if len(parts) != 11:
            bad.append(f"t 言語の数 {key} {len(parts)-1}"); continue
        for l, p in zip(LANGS, parts[1:]):
            fl = [x.strip() for x in p.split("|")]
            if len(fl) != 4 or not all(fl):
                bad.append(f"{l} 欄 {key}: {p}"); continue
            w, pr, ex, fm = fl
            if not found(fm, ex, l in CJK):
                bad.append(f"{l} 例文に形がない {key} [{fm}] {ex}")
            k2 = norm(l, w)
            if k2 in seen[l]:
                bad.append(f"{l} 重なり {key}: {w} = {seen[l][k2]}")
            seen[l][k2] = key
            out[l].append("|".join([key, w, pr, ex, fm]))
    for b in bad:
        print(b)
    print(f"回 {n}: 問題 {len(bad)}")
    if bad or not apply:
        return 1 if bad else 0
    if already:
        sys.exit("この回はもう入っています")
    with open(os.path.join(ROOT, "data/words/en.tsv"), "a", encoding="utf-8") as fo:
        for r in en:
            k, pr, m, p, ex, tr, fm = r
            fo.write("\t".join([k, pr, m, p, ex, tr] + ([fm] if fm else [])) + "\n")
    for l in LANGS:
        with open(os.path.join(SRC, f"{l}.txt"), "a", encoding="utf-8") as fo:
            fo.write("\n".join(out[l]) + "\n")
    for l in LANGS:
        subprocess.run([sys.executable, os.path.join(ROOT, "tools", "make_words.py"), l, os.path.join(SRC, f"{l}.txt")], check=True)
    print("追加しました")
    return 0


if __name__ == "__main__":
    sys.exit(main())
