#!/usr/bin/env python3
"""ことばラボ Kotoba Lab: content/posts/*.md から静的サイトを作る(Myon ミュオンと同じ仕組み)。

使い方: python3 build.py
- 記事: content/posts/YYYY-MM-DD-slug.md (先頭に YAML の front matter。項目は AUTOPOST.md を参照)
- 出力: index.html, page/N/, posts/<slug>/, lang/<key>/, tags/<tag>/, img/posts/, feed.xml, sitemap.xml, about/, privacy/, 404.html
- 記事の中の例文は、ブラウザの読み上げ(Web Speech API)で音声を聞ける
"""
import hashlib, html, os, re, shutil, sys
from datetime import datetime, timezone, timedelta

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


# ---------- アイキャッチ(SVG) ----------
def eyecatch_svg(p):
    en, ja, hello, code, color, _ = LANGS[p["lang"]]
    word = str(p.get("phrase") or hello)
    seed = int(hashlib.md5(p["slug"].encode()).hexdigest(), 16)
    fs = 112 if len(word) <= 6 else 92 if len(word) <= 10 else 72 if len(word) <= 16 else 54
    # 吹き出しの形を記事ごとに少しずつ変える
    bx, by = 70 + seed % 60, 150 + (seed >> 8) % 40
    dots = "".join(f'<circle cx="{(seed >> (i * 3)) % 1200}" cy="{(seed >> (i * 5)) % 630}" r="{3 + (seed >> i) % 6}" fill="#fff" opacity=".25"/>' for i in range(14))
    font = "'Fraunces','Noto Serif CJK JP','Noto Serif CJK KR','Noto Serif CJK SC',Georgia,serif"
    return f"""<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 1200 630" width="1200" height="630">
<rect width="1200" height="630" fill="{color}"/>{dots}
<circle cx="{1040 - seed % 80}" cy="{120 + seed % 60}" r="190" fill="#fff" opacity=".08"/>
<path d="M{bx} {by}h{1060 - bx * 2}a40 40 0 0 1 40 40v220a40 40 0 0 1-40 40H{bx + 190}l-70 70v-70h-{120 - 40}a40 40 0 0 1-40-40V{by + 40}a40 40 0 0 1 40-40z" fill="{PAPER}"/>
<text x="600" y="{by + 165}" text-anchor="middle" dominant-baseline="middle" font-family="{font}" font-weight="700" font-size="{fs}" fill="{INK}">{esc(word)}</text>
<text x="{1130}" y="585" text-anchor="end" font-family="Georgia,serif" font-size="30" letter-spacing="6" fill="#fff" opacity=".9">{en}</text>
<text x="70" y="585" font-family="Georgia,serif" font-style="italic" font-size="30" fill="#fff" opacity=".9">Kotoba Lab</text>
</svg>"""


def lang_art(key, w=120):
    en, ja, hello, code, color, _ = LANGS[key]
    return f'<span class="l-ic" style="--c:{color}" aria-hidden="true"><span lang="{esc(code or "en")}">{esc(hello)}</span></span>'


# ---------- ページの外枠 ----------
def css_v():
    return hashlib.md5(open(os.path.join(ROOT, "assets", "style.css"), "rb").read()).hexdigest()[:8]


def header():
    return f"""<header class="site"><div class="in">
  <a class="logo" href="/" aria-label="{esc(SITE['name'])} トップへ"><span class="logo-b" aria-hidden="true">あ<i>A</i></span><span class="logo-t"><span class="logo-ja">{esc(SITE['name'])}</span><span class="logo-en">{esc(SITE['logo'])}</span></span></a>
  <nav aria-label="メイン"><a href="/#langs">言語から選ぶ</a><a href="/#latest">新着</a><a href="/lang/study/">学び方</a><a href="/apps/">アプリ</a><a href="/about/">このサイトについて</a></nav>
</div></header>"""


def footer():
    langs = "".join(f'<li><a href="/lang/{k}/">{v[1]}<span class="en">{v[0]}</span></a></li>' for k, v in LANGS.items())
    sns = "".join(f'<li><a href="{esc(u)}" rel="noopener" target="_blank">{esc(n)}</a></li>' for n, u in SITE["sns"])
    return f"""<footer class="site"><div class="in f-grid">
  <div class="f-about"><a class="logo" href="/"><span class="logo-b" aria-hidden="true">あ<i>A</i></span><span class="logo-t"><span class="logo-ja">{esc(SITE['name'])}</span><span class="logo-en">{esc(SITE['logo'])}</span></span></a>
  <p>{esc(SITE['tagline'])}</p><p class="small">例文の音声は、お使いのブラウザの読み上げ機能を使っています。端末によって声や発音が変わることがあります。</p></div>
  <div><h2>LANGUAGES</h2><ul class="f-list">{langs}</ul></div>
  <div><h2>INFO</h2><ul class="f-list"><li><a href="/apps/">アプリ</a></li><li><a href="/about/">このサイトについて</a></li><li><a href="/privacy/">プライバシーポリシー</a></li><li><a href="/feed.xml">RSS</a></li><li><a href="https://u-aim.com/">u-aim.com</a></li>{sns}</ul></div>
</div><p class="copy">&copy; {datetime.now(JST).year} {esc(SITE['name'])}</p></footer>"""


SCRIPT = """<script>
(()=>{const NOVELTY=/^(Albert|Bad News|Bahh|Bells|Boing|Bubbles|Cellos|Eddy|Flo|Fred|Good News|Grandma|Grandpa|Jester|Junior|Kathy|Organ|Ralph|Reed|Rocko|Sandy|Shelley|Superstar|Trinoids|Whisper|Wobble|Zarvox)\\b/i;
const pickVoice=(vs,lang)=>{const p=lang.slice(0,2).toLowerCase();let best=null,bs=-1;for(const v of vs){const l=v.lang.replace('_','-').toLowerCase();if(!l.startsWith(p))continue;let s=0;if(l===lang.toLowerCase())s+=2;if(/google|natural|online|premium|enhanced/i.test(v.name))s+=3;if(NOVELTY.test(v.name))s-=10;if(s>bs){bs=s;best=v}}return bs>-5?best:null};
const S=window.speechSynthesis;let vs=[];const lv=()=>{vs=S?S.getVoices():[]};if(S){lv();S.onvoiceschanged=lv}else document.documentElement.classList.add('no-tts');
document.addEventListener('click',e=>{const b=e.target.closest('.say');if(b&&S){S.cancel();const u=new SpeechSynthesisUtterance(b.dataset.say);u.lang=b.dataset.lang;const pv=pickVoice(vs.length?vs:S.getVoices(),u.lang);if(pv)u.voice=pv;try{const sv=localStorage.getItem('kq-vol');if(sv!==null)u.volume=+sv}catch(_){}u.rate=document.documentElement.classList.contains('slow')?.7:.95;b.classList.add('on');u.onend=u.onerror=()=>b.classList.remove('on');S.speak(u);return}
const q=e.target.closest('.aq-o button');if(q){const box=q.closest('.aq');if(box.classList.contains('done'))return;box.classList.add('done');q.classList.add(q.dataset.ok==='1'?'ok':'ng');box.querySelectorAll('button[data-ok="1"]').forEach(x=>x.classList.add('ok'));box.querySelector('.aq-e').hidden=false;return}
const s=e.target.closest('.slow-t');if(s){const on=document.documentElement.classList.toggle('slow');s.setAttribute('aria-pressed',on);try{localStorage.setItem('slow',on?'1':'')}catch(_){}}});
try{if(localStorage.getItem('slow')){document.documentElement.classList.add('slow');document.querySelectorAll('.slow-t').forEach(s=>s.setAttribute('aria-pressed','true'))}}catch(_){}
const h=document.querySelector('header.site');addEventListener('scroll',()=>h.classList.toggle('scrolled',scrollY>8),{passive:true});})();
</script>"""


def page(title, body, desc="", path="/", og_type="website", extra_head="", img=None, ads=True):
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
<link rel="icon" href="/img/favicon.svg" type="image/svg+xml">
<link rel="alternate" type="application/rss+xml" title="{esc(SITE['name'])}" href="/feed.xml">
<link rel="preconnect" href="https://fonts.googleapis.com">
<link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
<link href="https://fonts.googleapis.com/css2?family=Fraunces:ital,opsz,wght@0,9..144,600;0,9..144,800;1,9..144,500&family=Zen+Kaku+Gothic+New:wght@400;700;900&display=swap" rel="stylesheet">
<link rel="stylesheet" href="/assets/style.css?v={css_v()}">
{ads}{extra_head}</head>
<body>
{header()}
<main>
{body}
</main>
{footer()}
{SCRIPT}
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
    return f"""<article class="card{' big' if big else ''}"><a href="/posts/{esc(p['slug'])}/">
<img src="/img/posts/{esc(p['slug'])}.svg" alt="" width="1200" height="630" loading="lazy" decoding="async">
<div class="c-body"><p class="c-meta">{lang_label(p['lang'], False)}{lv}<time datetime="{p['date']}">{fmt_date(p['date'])}</time></p>
<h3>{esc(p['title'])}</h3>{f'<p class="c-desc">{esc(p["description"])}</p>' if big else ''}</div></a></article>"""


def grid(posts, first_big=False):
    return '<div class="grid">' + "".join(card(p, big=first_big and i == 0) for i, p in enumerate(posts)) + "</div>"


def pager(n, pages, base):
    if pages <= 1:
        return ""
    href = lambda i: base if i == 1 else f"{base}page/{i}/"
    items = "".join(f'<a class="{"cur" if i == n else ""}" href="{href(i)}">{i}</a>' for i in range(1, pages + 1))
    return f'<nav class="pager" aria-label="ページ">{items}</nav>'


# ---------- ページ ----------
def home(posts, n, pages):
    per = SITE["per_page"]
    chunk = posts[(n - 1) * per: n * per]
    if n == 1:
        counts = {k: sum(1 for p in posts if p["lang"] == k) for k in LANGS}
        tiles = "".join(f'<a class="l-tile" href="/lang/{k}/" style="--c:{v[4]}"><span class="l-hello" lang="{esc(v[3] or "en")}">{esc(v[2])}</span>'
                        f'<span class="l-name">{v[1]}<small>{v[0]}</small></span><span class="l-n">{counts[k]}本</span></a>' for k, v in LANGS.items())
        words = [("en", "Hello"), ("ko", "안녕하세요"), ("zh", "你好"), ("es", "¡Hola!"), ("fr", "Bonjour"), ("de", "Hallo"), ("it", "Ciao")]
        floating = "".join(f'<span class="fw fw{i}" style="--c:{LANGS[k][4]}" lang="{LANGS[k][3]}">{esc(w)}</span>' for i, (k, w) in enumerate(words))
        top = f"""<section class="hero"><div class="in">
<div class="hero-txt"><p class="kicker">LANGUAGE NOTEBOOK FOR GROWN-UPS</p><h1><span class="nb">ことばは、</span><span class="nb">大人になってからでも</span><span class="nb">育つ。</span></h1>
<p class="lead">英語のやり直しも、はじめての韓国語やスペイン語も。<br>大人の頭で、理屈から、ちゃんと続く形で。例文はタップすると音声で聞けます。</p>
<p class="hero-try">ためしに聞いてみる：{''.join(f'<button class="say chip" type="button" data-say="{esc(w)}" data-lang="{LANGS[k][3]}" style="--c:{LANGS[k][4]}">{esc(w)}</button>' for k, w in words[:4])}</p></div>
<div class="hero-art" aria-hidden="true">{floating}</div></div></section>
{"".join(f'<section class="sec in app-band">{app_cta(k, WORDSETS)}</section>' for k in (['en'] if 'en' in WORDSETS else list(WORDSETS)[:1]))}
<section class="sec in" id="langs"><div class="sec-h"><p class="kicker">LANGUAGES</p><h2>言語から選ぶ</h2></div><div class="l-tiles">{tiles}</div></section>"""
        title = SITE["name"]
    else:
        top, title = "", f"新着記事 {n}ページ目"
    body = top + f"""<section class="sec in" id="latest"><div class="sec-h"><p class="kicker">LATEST</p><h2>新着記事</h2></div>
{grid(chunk, first_big=(n == 1)) if chunk else '<p class="empty">記事を準備中です。</p>'}{pager(n, pages, "/")}</section>"""
    return page(title, body, path="/" if n == 1 else f"/page/{n}/")


def post_page(p, prev, nxt, related):
    en, ja, hello, code, color, _ = LANGS[p["lang"]]
    tags = "".join(f'<a href="/tags/{esc(t)}/">#{esc(t)}</a>' for t in p["tags"])
    toc = ""
    if len(p["toc"]) >= 3:
        toc = '<nav class="toc" aria-label="目次"><p>この記事の内容</p><ol>' + "".join(f'<li><a href="#{esc(i)}">{esc(t)}</a></li>' for i, t in p["toc"]) + "</ol></nav>"
    srcs = ""
    if p["sources"]:
        srcs = '<section class="sources"><h2>参考にした情報</h2><ul>' + "".join(
            f'<li><a href="{esc(s["url"])}" rel="noopener" target="_blank">{esc(s["title"])}</a></li>' for s in p["sources"]) + "</ul></section>"
    has_say = 'class="say' in p["html"]
    slow = '<button class="slow-t" type="button" aria-pressed="false">ゆっくり読み上げ</button>' if has_say else ""
    lv = f'<span class="lv">{LEVELS[p["level"]]}</span>' if p.get("level") else ""
    upd = f'<span>更新 <time datetime="{p["updated"]}">{fmt_date(p["updated"])}</time></span>' if p.get("updated") else ""
    mins = max(1, round(p["chars"] / 600))
    nav = '<nav class="pn">' + (f'<a class="prev" href="/posts/{esc(prev["slug"])}/"><small>← 前の記事</small>{esc(prev["title"])}</a>' if prev else "<span></span>") + \
          (f'<a class="next" href="/posts/{esc(nxt["slug"])}/"><small>次の記事 →</small>{esc(nxt["title"])}</a>' if nxt else "<span></span>") + "</nav>"
    rel = f'<section class="sec related"><div class="sec-h"><h2>あわせて読みたい</h2></div>{grid(related)}</section>' if related else ""
    ld = {"@context": "https://schema.org", "@type": "Article", "headline": p["title"], "datePublished": p["date"],
          "dateModified": p.get("updated") or p["date"], "author": {"@type": "Organization", "name": SITE["author"]},
          "image": SITE["url"] + f"/img/posts/{p['slug']}.png", "inLanguage": "ja",
          "mainEntityOfPage": SITE["url"] + f"/posts/{p['slug']}/"}
    import json
    body = f"""<article class="post in" style="--c:{color}">
<header class="p-head"><p class="c-meta">{lang_label(p['lang'])}{lv}<time datetime="{p['date']}">{fmt_date(p['date'])}</time>{upd}<span>約{mins}分で読めます</span></p>
<h1>{esc(p['title'])}</h1><p class="p-lead">{esc(p['description'])}</p>
<img class="p-eye" src="/img/posts/{esc(p['slug'])}.svg" alt="" width="1200" height="630" fetchpriority="high"></header>
<div class="p-wrap">{toc}<div class="p-body">{slow}{place_products(p)}</div></div>
{app_cta(p['lang'], WORDSETS)}{srcs}<p class="p-tags">{tags}</p>{nav}</article>{rel}"""
    return page(p["title"], body, p["description"], f"/posts/{p['slug']}/", "article",
                f'<script type="application/ld+json">{json.dumps(ld, ensure_ascii=False)}</script>\n', img=f"/img/posts/{p['slug']}.png")


def list_page(title, kicker, lead, posts, path, color=None, desc=""):
    style = f' style="--c:{color}"' if color else ""
    body = f"""<section class="l-head"{style}><div class="in"><p class="kicker">{esc(kicker)}</p><h1>{esc(title)}</h1><p>{esc(lead)}</p></div></section>
<section class="sec in">{grid(posts) if posts else '<p class="empty">この言語の記事はこれから増えていきます。</p>'}</section>"""
    return page(title, body, desc or lead, path)


def static_page(title, kicker, inner, desc, path):
    return page(title, f'<article class="post in static"><header class="p-head"><p class="kicker">{kicker}</p><h1>{esc(title)}</h1></header><div class="p-body">{inner}</div></article>', desc, path)


ABOUT = """<p>ことばラボは、大人になってから外国語を学び直す人のための読みものサイトです。英語のやり直しから、韓国語・中国語・スペイン語・フランス語・ドイツ語・イタリア語のはじめの一歩まで、毎日少しずつ記事を増やしています。</p>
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
POS = {"n": "名詞", "v": "動詞", "a": "形容詞", "d": "副詞など"}
POS_S = {"n": "名", "v": "動", "a": "形", "d": "副"}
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

    def pick(lv, themes):
        if isinstance(lv, str):   # "1a"/"1b" や "4a"/"4b": そのレベルを追加順で前半・後半に分ける
            n = int(lv[0])
            idx = [i for i, m in enumerate(meta) if m[0] == n and (themes is None or m[1] in themes)]
            half = (len(idx) + 1) // 2
            return idx[:half] if lv[1] == "a" else idx[half:]
        return [i for i, m in enumerate(meta) if m[0] in lv and (themes is None or m[1] in themes)]

    groups = []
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
SYNC_JS = r"""<script>
window.kqSync=(()=>{const LS=localStorage;
const b64e=u=>{let s='';for(let i=0;i<u.length;i+=8192)s+=String.fromCharCode.apply(null,u.subarray(i,i+8192));return btoa(s).replace(/\+/g,'-').replace(/\//g,'_').replace(/=+$/,'')};
const b64d=t=>{t=t.replace(/-/g,'+').replace(/_/g,'/');const s=atob(t+'==='.slice((t.length+3)%4));const u=new Uint8Array(s.length);for(let i=0;i<s.length;i++)u[i]=s.charCodeAt(i);return u};
const pipe=async(u,cs)=>new Uint8Array(await new Response(new Blob([u]).stream().pipeThrough(cs)).arrayBuffer());
const get=k=>{try{return JSON.parse(LS.getItem(k))}catch(_){return null}};
const esc=s=>String(s).replace(/[&<>"]/g,c=>({'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;'}[c]));
// 単語は全言語で同じ並び(IDS)なので、番号の位置で記録を詰める: m=クイズの段階(.=なし), s=出題済みのビット列, f=フラッシュカードの段階, k=聞き取りパズルの星
const enc=(m,IDS)=>IDS.map(id=>id in m?String(Math.min(9,Math.max(0,m[id]|0))):'.').join('').replace(/\.+$/,'');
const dec=(s,IDS)=>{const m={};(s||'').split('').forEach((c,j)=>{if(c!=='.'&&IDS[j])m[IDS[j]]=+c});return m};
function pack(IDS){const langs=new Set(),l={};for(let i=0;i<LS.length;i++){const g=(LS.key(i)||'').match(/^k[qflv]-([a-z]{2})$/);if(g)langs.add(g[1])}
 langs.forEach(lg=>{const x={};if(LS.getItem('kq-'+lg)!==null){const ss=new Set(get('kq-'+lg+'-seen')||[]);const bits=new Uint8Array(Math.ceil(IDS.length/8));IDS.forEach((id,j)=>{if(ss.has(id))bits[j>>3]|=1<<(j&7)});x.m=enc(get('kq-'+lg)||{},IDS);x.s=b64e(bits)}
  const f=get('kf-'+lg);if(f&&Object.keys(f).length)x.f=enc(f,IDS);const L=get('kl-'+lg);if(L&&Object.keys(L).length)x.k=enc(L,IDS);
  const Vv=get('kv-'+lg);if(Vv&&Object.keys(Vv).length){const g={};for(const key in Vv){const c=key.lastIndexOf(':'),yt=key.slice(0,c),i=+key.slice(c+1);if(!(i>=0&&i<200))continue;const a=(g[yt]||'').split('');while(a.length<=i)a.push('.');a[i]=String(Math.min(9,Vv[key]|0));g[yt]=a.join('')}x.v=g}
  if('m' in x||'f' in x||'k' in x||'v' in x)l[lg]=x});
 const o={v:2,f:1,k:1,vv:1,l};const v=LS.getItem('kq-vol');if(v!==null)o.vol=v;return o}
function unpack(o,IDS){if(o.v===1)return o.d;const d={};for(const lg in o.l||{}){const x=o.l[lg];
  if('m' in x||'s' in x){const sn=[];const bits=x.s?b64d(x.s):new Uint8Array(0);IDS.forEach((id,j)=>{if(bits[j>>3]&(1<<(j&7)))sn.push(id)});d['kq-'+lg]=JSON.stringify(dec(x.m,IDS));d['kq-'+lg+'-seen']=JSON.stringify(sn)}
  if(x.f)d['kf-'+lg]=JSON.stringify(dec(x.f,IDS));if(x.k)d['kl-'+lg]=JSON.stringify(dec(x.k,IDS));
  if(x.v){const m={};for(const yt in x.v)x.v[yt].split('').forEach((c,i)=>{if(c!=='.')m[yt+':'+i]=+c});d['kv-'+lg]=JSON.stringify(m)}}
 if(o.f)d.__f=1;if(o.k)d.__k=1;if(o.vv)d.__v=1;if(o.vol!=null)d['kq-vol']=o.vol;return d}
async function make(IDS){const raw=new TextEncoder().encode(JSON.stringify(pack(IDS)));
 if(window.CompressionStream){try{return 'z'+b64e(await pipe(raw,new CompressionStream('deflate-raw')))}catch(_){}}return 'j'+b64e(raw)}
async function read(t,IDS){t=(t||'').trim();const m=t.match(/[#&]sync=([A-Za-z0-9_-]+)/);if(m)t=m[1];if(!/^[zj][A-Za-z0-9_-]+$/.test(t))throw 0;
 let u=b64d(t.slice(1));if(t[0]==='z'){if(!window.DecompressionStream)throw 1;u=await pipe(u,new DecompressionStream('deflate-raw'))}
 const o=JSON.parse(new TextDecoder().decode(u));if(!o||!(o.d||o.l))throw 0;return unpack(o,IDS)}
const isQ=k=>/^kq-[a-z]{2}$/.test(k),isF=k=>/^kf-[a-z]{2}$/.test(k),isL=k=>/^kl-[a-z]{2}$/.test(k),isV=k=>/^kv-[a-z]{2}$/.test(k);
const count=(src,isK,min)=>Object.keys(src).filter(isK).reduce((a,k)=>{try{return a+Object.values(typeof src[k]==='string'?JSON.parse(src[k]):src[k]).filter(v=>v>=min).length}catch(_){return a}},0);
function describe(d){const langs=new Set(Object.keys(d).filter(k=>isQ(k)||isF(k)||isL(k)||isV(k)).map(k=>k.slice(3)));return {langs:langs.size,q:count(d,isQ,2),f:count(d,isF,1),k:count(d,isL,3),v:count(d,isV,3)}}
// over=true: この端末の記録を置きかえる。フラッシュカード・聞き取りパズルの記録を持たない古いリンクでは、その記録はそのまま残す
function apply(d,over){if(over){const rm=[];for(let i=0;i<LS.length;i++){const k=LS.key(i);if(!k||k in d)continue;if((k.startsWith('kq-')&&k!=='kq-vol')||(d.__f&&isF(k))||(d.__k&&isL(k))||(d.__v&&isV(k)))rm.push(k)}rm.forEach(k=>LS.removeItem(k))}
 for(const k in d){if(!(k.startsWith('kq-')||isF(k)||isL(k)||isV(k)))continue;const v=d[k];
  if(k==='kq-vol'){if(over)LS.setItem(k,v);continue}
  if(k.endsWith('-seen')){let a=[];try{a=over?[]:JSON.parse(LS.getItem(k)||'[]')}catch(_){}LS.setItem(k,JSON.stringify([...new Set([...a,...JSON.parse(v)])]));continue}
  let cur={};try{cur=over?{}:JSON.parse(LS.getItem(k)||'{}')||{}}catch(_){}const inc=JSON.parse(v);for(const id in inc){if(!over&&(cur[id]||0)>=inc[id])continue;cur[id]=inc[id]}
  LS.setItem(k,JSON.stringify(cur))}
 const all={};for(let i=0;i<LS.length;i++){const k=LS.key(i);if(k&&(isQ(k)||isF(k)||isL(k)||isV(k)))all[k]=LS.getItem(k)}return {q:count(all,isQ,2),f:count(all,isF,1),k:count(all,isL,3),v:count(all,isV,3)}}
const sum=r=>`四択クイズの習得済み ${r.q}語、フラッシュカードの「覚えた」${r.f}枚、聞き取りパズルの全部聞き取れた文 ${r.k||0}${r.v?`、動画シーンの全部聞き取れた場面 ${r.v}`:''}`;
const panel=()=>`<details class="q-sync"><summary>ほかの端末に引き継ぐ</summary>
<p class="q-sync-d">スマホとパソコンなどで記録をそろえられます。全言語の四択クイズ・フラッシュカード・聞き取りパズル・動画シーン聞き取りの記録を、1つのリンクでまとめて引き継ぎます。</p>
<p class="q-lbl">この端末の記録を送る</p><button type="button" class="q-sync-b" id="sx">引き継ぎリンクを作る</button><div id="sxo"></div>
<p class="q-lbl">ほかの端末の記録を読み込む</p><p class="q-sync-d">引き継ぎリンクをこの端末で開くか、リンク(コード)をここに貼り付けてください。</p>
<textarea id="sxi" rows="2" placeholder="引き継ぎリンクまたはコード"></textarea><button type="button" class="q-sync-b" id="sxr">読み込む</button></details>`;
function bind(IDS,onRead){const $=s=>document.querySelector(s),sx=$('#sx');if(!sx)return;
 sx.onclick=async()=>{const code=await make(IDS);const url=location.origin+location.pathname+'#sync='+code;const o=$('#sxo');
  o.innerHTML=`<textarea readonly rows="3"></textarea><div class="q-sync-row"><button type="button" class="q-sync-b" id="sxc">コピー</button>${navigator.share?'<button type="button" class="q-sync-b" id="sxs">共有</button>':''}</div><p class="q-sync-d">このリンクをLINEやメールで自分に送って、ほかの端末で開いてください。記録はリンクの中だけに入っていて、サーバーには送られません。</p>`;
  const ta=o.querySelector('textarea');ta.value=url;
  $('#sxc').onclick=async()=>{try{await navigator.clipboard.writeText(url)}catch(_){ta.select();document.execCommand('copy')}$('#sxc').textContent='コピーしました'};
  const sh=$('#sxs');if(sh)sh.onclick=()=>navigator.share({title:'ことばラボの引き継ぎリンク',url}).catch(()=>{})};
 $('#sxr').onclick=async()=>{const b=$('#sxr');try{onRead(await read($('#sxi').value,IDS))}catch(_){b.textContent='読み込めませんでした。もう一度確かめてください'}}}
// 引き継ぎの確認画面。after(r) は読み込んだあと(r=全言語の件数)、cancel() はやめたとき
function ask(app,d,after,cancel){const s=describe(d),$=x=>app.querySelector(x),clr=()=>{try{history.replaceState(null,'',location.pathname+location.search)}catch(_){}};
 app.innerHTML=`<div class="q-card q-home q-sync-ask"><p class="q-stat">引き継ぎデータがあります</p><p class="q-how">${s.langs}言語ぶん、${esc(sum(s))}の記録です。この端末の記録とどうしますか？</p>
<button class="q-go" type="button" id="sm">この端末の記録と合わせる</button><button class="q-sync-b" type="button" id="so">この端末の記録を置きかえる</button><button class="q-reset" type="button" id="sc">やめる</button></div>`;
 const done=over=>{const r=apply(d,over);if(window.kqLink)kqLink.unifyAll();clr();after(r);const h=document.querySelector('.q-home');if(h){const p=document.createElement('p');p.className='q-sync-ok';p.textContent=`引き継ぎました(全言語で ${sum(r)})`;h.prepend(p)}};
 $('#sm').onclick=()=>done(false);$('#so').onclick=()=>done(true);$('#sc').onclick=()=>{clr();cancel()}}
async function fromHash(IDS){if(!/[#&]sync=/.test(location.hash))return null;try{return await read(location.hash,IDS)}catch(_){return null}}
return {make,read,apply,describe,panel,bind,ask,fromHash}})();
/* 四択クイズの「習得済み」(kq 2以上)とフラッシュカードの「覚えた」(kf 1以上)を同じにする */
window.kqLink=(()=>{const g=k=>{try{return JSON.parse(localStorage.getItem(k))||{}}catch(_){return{}}},p=(k,v)=>{try{localStorage.setItem(k,JSON.stringify(v))}catch(_){}};
const seenAdd=(lg,ids)=>{if(!ids.length)return;const k='kq-'+lg+'-seen';let a=[];try{a=JSON.parse(localStorage.getItem(k)||'[]')}catch(_){}const s=new Set(a);ids.forEach(i=>s.add(i));p(k,[...s])};
/* どちらかで覚えていれば両方に付ける(読み込み時・引き継ぎ後) */
function unify(lg){const q=g('kq-'+lg),f=g('kf-'+lg),aq=[];let cf=0;
 for(const id in f)if(f[id]>=1&&(q[id]||0)<2){q[id]=2;aq.push(id)}
 for(const id in q)if(q[id]>=2&&(f[id]||0)<1){f[id]=1;cf=1}
 if(aq.length){p('kq-'+lg,q);seenAdd(lg,aq)}if(cf)p('kf-'+lg,f)}
function unifyAll(){const ls=new Set();for(let i=0;i<localStorage.length;i++){const m=/^k[qf]-([a-z]{2})$/.exec(localStorage.key(i));if(m)ls.add(m[1])}ls.forEach(unify)}
/* クイズで記録したとき: 習得済みになった語は「覚えた」に、外れた語は「覚えた」を外す */
function fromQ(lg,q){const f=g('kf-'+lg);let c=0;for(const id in q){if(q[id]>=2&&(f[id]||0)<1){f[id]=1;c=1}}for(const id in f){if(f[id]>=1&&(q[id]||0)<2){f[id]=0;c=1}}if(c)p('kf-'+lg,f)}
/* フラッシュカードで付け外ししたとき: クイズの習得済みも同じにする */
function fromF(lg,f){const q=g('kq-'+lg),aq=[];let c=0;for(const id in f){if(f[id]>=1&&(q[id]||0)<2){q[id]=2;aq.push(id);c=1}}for(const id in q){if(q[id]>=2&&(f[id]||0)<1){q[id]=0;c=1}}if(c)p('kq-'+lg,q);seenAdd(lg,aq)}
return {unify,unifyAll,fromQ,fromF}})();
</script>"""


QUIZ_JS = r"""<script>
(()=>{const D=JSON.parse(document.getElementById('qdata').textContent);const W=D.words,KEY='kq-'+D.lang;
const $=s=>document.querySelector(s),app=$('#qa');let st={};
const load=()=>{try{return JSON.parse(localStorage.getItem(KEY))||{}}catch(_){return{}}},save=m=>{try{localStorage.setItem(KEY,JSON.stringify(m))}catch(_){}if(window.kqLink)kqLink.fromQ(D.lang,m)};
if(window.kqLink)kqLink.unify(D.lang);let mem=load();const isDone=w=>(mem[w.id]||0)>=2;
/* 単語帳: 選んだ単語帳の単語だけを出題・一覧表示する(選択はこの端末に保存) */
const BOOKS=D.books||[],BK='kq-'+D.lang+'-book';const findB=id=>{for(const g of BOOKS)for(const b of g.b)if(b.id===id)return Object.assign({g:g.g,c:g.c},b);return null};
let book=null,WB=W;const setBook=b=>{book=b;WB=b?b.ids.map(i=>W[i]).filter(Boolean):W;try{b?localStorage.setItem(BK,b.id):localStorage.removeItem(BK)}catch(_){}};
try{const b=findB(localStorage.getItem(BK));if(b)setBook(b)}catch(_){}
const learned=()=>WB.filter(isDone).length;
const SK='kq-'+D.lang+'-seen';let seen=new Set();try{seen=new Set(JSON.parse(localStorage.getItem(SK)||'[]'))}catch(_){}
Object.keys(mem).forEach(id=>seen.add(id));const saveSeen=()=>{try{localStorage.setItem(SK,JSON.stringify([...seen]))}catch(_){}};
const shuf=a=>{a=a.slice();for(let i=a.length-1;i>0;i--){const j=Math.random()*(i+1)|0;[a[i],a[j]]=[a[j],a[i]]}return a};
const NOVELTY=/^(Albert|Bad News|Bahh|Bells|Boing|Bubbles|Cellos|Eddy|Flo|Fred|Good News|Grandma|Grandpa|Jester|Junior|Kathy|Organ|Ralph|Reed|Rocko|Sandy|Shelley|Superstar|Trinoids|Whisper|Wobble|Zarvox)\b/i;
const pickVoice=(vs,lang)=>{const p=lang.slice(0,2).toLowerCase();let best=null,bs=-1;for(const v of vs){const l=v.lang.replace('_','-').toLowerCase();if(!l.startsWith(p))continue;let s=0;if(l===lang.toLowerCase())s+=2;if(/google|natural|online|premium|enhanced/i.test(v.name))s+=3;if(NOVELTY.test(v.name))s-=10;if(s>bs){bs=s;best=v}}return bs>-5?best:null};
let VOL=1;try{const s=localStorage.getItem('kq-vol');if(s!==null)VOL=Math.min(1,Math.max(0,+s))}catch(_){}
const setVol=v=>{VOL=v;try{localStorage.setItem('kq-vol',String(v))}catch(_){};document.querySelectorAll('.q-vol input').forEach(r=>{r.value=v});document.querySelectorAll('.q-vol output').forEach(o=>{o.textContent=Math.round(v*100)})};
const volUI=()=>`<label class="q-vol"><span aria-hidden="true">🔈</span><input type="range" min="0" max="1" step="0.05" value="${VOL}" aria-label="音量"><span aria-hidden="true">🔊</span><output>${Math.round(VOL*100)}</output></label>`;
const bindVol=root=>root.querySelectorAll('.q-vol input').forEach(r=>{r.oninput=()=>setVol(+r.value);r.onchange=()=>say(D.words[0].w)});
const S=window.speechSynthesis;const say=t=>{if(!S)return;S.cancel();const u=new SpeechSynthesisUtterance(t);u.lang=D.tts;const v=pickVoice(S.getVoices(),D.tts);if(v)u.voice=v;u.rate=.9;u.volume=VOL;S.speak(u)};
const hasVoice=()=>{const vs=S?S.getVoices():[];return !vs.length||vs.some(v=>v.lang.replace('_','-').toLowerCase().startsWith(D.tts.slice(0,2)))};
const voiceNote=()=>{if(!S||hasVoice()||document.querySelector('.q-voice'))return;const iOS=/iP(hone|ad|od)/.test(navigator.userAgent)||(navigator.platform==='MacIntel'&&navigator.maxTouchPoints>1);
app.insertAdjacentHTML('beforebegin',`<p class="q-voice">この端末には${esc(D.name)}の読み上げの声が入っていないため、音声が出ません。${iOS?'iPhone・iPad は「設定」→「アクセシビリティ」→「読み上げコンテンツ」→「声」から'+esc(D.name)+'の声を追加すると聞けるようになります。':'端末やブラウザの設定で'+esc(D.name)+'の音声(読み上げ)を追加するか、Chrome などほかのブラウザでお試しください。'}</p>`)};
if(S){voiceNote();S.addEventListener&&S.addEventListener('voiceschanged',voiceNote)}
const esc=s=>String(s).replace(/[&<>"]/g,c=>({'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;'}[c]));
const CJK=/^(ko|zh)$/.test(D.lang),ex_=x=>x.replace(/[.*+?^${}()|[\]\\]/g,'\\$&');
const re_=w=>w.f?new RegExp(CJK?ex_(w.f):'(?<!\\p{L})'+ex_(w.f)+'(?!\\p{L})','giu'):new RegExp('(?<!\\p{L})'+ex_(w.w)+'\\p{L}*','giu');
const hl=w=>esc(w.e).replace(re_(w),m=>`<b class="qz-hl">${m}</b>`);
const ic={ok:'<svg viewBox="0 0 24 24"><path d="M5 12.5l4.5 4.5L19 7.5" fill="none" stroke="currentColor" stroke-width="2.4" stroke-linecap="round" stroke-linejoin="round"/></svg>',
hint:'<svg viewBox="0 0 24 24"><path d="M9 18h6M10 21h4M12 3a6 6 0 0 0-3.6 10.8c.6.5 1 1.2 1 2V16h5.2v-.2c0-.8.4-1.5 1-2A6 6 0 0 0 12 3z" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linejoin="round"/></svg>',
vol:'<svg viewBox="0 0 24 24"><path d="M4 8h4M4 16h4M12 8h8M12 16h8" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round"/><circle cx="10" cy="8" r="2.2" fill="none" stroke="currentColor" stroke-width="1.8"/><circle cx="10" cy="16" r="2.2" fill="none" stroke="currentColor" stroke-width="1.8"/></svg>',
spk:'<svg viewBox="0 0 24 24"><path d="M4 9v6h4l5 4V5L8 9H4z" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linejoin="round"/><path d="M16 8.5a5 5 0 0 1 0 7M18.5 6a8.5 8.5 0 0 1 0 12" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round"/></svg>'};
/* 絵の先読みは、いま出ている問題と次の2問のぶんだけ(全単語を一度に読むとサーバーの制限にかかる) */
const pre=new Set(),preload=u=>{if(!u||pre.has(u))return;pre.add(u);const im=new Image();im.src=u};
const optsOf=c=>{if(c.opts)return c.opts;const w=c.w,k=c.k;
const ok_=x=>x.id!==w.id&&x.w.toLowerCase()!==w.w.toLowerCase()&&x.m!==w.m&&(k==='txt'||k==='ear'||x.xi);const same=W.filter(x=>x.p===w.p&&ok_(x));const pool=same.length>=3?same:W.filter(ok_);
return c.opts=shuf([w,...shuf(pool).slice(0,3)])};
const warm=c=>{if(!c)return;preload(c.w.xi);if(c.k==='pic'||c.k==='ex')optsOf(c).forEach(o=>preload(o.xi))};
const ROUNDS=['pic','txt','ex'],SET=10;
function home(){const n=learned();app.innerHTML=`<div class="q-card q-home">
${BOOKS.length?`<button type="button" class="q-book" id="bk" style="--bc:${book?book.c:'#5A6178'}"><span class="q-book-l">単語帳</span><b>${esc(book?book.t:'すべての単語')}</b>${book&&book.s?`<small>${esc(book.s)}</small>`:''}<span class="q-book-c">変更 ›</span></button>`:''}
<p class="q-stat">習得済み <b>${n}</b> / ${WB.length}語<span class="q-bar"><i style="width:${WB.length?n/WB.length*100:0}%"></i></span></p>
<p class="q-how">1回で<b>${SET}語</b>を覚えます。1つの単語が「絵で選ぶ」「意味を選ぶ」「例文に合う絵を選ぶ」の3つの形で、ばらばらの順番に出ます。まちがえた問題は、少しあとにもう一度出ます。ときどき習得済みの単語も復習で出ます。</p>
<p class="q-lbl">読み上げの音量</p>${volUI()}
<button class="q-go" type="button" id="go">はじめる</button>
${window.kqSync?kqSync.panel():''}
${n?'<button class="q-reset" type="button" id="rs">記録を消す</button>':''}</div>`;
const bk=$('#bk');if(bk)bk.onclick=books;bindVol(app);bindSync();$('#go').onclick=()=>{if(S){const u=new SpeechSynthesisUtterance(' ');u.lang=D.tts;u.volume=0;S.speak(u)}pickSet()};
const r=$('#rs');if(r)r.onclick=()=>{if(r.dataset.ok){mem={};save(mem);home()}else{r.dataset.ok=1;r.textContent='もう一度押すと消えます'}}}
function books(){const cur=book?book.id:'';const row=(b,g)=>{const ws=b?b.ids.map(i=>W[i]).filter(Boolean):W,d=ws.filter(isDone).length,on=cur===(b?b.id:''),k=b?b.k:'全';
 return `<button type="button" class="bk2-r${on?' on':''}" style="--bc:${g?g.c:'#4A5468'}" data-b="${b?esc(b.id):''}" aria-pressed="${on}"><span class="bk2-k${k.length>3?' sm':''}">${esc(k)}</span><span class="bk2-m"><span class="bk2-t">${esc(b?b.t:'すべての単語')}${on?'<em>学習中</em>':''}</span>${b&&b.s?`<span class="bk2-s">${esc(b.s)}</span>`:''}<span class="bk2-bar"><i style="width:${ws.length?d/ws.length*100:0}%"></i></span></span><span class="bk2-c"><b>${d}</b>/${ws.length}語</span></button>`};
app.innerHTML=`<div class="bk2"><div class="bk-top"><button type="button" class="qz-back">‹ 戻る</button><p>単語帳を選ぶ</p></div>
<div class="bk2-list">${row(null,null)}</div>
${BOOKS.map(g=>`<section class="bk2-sec" style="--bc:${g.c}"><h3 class="bk2-h">${esc(g.g)}<small>${g.b.length}冊</small></h3><div class="bk2-list">${g.b.map(b=>row(b,g)).join('')}</div></section>`).join('')}
<p class="small bk-note">試験別の単語帳は、CEFR(A1〜C1)をもとにした難しさの目安で分けたもので、各試験の公式の単語リストではありません。同じ単語が別の単語帳に入っていることもあります。習得済みの記録は単語帳どうしで共通です。</p></div>`;
app.querySelector('.qz-back').onclick=home;
app.querySelectorAll('.bk2-r').forEach(c=>c.onclick=()=>{setBook(c.dataset.b?findB(c.dataset.b):null);renderList();home();scrollTo({top:app.getBoundingClientRect().top+scrollY-80})});
scrollTo({top:app.getBoundingClientRect().top+scrollY-80})}
function pickSet(){const fresh=shuf(WB.filter(w=>!isDone(w))),done_=shuf(WB.filter(isDone));
 // 習得済みの単語は、ときどき(およそ2回に1回、1〜2語)復習として混ぜる。未習得が足りないときは習得済みで埋める
 let nRev=done_.length?(Math.random()<.5?(done_.length>=20&&Math.random()<.5?2:1):0):0;if(fresh.length<SET)nRev=Math.max(nRev,SET-fresh.length);
 nRev=Math.min(nRev,done_.length);start(fresh.slice(0,SET-nRev),done_.slice(0,nRev))}
function start(words,rev=[]){let qs=[];ROUNDS.forEach(k=>words.forEach(w=>qs.push({w,k:(k!=='txt'&&!w.xi)?'txt':k})));
rev.forEach(w=>{const ks=w.xi?ROUNDS:['txt'];qs.push({w,k:ks[Math.random()*ks.length|0],rev:1})});
for(let t=0;t<50;t++){qs=shuf(qs);if(qs.every((x,j)=>!j||qs[j-1].w!==x.w))break}
st={words,rev,qs,i:0,ok:0,miss:{},revBack:[],done:false,prev:null};q()}
function q(){const cur=st.qs[st.i],w=cur.w,k=cur.k;st.k=k;st.hint=0;
const opts=optsOf(cur);
const pv=st.prev?`<div class="qz-prev ${st.prev.ok?'g':'b'}"><span class="qz-mk">${st.prev.ok?'○':'×'}</span><span><b lang="${D.tts}">${esc(st.prev.w.w)}</b><small>(${D.ps[st.prev.w.p]}) ${esc(st.prev.w.m)}</small></span></div>`:'<div class="qz-prev"></div>';
const prompt=k==='ex'?`<p class="qz-sent" lang="${D.tts}">${hl(w)}</p>`
 :k==='ear'?`<button class="qz-ear" type="button" aria-label="もう一度聞く">${ic.spk}</button>`
 :`<p class="qz-word" lang="${D.tts}">${esc(w.w)}</p>${w.ipa?`<p class="qz-ipa">${esc(w.ipa)}</p>`:''}`;
const ob=o=>k==='ex'?`<button type="button" class="qz-o pic" data-w="${esc(o.id)}"><img src="${o.xi}" alt="" width="400" height="300"></button>`
 :k==='pic'?`<button type="button" class="qz-o pic" data-w="${esc(o.id)}"><img src="${o.xi}" alt="" width="400" height="300"><span class="qz-cap">${esc(o.m)}</span></button>`
 :`<button type="button" class="qz-o txt" data-w="${esc(o.id)}">${esc(o.m)}</button>`;
app.innerHTML=`<div class="qz">
<div class="qz-top"><button type="button" class="qz-back">‹ 戻る</button>${pv}</div>
<div class="qz-prog"><i style="width:${st.i/st.qs.length*100}%"></i></div><p class="qz-cnt">${st.i+1} / ${st.qs.length}</p>
<div class="qz-stage"><div class="qz-card">${cur.rev?'<span class="qz-rev">復習</span>':''}${prompt}<p class="qz-hint" hidden></p></div>
<div class="qz-opts ${k==='ex'||k==='pic'?'grid':'list'}">${opts.map(ob).join('')}</div>
<div class="qz-fb" role="dialog" aria-live="polite"></div></div>
<div class="qz-bar"><button type="button" class="qz-b" data-a="know" aria-label="もう覚えた">${ic.ok}<small>覚えた</small></button><button type="button" class="qz-b" data-a="hint" aria-label="ヒント">${ic.hint}<small>ヒント</small></button><button type="button" class="qz-b" data-a="spk" aria-label="音声">${ic.spk}<small>音声</small></button><button type="button" class="qz-b" data-a="vol" aria-label="音量">${ic.vol}<small>音量</small></button></div><div class="qz-volbox" hidden>${volUI()}</div></div>`;
warm(cur);warm(st.qs[st.i+1]);warm(st.qs[st.i+2]);
setTimeout(()=>say(k==='ex'?w.e:w.w),200);
app.querySelector('.qz-back').onclick=home;bindVol(app);const ear=app.querySelector('.qz-ear');if(ear)ear.onclick=()=>say(w.w);
app.querySelectorAll('.qz-b').forEach(b=>b.onclick=()=>{const a=b.dataset.a;
 if(a==='spk')say(k==='ex'?w.e:w.w);
 if(a==='vol'){const vb=app.querySelector('.qz-volbox');vb.hidden=!vb.hidden;b.classList.toggle('on',!vb.hidden)}
 if(a==='hint'){const h=app.querySelector('.qz-hint');st.hint++;h.hidden=false;h.innerHTML=k==='ex'?esc(w.t||''):w.e?`<span lang="${D.tts}">${esc(w.e)}</span><br>${esc(w.t)}`:`${esc(D.pos[w.p])}・${esc(w.w[0])}…`}
 if(a==='know'&&!st.done){mem[w.id]=2;save(mem);renderList();st.qs=st.qs.filter((x,j)=>j<=st.i||x.w!==w);answer(w,true,null,true)}});
app.querySelectorAll('.qz-o').forEach(b=>b.onclick=()=>{if(st.done)return;answer(w,b.dataset.w===w.id,b)});st.done=false}
function answer(w,good,btn,skip){st.done=true;app.querySelectorAll('.qz-o').forEach(x=>{x.disabled=true;if(x.dataset.w===w.id)x.classList.add('ok')});
if(btn&&!good)btn.classList.add('ng');
if(good)st.ok++;else{st.miss[w.id]=(st.miss[w.id]||0)+1;if(st.qs[st.i].rev&&isDone(w)){mem[w.id]=0;save(mem);st.revBack.push(w)}if(st.miss[w.id]<=2)st.qs.splice(Math.min(st.i+4,st.qs.length),0,{w,k:st.qs[st.i].k})}
st.prev={w,ok:good};const first=!skip&&!seen.has(w.id);seen.add(w.id);saveSeen();
const nx=()=>{st.i++;st.i<st.qs.length?q():done()};
if(good&&!first){say(w.w);app.querySelector('.qz-card').insertAdjacentHTML('beforeend','<span class="qz-maru">○</span>');setTimeout(nx,skip?250:850);return}
if(good)app.querySelector('.qz-card').insertAdjacentHTML('beforeend','<span class="qz-maru">○</span>');
say(w.w);const fb=app.querySelector('.qz-fb');fb.innerHTML=`${first?'<p class="qz-new">はじめての単語</p>':''}<div class="qz-ans${good?' ok':''}">${w.xi?`<img src="${w.xi}" alt="" width="400" height="300">`:''}<div><p class="qz-aw"><b lang="${D.tts}">${esc(w.w)}</b> ${w.ipa?`<span>${esc(w.ipa)}</span>`:''}</p><p class="qz-am">(${D.ps[w.p]}) ${esc(w.m)}</p>${w.e?`<p class="qz-ae" lang="${D.tts}">${hl(w)}</p><p class="qz-at">${esc(w.t)}</p>`:''}</div></div><button type="button" class="q-go">次へ →</button>`;
const go=fb.querySelector('.q-go');go.onclick=nx;try{go.focus({preventScroll:true})}catch(_){}}
function done(){
st.words.forEach(w=>{if(isDone(w)&&!st.miss[w.id])return;mem[w.id]=st.miss[w.id]?0:(mem[w.id]||0)+1});save(mem);renderList();
const perfect=st.words.filter(w=>!st.miss[w.id]).length,n=st.words.length;
const msg=perfect===n?'パーフェクト！':perfect>=8?'よくできました！':perfect>=5?'あと少し！':'くり返すほど、覚えられます。';
app.innerHTML=`<div class="q-card q-res"><p class="q-score"><b>${perfect}</b> / ${n}語</p><p class="q-msg">${msg}</p><p class="small">一度もまちがえなかった単語の数です(全${st.qs.length}問)。</p>
<ul class="q-miss">${st.words.map(w=>`<li class="${st.miss[w.id]?'b':'g'}"><span class="q-mk">${st.miss[w.id]?'×':'○'}</span>${w.xi?`<img src="${w.xi}" alt="" width="64" height="48">`:''}<div class="q-mw"><p><button class="say sm" type="button" data-say="${esc(w.w)}" data-lang="${D.tts}" aria-label="読み上げる">▶</button><b lang="${D.tts}">${esc(w.w)}</b><span>${esc(w.m)}</span></p>${w.e?`<p class="q-mx" lang="${D.tts}">${esc(w.e)}</p>`:''}</div></li>`).join('')}</ul>
${st.rev.length?`<p class="q-lbl">復習した習得済みの単語</p><ul class="q-miss">${st.rev.map(w=>`<li class="${st.miss[w.id]?'b':'g'}"><span class="q-mk">${st.miss[w.id]?'×':'○'}</span><div class="q-mw"><p><b lang="${D.tts}">${esc(w.w)}</b><span>${esc(w.m)}</span></p><p class="q-mx">${st.miss[w.id]?'まちがえたので「まだ覚えていない単語」に戻しました':'習得済みのままです'}</p></div></li>`).join('')}</ul>`:''}${Object.keys(st.miss).length?'<button class="q-go" type="button" id="again">まちがえた単語をもう一度</button>':''}<button class="q-go" type="button" id="next">次の10語へ</button>
<button class="q-sub" type="button" id="back">最初の画面へ</button><p class="small">1回の学習で一度もまちがえなかった単語は、2回そろうと「習得済み」になります(✓「覚えた」を押した単語はすぐに)。習得済みの単語もときどき復習で出て、まちがえると「まだ覚えていない単語」に戻ります。記録はこの端末のブラウザにだけ保存されます。</p></div>`;
const a=$('#again');if(a)a.onclick=()=>start([...st.words,...st.rev].filter(w=>st.miss[w.id]));$('#next').onclick=()=>$('#go')?0:(home(),$('#go').click());$('#back').onclick=home}
function renderList(){const box=document.getElementById('qlist');if(!box)return;
const row=w=>`<li data-w="${esc(w.id)}" tabindex="0" role="button" aria-label="${esc(w.w)} のカードを開く"><button class="say sm" type="button" data-say="${esc(w.w)}" data-lang="${D.tts}" aria-label="読み上げる">▶</button>${w.xi?`<img src="${w.xi}" alt="" width="64" height="48" loading="lazy">`:''}<div class="ql-w"><p><b lang="${D.tts}">${esc(w.w)}</b>${w.ipa?`<span class="ql-ipa">${esc(w.ipa)}</span>`:''}<span class="ql-m">(${D.ps[w.p]}) ${esc(w.m)}</span></p></div><button type="button" class="ql-mv" data-w="${esc(w.id)}">${isDone(w)?'未習得に戻す':'習得済みにする'}</button></li>`;
const a=WB.filter(w=>!isDone(w)),d=WB.filter(isDone),op=box.dataset.open||'todo';
box.innerHTML=`<div class="ql-tabs"><button type="button" data-t="todo" class="${op==='todo'?'on':''}">まだ覚えていない単語 <b>${a.length}</b></button><button type="button" data-t="done" class="${op==='done'?'on':''}">習得済み <b>${d.length}</b></button></div>
<ul class="ql">${(op==='todo'?a:d).map(row).join('')||`<li class="ql-empty">${op==='todo'?'すべて習得済みです！':'まだありません。クイズで覚えるか、「習得済みにする」を押すとここに入ります。'}</li>`}</ul>`;
box.querySelectorAll('.ql-tabs button').forEach(t=>t.onclick=()=>{box.dataset.open=t.dataset.t;renderList()});
box.querySelectorAll('.ql-mv').forEach(m=>m.onclick=e=>{e.stopPropagation();const w=W.find(x=>x.id===m.dataset.w);mem[w.id]=isDone(w)?0:2;save(mem);renderList();if(document.querySelector('.q-home'))home()});
const list=op==='todo'?a:d;
box.querySelectorAll('.ql li[data-w]').forEach(li=>{const go=()=>wcard(list,list.findIndex(x=>x.id===li.dataset.w));li.onclick=e=>{if(e.target.closest('.say,.ql-mv'))return;go()};li.onkeydown=e=>{if(e.key==='Enter'||e.key===' '){e.preventDefault();go()}}})}
/* 単語カード(一覧からタップで開く) */
let wcEl=null,wcBack=null;
function wcClose(){if(!wcEl)return;wcEl.remove();wcEl=null;document.body.classList.remove('wc-open');document.removeEventListener('keydown',wcKey);if(wcBack)try{wcBack.focus({preventScroll:true})}catch(_){}}
function wcKey(e){if(!wcEl)return;if(e.key==='Escape')wcClose();else if(e.key==='ArrowRight')wcEl.querySelector('.wc-nx')?.click();else if(e.key==='ArrowLeft')wcEl.querySelector('.wc-pv')?.click()}
function wcard(list,i){if(i<0||!list[i])return;const w=list[i];if(!wcEl){wcBack=document.activeElement;wcEl=document.createElement('div');wcEl.className='wc';wcEl.setAttribute('role','dialog');wcEl.setAttribute('aria-modal','true');document.body.appendChild(wcEl);document.body.classList.add('wc-open');document.addEventListener('keydown',wcKey)}
wcEl.innerHTML=`<div class="wc-bg"></div><div class="wc-card"><button type="button" class="wc-x" aria-label="閉じる">×</button>
${w.xi?`<img class="wc-img" src="${w.xi}" alt="">`:''}
<div class="wc-body"><p class="wc-w"><b lang="${D.tts}">${esc(w.w)}</b><button class="say sm" type="button" data-say="${esc(w.w)}" data-lang="${D.tts}" aria-label="単語を読み上げる">▶</button></p>
${w.ipa?`<p class="wc-ipa">${esc(w.ipa)}</p>`:''}<p class="wc-m"><span>${D.ps[w.p]}</span>${esc(w.m)}</p>
${w.e?`<div class="wc-ex"><p lang="${D.tts}"><span>${hl(w)}</span><button class="say sm" type="button" data-say="${esc(w.e)}" data-lang="${D.tts}" aria-label="例文を読み上げる">▶</button></p><p class="wc-t">${esc(w.t)}</p></div>`:''}
<button type="button" class="wc-mv">${isDone(w)?'未習得に戻す':'✓ 習得済みにする'}</button></div>
<div class="wc-nav"><button type="button" class="wc-pv" ${i?'':'disabled'} aria-label="前の単語">‹</button><span>${i+1} / ${list.length}</span><button type="button" class="wc-nx" ${i<list.length-1?'':'disabled'} aria-label="次の単語">›</button></div></div>`;
wcEl.querySelector('.wc-bg').onclick=wcClose;wcEl.querySelector('.wc-x').onclick=wcClose;
wcEl.querySelector('.wc-pv').onclick=()=>wcard(list,i-1);wcEl.querySelector('.wc-nx').onclick=()=>wcard(list,i+1);
wcEl.querySelector('.wc-mv').onclick=()=>{mem[w.id]=isDone(w)?0:2;save(mem);const b=wcEl.querySelector('.wc-mv');b.textContent=isDone(w)?'未習得に戻す':'✓ 習得済みにする';b.classList.toggle('on',isDone(w));renderList();if(document.querySelector('.q-home'))home()};
let sx=null;const c=wcEl.querySelector('.wc-card');c.ontouchstart=e=>{sx=e.touches[0].clientX};c.ontouchend=e=>{if(sx===null)return;const dx=e.changedTouches[0].clientX-sx;sx=null;if(Math.abs(dx)>60)wcard(list,dx<0?i+1:i-1)};
try{wcEl.querySelector('.wc-x').focus({preventScroll:true})}catch(_){};say(w.w)}
renderList();
/* 引き継ぎ(端末間の同期): 中身は kqSync(四択クイズとフラッシュカードの記録をまとめる) */
const IDS=W.map(w=>w.id);
const bindSync=()=>{if(window.kqSync)kqSync.bind(IDS,syncAsk)};
function syncAsk(d){kqSync.ask(app,d,()=>{mem=load();seen=new Set();try{seen=new Set(JSON.parse(localStorage.getItem(SK)||'[]'))}catch(_){}Object.keys(mem).forEach(id=>seen.add(id));
 try{const sv=localStorage.getItem('kq-vol');if(sv!==null)VOL=Math.min(1,Math.max(0,+sv))}catch(_){}renderList();home()},()=>home())}
const chk=async()=>{const d=window.kqSync?await kqSync.fromHash(IDS):null;if(d){syncAsk(d);return true}return false};
window.addEventListener('hashchange',()=>{chk().then(ok=>{if(ok)scrollTo({top:app.getBoundingClientRect().top+scrollY-80})})});
chk().then(ok=>{if(!ok)home()})})();
</script>"""


def word_app_page(key, words, books=None):
    en, ja, hello, code, color, _ = LANGS[key]
    import json
    name = WORD_APP_TITLE[key]
    data = json.dumps({"lang": key, "tts": code, "name": ja, "words": words, "pos": POS, "ps": POS_S, "books": books or []}, ensure_ascii=False, separators=(",", ":")).replace("</", "<\\/")
    title = f"{name}{len(words)}の四択クイズ"
    lists = "".join(f'<tr><th lang="{code}"><button class="say sm" type="button" data-say="{esc(w["w"])}" data-lang="{code}" aria-label="読み上げる">▶</button>{esc(w["w"])}<span class="v-ipa">{esc(w.get("ipa", ""))}</span></th><td>{esc(w["m"])}{f'<img class="v-xpic" src="{w["xi"]}" alt="" width="120" height="90" loading="lazy">' if w.get("xi") else ""}</td><td class="v-memo">{POS[w["p"]]}</td></tr>' for w in words)
    body = f"""<section class="l-head" style="--c:{color}"><div class="in"><p class="kicker">APP · {en}</p><h1>{esc(title)}</h1>
<p>基本の{name}を{len(words)}語。発音・例文・イラストつき。1回10語を、絵・意味・例文の3つの形でランダムに出題します。</p>
<p class="app-x"><a href="/apps/flash-{key}/">イラストのフラッシュカードで覚える →</a> <a href="/apps/listen-{key}/">例文の聞き取りパズル →</a></p></div></section>
<section class="sec in quiz-app" style="--c:{color}"><div id="qa"><noscript>このアプリは JavaScript をオンにすると使えます。</noscript></div>
<script type="application/json" id="qdata">{data}</script>
<div id="qlist"><details class="q-list"><summary>収録している{len(words)}語の一覧</summary><div class="vocab-wrap"><table class="vocab"><thead><tr><th>ことば</th><th>意味</th><th>品詞</th></tr></thead><tbody>{lists}</tbody></table></div></details></div></section>"""
    return page(title, body, f"基本の{name}{len(words)}語を四択クイズで覚える無料アプリ。音声つき、まちがえた単語だけの復習もできます。", f"/apps/words-{key}/") .replace("</body>", SYNC_JS + QUIZ_JS + "\n</body>")


# ---------- アプリ: 単語イラストのフラッシュカード ----------
# 四択クイズと同じ単語・同じイラスト(img/words/ex/)を使う。記録は kf-<言語> に別に保存(クイズの習得済みとは別)。
FLASH_JS = r"""<script>
(()=>{const D=JSON.parse(document.getElementById('fdata').textContent);const W=D.words.filter(w=>w.xi),KEY='kf-'+D.lang,IDS=D.words.map(w=>w.id);
const $=s=>document.querySelector(s),app=$('#fa');
const esc=s=>String(s).replace(/[&<>"]/g,c=>({'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;'}[c]));
const get=(k,d)=>{try{const v=localStorage.getItem(k);return v===null?d:JSON.parse(v)}catch(_){return d}},put=(k,v)=>{try{localStorage.setItem(k,JSON.stringify(v))}catch(_){}};
if(window.kqLink)kqLink.unify(D.lang);let mem=get(KEY,{})||{};const known=w=>(mem[w.id]||0)>=1,save=()=>{put(KEY,mem);if(window.kqLink)kqLink.fromF(D.lang,mem)};
let opt=Object.assign({ord:'rnd'},get('kf-opt',{}));
/* 単語帳(クイズと同じ分け方。選択はこの端末に保存) */
const BOOKS=D.books||[],BK=KEY+'-book';const findB=id=>{for(const g of BOOKS)for(const b of g.b)if(b.id===id)return Object.assign({g:g.g,c:g.c},b);return null};
let book=null,WB=W;const setBook=b=>{book=b;WB=b?b.ids.map(i=>D.words[i]).filter(w=>w&&w.xi):W;try{b?localStorage.setItem(BK,b.id):localStorage.removeItem(BK)}catch(_){}};
try{const b=findB(localStorage.getItem(BK));if(b)setBook(b)}catch(_){}
const shuf=a=>{a=a.slice();for(let i=a.length-1;i>0;i--){const j=Math.random()*(i+1)|0;[a[i],a[j]]=[a[j],a[i]]}return a};
/* 読み上げ(音量はクイズと共通) */
const NOVELTY=/^(Albert|Bad News|Bahh|Bells|Boing|Bubbles|Cellos|Eddy|Flo|Fred|Good News|Grandma|Grandpa|Jester|Junior|Kathy|Organ|Ralph|Reed|Rocko|Sandy|Shelley|Superstar|Trinoids|Whisper|Wobble|Zarvox)\b/i;
const pickVoice=(vs,lang)=>{const p=lang.slice(0,2).toLowerCase();let best=null,bs=-1;for(const v of vs){const l=v.lang.replace('_','-').toLowerCase();if(!l.startsWith(p))continue;let s=0;if(l===lang.toLowerCase())s+=2;if(/google|natural|online|premium|enhanced/i.test(v.name))s+=3;if(NOVELTY.test(v.name))s-=10;if(s>bs){bs=s;best=v}}return bs>-5?best:null};
let VOL=1;const loadVol=()=>{try{const s=localStorage.getItem('kq-vol');if(s!==null)VOL=Math.min(1,Math.max(0,+s))}catch(_){}};loadVol();
const S=window.speechSynthesis;const say=t=>{if(!S||!t)return;S.cancel();const u=new SpeechSynthesisUtterance(t);u.lang=D.tts;const v=pickVoice(S.getVoices(),D.tts);if(v)u.voice=v;u.rate=.95;u.volume=VOL;S.speak(u)};
const setVol=v=>{VOL=v;try{localStorage.setItem('kq-vol',String(v))}catch(_){};document.querySelectorAll('.q-vol output').forEach(o=>{o.textContent=Math.round(v*100)})};
const volUI=()=>`<label class="q-vol"><span aria-hidden="true">🔈</span><input type="range" min="0" max="1" step="0.05" value="${VOL}" aria-label="音量"><span aria-hidden="true">🔊</span><output>${Math.round(VOL*100)}</output></label>`;
const CJK=/^(ko|zh)$/.test(D.lang),ex_=x=>x.replace(/[.*+?^${}()|[\]\\]/g,'\\$&');
const re_=w=>w.f?new RegExp(CJK?ex_(w.f):'(?<!\\p{L})'+ex_(w.f)+'(?!\\p{L})','giu'):new RegExp('(?<!\\p{L})'+ex_(w.w)+'\\p{L}*','giu');
const hl=w=>esc(w.e).replace(re_(w),m=>`<b class="qz-hl">${m}</b>`);
const pre=new Set(),preload=w=>{if(!w||pre.has(w.xi))return;pre.add(w.xi);const im=new Image();im.src=w.xi};
const ORDS=[['rnd','ランダム'],['seq','単語帳の順']];
const seg=(k,items)=>`<div class="fc-seg" data-k="${k}">${items.map(([v,t])=>`<button type="button" data-v="${v}" class="${opt[k]===v?'on':''}" aria-pressed="${opt[k]===v}">${t}</button>`).join('')}</div>`;
const top_=()=>scrollTo({top:app.getBoundingClientRect().top+scrollY-80});
let st={on:false},last=null;
function home(){st.on=false;const n=WB.filter(known).length,todo=WB.length-n;
app.innerHTML=`<div class="q-card q-home fc-home">
${last&&last.n?`<p class="q-sync-ok">さっきは ${last.n}枚めくりました${last.ok>0?`(「覚えた」${last.ok}枚)`:''}</p>`:''}
${BOOKS.length?`<button type="button" class="q-book" id="bk" style="--bc:${book?book.c:'#5A6178'}"><span class="q-book-l">単語帳</span><b>${esc(book?book.t:'すべての単語')}</b>${book&&book.s?`<small>${esc(book.s)}</small>`:''}<span class="q-book-c">変更 ›</span></button>`:''}
<p class="q-stat">覚えたカード <b>${n}</b> / ${WB.length}枚<span class="q-bar"><i style="width:${WB.length?n/WB.length*100:0}%"></i></span></p>
${todo?`<button class="q-go" type="button" id="go">はじめる<small>まだ覚えていない${todo}枚を、続けてめくります</small></button>`:'<p class="fc-all">この単語帳のカードは、すべて覚えました！</p>'}
${n?`<button class="q-go fc-go2" type="button" id="rv">覚えたカードを見直す<small>${n}枚</small></button>`:''}
<p class="q-how">絵が出ると単語を読み上げます。タップするたびに 絵 → 答え → 次の絵 と進むので、止まらずに次々めくれます(左にスワイプで次へ、右にスワイプか「‹ 前へ」で戻る)。覚えたカードは「覚えた」を押しておくと、次からは出なくなります。押さなくても、そのまま次へ進めます。やめたいときは「‹ 戻る」。パソコンでは スペースか → で進む・← で戻る・↑ で覚えた。</p>
<p class="q-lbl">出す順番</p>${seg('ord',ORDS)}
<p class="q-lbl">読み上げの音量</p>${volUI()}
<p class="fc-quiz"><a href="/apps/words-${D.lang}/">覚えたら、四択クイズで確かめる →</a></p>
${window.kqSync?kqSync.panel():''}
${n?'<button class="q-reset" type="button" id="rs">記録を消す</button>':''}</div>`;
const bk=$('#bk');if(bk)bk.onclick=books;
app.querySelectorAll('.fc-seg button').forEach(b=>b.onclick=()=>{opt[b.parentNode.dataset.k]=b.dataset.v;put('kf-opt',opt);app.querySelectorAll('.fc-seg button').forEach(x=>{const on=x===b;x.classList.toggle('on',on);x.setAttribute('aria-pressed',on)})});
app.querySelectorAll('.q-vol input').forEach(r=>{r.oninput=()=>setVol(+r.value);r.onchange=()=>say(WB[0]&&WB[0].w)});
const unlock=()=>{if(S){const u=new SpeechSynthesisUtterance(' ');u.lang=D.tts;u.volume=0;S.speak(u)}};
const go=$('#go');if(go)go.onclick=()=>{unlock();start('new')};const rv=$('#rv');if(rv)rv.onclick=()=>{unlock();start('rev')};
if(window.kqSync)kqSync.bind(IDS,syncAsk);
const r=$('#rs');if(r)r.onclick=()=>{if(r.dataset.ok){mem={};save();last=null;home()}else{r.dataset.ok=1;r.textContent='もう一度押すと消えます'}}}
function syncAsk(d){kqSync.ask(app,d,()=>{mem=get(KEY,{})||{};loadVol();home()},home);top_()}
function books(){const cur=book?book.id:'';const row=(b,g)=>{const ws=b?b.ids.map(i=>D.words[i]).filter(w=>w&&w.xi):W,d=ws.filter(known).length,on=cur===(b?b.id:''),k=b?b.k:'全';
 return `<button type="button" class="bk2-r${on?' on':''}" style="--bc:${g?g.c:'#4A5468'}" data-b="${b?esc(b.id):''}" aria-pressed="${on}"><span class="bk2-k${k.length>3?' sm':''}">${esc(k)}</span><span class="bk2-m"><span class="bk2-t">${esc(b?b.t:'すべての単語')}${on?'<em>学習中</em>':''}</span>${b&&b.s?`<span class="bk2-s">${esc(b.s)}</span>`:''}<span class="bk2-bar"><i style="width:${ws.length?d/ws.length*100:0}%"></i></span></span><span class="bk2-c"><b>${d}</b>/${ws.length}枚</span></button>`};
app.innerHTML=`<div class="bk2"><div class="bk-top"><button type="button" class="qz-back">‹ 戻る</button><p>単語帳を選ぶ</p></div>
<div class="bk2-list">${row(null,null)}</div>
${BOOKS.map(g=>`<section class="bk2-sec" style="--bc:${g.c}"><h3 class="bk2-h">${esc(g.g)}<small>${g.b.length}冊</small></h3><div class="bk2-list">${g.b.map(b=>row(b,g)).join('')}</div></section>`).join('')}
<p class="small bk-note">試験別の単語帳は、CEFR(A1〜C1)をもとにした難しさの目安で分けたもので、各試験の公式の単語リストではありません。</p></div>`;
app.querySelector('.qz-back').onclick=home;
app.querySelectorAll('.bk2-r').forEach(c=>c.onclick=()=>{setBook(c.dataset.b?findB(c.dataset.b):null);home();top_()});top_()}
/* 枚数は決めずに、山札から続けてめくる。タップで 絵→答え→次へ。「覚えた」は流れを止めない別ボタン */
function start(mode){let ws=mode==='rev'?shuf(WB.filter(known)).sort((a,b)=>(mem[a.id]||0)-(mem[b.id]||0)):WB.filter(w=>!known(w));if(mode!=='rev'&&opt.ord==='rnd')ws=shuf(ws);
 if(!ws.length)return home();st={on:true,mode,pool:ws,i:0,ok:0,total:ws.length,flip:false,busy:false};last={n:0,ok:0};card(true);top_()}
function front(w){return `<div class="fc-face fc-f"><img class="fc-img" src="${w.xi}" alt="" width="400" height="300"><button class="say fc-say" type="button" data-say="${esc(w.w)}" data-lang="${D.tts}" aria-label="もう一度聞く">▶</button></div>`}
function back(w){return `<div class="fc-face fc-b"><div class="fc-bd">
<p class="wc-w"><b lang="${D.tts}">${esc(w.w)}</b><button class="say sm" type="button" data-say="${esc(w.w)}" data-lang="${D.tts}" aria-label="単語を読み上げる">▶</button></p>
${w.ipa?`<p class="wc-ipa">${esc(w.ipa)}</p>`:''}<p class="wc-m"><span>${D.ps[w.p]}</span>${esc(w.m)}</p>
${w.e?`<div class="wc-ex"><p lang="${D.tts}"><span>${hl(w)}</span><button class="say sm" type="button" data-say="${esc(w.e)}" data-lang="${D.tts}" aria-label="例文を読み上げる">▶</button></p><p class="wc-t">${esc(w.t)}</p></div>`:''}</div></div>`}
const cur=()=>st.pool[st.i];
function acts(){const a=app.querySelector('.fc-acts');if(!a)return;const on=known(cur());
 const can=st.flip||st.i>0;
 a.innerHTML=`<button type="button" class="fc-pv"${can?'':' disabled'} aria-label="前へ">‹ 前へ<small>←</small></button><button type="button" class="fc-mk${on?' on':''}" aria-pressed="${on}">${on?'✓ 覚えた':'覚えた'}<small>↑</small></button><button type="button" class="q-go fc-nx">${st.flip?'次へ ›':'めくる'}<small>${st.flip?'→':'スペース'}</small></button>`;
 a.querySelector('.fc-pv').onclick=prev;a.querySelector('.fc-mk').onclick=mark;a.querySelector('.fc-nx').onclick=step}
function head(){st.ok=st.pool.filter(known).length;return `<p class="fc-cnt"><span class="fc-ok-n">覚えた <b>${st.ok}</b></span><span>のこり <b>${st.total-st.i}</b>枚</span></p>`}
function card(first,face,from){const w=cur();st.flip=!!face;st.busy=false;
if(first||!app.querySelector('.fc')){app.innerHTML=`<div class="fc"><div class="qz-top"><button type="button" class="qz-back">‹ 戻る</button><div class="fc-head"></div></div>
<div class="qz-prog"><i></i></div><div class="fc-stage"><div class="fc-card" tabindex="0" role="button"></div></div><div class="fc-acts"></div></div>`;
 app.querySelector('.qz-back').onclick=home;bindCard()}
app.querySelector('.fc-head').innerHTML=head();app.querySelector('.qz-prog i').style.width=(st.i/st.total*100)+'%';
const c=app.querySelector('.fc-card');c.style.transition='none';c.style.transform='';c.style.opacity='';c.className='fc-card '+(from?'inl':'in');
c.setAttribute('aria-label',st.flip?'次のカードへ':'カードをめくる');c.innerHTML=st.flip?back(w):front(w);
void c.offsetWidth;c.style.transition='';acts();
st.pool.slice(st.i+1,st.i+5).forEach(preload);if(!st.flip)say(w.w);
try{c.focus({preventScroll:true})}catch(_){}}
function bindCard(){const c=app.querySelector('.fc-card');
let sx=null,sy=0,dx=0,drag=false;
c.onpointerdown=e=>{if(st.busy||e.target.closest('button')||e.button>0)return;sx=e.clientX;sy=e.clientY;dx=0;drag=false};
c.onpointermove=e=>{if(sx===null)return;dx=e.clientX-sx;if(!drag&&Math.abs(dx)>10&&Math.abs(dx)>Math.abs(e.clientY-sy)){drag=true;try{c.setPointerCapture(e.pointerId)}catch(_){}}
 if(drag){c.style.transition='none';c.style.transform=`translateX(${dx}px) rotate(${dx/18}deg)`}};
c.onpointerup=()=>{if(sx===null)return;const was=drag;sx=null;c.style.transition='';
 if(!was){step();return}if(dx<-70)next(-1);else if(dx>70&&(st.flip||st.i>0))prev();else c.style.transform=''};
c.onpointercancel=()=>{sx=null;c.style.transition='';c.style.transform=''};
c.onkeydown=e=>{if(e.target===c&&e.key==='Enter'){e.preventDefault();step()}}}
/* タップ1回ごとに進む: 表なら裏へ、裏なら次の絵へ */
function step(){if(st.busy||!st.on)return;st.flip?next(-1):flip()}
function flip(to){if(to===undefined)to=true;if(st.busy||!st.on||st.flip===to)return;const c=app.querySelector('.fc-card');if(!c)return;const w=cur();st.busy=true;c.classList.remove('in','inl');c.classList.add('turn');
 setTimeout(()=>{st.flip=to;c.innerHTML=to?back(w):front(w);c.setAttribute('aria-label',to?'次のカードへ':'カードをめくる');
  c.classList.remove('turn');c.classList.add('turn2');acts();st.busy=false;if(!to)say(w.w)},70);
 setTimeout(()=>c.classList.remove('turn2'),160)}
function next(dir){if(st.busy||!st.on)return;st.busy=true;const c=app.querySelector('.fc-card');
 c.style.transition='transform .12s ease-in,opacity .12s';c.style.transform=`translateX(${dir>0?120:-120}%) rotate(${dir>0?12:-12}deg)`;c.style.opacity='0';
 st.i++;last.n=Math.max(last.n,st.i);setTimeout(()=>st.i<st.total?card():finish(),120)}
/* 戻る: 裏なら表へ、表なら前のカードの答えへ */
function prev(){if(st.busy||!st.on)return;if(st.flip){flip(false);return}if(st.i<1){const c=app.querySelector('.fc-card');if(c)c.style.transform='';return}
 st.busy=true;const c=app.querySelector('.fc-card');c.style.transition='transform .12s ease-in,opacity .12s';c.style.transform='translateX(120%) rotate(12deg)';c.style.opacity='0';
 st.i--;setTimeout(()=>card(false,true,1),120)}
/* 「覚えた」はいつでも付け外しできる。押しても次へは進まない */
function mark(){if(!st.on)return;const w=cur();if(known(w)){mem[w.id]=0;last.ok--}else{mem[w.id]=Math.max(1,mem[w.id]||0);last.ok++}save();acts();app.querySelector('.fc-head').innerHTML=head();
 const b=app.querySelector('.fc-mk');if(b){b.classList.add('pop');setTimeout(()=>b.classList.remove('pop'),180)}}
function finish(){st.on=false;app.innerHTML=`<div class="q-card q-res"><p class="q-score"><b>${st.total}</b>枚</p><p class="q-msg">${st.mode==='rev'?'覚えたカードを、ひととおり見直しました！':'この単語帳のカードを、ひととおりめくりました！'}</p>
<p class="small">「覚えた」が付いているカードは${st.pool.filter(known).length}枚です。覚えたカードは、いつでも「覚えたカードを見直す」で復習できます。</p>
<button class="q-go" type="button" id="back">最初の画面へ</button><p class="fc-quiz"><a href="/apps/words-${D.lang}/">四択クイズで確かめる →</a></p></div>`;last=null;$('#back').onclick=home;top_()}
document.addEventListener('keydown',e=>{if(!st.on||e.altKey||e.ctrlKey||e.metaKey)return;const t=e.target;if(t&&(t.tagName==='INPUT'||t.tagName==='TEXTAREA'))return;
 if((e.key===' '&&!(t&&t.tagName==='BUTTON'))||e.key==='ArrowRight'){e.preventDefault();step()}else if(e.key==='ArrowLeft'){e.preventDefault();prev()}else if(e.key==='ArrowUp'){e.preventDefault();mark()}});
if(!W.length){app.innerHTML='<p class="small">カードがありません。</p>';return}
const chk=async()=>{const d=window.kqSync?await kqSync.fromHash(IDS):null;if(d){syncAsk(d);return true}return false};
window.addEventListener('hashchange',()=>chk());
chk().then(ok=>{if(!ok)home()})})();
</script>"""


def flash_title(key):
    return f"{WORD_APP_TITLE[key]}イラストフラッシュカード"


def flash_app_page(key, words, books=None):
    en, ja, hello, code, color, _ = LANGS[key]
    import json
    name = WORD_APP_TITLE[key]
    data = json.dumps({"lang": key, "tts": code, "name": ja, "words": words, "ps": POS_S, "books": books or []}, ensure_ascii=False, separators=(",", ":")).replace("</", "<\\/")
    title = flash_title(key)
    n = sum(1 for w in words if w.get("xi"))
    body = f"""<section class="l-head" style="--c:{color}"><div class="in"><p class="kicker">APP · {en}</p><h1>{esc(title)}</h1>
<p>基本の{name}{n}語を、イラストのカードで覚えます。絵を見て思い出し、めくって答えを確かめるだけ。発音の音声と例文つきです。</p>
<p class="app-x"><a href="/apps/words-{key}/">四択クイズで確かめる →</a> <a href="/apps/listen-{key}/">例文の聞き取りパズル →</a></p></div></section>
<section class="sec in quiz-app fc-app" style="--c:{color}"><div id="fa"><noscript>このアプリは JavaScript をオンにすると使えます。</noscript></div>
<script type="application/json" id="fdata">{data}</script></section>"""
    return page(title, body, f"基本の{name}{n}語をイラストのフラッシュカードで覚える無料アプリ。絵を見て思い出し、めくって確かめるだけ。音声と例文つきで、覚えた/まだを記録できます。", f"/apps/flash-{key}/").replace("</body>", SYNC_JS + FLASH_JS + "\n</body>")


# ---------- アプリ: 例文の聞き取りパズル ----------
# 四択クイズと同じ単語の例文を読み上げ、抜けた単語をカードから順に選んで埋める。記録は kl-<言語>(id → 1〜3 の星。3 = 全部1回で聞き取れた)
LISTEN_JS = r"""<script>
(()=>{const D=JSON.parse(document.getElementById('ldata').textContent);const W=D.words.filter(w=>w.e),KEY='kl-'+D.lang,IDS=D.words.map(w=>w.id);
const $=s=>document.querySelector(s),app=$('#la');
const esc=s=>String(s).replace(/[&<>"]/g,c=>({'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;'}[c]));
const get=(k,d)=>{try{const v=localStorage.getItem(k);return v===null?d:JSON.parse(v)}catch(_){return d}},put=(k,v)=>{try{localStorage.setItem(k,JSON.stringify(v))}catch(_){}};
let rec=get(KEY,{})||{};const best=w=>rec[w.id]||0,perfect=w=>best(w)>=3,save=()=>put(KEY,rec);
let opt=Object.assign({ord:'rnd',nb:'2'},get('kl-opt',{}));
/* 単語帳(クイズと同じ分け方。選択はこの端末に保存) */
const BOOKS=D.books||[],BK=KEY+'-book';const findB=id=>{for(const g of BOOKS)for(const b of g.b)if(b.id===id)return Object.assign({g:g.g,c:g.c},b);return null};
let book=null,WB=W;const setBook=b=>{book=b;WB=b?b.ids.map(i=>D.words[i]).filter(w=>w&&w.e):W;try{b?localStorage.setItem(BK,b.id):localStorage.removeItem(BK)}catch(_){}};
try{const b=findB(localStorage.getItem(BK));if(b)setBook(b)}catch(_){}
const shuf=a=>{a=a.slice();for(let i=a.length-1;i>0;i--){const j=Math.random()*(i+1)|0;[a[i],a[j]]=[a[j],a[i]]}return a};
/* 読み上げ(音量はクイズと共通) */
const NOVELTY=/^(Albert|Bad News|Bahh|Bells|Boing|Bubbles|Cellos|Eddy|Flo|Fred|Good News|Grandma|Grandpa|Jester|Junior|Kathy|Organ|Ralph|Reed|Rocko|Sandy|Shelley|Superstar|Trinoids|Whisper|Wobble|Zarvox)\b/i;
const pickVoice=(vs,lang)=>{const p=lang.slice(0,2).toLowerCase();let best=null,bs=-1;for(const v of vs){const l=v.lang.replace('_','-').toLowerCase();if(!l.startsWith(p))continue;let s=0;if(l===lang.toLowerCase())s+=2;if(/google|natural|online|premium|enhanced/i.test(v.name))s+=3;if(NOVELTY.test(v.name))s-=10;if(s>bs){bs=s;best=v}}return bs>-5?best:null};
let VOL=1;const loadVol=()=>{try{const s=localStorage.getItem('kq-vol');if(s!==null)VOL=Math.min(1,Math.max(0,+s))}catch(_){}};loadVol();
const S=window.speechSynthesis;const say=(t,r)=>{if(!S||!t)return;S.cancel();const u=new SpeechSynthesisUtterance(t);u.lang=D.tts;const v=pickVoice(S.getVoices(),D.tts);if(v)u.voice=v;u.rate=r||.95;u.volume=VOL;S.speak(u)};
const setVol=v=>{VOL=v;try{localStorage.setItem('kq-vol',String(v))}catch(_){};document.querySelectorAll('.q-vol output').forEach(o=>{o.textContent=Math.round(v*100)})};
const volUI=()=>`<label class="q-vol"><span aria-hidden="true">🔈</span><input type="range" min="0" max="1" step="0.05" value="${VOL}" aria-label="音量"><span aria-hidden="true">🔊</span><output>${Math.round(VOL*100)}</output></label>`;
/* 文を単語に分ける。中国語は単語リストの語を長い順に当てて区切る */
const ZH=D.lang==='zh',HAN=/\p{Script=Han}/u,WRE=/[\p{L}\p{M}\p{N}]+(?:['’\-][\p{L}\p{M}\p{N}]+)*/gu;
const DICT=new Set();let ML=1;if(ZH)D.words.forEach(w=>[w.w,w.f].forEach(x=>{if(x&&x.length>1&&x.length<=6&&[...x].every(c=>HAN.test(c))){DICT.add(x);ML=Math.max(ML,x.length)}}));
const seg=s=>{const r=[];let i=0;while(i<s.length){let n=1;if(HAN.test(s[i]))for(let k=Math.min(ML,s.length-i);k>1;k--){if(DICT.has(s.substr(i,k))){n=k;break}}r.push([i,i+n]);i+=n}return r};
const SG=ZH&&window.Intl&&Intl.Segmenter?new Intl.Segmenter('zh-CN',{granularity:'word'}):null,cut=s=>{if(!SG)return seg(s);const a=[...SG.segment(s)].map(x=>[x.index,x.index+x.segment.length]),r=[];
 for(let i=0;i<a.length;){let k=Math.min(a.length,i+4);for(;k>i+1;k--)if(DICT.has(s.slice(a[i][0],a[k-1][1])))break;r.push([a[i][0],a[k-1][1]]);i=k}return r};   /* ブラウザの区切りに、単語リストの語(冲浪板など)をつなぎ直す */
const TK=new Map();
function toks(w){if(TK.has(w.id))return TK.get(w.id);const s=w.e,out=[];let p=0;const push=(a,b,x)=>{if(b>a)out.push({t:s.slice(a,b),a,b,w:x})};
 for(const m of s.matchAll(WRE)){const a=m.index,b=a+m[0].length;push(p,a,false);if(ZH&&HAN.test(m[0]))cut(m[0]).forEach(([x,y])=>push(a+x,a+y,true));else push(a,b,true);p=b}
 push(p,s.length,false);TK.set(w.id,out);return out}
const CJK=/^(ko|zh)$/.test(D.lang),ex_=x=>x.replace(/[.*+?^${}()|[\]\\]/g,'\\$&');
const re_=w=>w.f?new RegExp(CJK?ex_(w.f):'(?<!\\p{L})'+ex_(w.f)+'(?!\\p{L})','iu'):new RegExp('(?<!\\p{L})'+ex_(w.w)+'\\p{L}*','iu');
const low=s=>s.toLocaleLowerCase();
/* 1問をつくる: 覚える単語は必ず穴に。残りの穴はほかの単語からランダム。カードは穴の単語 + ほかの文の単語2つ */
function make(w){const tk=toks(w),wi=tk.map((t,j)=>t.w?j:-1).filter(j=>j>=0);let tgt=[];
 const m=re_(w).exec(w.e);if(m){const a=m.index,b=a+m[0].length;tgt=wi.filter(j=>tk[j].a<b&&tk[j].b>a)}
 if(!tgt.length&&wi.length)tgt=[wi.slice().sort((x,y)=>tk[y].t.length-tk[x].t.length)[0]];
 const nb=Math.min(Math.max(+opt.nb,tgt.length),Math.max(1,wi.length-1)),bl=new Set(tgt);
 const rest=shuf(wi.filter(j=>!bl.has(j))).sort((x,y)=>(tk[y].t.length>1)-(tk[x].t.length>1));for(const j of rest){if(bl.size>=nb)break;bl.add(j)}
 const blanks=[...bl].sort((a,b)=>a-b),have=new Set(tk.filter(t=>t.w).map(t=>low(t.t))),dis=[];
 for(let g=0;dis.length<2&&g<60;g++){const o=W[Math.random()*W.length|0];if(o===w)continue;const ot=toks(o).filter(t=>t.w&&(ZH||t.t.length>1));if(!ot.length)continue;const c=ot[Math.random()*ot.length|0].t;if(have.has(low(c))||dis.some(d=>low(d)===low(c)))continue;dis.push(c)}
 return {w,tk,blanks,fill:{},miss:{},at:0,chips:shuf([...blanks.map(j=>({t:tk[j].t,u:0})),...dis.map(t=>({t,u:0}))]),done:false,stars:0}}
const ORDS=[['rnd','ランダム'],['seq','単語帳の順']],NBS=[['1','1つ'],['2','2つ'],['3','3つ']];
const segUI=(k,items)=>`<div class="fc-seg" data-k="${k}">${items.map(([v,t])=>`<button type="button" data-v="${v}" class="${opt[k]===v?'on':''}" aria-pressed="${opt[k]===v}">${t}</button>`).join('')}</div>`;
const top_=()=>scrollTo({top:app.getBoundingClientRect().top+scrollY-80});
const starS=n=>'★'.repeat(n)+'☆'.repeat(3-n);
let st={on:false},last=null;
function home(){st.on=false;const n=WB.filter(perfect).length,todo=WB.length-n;
app.innerHTML=`<div class="q-card q-home fc-home">
${last&&last.n?`<p class="q-sync-ok">さっきは ${last.n}文を聞き取りました${last.ok>0?`(全部聞き取れた文 ${last.ok})`:''}</p>`:''}
${BOOKS.length?`<button type="button" class="q-book" id="bk" style="--bc:${book?book.c:'#5A6178'}"><span class="q-book-l">単語帳</span><b>${esc(book?book.t:'すべての単語')}</b>${book&&book.s?`<small>${esc(book.s)}</small>`:''}<span class="q-book-c">変更 ›</span></button>`:''}
<p class="q-stat">全部聞き取れた文 <b>${n}</b> / ${WB.length}<span class="q-bar"><i style="width:${WB.length?n/WB.length*100:0}%"></i></span></p>
${todo?`<button class="q-go" type="button" id="go">はじめる<small>まだ聞き取れていない${todo}文を、続けて出します</small></button>`:'<p class="fc-all">この単語帳の文は、すべて聞き取れました！</p>'}
${n?`<button class="q-go fc-go2" type="button" id="rv">聞き取れた文をもう一度<small>${n}文</small></button>`:''}
<p class="q-how">例文が読み上げられます。抜けているところに入る単語を、下のカードから順番に選んでください。2回まちがえると答えが出ます。パソコンでは スペースでもう一度聞く・↓でゆっくり・←で前へ・→で次へ。</p>
<p class="q-lbl">穴の数</p>${segUI('nb',NBS)}
<p class="q-lbl">出す順番</p>${segUI('ord',ORDS)}
<p class="q-lbl">読み上げの音量</p>${volUI()}
<p class="fc-quiz"><a href="/apps/flash-${D.lang}/">単語をフラッシュカードで覚える →</a></p>
${window.kqSync?kqSync.panel():''}
${n||Object.keys(rec).length?'<button class="q-reset" type="button" id="rs">記録を消す</button>':''}</div>`;
const bk=$('#bk');if(bk)bk.onclick=books;
app.querySelectorAll('.fc-seg button').forEach(b=>b.onclick=()=>{opt[b.parentNode.dataset.k]=b.dataset.v;put('kl-opt',opt);b.parentNode.querySelectorAll('button').forEach(x=>{const on=x===b;x.classList.toggle('on',on);x.setAttribute('aria-pressed',on)})});
app.querySelectorAll('.q-vol input').forEach(r=>{r.oninput=()=>setVol(+r.value);r.onchange=()=>say(WB[0]&&WB[0].w)});
const unlock=()=>{if(S){const u=new SpeechSynthesisUtterance(' ');u.lang=D.tts;u.volume=0;S.speak(u)}};
const go=$('#go');if(go)go.onclick=()=>{unlock();start('new')};const rv=$('#rv');if(rv)rv.onclick=()=>{unlock();start('rev')};
if(window.kqSync)kqSync.bind(IDS,syncAsk);
const r=$('#rs');if(r)r.onclick=()=>{if(r.dataset.ok){rec={};save();last=null;home()}else{r.dataset.ok=1;r.textContent='もう一度押すと消えます'}}}
function syncAsk(d){kqSync.ask(app,d,()=>{rec=get(KEY,{})||{};loadVol();home()},home);top_()}
function books(){const cur=book?book.id:'';const row=(b,g)=>{const ws=b?b.ids.map(i=>D.words[i]).filter(w=>w&&w.e):W,d=ws.filter(perfect).length,on=cur===(b?b.id:''),k=b?b.k:'全';
 return `<button type="button" class="bk2-r${on?' on':''}" style="--bc:${g?g.c:'#4A5468'}" data-b="${b?esc(b.id):''}" aria-pressed="${on}"><span class="bk2-k${k.length>3?' sm':''}">${esc(k)}</span><span class="bk2-m"><span class="bk2-t">${esc(b?b.t:'すべての単語')}${on?'<em>学習中</em>':''}</span>${b&&b.s?`<span class="bk2-s">${esc(b.s)}</span>`:''}<span class="bk2-bar"><i style="width:${ws.length?d/ws.length*100:0}%"></i></span></span><span class="bk2-c"><b>${d}</b>/${ws.length}文</span></button>`};
app.innerHTML=`<div class="bk2"><div class="bk-top"><button type="button" class="qz-back">‹ 戻る</button><p>単語帳を選ぶ</p></div>
<div class="bk2-list">${row(null,null)}</div>
${BOOKS.map(g=>`<section class="bk2-sec" style="--bc:${g.c}"><h3 class="bk2-h">${esc(g.g)}<small>${g.b.length}冊</small></h3><div class="bk2-list">${g.b.map(b=>row(b,g)).join('')}</div></section>`).join('')}
<p class="small bk-note">試験別の単語帳は、CEFR(A1〜C1)をもとにした難しさの目安で分けたもので、各試験の公式の単語リストではありません。</p></div>`;
app.querySelector('.qz-back').onclick=home;
app.querySelectorAll('.bk2-r').forEach(c=>c.onclick=()=>{setBook(c.dataset.b?findB(c.dataset.b):null);home();top_()});top_()}
/* 問題数は決めずに続けて出す。前の問題にも戻れる */
function start(mode){let ws=mode==='rev'?shuf(WB.filter(perfect)):WB.filter(w=>!perfect(w));if(mode!=='rev'&&opt.ord==='rnd')ws=shuf(ws);
 if(!ws.length)return home();st={on:true,mode,pool:ws,pz:[],i:0,total:ws.length};last={n:0,ok:0};show(true);top_()}
const pz=()=>st.pz[st.i]||(st.pz[st.i]=make(st.pool[st.i]));
function sent(p){const cur=p.done?-1:p.blanks[p.at];return p.tk.map((t,j)=>{if(!p.blanks.includes(j))return esc(t.t);
 if(p.fill[j])return `<span class="ls-f ${p.fill[j]}">${esc(t.t)}</span>`;return `<span class="ls-b${j===cur?' cur':''}" role="img" aria-label="空欄"><span aria-hidden="true">${esc(t.t)}</span></span>`}).join('')}
function res(p){const w=p.w;return `<p class="ls-st s${p.stars}"><span aria-label="星${p.stars}つ">${starS(p.stars)}</span>${p.stars===3?'全部聞き取れました':p.stars===2?'聞き取れました':'赤いところを聞き直そう'}</p>
<p class="ls-t">${esc(w.t||'')}</p><p class="ls-w"><b lang="${D.tts}">${esc(w.w)}</b>${esc(w.m)}</p>`}
function show(first){const p=pz(),w=p.w;
 if(first||!app.querySelector('.ls')){app.innerHTML=`<div class="fc ls"><div class="qz-top"><button type="button" class="qz-back">‹ 戻る</button><div class="fc-head"></div></div>
<div class="qz-prog"><i></i></div><div class="ls-card"><img class="ls-pic" alt="" width="400" height="300"><div class="ls-play"><button type="button" class="ls-say" data-r=".95">▶ もう一度</button><button type="button" class="ls-say ls-slow" data-r=".6">ゆっくり</button></div>
<p class="ls-sent" lang="${D.tts}" dir="auto"></p></div><div class="ls-bot"><div class="ls-chips" dir="auto"></div><div class="ls-res"></div></div><div class="fc-acts"></div></div>`;
 app.querySelector('.qz-back').onclick=home;app.querySelectorAll('.ls-say').forEach(b=>b.onclick=()=>say(pz().w.e,+b.dataset.r))}
 const ok=st.pool.filter(perfect).length;app.querySelector('.fc-head').innerHTML=`<p class="fc-cnt"><span class="fc-ok-n">全部聞き取れた <b>${ok}</b></span><span>のこり <b>${st.total-st.i}</b>文</span></p>`;
 app.querySelector('.qz-prog i').style.width=(st.i/st.total*100)+'%';
 const im=app.querySelector('.ls-pic');if(w.xi){im.src=w.xi;im.hidden=false}else im.hidden=true;
 const c=app.querySelector('.ls-card');c.classList.remove('in');void c.offsetWidth;c.classList.add('in');draw();say(w.e);
 st.pool.slice(st.i+1,st.i+4).forEach(x=>{if(x.xi){const i=new Image();i.src=x.xi}})}
function draw(){const p=pz(),ls=app.querySelector('.ls');ls.classList.toggle('done',p.done);
 ls.querySelector('.ls-sent').innerHTML=sent(p);ls.querySelector('.ls-res').innerHTML=p.done?res(p):'';
 const ch=ls.querySelector('.ls-chips');ch.innerHTML=p.done?'':p.chips.map((c,i)=>`<button type="button" class="ls-c" data-i="${i}"${c.u?' disabled':''} lang="${D.tts}">${esc(c.t)}</button>`).join('');
 ch.querySelectorAll('.ls-c').forEach(b=>b.onclick=()=>tap(+b.dataset.i,b));
 ls.querySelector('.fc-acts').innerHTML=`<button type="button" class="fc-pv"${st.i>0?'':' disabled'}>‹ 前へ<small>←</small></button>${p.done?'<button type="button" class="q-go fc-nx" id="nx">次へ ›<small>→</small></button>':'<button type="button" class="fc-pv ls-ans" id="an">答えを見る</button>'}`;
 ls.querySelector('.fc-pv').onclick=prev;const nx=ls.querySelector('#nx');if(nx)nx.onclick=next;const an=ls.querySelector('#an');if(an)an.onclick=reveal}
function tap(i,b){const p=pz();if(p.done||!st.on)return;const c=p.chips[i];if(c.u)return;const j=p.blanks[p.at];
 if(low(c.t)===low(p.tk[j].t)){c.u=1;p.fill[j]=p.miss[j]?'late':'ok';adv(p);return}
 p.miss[j]=(p.miss[j]||0)+1;if(p.miss[j]>=2){use(p,j);p.fill[j]='miss';adv(p);return}
 b.classList.remove('ng');void b.offsetWidth;b.classList.add('ng')}
const use=(p,j)=>{const c=p.chips.find(c=>!c.u&&low(c.t)===low(p.tk[j].t));if(c)c.u=1};
function adv(p){p.at++;if(p.at>=p.blanks.length)fin(p);else draw()}
function reveal(){const p=pz();if(p.done)return;while(p.at<p.blanks.length){const j=p.blanks[p.at];use(p,j);p.fill[j]='miss';p.at++}fin(p)}
function fin(p){p.done=true;const v=Object.values(p.fill);p.stars=v.includes('miss')?1:v.includes('late')?2:3;
 const was=best(p.w);if(p.stars>was){rec[p.w.id]=p.stars;save()}last.n=Math.max(last.n,st.i+1);if(p.stars===3&&was<3)last.ok++;
 draw();app.querySelector('.fc-head').innerHTML=`<p class="fc-cnt"><span class="fc-ok-n">全部聞き取れた <b>${st.pool.filter(perfect).length}</b></span><span>のこり <b>${st.total-st.i-1}</b>文</span></p>`;say(p.w.e)}
function next(){if(!st.on||!pz().done)return;st.i++;if(st.i>=st.total)return finish();show()}
function prev(){if(!st.on||st.i<1)return;st.i--;show()}
function finish(){st.on=false;const ok=st.pool.filter(perfect).length;app.innerHTML=`<div class="q-card q-res"><p class="q-score"><b>${st.total}</b>文</p><p class="q-msg">${st.mode==='rev'?'聞き取れた文を、ひととおり聞き直しました！':'この単語帳の文を、ひととおり聞き取りました！'}</p>
<p class="small">全部聞き取れた文は${ok}文です。まだの文は、次の「はじめる」でもう一度出ます。</p>
<button class="q-go" type="button" id="back">最初の画面へ</button><p class="fc-quiz"><a href="/apps/words-${D.lang}/">四択クイズで単語を確かめる →</a></p></div>`;last=null;$('#back').onclick=home;top_()}
document.addEventListener('keydown',e=>{if(!st.on||e.altKey||e.ctrlKey||e.metaKey)return;const t=e.target;if(t&&(t.tagName==='INPUT'||t.tagName==='TEXTAREA'))return;
 if(e.key===' '&&!(t&&t.tagName==='BUTTON')){e.preventDefault();pz().done?next():say(pz().w.e)}else if(e.key==='ArrowDown'){e.preventDefault();say(pz().w.e,.6)}
 else if(e.key==='ArrowRight'||e.key==='Enter'&&!(t&&t.tagName==='BUTTON')){e.preventDefault();next()}else if(e.key==='ArrowLeft'){e.preventDefault();prev()}});
if(!W.length){app.innerHTML='<p class="small">問題がありません。</p>';return}
const chk=async()=>{const d=window.kqSync?await kqSync.fromHash(IDS):null;if(d){syncAsk(d);return true}return false};
window.addEventListener('hashchange',()=>chk());
chk().then(ok=>{if(!ok)home()})})();
</script>"""


def listen_title(key):
    return f"{LANGS[key][1]}の例文聞き取りパズル"


def listen_app_page(key, words, books=None):
    en, ja, hello, code, color, _ = LANGS[key]
    import json
    keep = ("id", "w", "m", "p", "e", "t", "f", "xi")
    data = json.dumps({"lang": key, "tts": code, "name": ja, "words": [{k: w[k] for k in keep if k in w} for w in words], "books": books or []},
                      ensure_ascii=False, separators=(",", ":")).replace("</", "<\\/")
    title = listen_title(key)
    n = sum(1 for w in words if w.get("e"))
    body = f"""<section class="l-head" style="--c:{color}"><div class="in"><p class="kicker">APP · {en}</p><h1>{esc(title)}</h1>
<p>{ja}の例文{n}文を聞いて、抜けている単語をカードから選んで埋める聞き取り練習です。イラストつき、ゆっくり再生もできます。</p>
<p class="app-x"><a href="/apps/flash-{key}/">フラッシュカードで単語を覚える →</a></p></div></section>
<section class="sec in quiz-app fc-app ls-app" style="--c:{color}"><div id="la"><noscript>このアプリは JavaScript をオンにすると使えます。</noscript></div>
<script type="application/json" id="ldata">{data}</script></section>"""
    return page(title, body, f"{ja}の例文{n}文を聞いて、抜けた単語をカードで埋める無料の聞き取り練習アプリ。イラストとゆっくり再生つき、聞き取れた文を記録できます。", f"/apps/listen-{key}/").replace("</body>", SYNC_JS + LISTEN_JS + "\n</body>")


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
    return page(title, body, f"{ja}の動画の場面を1文ずつ聞いて、抜けた単語をカードで埋める無料の聞き取り練習アプリ。ゆっくり再生つき。", f"/apps/scenes-{key}/", ads=False).replace("</body>", SYNC_JS + SCENE_JS + "\n</body>")


def apps_index(sets, scenes=None):
    ks = sorted(sets, key=lambda k: list(LANGS).index(k))
    n = max(len(sets[k]) for k in ks)

    def pick_card(slug, title, desc, pics, color):
        langs = "".join(f'<a class="app-lang" href="/apps/{slug}-{k}/" style="--c:{LANGS[k][4]}"><span class="app-ic" lang="{LANGS[k][3]}">{esc(LANGS[k][2])}</span>'
                        f'<span class="app-ln"><b>{esc(LANGS[k][1])}</b><small>{len(sets[k])}語</small></span><span class="app-go" aria-hidden="true">→</span></a>' for k in ks)
        imgs = "".join(f'<img src="/img/words/ex/{w}.svg" alt="" width="120" height="90" loading="lazy">' for w in pics if os.path.exists(os.path.join(ROOT, "img", "words", "ex", w + ".svg")))
        return (f'<details class="app-card app-pick" style="--c:{color}"><summary><span class="app-pics" aria-hidden="true">{imgs}</span>'
                f'<span class="app-t">{title}</span><span class="app-d">{desc}</span>'
                f'<span class="app-open">言語を選ぶ</span></summary><div class="app-langs">{langs}</div></details>')

    nl = max(sum(1 for w in sets[k] if w.get("e")) for k in ks)
    vcard = ""
    if scenes:
        tot = sum(len(v["scenes"]) for k in scenes for v in scenes[k])
        vcard = "".join(f'<a class="app-card app-vs" href="/apps/scenes-{k}/" style="--c:#C2410C"><span class="app-vs-ic" aria-hidden="true">▶</span>'
                        f'<span class="app-t">{esc(scenes_title(k))}</span><span class="app-d">動画{len(scenes[k])}本・{sum(len(v["scenes"]) for v in scenes[k])}場面。VOA の英語動画の場面を1文ずつ聞いて、抜けた単語をカードで埋める聞き取り練習。</span>'
                        f'<span class="app-open">はじめる</span></a>' for k in scenes)
    cards = vcard + (pick_card("listen", "例文聞き取りパズル", f"{len(ks)}言語・各{nl}文。例文の音声を聞いて、抜けた単語をカードから選んで埋める聞き取り練習。ゆっくり再生つき。",
                       ("train", "coffee", "rain", "book"), "#1F9A8A")
             + pick_card("flash", "単語イラストフラッシュカード", f"{len(ks)}言語・各{n}語。イラストのカードをめくって、絵から単語を思い出す暗記アプリ。覚えた・まだを記録できます。",
                       ("cat", "bread", "run", "umbrella"), "#D9822B")
             + pick_card("words", "単語イラスト4択クイズ", f"{len(ks)}言語・各{n}語。イラストと音声つきの四択で、基本の単語を覚えます。",
                         ("apple", "dog", "swim", "rainbow"), "#3D6AE0"))
    body = f"""<section class="l-head"><div class="in"><p class="kicker">APPS</p><h1>アプリ</h1><p>記事で読んだことばを、手を動かして覚えるための無料アプリです。登録はいりません。</p></div></section>
<section class="sec in"><div class="app-grid">{cards}</div></section>"""
    return page("アプリ", body, f"ことばラボの無料学習アプリ。{"動画シーン聞き取り・" if scenes else ""}例文聞き取りパズル・単語イラストフラッシュカード・単語イラスト4択クイズ({len(ks)}言語)。", "/apps/")


def app_cta(lang, sets):
    if lang not in sets:
        return ""
    return (f'<a class="app-cta" href="/apps/words-{lang}/" style="--c:{LANGS[lang][4]}"><span class="app-ic" lang="{LANGS[lang][3]}">{esc(LANGS[lang][2])}</span>'
            f'<span><small>無料アプリ</small><b>{WORD_APP_TITLE[lang]}{len(sets[lang])}の四択クイズ</b>音声つきで、すき間時間に単語チェック →</span></a>')


def build():
    posts = load_posts()
    global WORDSETS
    WORDSETS = load_wordsets()
    for d in ("posts", "lang", "tags", "page", "apps"):
        shutil.rmtree(os.path.join(ROOT, d), ignore_errors=True)
    os.makedirs(os.path.join(ROOT, "img", "posts"), exist_ok=True)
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
        write(f"/lang/{k}/", list_page(ja if k == "study" else f"{ja}の記事", en, desc, lp, f"/lang/{k}/", color))
        urls.append((f"/lang/{k}/", lp[0]["date"] if lp else None))
    tags = sorted({t for p in posts for t in p["tags"]})
    for t in tags:
        tp = [p for p in posts if t in p["tags"]]
        write(f"/tags/{t}/", list_page(f"#{t}", "TAG", f"「{t}」の記事 {len(tp)}本", tp, f"/tags/{t}/"))
    write("/about/", static_page("このサイトについて", "ABOUT", ABOUT, SITE["tagline"], "/about/"))
    write("/privacy/", static_page("プライバシーポリシー", "PRIVACY", PRIVACY, "ことばラボのプライバシーポリシー。", "/privacy/"))
    write("/404.html", page("ページが見つかりません", '<section class="l-head"><div class="in"><p class="kicker">404</p><h1>ページが見つかりません</h1><p><a href="/">トップページへ戻る</a></p></div></section>', path="/404.html"))
    # 例文の絵は言語にかかわらず共通(英語のキーごとに1枚)
    shutil.rmtree(os.path.join(ROOT, "img", "words"), ignore_errors=True)
    os.makedirs(os.path.join(ROOT, "img", "words", "ex"))
    made = set()
    for k, w in WORDSETS.items():
        for x in w:
            key = x.pop("k")
            if not x.get("e") or not re.fullmatch(r"[A-Za-z]+(['\u2019]?[a-z]+)*([ -][A-Za-z]+(['\u2019]?[a-z]+)*)*", key):
                continue
            fn = re.sub(r"['\u2019]", "", key.lower()).replace(" ", "-")   # 2語のキー(ice cream など)はハイフンでつなぐ。o'clock → oclock
            if key not in made:
                open(os.path.join(ROOT, "img", "words", "ex", fn + ".svg"), "w", encoding="utf-8").write(word_illus.scene_art(key))
                made.add(key)
            x["xi"] = f"/img/words/ex/{fn}.svg"
        books = make_books(k, w, WORDSETS["en"])
        write(f"/apps/words-{k}/", word_app_page(k, w, books))
        write(f"/apps/flash-{k}/", flash_app_page(k, w, books))
        write(f"/apps/listen-{k}/", listen_app_page(k, w, books))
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
    urls += [("/about/", None), ("/privacy/", None)]
    write("/feed.xml", feed(posts))
    write("/sitemap.xml", sitemap(urls))
    print(f"{len(posts)}本の記事、{len(tags)}個のタグでサイトを作りました")


if __name__ == "__main__":
    build()
