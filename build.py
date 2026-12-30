#!/usr/bin/env python3
"""ことばラボ Kotoba Lab: content/posts/*.md から静的サイトを作る(Myon ミュオンと同じ仕組み)。

使い方: python3 build.py
- 記事: content/posts/YYYY-MM-DD-slug.md (先頭に YAML の front matter。項目は AUTOPOST.md を参照)
- 出力: index.html, page/N/, posts/<slug>/, lang/<key>/, tags/<tag>/, img/posts/, feed.xml, sitemap.xml, about/, privacy/, 404.html
- 記事の中の例文は、ブラウザの読み上げ(Web Speech API)で音声を聞ける
"""
import hashlib, html, os, re, shutil, sys, unicodedata
from datetime import datetime, timezone, timedelta
from urllib.parse import quote

try:
    import markdown, yaml
except ImportError:
    sys.exit("pip install markdown pyyaml --break-system-packages を実行してください")

ROOT = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, ROOT)
import word_illus  # noqa: E402  単語アプリのイラスト(Myon と同じ画風)
sys.path.insert(0, os.path.join(ROOT, "tools"))
import word_levels  # noqa: E402  単語帳(試験のレベル・テーマ)の振り分け
JST = timezone(timedelta(hours=9))
WORDSETS = {}
ALL_POSTS = []
PHRASES = {}    # 言語 → ひとことフレーズ(load_phrases)
LETTER_N = {}   # 言語 → 文字と音の表の項目数
esc = lambda s: html.escape(str(s), quote=True)

SITE = {
    "name": "ことばラボ",
    "logo": "Kotoba Lab",
    "catch": "ことばは、大人になってからでも育つ。",
    "tagline": "英語・韓国語・中国語・スペイン語…。大人の学び直しのための、ことばの教科書。",
    "url": "https://lang.u-aim.com",
    "author": "ことばラボ編集部",
    "per_page": 12,
    "sns": [],   # 例: [("X", "https://x.com/...")]
    "adsense": "ca-pub-8050823753741478",   # Google AdSense(自動広告。AIM UNIVERSITY・u-aim.com と同じアカウント)。空にすると広告を出さない
    # アフィリエイト(本・教材の紹介ボックス)。Myon と同じ ID
    "aff": {
        "amazon_tag": "aim01-22",
        "rakuten_id": "1d37b754.97b26f56.1d37b755.887edd0a",
        "vc_sid": "3574134", "vc_pid": "887147799",
    },
}

# 言語(カテゴリー): キー → (英名, 日本語, あいさつ, 読み上げの言語コード, 色, 説明)
LANGS = {
    "en": ("ENGLISH", "英語", "Hello", "en-US", "#2F5BD3", "中学英語のやり直しから、仕事で使える英語まで。"),
    "ko": ("KOREAN", "韓国語", "안녕하세요", "ko-KR", "#D9465B", "ハングルの読み方から、ドラマで聞くフレーズまで。"),
    "zh": ("CHINESE", "中国語", "你好", "zh-CN", "#C8402B", "発音と声調のコツ、旅で使えるひとこと。"),
    "es": ("SPANISH", "スペイン語", "¡Hola!", "es-ES", "#E39A1C", "21の国で話される、明るくて読みやすいことば。"),
    "fr": ("FRENCH", "フランス語", "Bonjour", "fr-FR", "#3C4FA0", "あいさつ、カフェ、旅行。暮らしに近いフランス語。"),
    "de": ("GERMAN", "ドイツ語", "Hallo", "de-DE", "#3A3A3A", "つづりどおりに読める、理屈で学べることば。"),
    "it": ("ITALIAN", "イタリア語", "Ciao", "it-IT", "#2E8B57", "ローマ字読みに近い、口に出して楽しいことば。"),
    "hi": ("HINDI", "ヒンディー語", "नमस्ते", "hi-IN", "#E06A1B", "デーヴァナーガリー文字の読み方から、インドの旅で使えるひとことまで。"),
    "ar": ("ARABIC", "アラビア語", "مرحبا", "ar-SA", "#0E8A78", "右から書く文字のしくみと、20以上の国で通じる標準アラビア語。"),
    "ru": ("RUSSIAN", "ロシア語", "Привет", "ru-RU", "#2C6E9E", "キリル文字の読み方から、文学や旅で出会うロシア語まで。"),
    "pt": ("PORTUGUESE", "ポルトガル語", "Olá", "pt-BR", "#D2477A", "ブラジルのポルトガル語。日本の暮らしでも出会えることば。"),
    "study": ("STUDY", "学び方", "Learn", "", "#7A5AC8", "どの言語にも使える、続け方・覚え方・道具の話。"),
}
LEVELS = {"intro": "入門", "basic": "初級", "inter": "中級", "adv": "上級"}

PAPER, INK = "#FBF7EE", "#1E2433"


# ---------- 記事を読む ----------
def load_posts():
    posts, d = [], os.path.join(ROOT, "content", "posts")
    for fn in sorted(os.listdir(d)):
        if not fn.endswith(".md"):
            continue
        raw = open(os.path.join(d, fn), encoding="utf-8").read()
        m = re.match(r"^---\n(.*?)\n---\n(.*)$", raw, re.S)
        if not m:
            raise SystemExit(f"front matter がありません: {fn}")
        try:
            meta = yaml.safe_load(m.group(1)) or {}
        except yaml.YAMLError as e:
            raise SystemExit(f"{fn}: front matter の書き方がおかしいです(「: 」を含む値は \"…\" でかこむ)\n{e}")
        for k in ("title", "date", "description", "lang"):
            if not meta.get(k):
                raise SystemExit(f"{fn}: {k} がありません")
        if meta.get("draft"):
            continue
        if meta["lang"] not in LANGS:
            raise SystemExit(f"{fn}: lang は {', '.join(LANGS)} のどれかにしてください")
        if meta.get("level") and meta["level"] not in LEVELS:
            raise SystemExit(f"{fn}: level は {', '.join(LEVELS)} のどれかにしてください")
        meta["slug"] = meta.get("slug") or fn[11:-3]
        meta["date"] = str(meta["date"])
        if meta.get("updated"):
            meta["updated"] = str(meta["updated"])
        meta["tags"] = [str(t) for t in (meta.get("tags") or [])]
        meta["sources"] = meta.get("sources") or []
        meta["html"], meta["toc"] = render_body(m.group(2), meta)
        meta["chars"] = len(re.sub(r"<[^>]+>|\s", "", meta["html"]))
        posts.append(meta)
    posts.sort(key=lambda p: (p["date"], p["slug"]), reverse=True)
    return posts


# ---------- 本文の部品 ----------
BOX_TITLES = {"point": "ポイント", "memo": "メモ", "attention": "注意", "tip": "コツ", "culture": "文化のこぼれ話"}


def tts_code(lang):
    return LANGS.get(lang, LANGS["en"])[3]


def phrases_block(lines, lang):
    """:::phrases の中身。1行 = 外国語 | 日本語訳 | 読み(省略可)。"""
    code = tts_code(lang)
    rows = []
    for ln in lines:
        if not ln.strip():
            continue
        parts = [x.strip() for x in ln.strip().lstrip("-").split("|")]
        fx, ja = parts[0], (parts[1] if len(parts) > 1 else "")
        yomi = parts[2] if len(parts) > 2 else ""
        btn = (f'<button class="say" type="button" data-say="{esc(fx)}" data-lang="{code}" aria-label="読み上げる: {esc(fx)}">'
               f'<svg viewBox="0 0 24 24" aria-hidden="true"><path d="M4 9v6h4l5 4V5L8 9H4z"/><path d="M16 8.5a5 5 0 0 1 0 7M18.5 6a8.5 8.5 0 0 1 0 12" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round"/></svg></button>') if code else ""
        rows.append(f'<li>{btn}<div><p class="ph-fx" lang="{esc(code or "ja")}">{esc(fx)}</p>'
                    + (f'<p class="ph-yomi">{esc(yomi)}</p>' if yomi else "")
                    + (f'<p class="ph-ja">{esc(ja)}</p>' if ja else "") + "</div></li>")
    return f'<ul class="phrases">{"".join(rows)}</ul>'


def vocab_block(lines, lang):
    """:::vocab の中身。1行 = 単語 | 意味 | メモ(省略可)。表にする。"""
    code = tts_code(lang)
    trs = []
    for ln in lines:
        if not ln.strip():
            continue
        parts = [x.strip() for x in ln.strip().lstrip("-").split("|")] + ["", ""]
        btn = f'<button class="say sm" type="button" data-say="{esc(parts[0])}" data-lang="{code}" aria-label="読み上げる">▶</button>' if code else ""
        trs.append(f'<tr><th lang="{esc(code or "ja")}">{btn}{esc(parts[0])}</th><td>{esc(parts[1])}</td><td class="v-memo">{esc(parts[2])}</td></tr>')
    return f'<div class="vocab-wrap"><table class="vocab"><thead><tr><th>ことば</th><th>意味</th><th>メモ</th></tr></thead><tbody>{"".join(trs)}</tbody></table></div>'


def quiz_block(lines):
    """:::quiz の中身。Q: 問題 / A: 正解 / x: まちがいの選択肢 / E: 解説(省略可)。問題ごとに空行で区切る。"""
    qs, cur = [], None
    for ln in lines + [""]:
        s = ln.strip()
        if not s:
            if cur and cur.get("q"):
                qs.append(cur)
            cur = None
            continue
        cur = cur or {"x": []}
        tag, _, val = s.partition(":")
        tag, val = tag.strip().upper(), val.strip()
        if tag == "Q": cur["q"] = val
        elif tag == "A": cur["a"] = val
        elif tag == "X": cur["x"].append(val)
        elif tag == "E": cur["e"] = val
    out = []
    for i, q in enumerate(qs):
        opts = sorted([q["a"]] + q["x"], key=lambda o: hashlib.md5((q["q"] + o).encode()).hexdigest())
        btns = "".join(f'<button type="button" data-ok="{1 if o == q["a"] else 0}">{esc(o)}</button>' for o in opts)
        out.append(f'<div class="aq"><p class="aq-q"><span>Q{i + 1}</span>{esc(q["q"])}</p><div class="aq-o">{btns}</div>'
                   f'<p class="aq-e" hidden>正解: <b>{esc(q["a"])}</b>{("　" + esc(q["e"])) if q.get("e") else ""}</p></div>')
    return f'<div class="quiz"><p class="quiz-h">確認クイズ</p>{"".join(out)}</div>'


def md(text):
    return markdown.markdown(text, extensions=["extra", "sane_lists"])


def render_body(src, meta):
    stash = []

    def keep(h):
        stash.append(h)
        return f"\n\n@@B{len(stash) - 1}@@\n\n"

    def block(m):
        kind, arg, inner = m.group(1), (m.group(2) or "").strip(), m.group(3)
        lines = inner.split("\n")
        if kind == "phrases":
            return keep(phrases_block(lines, arg or meta["lang"]))
        if kind == "vocab":
            return keep(vocab_block(lines, arg or meta["lang"]))
        if kind == "quiz":
            return keep(quiz_block(lines))
        if kind in BOX_TITLES:
            t = arg or BOX_TITLES[kind]
            return keep(f'<div class="box box-{kind}"><p class="box-t">{esc(t)}</p>{md(inner)}</div>')
        raise SystemExit(f"{meta.get('title')}: :::{kind} という囲みはありません")

    src = re.sub(r"^:::(\w+)[ \t]*(.*?)\n(.*?)\n:::[ \t]*$", block, src, flags=re.S | re.M)
    # {{say en ことば}} → 文中の読み上げボタン
    src = re.sub(r"\{\{\s*say\s+(\w+)\s+(.+?)\s*\}\}", lambda m: keep_inline(m, stash), src)
    mk = markdown.Markdown(extensions=["extra", "toc", "sane_lists"], extension_configs={"toc": {"toc_depth": "2"}})
    out = mk.convert(src)
    out = re.sub(r"<p>@@B(\d+)@@</p>", lambda m: stash[int(m.group(1))], out)
    out = re.sub(r"@@B(\d+)@@", lambda m: stash[int(m.group(1))], out)
    toc = [(t["id"], t["name"]) for t in mk.toc_tokens if t["level"] == 2]
    return out, toc


def keep_inline(m, stash):
    code, word = tts_code(m.group(1)), m.group(2)
    stash.append(f'<span class="say-in" lang="{esc(code)}">{esc(word)}<button class="say sm" type="button" data-say="{esc(word)}" data-lang="{code}" aria-label="読み上げる">▶</button></span>')
    return f"@@B{len(stash) - 1}@@"


def product_box(prod, n):
    from urllib.parse import quote
    a = SITE["aff"]
    q = quote(prod.get("keyword") or prod["name"])
    amazon = f"https://www.amazon.co.jp/s?k={q}" + (f"&tag={quote(a['amazon_tag'])}" if a["amazon_tag"] else "")
    rs = f"https://search.rakuten.co.jp/search/mall/{q}/"
    rakuten = f"https://hb.afl.rakuten.co.jp/hgc/{a['rakuten_id']}/?pc={quote(rs, safe='')}&m={quote(rs, safe='')}" if a["rakuten_id"] else rs
    ys = f"https://shopping.yahoo.co.jp/search?p={q}"
    yahoo = f"https://ck.jp.ap.valuecommerce.com/servlet/referral?sid={a['vc_sid']}&pid={a['vc_pid']}&vc_url={quote(ys, safe='')}" if a["vc_sid"] else ys
    rel = 'rel="sponsored nofollow noopener" target="_blank"'
    kind = prod.get("kind") or "本"
    return (f'<div class="prod"><span class="prod-pr">PR</span><div class="prod-ic" aria-hidden="true">{esc(kind)}</div>'
            f'<div class="prod-body"><p class="prod-name">{esc(prod["name"])}</p>'
            + (f'<p class="prod-note">{esc(prod["note"])}</p>' if prod.get("note") else "") +
            f'<div class="prod-btns"><a class="pb-amazon" href="{esc(amazon)}" {rel}>Amazonで探す</a>'
            f'<a class="pb-rakuten" href="{esc(rakuten)}" {rel}>楽天市場で探す</a>'
            f'<a class="pb-yahoo" href="{esc(yahoo)}" {rel}>Yahoo!ショッピングで探す</a></div></div></div>')


def place_products(p):
    prods = p.get("products") or []
    body, used = p["html"], set()

    def sub(m):
        n = int(m.group(1))
        if n >= len(prods):
            return ""
        used.add(n)
        return product_box(prods[n], n)
    body = re.sub(r"<p>\s*\{\{\s*product\s+(\d+)\s*\}\}\s*</p>", sub, body)
    rest = "".join(product_box(prods[n], n) for n in range(len(prods)) if n not in used)
    if rest:
        k = body.rfind("<h2")
        body = body[:k] + rest + body[k:] if k > 0 else body + rest
    return body


# ---------- アイキャッチ(SVG。OGP の PNG もここから作る) ----------
# 記事の表紙は「ことばの標本カード」。左に紙と罫線、そのことばを大きく、右に言語の色の帯。
# 記事ごとに3つの型(紙・色・夜)を slug から決める。サイトの中ではフォントが使える HTML 版(cover())を出す。
POSTNO = {}   # slug → 通し番号(古い順に 1, 2, 3…)。build() で決める


def cover_variant(p):
    return int(hashlib.md5(p["slug"].encode()).hexdigest(), 16) % 3


def eyecatch_svg(p):
    en, ja, hello, code, color, _ = LANGS[p["lang"]]
    word = str(p.get("phrase") or hello)
    v = cover_variant(p)
    no = POSTNO.get(p["slug"], 0)
    bg, fg, rule = [(PAPER, INK, "#E4DCCB"), (color, "#FFFFFF", "rgba(255,255,255,.18)"), (INK, "#FFFFFF", "rgba(255,255,255,.08)")][v]
    fs = 150 if len(word) <= 6 else 118 if len(word) <= 10 else 88 if len(word) <= 16 else 64
    font = "'Fraunces','Noto Serif CJK JP','Noto Serif CJK KR','Noto Serif CJK SC',Georgia,serif"
    mono = "'IBM Plex Mono',Menlo,monospace"
    lines = "".join(f'<line x1="0" y1="{y}" x2="1200" y2="{y}" stroke="{rule}" stroke-width="2"/>' for y in range(90, 630, 60))
    band = color if v != 1 else INK
    lv = LEVELS.get(p.get("level"), "")
    return f"""<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 1200 630" width="1200" height="630">
<rect width="1200" height="630" fill="{bg}"/>{lines}
<line x1="150" y1="0" x2="150" y2="630" stroke="{color if v == 0 else rule}" stroke-width="3" opacity=".7"/>
<rect x="1060" y="0" width="140" height="630" fill="{band}"/>
<text x="1130" y="315" transform="rotate(90 1130 315)" text-anchor="middle" font-family="{mono}" font-size="34" letter-spacing="10" fill="#fff">{en}</text>
<text x="190" y="110" font-family="{mono}" font-size="26" letter-spacing="4" fill="{fg}" opacity=".7">No.{no:03d} — {esc(ja)}{(' / ' + lv) if lv else ''}</text>
<text x="190" y="{350 if fs > 100 else 340}" dominant-baseline="middle" font-family="{font}" font-weight="700" font-size="{fs}" fill="{fg}">{esc(word)}</text>
<rect x="190" y="{400 if fs > 100 else 385}" width="{min(800, 40 + len(word) * fs * .5):.0f}" height="18" fill="{color if v != 1 else '#F4D35E'}" opacity="{.45 if v == 0 else .9}"/>
<text x="190" y="575" font-family="Georgia,serif" font-style="italic" font-size="32" fill="{fg}" opacity=".85">Kotoba Lab</text>
</svg>"""


def cover(p, cls=""):
    """記事の表紙(HTML)。カード・記事の頭・一覧のプレビューで使う。"""
    en, ja, hello, code, color, _ = LANGS[p["lang"]]
    word = str(p.get("phrase") or hello)
    n = len(word)
    f = 1 if n <= 5 else .8 if n <= 8 else .64 if n <= 12 else .5 if n <= 18 else .4
    lv = LEVELS.get(p.get("level"), "")
    return (f'<div class="cv cv{cover_variant(p)} {cls}" style="--c:{color};--f:{f}" aria-hidden="true">'
            f'<span class="cv-no">No.{POSTNO.get(p["slug"], 0):03d}<i>{esc(ja)}{(" / " + lv) if lv else ""}</i></span>'
            f'<span class="cv-w" lang="{esc(code or "en")}" dir="auto">{esc(word)}</span>'
            f'<span class="cv-mk">Kotoba Lab</span><span class="cv-band"><b>{en}</b></span></div>')


def lang_art(key, w=120):
    en, ja, hello, code, color, _ = LANGS[key]
    return f'<span class="l-ic" style="--c:{color}" aria-hidden="true"><span lang="{esc(code or "en")}">{esc(hello)}</span></span>'


# あいさつの標本(トップの大きな見本)。読みは各言語のあいさつ記事と合わせる
GREET = {
    "en": ("Hello", "ハロー", "", "やあ・こんにちは"),
    "ko": ("안녕하세요", "アンニョンハセヨ", "annyeonghaseyo", "こんにちは"),
    "zh": ("你好", "ニーハオ", "nǐ hǎo", "こんにちは"),
    "es": ("¡Hola!", "オラ", "", "こんにちは・やあ"),
    "fr": ("Bonjour", "ボンジュール", "", "こんにちは"),
    "de": ("Hallo", "ハロー", "", "やあ・こんにちは"),
    "it": ("Ciao", "チャオ", "", "やあ・じゃあね"),
    "hi": ("नमस्ते", "ナマステー", "namaste", "こんにちは・さようなら"),
    "ar": ("مرحبا", "マルハバ", "marḥaban", "こんにちは・やあ"),
    "ru": ("Привет", "プリヴェート", "privet", "やあ(親しい人に)"),
    "pt": ("Olá", "オラ", "", "こんにちは"),
}
# フッターの「またね」
BYE = [("en", "See you"), ("ko", "또 봐요"), ("zh", "再见"), ("es", "¡Hasta luego!"), ("fr", "À bientôt"), ("de", "Bis bald"),
       ("it", "A presto"), ("hi", "फिर मिलेंगे"), ("ar", "مع السلامة"), ("ru", "Пока"), ("pt", "Até logo")]


# ---------- ページの外枠 ----------
def css_v():
    return hashlib.md5(open(os.path.join(ROOT, "assets", "style.css"), "rb").read()).hexdigest()[:8]


LOGO = (f'<span class="logo-b" aria-hidden="true">あ<i>A</i></span><span class="logo-t"><span class="logo-ja">ことばラボ</span>'
        f'<span class="logo-en">Kotoba Lab</span></span>')


def header():
    return f"""<header class="site"><div class="in">
  <a class="logo" href="/" aria-label="{esc(SITE['name'])} トップへ">{LOGO}</a>
  <nav aria-label="メイン"><a href="/#langs">言語</a><a href="/#latest">記事</a><a href="/apps/">アプリ</a><a href="/apps/kurabe/">辞書</a><a href="/note/">ノート</a></nav>
</div><span class="rp" aria-hidden="true"></span></header>"""


def footer():
    langs = "".join(f'<li><a href="/lang/{k}/">{v[1]}<span class="en">{v[0].title()}</span></a></li>' for k, v in LANGS.items())
    sns = "".join(f'<li><a href="{esc(u)}" rel="noopener" target="_blank">{esc(n)}</a></li>' for n, u in SITE["sns"])
    bye = "".join(f'<span lang="{LANGS[k][3]}" style="--c:{LANGS[k][4]}">{esc(w)}</span>' for k, w in BYE)
    word = "".join(f'<span style="--i:{i}">{c}</span>' for i, c in enumerate("Kotoba Lab"))
    return f"""<footer class="site"><div class="in">
  <p class="f-bye" aria-label="またね">{bye}</p>
  <div class="f-grid">
  <div class="f-about"><p class="f-catch">{esc(SITE['catch'])}</p><p>{esc(SITE['tagline'])}</p><p class="small">例文の音声は、お使いのブラウザの読み上げ機能を使っています。端末によって声や発音が変わることがあります。</p></div>
  <div><h2>Languages</h2><ul class="f-list f-2">{langs}</ul></div>
  <div><h2>Apps</h2><ul class="f-list"><li><a href="/apps/">アプリ一覧</a></li><li><a href="/apps/kurabe/">11言語ことばくらべ(辞書)</a></li><li><a href="/note/">学習ノート</a></li><li><a href="/apps/words-en/">イラスト英単語4択クイズ</a></li><li><a href="/apps/illust-eitango/">イラストで覚える英単語アプリの比較</a></li></ul>
  <h2>Info</h2><ul class="f-list"><li><a href="/about/">このサイトについて</a></li><li><a href="/privacy/">プライバシーポリシー</a></li><li><a href="/feed.xml">RSS</a></li><li><a href="https://u-aim.com/">u-aim.com</a></li>{sns}</ul></div>
  </div>
  <a class="f-word" href="/" aria-label="{esc(SITE['name'])} トップへ"><span class="f-w" aria-hidden="true">{word}</span></a>
  <p class="copy"><span>&copy; {datetime.now(JST).year} {esc(SITE['name'])}</span><span>Made for grown-up learners · 大人の学び直しのために</span></p>
</div></footer>"""


SCRIPT = """<script>
(()=>{const NOVELTY=/^(Albert|Bad News|Bahh|Bells|Boing|Bubbles|Cellos|Eddy|Flo|Fred|Good News|Grandma|Grandpa|Jester|Junior|Kathy|Organ|Ralph|Reed|Rocko|Sandy|Shelley|Superstar|Trinoids|Whisper|Wobble|Zarvox)\\b/i;
const pickVoice=(vs,lang)=>{const p=lang.slice(0,2).toLowerCase();let best=null,bs=-1;for(const v of vs){const l=v.lang.replace('_','-').toLowerCase();if(!l.startsWith(p))continue;let s=0;if(l===lang.toLowerCase())s+=2;if(/google|natural|online|premium|enhanced/i.test(v.name))s+=3;if(NOVELTY.test(v.name))s-=10;if(s>bs){bs=s;best=v}}return bs>-5?best:null};
const S=window.speechSynthesis;let vs=[];const lv=()=>{vs=S?S.getVoices():[]};if(S){lv();S.onvoiceschanged=lv}else document.documentElement.classList.add('no-tts');
document.addEventListener('click',e=>{const b=e.target.closest('.say');if(b&&S){S.cancel();const u=new SpeechSynthesisUtterance(b.dataset.say.replace(/\\s*[(（][^)）]*[)）]/g,'')||b.dataset.say);u.lang=b.dataset.lang;const pv=pickVoice(vs.length?vs:S.getVoices(),u.lang);if(pv)u.voice=pv;try{const sv=localStorage.getItem('kq-vol');if(sv!==null)u.volume=+sv}catch(_){}u.rate=document.documentElement.classList.contains('slow')?.7:.95;b.classList.add('on');u.onend=u.onerror=()=>b.classList.remove('on');S.speak(u);return}
const q=e.target.closest('.aq-o button');if(q){const box=q.closest('.aq');if(box.classList.contains('done'))return;box.classList.add('done');q.classList.add(q.dataset.ok==='1'?'ok':'ng');box.querySelectorAll('button[data-ok="1"]').forEach(x=>x.classList.add('ok'));box.querySelector('.aq-e').hidden=false;return}
const s=e.target.closest('.slow-t');if(s){const on=document.documentElement.classList.toggle('slow');s.setAttribute('aria-pressed',on);try{localStorage.setItem('slow',on?'1':'')}catch(_){}}});
try{if(localStorage.getItem('slow')){document.documentElement.classList.add('slow');document.querySelectorAll('.slow-t').forEach(s=>s.setAttribute('aria-pressed','true'))}}catch(_){}
const h=document.querySelector('header.site');addEventListener('scroll',()=>h.classList.toggle('scrolled',scrollY>8),{passive:true});})();
</script>"""

# 見た目の動き(アプリのページでは読み込まない)。動きを減らす設定の人には動かさない
SITE_FX = """<script>
(()=>{const RM=matchMedia('(prefers-reduced-motion: reduce)').matches,D=document,H=D.documentElement;
/* 出てきたら表示 */
const io=new IntersectionObserver(es=>es.forEach(e=>{if(e.isIntersecting){e.target.classList.add('on');io.unobserve(e.target)}}),{rootMargin:'0px 0px -8% 0px'});
D.querySelectorAll('[data-r],.ap,.f-word,.cnt').forEach(el=>io.observe(el));
/* 数を数え上げる */
D.querySelectorAll('.cnt[data-n]').forEach(el=>{const n=+el.dataset.n,f=new Intl.NumberFormat('ja-JP');if(RM){el.textContent=f.format(n);return}
 const o=new IntersectionObserver(es=>{if(!es[0].isIntersecting)return;o.disconnect();const t0=performance.now();const tick=t=>{const k=Math.min(1,(t-t0)/1100);el.textContent=f.format(Math.round(n*(1-Math.pow(1-k,3))));if(k<1)requestAnimationFrame(tick)};requestAnimationFrame(tick)});o.observe(el)});
/* あいさつの標本 */
const sp=D.getElementById('spec');if(sp){const G=JSON.parse(D.getElementById('gdata').textContent);let i=0,auto=!RM,tm=0;
 const $=s=>sp.querySelector(s),tabs=[...sp.querySelectorAll('.sp-tab')];
 const show=(k,user)=>{i=(k+G.length)%G.length;const g=G[i];sp.style.setProperty('--c',g.c);
  const w=$('.sp-w');w.lang=g.l;w.dir=g.k==='ar'?'rtl':'auto';w.innerHTML='';[...g.w].forEach((ch,j)=>{const s=D.createElement('span');s.textContent=ch;s.style.setProperty('--j',j);w.appendChild(s)});
  if(['hi','ar','ko','zh'].includes(g.k)){w.innerHTML='';const s=D.createElement('span');s.textContent=g.w;s.style.setProperty('--j',0);w.appendChild(s)}
  w.style.fontSize='';const fw=w.clientWidth-parseFloat(getComputedStyle(w).paddingLeft);if(w.scrollWidth-parseFloat(getComputedStyle(w).paddingLeft)>fw)w.style.fontSize=(parseFloat(getComputedStyle(w).fontSize)*fw/(w.scrollWidth-parseFloat(getComputedStyle(w).paddingLeft))*.96)+'px';
  w.classList.remove('in');void w.offsetWidth;w.classList.add('in');
  $('.sp-no').textContent=String(i+1).padStart(2,'0');$('.sp-en').textContent=g.en;$('.sp-ja').textContent=g.ja;$('.sp-kana').textContent=g.r;$('.sp-ro').textContent=g.ro;$('.sp-m').textContent=g.m;
  $('.sp-n').textContent=g.n;const a=$('.sp-go');a.href='/lang/'+g.k+'/';$('.sp-gol').textContent=g.ja;
  const b=$('.sp-play');b.dataset.say=g.w;b.dataset.lang=g.l;b.setAttribute('aria-label','読み上げる: '+g.w);
  tabs.forEach((t,j)=>t.setAttribute('aria-selected',j===i));if(user){auto=false;clearTimeout(tm)}};
 const loop=()=>{if(!auto)return;tm=setTimeout(()=>{if(auto&&!D.hidden&&!sp.matches(':hover'))show(i+1);loop()},3400)};
 tabs.forEach((t,j)=>t.addEventListener('click',()=>show(j,true)));
 sp.addEventListener('keydown',e=>{if(e.key==='ArrowRight'||e.key==='ArrowLeft'){e.preventDefault();show(i+(e.key==='ArrowRight'?1:-1),true);tabs[i].focus()}});
 $('.sp-play').addEventListener('click',()=>{auto=false;clearTimeout(tm)});show(0);loop()}
/* 読んだ記事にしるし */
try{const m=JSON.parse(localStorage.getItem('k-read')||'{}');D.querySelectorAll('a[href^="/posts/"]').forEach(a=>{if(m[a.getAttribute('href').split('/')[2]])a.classList.add('is-read')})}catch(_){}
/* 新着の一覧: 指の位置に表紙を出す */
const lst=D.querySelector('.rows');if(lst&&matchMedia('(hover:hover) and (pointer:fine)').matches&&!RM){let x=0,y=0,cx=0,cy=0,run=false;
 const pv=D.createElement('div');pv.className='rv';lst.appendChild(pv);
 const step=()=>{cx+=(x-cx)*.18;cy+=(y-cy)*.18;pv.style.transform=`translate(${cx}px,${cy}px) rotate(${(x-cx)*.04}deg)`;if(run)requestAnimationFrame(step)};
 lst.addEventListener('pointermove',e=>{const r=lst.getBoundingClientRect();x=e.clientX-r.left+28;y=e.clientY-r.top-90});
 lst.querySelectorAll('.row').forEach(a=>a.addEventListener('pointerenter',()=>{pv.innerHTML=a.querySelector('.cv').outerHTML;pv.classList.add('on');if(!run){run=true;cx=x;cy=y;requestAnimationFrame(step)}}));
 lst.addEventListener('pointerleave',()=>{pv.classList.remove('on');run=false})}
/* 記事: 読んだ量と目次の現在地 */
const body=D.querySelector('.p-body');if(body&&D.querySelector('.post')){const rp=D.querySelector('.rp');rp.style.setProperty('--c',getComputedStyle(D.querySelector('.post')).getPropertyValue('--c'));
 const sl=(location.pathname.match(/\\/posts\\/([^/]+)/)||[])[1];let rd=false;
 const upd=()=>{const r=body.getBoundingClientRect(),t=Math.min(1,Math.max(0,(innerHeight*.35-r.top)/r.height));rp.style.setProperty('--p',t);
  if(!rd&&sl&&r.bottom<innerHeight*1.15){rd=true;try{const m=JSON.parse(localStorage.getItem('k-read'))||{};if(!m[sl]){const d=new Date();m[sl]=Math.floor((d-d.getTimezoneOffset()*6e4)/864e5);localStorage.setItem('k-read',JSON.stringify(m))}}catch(_){}}};addEventListener('scroll',upd,{passive:true});upd();
 const links=[...D.querySelectorAll('.toc a')];if(links.length){const hs=links.map(a=>D.getElementById(decodeURIComponent(a.hash.slice(1)))).filter(Boolean);let last=-2;
  const cur=()=>{let c=-1;hs.forEach((h,j)=>{if(h.getBoundingClientRect().top<innerHeight*.3)c=j});if(c!==last){last=c;links.forEach((a,j)=>a.classList.toggle('cur',j===c))}};addEventListener('scroll',cur,{passive:true});cur()}}
})();
</script>"""


FONTS = ("https://fonts.googleapis.com/css2?family=Fraunces:ital,opsz,wght@0,9..144,700;0,9..144,900;1,9..144,400"
         "&family=IBM+Plex+Mono:wght@400;500&family=Zen+Kaku+Gothic+New:wght@400;700;900&family=Zen+Old+Mincho:wght@900&display=swap")


def page(title, body, desc="", path="/", og_type="website", extra_head="", img=None, ads=True, fx=True):
    full = f"{title}｜{SITE['name']}" if title != SITE["name"] else f"{SITE['name']}｜{SITE['catch']}"
    url, d = SITE["url"] + path, desc or SITE["tagline"]
    ads = (f'<script async src="https://pagead2.googlesyndication.com/pagead/js/adsbygoogle.js?client={SITE["adsense"]}" crossorigin="anonymous"></script>\n'
           if SITE["adsense"] and ads else "")   # YouTube の動画を埋め込むページには広告を出さない(YouTube API の規約)
    og_img = f'<meta property="og:image" content="{esc(SITE["url"] + img)}">\n<meta name="twitter:card" content="summary_large_image">' if img else '<meta name="twitter:card" content="summary">'
    return f"""<!DOCTYPE html>
<html lang="ja">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>{esc(full)}</title>
<meta name="description" content="{esc(d)}">
<meta name="google-site-verification" content="je_pc231iBQYWUbg4uSlQ4kXUlQir4-WV-FEVbzVlks">
<link rel="canonical" href="{esc(url)}">
<meta property="og:title" content="{esc(full)}">
<meta property="og:description" content="{esc(d)}">
<meta property="og:type" content="{og_type}">
<meta property="og:url" content="{esc(url)}">
<meta property="og:site_name" content="{esc(SITE['name'])}">
{og_img}
<meta name="theme-color" content="{PAPER}">
<link rel="icon" href="/favicon.ico" sizes="32x32">
<link rel="icon" href="/img/favicon.svg" type="image/svg+xml">
<link rel="apple-touch-icon" href="/apple-touch-icon.png">
<link rel="alternate" type="application/rss+xml" title="{esc(SITE['name'])}" href="/feed.xml">
<link rel="preconnect" href="https://fonts.googleapis.com">
<link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
<link href="{FONTS}" rel="stylesheet">
<link rel="stylesheet" href="/assets/style.css?v={css_v()}">
<script>document.documentElement.classList.add('js')</script>
{ads}{extra_head}</head>
<body>
<a class="skip" href="#main">本文へ移動</a>
{header()}
<main id="main">
{body}
</main>
{footer() if fx else footer().replace('class="f-word"', 'class="f-word on"')}
{SCRIPT}{SITE_FX if fx else ""}
</body>
</html>
"""


def write(path, text):
    full = os.path.join(ROOT, path.strip("/"), "index.html") if not path.endswith((".html", ".xml", ".svg", ".txt")) else os.path.join(ROOT, path.strip("/"))
    os.makedirs(os.path.dirname(full), exist_ok=True)
    open(full, "w", encoding="utf-8").write(text)


def fmt_date(d):
    y, m, dd = d.split("-")
    return f"{int(y)}.{int(m):02d}.{int(dd):02d}"


def lang_label(key, link=True):
    ja, color = LANGS[key][1], LANGS[key][4]
    inner = f'<span class="lbl" style="--c:{color}">{ja}</span>'
    return f'<a class="lbl-a" href="/lang/{key}/">{inner}</a>' if link else inner


def card(p, big=False):
    lv = f'<span class="lv">{LEVELS[p["level"]]}</span>' if p.get("level") else ""
    return f"""<article class="card{' big' if big else ''}" data-r><a href="/posts/{esc(p['slug'])}/">
{cover(p)}
<div class="c-body"><p class="c-meta">{lang_label(p['lang'], False)}{lv}<time datetime="{p['date']}">{fmt_date(p['date'])}</time></p>
<h3>{esc(p['title'])}</h3>{f'<p class="c-desc">{esc(p["description"])}</p>' if big else ''}</div></a></article>"""


def grid(posts, first_big=False):
    return '<div class="grid">' + "".join(card(p, big=first_big and i == 0) for i, p in enumerate(posts)) + "</div>"


def rows(posts):
    """新着の一覧(行)。マウスでは指の位置に表紙が出る。"""
    out = []
    for p in posts:
        lv = f'<span class="lv">{LEVELS[p["level"]]}</span>' if p.get("level") else ""
        out.append(f'<li data-r><a class="row" href="/posts/{esc(p["slug"])}/" style="--c:{LANGS[p["lang"]][4]}">'
                   f'<span class="r-no">{POSTNO.get(p["slug"], 0):03d}</span>{cover(p, "r-cv")}'
                   f'<span class="r-m">{lang_label(p["lang"], False)}{lv}<time datetime="{p["date"]}">{fmt_date(p["date"])}</time></span>'
                   f'<span class="r-t">{esc(p["title"])}</span><span class="r-go" aria-hidden="true">→</span></a></li>')
    return '<ol class="rows">' + "".join(out) + "</ol>"


def pager(n, pages, base):
    if pages <= 1:
        return ""
    href = lambda i: base if i == 1 else f"{base}page/{i}/"
    items = "".join(f'<a class="{"cur" if i == n else ""}" href="{href(i)}"{" aria-current=\"page\"" if i == n else ""}>{i}</a>' for i in range(1, pages + 1))
    return f'<nav class="pager" aria-label="ページ">{items}</nav>'


def say_btn(text, code, label=None, cls="say"):
    return (f'<button class="{cls}" type="button" data-say="{esc(text)}" data-lang="{code}" aria-label="{esc(label or "読み上げる: " + text)}">'
            '<svg viewBox="0 0 24 24" aria-hidden="true"><path d="M4 9v6h4l5 4V5L8 9H4z"/><path d="M16 8.5a5 5 0 0 1 0 7M18.5 6a8.5 8.5 0 0 1 0 12" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round"/></svg></button>')


def nfmt(n):
    return f"{n:,}"


# ---------- アプリの案内(トップと /apps/ で共通) ----------
APPS = [
    ("letters", "01", "READ", "文字と音の表", "#7A5AC8", "その言語の文字とつづりの読み方を、音声と絵つきの表で。そのまま練習クイズもできます。", "項目"),
    ("phrases", "02", "SAY", "ひとことフレーズ", "#D2477A", "あいさつ、買い物、食事、困ったとき。旅先でそのまま使うひとことを、カナと音声つきで。相手に見せる画面にもなります。", "フレーズ"),
    ("words", "03", "CHOOSE", "単語イラスト4択クイズ", "#3D6AE0", "絵・意味・例文の3つの形で出題。覚えた単語は、忘れかける日に「きょうの復習」として出てきます。", "語"),
    ("flash", "04", "FLIP", "イラストフラッシュカード", "#D9822B", "絵を見て単語を思い出し、タップでめくって確かめる。覚えた単語は4択クイズと同期します。", "語"),
    ("listen", "05", "LISTEN", "例文聞き取りパズル", "#1F9A8A", "例文の音声を聞いて、聞こえた単語をカードから順に選び、文を組み立てます。ゆっくり再生つき。", "文"),
]


def _demo(slug, sets):
    """アプリの小さな見本(CSS で動く。中身は本物の単語データ)。"""
    en = {w["id"]: w for w in sets.get("en", [])}
    if slug == "letters":
        cs = (("ko", "한", "ハン"), ("ru", "Я", "ヤ"), ("hi", "क", "カ"), ("ar", "ب", "ブ"), ("zh", "mǎ", "3声"), ("es", "ñ", "ニャ"), ("fr", "eau", "オ"), ("de", "ö", "オ+エ"), ("en", "th", "θ"))
        return '<div class="dm dm-lt">' + "".join(f'<span style="--i:{i};--lc:{LANGS[k][4]}"><b lang="{LANGS[k][3]}">{g}</b><small>{r}</small></span>' for i, (k, g, r) in enumerate(cs)) + "</div>"
    if slug == "phrases":
        ps = [("fr", "toilet"), ("ko", "howmuch"), ("es", "check")]
        return '<div class="dm dm-ph">' + "".join(f'<p style="--i:{i};--lc:{LANGS[k][4]}"><small>{esc(PHRASES[k]["ja"][pid])}</small><b lang="{LANGS[k][3]}">{esc(PHRASES[k]["by"][pid][0])}</b><i>{esc(PHRASES[k]["by"][pid][2])}</i></p>' for i, (k, pid) in enumerate(ps)) + "</div>"
    if slug == "listen":
        w = en.get("coffee") or next(iter(en.values()))
        toks = re.findall(r"[\w']+|[^\w\s]", w.get("e", w["w"]))
        words = [t for t in toks if re.match(r"[\w']", t)]
        slots = "".join(f'<span class="dm-s" style="--i:{i}"><b>{esc(t)}</b></span>' for i, t in enumerate(words)) + '<span class="dm-p">.</span>'
        chips = "".join(f'<span class="dm-c" style="--i:{i}">{esc(t)}</span>' for i, t in sorted(enumerate(words), key=lambda x: hashlib.md5(x[1].encode()).hexdigest())) + '<span class="dm-c dm-x">tea</span>'
        return (f'<div class="dm dm-ls"><img src="/img/words/ex/coffee.svg" alt="" width="120" height="90" loading="lazy">'
                f'<p class="dm-bar"><span class="dm-play">▶</span><span class="dm-wave"><i></i><i></i><i></i><i></i><i></i><i></i><i></i></span></p>'
                f'<p class="dm-sent">{slots}</p><p class="dm-chips">{chips}</p><p class="dm-tr">{esc(w.get("t", ""))}</p></div>')
    if slug == "flash":
        w = en.get("cat") or next(iter(en.values()))
        return (f'<div class="dm dm-fc"><div class="dm-card"><div class="dm-f"><img src="/img/words/ex/cat.svg" alt="" width="120" height="90" loading="lazy"></div>'
                f'<div class="dm-b"><b>{esc(w["w"])}</b><span>{esc(w.get("ipa", ""))}</span><em>{esc(w["m"])}</em></div></div>'
                f'<p class="dm-acts"><span class="dm-ok">覚えた</span><span class="dm-nx">めくる</span></p></div>')
    w = en.get("dog") or next(iter(en.values()))
    opts = [(en[k]["m"] if k in en else k) for k in ("cat", "dog", "bird", "fish")]
    return (f'<div class="dm dm-qz"><p class="dm-q"><b>{esc(w["w"])}</b><span>{esc(w.get("ipa", ""))}</span></p>'
            f'<p class="dm-opts">' + "".join(f'<span class="{"dm-ok" if o == w["m"] else ""}">{esc(o)}</span>' for o in opts) + '</p></div>')


def app_panels(sets, h="h3", short=False):
    ks = sorted(sets, key=lambda k: list(LANGS).index(k))
    out = []
    for slug, no, en, title, color, desc, unit in APPS:
        n = sum(LETTER_N.values()) if slug == "letters" else len(PHRASES["en"]["ja"]) if slug == "phrases" else max(sum(1 for w in sets[k] if w.get("e")) for k in ks) if slug == "listen" else max(len(sets[k]) for k in ks)
        langs = "".join(f'<li><a href="/apps/{slug}-{k}/" style="--lc:{LANGS[k][4]}"><span class="ap-g" lang="{LANGS[k][3]}">{esc(GREET.get(k, (LANGS[k][2],))[0])}</span>'
                        f'<span class="ap-ln">{esc(LANGS[k][1])}</span></a></li>' for k in ks)
        out.append(f"""<article class="ap" style="--c:{color}" id="app-{slug}">
<div class="ap-demo" aria-hidden="true">{_demo(slug, sets)}</div>
<div class="ap-txt"><p class="ap-no"><span>{no}</span>{en}</p><{h}><a href="/apps/{slug}-en/">{title}</a></{h}><p class="ap-d">{desc}</p>
<p class="ap-stat"><span><b class="cnt" data-n="{len(ks)}">{len(ks)}</b>言語</span><span><b class="cnt" data-n="{n}">{nfmt(n)}</b>{unit}{'' if slug == 'letters' else 'ずつ'}</span><span>無料・登録なし</span></p>
{f'<p class="ap-go"><a href="/apps/#app-{slug}">言語を選んではじめる →</a></p>' if short else f'<p class="ap-lh">言語を選んではじめる</p><ul class="ap-langs">{langs}</ul>'}</div></article>""")
    en = {w["id"]: w for w in sets.get("en", [])}
    kd = "".join(f'<li style="--i:{i};--lc:{LANGS[k][4]}"><small>{LANGS[k][1]}</small><b lang="{LANGS[k][3]}">{esc(next(w["w"] for w in sets[k] if w["id"] == "cat"))}</b></li>' for i, k in enumerate(ks[:6]))
    out.append(f"""<article class="ap" style="--c:#C9A227" id="app-kurabe">
<div class="ap-demo" aria-hidden="true"><div class="dm dm-kb"><img src="/img/words/ex/cat.svg" alt="" width="120" height="90" loading="lazy"><ul>{kd}</ul></div></div>
<div class="ap-txt"><p class="ap-no"><span>06</span>COMPARE</p><{h}><a href="/apps/kurabe/">11言語ことばくらべ</a></{h}><p class="ap-d">1つのことばを{len(ks)}言語でならべて見る・聞く辞書です。日本語でも英語でも、外国語のつづりでも引けます。</p>
<p class="ap-stat"><span><b class="cnt" data-n="{len(ks)}">{len(ks)}</b>言語</span><span><b class="cnt" data-n="{len(en)}">{nfmt(len(en))}</b>語</span><span>無料・登録なし</span></p>
<p class="ap-go"><a href="/apps/kurabe/">辞書を開く →</a></p></div></article>""")
    return '<div class="aps">' + "".join(out) + "</div>"


def tape(sets, ids, offset=0):
    """単語の見本テープ(流れる)。タップで読み上げ。"""
    ks = [k for k in LANGS if k in sets]
    if not ks:
        return ""
    idx = {k: {w["id"]: w for w in sets[k]} for k in ks}
    items = []
    for i, wid in enumerate(ids):
        k = ks[(i + offset) % len(ks)]
        w = idx[k].get(wid)
        if not w:
            continue
        fn = re.sub(r"['’]", "", wid.lower()).replace(" ", "-")
        items.append(f'<button class="say tp" type="button" data-say="{esc(w["w"])}" data-lang="{LANGS[k][3]}" style="--c:{LANGS[k][4]}" aria-label="{esc(LANGS[k][1])}の「{esc(w["m"])}」を聞く: {esc(w["w"])}">'
                     f'<img src="/img/words/ex/{fn}.svg" alt="" width="64" height="48" loading="lazy"><span class="tp-w" lang="{LANGS[k][3]}">{esc(w["w"])}</span>'
                     f'<span class="tp-m">{esc(w["m"])}<i>{k.upper()}</i></span></button>')
    row = "".join(items)
    return f'<div class="tape{" rev" if offset % 2 else ""}"><div class="tp-in">{row}<span class="tp-dup" aria-hidden="true">{row.replace("<button ", "<button tabindex=\"-1\" ")}</span></div></div>'


# ---------- ページ ----------
def home(posts, n, pages):
    per = SITE["per_page"]
    chunk = posts[(n - 1) * per: n * per]
    import json
    if n == 1:
        counts = {k: sum(1 for p in posts if p["lang"] == k) for k in LANGS}
        nw = max((len(v) for v in WORDSETS.values()), default=0)
        gl = [k for k in LANGS if k in GREET]
        gdata = json.dumps([{"k": k, "w": GREET[k][0], "r": GREET[k][1], "ro": GREET[k][2], "m": GREET[k][3], "l": LANGS[k][3], "c": LANGS[k][4],
                             "ja": LANGS[k][1], "en": LANGS[k][0], "n": f"記事 {counts[k]}本" + (f" · 単語 {nfmt(len(WORDSETS[k]))}" if k in WORDSETS else "")} for k in gl],
                           ensure_ascii=False, separators=(",", ":"))
        g0 = gl[0]
        tabs = "".join(f'<button class="sp-tab" type="button" role="tab" aria-selected="{"true" if i == 0 else "false"}" style="--tc:{LANGS[k][4]}" title="{LANGS[k][1]}">{k.upper()}</button>' for i, k in enumerate(gl))
        spec = f"""<div class="spec" id="spec" style="--c:{LANGS[g0][4]}" tabindex="-1">
<p class="sp-top"><span>SPECIMEN <b class="sp-no">01</b>/{len(gl):02d}</span><span><b class="sp-en">{LANGS[g0][0]}</b> · <span class="sp-ja">{LANGS[g0][1]}</span></span></p>
<p class="sp-w in" lang="{LANGS[g0][3]}"><span style="--j:0">{esc(GREET[g0][0])}</span></p>
<div class="sp-foot"><button class="say sp-play" type="button" data-say="{esc(GREET[g0][0])}" data-lang="{LANGS[g0][3]}" aria-label="読み上げる: {esc(GREET[g0][0])}"><svg viewBox="0 0 24 24" aria-hidden="true"><path d="M8 5v14l11-7z"/></svg><span class="sp-eq" aria-hidden="true"><i></i><i></i><i></i><i></i><i></i></span></button>
<dl class="sp-dl"><div><dt>読み</dt><dd><span class="sp-kana">{GREET[g0][1]}</span> <span class="sp-ro">{GREET[g0][2]}</span></dd></div><div><dt>意味</dt><dd class="sp-m">{GREET[g0][3]}</dd></div></dl></div>
<div class="sp-tabs" role="tablist" aria-label="言語を選ぶ">{tabs}</div>
<a class="sp-go" href="/lang/{g0}/"><span class="sp-n">記事 {counts[g0]}本</span><span><span class="sp-gol">{LANGS[g0][1]}</span>の記事へ →</span></a>
<script type="application/json" id="gdata">{gdata}</script></div>"""
        langrows = "".join(
            f'<li data-r><div class="lr" style="--c:{v[4]}"><span class="lr-no">{i + 1:02d}</span>'
            f'<span class="lr-g" lang="{esc(v[3] or "en")}" dir="auto">{esc(GREET[k][0] if k in GREET else v[2])}</span>'
            f'<span class="lr-n"><a class="lr-a" href="/lang/{k}/">{v[1]}</a><small>{v[0].title()}</small></span>'
            f'<span class="lr-d">{esc(v[5])}</span>'
            f'<span class="lr-c"><b>{counts[k]}</b>本{"".join(f"<a href=\"/apps/{s}-{k}/\">{t}</a>" for s, t in (("letters", "文字と音"), ("phrases", "ひとこと"), ("words", "単語"))) if k in WORDSETS else ""}</span>'
            f'<span class="lr-go" aria-hidden="true">→</span></div></li>' for i, (k, v) in enumerate(LANGS.items()))
        ids1 = ["apple", "cat", "water", "coffee", "train", "book", "rain", "music", "flower", "bread", "dog", "moon"]
        ids2 = ["friend", "umbrella", "tea", "sun", "bird", "house", "tree", "night", "fish", "milk", "shoe", "mountain"]
        promise = [("理屈から。", "丸暗記ではなく、「なぜそう言うのか」を短く説明します。"),
                   ("声に出す。", "例文はタップすると音声で聞けます。ブラウザの読み上げ機能を使っています。"),
                   ("続けられる量で。", "1記事で覚えるのは、使える表現を数個だけ。"),
                   ("確かめてから書く。", "辞書・公的機関・信頼できる資料で確認し、記事の最後に参考にした情報をのせています。")]
        prom = "".join(f'<li data-r style="--i:{i}"><span class="pm-no">{i + 1}</span><h3>{esc(t)}</h3><p>{esc(d)}</p></li>' for i, (t, d) in enumerate(promise))
        wb = json.dumps({k: [LANGS[k][1], LANGS[k][4]] for k in WORDSETS}, ensure_ascii=False, separators=(",", ":"))
        top = f"""<div class="wb" id="wb" data-l="{esc(wb)}" hidden></div><section class="hero"><div class="in">
<p class="mast"><span>Language notebook for grown-ups</span><span>No.{len(posts):03d} · {fmt_date(posts[0]['date']) if posts else ''}</span><span>{len([k for k in LANGS if k != 'study'])} languages</span></p>
<div class="hero-g">
<div class="hero-txt"><h1 class="h-big"><span class="ln"><span>ことばは、</span></span><span class="ln"><span>大人になってからでも</span></span><span class="ln"><span><em class="hl">育つ。</em></span></span></h1>
<p class="lead">英語のやり直しも、はじめての韓国語やスペイン語も。大人の頭で、理屈から、ちゃんと続く形で。例文はタップすると、その場で音声が流れます。</p>
<p class="hero-cta"><a class="btn" href="#langs">言語を選んで始める<span aria-hidden="true">→</span></a><a class="btn-l" href="/apps/kurabe/">11言語の辞書を引く</a></p>
<p class="hero-stat"><span><b class="cnt" data-n="{len(WORDSETS)}">{len(WORDSETS)}</b>言語のアプリ</span><span><b class="cnt" data-n="{nw}">{nfmt(nw)}</b>語 × 言語ごと</span><span><b class="cnt" data-n="{len(posts)}">{len(posts)}</b>本の記事</span></p></div>
{spec}</div></div></section>
<section class="tapes" aria-label="単語の見本(タップで読み上げ)">{tape(WORDSETS, ids1, 0)}{tape(WORDSETS, ids2, 5)}</section>
<section class="sec in" id="langs"><div class="sec-h" data-r><p class="kicker"><span>01</span>Languages</p><h2>言語から選ぶ</h2><p class="sec-l">どの言語も、文字と音から順に進める「道すじ」つき。</p></div><ol class="lrs">{langrows}</ol></section>
<section class="sec in" id="latest"><div class="sec-h" data-r><p class="kicker"><span>02</span>Latest</p><h2>新しい記事</h2><p class="sec-l">毎日1本ずつ増えています。{'<a href="/feed.xml">RSS</a>' }</p></div>
{feature(chunk[0]) if chunk else ''}{rows(chunk[1:]) if len(chunk) > 1 else ''}{pager(n, pages, "/")}</section>
<section class="dark" id="apps"><div class="in"><div class="sec-h" data-r><p class="kicker"><span>03</span>Practice</p><h2>読んだら、手と耳で覚える。</h2><p class="sec-l">記事で出会ったことばを、5つのアプリと辞書で。記録はこの端末の中だけに残ります。</p></div>
{app_panels(WORDSETS, short=True) if WORDSETS else ''}</div></section>
<section class="sec in promise"><div class="sec-h" data-r><p class="kicker"><span>04</span>Our notes</p><h2>ことばラボの4つの約束</h2></div><ol class="pm">{prom}</ol></section>"""
        ld = {"@context": "https://schema.org", "@type": "WebSite", "name": SITE["name"], "alternateName": [SITE["logo"]], "url": SITE["url"] + "/"}
        return page(SITE["name"], top, path="/", extra_head=f'<script type="application/ld+json">{json.dumps(ld, ensure_ascii=False)}</script>\n').replace("</body>", app_js("core", "home") + "</body>")
    body = f"""<section class="l-head"><div class="in"><p class="crumb"><a href="/">ことばラボ</a><span>新着記事</span></p><p class="kicker">Latest · Page {n}</p><h1>新着記事 <span class="l-pg">{n}/{pages}</span></h1></div></section>
<section class="sec in">{rows(chunk) if chunk else '<p class="empty">記事を準備中です。</p>'}{pager(n, pages, "/")}</section>"""
    return page(f"新着記事 {n}ページ目", body, path=f"/page/{n}/")


def feature(p):
    lv = f'<span class="lv">{LEVELS[p["level"]]}</span>' if p.get("level") else ""
    return f"""<article class="feat" data-r style="--c:{LANGS[p['lang']][4]}"><a href="/posts/{esc(p['slug'])}/">{cover(p, "cv-xl")}
<div class="ft-b"><p class="c-meta"><span class="new">NEW</span>{lang_label(p['lang'], False)}{lv}<time datetime="{p['date']}">{fmt_date(p['date'])}</time></p>
<h3>{esc(p['title'])}</h3><p class="c-desc">{esc(p['description'])}</p><span class="ft-go">読む <span aria-hidden="true">→</span></span></div></a></article>"""


def app_strip(lang, sets, title=True):
    """記事の終わり・言語ページに出す、その言語のアプリ3つ。"""
    if lang not in sets:
        return ""
    en, ja, hello, code, color, _ = LANGS[lang]
    n = len(sets[lang])
    items = "".join(f'<a class="as-i" href="/apps/{slug}-{lang}/" style="--ac:{c}"><span class="as-no">{no}</span><b>{t}</b><small>{d}</small><span class="as-go" aria-hidden="true">→</span></a>'
                    for slug, no, _e, t, c, d, _u in APPS)
    return (f'<aside class="as" style="--c:{color}" data-r>' + (f'<p class="as-h"><span class="as-g" lang="{code}">{esc(GREET.get(lang, (hello,))[0])}</span>'
            f'<span>{ja}の単語 {nfmt(n)}語を、無料アプリで練習する</span></p>' if title else "") + f'<div class="as-l">{items}</div></aside>')


def app_cta(lang, sets):
    return app_strip(lang, sets)


def post_page(p, prev, nxt, related):
    en, ja, hello, code, color, _ = LANGS[p["lang"]]
    tags = "".join(f'<a href="/tags/{esc(t)}/">#{esc(t)}</a>' for t in p["tags"])
    toc = ""
    if len(p["toc"]) >= 3:
        toc = '<nav class="toc" aria-label="目次"><p>Contents</p><ol>' + "".join(f'<li><a href="#{esc(i)}"><span>{j + 1:02d}</span>{esc(t)}</a></li>' for j, (i, t) in enumerate(p["toc"])) + "</ol></nav>"
    srcs = ""
    if p["sources"]:
        srcs = '<section class="sources"><h2>参考にした情報</h2><ul>' + "".join(
            f'<li><a href="{esc(s["url"])}" rel="noopener" target="_blank">{esc(s["title"])}</a></li>' for s in p["sources"]) + "</ul></section>"
    has_say = 'class="say' in p["html"]
    slow = '<button class="slow-t" type="button" aria-pressed="false"><span class="sw" aria-hidden="true"></span>ゆっくり読み上げ</button>' if has_say else ""
    lv = f'<span class="lv">{LEVELS[p["level"]]}</span>' if p.get("level") else ""
    upd = f'<span>更新 <time datetime="{p["updated"]}">{fmt_date(p["updated"])}</time></span>' if p.get("updated") else ""
    mins = max(1, round(p["chars"] / 600))
    nphr = p["html"].count('class="say"')
    nav = '<nav class="pn" aria-label="前後の記事">' + (f'<a class="prev" href="/posts/{esc(prev["slug"])}/" style="--c:{LANGS[prev["lang"]][4]}"><small>← 前の記事</small>{esc(prev["title"])}</a>' if prev else "<span></span>") + \
          (f'<a class="next" href="/posts/{esc(nxt["slug"])}/" style="--c:{LANGS[nxt["lang"]][4]}"><small>次の記事 →</small>{esc(nxt["title"])}</a>' if nxt else "<span></span>") + "</nav>"
    rel = f'<section class="sec in related"><div class="sec-h"><p class="kicker"><span>+</span>Read next</p><h2>あわせて読みたい</h2></div>{grid(related)}</section>' if related else ""
    ld = {"@context": "https://schema.org", "@type": "Article", "headline": p["title"], "datePublished": p["date"],
          "dateModified": p.get("updated") or p["date"], "author": {"@type": "Organization", "name": SITE["author"]},
          "image": SITE["url"] + f"/img/posts/{p['slug']}.png", "inLanguage": "ja",
          "mainEntityOfPage": SITE["url"] + f"/posts/{p['slug']}/"}
    import json
    body = f"""<article class="post" style="--c:{color}">
<header class="p-head"><div class="in">
<p class="crumb"><a href="/">ことばラボ</a><a href="/lang/{p['lang']}/">{ja}</a><span>No.{POSTNO.get(p['slug'], 0):03d}</span></p>
<div class="ph-g"><div class="ph-t"><p class="c-meta">{lang_label(p['lang'])}{lv}<time datetime="{p['date']}">{fmt_date(p['date'])}</time>{upd}</p>
<h1>{esc(p['title'])}</h1><p class="p-lead">{esc(p['description'])}</p>
<p class="p-facts"><span><b>{mins}</b>分で読めます</span>{f'<span><b>{nphr}</b>個の例文を音声で</span>' if nphr else ''}<span><b>{len(p['sources'])}</b>件の資料で確認</span></p></div>
{cover(p, "cv-xl p-eye")}</div></div></header>
<div class="in p-wrap"><aside class="p-side">{toc}{slow}</aside><div class="p-body">{place_products(p)}</div></div>
<div class="in p-end">{app_strip(p['lang'], WORDSETS)}{srcs}<p class="p-tags">{tags}</p>{nav}</div></article>{rel}"""
    return page(p["title"], body, p["description"], f"/posts/{p['slug']}/", "article",
                f'<script type="application/ld+json">{json.dumps(ld, ensure_ascii=False)}</script>\n', img=f"/img/posts/{p['slug']}.png")


# ---------- 言語ページの「道すじ」と学習ノート ----------
def post_kind(p):
    """記事を道すじの段階に分ける(スラッグで決める)。当てはまらなければ None。"""
    for kind, rx in (("letters", r"pronunciation|alphabet|cyrillic|hangul|tones|letter-sounds|th-sound|consonants"), ("greet", r"greetings"), ("numbers", r"numbers"), ("self", r"self-intro|ask-repeat")):
        if re.search(rx, p["slug"]):
            return kind
    return None


def path_block(lang, posts):
    """はじめての人がどの順番で進めばよいかを7段階で見せる。進み具合は assets/app/path.js が端末の記録から出す。"""
    import json
    en, ja, hello, code, color, _ = LANGS[lang]
    words = WORDSETS[lang]
    at = {w["id"]: w for w in words}
    first = [i for i in FIRST100 if i in at]
    themes = {i for i in at if word_levels.theme_of(i, at[i]["p"]) == "tm"}
    ex = EXAMS[lang][0][2][0][0]
    np = len(PHRASES[lang]["ja"])
    ph = {s["id"]: s["p"] for s in PHRASES[lang]["scenes"]}
    n = nfmt(len(words))
    steps = [
        ("letters", LET_TITLE[lang].replace("の表", "を知る"), "まずは音から。表をながめて、10問の練習を何回か。", [(f"/apps/letters-{lang}/", "表と練習")], {"k": "letters", "n": LETTER_N[lang]}),
        ("greet", "あいさつを声に出す", "いちばんよく使うひとことを、カナと音声で。", [(f"/apps/phrases-{lang}/#s-greet", "あいさつとお礼のフレーズ")], {"k": "phr", "ids": ph["greet"] + ph["thanks"]}),
        ("first", "はじめの100語を覚える", "くらしと旅ですぐ使う単語だけを集めました。1回10語、10回で一周します。", [(f"/apps/words-{lang}/?book=x-first", "クイズで覚える"), (f"/apps/flash-{lang}/?book=x-first", "カードで覚える")], {"k": "words", "ids": first}),
        ("numbers", "数と時間を言う", "買い物、待ち合わせ、切符。数がわかると、できることが増えます。", [(f"/apps/words-{lang}/?book=t-tm", "数と時間の単語")], {"k": "words", "ids": sorted(i for j, i in enumerate(at) if i in themes and word_levels.level_of(i, at[i]["p"], j) == 1)}),
        ("self", "自分のことを話し、聞き返す", "名前と出身が言えて、聞き返せれば、会話が続きます。", [(f"/apps/phrases-{lang}/#s-self", "自己紹介のフレーズ"), (f"/apps/phrases-{lang}/#s-basic", "聞き返すフレーズ"), (f"/apps/phrases-{lang}/#kihon", "骨組みのことば")], {"k": "phr", "ids": ph["self"] + ph["basic"]}),
        ("listen", "文を耳で聞き取る", "覚えた100語の例文で、聞こえた単語を並べます。", [(f"/apps/listen-{lang}/?book=x-first", "はじめの100語の聞き取り")], {"k": "listen", "ids": first}),
        ("next", f"次の単語帳へ({ex})", f"全部で{n}語。覚えた単語は、忘れかけるころに「きょうの復習」に出てきます。", [(f"/apps/words-{lang}/?book=" + quote("x-" + ex), ex), (f"/apps/phrases-{lang}/", f"フレーズ{np}個")], {"k": "all", "n": 163 if lang == "en" else 326}),
    ]
    used, li = set(), ""
    for i, (kind, t, d, links, prog) in enumerate(steps):
        arts = sorted((p for p in posts if post_kind(p) == kind), key=lambda p: p["date"])
        used |= {p["slug"] for p in arts}
        a = "".join(f'<li><a href="/posts/{esc(p["slug"])}/"><small>記事</small>{esc(p["title"])}</a></li>' for p in arts)
        b = "".join(f'<a class="pt-b" href="{esc(u)}">{esc(x)} →</a>' for u, x in links)
        li += (f'<li class="pt" data-p="{esc(json.dumps(prog, ensure_ascii=False, separators=(",", ":")))}"><span class="pt-no">{i + 1}</span><div class="pt-m"><h3>{esc(t)}</h3><p>{esc(d)}</p>'
               f'{f"<ul class=\"pt-a\">{a}</ul>" if a else ""}<p class="pt-l">{b}</p></div><p class="pt-g" hidden></p></li>')
    return (f'<section class="in pts" style="--c:{color}" data-lang="{lang}"><div class="pt-h"><h2>{esc(ja)}の道すじ</h2><p>どこから始めてもかまいません。迷ったら、上から順に。進み具合はこの端末に残ります。</p><p class="pt-due" hidden></p></div><ol>{li}</ol></section>'), used


def note_page(posts):
    import json
    ks = [k for k in LANGS if k in WORDSETS]
    data = json.dumps({"langs": [[k, LANGS[k][1], LANGS[k][4], LETTER_N[k]] for k in ks], "nph": len(PHRASES["en"]["ja"]), "nw": len(WORDSETS["en"]), "first": FIRST100,
                       "posts": {p["slug"]: [p["title"], p["lang"]] for p in posts}}, ensure_ascii=False, separators=(",", ":")).replace("</", "<\\/")
    body = f"""<section class="l-head nt-h"><div class="in"><p class="crumb"><a href="/">ことばラボ</a><span>学習ノート</span></p><p class="kicker"><span>N</span>Notebook</p><h1>学習ノート</h1>
<p class="lh-lead">きょう復習する単語、続けた日、言語ごとの進み具合。全部のアプリの記録を、ここで1つに見られます。</p></div></section>
<section class="sec in nt"><div id="nt">{LOADING}</div></section>
<script type="application/json" id="ntd">{data}</script>"""
    return page("学習ノート", body, "ことばラボのアプリの記録をまとめて見るページ。きょうの復習、続けた日のカレンダー、11言語の進み具合、ほかの端末への引き継ぎ。登録なしで、記録はこの端末の中だけに残ります。", "/note/", fx=False).replace("</body>", app_js("core", "sync", "note") + "</body>")


STUDY_TOOLS = """<section class="sec in st-t"><div class="sec-h"><p class="kicker"><span>5</span>How to</p><h2>このサイトを使った、毎日の回し方</h2></div>
<ol class="st-l"><li><b>言語を1つ選ぶ</b><p>はじめての言語なら、文字と音から。<a href="/#langs">言語のページ</a>に、7段階の道すじがあります。</p></li>
<li><b>先に復習、あとから新しい10語</b><p><a href="/note/">学習ノート</a>を開くと、きょう思い出すとよい単語が出ています。それを片づけてから、新しい10語へ。</p></li>
<li><b>まず思い出してから、答えを見る</b><p>絵を見て、声に出してから、めくる。<a href="/apps/">フラッシュカード</a>は、そのためのアプリです。まちがえても、思い出そうとしたぶん残ります。</p></li>
<li><b>単語は文の中で会い直す</b><p>覚えた単語を、例文の<a href="/apps/">聞き取りパズル</a>でもう一度。耳で聞いて分かるところまでが1語です。</p></li>
<li><b>気になったら、くらべる</b><p><a href="/apps/kurabe/">11言語ことばくらべ</a>で引くと、ほかの言語との似ている形が見つかります。つながりがあると、忘れにくくなります。</p></li></ol></section>"""


def list_page(title, kicker, lead, posts, path, color=None, desc="", lang=None):
    style = f' style="--c:{color}"' if color else ""
    big = ""
    if lang:
        en, ja, hello, code, c, _ = LANGS[lang]
        g = GREET.get(lang, (hello, "", "", ""))
        big = (f'<p class="lh-g" lang="{esc(code or "en")}" dir="auto">{esc(g[0])}</p>'
               + (f'<p class="lh-r">{esc(g[1])}{(" · " + esc(g[2])) if g[2] else ""} — {esc(g[3])} {say_btn(g[0], code, cls="say sm")}</p>' if code else ""))
    crumb = f'<p class="crumb"><a href="/">ことばラボ</a><span>{esc(title)}</span></p>'
    url, path = path, path_block(lang, posts)[0] if lang and lang in WORDSETS else ""
    body = f"""<section class="l-head{' lh-lang' if lang else ''}"{style}><div class="in">{crumb}<p class="kicker">{esc(kicker)}</p>{big}<h1>{esc(title)}</h1><p class="lh-lead">{esc(lead)}</p>
<p class="lh-n"><b>{len(posts)}</b>本の記事</p></div></section>
{path or (STUDY_TOOLS if lang == "study" else "")}
<section class="sec in">{f'<div class="sec-h"><p class="kicker"><span>{len(posts)}</span>Articles</p><h2>{esc(LANGS[lang][1])}の記事</h2></div>' if path else ''}{grid(posts) if posts else '<p class="empty">この言語の記事はこれから増えていきます。</p>'}</section>
{f'<section class="in lh-apps lh-apps2">{app_strip(lang, WORDSETS)}</section>' if path else ''}"""
    out = page(title, body, desc or lead, url)
    return out.replace("</body>", app_js("core", "path") + "</body>") if path else out


def static_page(title, kicker, inner, desc, path):
    return page(title, f'<section class="l-head"><div class="in"><p class="crumb"><a href="/">ことばラボ</a><span>{esc(title)}</span></p><p class="kicker">{kicker}</p><h1>{esc(title)}</h1></div></section>'
                f'<article class="post static"><div class="in p-wrap"><div class="p-body">{inner}</div></div></article>', desc, path)


def not_found():
    words = "".join(f'<span lang="{LANGS[k][3]}" style="--c:{LANGS[k][4]};--i:{i}">{w}</span>' for i, (k, w) in enumerate(
        [("en", "Sorry?"), ("ko", "네?"), ("zh", "什么？"), ("fr", "Pardon ?"), ("es", "¿Cómo?"), ("de", "Wie bitte?")]))
    return page("ページが見つかりません", f'<section class="nf"><div class="in"><p class="kicker"><span>404</span>Lost in translation</p><p class="nf-w" aria-hidden="true">{words}</p>'
                f'<h1>ページが見つかりません</h1><p>アドレスが変わったか、ページがなくなったようです。</p><p class="hero-cta"><a class="btn" href="/">トップページへ戻る<span aria-hidden="true">→</span></a><a class="btn-l" href="/apps/">アプリを見る</a></p></div></section>', path="/404.html")
ABOUT = """<p>ことばラボは、大人になってから外国語を学び直す人のための読みものサイトです。英語のやり直しから、韓国語・中国語・スペイン語・フランス語・ドイツ語・イタリア語・ヒンディー語・アラビア語・ロシア語・ポルトガル語のはじめの一歩まで、毎日少しずつ記事を増やしています。</p>
<p>記事で読んだことは、<a href="/apps/">無料のアプリ</a>で練習できます。文字と音の表、旅のひとことフレーズ、イラストつきの単語クイズとカード、例文の聞き取り、<a href="/apps/kurabe/">11言語をならべた辞書</a>。覚えた単語は忘れかけるころに復習として出てきて、記録は<a href="/note/">学習ノート</a>で見られます(この端末の中だけに残ります)。</p>
<h2>大切にしていること</h2><ul><li><strong>理屈から。</strong>丸暗記ではなく、「なぜそう言うのか」を短く説明します。</li>
<li><strong>声に出す。</strong>例文はタップすると音声で聞けます(ブラウザの読み上げ機能を使っています)。</li>
<li><strong>続けられる量で。</strong>1記事で覚えるのは、使える表現を数個だけ。</li>
<li><strong>確かめてから書く。</strong>文法や表現は辞書・公的機関・信頼できる資料で確認し、記事の最後に参考にした情報をのせています。</li></ul>
<h2>運営</h2><p>u-aim.com が運営しています。同じグループのサイトに、FPS の設定を解説する <a href="https://aim.u-aim.com/">AIM UNIVERSITY</a>、宇宙や神話の読みもの <a href="https://spirit.u-aim.com/">Myon ミュオン</a> があります。</p>
<p class="small">記事の一部に、本や教材を紹介するアフィリエイトリンク(PR)を含みます。</p>"""

PRIVACY_YT = """<h2>YouTube の動画について</h2><p>「動画シーン聞き取り」アプリでは、YouTube の動画を YouTube API サービス(YouTube の埋め込みプレーヤー)で再生しています。動画を開くと、YouTube のプレーヤーが読み込まれ、YouTube(Google)が Cookie などを使ってお使いの端末の情報を集めることがあります。YouTube の利用には <a href="https://www.youtube.com/t/terms" rel="noopener" target="_blank">YouTube 利用規約</a> が適用され、集められた情報は <a href="https://policies.google.com/privacy" rel="noopener" target="_blank">Google プライバシーポリシー</a> にしたがって扱われます。当サイトがこのアプリで YouTube から個人の情報を受け取ったり保存したりすることはありません。YouTube に許可したアクセスは <a href="https://security.google.com/settings/security/permissions" rel="noopener" target="_blank">Google のセキュリティ設定</a> から取り消せます。なお、動画を埋め込んだページには広告を表示していません。</p>"""

PRIVACY = """<h2>アクセス解析・広告について</h2><p>当サイトでは、サイトの改善のためにアクセス解析ツールを使うことがあります。これらは Cookie を使って匿名のデータを集めることがあり、個人を特定するものではありません。Cookie はブラウザの設定で無効にできます。</p>
<p>当サイトは、第三者配信の広告サービス(Google AdSense)を利用しています。広告配信事業者は、ユーザーの興味に応じた広告を表示するために Cookie を使うことがあります。パーソナライズ広告は <a href="https://www.google.com/settings/ads" rel="noopener" target="_blank">広告設定</a> で無効にできます。</p>
<h2>アフィリエイトについて</h2><p>当サイトは、Amazonアソシエイト、楽天アフィリエイト、バリューコマースなどのアフィリエイトプログラムに参加しています。紹介リンク経由で商品が購入されると、当サイトに紹介料が入ることがあります。Amazonのアソシエイトとして、当サイトは適格販売により収入を得ています。</p>
<h2>学習の記録について</h2><p>単語アプリの習得の記録は、お使いのブラウザの中(localStorage)だけに保存され、当サイトのサーバーには送られません。「ほかの端末に引き継ぐ」で作るリンクには記録が入っていますが、これもリンクを開いたブラウザの中だけで読み込まれます。リンクを他人に送ると記録を見られるので、ご自身の端末どうしで使ってください。</p><h2>読み上げ機能について</h2><p>例文の音声は、お使いのブラウザに入っている読み上げ機能(Web Speech API)で再生しています。読み上げる文字が当サイトのサーバーに送られることはありません(ブラウザや OS によっては、その提供元の音声サービスを使う場合があります)。</p>
<h2>免責事項</h2><p>記事の内容はできるかぎり正確になるよう確かめていますが、その正確さを保証するものではありません。試験の制度や料金などは、必ず公式の情報をご確認ください。</p>"""


def feed(posts):
    items = "".join(f"""<item><title>{esc(p['title'])}</title><link>{SITE['url']}/posts/{p['slug']}/</link><guid>{SITE['url']}/posts/{p['slug']}/</guid>
<pubDate>{datetime.strptime(p['date'], '%Y-%m-%d').replace(hour=7, tzinfo=JST).strftime('%a, %d %b %Y %H:%M:%S %z')}</pubDate><description>{esc(p['description'])}</description></item>""" for p in posts[:20])
    return f"""<?xml version="1.0" encoding="UTF-8"?>
<rss version="2.0"><channel><title>{esc(SITE['name'])}</title><link>{SITE['url']}/</link><description>{esc(SITE['tagline'])}</description><language>ja</language>
{items}
</channel></rss>
"""


def sitemap(urls):
    body = "".join(f"<url><loc>{SITE['url']}{u}</loc>{f'<lastmod>{d}</lastmod>' if d else ''}</url>" for u, d in urls)
    return f'<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">{body}</urlset>\n'


def png_of(svg_path, png_path):
    """OGP 用の PNG(X や LINE は SVG を表示できない)。rsvg-convert があれば作る。"""
    if os.path.exists(png_path) and os.path.getmtime(png_path) >= os.path.getmtime(svg_path):
        return
    if shutil.which("rsvg-convert"):
        os.system(f'rsvg-convert -w 1200 -h 630 "{svg_path}" -o "{png_path}"')


# ---------- アプリ: 単語の四択クイズ ----------
POS = {"n": "名詞", "v": "動詞", "a": "形容詞", "d": "副詞など", "x": "表現"}
POS_S = {"n": "名", "v": "動", "a": "形", "d": "副", "x": "表現"}
WORD_APP_TITLE = {"en": "英単語", "ko": "韓国語の単語", "zh": "中国語の単語", "es": "スペイン語の単語",
                  "fr": "フランス語の単語", "de": "ドイツ語の単語", "it": "イタリア語の単語",
                  "hi": "ヒンディー語の単語", "ar": "アラビア語の単語", "ru": "ロシア語の単語", "pt": "ポルトガル語の単語"}


def load_wordsets():
    """data/words/<言語>.tsv を読む。1行 = ことば<TAB>発音記号<TAB>意味<TAB>品詞<TAB>例文<TAB>例文の訳<TAB>例文の中での形(発音・例文・形は省略可)。# で始まる行は説明。"""
    sets, d = {}, os.path.join(ROOT, "data", "words")
    if not os.path.isdir(d):
        return sets
    for fn in sorted(os.listdir(d)):
        key = fn[:-4]
        if not fn.endswith(".tsv") or key not in WORD_APP_TITLE:
            continue
        words, seen = [], set()
        for i, ln in enumerate(open(os.path.join(d, fn), encoding="utf-8"), 1):
            if not ln.strip() or ln.startswith("#"):
                continue
            parts = [c.strip() for c in ln.rstrip("\n").split("\t")] + [""] * 8
            w_, ipa, mean, pos, ex, ext, form, pic = parts[:8]
            if not w_ or not mean or pos not in POS:
                raise SystemExit(f"data/words/{fn} {i}行目: 「ことば<TAB>発音記号<TAB>意味<TAB>品詞(n/v/a/d)<TAB>例文<TAB>訳<TAB>形」の形にしてください")
            uid = pic or w_   # 単語の id(英語のキー)。同じ綴りで意味がちがう単語も区別できる
            if uid in seen:
                raise SystemExit(f"data/words/{fn} {i}行目: 「{uid}」が2回出てきます")
            seen.add(uid)
            x = {"id": uid, "w": w_, "m": mean, "p": pos, "k": uid}   # k: 例文の絵のキー(英語)
            if ipa:
                x["ipa"] = ipa
            if ex:
                x["e"], x["t"] = ex, ext
            if form:
                x["f"] = form
            words.append(x)
        if len(words) < 4:
            raise SystemExit(f"data/words/{fn}: 4語以上必要です")
        sets[key] = words
    return sets


# ---- 単語帳(試験のレベル別・テーマ別) ----
# レベルは tools/word_levels.py の目安(CEFR A1〜C1 を 1〜5 とした)。同じ単語が別の試験の単語帳に入ることもある。
_ACAD = {"an", "pl", "wx", "bd", "ab", "vb", "ad", "pc", "pp", "tm", "tr", "sc", "hm", "ps", "ss"}     # TOEFL
_IELTS = _ACAD | {"fd", "cl"}                                                                          # IELTS
_BIZ = {"vb", "ad", "ab", "pp", "pc", "tr", "hm", "sc", "tm", "fd", "cl", "ps", "wx", "bd"}            # TOEIC
EXAMS = {
    # 英語は日本で受ける人が多い順(英検→TOEIC→大学受験→TOEFL→IELTS)
    "en": [
        ("英検", "#E0533D", [("英検5級", "", "1a", None), ("英検4級", "", "1b", None), ("英検3級", "", {2}, None), ("英検準2級", "", {3}, None),
                            ("英検2級", "", "4a", None), ("英検準1級", "", "4b", None), ("英検1級", "", {5}, None)]),
        ("TOEIC L&R", "#7A4FC0", [("TOEIC 600点", "めざせ600点", {2, 3}, _BIZ), ("TOEIC 730点", "めざせ730点", {4}, _BIZ), ("TOEIC 860点", "めざせ860点", {5}, _BIZ)]),
        ("大学受験", "#13996A", [("大学受験 基礎", "教科書・共通テストレベル", {2}, None), ("大学受験 標準", "中堅大学レベル", {3}, None), ("大学受験 難関", "難関大学レベル", {4, 5}, None)]),
        ("TOEFL iBT", "#2468C8", [("TOEFL 3.5", "旧スコア60点前後", {3}, _ACAD), ("TOEFL 4.5", "旧スコア85点前後", {4}, _ACAD), ("TOEFL 5.5", "旧スコア105点前後", {5}, _ACAD)]),
        ("IELTS", "#C9622F", [("IELTS 6.0", "", {3}, _IELTS), ("IELTS 6.5", "", {4}, _IELTS), ("IELTS 7.0", "", {5}, _IELTS)]),
    ],
    "ko": [("TOPIK", "#2F7FD0", [("TOPIK 1級", "", {1}, None), ("TOPIK 2級", "", {2}, None), ("TOPIK 3級", "", {3}, None), ("TOPIK 4級", "", {4}, None), ("TOPIK 5・6級", "", {5}, None)])],
    "zh": [("HSK", "#D9443A", [("HSK 1級", "", {1}, None), ("HSK 2級", "", {2}, None), ("HSK 3級", "", {3}, None), ("HSK 4級", "", {4}, None), ("HSK 5級", "", {5}, None)])],
    "es": [("DELE", "#E0A21C", [("DELE A1", "", {1}, None), ("DELE A2", "", {2}, None), ("DELE B1", "", {3}, None), ("DELE B2", "", {4}, None), ("DELE C1", "", {5}, None)])],
    "fr": [("DELF・DALF", "#3D63C8", [("DELF A1", "", {1}, None), ("DELF A2", "", {2}, None), ("DELF B1", "", {3}, None), ("DELF B2", "", {4}, None), ("DALF C1", "", {5}, None)])],
    "de": [("Goethe-Zertifikat", "#3E8E4E", [("Goethe A1", "", {1}, None), ("Goethe A2", "", {2}, None), ("Goethe B1", "", {3}, None), ("Goethe B2", "", {4}, None), ("Goethe C1", "", {5}, None)])],
    "it": [("CILS", "#1E9A6E", [("CILS A1", "", {1}, None), ("CILS A2", "", {2}, None), ("CILS B1", "UNO", {3}, None), ("CILS B2", "DUE", {4}, None), ("CILS C1", "TRE", {5}, None)])],
    "hi": [("CEFRレベル", "#E06A1B", [("ヒンディー語 A1", "入門", {1}, None), ("ヒンディー語 A2", "初級", {2}, None), ("ヒンディー語 B1", "中級", {3}, None), ("ヒンディー語 B2", "中上級", {4}, None), ("ヒンディー語 C1", "上級", {5}, None)])],
    "ar": [("CEFRレベル", "#0E8A78", [("アラビア語 A1", "入門", {1}, None), ("アラビア語 A2", "初級", {2}, None), ("アラビア語 B1", "中級", {3}, None), ("アラビア語 B2", "中上級", {4}, None), ("アラビア語 C1", "上級", {5}, None)])],
    "ru": [("TORFL(ТРКИ)", "#2C6E9E", [("TORFL A1", "入門レベル", {1}, None), ("TORFL A2", "基礎レベル", {2}, None), ("TORFL B1", "ТРКИ-1", {3}, None), ("TORFL B2", "ТРКИ-2", {4}, None), ("TORFL C1", "ТРКИ-3", {5}, None)])],
    "pt": [("CAPLE", "#D2477A", [("CAPLE A1", "ACESSO", {1}, None), ("CAPLE A2", "CIPLE", {2}, None), ("CAPLE B1", "DEPLE", {3}, None), ("CAPLE B2", "DIPLE", {4}, None), ("CAPLE C1", "DAPLE", {5}, None)])],
}
THEME_COLOR = "#D98324"
THEME_ICON = {"an": "🐾", "pl": "🌿", "wx": "☀️", "tm": "🕒", "fd": "🍙", "bd": "💪", "pp": "👪", "hm": "🏠", "cl": "👕", "sc": "✏️",
              "tr": "🚃", "pc": "🏙️", "sp": "⚽", "ar": "🎵", "fa": "🐉", "ab": "💬", "ps": "🧭", "vb": "🏃", "ad": "✨", "ss": "🔬"}


# どの言語でも最初に開く単語帳。旅や自己紹介ですぐ使う語を、場面ごとに並べた(並びの順に出る)
FIRST100 = """hello sorry friend family mother father child man woman baby teacher doctor name
water bread rice egg milk tea coffee meat fish fruit vegetable apple breakfast lunch dinner
house room door school shop station hospital park city bathroom kitchen train bus car bike ticket
book phone money bag shoe clothes key chair bed umbrella dog cat flower tree sea mountain rain snow sun
today tomorrow yesterday now morning night day one two three four five
eat drink go come see listen speak read write buy walk sleep like help
big small hot cold good new cheap expensive beautiful easy busy""".split()


def _short(title, group):
    """一覧の丸い印に入れる短い名前(例: 英検3級→3級、TOEIC 600点→600点)。"""
    t = title.replace(group, "").strip()
    if t == title and " " in title:
        t = title.split(" ", 1)[1]
    return t or title


def make_books(key, words, en_words):
    """言語 key の単語帳。各単語帳は単語の番号(words の位置)のリストを持つ。"""
    info = {w["id"]: (w["p"], i) for i, w in enumerate(en_words)}
    meta = []
    for i, w in enumerate(words):
        pos, ei = info.get(w["id"], (w["p"], i))
        meta.append((word_levels.level_of(w["id"], pos, ei), word_levels.theme_of(w["id"], pos), ei))
        w["l"] = meta[-1][0]

    def pick(lv, themes):
        if isinstance(lv, str):   # "1a"/"1b" や "4a"/"4b": そのレベルを追加順で前半・後半に分ける
            n = int(lv[0])
            idx = [i for i, m in enumerate(meta) if m[0] == n and (themes is None or m[1] in themes)]
            half = (len(idx) + 1) // 2
            return idx[:half] if lv[1] == "a" else idx[half:]
        return [i for i, m in enumerate(meta) if m[0] in lv and (themes is None or m[1] in themes)]

    at = {w["id"]: i for i, w in enumerate(words)}
    groups = [{"g": "はじめの一歩", "c": "#15192A", "b": [{"id": "x-first", "t": "はじめの100語", "s": "くらしと旅ですぐ使う単語から", "k": "100", "ids": [at[i] for i in FIRST100 if i in at]}]}]
    for g, color, items in EXAMS.get(key, []):
        bs = []
        for j, (t, sub, lv, th) in enumerate(items):
            ids = pick(lv, th)
            if len(ids) >= 4:
                bs.append({"id": f"x-{t}", "t": t, "s": sub, "k": _short(t, g.split()[0]), "ids": ids})
        if bs:
            groups.append({"g": g, "c": color, "b": bs})
    tb = []
    for j, (code, name) in enumerate(word_levels.THEME_NAMES.items()):
        ids = [i for i, m in enumerate(meta) if m[1] == code]
        if len(ids) >= 4:
            tb.append({"id": "t-" + code, "t": name, "s": "", "k": THEME_ICON.get(code, "・"), "ids": ids})
    groups.append({"g": "テーマ別", "c": THEME_COLOR, "b": tb})
    return groups


# ---- 引き継ぎ(端末間の同期)。四択クイズ(kq-)・フラッシュカード(kf-)・聞き取りパズル(kl-)の記録をまとめて1つのリンクにする ----
# アプリの JS は assets/app/ にある(core=共通・復習の予定、sync=引き継ぎ、quiz / flash / listen / letters / dict / note)。
# 単語データは言語ごとに1つのファイル(/apps/data/<言語>.js)にして、4つのアプリで共有する。
def app_js(*names):
    """assets/app/<名前>.js と /apps/data/<言語>.js を読み込むタグ。中身が変わると ?v= が変わる。"""
    out = []
    for n in names:
        path = f"/apps/data/{n[5:]}.js" if n.startswith("data:") else f"/assets/app/{n}.js"
        h = hashlib.md5(open(os.path.join(ROOT, path.strip("/")), "rb").read()).hexdigest()[:8]
        out.append(f'<script defer src="{path}?v={h}"></script>')
    return "\n".join(out) + "\n"


def write_word_data(key, words, books):
    """/apps/data/<言語>.js。1語 = [id, ことば, 意味, 品詞, 発音, 例文, 訳, 形, レベル](後ろの空きは省く)"""
    import json
    rows = []
    for w in words:
        r = [w["id"], w["w"], w["m"], w["p"], w.get("ipa", ""), w.get("e", ""), w.get("t", ""), w.get("f", ""), w.get("l") or 0]
        while r and not r[-1]:
            r.pop()
        rows.append(r)
    en, ja, hello, code, color, _ = LANGS[key]
    d = {"lang": key, "tts": code, "name": ja, "pos": POS, "ps": POS_S, "books": books, "words": rows}
    p = os.path.join(ROOT, "apps", "data", f"{key}.js")
    os.makedirs(os.path.dirname(p), exist_ok=True)
    open(p, "w", encoding="utf-8").write("window.KW=" + json.dumps(d, ensure_ascii=False, separators=(",", ":")) + ";\n")


# ---------- 辞書(11言語ことばくらべ)のデータ ----------
def gloss_terms(m):
    """「切符・チケット」「(入場の)チケット」→ 検索に使う1語ずつ。"""
    m = re.sub(r"[(（][^)）]*[)）]", "", m)
    return [t for t in (x.strip(" 〜~…") for x in re.split(r"[・、,／/]", m)) if t]


# 図鑑ではカタカナが多い動物などを、漢字でも引けるようにする
KANJI = dict(x.split(":") for x in """チョウ:蝶 トンボ:蜻蛉 カエル:蛙 ヘビ:蛇 ネズミ:鼠 サル:猿 ウサギ:兎 クマ:熊 キツネ:狐 タヌキ:狸 オオカミ:狼 シカ:鹿 ゾウ:象 トラ:虎 ウマ:馬 ウシ:牛 ブタ:豚 ヒツジ:羊 ヤギ:山羊 ニワトリ:鶏 カメ:亀 クジラ:鯨 イルカ:海豚 サメ:鮫 タコ:蛸 イカ:烏賊 カニ:蟹 エビ:海老 アリ:蟻 ハチ:蜂 クモ:蜘蛛 カ:蚊 ハエ:蠅 セミ:蝉 ワニ:鰐 リス:栗鼠 カラス:烏 ハト:鳩 ツバメ:燕 スズメ:雀 フクロウ:梟 ワシ:鷲 タカ:鷹 ツル:鶴 アヒル:家鴨 バラ:薔薇 ユリ:百合 サクラ:桜 ヒマワリ:向日葵 マツ:松 タケ:竹 りんご:林檎 みかん:蜜柑 ぶどう:葡萄 いちご:苺 もも:桃 レモン:檸檬 にんじん:人参 じゃがいも:芋 たまねぎ:玉葱 きのこ:茸 とうがらし:唐辛子 かばん:鞄 くつ:靴 めがね:眼鏡 はさみ:鋏 いす:椅子 ほうき:箒 かぎ:鍵 くし:櫛 りゅう:竜 ドラゴン:竜 おいしい:美味しい きれい:綺麗 きれいな:綺麗な かわいい:可愛い うれしい:嬉しい たくさん:沢山 たくさんの:沢山 さびしい:寂しい おもしろい:面白い 楽しい:愉しい こわい:怖い ありがとう:有難う おはよう:お早う すごい:凄い やさしい:優しい ねむい:眠い かゆい:痒い まぶしい:眩しい うるさい:煩い ごはん:ご飯 パン:麺麭 コーヒー:珈琲 タバコ:煙草 ズボン:洋袴 ふとん:布団 ろうそく:蝋燭 ほこり:埃 ごみ:塵 あいさつ:挨拶 けんか:喧嘩 うそ:嘘 いす:椅子 めまい:眩暈 せき:咳 くしゃみ:嚏 あくび:欠伸 ひげ:髭 あご:顎 ひざ:膝 ひじ:肘 まゆ:眉 かかと:踵""".split())


KH_KS = ["en", "ko", "zh", "es", "fr", "de", "it", "hi", "ar", "ru", "pt"]


def load_kihon():
    """data/words/kihon.txt: be動詞・代名詞・前置詞など、絵にしにくい語。[(id, 意味, さがすことば, {言語: (ことば, 読み・主な形, ひとこと)})]"""
    p, out = os.path.join(ROOT, "data", "words", "kihon.txt"), []
    for ln in open(p, encoding="utf-8") if os.path.exists(p) else ():
        c = [x.strip() for x in ln.rstrip("\n").split(" | ")]
        if ln.startswith("#") or len(c) != 14:
            continue
        out.append((c[0], c[1], c[2], {k: tuple((c[3 + i].split("~") + ["", ""])[j].strip() for j in range(3)) for i, k in enumerate(KH_KS)}))
    return out


KIHON = load_kihon()


def kihon_say(t):
    """読み上げに使うのは、かっこと区切りを除いたことば"""
    return re.sub(r"\s*[/・]\s*", ", ", re.sub(r"\([^)]*\)|…|ـ", "", t)).strip()


def write_dict_data(sets):
    """/apps/data/x/: index.json(検索)、<番号>.json(50語ずつの11言語の対訳と例文)、forms.json(外国語から引くとき)。"""
    import json
    d = os.path.join(ROOT, "apps", "data", "x")
    os.makedirs(d, exist_ok=True)
    yp = os.path.join(ROOT, "data", "words", "yomi.tsv")
    yomi = dict(ln.rstrip("\n").split("\t") for ln in open(yp, encoding="utf-8")) if os.path.exists(yp) else {}
    ks = [k for k in LANGS if k in sets]
    by = {k: {w["id"]: w for w in sets[k]} for k in ks}
    index, ids = [], [w["id"] for w in sets["en"]]
    for w in sets["en"]:
        main = w["m"]
        terms = gloss_terms(main)
        n0 = len(terms)
        for k in ks[0:]:
            x = by[k].get(w["id"])
            for t in gloss_terms(x["m"]) if x else ():
                if t not in terms:
                    terms.append(t)
        extra = [t for t in terms[n0:]]
        ys = []
        for i, t in enumerate(terms):
            for y in [yomi.get(t, ""), KANJI.get(t, "")]:
                if y and y not in ys:
                    ys.append(y)
        index.append([w["id"], w["w"] if w["w"] != w["id"] else "", main, " ".join(extra), " ".join(ys), w.get("l") or 9, word_levels.theme_of(w["id"], w["p"]), w["p"]])
    # ひとことフレーズは単語のあとに続ける(id は p-<フレーズの id>)。絵はない
    syn = {"thanks": "感謝 サンキュー", "toilet": "お手洗い おてあらい", "howmuch": "値段 ねだん いくら", "sorry": "すみません 謝る ごめん", "excuse": "ちょっと", "check": "会計 かいけい", "help": "たすけて 緊急", "me": "わたし ぼく おれ 自分", "what": "なに なん", "who": "だれ 誰", "which": "どっち どちら", "there": "あれ それ", "here": "これ", "why": "どうして なんで", "yes": "ええ", "no": "ちがいます",
           "station": "えき", "delicious": "おいしい 美味しい", "expensive": "たかい", "night": "おやすみ", "morning": "おはよう", "doctor": "いしゃ", "police": "けいさつ", "photo": "しゃしん", "congrats": "おめでとうございます", "bye": "さよなら バイバイ", "cheers": "かんぱい", "water": "みず", "english": "えいご", "nice": "よろしく", "where": "どちら", "howlong": "どれくらい"}
    fsc = [(pid, s_["t"]) for s_ in PHRASES["en"]["scenes"] for pid in s_["p"]] if PHRASES else []
    for pid, st in fsc:
        ja_ = PHRASES["en"]["ja"][pid]
        index.append(["p-" + pid, PHRASES["en"]["by"][pid][0], ja_, st, syn.get(pid, ""), 1, "ph", "ph"])
    for kid, m_, s_, _c in KIHON:   # 骨組みのことば(id は k-〜)
        index.append(["k-" + kid, _c["en"][0], m_, "", s_, 1, "kh", "kh"])
    dump = lambda name, o: open(os.path.join(d, name), "w", encoding="utf-8").write(json.dumps(o, ensure_ascii=False, separators=(",", ":")))
    dump("index.json", {"n": 50, "langs": ks, "words": index})
    dump("forms.json", {k: [(by[k][i]["w"] + (" " + by[k][i].get("ipa", "") if k in ("ko", "zh", "ru", "hi", "ar") else "")) if i in by[k] else "" for i in ids]
                          + [re.sub(r"[?!¿¡？！؟]", "", PHRASES[k]["by"][pid][0]).strip() + (" " + re.sub(r"[?!]", "", PHRASES[k]["by"][pid][1]) if k in ("ko", "zh", "ru", "hi", "ar") else "") for pid, _s in fsc]
                          + [[x.strip() for part in (c_[k][0], c_[k][1] if k in ("ko", "zh", "ru", "hi", "ar") else "") for x in re.split(r"[/・…]", re.sub(r"\([^)]*\)", "", part)) if x.strip(" ـ-")] for _i, _m, _s, c_ in KIHON]
                       for k in ks if k != "en"})
    # infl.json: 活用した形 → 単語(例文に出てくる形 + data/words/infl.txt の不規則な形)
    infl, pos_ = {k: {} for k in ks}, {i: n for n, i in enumerate(ids)}
    bare = lambda t: re.sub(r"\s*\([^)]*\)", "", t).strip().lower()
    for k in ks:
        for i in ids:
            x = by[k].get(i)
            f_ = x and x.get("f")
            if f_ and k != "zh" and len(f_) > 1 and " " not in f_.strip() and f_.lower() not in bare(x["w"]).replace("'", " ").split():
                infl[k].setdefault(f_.lower(), []).append(pos_[i])
    ip = os.path.join(ROOT, "data", "words", "infl.txt")
    for ln in open(ip, encoding="utf-8") if os.path.exists(ip) else ():
        c_ = ln.rstrip("\n").split("|")
        if ln.startswith("#") or len(c_) < 3 or c_[0] not in ks:
            continue
        c_[1], _at, only = c_[1].partition("@")
        hit = [pos_[i] for i in ids if i in by[c_[0]] and bare(by[c_[0]][i]["w"]) == c_[1].lower()]
        hit += [len(ids) + len(fsc) + n for n, x in enumerate(KIHON) if c_[1].lower() in [y.strip().lower() for y in x[3][c_[0]][0].split("/")]]
        if only:
            hit = [n for n in hit if (ids[n] if n < len(ids) else "k-" + KIHON[n - len(ids) - len(fsc)][0]) in only.split(",")]
        for f_ in c_[2].split() if c_[0] != "ko" or " " not in c_[1] else [c_[2]]:
            v_ = infl[c_[0]].setdefault(f_.lower(), [])
            v_[:0] = [n for n in hit if n not in v_] or ([[c_[1], c_[3]]] if len(c_) > 3 and not hit else [])
    dump("infl.json", infl)
    rows = [[[x["w"], x.get("ipa", ""), x["m"], x.get("e", ""), x.get("t", "")] if (x := by[k].get(i)) else 0 for k in ks] for i in ids]
    rows += [[[PHRASES[k]["by"][pid][0], " ・ ".join(x for x in PHRASES[k]["by"][pid][1:3] if x), PHRASES[k]["ja"][pid], "", ""] for k in ks] for pid, _s in fsc]
    rows += [[[c_[k][0], c_[k][1], c_[k][2] or m_, "", ""] for k in ks] for _i, m_, _s, c_ in KIHON]
    for s in range(0, len(rows), 50):
        dump(f"{s // 50}.json", rows[s:s + 50])
    return len(ids)


LOADING = '<p class="q-load"><span>単語を読み込んでいます…</span></p><noscript>このアプリは JavaScript をオンにすると使えます。</noscript>'
# 四択クイズ: 読み込みに失敗したとき・遅いときに、待つ人へ伝える
LOAD_JS = """<script>(d=>{const L=()=>d.querySelector('.q-load'),ng=()=>{const e=L();if(e&&!e.querySelector('button'))e.innerHTML='単語を読み込めませんでした。電波のよい所で、もう一度お試しください。<button type="button" onclick="location.reload()">もう一度読み込む</button>'};
addEventListener('error',e=>{const s=e.target;if(s===window?/\\/assets\\/app\\//.test(e.filename):s.tagName==='SCRIPT'&&/\\/(apps\\/data|assets\\/app)\\//.test(s.src))ng()},true);
setTimeout(()=>{const e=L();if(e&&!e.querySelector('button'))(e.querySelector('span')||e).textContent='単語を読み込んでいます… 回線がゆっくりのようです。このままお待ちください。'},4000)})(document)</script>"""
# 四択クイズ: 単語データを読みながら、どこまで読めたかを棒で見せる。読めたら残りのスクリプトを順に動かす
PROG_JS = """<script>(async(S,T)=>{const d=document,add=s=>{const e=d.createElement('script');e.src=s;e.async=false;d.body.appendChild(e)},L=d.querySelector('.q-load');
try{const r=await fetch(S[0]);if(!r.ok||!r.body)throw 0;const g=r.body.getReader(),D=new TextDecoder();let t='',n=0,b=null;const t0=Date.now();
for(;;){const x=await g.read();if(x.done)break;n+=x.value.length;t+=D.decode(x.value,{stream:true});if(L&&!b&&Date.now()-t0>250){b=d.createElement('span');b.className='q-lb';b.innerHTML='<i></i>';L.appendChild(b)}if(b)b.firstChild.style.width=Math.min(100,n/T*100)+'%'}
t+=D.decode();const e=d.createElement('script');e.textContent=t;d.body.appendChild(e)}catch(_){add(S[0])}S.slice(1).forEach(add)})(%s,%d)</script>"""


def _exam_names(key):
    return [g for g, _c, _i in EXAMS.get(key, [])]


def _ld(*objs):
    import json
    return "".join(f'<script type="application/ld+json">{json.dumps(o, ensure_ascii=False)}</script>\n' for o in objs)


def _crumbs(*items):
    return {"@context": "https://schema.org", "@type": "BreadcrumbList", "itemListElement": [
        {"@type": "ListItem", "position": i + 1, "name": n, "item": SITE["url"] + u} for i, (n, u) in enumerate(items)]}


def _faq(qa):
    """見える Q&A(dl)と、同じ中身の FAQPage を返す。答えの HTML のタグは構造化データでは外す。"""
    html = "".join(f"<h3>{esc(q)}</h3><p>{a}</p>" for q, a in qa)
    ld = {"@context": "https://schema.org", "@type": "FAQPage", "mainEntity": [
        {"@type": "Question", "name": q, "acceptedAnswer": {"@type": "Answer", "text": re.sub(r"<[^>]+>", "", a)}} for q, a in qa]}
    return html, ld


def word_app_page(key, words, books=None):
    en, ja, hello, code, color, _ = LANGS[key]
    import json
    name = WORD_APP_TITLE[key]
    n = len(words)
    h1 = f"イラストで覚える{name} 4択クイズ"
    title = f"イラストで覚える{name}アプリ｜4択クイズ{nfmt(n)}語・無料"
    exams = _exam_names(key)
    ex_s = "・".join(exams)
    ex_txt = f"{ex_s}のレベル別やテーマ別の単語帳" if key in ("en",) or exams[:1] != ["CEFRレベル"] else "レベル別(A1〜C1)やテーマ別の単語帳"
    desc = (f"全{nfmt(n)}語にイラスト・例文・音声つき。{ex_txt}から、絵を見て4択で覚える無料の{'英' if key == 'en' else ja}単語アプリ。"
            "インストール・登録なし、1日に覚える語数の制限もありません。")
    first = [w for w in words if w.get("l") == 1][:120]   # 読み込み前と検索エンジン向けの見本。JS が動くと検索つきの一覧に置きかわる
    lists = "".join(f'<tr><th lang="{code}">{esc(w["w"])}<span class="v-ipa">{esc(w.get("ipa", ""))}</span></th><td>{esc(w["m"])}</td><td class="v-memo">{POS[w["p"]]}</td></tr>' for w in first)
    feats = [
        ("全単語にイラスト", f"{nfmt(n)}語のすべてに、例文の場面を描いた絵がついています。絵と一緒に覚えるので、単語の意味が場面ごと残ります。"),
        ("絵・意味・例文の3つの形で4択", "1つの単語が「絵で選ぶ」「意味を選ぶ」「例文に合う絵を選ぶ」の3つの形で、ばらばらの順番に出ます。"),
        ("忘れかけるころに「きょうの復習」", "まちがえた問題は少しあとにもう一度。習得済みの単語も、3日後、1週間後、16日後…と間をあけて復習に出てきます。"),
        ("音声と例文つき", "単語も例文も、タップで読み上げます(端末の読み上げ機能を使います)。発音記号もついています。"),
        ("試験・テーマ別の単語帳", f"{ex_txt}から選べます。" if exams else "テーマ別の単語帳から選べます。"),
        ("無料・登録なし・制限なし", "ブラウザで開くだけで使えます。1日に覚える語数の制限はなく、記録はこの端末に残り、ほかの端末にはリンクで引き継げます。"),
    ]
    feat_html = "<ul>" + "".join(f"<li><strong>{esc(t)}。</strong>{esc(d)}</li>" for t, d in feats) + "</ul>"
    qa = [
        (f"{name}のイラスト4択クイズは無料ですか？", f"はい。{nfmt(n)}語すべてを無料で使えます。会員登録やアプリのインストールはいりません。ページには広告が表示されます。"),
        ("スマホでも使えますか？", "はい。iPhone・Android・パソコンのブラウザで使えます。ホーム画面に追加しておくと、すぐに開けます。"),
        ("何語ずつ覚えますか？", "1回10語です。終わったら「次の10語へ」で続けられ、まちがえた単語だけをもう一度解くこともできます。1日に何回でも続けられます。"),
        ("覚えた単語は、いつ復習すればいいですか？", '習得済みになった単語は、3日後、1週間後、16日後、35日後…と間をあけて「きょうの復習」に出てきます。思い出せたら次はもっと先に、まちがえたら練習中に戻ります。全部の言語の復習は<a href="/note/">学習ノート</a>でまとめて見られます。間をあけると残りやすい理由は<a href="/posts/study-spacing/">こちらの記事</a>で説明しています。'),
    ]
    if key == "en":
        qa.insert(1, ("TANZAMのような、イラストで覚える英単語アプリを探しています。", 'ことばラボの4択クイズも、全単語にイラスト・例文・音声がついた英単語の練習アプリです。スマホアプリではなくブラウザで使う形で、無料で語数の制限がありません。くわしいちがいは<a href="/apps/illust-eitango/">TANZAMとことばラボのクイズのちがい</a>にまとめています。'))
    faq_html, faq_ld = _faq(qa)
    more = (f'<p>絵から単語を思い出す練習は<a href="/apps/flash-{key}/">イラストフラッシュカード</a>、例文を耳で聞き取る練習は<a href="/apps/listen-{key}/">例文聞き取りパズル</a>でできます。どちらも同じ{nfmt(n)}語で、覚えた記録はクイズと同期します。</p>')
    # ほかの練習へのリンクは、クイズの下に置く(始めるボタンを上に出すため)
    head_ = app_head("words", key, h1, f"{name}{nfmt(n)}語。全単語にイラスト・例文・音声つきで、{ex_txt}から選べます。1回10語を、絵・意味・例文の3つの形でランダムに出題します。")
    x_ = re.search(r'<p class="app-x">.*?</p>', head_).group(0)
    body = head_.replace(x_, "") + f"""
<section class="sec in quiz-app" style="--c:{color}"><div id="qa">{LOADING}</div>{LOAD_JS}{x_.replace('app-x', 'app-x q-ox')}
<div id="qlist"><details class="q-list"><summary>最初に覚える単語の一覧({len(first)}語)</summary><div class="vocab-wrap"><table class="vocab"><thead><tr><th>ことば</th><th>意味</th><th>品詞</th></tr></thead><tbody>{lists}</tbody></table></div></details></div></section>
<article class="post static app-about"><div class="in p-wrap"><div class="p-body">
<h2>イラストで覚える{esc(name)}クイズの特徴</h2>{feat_html}{more}
<h2>よくある質問</h2>{faq_html}</div></div></article>"""
    app_ld = {"@context": "https://schema.org", "@type": "WebApplication", "name": h1, "url": f"{SITE['url']}/apps/words-{key}/",
              "description": desc, "applicationCategory": "EducationalApplication", "operatingSystem": "Web ブラウザ(iPhone・Android・パソコン)",
              "browserRequirements": "JavaScript が必要", "inLanguage": "ja", "isAccessibleForFree": True,
              "offers": {"@type": "Offer", "price": "0", "priceCurrency": "JPY"},
              "featureList": [t for t, _d in feats], "educationalUse": "単語の暗記",
              "about": {"@type": "Language", "name": ja}, "publisher": {"@type": "Organization", "name": SITE["name"], "url": SITE["url"] + "/"}}
    qv = hashlib.md5(open(os.path.join(ROOT, "assets", "quiz.css"), "rb").read()).hexdigest()[:8]
    head = f'<link rel="stylesheet" href="/assets/quiz.css?v={qv}">\n' + _ld(app_ld, _crumbs(("ことばラボ", "/"), ("アプリ", "/apps/"), (h1, f"/apps/words-{key}/")), faq_ld)
    return page(title, body, desc, f"/apps/words-{key}/", fx=False, extra_head=head).replace("</body>", _prog_js(app_js("data:" + key, "core", "sync", "quiz")) + "</body>")


def _prog_js(tags):
    src = re.findall(r'src="([^"]+)"', tags)
    n = os.path.getsize(os.path.join(ROOT, src[0].split("?")[0].lstrip("/")))
    return "".join(f'<link rel="preload" as="script" href="{x}">' for x in src[1:]) + PROG_JS.replace("%s", str(src)).replace("%d", str(n))


ILLUST_DATE = "2026-12-14"   # TANZAM の内容を App Store・Google Play で確かめた日


def illust_page(sets):
    """「TANZAM のようにイラストで覚えたい」人向けの案内と、ちがいの表。TANZAM は他社のアプリなので、ストアの説明にある事実だけを書く。"""
    en = {w["id"]: w for w in sets.get("en", [])}
    n = len(sets.get("en", []))
    pics = "".join(f'<figure class="il-pic"><img src="/img/words/ex/{k}.svg" alt="{esc(en[k]["w"])}({esc(en[k]["m"])})の絵" width="160" height="120" loading="lazy">'
                   f'<figcaption><b lang="en">{esc(en[k]["w"])}</b>{esc(en[k]["m"])}</figcaption></figure>' for k in ("cat", "coffee", "umbrella", "train") if k in en)
    rows = [("使い方", "iPhone・Android のアプリ", "ブラウザで開くだけ(インストール不要)"),
            ("イラスト", "全単語にイラスト", f"全{nfmt(n)}語にイラスト(例文の場面の絵)"),
            ("例文・音声", "全単語に例文とネイティブ音声", "全単語に例文。音声は端末の読み上げ機能"),
            ("覚え方", "忘却曲線にそった自動の復習、赤シートの暗記モード、手書きの書き取り、聞き流し", "絵・意味・例文の3つの形の4択。まちがえた単語は少しあとにもう一度。習得済みは3日後・1週間後…と間をあけて復習"),
            ("単語帳", "TOEIC・英検・TOEFL・IELTS・大学受験・NGSL・NAWL など", "英検(5級〜1級)・TOEIC(600〜860点)・大学受験・TOEFL・IELTS・テーマ別"),
            ("料金", "基本無料(無料プランは新しい単語が1日10語まで)。有料の Pro プランで無制限", "無料。登録なし、語数の制限なし(ページに広告あり)"),
            ("英語以外", "英単語のアプリ", "韓国語・中国語・スペイン語など、同じ形で11言語")]
    table = ('<table><thead><tr><th></th><th>TANZAM</th><th>ことばラボの4択クイズ</th></tr></thead><tbody>'
             + "".join(f"<tr><th>{a}</th><td>{b}</td><td>{c}</td></tr>" for a, b, c in rows) + "</tbody></table>")
    qa = [("TANZAM とことばラボは関係がありますか？", "ありません。TANZAM は別の会社が提供しているアプリです。このページは、イラストで英単語を覚える方法を探している人のために、ことばラボがちがいをまとめたものです。"),
          ("ことばラボのイラスト英単語クイズは本当に無料ですか？", f"はい。{nfmt(n)}語すべてを無料で使えます。会員登録はいりません。運営はページに表示される広告でまかなっています。"),
          ("イラストは TANZAM と同じ絵ですか？", "いいえ。ことばラボの絵は、ことばラボの例文の場面に合わせて自分たちで用意したものです。"),
          ("スマホでも使えますか？", "はい。iPhone・Android・パソコンのブラウザで使えます。記録はその端末に残り、ほかの端末にはリンクで引き継げます。"),
          ("両方を使ってもいいですか？", "もちろんです。たとえば、アプリで覚えた単語を、ことばラボの4択で確かめるといった使い方もできます。")]
    faq_html, faq_ld = _faq(qa)
    inner = f"""<p class="small">TANZAM(タンザム)は別の会社が提供しているアプリで、ことばラボとは関係がありません。TANZAM の内容は、{fmt_date(ILLUST_DATE)}時点の <a href="https://apps.apple.com/jp/app/id1554699067" rel="noopener" target="_blank">App Store</a>・<a href="https://play.google.com/store/apps/details?id=com.tanzam" rel="noopener" target="_blank">Google Play</a> の説明をもとにしています。</p>
<p>TANZAM は、全単語にイラストと例文がついた英単語アプリです。「絵で英単語を覚えたい」という人に向いています。ことばラボにも、全{nfmt(n)}語にイラスト・例文・音声がついた<a href="/apps/words-en/">英単語の4択クイズ</a>があり、ブラウザで無料のまま使えます。ここでは2つのちがいを、表で並べます。</p>
<div class="il-pics">{pics}</div>
<h2>TANZAM とことばラボのクイズのちがい</h2>{table}
<h2>こんな人に合います</h2>
<ul><li><strong>TANZAM が合いそうな人。</strong>スマホのアプリで、赤シートの暗記モードや手書きの練習、聞き流しまで、ひとつで済ませたい人。</li>
<li><strong>ことばラボのクイズが合いそうな人。</strong>インストールや登録をせずに今すぐ試したい人、1日に何語でも進めたい人、4択でテンポよく確かめたい人、英語以外の言語も同じ形で覚えたい人。</li></ul>
<h2>ことばラボのイラスト英単語クイズの使い方</h2>
<ol><li><a href="/apps/words-en/">英単語4択クイズ</a>を開きます。</li>
<li>「単語帳」から、英検3級や TOEIC 600点など、目標に合うものを選びます。</li>
<li>「はじめる」を押すと、10語ずつ、絵・意味・例文の3つの形で出題されます。</li>
<li>絵から単語を思い出す練習は<a href="/apps/flash-en/">イラストフラッシュカード</a>、例文を耳で聞き取る練習は<a href="/apps/listen-en/">例文聞き取りパズル</a>でもできます。覚えた記録は同期します。</li></ol>
<p class="hero-cta"><a class="btn" href="/apps/words-en/">イラスト英単語クイズをはじめる<span aria-hidden="true">→</span></a></p>
<h2>よくある質問</h2>{faq_html}"""
    title = "TANZAMのようにイラストで覚える英単語アプリ｜無料の4択クイズ"
    h1 = "TANZAMのように、イラストで英単語を覚えたい人へ"
    desc = (f"全単語にイラストがつく英単語アプリ TANZAM(タンザム)と、ことばラボの無料イラスト英単語4択クイズのちがいを表で比べました。"
            f"ことばラボは全{nfmt(n)}語にイラスト・例文・音声つきで、ブラウザで使え、登録なし・語数の制限なしです。")
    path = "/apps/illust-eitango/"
    art = {"@context": "https://schema.org", "@type": "Article", "headline": h1, "description": desc, "datePublished": ILLUST_DATE, "dateModified": ILLUST_DATE,
           "inLanguage": "ja", "mainEntityOfPage": SITE["url"] + path, "author": {"@type": "Organization", "name": SITE["author"]},
           "publisher": {"@type": "Organization", "name": SITE["name"], "url": SITE["url"] + "/"}}
    body = (f'<section class="l-head"><div class="in"><p class="crumb"><a href="/">ことばラボ</a><a href="/apps/">アプリ</a><span>イラストで覚える英単語</span></p>'
            f'<p class="kicker">GUIDE · English</p><h1>{esc(h1)}</h1></div></section>'
            f'<article class="post static illust-guide"><div class="in p-wrap"><div class="p-body">{inner}</div></div></article>')
    head = _ld(art, _crumbs(("ことばラボ", "/"), ("アプリ", "/apps/"), ("イラストで覚える英単語", path)), faq_ld)
    return page(title, body, desc, path, extra_head=head)


def app_head(slug, key, title, desc):
    """アプリのページの頭。ほかの練習・ほかの言語へすぐ移れる。"""
    en, ja, hello, code, color, _ = LANGS[key]
    no, e = next((a[1], a[2]) for a in APPS if a[0] == slug)
    # スマホでは、説明の1文目だけを見せて、始めるボタンを近くする
    i_ = desc.find("。") + 1
    lead_ = f'{desc[:i_]}<span class="ah-m">{desc[i_:]}</span>' if 0 < i_ < len(desc) else desc
    others = "".join(f'<a href="/apps/{s}-{key}/"><span>{n}</span>{t} →</a>' for s, n, _e, t, *_ in APPS if s != slug)
    langs = "".join(f'<a href="/apps/{slug}-{k}/" style="--lc:{LANGS[k][4]}"{" aria-current=\"page\"" if k == key else ""} lang="{LANGS[k][3]}" title="{LANGS[k][1]}" aria-label="{LANGS[k][1]}">{k.upper()}{"<small lang=ja>" + LANGS[k][1] + "</small>" if slug == "words" else ""}</a>'
                    for k in LANGS if k in WORDSETS)
    return (f'<section class="l-head ah" style="--c:{color}"><div class="in"><p class="crumb"><a href="/">ことばラボ</a><a href="/apps/">アプリ</a><span>{esc(ja)}</span></p>'
            f'<div class="ah-g"><div><p class="kicker"><span>{no}</span>{e} · {en}</p><h1>{esc(title)}</h1><p class="lh-lead">{lead_}</p><p class="app-x">{others}</p></div>'
            f'<nav class="ah-langs" aria-label="ほかの言語で練習する">{langs}</nav></div></div></section>')


# ---------- アプリ: 文字と音の表 ----------
LET_TITLE = {"en": "英語のつづりと音の表", "ko": "ハングルの読み方の表", "zh": "中国語のピンインと声調の表", "es": "スペイン語の読み方の表", "fr": "フランス語の読み方の表",
             "de": "ドイツ語の読み方の表", "it": "イタリア語の読み方の表", "hi": "ヒンディー語(デーヴァナーガリー)文字表", "ar": "アラビア文字の一覧表", "ru": "ロシア語のキリル文字表", "pt": "ポルトガル語の読み方の表"}
LET_LEAD = {
    "en": "同じ文字でも、並び方で音が変わります。つづりと音の約束を先に知っておくと、はじめての単語も読めるようになります。",
    "ko": "ハングルは、子音と母音の部品を組み立てる文字です。部品の音がわかれば、意味を知らない単語も読めます。",
    "zh": "ピンインは、漢字の読みをローマ字で書いたもの。ローマ字読みとずれるところと、4つの声調をここでつかみます。",
    "es": "スペイン語は、つづりの約束さえ知れば、はじめて見る単語もほぼ正しく読めます。",
    "fr": "フランス語は「読まない文字」と「2文字で1つの音」がわかると、急に読めるようになります。",
    "de": "ドイツ語は、つづりと音がほぼ1対1。英語とずれるところだけ先に覚えましょう。",
    "it": "イタリア語は、ほぼローマ字読み。c と g の読み分けと、つまる音に気をつければ大丈夫です。",
    "hi": "横線の下にぶら下がるように書く文字です。子音の文字に「ア」がはじめから入っていて、ほかの母音は記号でつけ足します。",
    "ar": "右から左へ、つなげて書く28文字。点の数と位置で見分けます。",
    "ru": "33文字のうち、英語と同じように読めるのは一部だけ。形にだまされやすい文字を先に覚えましょう。",
    "pt": "ブラジルのポルトガル語の読み方です。語末の o と e、ti と di、r の音が、日本語のローマ字読みとずれます。",
}
_ART = {"es": r"^(el|la|los|las|un|una) ", "fr": r"^(le |la |les |l'|un |une )", "de": r"^(der|die|das) ", "it": r"^(il |lo |la |i |gli |le |l'|un |uno |una )", "pt": r"^(o|a|os|as|um|uma) ", "ar": r"^ال"}


def bare(key, w):
    return re.sub(_ART.get(key, r"^$"), "", w)


def _hangul_first(ch):
    c = ord(ch) - 0xAC00
    return (c // 588, (c % 588) // 28, c % 28) if 0 <= c < 11172 else None


def load_letters(key, words):
    """data/letters/<言語>.txt を読む。例の単語は、やさしい順(レベル→収録順)に当てはまるものを2つまで選ぶ。"""
    p = os.path.join(ROOT, "data", "letters", f"{key}.txt")
    if not os.path.exists(p):
        return []
    ix = {w["id"]: w for w in words}
    pool = sorted((w for w in words if w.get("e") and w.get("xi")), key=lambda w: (w.get("l") or 9, len(bare(key, w["w"])) > 9))
    pool = [w for w in pool if (w.get("l") or 9) <= 4]
    used, secs = {}, []

    def pick(test, n=2):
        c = [w for w in pool if test(w)][:40]
        c.sort(key=lambda w: (used.get(w["id"], 0), w.get("l") or 9))
        out = []
        for w in c:
            if len(out) < n and w["w"] not in [o["w"] for o in out]:
                out.append(w)
                used[w["id"]] = used.get(w["id"], 0) + 1
        return out

    for ln in open(p, encoding="utf-8"):
        ln = ln.rstrip("\n")
        if not ln.strip() or ln.startswith("#"):
            continue
        c = [x.strip() for x in ln.split(" | ")] if not ln.startswith("@") else None
        if c is None:
            a = [x.strip() for x in ln[1:].split("|")] + ["", ""]
            secs.append({"id": a[0], "t": a[1], "d": a[2], "items": []})
            continue
        c = [x.strip(" |") for x in c] + [""] * 6
        g, ro, kana, note, say, ex = c[:6]
        if ex == "-":
            exs = []
        elif ex.startswith("~"):
            rx = re.compile(ex[1:])
            exs = pick(lambda w: rx.search(bare(key, w["w"]).lower()))
        elif ex:
            miss = [i for i in ex.split(";") if i not in ix]
            if miss:
                raise SystemExit(f"data/letters/{key}.txt: {g} の例 {miss} は単語にありません")
            exs = [ix[i] for i in ex.split(";")][:3]
        elif key == "ko":
            hv = _hangul_first(g[0])
            vowel = secs[-1]["id"] in ("v", "d")
            test = (lambda w: any((_hangul_first(x) or (-1, -1))[1] == hv[1] for x in w["w"])) if vowel else (lambda w: (_hangul_first(w["w"][0]) or (-1,))[0] == hv[0])
            first = pick(lambda w: (_hangul_first(w["w"][0]) or (-1, -1))[1 if vowel else 0] == hv[1 if vowel else 0])
            exs = first if len(first) == 2 else pick(test)
        elif key == "zh":
            sy = g.split(" ")[0]
            alt = re.findall(r"\((\w+)\)", g)
            strip = lambda x: "".join(ch for ch in unicodedata.normalize("NFD", x.lower()) if unicodedata.category(ch) != "Mn" or ch == "\u0308")
            sy = unicodedata.normalize("NFD", sy)
            if secs[-1]["id"] == "i":
                exs = pick(lambda w: strip(w["ipa"]).startswith(sy) and (len(sy) > 1 or not (sy in "zcs" and strip(w["ipa"])[1:2] == "h")))
            else:
                # j q x y のあとの u は ü と読む。zh ch sh r z c s のあとの i は「イ」ではないので例にしない
                uu = sy.startswith("u\u0308")
                ini = "[jqxy]" if uu else "(?:[bpmfdtnlgkh]|[zcs]h?|r)" if sy in ("u", "uan", "un") else "[bpmdtnljqx]" if sy == "i" else "(?:[bpmfdtnlgkhjqxzcsrwy]h?)?"
                body_ = sy.replace("u\u0308", "(?:u\u0308|u)")
                rx = re.compile(ini + body_ + ("|[nl]" + sy if uu else "") + "".join("|" + a for a in alt))
                exs = pick(lambda w: any(rx.fullmatch(s) for s in re.split(r"[\s']", strip(w["ipa"]))) and len(w["w"]) <= 2)
        else:
            lo = g.split(" ")[-1].lower()
            exs = pick(lambda w: bare(key, w["w"]).lower().startswith(lo)) or pick(lambda w: lo in w["w"].lower())
        secs[-1]["items"].append({"g": g, "r": ro, "k": kana, "n": note, "s": say, "x": [[w["id"], w["w"], w["m"], w.get("ipa", "")] for w in exs]})
    return secs


def letters_page(key, words):
    import json
    secs = load_letters(key, words)
    en, ja, hello, code, color, _ = LANGS[key]
    n = sum(len(s["items"]) for s in secs)
    title, native = LET_TITLE[key], key in ("ko", "zh", "hi", "ar", "ru")
    out, k = [], 0
    for s in secs:
        cells = ""
        for it in s["items"]:
            ex = "".join(f'<span class="lt-x" lang="{code}">{esc(x[1])}</span>' for x in it["x"][:1])
            cells += (f'<li><button type="button" class="lt" data-i="{k}"><b lang="{code}"{" dir=\"auto\"" if key == "ar" else ""}>{esc(it["g"])}</b>'
                      f'<span class="lt-r">{esc(it["r"])}</span><span class="lt-k">{esc(it["k"])}</span>{ex}</button></li>')
            k += 1
        out.append(f'<section class="lt-sec" id="s-{esc(s["id"])}"><div class="lt-h"><h2>{esc(s["t"])}</h2><button type="button" class="lt-q" data-s="{esc(s["id"])}">この{str(len(s["items"])) + ("つ" if len(s["items"]) < 10 else "個")}で練習</button></div>'
                   f'<p class="lt-d">{esc(s["d"])}</p><ul class="lt-g{"" if native else " wide"}">{cells}</ul></section>')
    data = json.dumps({"lang": key, "tts": code, "name": ja, "secs": secs}, ensure_ascii=False, separators=(",", ":")).replace("</", "<\\/")
    arts = [p for p in ALL_POSTS if p["lang"] == key and re.search(r"pronunciation|alphabet|cyrillic|hangul|tones|letter-sounds|th-sound|consonants", p["slug"])]
    links = "".join(f'<li><a href="/posts/{esc(p["slug"])}/">{esc(p["title"])}</a></li>' for p in sorted(arts, key=lambda p: p["date"]))
    more = f'<section class="lt-more"><h2>くわしく読む</h2><ul>{links}</ul></section>' if links else ""
    desc = f"{ja}の文字と音を{n}項目の表にまとめました。タップで音声と例の単語が出て、そのまま読み方の練習クイズもできます。無料・登録なし。"
    body = app_head("letters", key, title, LET_LEAD[key]) + f"""
<section class="sec in lt-app" style="--c:{color}"><div id="lq" class="lt-quiz"></div><div id="lw"></div>
<nav class="lt-nav" aria-label="表の中の移動">{"".join(f'<a href="#s-{esc(s["id"])}">{esc(s["t"])}</a>' for s in secs)}</nav>
{"".join(out)}{more}<p class="small lt-note">カタカナは、おおよその目安です。実際の音は ▶ で確かめてください。音声は端末の読み上げ機能を使うため、{"文字1つだけでは実際の授業での読み方と少しちがって聞こえることがあります。" if native else "声や発音が端末によって変わることがあります。"}</p></section>
<script type="application/json" id="ltd">{data}</script>"""
    head = _ld(_crumbs(("ことばラボ", "/"), ("アプリ", "/apps/"), (title, f"/apps/letters-{key}/")))
    return page(f"{title}｜音声つき・練習クイズ", body, desc, f"/apps/letters-{key}/", fx=False, extra_head=head).replace("</body>", app_js("core", "letters") + "</body>")


# ---------- 辞書: 11言語ことばくらべ ----------
KURABE_TITLE = "11言語ことばくらべ"
# 並べるとわかる、ことばのつながり。(単語の id, 見出し, 言語の組 [(ラベル, [言語…])], 説明)
TALES = [
    ("tea", "お茶は「チャ」か「テ」", [("チャの仲間", ["zh", "ko", "hi", "ar", "ru", "pt"]), ("テの仲間", ["en", "es", "fr", "it", "de"])],
     "もとはどちらも中国のことばです。陸の道で伝わった地域は「チャ」、福建の港から船で伝わった地域は「テ」に近い音になりました。西ヨーロッパでポルトガル語だけがチャなのは、マカオとの取り引きで覚えたからだといわれます。日本語の「お茶」もチャの仲間です。"),
    ("nose", "「鼻」はみんな n で始まる", [("よく似た形", ["en", "de", "fr", "es", "pt", "it", "ru", "hi"]), ("別の系統", ["ko", "zh", "ar"])],
     "英語からヒンディー語まで似ているのは偶然ではありません。大昔の同じことばから分かれた「インド・ヨーロッパ語族」の親戚どうしだからです。体の部分や家族、数は、こうした昔の形が残りやすいところです。"),
    ("sugar", "砂糖の旅", [("sukkar に近い形", ["ar", "hi", "it", "de", "fr", "en", "ru"]), ("頭に a がつく", ["es", "pt"]), ("漢字の「糖」", ["zh", "ko"])],
     "インドの古いことばがもとで、多くはアラビア語の sukkar を通ってヨーロッパに広まりました。スペイン語とポルトガル語の頭の a は、アラビア語の「al-(その)」がくっついたまま入ったなごりです。"),
    ("pineapple", "パイナップルは「アナナス」", [("アナナスの仲間", ["fr", "it", "de", "ru", "ar", "hi"]), ("ちがう名前", ["en", "ko", "es", "pt", "zh"])],
     "南アメリカの先住民のことばがもとで、多くの言語では「アナナス」です。英語の pineapple は「松ぼっくり」を指すことばから、スペイン語の piña も同じく松ぼっくりに見立てた名前です。"),
    ("library", "図書館を分解する", [("漢字のことば", ["ko", "zh"]), ("biblio- の仲間", ["es", "pt", "fr", "it", "de", "ru"]), ("本＋場所", ["ar", "hi"])],
     "韓国語の도서관は「図書館」の漢字をハングルで読んだ形です。biblio- はギリシャ語の「本」。アラビア語は「書く」と同じ根 k-t-b から、ヒンディー語は「本(पुस्तक)」に「建物・場所」を表す部分をつけた形です。"),
    ("tomato", "トマトは「黄金のりんご」?", [("トマトの仲間", ["en", "ko", "es", "pt", "fr", "de", "hi", "ar"]), ("別の見立て", ["it", "ru", "zh"])],
     "もとはメキシコの先住民のことばです。イタリア語の pomodoro は「黄金のりんご」という意味で、ロシア語はそこから来ました。中国語の西红柿は「西の赤い柿」です。"),
]


def kurabe_page(sets):
    import json
    ks = [k for k in LANGS if k in sets]
    by = {k: {w["id"]: w for w in sets[k]} for k in ks}
    n = len(sets["en"])
    h = hashlib.md5()
    for f in sorted(os.listdir(os.path.join(ROOT, "apps", "data", "x"))):
        h.update(open(os.path.join(ROOT, "apps", "data", "x", f), "rb").read())
    themes = {"kh": "骨組みのことば", "ph": "ひとことフレーズ", **word_levels.THEME_NAMES}
    data = json.dumps({"v": h.hexdigest()[:8], "langs": [[k, LANGS[k][1], LANGS[k][3], LANGS[k][4]] for k in ks], "pos": {**POS, "ph": "フレーズ", "kh": "文法のことば"}, "themes": themes,
                       "first": [i for i in FIRST100 if i in by["en"]]}, ensure_ascii=False, separators=(",", ":"))
    chips = '<button type="button" data-t="first" aria-pressed="true">はじめの100語</button>' + "".join(f'<button type="button" data-t="{c}" aria-pressed="false">{THEME_ICON.get(c, "🧩" if c == "kh" else "🗣️")} {esc(t)}</button>' for c, t in themes.items())
    tales = ""
    for wid, t, groups, txt in TALES:
        g = "".join(f'<div class="kt-g"><p>{esc(lb)}</p><ul>' + "".join(f'<li style="--c:{LANGS[k][4]}"><small>{esc(LANGS[k][1])}</small><b lang="{LANGS[k][3]}">{esc(by[k][wid]["w"])}</b><span>{esc(by[k][wid].get("ipa", ""))}</span></li>' for k in ls) + "</ul></div>" for lb, ls in groups)
        tales += f'<article class="kt"><h3>{esc(t)}</h3><p class="kt-t">{esc(txt)}</p>{g}<a href="#{wid}" data-w="{wid}">11言語をならべて聞く →</a></article>'
    head_r = "".join(f"<th>{esc(LANGS[k][1])}</th>" for k in ks)
    rows_ = "".join(f'<tr><th>{esc(by["en"][i]["m"])}</th>' + "".join(f'<td lang="{LANGS[k][3]}">{esc(by[k][i]["w"])}</td>' if i in by[k] else "<td></td>" for k in ks) + "</tr>" for i in FIRST100 if i in by["en"])
    body = f"""<section class="l-head ah kb-h"><div class="in"><p class="crumb"><a href="/">ことばラボ</a><a href="/apps/">アプリ</a><span>{KURABE_TITLE}</span></p>
<p class="kicker"><span>{len(ks)}</span>Dictionary · {nfmt(n)} words</p><h1>{KURABE_TITLE}</h1><p class="lh-lead">1つのことばを、絵と一緒に{len(ks)}言語でならべて見る・聞く辞書です。{nfmt(n)}語。日本語でも英語でも、調べたい外国語のつづりでも引けます。</p>
<form class="kb-q" id="kf" role="search"><input type="search" id="kq" placeholder="例: ねこ、water、감사、merci" aria-label="ことばを探す" autocomplete="off" autocapitalize="off" spellcheck="false" enterkeyhint="search"><button type="submit">探す</button></form><button type="button" class="kb-rnd" id="kx">おまかせで1語</button></div></section>
<section class="sec in kb-app"><div id="kc" class="kb-c" hidden></div><div id="kt" class="kb-ts" role="group" aria-label="テーマで見る">{chips}</div><div id="kr">{LOADING}</div></section>
<section class="kb-tales"><div class="in"><h2>ならべると見えてくること</h2><div class="kt-w">{tales}</div></div></section>
<section class="sec in"><details class="q-list"><summary>はじめの100語を{len(ks)}言語の表で見る</summary><div class="vocab-wrap kb-tb" tabindex="0"><table class="vocab"><thead><tr><th>日本語</th>{head_r}</tr></thead><tbody>{rows_}</tbody></table></div></details>
<p class="small lt-note">訳語は、絵の場面に合う代表的な1語です。ほかの言い方があることもあります。音声は端末の読み上げ機能を使うので、その言語の声が入っていない端末では鳴らないことがあります。</p></section>
<script type="application/json" id="kbd">{data}</script>"""
    head = _ld(_crumbs(("ことばラボ", "/"), ("アプリ", "/apps/"), (KURABE_TITLE, "/apps/kurabe/")),
               {"@context": "https://schema.org", "@type": "WebApplication", "name": KURABE_TITLE, "url": SITE["url"] + "/apps/kurabe/", "applicationCategory": "EducationalApplication",
                "operatingSystem": "Web ブラウザ", "inLanguage": "ja", "isAccessibleForFree": True, "offers": {"@type": "Offer", "price": "0", "priceCurrency": "JPY"}})
    return page(f"{KURABE_TITLE}｜1つの単語を{len(ks)}言語で一度に調べる辞書", body, f"日本語や英語で1語を探すと、英語・韓国語・中国語・スペイン語・フランス語など{len(ks)}言語の言い方が絵と音声つきでならぶ無料の多言語辞書。{nfmt(n)}語。", "/apps/kurabe/", fx=False, extra_head=head).replace("</body>", app_js("core", "dict") + "</body>")


# ---------- アプリ: ひとことフレーズ ----------
def load_phrases():
    """data/phrases/: scenes.txt(場面と日本語)と <言語>.txt。→ {言語: {"scenes": [...], "ja": {id: 日本語}, "by": {id: [ことば, ローマ字, カナ, 補足]}}}"""
    d = os.path.join(ROOT, "data", "phrases")

    def lines(fn):
        for i, ln in enumerate(open(os.path.join(d, fn), encoding="utf-8"), 1):
            ln = ln.strip()
            if ln and not ln.startswith("#"):
                yield i, ln
    scenes, ja, hint = [], {}, {}
    for i, ln in lines("scenes.txt"):
        c = [x.strip() for x in ln.lstrip("@ ").split("|")]
        if ln.startswith("@"):
            scenes.append({"id": c[0], "t": c[1], "d": c[2], "p": []})
        else:
            scenes[-1]["p"].append(c[0])
            ja[c[0]], hint[c[0]] = c[1], c[2]
    out = {}
    for k in LANGS:
        if not os.path.exists(os.path.join(d, k + ".txt")):
            continue
        by = {}
        for i, ln in lines(k + ".txt"):
            c = [x.strip(" ") for x in ln.split("|")]
            if len(c) != 5 or not c[1] or not c[3]:
                raise SystemExit(f"data/phrases/{k}.txt {i}行目: 「id | ことば | ローマ字 | カタカナ | 補足」の形にしてください")
            t = re.sub(r"[.。]$", "", c[1])
            by[c[0]] = [t, c[2], c[3], re.sub(r"^(男性|女性)が言うとき[。]?", "", c[4])]
        miss = [i for i in ja if i not in by]
        if miss:
            raise SystemExit(f"data/phrases/{k}.txt: 足りない id: {miss}")
        out[k] = {"scenes": scenes, "ja": ja, "hint": hint, "by": by}
    return out


def phrases_title(key):
    return f"{LANGS[key][1]}のひとことフレーズ{len(PHRASES[key]['ja'])}"


def phrases_page(key):
    import json
    en, ja, hello, code, color, _ = LANGS[key]
    P = PHRASES[key]
    n = len(P["ja"])
    title = phrases_title(key)
    rtl = ' dir="rtl"' if key == "ar" else ""

    def line(pid, who=""):
        t, ro, ka, note = P["by"][pid]
        return (f'<div class="hk-l"{f" data-g=\"{who}\"" if who else ""}><button type="button" class="hk-s" data-say="{esc(t)}" aria-label="聞く: {esc(t)}"><i>▶</i></button>'
                f'<div class="hk-t">{f"<small class=\"hk-g\">{"女性が言うとき" if who == "f" else "男性が言うとき"}</small>" if who else ""}<b lang="{code}"{rtl}>{esc(t)}</b><span>{esc(ka)}</span>{f"<em>{esc(ro)}</em>" if ro else ""}</div></div>'), note
    secs = ""
    for s in P["scenes"]:
        li = ""
        for pid in s["p"]:
            two = pid + "-f" in P["by"]
            a, note = line(pid, "m" if two else "")
            if two:
                b, n2 = line(pid + "-f", "f")
                a, note = a + b, note or n2.replace("発音は同じ", "つづりはちがいますが、発音は同じです")
            hint = P["hint"][pid]
            li += (f'<li id="p-{pid}" data-p="{pid}"><div class="hk-j"><b>{esc(P["ja"][pid])}</b>{f"<small>{esc(hint)}</small>" if hint else ""}</div><div class="hk-b">{a}{f"<p class=\"hk-n\">{esc(note)}</p>" if note else ""}</div>'
                   f'<div class="hk-a"><button type="button" class="hk-w">相手に見せる</button><button type="button" class="hk-ok" aria-pressed="false">言えた</button></div></li>')
        secs += f'<section class="hk-sec" id="s-{s["id"]}"><h2>{esc(s["t"])}</h2><p class="lt-d">{esc(s["d"])}</p><ul class="hk">{li}</ul></section>'
    kh_ = [(m_, *c_[key]) for _i, m_, _s, c_ in KIHON]
    if key == "ko":   # 韓国語は助詞が骨組みなので、先に4つ足す
        kh_ = [("〜は", "은 / 는", "eun / neun", "子音で終わる語には 은、母音で終わる語には 는: 이름은(ireumeun)・저는(jeoneun)"),
               ("〜が", "이 / 가", "i / ga", "子音のあとは 이、母音のあとは 가: 물이(muri)・친구가(chinguga)"),
               ("〜を", "을 / 를", "eul / reul", "子音のあとは 을、母音のあとは 를: 밥을(babeul)・커피를(keopireul)。会話ではよく省く"),
               ("〜も", "도", "do", "どの語にもそのままつける: 저도(jeodo)=私も")] + kh_
    khr = "".join(f'<tr><th>{esc(m_)}</th><td><button class="say sm" type="button" data-say="{esc(kihon_say(a_))}" data-lang="{code}" aria-label="読み上げる">▶</button><b lang="{code}"{rtl}>{esc(a_)}</b>{f"<span>{esc(b_)}</span>" if b_ else ""}</td><td>{esc(n_)}</td></tr>' for m_, a_, b_, n_ in kh_)
    secs += (f'<section class="hk-sec" id="kihon"><h2>骨組みのことば</h2><p class="lt-d">「〜です」「私」「〜の」「〜から」など、絵にはしにくいけれど、どの文にも出てくる{len(kh_)}語です。一度に覚えなくて大丈夫。文の中で見かけるたびに、ここで確かめてください。</p>'
             f'<div class="vocab-wrap kh-w" tabindex="0"><table class="vocab kh"><tbody>{khr}</tbody></table></div><p class="small"><a href="/apps/kurabe/?t=kh">11言語でならべて見る →</a></p></section>')
    gender = any(i.endswith("-f") for i in P["by"])
    data = json.dumps({"lang": key, "tts": code, "name": ja, "n": n, "g": gender}, ensure_ascii=False)
    body = app_head("phrases", key, title, f"旅行や出会いの場面でそのまま使える{ja}のひとことを、カナと音声つきで。困ったときは「相手に見せる」で大きく表示して、相手に見せられます。") + f"""
<section class="sec in lt-app hk-app" style="--c:{color}"><div id="pq" class="hk-q"></div>
<nav class="lt-nav" aria-label="場面を選ぶ">{"".join(f'<a href="#s-{s["id"]}">{esc(s["t"])}</a>' for s in P["scenes"])}<a href="#kihon">骨組みのことば</a></nav>
{secs}<p class="small lt-note">カタカナは、おおよその目安です。音声は端末の読み上げ機能を使うため、電波のない場所では声が出ないことがあります。緊急の電話番号や決まりごとは変わることがあるので、旅の前に確かめてください。</p></section>
<script type="application/json" id="phd">{data}</script>"""
    head = _ld(_crumbs(("ことばラボ", "/"), ("アプリ", "/apps/"), (title, f"/apps/phrases-{key}/")))
    return page(f"{title}｜カナ・音声つき、見せて使える", body, f"{ja}の旅行・日常フレーズ{n}個を、カタカナ読みと音声つきで。あいさつ、買い物、レストラン、駅、ホテル、困ったとき。スマホの画面を見せて使え、かくして覚える練習もできます。", f"/apps/phrases-{key}/", fx=False, extra_head=head).replace("</body>", app_js("core", "phrases") + "</body>")


# ---------- アプリ: 単語イラストのフラッシュカード ----------
# 四択クイズと同じ単語・同じイラスト(img/words/ex/)を使う。記録は kf-<言語> に別に保存(クイズの習得済みとは別)。
def flash_title(key):
    return f"{WORD_APP_TITLE[key]}イラストフラッシュカード"


def flash_app_page(key, words, books=None):
    en, ja, hello, code, color, _ = LANGS[key]
    import json
    name = WORD_APP_TITLE[key]
    title = flash_title(key)
    n = sum(1 for w in words if w.get("xi"))
    body = app_head("flash", key, title, f"基本の{name}{n}語を、イラストのカードで覚えます。絵を見て思い出し、めくって答えを確かめるだけ。発音の音声と例文つきです。") + f"""
<section class="sec in quiz-app fc-app" style="--c:{color}"><div id="fa">{LOADING}</div></section>"""
    return page(title, body, f"基本の{name}{n}語をイラストのフラッシュカードで覚える無料アプリ。絵を見て思い出し、めくって確かめるだけ。音声と例文つきで、覚えた/まだを記録できます。", f"/apps/flash-{key}/", fx=False).replace("</body>", app_js("data:" + key, "core", "sync", "flash") + "</body>")


# ---------- アプリ: 例文の聞き取りパズル ----------
# 四択クイズと同じ単語の例文を読み上げ、文の単語をすべて穴にして、カードから順に選んで組み立てる。記録は kl-<言語>(id → 1〜3 の星。3 = 全部1回で聞き取れた)
def listen_title(key):
    return f"{LANGS[key][1]}の例文聞き取りパズル"


def listen_app_page(key, words, books=None):
    en, ja, hello, code, color, _ = LANGS[key]
    import json
    title = listen_title(key)
    n = sum(1 for w in words if w.get("e"))
    body = app_head("listen", key, title, f"{ja}の例文{n}文を聞いて、聞こえた単語をカードから順番に選び、文を組み立てる聞き取り練習です。イラストつき、ゆっくり再生もできます。") + f"""
<section class="sec in quiz-app fc-app ls-app" style="--c:{color}"><div id="la">{LOADING}</div></section>"""
    return page(title, body, f"{ja}の例文{n}文を聞いて、聞こえた単語をカードで並べて文を組み立てる無料の聞き取り練習アプリ。イラストとゆっくり再生つき、聞き取れた文を記録できます。", f"/apps/listen-{key}/", fx=False).replace("</body>", app_js("data:" + key, "core", "sync", "listen") + "</body>")


SCENE_JS = r"""<script>
(()=>{const D=JSON.parse(document.getElementById('vdata').textContent);const V=D.videos,KEY='kv-'+D.lang;
const $=s=>document.querySelector(s),app=$('#va');
const esc=s=>String(s).replace(/[&<>"]/g,c=>({'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;'}[c]));
const get=(k,d)=>{try{const v=localStorage.getItem(k);return v===null?d:JSON.parse(v)}catch(_){return d}},put=(k,v)=>{try{localStorage.setItem(k,JSON.stringify(v))}catch(_){}};
let rec=get(KEY,{})||{};const sk=(v,i)=>v.yt+':'+i,best=(v,i)=>rec[sk(v,i)]||0,save=()=>put(KEY,rec);
const vOk=v=>v.scenes.filter((_,i)=>best(v,i)>=3).length,vTried=v=>v.scenes.some((_,i)=>best(v,i)>0);
let opt=Object.assign({nb:'2'},get('kv-opt',{}));
let bad=new Set(get('kv-bad',[])||[]);
const shuf=a=>{a=a.slice();for(let i=a.length-1;i>0;i--){const j=Math.random()*(i+1)|0;[a[i],a[j]]=[a[j],a[i]]}return a};
let VOL=1;try{const s=localStorage.getItem('kq-vol');if(s!==null)VOL=Math.min(1,Math.max(0,+s))}catch(_){}
const setVol=v=>{VOL=v;try{localStorage.setItem('kq-vol',String(v))}catch(_){};document.querySelectorAll('.q-vol output').forEach(o=>{o.textContent=Math.round(v*100)});if(pl&&pl.setVolume)pl.setVolume(Math.round(v*100))};
const volUI=()=>`<label class="q-vol"><span aria-hidden="true">🔈</span><input type="range" min="0" max="1" step="0.05" value="${VOL}" aria-label="音量"><span aria-hidden="true">🔊</span><output>${Math.round(VOL*100)}</output></label>`;
/* YouTube の公式埋め込みプレーヤー(IFrame Player API)。読み込むのは動画を選んだときだけ */
let apiP=null;const api=()=>apiP||(apiP=new Promise((ok,ng)=>{if(window.YT&&YT.Player)return ok();const prev=window.onYouTubeIframeAPIReady;window.onYouTubeIframeAPIReady=()=>{if(prev)prev();ok()};
 const s=document.createElement('script');s.src='https://www.youtube.com/iframe_api';s.onerror=()=>{apiP=null;ng()};document.head.appendChild(s)}));
let pl=null,plVid=null,tick=null,stopAt=null,want=null,plReady=null,waitT=null;
const PLAY=1;
function mkPlayer(v){return new Promise((ok,ng)=>{const box=app.querySelector('.vs-yt');box.innerHTML='<div id="vs-yt"></div>';plVid=v.yt;
 pl=new YT.Player('vs-yt',{host:'https://www.youtube-nocookie.com',videoId:v.yt,width:'100%',height:'100%',
  playerVars:{playsinline:1,rel:0,cc_load_policy:0,iv_load_policy:3,start:Math.floor(v.scenes[0].s)},
  events:{onReady:()=>{try{pl.setVolume(Math.round(VOL*100))}catch(_){}ok()},onError:e=>{if([2,5,100,101,150].includes(e.data))broken(v,e.data);ng()},
   onStateChange:e=>{if(e.data===PLAY){clearTimeout(waitT);hint(false);loop()}}}})})}
function loop(){clearInterval(tick);if(stopAt==null)return;tick=setInterval(()=>{let t=0;try{t=pl.getCurrentTime()}catch(_){return}
 if(t>=stopAt-.04){try{pl.pauseVideo()}catch(_){}clearInterval(tick);stopAt=null;const b=app.querySelector('.vs-play .on');if(b)b.classList.remove('on')}},40)}
function hint(on){const h=app.querySelector('.vs-hint');if(h)h.hidden=!on}
/* s〜e だけ再生する。rate=ゆっくり再生の速さ */
async function play(s,e,rate,btn){if(!pl||!plReady)return;await plReady;try{pl.setPlaybackRate(rate||1)}catch(_){}
 app.querySelectorAll('.vs-play button').forEach(b=>b.classList.toggle('on',b===btn));
 stopAt=e;try{pl.seekTo(Math.max(0,s-.05),true);pl.playVideo()}catch(_){}loop();clearTimeout(waitT);waitT=setTimeout(()=>{try{if(pl.getPlayerState()!==PLAY)hint(true)}catch(_){}},2500)}
function stop(){clearInterval(tick);stopAt=null;try{pl&&pl.pauseVideo()}catch(_){}}
function broken(v,code){bad.add(v.yt);put('kv-bad',[...bad]);stop();st.on=false;
 app.innerHTML=`<div class="q-card q-res"><p class="q-msg">この動画は、いまここでは再生できません。</p><p class="small">動画の持ち主が埋め込みを止めたか、動画が見られなくなっている可能性があります。ほかの動画をお試しください。</p><button class="q-go" type="button" id="back">動画の一覧へ</button></div>`;$('#back').onclick=home}
/* 文を単語に分けて、穴をつくる */
const WRE=/[\p{L}\p{M}\p{N}]+(?:['’\-][\p{L}\p{M}\p{N}]+)*/gu,low=s=>s.toLocaleLowerCase();
const STOP=new Set('a an the i you he she it we they me him her us them my your his its our their is am are was were be been to of in on at for and or but so do does did not this that with as by from'.split(' '));
function toks(s){const out=[];let p=0;for(const m of s.matchAll(WRE)){if(m.index>p)out.push({t:s.slice(p,m.index),w:false});out.push({t:m[0],w:true});p=m.index+m[0].length}if(p<s.length)out.push({t:s.slice(p),w:false});return out}
function make(v,i){const sc=v.scenes[i],tk=toks(sc.t),wi=tk.map((t,j)=>t.w?j:-1).filter(j=>j>=0);
 const score=j=>{const w=low(tk[j].t);return (STOP.has(w)?0:2)+(w.length>3?1:0)+Math.random()};
 const nb=Math.min(+opt.nb,Math.max(1,wi.length-1)),blanks=wi.slice().sort((a,b)=>score(b)-score(a)).slice(0,nb).sort((a,b)=>a-b);
 const have=new Set(tk.filter(t=>t.w).map(t=>low(t.t))),pool=[];v.scenes.forEach((o,k)=>{if(k!==i)toks(o.t).forEach(t=>{if(t.w&&t.t.length>1)pool.push(t.t)})});
 V.forEach(o=>{if(o!==v)o.scenes.slice(0,8).forEach(x=>toks(x.t).forEach(t=>{if(t.w&&t.t.length>2)pool.push(t.t)}))});
 const dis=[];for(const c of shuf(pool)){if(dis.length>=2)break;if(have.has(low(c))||dis.some(d=>low(d)===low(c))||/^[A-Z]/.test(c)!==/^[A-Z]/.test(tk[blanks[0]]?tk[blanks[0]].t:'a'))continue;dis.push(c)}
 for(const c of shuf(pool)){if(dis.length>=2)break;if(!have.has(low(c))&&!dis.some(d=>low(d)===low(c)))dis.push(c)}
 return {i,sc,tk,blanks,fill:{},miss:{},at:0,chips:shuf([...blanks.map(j=>({t:tk[j].t,u:0})),...dis.map(t=>({t,u:0}))]),done:!blanks.length,stars:blanks.length?0:3}}
const NBS=[['1','1つ'],['2','2つ'],['3','3つ']];
const segUI=(k,items)=>`<div class="fc-seg" data-k="${k}">${items.map(([v,t])=>`<button type="button" data-v="${v}" class="${opt[k]===v?'on':''}" aria-pressed="${opt[k]===v}">${t}</button>`).join('')}</div>`;
const top_=()=>scrollTo({top:app.getBoundingClientRect().top+scrollY-80});
const starS=n=>'★'.repeat(n)+'☆'.repeat(3-n);
const fmt=s=>{s=Math.round(s);return Math.floor(s/60)+':'+String(s%60).padStart(2,'0')};
let st={on:false};
function home(){stop();st.on=false;const tot=V.reduce((a,v)=>a+v.scenes.length,0),ok=V.reduce((a,v)=>a+vOk(v),0);
app.innerHTML=`<div class="q-card q-home fc-home vs-home">
<p class="q-stat">全部聞き取れた場面 <b>${ok}</b> / ${tot}<span class="q-bar"><i style="width:${tot?ok/tot*100:0}%"></i></span></p>
<p class="q-how">動画の場面が1文ずつ流れます。抜けているところに入る単語を、下のカードから順番に選んでください。2回まちがえると答えが出ます。パソコンでは スペースでもう一度・↓でゆっくり・←で前へ・→で次へ。</p>
<div class="vs-list">${V.map((v,k)=>{const n=v.scenes.length,o=vOk(v),x=bad.has(v.yt);return `<button type="button" class="vs-v${x?' x':''}" data-k="${k}"${x?' aria-disabled="true"':''}>
<span class="vs-lv">${esc(v.lv||'')}</span><span class="vs-m"><b>${esc(v.ja||v.title)}</b><small lang="en">${esc(v.title)}</small><span class="bk2-bar"><i style="width:${n?o/n*100:0}%"></i></span></span><span class="vs-n">${x?'再生不可':`<b>${o}</b>/${n}場面`}</span></button>`}).join('')}</div>
<p class="q-lbl">穴の数</p>${segUI('nb',NBS)}
<p class="q-lbl">音量</p>${volUI()}
${window.kqSync?kqSync.panel():''}
${Object.keys(rec).length?'<button class="q-reset" type="button" id="rs">記録を消す</button>':''}</div>`;
app.querySelectorAll('.vs-v').forEach(b=>b.onclick=()=>{const v=V[+b.dataset.k];if(bad.has(v.yt)){bad.delete(v.yt);put('kv-bad',[...bad])}open(v)});
app.querySelectorAll('.fc-seg button').forEach(b=>b.onclick=()=>{opt[b.parentNode.dataset.k]=b.dataset.v;put('kv-opt',opt);b.parentNode.querySelectorAll('button').forEach(x=>{const on=x===b;x.classList.toggle('on',on);x.setAttribute('aria-pressed',on)})});
app.querySelectorAll('.q-vol input').forEach(r=>{r.oninput=()=>setVol(+r.value)});
if(window.kqSync)kqSync.bind(D.ids,syncAsk);
const r=$('#rs');if(r)r.onclick=()=>{if(r.dataset.ok){rec={};save();home()}else{r.dataset.ok=1;r.textContent='もう一度押すと消えます'}}}
function syncAsk(d){kqSync.ask(app,d,()=>{rec=get(KEY,{})||{};home()},home);top_()}
/* 動画を開く: まだ全部聞き取れていない最初の場面から */
function open(v){stop();try{pl&&pl.destroy&&pl.destroy()}catch(_){}pl=null;plVid=null;let i=v.scenes.findIndex((_,k)=>best(v,k)<3);if(i<0)i=0;st={on:true,v,pz:[],i,start:i};
 app.innerHTML=`<div class="fc ls vs"><div class="qz-top"><button type="button" class="qz-back">‹ 一覧へ</button><div class="fc-head"></div></div>
<div class="qz-prog"><i></i></div><div class="vs-card"><div class="vs-yt"></div><p class="vs-hint" hidden>音が出ないときは、動画の ▶ を一度押してください。</p>
<p class="vs-src">動画: <a href="https://www.youtube.com/watch?v=${esc(v.yt)}" target="_blank" rel="noopener">${esc(v.title)}</a>(VOA Learning English / YouTube)${v.src?` ・ <a href="${esc(v.src)}" target="_blank" rel="noopener">VOAの元ページ</a>`:''}</p>
<div class="vs-play ls-play"><button type="button" class="ls-say" data-r="1">▶ もう一度</button><button type="button" class="ls-say ls-slow" data-r=".75">ゆっくり</button></div>
<p class="ls-sent" lang="en"></p></div><div class="ls-bot"><div class="ls-chips"></div><div class="ls-res"></div></div><div class="fc-acts"></div></div>`;
 app.querySelector('.qz-back').onclick=home;app.querySelectorAll('.vs-play button').forEach(b=>b.onclick=()=>{const p=pz();play(p.sc.s,p.sc.e,+b.dataset.r,b)});
 show();top_();
 plReady=api().then(()=>mkPlayer(v)).then(()=>{if(st.on&&st.v===v){const p=pz();play(p.sc.s,p.sc.e,1)}}).catch(()=>{if(!bad.has(v.yt)){const y=app.querySelector('.vs-yt');if(y)y.innerHTML='<p class="small vs-err">動画を読み込めませんでした。通信を確かめて、もう一度開いてください。</p>'}})}
const pz=()=>st.pz[st.i]||(st.pz[st.i]=make(st.v,st.i));
function head(){const v=st.v,ok=vOk(v),n=v.scenes.length;app.querySelector('.fc-head').innerHTML=`<p class="fc-cnt"><span class="fc-ok-n">全部聞き取れた <b>${ok}</b></span><span>場面 <b>${st.i+1}</b>/${n}</span></p>`;app.querySelector('.qz-prog i').style.width=(st.i/n*100)+'%'}
function show(){head();draw();if(pl&&plVid===st.v.yt){const p=pz();play(p.sc.s,p.sc.e,1)}}
function sent(p){const cur=p.done?-1:p.blanks[p.at];return p.tk.map((t,j)=>{if(!p.blanks.includes(j))return esc(t.t);
 if(p.fill[j])return `<span class="ls-f ${p.fill[j]}">${esc(t.t)}</span>`;return `<span class="ls-b${j===cur?' cur':''}" role="img" aria-label="空欄"><span aria-hidden="true">${esc(t.t)}</span></span>`}).join('')}
function res(p){return `<p class="ls-st s${p.stars}"><span aria-label="星${p.stars}つ">${starS(p.stars)}</span>${p.stars===3?'全部聞き取れました':p.stars===2?'聞き取れました':'赤いところを聞き直そう'}</p>${p.sc.ja?`<p class="ls-t">${esc(p.sc.ja)}</p>`:''}`}
function draw(){const p=pz(),ls=app.querySelector('.ls');ls.classList.toggle('done',p.done);
 ls.querySelector('.ls-sent').innerHTML=sent(p);ls.querySelector('.ls-res').innerHTML=p.done?res(p):'';
 const ch=ls.querySelector('.ls-chips');ch.innerHTML=p.done?'':p.chips.map((c,i)=>`<button type="button" class="ls-c" data-i="${i}"${c.u?' disabled':''} lang="en">${esc(c.t)}</button>`).join('');
 ch.querySelectorAll('.ls-c').forEach(b=>b.onclick=()=>tap(+b.dataset.i,b));
 const last=st.i>=st.v.scenes.length-1;
 ls.querySelector('.fc-acts').innerHTML=`<button type="button" class="fc-pv"${st.i>0?'':' disabled'}>‹ 前へ<small>←</small></button>${p.done?`<button type="button" class="q-go fc-nx" id="nx">${last?'おわり ›':'次へ ›'}<small>→</small></button>`:'<button type="button" class="fc-pv ls-ans" id="an">答えを見る</button>'}`;
 ls.querySelector('.fc-pv').onclick=prev;const nx=ls.querySelector('#nx');if(nx)nx.onclick=next;const an=ls.querySelector('#an');if(an)an.onclick=reveal}
function tap(i,b){const p=pz();if(p.done||!st.on)return;const c=p.chips[i];if(c.u)return;const j=p.blanks[p.at];
 if(low(c.t)===low(p.tk[j].t)){c.u=1;p.fill[j]=p.miss[j]?'late':'ok';adv(p);return}
 p.miss[j]=(p.miss[j]||0)+1;if(p.miss[j]>=2){use(p,j);p.fill[j]='miss';adv(p);return}
 b.classList.remove('ng');void b.offsetWidth;b.classList.add('ng')}
const use=(p,j)=>{const c=p.chips.find(c=>!c.u&&low(c.t)===low(p.tk[j].t));if(c)c.u=1};
function adv(p){p.at++;if(p.at>=p.blanks.length)fin(p);else draw()}
function reveal(){const p=pz();if(p.done)return;while(p.at<p.blanks.length){const j=p.blanks[p.at];use(p,j);p.fill[j]='miss';p.at++}fin(p)}
function fin(p){p.done=true;const v=Object.values(p.fill);p.stars=v.includes('miss')?1:v.includes('late')?2:3;
 if(p.stars>best(st.v,p.i)){rec[sk(st.v,p.i)]=p.stars;save()}draw();head();play(p.sc.s,p.sc.e,1)}
function next(){if(!st.on||!pz().done)return;if(st.i>=st.v.scenes.length-1)return finish();st.i++;show()}
function prev(){if(!st.on||st.i<1)return;st.i--;show()}
/* 最後まで解いたら、場面を通して見られる */
function finish(){stop();const v=st.v,ok=vOk(v),n=v.scenes.length,a=v.scenes[0].s,b=v.scenes[n-1].e;st.on=false;
 const ls=app.querySelector('.ls');ls.querySelector('.ls-bot').innerHTML=`<div class="q-card q-res vs-fin"><p class="q-score"><b>${ok}</b>/${n}場面</p><p class="q-msg">${ok===n?'この動画の場面を、全部聞き取れました！':'この動画を最後まで聞き取りました！'}</p>
<p class="small">最後に、字幕なしで通して見てみましょう(${fmt(b-a)})。</p></div>`;
 ls.querySelector('.ls-sent').innerHTML='';ls.querySelector('.vs-play').innerHTML='<button type="button" class="ls-say" id="all">▶ 通して見る</button>';
 ls.querySelector('#all').onclick=e=>{stop();play(a,b,1,e.currentTarget)};
 ls.querySelector('.fc-acts').innerHTML=`<button type="button" class="fc-pv" id="again">もう一度</button><button type="button" class="q-go fc-nx" id="back">動画の一覧へ</button>`;
 ls.querySelector('#again').onclick=()=>{st={on:true,v,pz:[],i:0};show()};ls.querySelector('#back').onclick=home;app.querySelector('.qz-prog i').style.width='100%'}
document.addEventListener('keydown',e=>{if(!st.on||e.altKey||e.ctrlKey||e.metaKey)return;const t=e.target;if(t&&(t.tagName==='INPUT'||t.tagName==='TEXTAREA'))return;
 if(e.key===' '&&!(t&&t.tagName==='BUTTON')){e.preventDefault();const p=pz();p.done?next():play(p.sc.s,p.sc.e,1)}else if(e.key==='ArrowDown'){e.preventDefault();const p=pz();play(p.sc.s,p.sc.e,.75)}
 else if(e.key==='ArrowRight'||e.key==='Enter'&&!(t&&t.tagName==='BUTTON')){e.preventDefault();next()}else if(e.key==='ArrowLeft'){e.preventDefault();prev()}});
if(!V.length){app.innerHTML='<p class="small">動画がありません。</p>';return}
const chk=async()=>{const d=window.kqSync?await kqSync.fromHash(D.ids):null;if(d){syncAsk(d);return true}return false};
window.addEventListener('hashchange',()=>chk());
chk().then(ok=>{if(!ok)home()})})();
</script>"""


def scenes_title(key):
    return f"{LANGS[key][1]}の動画シーン聞き取り"


def load_scenes(key):
    import json
    p = os.path.join(ROOT, "data", "scenes", f"{key}.json")
    if not os.path.exists(p):
        return []
    with open(p, encoding="utf-8") as f:
        vids = json.load(f).get("videos", [])
    return [v for v in vids if v.get("yt") and v.get("scenes")]


def scenes_app_page(key, videos, ids):
    en, ja, hello, code, color, _ = LANGS[key]
    import json
    data = json.dumps({"lang": key, "ids": ids, "videos": [{k: v[k] for k in ("yt", "title", "ja", "lv", "src", "scenes") if k in v} for v in videos]},
                      ensure_ascii=False, separators=(",", ":")).replace("</", "<\\/")
    title = scenes_title(key)
    n = sum(len(v["scenes"]) for v in videos)
    body = f"""<section class="l-head" style="--c:{color}"><div class="in"><p class="kicker">APP · {en}</p><h1>{esc(title)}</h1>
<p>{ja}の動画{len(videos)}本・{n}場面を、1文ずつ聞いて穴埋めする聞き取り練習です。ゆっくり再生もでき、最後は字幕なしで通して見られます。</p>
<p class="app-x"><a href="/apps/listen-{key}/">例文の聞き取りパズル →</a></p></div></section>
<section class="sec in quiz-app fc-app ls-app vs-app" style="--c:{color}"><div id="va"><noscript>このアプリは JavaScript をオンにすると使えます。</noscript></div>
<script type="application/json" id="vdata">{data}</script>
<p class="small vs-note">動画は Voice of America(VOA Learning English)が制作し YouTube で公開しているものを、YouTube の埋め込みプレーヤーで再生しています(このページは YouTube API サービスを使っています)。文字は VOA が公開している英文をもとにしています。<a href="https://www.youtube.com/t/terms" target="_blank" rel="noopener">YouTube 利用規約</a>・<a href="https://policies.google.com/privacy" target="_blank" rel="noopener">Google プライバシーポリシー</a>・<a href="/privacy/">当サイトのプライバシーポリシー</a></p></section>"""
    return page(title, body, f"{ja}の動画の場面を1文ずつ聞いて、抜けた単語をカードで埋める無料の聞き取り練習アプリ。ゆっくり再生つき。", f"/apps/scenes-{key}/", ads=False).replace("</body>", app_js("core", "sync") + SCENE_JS + "\n</body>")


def apps_index(sets, scenes=None):
    ks = sorted(sets, key=lambda k: list(LANGS).index(k))
    vcard = ""
    if scenes:
        vcard = "".join(f'<a class="app-card app-vs" href="/apps/scenes-{k}/" style="--c:#C2410C"><span class="app-vs-ic" aria-hidden="true">▶</span>'
                        f'<span class="app-t">{esc(scenes_title(k))}</span><span class="app-d">動画{len(scenes[k])}本・{sum(len(v["scenes"]) for v in scenes[k])}場面。VOA の英語動画の場面を1文ずつ聞いて、抜けた単語をカードで埋める聞き取り練習。</span>'
                        f'<span class="app-open">はじめる</span></a>' for k in scenes)
    vs = f'<div class="app-grid">{vcard}</div>' if vcard else ""
    steps = "".join(f'<li><a href="#app-{sl}"><span>{no}</span><b>{t}</b>{d}</a></li>' for no, t, d, sl in (
        ("01", "読む", "文字と音のしくみを知る", "letters"), ("02", "言う", "旅のひとことを声に出す", "phrases"), ("03", "選ぶ", "4択で単語を覚える", "words"),
        ("04", "めくる", "絵から単語を思い出す", "flash"), ("05", "聞く", "例文を耳で組み立てる", "listen"), ("06", "引く", "11言語をならべて調べる", "kurabe")))
    body = f"""<section class="l-head lh-apps-h"><div class="in"><p class="crumb"><a href="/">ことばラボ</a><span>アプリ</span></p><p class="kicker"><span>{len(ks)}</span>Languages · Free</p>
<h1 class="h-big"><span class="ln"><span>聞いて、めくって、</span></span><span class="ln"><span><em class="hl">選んで</em>覚える。</span></span></h1>
<p class="lh-lead">記事で読んだことばを、手と耳で覚えるための無料アプリです。登録はいりません。記録はこの端末の中だけに残り、ほかの端末にはリンクで引き継げます。</p>
<ol class="ah-steps">{steps}</ol><p class="ah-guide"><a href="/note/">学習ノートで、きょうの復習と記録を見る →</a><br><a href="/apps/illust-eitango/">TANZAMのようにイラストで英単語を覚えたい人へ: ちがいの比較 →</a></p></div></section>
<section class="dark dark-flat"><div class="in">{vs}{app_panels(sets, "h2")}</div></section>"""
    return page("アプリ", body, f"ことばラボの無料学習アプリ。文字と音の表・旅のひとことフレーズ・11言語の辞書・{"動画シーン聞き取り・" if scenes else ""}例文聞き取りパズル・単語イラストフラッシュカード・単語イラスト4択クイズ({len(ks)}言語)。", "/apps/")


def build():
    posts = load_posts()
    global WORDSETS, ALL_POSTS
    ALL_POSTS = posts
    WORDSETS = load_wordsets()
    POSTNO.clear()
    POSTNO.update({p["slug"]: i + 1 for i, p in enumerate(sorted(posts, key=lambda q: (q["date"], q["slug"])))})
    for d in ("posts", "lang", "tags", "page", "apps"):
        shutil.rmtree(os.path.join(ROOT, d), ignore_errors=True)
    os.makedirs(os.path.join(ROOT, "img", "posts"), exist_ok=True)
    PHRASES.clear()
    PHRASES.update(load_phrases())
    LETTER_N.clear()
    LETTER_N.update({k: sum(1 for ln in open(os.path.join(ROOT, "data", "letters", f"{k}.txt"), encoding="utf-8") if ln.strip() and ln[0] not in "#@") for k in WORDSETS})
    urls = [("/", posts[0]["date"] if posts else None)]
    pages = max(1, -(-len(posts) // SITE["per_page"]))
    for n in range(1, pages + 1):
        write("/" if n == 1 else f"/page/{n}/", home(posts, n, pages))
    for i, p in enumerate(posts):
        svg = os.path.join(ROOT, "img", "posts", p["slug"] + ".svg")
        open(svg, "w", encoding="utf-8").write(eyecatch_svg(p))
        png_of(svg, svg[:-4] + ".png")
        prev = posts[i + 1] if i + 1 < len(posts) else None
        nxt = posts[i - 1] if i > 0 else None
        same = [q for q in posts if q is not p and q["lang"] == p["lang"]]
        shared = sorted(same, key=lambda q: -len(set(q["tags"]) & set(p["tags"])))
        related = (shared + [q for q in posts if q is not p and q not in shared])[:3]
        write(f"/posts/{p['slug']}/", post_page(p, prev, nxt, related))
        urls.append((f"/posts/{p['slug']}/", p.get("updated") or p["date"]))
    for k, (en, ja, hello, code, color, desc) in LANGS.items():
        lp = [p for p in posts if p["lang"] == k]
        write(f"/lang/{k}/", list_page(ja if k == "study" else f"{ja}の学び方と記事", en, desc, lp, f"/lang/{k}/", color, lang=k))
        urls.append((f"/lang/{k}/", lp[0]["date"] if lp else None))
    tags = sorted({t for p in posts for t in p["tags"]})
    for t in tags:
        tp = [p for p in posts if t in p["tags"]]
        write(f"/tags/{t}/", list_page(f"#{t}", "TAG", f"「{t}」の記事 {len(tp)}本", tp, f"/tags/{t}/"))
    write("/about/", static_page("このサイトについて", "ABOUT", ABOUT, SITE["tagline"], "/about/"))
    write("/privacy/", static_page("プライバシーポリシー", "PRIVACY", PRIVACY, "ことばラボのプライバシーポリシー。", "/privacy/"))
    write("/404.html", not_found())
    if WORDSETS:
        write("/note/", note_page(posts))
        urls.append(("/note/", None))
    # 例文の絵は言語にかかわらず共通(英語のキーごとに1枚)
    shutil.rmtree(os.path.join(ROOT, "img", "words"), ignore_errors=True)
    os.makedirs(os.path.join(ROOT, "img", "words", "ex"))
    made = set()
    for k, w in WORDSETS.items():
        for x in w:
            key = x.pop("k")
            ak = unicodedata.normalize("NFKD", key).encode("ascii", "ignore").decode()   # piñata → pinata(ファイル名だけ)
            if not x.get("e") or not re.fullmatch(r"[A-Za-z]+(['\u2019]?[a-z]+)*([ -][A-Za-z]+(['\u2019]?[a-z]+)*)*", ak):
                continue
            fn = re.sub(r"['\u2019]", "", ak.lower()).replace(" ", "-")   # 2語のキー(ice cream など)はハイフンでつなぐ。o'clock → oclock
            if key not in made:
                open(os.path.join(ROOT, "img", "words", "ex", fn + ".svg"), "w", encoding="utf-8").write(word_illus.scene_art(key))
                made.add(key)
            x["xi"] = f"/img/words/ex/{fn}.svg"
        books = make_books(k, w, WORDSETS["en"])
        write_word_data(k, w, books)
        write(f"/apps/words-{k}/", word_app_page(k, w, books))
        write(f"/apps/flash-{k}/", flash_app_page(k, w, books))
        write(f"/apps/listen-{k}/", listen_app_page(k, w, books))
        write(f"/apps/letters-{k}/", letters_page(k, w))
        write(f"/apps/phrases-{k}/", phrases_page(k))
        urls.append((f"/apps/phrases-{k}/", None))
        urls.append((f"/apps/letters-{k}/", None))
        urls += [(f"/apps/words-{k}/", None), (f"/apps/flash-{k}/", None), (f"/apps/listen-{k}/", None)]
    scenes = {}
    for k in LANGS:
        vids = load_scenes(k)
        if vids and k in WORDSETS:
            scenes[k] = vids
            write(f"/apps/scenes-{k}/", scenes_app_page(k, vids, [w["id"] for w in WORDSETS[k]]))
            urls.append((f"/apps/scenes-{k}/", None))
    if scenes:
        write("/privacy/", static_page("プライバシーポリシー", "PRIVACY", PRIVACY + PRIVACY_YT, "ことばラボのプライバシーポリシー。", "/privacy/"))
    if WORDSETS:
        write("/apps/", apps_index(WORDSETS, scenes))
        urls.append(("/apps/", None))
        if "en" in WORDSETS:
            write_dict_data(WORDSETS)
            write("/apps/kurabe/", kurabe_page(WORDSETS))
            urls.append(("/apps/kurabe/", None))
            write("/apps/illust-eitango/", illust_page(WORDSETS))
            urls.append(("/apps/illust-eitango/", ILLUST_DATE))
    urls += [("/about/", None), ("/privacy/", None)]
    write("/feed.xml", feed(posts))
    write("/sitemap.xml", sitemap(urls))
    print(f"{len(posts)}本の記事、{len(tags)}個のタグでサイトを作りました")


if __name__ == "__main__":
    build()
