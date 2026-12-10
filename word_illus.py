"""単語アプリのイラスト。ことばラボに合わせたシンプルな絵(無地の背景・影なし・平らな色)。
部品の作りは Myon ミュオンの illus.py がもと(SIMPLE=False にするとミュオン風に戻る)。

word_art(word, seed) で 400×300 の SVG 文字列を返す。
共通部品(配色・blob・背景・星)は Myon の illus.py と同じもの。
絵は 中心(0,0)・およそ ±100 の座標で描き、art が真ん中に置く。
新しい単語の絵は DRAW に関数を足す(なければ単語の頭文字のバッジになる)。
"""
import math, random

Y, O, P, G, C = "#F5D66D", "#E87950", "#D985A5", "#78966B", "#F4EBD5"
B = "#2A2321"      # 線(インク)
NIGHT = "#33305A"  # 夜空
RED, BLUE, LAV = "#E5502E", "#3C64C8", "#C9B6F2"
SIMPLE = False
SW = 3  # 線の太さ(細めの手描き風)

# 背景色ごとの、模様・ずれ(版ずれ)・図柄の配色
SCHEME = {
    Y: dict(alt="#EFC54E", off=O, fills=[O, P, G, C]),
    O: dict(alt="#DE6A40", off=B, fills=[Y, C, P, G]),
    P: dict(alt="#CF7497", off=B, fills=[Y, C, O, G]),
    G: dict(alt="#6B8A5F", off=B, fills=[Y, C, P, O]),
    C: dict(alt="#EDE0C2", off=P, fills=[O, Y, G, P]),
    NIGHT: dict(alt="#3E3A6A", off="#221F3E", fills=[Y, P, O, C]),
    LAV: dict(alt="#BBA5EC", off=BLUE, fills=[Y, O, P, C]),
}
MOTIFS = ["sun", "moon", "planet", "eye", "flower", "tree", "torii", "pyramid", "head", "atom", "galaxy"]


def f(x):
    return f"{x:.1f}"


def blob(cx, cy, r, rnd, amp=0.05, n=12):
    """少し歪んだ有機的な円(なめらかな閉曲線)。"""
    pts = []
    for i in range(n):
        a = 2 * math.pi * i / n
        rr = r * (1 + rnd.uniform(-amp, amp))
        pts.append((cx + rr * math.cos(a), cy + rr * math.sin(a)))
    return smooth(pts)


def smooth(pts):
    n = len(pts)
    d = f"M{f(pts[0][0])} {f(pts[0][1])}"
    for i in range(n):
        p0, p1, p2, p3 = pts[i - 1], pts[i], pts[(i + 1) % n], pts[(i + 2) % n]
        c1 = (p1[0] + (p2[0] - p0[0]) / 6, p1[1] + (p2[1] - p0[1]) / 6)
        c2 = (p2[0] - (p3[0] - p1[0]) / 6, p2[1] - (p3[1] - p1[1]) / 6)
        d += f"C{f(c1[0])} {f(c1[1])} {f(c2[0])} {f(c2[1])} {f(p2[0])} {f(p2[1])}"
    return d + "Z"


def shape(d, fill, off, dx=6, dy=6, sw=SW, extra=""):
    """版ずれ風: 下に色を少しずらした影、上に線画の図形。"""
    dx, dy = dx * .5, dy * .5
    if SIMPLE:   # ことばラボのシンプルな絵: 影なし・線と面だけ
        return f'<path d="{d}" fill="{fill}" stroke="{B}" stroke-width="{sw}" stroke-linejoin="round" {extra}/>'
    return (f'<path d="{d}" fill="{off}" opacity=".85" transform="translate({dx} {dy})"/>'
            f'<path d="{d}" fill="{fill}" stroke="{B}" stroke-width="{sw}" stroke-linejoin="round" {extra}/>')


def star(x, y, r, fill=C, sw=3):
    d = (f"M{f(x)} {f(y-r)}Q{f(x+r*.18)} {f(y-r*.18)} {f(x+r)} {f(y)}Q{f(x+r*.18)} {f(y+r*.18)} {f(x)} {f(y+r)}"
         f"Q{f(x-r*.18)} {f(y+r*.18)} {f(x-r)} {f(y)}Q{f(x-r*.18)} {f(y-r*.18)} {f(x)} {f(y-r)}Z")
    return f'<path class="tw" d="{d}" fill="{fill}" stroke="{B}" stroke-width="{sw}" stroke-linejoin="round"/>'


def face(cx, cy, s, sleepy=True):
    e = (f'<path d="M{f(cx-s*.42)} {f(cy-s*.05)}q{f(s*.14)} {f(s*.14)} {f(s*.28)} 0M{f(cx+s*.14)} {f(cy-s*.05)}q{f(s*.14)} {f(s*.14)} {f(s*.28)} 0" '
         f'fill="none" stroke="{B}" stroke-width="{SW-1}" stroke-linecap="round"/>' if sleepy else
         f'<circle cx="{f(cx-s*.28)}" cy="{f(cy-s*.05)}" r="{f(s*.07)}" fill="{B}"/><circle cx="{f(cx+s*.28)}" cy="{f(cy-s*.05)}" r="{f(s*.07)}" fill="{B}"/>')
    return (e + f'<path d="M{f(cx-s*.22)} {f(cy+s*.28)}q{f(s*.22)} {f(s*.2)} {f(s*.44)} 0" fill="none" stroke="{B}" stroke-width="{SW-1}" stroke-linecap="round"/>'
            f'<circle cx="{f(cx-s*.5)}" cy="{f(cy+s*.2)}" r="{f(s*.1)}" fill="{P}" opacity=".8"/><circle cx="{f(cx+s*.5)}" cy="{f(cy+s*.2)}" r="{f(s*.1)}" fill="{P}" opacity=".8"/>')


# ---------- 背景 ----------
def background(kind, w, h, bg, rnd, uid, cx, cy):
    sc = SCHEME[bg]
    out = f'<rect width="{w}" height="{h}" fill="{bg}"/>'
    if kind == "rays":
        n = 18
        for i in range(0, n, 2):
            a1, a2 = 2 * math.pi * i / n, 2 * math.pi * (i + 1) / n
            R = max(w, h) * 1.2
            out += f'<path d="M{f(cx)} {f(cy)}L{f(cx+R*math.cos(a1))} {f(cy+R*math.sin(a1))}L{f(cx+R*math.cos(a2))} {f(cy+R*math.sin(a2))}Z" fill="{sc["alt"]}"/>'
    elif kind == "rings":
        R = max(w, h) * 0.95
        cols = [sc["alt"], bg]
        k = 0
        while R > 40:
            out += f'<path d="{blob(cx, cy, R, rnd, 0.025, 16)}" fill="{cols[k % 2]}"/>'
            R -= 26
            k += 1
    elif kind == "waves":
        cols = [Y, O, P, G] if bg in (C, NIGHT) else [sc["alt"], C, sc["fills"][0], sc["fills"][2]]
        bh = 22
        y0 = h * 0.62
        for i, c in enumerate(cols):
            y = y0 + i * bh
            d = f"M0 {f(y)}"
            for x in range(0, w + 60, 60):
                d += f"Q{f(x+15)} {f(y-12)} {f(x+30)} {f(y)}T{f(x+60)} {f(y)}"
            d += f"V{h}H0Z"
            out += f'<path d="{d}" fill="{c}" stroke="{B}" stroke-width="3"/>'
    else:  # dots
        out += (f'<defs><pattern id="{uid}d" width="14" height="14" patternUnits="userSpaceOnUse">'
                f'<circle cx="7" cy="7" r="2.4" fill="{sc["alt"]}"/></pattern></defs><rect width="{w}" height="{h}" fill="url(#{uid}d)"/>')
    return out



def stars(w, h, rnd, n, avoid, bg):
    out = ""
    fill = Y if bg in (NIGHT, P, G, O, LAV) else C
    for _ in range(n):
        for _try in range(10):
            x, y = rnd.uniform(18, w - 18), rnd.uniform(18, h - 18)
            if all(math.hypot(x - ax, y - ay) > ar for ax, ay, ar in avoid):
                out += star(x, y, rnd.uniform(6, 12), fill, 2.5)
                break
    return out




# ---------- 単語の絵の部品(中心 0,0・およそ ±100 の座標) ----------
OFF = B   # 影の色(背景ごとに art() が入れ替える)
BG = C


def S(d, fill, sw=SW):
    """版ずれの影つきの図形。"""
    return shape(d, fill, OFF, 8, 8, sw)


def ln(d, w=SW, col=B):
    return f'<path d="{d}" fill="none" stroke="{col}" stroke-width="{w}" stroke-linecap="round" stroke-linejoin="round"/>'


def dot(x, y, r, col=B):
    return f'<circle cx="{f(x)}" cy="{f(y)}" r="{f(r)}" fill="{col}"/>'


def cd(x, y, r):
    return f"M{f(x-r)} {f(y)}a{f(r)} {f(r)} 0 1 0 {f(2*r)} 0a{f(r)} {f(r)} 0 1 0 {f(-2*r)} 0Z"


def ed(x, y, rx, ry):
    return f"M{f(x-rx)} {f(y)}a{f(rx)} {f(ry)} 0 1 0 {f(2*rx)} 0a{f(rx)} {f(ry)} 0 1 0 {f(-2*rx)} 0Z"


def rd(x, y, w, h, r=0):
    if not r:
        return f"M{f(x)} {f(y)}h{f(w)}v{f(h)}h{f(-w)}Z"
    return (f"M{f(x+r)} {f(y)}h{f(w-2*r)}a{f(r)} {f(r)} 0 0 1 {f(r)} {f(r)}v{f(h-2*r)}a{f(r)} {f(r)} 0 0 1 {f(-r)} {f(r)}"
            f"h{f(-(w-2*r))}a{f(r)} {f(r)} 0 0 1 {f(-r)} {f(-r)}v{f(-(h-2*r))}a{f(r)} {f(r)} 0 0 1 {f(r)} {f(-r)}Z")


def txt(x, y, t, size, col=B, weight=900, font="Georgia,'Noto Serif CJK JP',serif", anchor="middle"):
    return (f'<text x="{f(x)}" y="{f(y)}" font-family="{font}" font-weight="{weight}" font-size="{size}" fill="{col}" '
            f'text-anchor="{anchor}" dominant-baseline="central">{t}</text>')


def fc(x, y, s, mood="sleepy"):
    """顔。mood: sleepy(Myon の寝顔) / smile / open / sad / flat / tired"""
    o = ""
    if mood in ("sleepy", "tired"):
        o += ln(f"M{f(x-s*.42)} {f(y-s*.05)}q{f(s*.14)} {f(s*.14)} {f(s*.28)} 0M{f(x+s*.14)} {f(y-s*.05)}q{f(s*.14)} {f(s*.14)} {f(s*.28)} 0", SW - 1)
    elif mood == "flat":
        o += ln(f"M{f(x-s*.4)} {f(y-s*.05)}h{f(s*.24)}M{f(x+s*.16)} {f(y-s*.05)}h{f(s*.24)}", SW - 1)
    else:
        o += dot(x - s * .28, y - s * .05, s * .07) + dot(x + s * .28, y - s * .05, s * .07)
    if mood in ("sleepy", "smile"):
        o += ln(f"M{f(x-s*.22)} {f(y+s*.28)}q{f(s*.22)} {f(s*.2)} {f(s*.44)} 0", SW - 1)
    elif mood == "open":
        o += f'<path d="{ed(x, y+s*.32, s*.16, s*.13)}" fill="{B}"/>'
    elif mood == "sad":
        o += ln(f"M{f(x-s*.2)} {f(y+s*.36)}q{f(s*.2)} {f(-s*.18)} {f(s*.4)} 0", SW - 1)
    else:
        o += ln(f"M{f(x-s*.16)} {f(y+s*.3)}h{f(s*.32)}", SW - 1)
    o += dot(x - s * .5, y + s * .2, s * .1, P) + dot(x + s * .5, y + s * .2, s * .1, P)
    return o


def pick(*cols):
    """背景と同じ色を避けて、最初に使える色を返す。"""
    for c in cols:
        if c != BG:
            return c
    return C


def person(x, y, s, col, mood="smile", hair=B):
    """胸から上の人。"""
    o = S(f"M{f(x-s*.9)} {f(y+s*1.5)}Q{f(x-s*.9)} {f(y+s*.55)} {f(x)} {f(y+s*.55)}Q{f(x+s*.9)} {f(y+s*.55)} {f(x+s*.9)} {f(y+s*1.5)}Z", col)
    o += S(cd(x, y, s * .62), C if BG != C else Y)
    o += f'<path d="M{f(x-s*.62)} {f(y-s*.05)}Q{f(x-s*.6)} {f(y-s*.7)} {f(x)} {f(y-s*.66)}Q{f(x+s*.6)} {f(y-s*.7)} {f(x+s*.62)} {f(y-s*.05)}Q{f(x+s*.3)} {f(y-s*.42)} {f(x-s*.62)} {f(y-s*.05)}Z" fill="{hair}" stroke="{B}" stroke-width="{SW}" stroke-linejoin="round"/>'
    return o + fc(x, y + s * .1, s * .55, mood)


def calendar(mark):
    o = S(rd(-70, -62, 140, 132, 14), C if BG != C else Y)
    o += S(rd(-70, -62, 140, 36, 14), pick(O, RED))
    o += f'<path d="{rd(-70, -40, 140, 14)}" fill="{pick(O, RED)}"/>' + ln("M-70 -26H70")
    o += S(rd(-44, -78, 12, 30, 6), B) + S(rd(32, -78, 12, 30, 6), B)
    for r in range(3):
        for c_ in range(4):
            o += dot(-45 + c_ * 30, -6 + r * 26, 5, "#CFC3A6")
    return o + mark


def arrow(x1, y1, x2, y2, col, w=14):
    a = math.atan2(y2 - y1, x2 - x1)
    hx, hy = x2 - 22 * math.cos(a), y2 - 22 * math.sin(a)
    p = lambda ang, r: (x2 - r * math.cos(a + ang), y2 - r * math.sin(a + ang))
    (ax, ay), (bx, by) = p(.55, 30), p(-.55, 30)
    return (ln(f"M{f(x1)} {f(y1)}L{f(hx)} {f(hy)}", w + 6) + ln(f"M{f(x1)} {f(y1)}L{f(hx)} {f(hy)}", w, col)
            + S(f"M{f(x2)} {f(y2)}L{f(ax)} {f(ay)}L{f(bx)} {f(by)}Z", col))


def hand(x, y, s, col, rot=0):
    """手のひら(指を上に)。"""
    d = (f"M{f(x-s*.55)} {f(y+s*.9)}L{f(x-s*.6)} {f(y)}Q{f(x-s*.95)} {f(y-s*.25)} {f(x-s*.85)} {f(y-s*.45)}Q{f(x-s*.7)} {f(y-s*.55)} {f(x-s*.55)} {f(y-s*.3)}"
         f"L{f(x-s*.55)} {f(y-s*.9)}Q{f(x-s*.42)} {f(y-s*1.05)} {f(x-s*.3)} {f(y-s*.9)}L{f(x-s*.28)} {f(y-s*.5)}L{f(x-s*.25)} {f(y-s*1.05)}Q{f(x-s*.1)} {f(y-s*1.2)} {f(x+s*.05)} {f(y-s*1.05)}"
         f"L{f(x+s*.05)} {f(y-s*.5)}L{f(x+s*.12)} {f(y-s*.98)}Q{f(x+s*.27)} {f(y-s*1.1)} {f(x+s*.4)} {f(y-s*.95)}L{f(x+s*.35)} {f(y-s*.4)}L{f(x+s*.48)} {f(y-s*.75)}"
         f"Q{f(x+s*.62)} {f(y-s*.85)} {f(x+s*.7)} {f(y-s*.68)}L{f(x+s*.55)} {f(y+s*.15)}L{f(x+s*.5)} {f(y+s*.9)}Z")
    return f'<g transform="rotate({rot} {f(x)} {f(y)})">{S(d, col)}</g>'


def note(x, y, s, col):
    return S(cd(x, y, s * .28), col) + ln(f"M{f(x+s*.26)} {f(y)}V{f(y-s)}q{f(s*.2)} {f(s*.15)} {f(s*.45)} {f(s*.25)}", SW + 1)


def coin(x, y, r, col):
    return S(cd(x, y, r), col) + ln(f"M{f(x)} {f(y-r*.5)}v{f(r)}", SW) + f'<path d="{cd(x, y, r*.72)}" fill="none" stroke="{B}" stroke-width="2"/>'


def drop(x, y, s, col):
    return S(f"M{f(x)} {f(y-s)}Q{f(x+s*.75)} {f(y-s*.05)} {f(x+s*.6)} {f(y+s*.35)}Q{f(x)} {f(y+s*.95)} {f(x-s*.6)} {f(y+s*.35)}Q{f(x-s*.75)} {f(y-s*.05)} {f(x)} {f(y-s)}Z", col)


def zz(x, y, s):
    return (txt(x, y, "Z", s, B) + txt(x + s * .6, y - s * .7, "Z", s * .75, B) + txt(x + s * 1.1, y - s * 1.25, "z", s * .6, B))


def sparkle(x, y, r, col=Y):
    return star(x, y, r, col, 3)


def lines_fast(x, y, n=3, ln_=40, gap=16):
    return "".join(ln(f"M{f(x)} {f(y+i*gap)}h{f(-ln_ + i*8)}", SW + 1) for i in range(n))


def mini_house(x, y, s, wall, roof):
    o = S(f"M{f(x-s*.8)} {f(y-s*.1)}V{f(y+s)}H{f(x+s*.8)}V{f(y-s*.1)}Z", wall)
    o += S(f"M{f(x-s*1.05)} {f(y)}L{f(x)} {f(y-s*.95)}L{f(x+s*1.05)} {f(y)}Z", roof)
    o += S(rd(x - s * .22, y + s * .4, s * .44, s * .6, 4), pick(G, O))
    return o


def thumb(up, col):
    t = (f"M-38 -6L-6 -58Q6 -74 18 -62Q26 -52 18 -30L14 -14H52Q68 -12 66 6Q64 16 56 18Q66 24 62 36Q58 46 50 46Q56 56 48 64Q42 72 30 72H-38Z")
    o = S(t, col) + S(rd(-70, -14, 32, 90, 6), pick(BLUE, G))
    o += ln("M52 18H32M50 46H30")
    return o if up else f'<g transform="rotate(180 0 8)">{o}</g>'


DRAW = {}


def w(*names):
    def deco(fn):
        for n in names:
            DRAW[n] = fn
        return fn
    return deco


# ===== 名詞 =====
@w("apple")
def _():
    o = S("M0 -40C-30 -62 -82 -50 -80 0C-78 48 -40 80 -16 72Q0 66 16 72C40 80 78 48 80 0C82 -50 30 -62 0 -40Z", pick(RED, O))
    o += ln("M0 -40Q-4 -62 6 -80", SW + 3)
    o += S("M6 -66Q30 -92 54 -72Q30 -50 6 -66Z", pick(G, Y))
    return o + fc(0, 8, 46)


@w("book")
def _():
    o = S("M0 -50Q-40 -70 -86 -56V60Q-40 46 0 66Z", pick(BLUE, P))
    o += S("M0 -50Q40 -70 86 -56V60Q40 46 0 66Z", pick(BLUE, P))
    o += S("M-4 -42Q-38 -60 -76 -48V50Q-38 38 -4 56Z", C if BG != C else Y)
    o += S("M4 -42Q38 -60 76 -48V50Q38 38 4 56Z", C if BG != C else Y)
    for i in range(4):
        o += ln(f"M-62 {-24+i*18}Q-38 {-34+i*18} -18 {-26+i*18}", 2.5) + ln(f"M18 {-26+i*18}Q38 {-34+i*18} 62 {-24+i*18}", 2.5)
    return o


@w("car")
def _():
    o = S("M-96 30V0Q-94 -14 -76 -16L-50 -20L-26 -54Q-20 -62 -8 -62H40Q52 -62 60 -52L80 -20Q96 -16 96 0V30Z", pick(RED, O))
    o += S("M-20 -22L-6 -48H16V-22Z", C if BG != C else LAV) + S("M26 -22V-48H40Q46 -48 50 -42L64 -22Z", C if BG != C else LAV)
    o += S(cd(-52, 34, 22), B) + S(cd(52, 34, 22), B) + dot(-52, 34, 8, C) + dot(52, 34, 8, C)
    o += S(ed(-84, -2, 8, 6), Y)
    return o


@w("dog")
def _():
    o = S("M-58 -44Q-80 -40 -74 6Q-70 24 -52 16Z", pick(O, B)) + S("M58 -44Q80 -40 74 6Q70 24 52 16Z", pick(O, B))
    o += S(blob(0, 0, 62, random.Random(3), .03), pick(Y, C))
    o += S(ed(0, 30, 28, 22), C if BG != C else LAV)
    o += S(ed(0, 16, 11, 8), B) + ln("M0 24v12M-12 38q12 10 24 0")
    return o + dot(-24, -10, 6) + dot(24, -10, 6) + dot(-40, 14, 7, P) + dot(40, 14, 7, P)


@w("cat")
def _():
    o = S("M-58 -26L-52 -78L-16 -50Z", pick(O, Y)) + S("M58 -26L52 -78L16 -50Z", pick(O, Y))
    o += S(blob(0, 4, 62, random.Random(4), .03), pick(O, Y))
    o += fc(0, 4, 56) + ln("M-30 22H-72M-30 30L-68 42M30 22H72M30 30L68 42", 2.5)
    return o + S("M-6 14H6L0 22Z", P, 2.5)


@w("house")
def _():
    o = S("M-70 -10V78H70V-10Z", pick(Y, C)) + S("M-90 0L0 -82L90 0Z", pick(RED, O))
    o += S(rd(-18, 30, 36, 48, 6), pick(G, BLUE)) + dot(10, 56, 4)
    o += S(rd(-56, 12, 28, 26, 4), pick(BLUE, LAV)) + S(rd(28, 12, 28, 26, 4), pick(BLUE, LAV))
    return o + S(rd(42, -64, 18, 40, 2), pick(O, B))


@w("water")
def _():
    o = drop(0, -8, 78, pick(BLUE, LAV)) + fc(0, 22, 40, "smile")
    return o + ln("M-22 -36Q-34 -16 -32 4", 4, C)


@w("friend")
def _():
    o = person(-42, -12, 46, pick(O, P), "smile") + person(42, -12, 46, pick(G, BLUE), "smile", pick(O, B))
    return o + S("M0 -88Q-12 -100 -22 -90Q-28 -78 0 -62Q28 -78 22 -90Q12 -100 0 -88Z", pick(RED, P))


@w("family")
def _():
    o = person(-56, -20, 42, pick(BLUE, G), "smile") + person(56, -20, 42, pick(P, O), "smile", pick(O, B))
    return o + person(0, 12, 32, pick(Y, O), "smile", B)


@w("school")
def _():
    o = S("M-92 -10V76H92V-10Z", pick(C, Y)) + S("M-30 -40V76H30V-40Z", pick(O, RED)) + S("M-40 -36L0 -80L40 -36Z", pick(RED, O))
    o += S(cd(0, -22, 14), C if BG != C else Y) + ln("M0 -22v-8M0 -22h6")
    for x in (-78, -54, 34, 58):
        o += S(rd(x, 8, 20, 20, 3), pick(BLUE, LAV)) + S(rd(x, 40, 20, 20, 3), pick(BLUE, LAV))
    return o + S(rd(-12, 46, 24, 30, 3), B)


@w("teacher")
def _():
    o = S(rd(-96, -78, 130, 92, 8), pick(G, B)) + S(rd(-96, -78, 130, 92, 8), pick(G, B))
    o += txt(-31, -34, "ABC", 34, C) + ln("M-80 -4H18", 3, C)
    o += person(56, -6, 40, pick(O, P), "smile") + ln("M24 32L-30 -18", SW + 3) + ln("M24 32L-30 -18", SW, Y)
    return o


@w("money")
def _():
    o = S(rd(-92, -56, 130, 76, 8), pick(G, Y)) + f'<path d="{cd(-27, -18, 22)}" fill="none" stroke="{B}" stroke-width="{SW}"/>' + txt(-27, -18, "¥", 28)
    o += coin(30, 40, 32, pick(Y, O)) + coin(70, 10, 26, pick(Y, O))
    return o + sparkle(80, -50, 14, C if BG != C else Y)


@w("time")
def _():
    o = S(cd(0, 4, 76), C if BG != C else Y) + f'<path d="{cd(0, 4, 62)}" fill="none" stroke="{B}" stroke-width="2"/>'
    for i in range(12):
        a = i * math.pi / 6
        o += dot(54 * math.cos(a), 4 + 54 * math.sin(a), 4 if i % 3 else 6)
    o += ln("M0 4L0 -36", SW + 3) + ln("M0 4L30 22", SW + 3) + dot(0, 4, 7, pick(O, RED))
    return S("M-50 -62L-66 -78", pick(O, RED), SW + 6) + S("M50 -62L66 -78", pick(O, RED), SW + 6) + o


@w("day")
def _():
    o = ""
    for i in range(12):
        a = i * math.pi / 6
        o += S(f"M{f(54*math.cos(a-.18))} {f(54*math.sin(a-.18))}L{f(88*math.cos(a))} {f(88*math.sin(a))}L{f(54*math.cos(a+.18))} {f(54*math.sin(a+.18))}Z", pick(O, Y), 3)
    return o + S(cd(0, 0, 54), pick(Y, C)) + fc(0, 0, 48, "smile")


@w("night")
def _():
    d = "M28 -66A72 72 0 1 0 28 66A56 56 0 1 1 28 -66Z"
    o = S(d, pick(Y, C)) + ln("M-48 -6q9 9 18 0", 2.5) + dot(-42, 18, 6, P)
    return o + zz(40, 0, 26) + sparkle(70, -60, 12, C) + sparkle(-80, 60, 9, C)


@w("morning")
def _():
    o = ""
    for i in range(7):
        a = math.pi + i * math.pi / 6
        o += ln(f"M{f(60*math.cos(a))} {f(20+60*math.sin(a))}L{f(88*math.cos(a))} {f(20+88*math.sin(a))}", SW + 2, pick(O, RED))
    o += S("M-48 20A48 48 0 0 1 48 20Z", pick(Y, O)) + fc(0, -2, 34, "smile")
    o += S("M-100 20Q-50 0 0 22Q50 44 100 20V74H-100Z", pick(G, BLUE))
    return o + S("M-100 46Q-40 30 20 52Q60 64 100 48V74H-100Z", pick(BLUE, G))


@w("food")
def _():
    o = S("M-82 6H82Q80 70 0 70Q-80 70 -82 6Z", pick(RED, O))
    o += S(blob(0, 2, 64, random.Random(9), .05, 9).replace("Z", "Z"), C if BG != C else Y)
    o += f'<path d="M-82 6H82V-40H-82Z" fill="{BG}"/>'  # 上を消して山盛りのごはん
    o = S("M-82 6H82Q80 70 0 70Q-80 70 -82 6Z", pick(RED, O))
    o = S("M-70 8Q-70 -46 0 -48Q70 -46 70 8Z", C if BG != C else Y) + o + fc(0, 34, 30, "smile")
    o += ln("M30 -80L86 -20", SW + 5) + ln("M30 -80L86 -20", SW, pick(O, Y)) + ln("M46 -86L96 -30", SW + 5) + ln("M46 -86L96 -30", SW, pick(O, Y))
    return o


@w("city")
def _():
    o = ""
    for x, h_, col in [(-92, 120, pick(BLUE, LAV)), (-50, 160, pick(O, Y)), (-6, 100, pick(P, RED)), (36, 140, pick(G, BLUE)), (72, 90, pick(Y, O))]:
        o += S(rd(x, 76 - h_, 34 if x < 70 else 26, h_, 3), col)
        for yy in range(int(84 - h_), 60, 22):
            o += dot(x + 11, yy, 4, C) + dot(x + 23 if x < 70 else x + 17, yy, 4, C)
    return o + ln("M-100 76H100", SW + 1)


@w("country")
def _():
    o = S(rd(-62, -80, 10, 160, 5), pick(B, O))
    o += S("M-52 -76Q-10 -92 28 -72Q60 -56 88 -70V-6Q60 8 28 -8Q-10 -28 -52 -12Z", C if BG != C else Y)
    o += S(cd(16, -42, 18), pick(RED, O))
    return o + S(ed(-57, 80, 40, 10), pick(G, B)) + sparkle(-62, -90, 10, Y)


@w("room")
def _():
    o = S("M-90 -76H90V70H-90Z", pick(C, Y)) + ln("M-90 30H90", SW)
    o += S(rd(-70, -56, 54, 50, 4), pick(BLUE, LAV)) + ln("M-43 -56V-6M-70 -31H-16")
    o += S(rd(8, 2, 72, 30, 6), pick(O, P)) + S(rd(8, 26, 72, 18, 4), pick(RED, O)) + S(rd(12, -12, 24, 18, 6), C)
    return o + S("M-56 30L-62 64H-36L-42 30Z", pick(G, Y)) + S(blob(-49, 14, 16, random.Random(1)), pick(G, Y))


@w("door")
def _():
    o = S(rd(-54, -86, 108, 172, 6), pick(O, RED)) + S(rd(-40, -72, 80, 64, 6), pick(Y, C)) + S(rd(-40, 4, 80, 64, 6), pick(Y, C))
    return o + S(cd(30, 0, 9), pick(Y, C)) + S(ed(0, 92, 70, 8), pick(B, G))


@w("window")
def _():
    o = S(rd(-76, -76, 152, 140, 8), pick(C, Y)) + S(rd(-64, -64, 128, 116, 4), pick(BLUE, LAV))
    o += S(cd(-28, -28, 18), Y) + S(blob(30, 20, 22, random.Random(5)), C) + S(blob(10, 26, 16, random.Random(6)), C)
    o += ln("M0 -64V52M-64 -6H64", SW + 4) + ln("M0 -64V52M-64 -6H64", SW, pick(C, Y))
    return o + S(rd(-86, 62, 172, 14, 4), pick(O, RED))


@w("table")
def _():
    o = S(rd(-60, 6, 12, 74, 3), pick(O, RED)) + S(rd(48, 6, 12, 74, 3), pick(O, RED))
    o += S(rd(-92, -6, 184, 18, 6), pick(O, RED)) + S(rd(-34, -46, 30, 40, 6), C if BG != C else Y) + ln("M-4 -36q14 0 14 12t-14 10", SW)
    return o + S(cd(40, -20, 16), pick(RED, P)) + S("M34 -36q6 -10 14 -8", G)


@w("chair")
def _():
    o = S(rd(-48, -86, 16, 170, 4), pick(O, Y)) + S(rd(-48, -86, 80, 18, 6), pick(O, Y)) + S(rd(-48, -54, 80, 14, 5), pick(O, Y))
    o += S(rd(-48, 6, 104, 20, 6), pick(RED, P)) + S(rd(40, 26, 16, 60, 4), pick(O, Y))
    return o


@w("bag")
def _():
    o = S("M-34 -22V-50Q-34 -78 0 -78Q34 -78 34 -50V-22", "none", SW + 4).replace('fill="none"', 'fill="none"')
    o = ln("M-34 -18V-48Q-34 -76 0 -76Q34 -76 34 -48V-18", SW + 8) + ln("M-34 -18V-48Q-34 -76 0 -76Q34 -76 34 -48V-18", SW + 2, pick(O, Y))
    o += S(rd(-76, -30, 152, 110, 14), pick(O, RED)) + S(rd(-76, -30, 152, 40, 14), pick(RED, O))
    return o + S(rd(-14, -4, 28, 20, 4), pick(Y, C))


@w("shoe")
def _():
    o = S("M-92 40V-20Q-90 -40 -66 -40H-30Q-22 -20 0 -14L58 0Q92 8 92 30V40Z", pick(RED, BLUE))
    o += S(rd(-96, 36, 192, 18, 8), C if BG != C else Y)
    return o + ln("M-26 -24l14 10M-16 -30l14 10M-6 -34l14 10", SW) + ln("M-70 -8H-40", SW, C)


@w("hand")
def _():
    return hand(0, 8, 90, pick(Y, O)) + sparkle(78, -60, 12, C if BG != C else Y)


@w("eye", "see")
def _():
    o = ""
    for i in range(10):
        a = math.pi + i * math.pi / 9
        o += ln(f"M{f(96*math.cos(a))} {f(66*math.sin(a))}L{f(120*math.cos(a))} {f(86*math.sin(a))}", SW)
    o += S("M-96 0Q0 -90 96 0Q0 90 -96 0Z", C if BG != C else Y)
    o += f'<circle cx="0" cy="0" r="38" fill="{pick(BLUE, G)}" stroke="{B}" stroke-width="{SW}"/>'
    return o + dot(0, 0, 18) + dot(12, -12, 7, C)


@w("head")
def _():
    o = S(blob(0, -6, 70, random.Random(11), .02), C if BG != C else Y)
    o += f'<path d="M-70 -10Q-74 -82 0 -80Q74 -82 70 -10Q40 -50 -6 -44Q-40 -40 -70 -10Z" fill="{pick(B, O)}" stroke="{B}" stroke-width="{SW}"/>'
    o += fc(0, 14, 56, "smile")
    return o + S(ed(-72, 10, 10, 16), C if BG != C else Y) + S(ed(72, 10, 10, 16), C if BG != C else Y)


@w("child")
def _():
    o = person(0, -10, 58, pick(Y, O), "smile", pick(O, B))
    o += S("M-40 -62Q0 -110 40 -62Z", pick(RED, BLUE)) + S(ed(44, -58, 22, 8), pick(RED, BLUE))
    return o + S(cd(70, 40, 18), pick(RED, P)) + ln("M70 58V90", 2.5)


@w("name")
def _():
    o = S(rd(-90, -60, 180, 124, 14), pick(RED, BLUE)) + S(rd(-78, -4, 156, 56, 6), C if BG != C else Y)
    return o + txt(0, -34, "HELLO", 30, C) + txt(0, 24, "Ken", 34, B, 700, "'Brush Script MT',cursive")


@w("job")
def _():
    o = ln("M-26 -46V-60Q-26 -70 -16 -70H16Q26 -70 26 -60V-46", SW + 8) + ln("M-26 -46V-60Q-26 -70 -16 -70H16Q26 -70 26 -60V-46", SW, pick(O, Y))
    o += S(rd(-86, -50, 172, 120, 12), pick(O, RED)) + ln("M-86 0H86", SW)
    return o + S(rd(-14, -10, 28, 22, 4), pick(Y, C))


@w("train")
def _():
    o = S(rd(-92, -60, 184, 110, 20), pick(G, BLUE)) + S(rd(-92, 14, 184, 14, 0), C if BG != C else Y)
    for x in (-74, -30, 14):
        o += S(rd(x, -42, 34, 34, 5), pick(BLUE, LAV) if pick(G, BLUE) != BLUE else LAV)
    o += S(rd(58, -42, 22, 34, 5), Y)
    o += S(cd(-56, 58, 14), B) + S(cd(56, 58, 14), B) + ln("M-100 76H100", SW + 1)
    return o


@w("station")
def _():
    o = S(rd(-70, -48, 140, 18, 6), pick(O, RED)) + S(rd(-58, -30, 12, 98, 3), pick(B, O)) + S(rd(46, -30, 12, 98, 3), pick(B, O))
    o += S(rd(-86, -86, 172, 40, 8), C if BG != C else Y) + S(rd(-22, -80, 44, 26, 6), pick(G, BLUE)) + S(rd(-16, -76, 12, 10, 2), C) + S(rd(4, -76, 12, 10, 2), C)
    return o + S(rd(-30, 30, 60, 16, 4), pick(BLUE, G)) + S(rd(-30, 46, 8, 22, 2), B) + S(rd(22, 46, 8, 22, 2), B) + ln("M-100 70H100", SW + 1)


@w("shop")
def _():
    o = S(rd(-80, -20, 160, 96, 6), pick(C, Y)) + S(rd(-58, 10, 50, 66, 4), pick(BLUE, G)) + S(rd(6, 10, 54, 40, 4), pick(LAV, BLUE))
    for i in range(5):
        col = pick(RED, O) if i % 2 == 0 else (C if BG != C else Y)
        o += S(f"M{-90+i*36} -60H{-54+i*36}V-24Q{-72+i*36} -6 {-90+i*36} -24Z", col)
    return o + ln("M-92 -60H92", SW + 1)


@w("river")
def _():
    o = S("M-100 -70Q-40 -70 -40 -30Q-40 10 10 14Q60 18 60 50Q60 76 100 76H40Q20 76 18 56Q14 32 -30 30Q-90 26 -90 -20Q-90 -48 -100 -48Z", pick(BLUE, LAV))
    o += ln("M-70 -42q8 -6 16 0M-10 20q8 -6 16 0M40 52q8 -6 16 0", 2.5, C)
    return o + S(blob(-60, 50, 18, random.Random(2)), pick(G, Y)) + S(blob(70, -40, 22, random.Random(3)), pick(G, Y))


@w("mountain")
def _():
    o = S("M-100 70L-30 -40L10 14L40 -16L100 70Z", pick(G, BLUE)) + S("M-100 70L-20 -78L60 70Z", pick(BLUE, G))
    o += S("M-20 -78L-44 -34L-30 -42L-20 -30L-8 -42L4 -34Z", C if BG != C else Y)
    return o + S(cd(64, -56, 18), pick(Y, O))


@w("flower")
def _():
    rnd = random.Random(7)
    o = ln("M0 20V92", SW + 6) + ln("M0 20V92", SW, pick(G, Y)) + S("M0 66Q30 40 52 52Q30 76 0 66Z", pick(G, Y))
    pc = pick(P, O)
    for i in range(8):
        o += f'<g transform="rotate({i*45} 0 -14)">{S(blob(0, -54, 22, rnd, .06, 10), pc)}</g>'
    return o + S(cd(0, -14, 26), pick(Y, O)) + fc(0, -14, 24, "smile")


@w("weather")
def _():
    o = ""
    for i in range(8):
        a = i * math.pi / 4
        o += ln(f"M{f(-30+40*math.cos(a))} {f(-30+40*math.sin(a))}L{f(-30+56*math.cos(a))} {f(-30+56*math.sin(a))}", SW + 1, pick(O, RED))
    o += S(cd(-30, -30, 32), pick(Y, O))
    o += S("M-40 50Q-62 50 -62 30Q-62 8 -36 10Q-30 -14 0 -14Q30 -14 36 8Q66 4 70 28Q72 50 48 50Z", C if BG != C else LAV)
    return o + drop(-20, 76, 9, pick(BLUE, LAV)) + drop(14, 82, 9, pick(BLUE, LAV)) + drop(44, 74, 9, pick(BLUE, LAV))


@w("word")
def _():
    o = S("M-86 -60Q-86 -74 -72 -74H72Q86 -74 86 -60V22Q86 36 72 36H-10L-46 66V36H-72Q-86 36 -86 22Z", C if BG != C else Y)
    return o + txt(0, -18, "abc", 50, B) + sparkle(84, -84, 12, pick(Y, O))


# ===== 動詞 =====
@w("eat")
def _():
    o = S(blob(-14, 6, 66, random.Random(21), .03), pick(Y, C)) + fc(-14, 6, 60, "open")
    o += ln("M70 -76V-20", SW + 6) + ln("M70 -76V-20", SW, C if BG != C else Y)
    o += S("M58 -20H82V0Q82 10 70 10Q58 10 58 0Z", C if BG != C else Y) + ln("M70 10V80", SW + 6) + ln("M70 10V80", SW, C if BG != C else Y)
    return o + S(ed(-14, 30, 18, 10), pick(RED, O))


@w("drink")
def _():
    o = S("M-50 -50H50L38 78H-38Z", C if BG != C else Y) + S("M-46 -20H46L38 78H-38Z", pick(O, RED))
    o += ln("M16 -40L40 -96", SW + 6) + ln("M16 -40L40 -96", SW + 1, pick(RED, P)) + fc(0, 30, 34, "smile")
    return o + dot(-20, -2, 5, C) + dot(14, 6, 4, C)


@w("go")
def _():
    o = arrow(-80, 20, 84, 20, pick(O, RED), 18)
    return o + S(rd(-92, -78, 70, 54, 10), C if BG != C else Y) + txt(-57, -51, "GO", 30, pick(RED, O))


@w("come")
def _():
    o = person(54, -6, 44, pick(BLUE, G), "smile")
    return o + arrow(-90, 30, 6, 30, pick(O, RED), 16) + hand(-50, -46, 34, pick(Y, C), -10)


@w("listen")
def _():
    o = S("M-14 -82Q52 -82 52 -18Q52 18 24 38Q6 52 6 68Q4 86 -18 86Q-46 84 -44 54Q-56 24 -56 -18Q-56 -82 -14 -82Z", pick(Y, O))
    o += ln("M-30 -20Q-30 -56 -4 -56Q24 -56 24 -22Q24 0 4 10Q-10 18 -8 34", SW + 1) + ln("M-12 -24Q-6 -36 6 -28", SW)
    return o + ln("M72 -40q14 30 0 60M90 -58q24 48 0 96", SW + 1) + note(-82, 50, 30, pick(BLUE, P))


@w("speak")
def _():
    o = S(blob(-34, 14, 58, random.Random(22), .03), pick(Y, C)) + fc(-34, 14, 52, "open")
    o += S("M10 -86H92Q100 -86 100 -78V-34Q100 -26 92 -26H44L28 -8L30 -26H10Q2 -26 2 -34V-78Q2 -86 10 -86Z", C if BG != C else LAV)
    return o + dot(32, -56, 6) + dot(52, -56, 6) + dot(72, -56, 6)


@w("read")
def _():
    o = S(blob(0, -30, 50, random.Random(23), .03), pick(Y, C)) + fc(0, -36, 44, "smile")
    o += S("M0 6Q-46 -10 -92 4V80Q-46 66 0 82Z", pick(BLUE, G)) + S("M0 6Q46 -10 92 4V80Q46 66 0 82Z", pick(BLUE, G))
    return o + ln("M-74 30Q-40 22 -16 30M-74 50Q-40 42 -16 50M16 30Q40 22 74 30M16 50Q40 42 74 50", 2.5, C)


@w("write")
def _():
    o = S(rd(-86, -70, 120, 150, 6), C if BG != C else Y)
    for i in range(5):
        o += ln(f"M-70 {-44+i*24}H{18 if i < 4 else -20}", 2.5, "#B9AE95")
    o += ln("M-70 -44q14 -14 28 0t28 0t28 0", SW, pick(BLUE, B))
    o += f'<g transform="rotate(35 40 0)">{S(rd(28, -80, 26, 120, 4), pick(Y, O))}{S("M28 40H54L41 66Z", C)}{S("M36 54H46L41 66Z", B)}{S(rd(28, -94, 26, 16, 4), pick(P, RED))}</g>'
    return o


@w("buy")
def _():
    o = ln("M-96 -70H-70L-50 30H60L80 -40H-62", SW + 6) + ln("M-96 -70H-70L-50 30H60L80 -40H-62", SW, pick(BLUE, G))
    o += S(rd(-46, -62, 40, 40, 6), pick(O, RED)) + S(rd(0, -78, 36, 56, 6), pick(Y, C)) + S(cd(52, -48, 20), pick(RED, P))
    return o + S(cd(-40, 54, 14), B) + S(cd(50, 54, 14), B)


@w("sell")
def _():
    o = S("M-40 -76H70Q84 -76 84 -62V40Q84 50 76 56L8 92Q0 96 -8 88L-82 14Q-90 4 -80 -6Z", pick(Y, O))
    return o + S(cd(54, -46, 12), BG) + txt(14, 10, "¥", 60, pick(RED, B)) + ln("M54 -58Q60 -96 90 -90", SW)


@w("open")
def _():
    o = S("M-70 -10H70V80H-70Z", pick(O, RED)) + S("M-70 -10L-96 -60L-20 -44L0 -10Z", pick(RED, O)) + S("M70 -10L96 -60L20 -44L0 -10Z", pick(RED, O))
    return o + sparkle(0, -60, 18, C if BG != C else Y) + sparkle(-34, -84, 10, Y) + sparkle(36, -86, 12, Y)


@w("close")
def _():
    o = S("M-70 -10H70V80H-70Z", pick(O, RED)) + S("M-80 -30H80V-6H-80Z", pick(RED, O)) + S(rd(-30, 20, 60, 16, 4), pick(Y, C))
    return o + arrow(0, -96, 0, -38, pick(BLUE, G), 10)


@w("walk")
def _():
    o = ""
    for i, (x, y) in enumerate([(-76, 50), (-40, 10), (0, 40), (40, 0), (76, 30)]):
        r = -20 if i % 2 else 20
        o += f'<g transform="rotate({r+60} {x} {y})">{S(ed(x, y, 14, 22), pick(O, B))}{S(cd(x, y-30, 7), pick(O, B))}</g>'
    return o


@w("run")
def _():
    o = S("M-60 30V-10Q-58 -26 -40 -26H-14Q-8 -12 10 -8L50 2Q76 8 76 26V30Z", pick(RED, BLUE))
    o += S(rd(-64, 26, 144, 14, 6), C if BG != C else Y)
    return f'<g transform="rotate(-14 0 0)">{o}</g>' + lines_fast(-70, -30, 4, 50, 18)


@w("sleep")
def _():
    o = S(rd(-96, 14, 192, 40, 12), pick(BLUE, LAV)) + S(rd(-90, -4, 50, 26, 12), C)
    o += S(blob(-50, -16, 30, random.Random(31), .03), pick(Y, C)) + fc(-50, -14, 28, "sleepy")
    o += S("M-28 4Q30 -20 92 10V30H-28Z", pick(P, O))
    return o + zz(10, -58, 28) + ln("M-96 54V80M96 54V80", SW + 3)


@w("swim")
def _():
    o = S(blob(-6, -8, 40, random.Random(32), .03), pick(Y, C)) + fc(-6, -8, 36, "smile")
    o += S("M-6 -48Q-48 -46 -46 -8H34Q36 -46 -6 -48Z", pick(RED, P)) + ln("M-44 -16H32", SW + 3) + ln("M-44 -16H32", SW, pick(BLUE, B))
    for i in range(3):
        y = 18 + i * 22
        o += ln(f"M-100 {y}q16 -12 32 0t32 0t32 0t32 0t32 0t32 0t32 0", SW + 1, pick(BLUE, LAV) if i != 1 else C)
    return o + ln("M-74 -10q-14 -18 -4 -34M60 -10q14 -18 4 -34", SW + 1)


@w("sing")
def _():
    o = S(blob(-30, 14, 56, random.Random(33), .03), pick(Y, C)) + fc(-30, 14, 50, "open")
    return o + note(40, -10, 54, pick(P, RED)) + note(76, -60, 34, pick(BLUE, G)) + sparkle(16, -70, 10, C)


@w("cook")
def _():
    o = S("M-74 -14H74V40Q74 66 48 66H-48Q-74 66 -74 40Z", pick(RED, O)) + S(rd(-82, -26, 164, 16, 8), pick(O, RED))
    o += S(rd(-96, -2, 24, 12, 6), B) + S(rd(72, -2, 24, 12, 6), B) + fc(0, 22, 34, "smile")
    return o + ln("M-30 -40q-12 -14 0 -26t0 -26M0 -40q-12 -14 0 -26t0 -26M30 -40q-12 -14 0 -26t0 -26", SW, C if BG != C else B)


@w("wait")
def _():
    o = S(rd(-60, -88, 120, 18, 6), pick(O, RED)) + S(rd(-60, 70, 120, 18, 6), pick(O, RED))
    o += S("M-48 -70H48Q48 -20 8 0Q48 20 48 70H-48Q-48 20 -8 0Q-48 -20 -48 -70Z", C if BG != C else LAV)
    o += S("M-32 -48H32Q20 -26 0 -14Q-20 -26 -32 -48Z", pick(Y, O)) + S("M-34 66Q0 28 34 66Z", pick(Y, O))
    return o + ln("M0 -10V50", 3, pick(Y, O))


@w("help")
def _():
    o = hand(-44, 10, 66, pick(Y, O), 30) + hand(44, 10, 66, pick(P, C), -30)
    return o + S("M0 -70Q-12 -84 -24 -72Q-30 -60 0 -40Q30 -60 24 -72Q12 -84 0 -70Z", pick(RED, P))


@w("learn")
def _():
    o = S("M0 -76L96 -40L0 -4L-96 -40Z", pick(B, BLUE)) + S("M-56 -24V20Q0 46 56 20V-24L0 -4Z", pick(B, BLUE))
    o += ln("M80 -34V28", SW + 1) + S(cd(80, 34, 9), pick(Y, O))
    return o + S(rd(-60, 46, 120, 24, 6), pick(O, RED)) + S(rd(-50, 66, 100, 20, 6), pick(G, Y)) + sparkle(-80, -76, 12, C)


@w("teach")
def _():
    o = person(-56, -2, 40, pick(BLUE, G), "smile") + person(52, 30, 28, pick(O, P), "smile", pick(O, B))
    o += S("M6 -86H90Q98 -86 98 -78V-38Q98 -30 90 -30H44L30 -12L32 -30H6Q-2 -30 -2 -38V-78Q-2 -86 6 -86Z", C if BG != C else Y)
    return o + txt(48, -58, "A→a", 24)


@w("give")
def _():
    o = S(rd(-30, -60, 72, 60, 6), pick(RED, P)) + S(rd(-38, -74, 88, 20, 6), pick(P, RED))
    o += ln("M6 -74V0", 10, C if BG != C else Y) + S("M6 -74Q-24 -100 -24 -80Q-20 -70 6 -74Q36 -100 36 -80Q32 -70 6 -74Z", pick(Y, C))
    return o + S("M-96 30Q-60 4 -30 8H50Q62 10 58 24Q54 30 40 30H0V40H70Q90 40 94 24Q96 50 70 60H-60L-96 66Z", pick(Y, O))


@w("take")
def _():
    o = S(cd(10, 50, 34), pick(RED, O)) + S("M10 16q6 -14 16 -12", G)
    return o + f'<g transform="rotate(180 10 -20)">{hand(10, -20, 64, pick(Y, C))}</g>' + arrow(-80, 70, -80, -30, pick(BLUE, G), 8)


@w("make")
def _():
    o = f'<g transform="rotate(-35 0 0)">{S(rd(-8, -30, 16, 110, 5), pick(O, Y))}{S(rd(-44, -60, 88, 34, 6), pick(B, BLUE))}</g>'
    return S(rd(-90, 50, 120, 36, 6), pick(Y, C)) + o + sparkle(60, 40, 14, C) + sparkle(80, 10, 9, Y)


@w("know")
def _():
    o = S("M-46 -10Q-62 -40 -50 -66Q-30 -100 0 -100Q30 -100 50 -66Q62 -40 46 -10Q34 6 30 26H-30Q-34 6 -46 -10Z", pick(Y, C))
    o += S(rd(-30, 26, 60, 18, 6), pick(B, BLUE)) + S(rd(-24, 44, 48, 16, 6), pick(B, BLUE)) + fc(0, -48, 40, "smile")
    for a in (-150, -110, -70, -30):
        r = math.radians(a)
        o += ln(f"M{f(76*math.cos(r))} {f(-50+76*math.sin(r)*.9)}L{f(98*math.cos(r))} {f(-50+98*math.sin(r)*.9)}", SW + 1, pick(O, RED))
    return o


@w("think")
def _():
    o = S(blob(-36, 30, 54, random.Random(41), .03), pick(Y, C)) + fc(-36, 30, 50, "flat")
    o += S(cd(16, -24, 8), C) + S(cd(34, -46, 12), C)
    return o + S("M38 -64Q30 -90 58 -94Q70 -110 90 -96Q112 -92 104 -70Q112 -48 90 -46Q78 -34 62 -44Q38 -40 38 -64Z", C if BG != C else LAV) + txt(72, -70, "?", 30)


@w("live")
def _():
    o = S("M0 76Q-90 18 -90 -26Q-90 -76 -44 -76Q-14 -76 0 -46Q14 -76 44 -76Q90 -76 90 -26Q90 18 0 76Z", pick(RED, P))
    return o + ln("M-70 -8H-34L-20 -40L0 26L16 -20L28 -8H70", SW + 4, C if BG != C else Y)


@w("forget")
def _():
    o = S(blob(-30, 34, 54, random.Random(43), .03), pick(Y, C)) + fc(-30, 34, 50, "flat")
    o += f'<g opacity=".9">{txt(40, -30, "?", 60, pick(BLUE, B))}</g><g opacity=".55">{txt(76, -70, "?", 40, pick(BLUE, B))}</g>'
    return o + f'<g opacity=".3">{txt(96, -94, "?", 26, pick(BLUE, B))}</g>'


# ===== 形容詞 =====
def pair(big_first, col):
    o = S(cd(-40, 18, 56 if big_first else 18), col if big_first else C if BG != C else Y)
    o += S(cd(56, 50, 20 if big_first else 52), C if BG != C else Y if big_first else col)
    return o


@w("big")
def _():
    o = S(blob(-10, 6, 78, random.Random(51), .03), pick(O, Y)) + fc(-10, 6, 70, "smile")
    return o + S(blob(82, 66, 14, random.Random(52), .03), C if BG != C else Y) + fc(82, 66, 12, "sleepy")


@w("small")
def _():
    o = S(blob(-50, 0, 66, random.Random(53), .03), C if BG != C else Y) + fc(-50, 0, 60, "sleepy")
    return o + S(blob(56, 52, 20, random.Random(54), .03), pick(O, P)) + fc(56, 52, 18, "smile") + sparkle(56, 14, 9, Y)


@w("hot")
def _():
    o = S(rd(-18, -88, 36, 130, 18), C if BG != C else Y) + S(cd(0, 56, 32), pick(RED, O)) + S(rd(-7, -40, 14, 90, 7), pick(RED, O))
    for i in range(4):
        o += ln(f"M18 {-70+i*24}h12", SW)
    return o + ln("M-74 -40q-12 -14 0 -28t0 -28M60 -10q-12 -14 0 -28t0 -28", SW + 1, pick(O, RED))


@w("cold")
def _():
    o = ""
    col = pick(BLUE, LAV)
    for i in range(3):
        a = i * 60
        o += f'<g transform="rotate({a})">' + ln("M0 -86V86", SW + 8) + ln("M0 -86V86", SW + 2, C if BG != C else LAV) + "</g>"
        for s_ in (-1, 1):
            o += f'<g transform="rotate({a + (0 if s_ > 0 else 180)})">' + ln("M-18 -78L0 -58L18 -78M-14 -46L0 -32L14 -46", SW + 1) + "</g>"
    return o + S(cd(0, 0, 18), col)


@w("new")
def _():
    o = ""
    pts = []
    for i in range(24):
        r = 86 if i % 2 == 0 else 70
        a = i * math.pi / 12
        pts.append(f"{f(r*math.cos(a))} {f(r*math.sin(a))}")
    o += S("M" + "L".join(pts) + "Z", pick(RED, O))
    return o + txt(0, 2, "NEW", 40, C) + sparkle(80, -78, 14, Y) + sparkle(-84, 70, 10, C)


@w("old")
def _():
    o = S("M-60 -80H50Q66 -80 66 -64V80H-44Q-60 80 -60 64Z", "#E6CF9F")
    o += S(rd(-76, -92, 152, 24, 12), pick(O, Y)) + S(rd(-76, 68, 152, 24, 12), pick(O, Y))
    for i in range(4):
        o += ln(f"M-40 {-44+i*26}H{40 - (i%2)*20}", 2.5, "#9C8460")
    return o + ln("M44 -68L58 -52L50 -40", 2.5, "#9C8460")


@w("good")
def _():
    return thumb(True, pick(Y, O)) + sparkle(76, -70, 14, C)


@w("bad")
def _():
    return thumb(False, pick(LAV, BLUE))


@w("happy")
def _():
    o = S(blob(0, 4, 72, random.Random(55), .03), pick(Y, O)) + fc(0, 4, 66, "open")
    return o + sparkle(-82, -62, 14, C) + sparkle(84, -50, 11, C) + sparkle(76, 70, 9, Y)


@w("sad")
def _():
    o = S(blob(0, 4, 72, random.Random(56), .03), pick(LAV, BLUE)) + fc(0, 4, 66, "sad")
    return o + drop(-26, 28, 12, pick(BLUE, C)) + S("M-70 -90Q-90 -70 -70 -62Q-40 -60 -50 -86Z", C)


@w("easy")
def _():
    o = S(cd(0, 0, 78), pick(G, Y)) + ln("M-38 2L-10 30L42 -26", SW + 14) + ln("M-38 2L-10 30L42 -26", SW + 6, C if BG != C else Y)
    return o + sparkle(78, -64, 12, C)


@w("difficult")
def _():
    rnd = random.Random(57)
    d = "M-80 0"
    for k in range(9):
        d += f"Q{f(rnd.uniform(-80,80))} {f(rnd.uniform(-80,80))} {f(rnd.uniform(-70,70))} {f(rnd.uniform(-70,70))}"
    o = ln(d, SW + 10) + ln(d, SW + 3, pick(RED, O))
    return o + S(blob(70, 64, 24, random.Random(58), .03), pick(Y, C)) + fc(70, 64, 22, "sad")


@w("fast")
def _():
    o = f'<g transform="rotate(45)">'
    o += S("M0 -84Q30 -50 26 20H-26Q-30 -50 0 -84Z", C if BG != C else Y) + S(cd(0, -26, 12), pick(BLUE, LAV))
    o += S("M-26 0L-46 34L-26 26Z", pick(RED, O)) + S("M26 0L46 34L26 26Z", pick(RED, O))
    o += S("M-16 22H16L0 64Z", pick(O, Y)) + "</g>"
    return o + lines_fast(-36, 54, 3, 50, 16)


@w("slow")
def _():
    o = S("M-90 50Q-86 30 -60 30H40Q60 30 66 10L80 -30Q86 -44 96 -36Q100 30 70 50Z", pick(Y, C))
    o += ln("M78 -34L74 -66M90 -36L96 -66", SW) + dot(74, -70, 5) + dot(97, -70, 5)
    o += S("M-50 34Q-74 -40 -12 -48Q40 -46 36 0Q32 34 -6 30Q-36 26 -30 -2Q-26 -20 -8 -18", pick(O, P))
    return o + ln("M-8 -18Q8 -14 6 2Q2 16 -12 10", SW)


@w("long")
def _():
    o = ""
    for i in range(7):
        x = -86 + i * 26
        o += S(cd(x, 10 + (12 if i % 2 else -12), 18), pick(G, Y))
    return o + S(cd(88, -4, 22), pick(G, Y)) + dot(84, -10, 4) + dot(96, -10, 4) + ln("M106 0l12 -2", SW, RED)


@w("short")
def _():
    o = f'<g transform="rotate(-20)">{S(rd(-28, -14, 54, 28, 4), pick(Y, O))}{S("M26 -14L54 0L26 14Z", C)}{S("M44 -5L54 0L44 5Z", B)}{S(rd(-40, -14, 14, 28, 4), pick(P, RED))}</g>'
    return o + ln("M-90 60H90", SW) + ln("M-90 50V70M90 50V70", SW) + sparkle(-70, -60, 10, C)


@w("high")
def _():
    o = S(rd(-30, -50, 60, 136, 4), pick(C, Y)) + S("M-38 -50H38L0 -94Z", pick(RED, O))
    for y in (-30, 0, 30):
        o += S(rd(-16, y, 32, 18, 3), pick(BLUE, LAV))
    return o + arrow(70, 70, 70, -70, pick(O, G), 10) + S(blob(-78, -40, 18, random.Random(5)), C)


@w("cheap")
def _():
    o = S("M-60 -56H50Q62 -56 62 -44V40Q62 50 50 50H-60L-90 -3Z", pick(Y, C)) + S(cd(-60, -3, 8), BG)
    return o + txt(6, -3, "¥100", 34) + arrow(86, -70, 86, 60, pick(BLUE, G), 8)


@w("expensive")
def _():
    o = S("M-60 -40L-30 -76H30L60 -40L0 54Z", pick(LAV, BLUE)) + ln("M-60 -40H60M-30 -76L-14 -40L0 54M30 -76L14 -40L0 54M-14 -40L0 -76L14 -40", 2.5)
    return o + sparkle(70, -70, 16, Y) + sparkle(-74, 10, 11, C) + sparkle(64, 34, 9, Y)


@w("beautiful")
def _():
    o = ""
    for i, col in enumerate([RED, O, Y, G, BLUE]):
        r = 92 - i * 14
        o += ln(f"M{-r} 50A{r} {r} 0 0 1 {r} 50", 18, B) + ln(f"M{-r} 50A{r} {r} 0 0 1 {r} 50", 12, col if col != BG else C)
    o += S("M-96 60Q-96 36 -74 40Q-66 24 -48 34Q-30 34 -32 54Q-30 70 -50 70H-82Q-96 70 -96 60Z", C if BG != C else LAV)
    return o + S("M96 60Q96 36 74 40Q66 24 48 34Q30 34 32 54Q30 70 50 70H82Q96 70 96 60Z", C if BG != C else LAV)


@w("busy")
def _():
    o = ""
    for i in range(5):
        o += S(rd(-84 + i * 3, 50 - i * 18, 90, 16, 3), C if (i % 2 == 0 or BG == C) and BG != C else pick(Y, O))
    o += S(cd(52, -24, 42), pick(Y, C)) + ln("M52 -24V-50M52 -24L70 -12", SW + 1)
    o += S(blob(-40, -50, 26, random.Random(61), .03), pick(O, P)) + fc(-40, -50, 24, "flat")
    return o + drop(-12, -70, 8, pick(BLUE, LAV)) + lines_fast(100, -40, 3, 14, 14)


@w("hungry")
def _():
    o = S(ed(0, 34, 86, 30), C if BG != C else Y) + S(ed(0, 30, 56, 16), pick(LAV, C))
    o += S(blob(0, -44, 34, random.Random(62), .03), pick(Y, O)) + fc(0, -44, 32, "sad")
    return o + txt(70, -70, "…", 30) + ln("M-90 -10L-70 -26M-94 6L-72 0", SW)


@w("tired")
def _():
    o = S(rd(-78, -36, 140, 72, 12), C if BG != C else Y) + S(rd(62, -16, 16, 32, 5), pick(B, BLUE))
    o += S(rd(-68, -26, 30, 52, 6), pick(RED, O))
    return o + S(blob(20, 2, 22, random.Random(63), .03), pick(LAV, P)) + fc(20, 2, 20, "tired") + zz(50, -66, 20)


@w("young")
def _():
    o = S("M-46 40H46L36 86H-36Z", pick(O, RED)) + S(rd(-52, 32, 104, 14, 5), pick(RED, O))
    o += ln("M0 34V-20", SW + 6) + ln("M0 34V-20", SW, pick(G, Y))
    o += S("M0 -18Q-60 -30 -64 -78Q-10 -78 0 -18Z", pick(G, Y)) + S("M0 -24Q50 -40 58 -84Q6 -82 0 -24Z", pick(G, Y))
    return o + sparkle(70, -10, 10, C) + sparkle(-72, 10, 8, Y)


@w("kind")
def _():
    o = hand(0, 30, 70, pick(Y, O), 0)
    return o + S("M0 -46Q-18 -66 -36 -52Q-48 -36 0 -6Q48 -36 36 -52Q18 -66 0 -46Z", pick(RED, P)) + sparkle(-62, -64, 10, C) + sparkle(62, -70, 12, C)


# ===== 副詞など =====
@w("always")
def _():
    d = "M0 0C-30 -50 -92 -50 -92 0C-92 50 -30 50 0 0C30 -50 92 -50 92 0C92 50 30 50 0 0Z"
    return ln(d, 30, B) + ln(d, 20, pick(O, Y)) + sparkle(0, -66, 14, C)


@w("often")
def _():
    mk = "".join(ln(f"M{-52+c*30} {-12+r*26}l6 6l10 -12", SW + 1, pick(G, RED)) for r in range(3) for c in range(4) if (r * 4 + c) % 3 != 2)
    return calendar(mk)


@w("today")
def _():
    return calendar(S(cd(0, 22, 22), pick(RED, O)) + txt(0, 22, "★", 22, C))


@w("tomorrow")
def _():
    return calendar(arrow(-30, 24, 44, 24, pick(BLUE, G), 8))


@w("yesterday")
def _():
    return calendar(arrow(30, 24, -44, 24, pick(P, LAV), 8))


# ---------- 1枚の絵にする ----------
BGS = [Y, O, P, G, C, LAV]


def letter_badge(word):
    return S(cd(0, 0, 66), pick(Y, O)) + txt(0, 2, word[:1].upper(), 70)


def word_art(word, seed=None, w=400, h=300):
    """単語のイラスト。背景の色と模様は単語ごとに決まる(毎回同じ絵になる)。"""
    global OFF, BG
    rnd = random.Random(seed or word)
    bg = BGS[sum(map(ord, word)) % len(BGS)]
    OFF, BG = SCHEME[bg]["off"], bg
    cx, cy = w / 2, h / 2
    kind = rnd.choice(["rays", "rings", "dots", "rays", "rings"])
    uid = "w" + "".join(ch for ch in word if ch.isalnum())
    body = background(kind, w, h, bg, rnd, uid, cx, cy) + stars(w, h, rnd, 4, [(cx, cy, 130)], bg)
    fn = DRAW.get(word)
    pic = fn() if fn else letter_badge(word)
    return (f'<svg viewBox="0 0 {w} {h}" width="{w}" height="{h}" xmlns="http://www.w3.org/2000/svg" role="img" aria-hidden="true">'
            f'{body}<g transform="translate({cx} {cy}) scale(1.08)">{pic}</g></svg>')


# ---------- 例文の絵(単語の絵の部品を組み合わせた小さな場面) ----------
def put(name, x, y, s=.5, rot=0):
    """単語の絵を、位置 x,y・大きさ s で置く。"""
    return f'<g transform="translate({f(x)} {f(y)}) rotate({rot}) scale({s})">{DRAW[name]()}</g>'


def PP(x, y, s=1, mood="smile", col=None, hair=B):
    return person(x, y, 40 * s, col or pick(O, P), mood, hair)


def bubble(x, y, t, size=26, w=None, left=True):
    w = w or max(56, len(t) * size * .62 + 28)
    h = size * 1.6
    tail = f"L{f(x-w*.25)} {f(y+h/2+18)}L{f(x-w*.05)} {f(y+h/2)}" if left else f"L{f(x+w*.05)} {f(y+h/2+18)}L{f(x+w*.25)} {f(y+h/2)}"
    d = (f"M{f(x-w/2+10)} {f(y-h/2)}H{f(x+w/2-10)}Q{f(x+w/2)} {f(y-h/2)} {f(x+w/2)} {f(y-h/2+10)}V{f(y+h/2-10)}Q{f(x+w/2)} {f(y+h/2)} {f(x+w/2-10)} {f(y+h/2)}"
         + (f"H{f(x-w*.05)}{tail}" if left else f"H{f(x+w*.25)}L{f(x+w*.25)} {f(y+h/2)}{tail}") +
         f"H{f(x-w/2+10)}Q{f(x-w/2)} {f(y+h/2)} {f(x-w/2)} {f(y+h/2-10)}V{f(y-h/2+10)}Q{f(x-w/2)} {f(y-h/2)} {f(x-w/2+10)} {f(y-h/2)}Z")
    return S(d, C if BG != C else Y) + txt(x, y, t, size)


def tree(x, y, s=1):
    o = S(rd(x - 7 * s, y - 10 * s, 14 * s, 50 * s, 3), pick(O, B))
    return o + S(blob(x, y - 28 * s, 34 * s, random.Random(int(x * 7 + y)), .08), pick(G, Y))


def heart(x, y, s=1, col=None):
    return S(f"M{f(x)} {f(y-6*s)}Q{f(x-12*s)} {f(y-20*s)} {f(x-22*s)} {f(y-8*s)}Q{f(x-28*s)} {f(y+4*s)} {f(x)} {f(y+22*s)}Q{f(x+28*s)} {f(y+4*s)} {f(x+22*s)} {f(y-8*s)}Q{f(x+12*s)} {f(y-20*s)} {f(x)} {f(y-6*s)}Z", col or pick(RED, P))


def sofa(x, y, s=1):
    return (S(rd(x - 80 * s, y - 30 * s, 160 * s, 40 * s, 12), pick(P, BLUE)) + S(rd(x - 92 * s, y, 184 * s, 34 * s, 12), pick(P, BLUE))
            + S(rd(x - 96 * s, y - 14 * s, 24 * s, 48 * s, 10), pick(RED, O)) + S(rd(x + 72 * s, y - 14 * s, 24 * s, 48 * s, 10), pick(RED, O)))


def bus(x, y, s=1):
    o = S(rd(x - 70 * s, y - 36 * s, 140 * s, 66 * s, 12), pick(Y, O))
    for i in range(4):
        o += S(rd(x - 60 * s + i * 32 * s, y - 26 * s, 24 * s, 20 * s, 3), pick(BLUE, LAV))
    return o + S(cd(x - 40 * s, y + 32 * s, 11 * s), B) + S(cd(x + 40 * s, y + 32 * s, 11 * s), B)


def plate(x, y, s=1, food=None):
    return S(ed(x, y, 44 * s, 14 * s), C if BG != C else Y) + (food or "")


def num(x, y, t, size=34, col=None):
    return S(cd(x, y, size * .75), col or pick(Y, O)) + txt(x, y, t, size * .8)


def sea(x0=-110, x1=110, y=40):
    return S(f"M{x0} {y}q14 -10 28 0t28 0t28 0t28 0t28 0t28 0t28 0t28 0V{y+50}H{x0}Z", pick(BLUE, LAV))


SCENE = {}


def sc(*names):
    def deco(fn):
        for n in names:
            SCENE[n] = fn
        return fn
    return deco


@sc("apple")
def _(): return put("day", 76, -62, .3) + PP(-36, -14, 1.1, "open") + put("apple", 50, 16, .42)
@sc("book")
def _(): return put("read", -10, -6, .9) + sparkle(78, -60, 12, C) + txt(74, -20, "!", 40)
@sc("car")
def _(): return put("car", 16, 10, .8) + PP(-74, -30, .6, "smile", pick(BLUE, G))
@sc("dog")
def _(): return tree(-80, 10, .9) + PP(-12, -20, .9) + put("dog", 64, 20, .42) + ln("M10 14Q40 30 50 12", SW)
@sc("cat")
def _(): return sofa(0, 30, .95) + put("cat", 0, -16, .48) + zz(54, -58, 22)
@sc("house")
def _(): return S(f"M20 {GROUND-24}q11 -8 22 0t22 0t22 0t22 0V{GROUND}H20Z", pick(BLUE, LAV)) + put("house", -40, -4, .6) + put("day", 72, -60, .24)
@sc("water")
def _(): return PP(-40, -12, 1.05, "smile") + put("drink", 44, 22, .45) + bubble(48, -64, "?", 30)
@sc("friend")
def _(): return PP(-38, -10, 1, "open") + PP(38, -10, 1, "smile", pick(G, BLUE), pick(O, B)) + heart(-6, -74, 1.1) + heart(26, -86, .6)
@sc("family")
def _(): return put("house", 0, -12, .5) + PP(-66, 8, .7, "smile", pick(BLUE, G)) + PP(66, 8, .7, "smile", pick(P, O), pick(O, B)) + PP(0, 30, .5)
@sc("school")
def _(): return put("school", 50, -8, .55) + bus(-46, 26, .62) + PP(-46, -46, .45)
@sc("teacher")
def _(): return put("teacher", -10, -4, .85) + bubble(60, -76, "Hi!", 24)
@sc("money")
def _(): return PP(-34, -10, 1.05, "sad") + S(rd(30, 0, 70, 50, 10), pick(BLUE, P)) + coin(66, 24, 10, pick(Y, O)) + txt(76, -38, "…", 30)
@sc("time")
def _(): return PP(-46, -6, 1, "open") + put("time", 44, 6, .55) + bubble(-44, -78, "?", 28)
@sc("day")
def _(): return put("day", 0, -20, .55) + PP(-64, 20, .7, "smile") + PP(64, 20, .7, "smile", pick(G, BLUE), pick(O, B)) + hand(-90, -30, 20, pick(Y, C), -20)
@sc("night")
def _(): return put("night", 66, -56, .38) + put("book", -10, 26, .5) + PP(-10, -32, .7, "smile")
@sc("morning")
def _(): return put("morning", 54, -40, .5) + PP(-46, -10, 1, "sleepy") + put("drink", 26, 30, .32)
@sc("food")
def _(): return put("food", -30, 0, .58) + put("flower", 58, 8, .32) + sparkle(66, -60, 12, C)
@sc("city")
def _(): return put("city", 0, -10, .85) + sparkle(-80, -70, 12, C) + sparkle(84, -60, 10, Y)
@sc("country")
def _(): return PP(-44, -8, 1, "smile") + bubble(-30, -78, "?", 28) + put("country", 56, -6, .55)
@sc("room")
def _(): return put("house", -40, 0, .62) + arrow(30, 40, 6, -2, pick(O, RED), 8) + num(64, 44, "2F", 30)
@sc("door")
def _(): return put("door", -24, 0, .62) + PP(58, -4, .95, "smile") + hand(36, -60, 22, pick(Y, C), -20)
@sc("window")
def _(): return put("window", -32, -6, .6) + PP(58, 0, .9, "smile") + bubble(58, -74, "OK?", 22)
@sc("table")
def _(): return put("table", 0, 18, .75) + S(cd(-20, -24, 10), pick(Y, O)) + ln("M-12 -18L14 4", SW + 3) + S(rd(10, -2, 12, 8, 2), pick(Y, O))
@sc("chair")
def _(): return put("chair", -30, 4, .6) + PP(46, -8, .95, "smile") + hand(12, -34, 22, pick(Y, C), -80)
@sc("bag")
def _(): return PP(-40, -6, 1, "sad") + put("bag", 46, 24, .52) + txt(50, -46, "!?", 30) + drop(-70, -50, 8, pick(BLUE, LAV))
@sc("shoe")
def _(): return put("run", -10, 0, .65) + sparkle(60, -50, 14, Y) + sparkle(84, -24, 9, Y)
@sc("hand")
def _(): return put("hand", -40, 0, .5) + put("hand", 40, 0, .5) + S(cd(-60, -56, 9), C) + S(cd(66, -50, 12), C) + S(cd(0, -70, 7), C) + put("food", 0, 60, .3)
@sc("eye")
def _(): return PP(0, -14, 1.6, "smile") + sparkle(-66, -60, 10, C) + sparkle(66, -60, 10, C)
@sc("head")
def _(): return put("head", 0, 0, .72) + ln("M-50 -70l-14 -14M0 -80v-18M50 -70l14 -14", SW + 2, pick(RED, O)) + txt(62, 40, "!", 36)
@sc("child")
def _(): return PP(-24, -16, .9) + S(cd(50, 40, 26), pick(RED, BLUE)) + ln("M30 30q20 -20 40 0", 2.5, C) + lines_fast(84, 30, 3, 16, 12)
@sc("name")
def _(): return PP(-46, -4, 1, "smile") + bubble(-34, -76, "Name?", 22) + put("name", 58, 26, .42)
@sc("job")
def _(): return PP(-28, -10, 1.05, "smile", pick(BLUE, G)) + put("job", 54, 34, .4) + heart(64, -56, .9)
@sc("train")
def _(): return put("train", 10, 12, .78) + PP(-14, -26, .38) + put("job", 72, -60, .24)
@sc("station")
def _(): return PP(-46, -4, 1, "open") + bubble(-34, -76, "?", 28) + put("station", 56, 12, .5)
@sc("shop")
def _(): return put("shop", -30, 0, .7) + put("time", 66, -40, .34) + txt(66, 20, "10:00", 18)
@sc("river")
def _(): return put("river", 0, 0, .85) + PP(-34, -40, .4) + PP(10, -36, .4, "smile", pick(G, BLUE), pick(O, B))
@sc("mountain")
def _(): return put("mountain", 0, -6, .85) + PP(-80, 30, .4, "open")
@sc("flower")
def _(): return PP(-46, -8, 1, "open") + put("flower", 46, 4, .5) + heart(-6, -70, .8)
@sc("weather")
def _(): return put("day", 40, -40, .5) + PP(-40, 6, 1, "smile") + sparkle(-80, -60, 10, C)
@sc("word")
def _(): return PP(-44, -6, 1, "flat") + put("word", 46, -34, .48) + txt(44, 38, "?", 40)
@sc("eat")
def _(): return PP(-46, -12, 1, "open") + put("food", 40, 16, .38) + bubble(-30, -80, "?", 26)
@sc("drink")
def _(): return PP(-36, -10, 1, "smile") + S("M26 10H78L72 64H32Z", C if BG != C else Y) + S("M30 28H74L72 64H32Z", pick(G, Y)) + ln("M44 2q-8 -12 0 -24M60 2q-8 -12 0 -24", SW, C if BG != C else B)
@sc("go")
def _(): return PP(-56, -10, .9, "open") + arrow(-10, 10, 50, 10, pick(O, RED), 10) + put("day", 76, -56, .26) + S("M50 50q15 -10 30 0t30 0V70H50Z", pick(BLUE, LAV))
@sc("come")
def _(): return PP(-44, -10, 1, "smile") + bubble(-30, -78, "?", 22) + "".join(S(ed(x, y, 16, 20), c) + ln(f"M{x} {y+20}q6 16 -2 36", 2.5) for x, y, c in [(40, -20, pick(RED, O)), (70, -40, pick(Y, C)), (90, -6, pick(BLUE, LAV))]) + sparkle(56, 40, 10, C)
@sc("see")
def _(): return PP(-56, 4, .85, "open") + put("mountain", 40, -10, .55) + put("eye", -56, -70, .2)
@sc("listen")
def _(): return put("train", 10, 30, .62) + PP(0, -30, .6, "sleepy") + note(60, -50, 26, pick(P, BLUE)) + note(-60, -60, 20, pick(BLUE, P))
@sc("speak")
def _(): return PP(-46, -8, 1, "smile") + bubble(-30, -78, "English?", 20) + PP(54, -8, 1, "open", pick(G, BLUE), pick(O, B))
@sc("read")
def _(): return put("read", -30, 0, .6) + S(rd(32, -30, 72, 80, 4), C if BG != C else Y) + txt(68, -16, "NEWS", 16) + ln("M42 6h52M42 20h52M42 34h40", 2.5) + put("day", 76, -66, .22)
@sc("write")
def _(): return put("write", -10, 4, .72) + txt(-34, 56, "Ken", 18, B, 700, "'Brush Script MT',cursive")
@sc("buy")
def _(): return PP(-40, -8, 1, "open") + heart(-20, -76, .7) + S(rd(36, -20, 50, 84, 10), pick(B, BLUE)) + S(rd(42, -12, 38, 64, 4), pick(LAV, C))
@sc("sell")
def _(): return put("shop", -30, -4, .58) + S("M30 30Q60 6 92 30Q60 54 30 30ZM30 30L18 18V42Z", pick(BLUE, LAV)) + dot(78, 26, 4)
@sc("open")
def _(): return put("book", -6, 10, .66) + PP(60, -40, .5, "smile") + sparkle(-70, -60, 12, C)
@sc("close")
def _(): return put("window", 30, -6, .6) + PP(-60, 0, .9, "smile") + arrow(80, -60, 80, -10, pick(O, RED), 6)
@sc("walk")
def _(): return PP(-56, -14, .85) + put("walk", 10, 30, .5) + put("job", 76, -20, .3)
@sc("run")
def _(): return tree(-80, 10, .8) + tree(80, 14, .7) + PP(0, -20, .9, "open") + lines_fast(-36, -20, 3, 30, 14) + put("day", 70, -68, .22)
@sc("sleep")
def _(): return put("sleep", 0, 10, .75) + num(70, -60, "7h", 26)
@sc("swim")
def _(): return put("swim", 0, 0, .8) + bubble(56, -76, "?", 26)
@sc("sing")
def _(): return PP(-20, -10, 1.05, "open") + note(54, -40, 30, pick(P, RED)) + note(76, -74, 20, pick(BLUE, G)) + sparkle(-74, -60, 12, C)
@sc("cook")
def _(): return put("cook", -40, 10, .55) + PP(50, -10, .95, "smile") + heart(80, -70, .7)
@sc("wait")
def _(): return PP(-40, -8, 1, "flat") + put("wait", 52, 0, .42) + bubble(-30, -78, "1 min", 20)
@sc("help")
def _(): return PP(-46, -6, .95, "sad") + bubble(-30, -78, "Help?", 22) + PP(50, -6, .95, "smile", pick(G, BLUE), pick(O, B))
@sc("learn")
def _(): return PP(-40, -6, 1, "smile") + bubble(48, -40, "한국어", 26) + put("learn", 50, 40, .32)
@sc("teach")
def _(): return PP(-56, -14, .85, "smile") + S(rd(-10, 0, 110, 40, 6), B) + "".join(S(rd(-4 + i * 15, 4, 12, 30, 2), C) for i in range(7)) + note(60, -50, 24, pick(P, RED))
@sc("give")
def _(): return PP(-56, -6, .9, "smile") + put("give", 0, 20, .42) + PP(60, -6, .9, "open", pick(G, BLUE), pick(O, B)) + put("new", 0, -66, .22)
@sc("take")
def _(): return PP(-30, -6, 1, "smile") + S("M40 -50Q70 -86 100 -50Z", pick(BLUE, RED)) + ln("M70 -50V30q0 12 -12 12", SW + 1) + drop(-80, -60, 8, pick(BLUE, LAV)) + drop(-60, -80, 8, pick(BLUE, LAV))
@sc("make")
def _(): return PP(-50, -6, .85, "smile") + PP(50, -6, .85, "open", pick(G, BLUE), pick(O, B)) + S("M-30 40H30V70H-30Z", pick(P, Y)) + S("M-34 30H34V44H-34Z", C) + S(cd(0, 22, 8), pick(RED, O))
@sc("know")
def _(): return PP(-44, -6, 1, "smile") + put("know", -40, -78, .3) + put("food", 54, 20, .4) + sparkle(56, -40, 12, C)
@sc("think")
def _(): return put("think", -30, 20, .7) + put("weather", 50, -50, .34)
@sc("live")
def _(): return put("house", 0, -4, .6) + bubble(54, -64, "Osaka", 20) + PP(-64, 30, .5)
@sc("forget")
def _(): return PP(-44, -6, 1, "open") + S(rd(30, -20, 54, 72, 8), pick(RED, BLUE)) + txt(57, -2, "PASS", 12, C) + txt(84, -50, "!", 40)
@sc("big")
def _(): return put("dog", 20, 0, .8) + PP(-80, 30, .45, "open")
@sc("small")
def _(): return put("house", -50, 20, .3) + put("house", 0, 6, .4) + put("house", 54, 24, .3) + tree(86, 30, .5)
@sc("hot")
def _(): return put("day", 50, -50, .4) + PP(-30, 0, 1, "tired") + drop(-70, -40, 9, pick(BLUE, LAV)) + drop(10, -50, 7, pick(BLUE, LAV))
@sc("cold")
def _(): return put("drink", -40, 10, .5) + put("cold", 50, -10, .38)
@sc("new")
def _(): return fig(-50, GROUND, .95, "up", pick(O, P), "open") + put("bag", 30, 10, .5) + sparkle(70, -50, 14, Y) + sparkle(-6, -40, 10, Y) + sparkle(84, 0, 8, Y)
@sc("old")
def _(): return S("M-90 -30H90L60 -66H-60Z", pick(RED, O)) + S(rd(-70, -30, 140, 16, 3), pick(O, RED)) + S(rd(-60, -14, 16, 80, 3), pick(O, RED)) + S(rd(44, -14, 16, 80, 3), pick(O, RED)) + S(rd(-30, -6, 60, 60, 3), C if BG != C else Y)
@sc("good")
def _(): return PP(-40, -6, 1, "smile") + put("drink", 46, 30, .34) + put("good", 50, -50, .3)
@sc("bad")
def _(): return PP(-36, -6, 1, "sad") + bubble(40, -60, "…", 30) + S(rd(26, 0, 70, 50, 6), C if BG != C else Y) + S("M26 0L61 30L96 0", "none")
@sc("happy")
def _(): return PP(-46, -6, 1, "open") + PP(46, -6, 1, "open", pick(G, BLUE), pick(O, B)) + sparkle(0, -70, 16, C) + heart(0, -30, .8)
@sc("sad")
def _(): return PP(-40, -10, 1, "sad") + drop(-50, 0, 7, pick(BLUE, LAV)) + S(rd(26, -40, 80, 60, 6), B) + S(rd(32, -34, 68, 48, 3), pick(LAV, BLUE)) + txt(66, -10, "THE END", 11, C)
@sc("easy")
def _(): return S(rd(-30, -60, 100, 120, 6), C if BG != C else Y) + txt(20, -36, "100", 34, pick(RED, O)) + ln("M-14 0l10 10l18 -18M-14 30l10 10l18 -18", SW + 1, pick(RED, O)) + PP(-74, 10, .6, "open")
@sc("difficult")
def _(): return PP(-40, -6, 1, "sad") + bubble(40, -52, "th / r / l", 18) + put("difficult", 50, 34, .3)
@sc("fast")
def _(): return put("train", 0, 6, .8) + lines_fast(-82, -20, 4, 30, 14)
@sc("slow")
def _(): return PP(-46, -6, .95, "flat") + S(rd(10, -40, 90, 64, 6), pick(B, BLUE)) + S(rd(16, -34, 78, 46, 3), C) + S(cd(55, -11, 14), "none") + put("slow", 50, 52, .28)
@sc("long")
def _(): return PP(-40, 0, 1, "tired") + put("time", 50, -30, .4) + zz(54, 30, 20)
@sc("short")
def _(): return PP(0, -6, 1.4, "smile", pick(P, O), pick(O, B)) + sparkle(70, -60, 12, C)
@sc("high")
def _(): return put("mountain", 10, -4, .9) + PP(-74, 36, .4, "open")
@sc("cheap")
def _(): return S("M-60 -40L-30 -60Q-20 -40 0 -40Q20 -40 30 -60L60 -40L50 -10H30V60H-30V-10H-50Z", pick(BLUE, G)) + put("cheap", 66, 40, .3)
@sc("expensive")
def _(): return put("city", -40, 10, .5) + put("money", 40, 20, .45) + txt(40, -50, "!!", 34)
@sc("beautiful")
def _(): return put("mountain", 20, 10, .6) + put("beautiful", 0, -40, .5) + PP(-70, 40, .45, "open")
@sc("busy")
def _(): return put("busy", 0, 0, .8)
@sc("hungry")
def _(): return PP(-40, -6, 1, "sad") + put("food", 50, 20, .4) + bubble(-30, -78, "!", 22)
@sc("tired")
def _(): return PP(-30, -4, 1.05, "tired") + put("job", 56, 34, .32) + put("night", 64, -56, .24) + zz(-4, -76, 18)
@sc("young")
def _(): return PP(-10, -6, 1.1, "open", pick(Y, O), pick(O, B)) + sparkle(-70, -50, 14, C) + sparkle(70, -60, 12, C) + lines_fast(84, 20, 3, 14, 12)
@sc("kind")
def _(): return PP(-46, -6, .95, "smile") + put("give", 0, 30, .3) + PP(50, -6, .95, "open", pick(G, BLUE), pick(O, B)) + heart(50, -76, .7)
@sc("always")
def _(): return put("time", -40, 0, .5) + txt(-40, 64, "6:00", 20) + PP(50, -6, .9, "sleepy")
@sc("often")
def _(): return put("often", -40, 0, .5) + put("food", 50, 10, .4)
@sc("today")
def _():
    o = S(rd(10, 6, 90, 48, 8), pick(P, Y)) + S(rd(22, -24, 66, 32, 8), pick(Y, C)) + ln("M10 24q11 10 22 0t22 0t22 0t22 0", SW, C)
    o += S(rd(51, -48, 8, 24, 2), pick(BLUE, C)) + drop(55, -58, 8, pick(O, RED))
    return PP(-46, -6, 1, "open") + o + sparkle(-80, -60, 12, C) + sparkle(96, -40, 10, Y)


@sc("tomorrow")
def _(): return PP(-50, -6, .9, "smile") + bubble(-36, -76, "Bye!", 20) + put("tomorrow", 50, 0, .46)
@sc("yesterday")
def _(): return put("yesterday", -46, 0, .46) + put("busy", 50, 10, .4)


def scene_art(word, w=400, h=300):
    """例文の絵。背景は波(地面)の模様で、単語の絵と見分けられるようにする。"""
    global OFF, BG
    rnd = random.Random("ex-" + word)
    bg = BGS[(sum(map(ord, word)) + 3) % len(BGS)]
    OFF, BG = SCHEME[bg]["off"], bg
    cx, cy = w / 2, h / 2
    uid = "x" + "".join(ch for ch in word if ch.isalnum())
    body = background("dots", w, h, bg, rnd, uid, cx, cy)
    body += f'<path d="M0 {h*.8:.0f}Q{w*.25:.0f} {h*.74:.0f} {w/2:.0f} {h*.8:.0f}T{w} {h*.8:.0f}V{h}H0Z" fill="{SCHEME[bg]["alt"]}" stroke="{B}" stroke-width="3"/>'
    fn = SCENE.get(word)
    pic = fn() if fn else (put(word, 0, 0, .9) if word in DRAW else letter_badge(word))
    return (f'<svg viewBox="0 0 {w} {h}" width="{w}" height="{h}" xmlns="http://www.w3.org/2000/svg" role="img" aria-hidden="true">'
            f'{body}<g transform="translate({cx} {cy}) scale(1.15)">{pic}</g></svg>')



# ---------- 全身の人(動きのある例文用) ----------
# ポーズ: 肩からの腕・腰からの脚を、折れ線の点(相対座標)で決める
POSES = {
    "stand": dict(a=[[(-12, 14), (-14, 30)], [(12, 14), (14, 30)]], l=[[(-8, 32)], [(8, 32)]]),
    "walk": dict(a=[[(-14, 12), (-20, 26)], [(12, 14), (20, 24)]], l=[[(-14, 32)], [(14, 32)]]),
    "run": dict(a=[[(-16, 6), (-26, -4)], [(14, 14), (28, 10)]], l=[[(-14, 14), (-30, 22)], [(16, 16), (22, 32)]]),
    "kick": dict(a=[[(-18, 8), (-30, 0)], [(16, 8), (28, 2)]], l=[[(-6, 32)], [(18, 12), (32, 18)]]),
    "wave": dict(a=[[(-12, 14), (-14, 30)], [(16, -8), (20, -26)]], l=[[(-8, 32)], [(8, 32)]]),
    "up": dict(a=[[(-16, -10), (-20, -28)], [(16, -10), (20, -28)]], l=[[(-10, 32)], [(10, 32)]]),
    "hold": dict(a=[[(10, 14), (26, 12)], [(14, 10), (30, 6)]], l=[[(-8, 32)], [(8, 32)]]),
    "give": dict(a=[[(-12, 14), (-14, 30)], [(16, 8), (34, 6)]], l=[[(-8, 32)], [(8, 32)]]),
    "sit": dict(a=[[(8, 14), (22, 16)], [(12, 12), (26, 12)]], l=[[(22, 0), (24, 22)], [(26, 0), (28, 22)]]),
    "point": dict(a=[[(-12, 14), (-14, 30)], [(18, -2), (36, -10)]], l=[[(-8, 32)], [(8, 32)]]),
}


def limb(x, y, pts, s, col, w=7):
    d = f"M{f(x)} {f(y)}" + "".join(f"L{f(x+px*s)} {f(y+py*s)}" for px, py in pts)
    return ln(d, w * s + 5, B) + ln(d, w * s, col)


def fig(x, y, s=1, pose="stand", col=None, mood="smile", hair=None, skin=None, flip=False, kid=False):
    """全身の人。x,y は足もと。s は大きさ(1 でおよそ高さ100)。kid=True で頭が大きめの子ども。"""
    col = col or pick(BLUE, O)
    hair = hair or B
    skin = skin or "#FFE3C8"
    pz = POSES[pose]
    hip_y, sh_y = y - 34 * s, y - 64 * s
    hr = (20 if kid else 16) * s
    head_y = sh_y - hr - 4 * s
    o = ""
    sit_drop = 14 * s if pose == "sit" else 0
    hip_y += sit_drop; sh_y += sit_drop; head_y += sit_drop
    for leg in pz["l"]:
        o += limb(x, hip_y, leg, s, "#3A4256", 8)
    for arm in pz["a"]:
        o += limb(x, sh_y + 4 * s, arm, s, skin, 6)
    o += S(rd(x - 14 * s, sh_y - 2 * s, 28 * s, hip_y - sh_y + 8 * s, 10 * s), col)
    o += S(cd(x, head_y, hr), skin)
    o += f'<path d="M{f(x-hr)} {f(head_y-1*s)}Q{f(x-hr)} {f(head_y-hr*1.15)} {f(x)} {f(head_y-hr*1.05)}Q{f(x+hr)} {f(head_y-hr*1.15)} {f(x+hr)} {f(head_y-1*s)}Q{f(x+hr*.3)} {f(head_y-hr*.55)} {f(x-hr)} {f(head_y-1*s)}Z" fill="{hair}" stroke="{B}" stroke-width="{SW}" stroke-linejoin="round"/>'
    o += fc(x, head_y + hr * .2, hr * .9, mood)
    return f'<g transform="translate({f(2*x)} 0) scale(-1 1)">{o}</g>' if flip else o


def ball(x, y, r=14, col=None):
    col = col or pick(RED, O)
    return S(cd(x, y, r), col) + ln(f"M{f(x-r)} {f(y)}Q{f(x)} {f(y-r*.6)} {f(x+r)} {f(y)}", 2.5, C) + ln(f"M{f(x)} {f(y-r)}Q{f(x+r*.5)} {f(y)} {f(x)} {f(y+r)}", 2.5, C)


GROUND = 70   # 例文の絵で、足もとの高さ(ローカル座標)

# 動きのある例文は、全身の人で描き直す
@sc("child")
def _(): return fig(-36, GROUND, 1.25, "kick", pick(Y, O), "open", kid=True) + ball(40, GROUND - 40, 22) + lines_fast(76, GROUND - 50, 3, 18, 12) + sparkle(-80, -60, 10, Y) + sparkle(70, -70, 12, Y)
@sc("dog")
def _(): return tree(-82, GROUND - 40, 1) + fig(-20, GROUND, .9, "walk", pick(BLUE, G)) + ln(f"M2 {GROUND-44}Q30 {GROUND-30} 46 {GROUND-26}", 2.5) + put("dog", 62, GROUND - 26, .32)
@sc("walk")
def _(): return fig(-40, GROUND, .95, "walk", pick(G, BLUE)) + put("job", -14, GROUND - 40, .18) + put("city", 56, 6, .42)
@sc("run")
def _(): return tree(-84, GROUND - 40, .9) + tree(86, GROUND - 40, .8) + fig(0, GROUND, .95, "run", pick(RED, O), "open") + lines_fast(-32, -20, 3, 26, 12) + put("day", 66, -70, .2)
@sc("swim")
def _(): return sea(-110, 110, 20) + fig(-10, 46, .8, "up", pick(RED, P), "open") + sea(-110, 110, 30) + bubble(60, -70, "?", 26)
@sc("sing")
def _(): return fig(-24, GROUND, 1, "up", pick(P, RED), "open") + note(40, -40, 30, pick(BLUE, P)) + note(70, -72, 20, pick(O, G)) + sparkle(-80, -60, 10, Y)
@sc("cook")
def _(): return fig(-36, GROUND, 1, "hold", pick(G, BLUE), "smile") + S(rd(20, GROUND - 40, 80, 40, 4), "#D9D2C2") + put("cook", 58, GROUND - 58, .3)
@sc("eat")
def _(): return fig(-40, GROUND, .95, "sit", pick(O, RED), "open") + put("table", 30, GROUND - 40, .5) + put("food", 30, GROUND - 52, .26) + bubble(-30, -82, "?", 24)
@sc("drink")
def _(): return fig(-26, GROUND, 1, "hold", pick(BLUE, G), "smile") + S(f"M8 -24H30L27 6H11Z", C) + S(f"M10 -14H28L27 6H11Z", pick(G, Y)) + ln("M14 -30q-6 -8 0 -16M24 -30q-6 -8 0 -16", 2.5)
@sc("read")
def _(): return fig(-20, GROUND, 1, "hold", pick(P, O), "smile") + S(rd(6, -40, 46, 56, 4), C) + txt(29, -28, "NEWS", 12) + ln("M12 -14h34M12 -4h34M12 6h26", 2) + put("day", 76, -66, .2)
@sc("write")
def _(): return fig(-50, GROUND, .9, "sit", pick(G, BLUE)) + put("table", 30, GROUND - 44, .55) + S(rd(4, GROUND - 52, 50, 18, 3), C) + txt(26, GROUND - 43, "Ken", 12, B, 700, "'Brush Script MT',cursive")
@sc("buy")
def _(): return fig(-50, GROUND, .9, "point", pick(O, RED), "open") + S(rd(30, -40, 46, 76, 8), B) + S(rd(35, -34, 36, 60, 4), pick(LAV, BLUE)) + heart(-50, -76, .6)
@sc("sell")
def _(): return put("shop", -40, -2, .6) + fig(54, GROUND, .85, "give", pick(BLUE, G), "smile", flip=True) + S("M-4 30Q14 18 34 30Q14 42 -4 30ZM-4 30L-14 22V38Z", pick(BLUE, LAV))
@sc("give")
def _(): return fig(-50, GROUND, .9, "give", pick(O, P), "smile") + S(rd(-14, -20, 28, 24, 3), pick(RED, P)) + ln("M0 -20V4", 4, Y) + fig(50, GROUND, .9, "hold", pick(G, BLUE), "open", pick(O, B), flip=True)
@sc("take")
def _(): return fig(-20, GROUND, 1, "wave", pick(BLUE, G), "smile") + S("M-2 -60Q28 -92 58 -60Z", pick(RED, P)) + ln("M28 -60V0", SW + 1) + drop(-80, -60, 7, pick(BLUE, LAV)) + drop(70, -20, 7, pick(BLUE, LAV)) + drop(-60, 10, 7, pick(BLUE, LAV))
@sc("help")
def _(): return fig(-40, GROUND, .9, "stand", pick(O, P), "sad") + S(rd(-66, GROUND - 22, 52, 22, 3), pick(Y, O)) + bubble(-30, -84, "?!", 22) + fig(46, GROUND, .9, "wave", pick(G, BLUE), "smile", pick(O, B), flip=True)
@sc("wait")
def _(): return fig(-30, GROUND, 1, "stand", pick(BLUE, G), "flat") + put("wait", 50, -6, .34) + bubble(-20, -86, "1 min", 18)
@sc("go")
def _(): return S(f"M10 {GROUND}q12 -8 24 0t24 0t24 0t24 0V{GROUND+12}H10Z", pick(BLUE, LAV)) + S(f"M10 {GROUND-30}q12 -8 24 0t24 0t24 0t24 0t24 0V{GROUND}H10Z", pick(BLUE, LAV)) + fig(-60, GROUND, .85, "walk", pick(O, RED), "open") + fig(-24, GROUND, .65, "walk", pick(P, Y), "smile", pick(O, B), kid=True) + arrow(-4, -30, 40, -30, pick(O, RED), 6) + put("day", 70, -66, .22)
@sc("come")
def _(): return fig(-40, GROUND, .95, "wave", pick(BLUE, G), "smile") + bubble(-30, -84, "?", 22) + "".join(S(ed(x, y, 14, 18), c) + ln(f"M{x} {y+18}q6 14 -2 30", 2.5) for x, y, c in [(40, -30, pick(RED, O)), (66, -50, pick(Y, C)), (84, -20, pick(BLUE, LAV))])
@sc("speak")
def _(): return fig(-46, GROUND, .9, "point", pick(O, P), "open") + bubble(-24, -84, "English?", 18) + fig(50, GROUND, .9, "stand", pick(G, BLUE), "smile", pick(O, B), flip=True)
@sc("sleep")
def _(): return put("sleep", 0, 10, .75) + num(70, -60, "7h", 26)
@sc("teach")
def _(): return fig(-56, GROUND, .85, "point", pick(BLUE, G)) + S(rd(-20, 6, 110, 40, 6), B) + "".join(S(rd(-14 + i * 15, 10, 12, 30, 2), C) for i in range(7)) + note(60, -50, 22, pick(P, RED)) + fig(50, GROUND, .6, "stand", pick(Y, O), "smile", pick(O, B), kid=True)
@sc("make")
def _(): return fig(-56, GROUND, .8, "hold", pick(O, P)) + fig(56, GROUND, .8, "hold", pick(G, BLUE), "open", pick(O, B), flip=True) + S(rd(-26, 26, 52, 30, 4), pick(P, Y)) + S(rd(-30, 18, 60, 12, 4), C) + S(cd(0, 10, 7), pick(RED, O))
@sc("happy")
def _(): return fig(-40, GROUND, .9, "up", pick(O, RED), "open") + fig(40, GROUND, .9, "wave", pick(G, BLUE), "open", pick(O, B), flip=True) + heart(0, -70, .8) + sparkle(-80, -60, 10, Y)
@sc("young")
def _(): return fig(-10, GROUND, 1, "run", pick(Y, O), "open", pick(O, B)) + sparkle(-70, -50, 12, Y) + sparkle(70, -60, 10, Y) + lines_fast(-44, -10, 3, 20, 12)
@sc("kind")
def _(): return fig(-40, GROUND, .9, "give", pick(BLUE, G)) + S(rd(-14, -8, 26, 22, 3), pick(RED, P)) + fig(46, GROUND, .9, "stand", pick(P, O), "open", pick(O, B), flip=True) + heart(46, -82, .6)
@sc("always")
def _(): return put("time", -50, -10, .45) + txt(-50, 50, "6:00", 18) + fig(40, GROUND, .9, "up", pick(BLUE, G), "sleepy") + put("day", 80, -70, .18)
@sc("hot")
def _(): return put("day", 56, -50, .4) + fig(-30, GROUND, .95, "stand", pick(RED, O), "tired") + drop(-62, -60, 7, pick(BLUE, LAV)) + drop(0, -70, 6, pick(BLUE, LAV))
@sc("tired")
def _(): return fig(-20, GROUND, 1, "stand", pick(BLUE, G), "tired") + put("job", -52, GROUND - 14, .22) + put("night", 64, -56, .24) + zz(10, -84, 16)
@sc("hungry")
def _(): return fig(-40, GROUND, .95, "stand", pick(O, RED), "sad") + put("food", 50, 20, .38) + bubble(-30, -86, "!", 22)
@sc("listen")
def _(): return fig(-20, GROUND, 1, "stand", pick(G, BLUE), "sleepy") + ln("M-38 -14Q-38 -46 -20 -46Q-2 -46 -2 -14", 5) + S(rd(-44, -24, 10, 18, 4), B) + S(rd(-6, -24, 10, 18, 4), B) + note(40, -50, 24, pick(P, BLUE)) + note(70, -20, 18, pick(BLUE, P))
@sc("see")
def _(): return fig(-60, GROUND, .8, "point", pick(O, RED), "open") + put("mountain", 40, -6, .55)
@sc("open")
def _(): return fig(-50, GROUND, .9, "hold", pick(BLUE, G), "smile") + put("book", 10, -10, .35) + sparkle(60, -50, 12, Y)
@sc("close")
def _(): return put("window", 34, -6, .58) + fig(-54, GROUND, .9, "point", pick(P, O), "smile")
@sc("learn")
def _(): return fig(-40, GROUND, .95, "hold", pick(O, P), "smile") + put("book", -6, 0, .26) + bubble(50, -50, "한국어", 22)
@sc("think")
def _(): return fig(-40, GROUND, .95, "stand", pick(BLUE, G), "flat") + S(cd(-12, -70, 5), C) + S(cd(4, -84, 8), C) + put("weather", 56, -50, .34)
@sc("forget")
def _(): return fig(-50, GROUND, .9, "up", pick(O, RED), "open") + S(rd(20, -30, 50, 66, 8), pick(RED, BLUE)) + txt(45, -12, "PASS", 11, C) + txt(84, -60, "!", 36)
@sc("live")
def _(): return put("house", 10, -6, .56) + bubble(64, -70, "Osaka", 18) + fig(-70, GROUND, .7, "wave", pick(BLUE, G))
@sc("bag")
def _(): return fig(-30, GROUND, 1, "hold", pick(P, O), "sad") + put("bag", 20, 10, .34) + txt(60, -50, "!?", 28) + drop(-62, -66, 7, pick(BLUE, LAV))
@sc("door")
def _(): return put("door", -30, -4, .58) + fig(46, GROUND, .95, "point", pick(G, BLUE), "smile", flip=True)
@sc("window")
def _(): return put("window", -34, -8, .55) + fig(54, GROUND, .95, "point", pick(O, P), "smile", flip=True) + bubble(60, -86, "OK?", 18)
@sc("chair")
def _(): return put("chair", -36, 4, .55) + fig(50, GROUND, .95, "point", pick(BLUE, G), "smile", flip=True)
@sc("hand")
def _(): return fig(-20, GROUND, 1, "hold", pick(G, BLUE), "smile") + "".join(S(cd(x, y, r), "#DDEFFF") for x, y, r in [(14, -2, 8), (26, -16, 6), (6, -24, 5), (34, 2, 5)]) + put("food", 70, 40, .26)
@sc("teacher")
def _(): return S(rd(-96, -74, 120, 80, 8), pick(G, B)) + txt(-36, -34, "ABC", 30, C) + fig(54, GROUND, .95, "wave", pick(O, P), "smile", flip=True) + bubble(60, -88, "Hi!", 20)
@sc("school")
def _(): return put("school", 50, -10, .52) + bus(-46, 30, .6) + fig(-80, GROUND, .5, "wave", pick(Y, O), "smile", kid=True)
@sc("friend")
def _(): return fig(-30, GROUND, .95, "wave", pick(O, P), "open") + fig(30, GROUND, .95, "wave", pick(G, BLUE), "smile", pick(O, B), flip=True) + heart(0, -84, .9)
@sc("family")
def _(): return put("house", 0, -20, .42) + fig(-64, GROUND, .8, "stand", pick(BLUE, G)) + fig(64, GROUND, .8, "stand", pick(P, O), "smile", pick(O, B)) + fig(0, GROUND, .55, "wave", pick(Y, O), "open", kid=True)
@sc("time")
def _(): return fig(-50, GROUND, .95, "point", pick(O, RED), "open") + put("time", 40, -10, .5) + bubble(-40, -88, "?", 24)
@sc("day")
def _(): return put("day", 0, -40, .4) + fig(-50, GROUND, .8, "wave", pick(O, RED), "smile") + fig(50, GROUND, .8, "wave", pick(G, BLUE), "smile", pick(O, B), flip=True)
@sc("morning")
def _(): return put("morning", 54, -40, .5) + fig(-46, GROUND, .95, "hold", pick(P, O), "sleepy") + S("M-18 -20H2L0 2H-16Z", C) + ln("M-12 -26q-4 -8 0 -14", 2)
@sc("night")
def _(): return put("night", 66, -56, .34) + fig(-30, GROUND, .9, "sit", pick(BLUE, LAV), "smile") + put("table", 30, GROUND - 36, .45) + put("book", 30, GROUND - 46, .2)
@sc("apple")
def _(): return put("day", 76, -66, .24) + fig(-30, GROUND, 1, "hold", pick(O, RED), "open") + put("apple", 8, -14, .22)
@sc("book")
def _(): return fig(-30, GROUND, 1, "hold", pick(P, O), "open") + put("book", 4, -8, .3) + txt(60, -60, "!", 40) + sparkle(76, -30, 10, Y)
@sc("car")
def _(): return put("car", 20, 10, .75) + fig(-80, GROUND, .7, "wave", pick(BLUE, G))
@sc("water")
def _(): return fig(-30, GROUND, 1, "point", pick(O, P), "smile") + S("M30 10H60L56 50H34Z", "#DDEFFF") + bubble(-10, -88, "?", 24)
@sc("money")
def _(): return fig(-30, GROUND, 1, "hold", pick(BLUE, G), "sad") + S(rd(0, -20, 44, 30, 6), pick(B, BLUE)) + coin(22, 0, 6, pick(Y, O)) + txt(60, -50, "…", 30)
@sc("name")
def _(): return fig(-50, GROUND, .95, "wave", pick(O, P), "smile") + bubble(-30, -88, "?", 24) + put("name", 50, 0, .38)
@sc("job")
def _(): return fig(-20, GROUND, 1, "hold", pick(BLUE, G), "smile") + put("job", 18, -2, .24) + heart(60, -60, .8)
@sc("station")
def _(): return fig(-50, GROUND, .95, "point", pick(O, P), "open") + bubble(-30, -88, "?", 24) + put("station", 52, 8, .46)
@sc("country")
def _(): return fig(-40, GROUND, .95, "point", pick(O, P), "smile") + bubble(-30, -88, "?", 24) + put("country", 56, -6, .5)
@sc("word")
def _(): return fig(-40, GROUND, .95, "stand", pick(G, BLUE), "flat") + put("word", 46, -34, .44) + txt(44, 36, "?", 36)
@sc("weather")
def _(): return put("day", 40, -46, .46) + fig(-40, GROUND, 1, "up", pick(O, P), "open")
@sc("flower")
def _(): return fig(-50, GROUND, .9, "give", pick(P, O), "smile") + put("flower", -6, -16, .28) + fig(50, GROUND, .9, "hold", pick(G, BLUE), "open", pick(O, B), flip=True)
@sc("river")
def _(): return put("river", 0, 0, .8) + fig(-40, GROUND, .55, "walk", pick(O, P)) + fig(-14, GROUND, .55, "walk", pick(G, BLUE), "smile", pick(O, B))
@sc("busy")
def _(): return fig(-30, GROUND, 1, "hold", pick(BLUE, G), "flat") + put("busy", 50, 10, .44) + drop(-56, -70, 6, pick(BLUE, LAV))
@sc("sad")
def _(): return fig(-40, GROUND, .95, "sit", pick(LAV, BLUE), "sad") + drop(-46, -38, 6, pick(BLUE, LAV)) + S(rd(26, -40, 80, 56, 6), B) + S(rd(32, -34, 68, 44, 3), pick(LAV, BLUE)) + txt(66, -12, "THE END", 10, C)
@sc("good")
def _(): return fig(-40, GROUND, 1, "hold", pick(O, P), "smile") + S("M-12 -30H8L6 -8H-10Z", C) + put("good", 50, -40, .28)
@sc("bad")
def _(): return fig(-36, GROUND, 1, "hold", pick(BLUE, G), "sad") + bubble(40, -64, "…", 26) + S(rd(-10, -30, 40, 28, 4), C) + ln("M-10 -30L10 -14L30 -30", 2.5)
@sc("difficult")
def _(): return fig(-40, GROUND, .95, "stand", pick(O, P), "sad") + bubble(40, -60, "th / r / l", 16)
@sc("easy")
def _(): return S(rd(10, -60, 90, 110, 6), C) + txt(55, -38, "100", 30, pick(RED, O)) + ln("M26 0l10 10l18 -18M26 30l10 10l18 -18", SW + 1, pick(RED, O)) + fig(-50, GROUND, .9, "up", pick(Y, O), "open")
@sc("slow")
def _(): return fig(-50, GROUND, .9, "stand", pick(G, BLUE), "flat") + S(rd(0, -40, 96, 66, 6), B) + S(rd(6, -34, 84, 48, 3), C) + ln("M36 -10a12 12 0 1 1 24 0", 4, pick(BLUE, O)) + put("slow", 70, 50, .22)
@sc("long")
def _(): return fig(-40, GROUND, 1, "stand", pick(O, P), "tired") + put("night", 50, -40, .34)
@sc("short")
def _(): return fig(0, GROUND, 1.15, "wave", pick(P, O), "smile", pick(O, B)) + sparkle(60, -70, 12, Y)
@sc("high")
def _(): return put("mountain", 16, -10, .85) + fig(-80, GROUND, .45, "point", pick(O, RED), "open")
@sc("beautiful")
def _(): return put("mountain", 24, 6, .56) + put("beautiful", 10, -44, .44) + fig(-74, GROUND, .55, "up", pick(O, P), "open")
@sc("big")
def _(): return put("dog", 30, -6, .75) + fig(-76, GROUND, .55, "point", pick(BLUE, G), "open", kid=True)
@sc("know")
def _(): return fig(-50, GROUND, .95, "point", pick(G, BLUE), "smile") + put("know", -50, -94, .2) + put("food", 44, 10, .4)
@sc("often")
def _(): return put("often", -56, -14, .42) + fig(20, GROUND, .8, "sit", pick(O, P), "smile") + put("table", 66, GROUND - 32, .4) + put("food", 66, GROUND - 46, .2)
@sc("yesterday")
def _(): return put("yesterday", -56, -10, .42) + fig(40, GROUND, .95, "hold", pick(BLUE, G), "tired") + put("job", 70, 10, .2)
@sc("tomorrow")
def _(): return fig(-50, GROUND, .9, "wave", pick(O, P), "smile") + bubble(-36, -86, "Bye!", 18) + put("tomorrow", 50, -6, .42)
@sc("today")
def _():
    o = S(rd(10, 6, 90, 48, 8), pick(P, Y)) + S(rd(22, -24, 66, 32, 8), pick(Y, C)) + ln("M10 24q11 10 22 0t22 0t22 0t22 0", SW, C)
    o += S(rd(51, -48, 8, 24, 2), pick(BLUE, C)) + drop(55, -58, 8, pick(O, RED))
    return fig(-46, GROUND, .95, "up", pick(O, RED), "open") + o + sparkle(-80, -60, 12, Y)


# ---------- 追加の100語の例文の絵 ----------
def loaf(x, y, s=1):
    return S(f"M{f(x-30*s)} {f(y)}V{f(y-14*s)}Q{f(x-30*s)} {f(y-32*s)} {f(x)} {f(y-32*s)}Q{f(x+30*s)} {f(y-32*s)} {f(x+30*s)} {f(y-14*s)}V{f(y)}Z", "#E8B56A") + ln(f"M{f(x-14*s)} {f(y-24*s)}l6 8M{f(x)} {f(y-26*s)}l6 8M{f(x+14*s)} {f(y-24*s)}l6 8", 2.5)


def egg(x, y, s=1):
    return S(ed(x, y, 14 * s, 18 * s), C)


def cup(x, y, s=1, col=None, steam=True):
    o = S(f"M{f(x-16*s)} {f(y-22*s)}H{f(x+16*s)}L{f(x+12*s)} {f(y)}H{f(x-12*s)}Z", col or pick(O, P)) + ln(f"M{f(x+15*s)} {f(y-16*s)}q{f(10*s)} 0 {f(8*s)} {f(9*s)}t{f(-10*s)} {f(6*s)}", 3)
    return o + (ln(f"M{f(x-5*s)} {f(y-28*s)}q-4 -6 0 -12M{f(x+5*s)} {f(y-28*s)}q-4 -6 0 -12", 2.5) if steam else "")


def carton(x, y, s=1):
    return S(rd(x - 14 * s, y - 40 * s, 28 * s, 40 * s, 3), C) + S(f"M{f(x-14*s)} {f(y-40*s)}L{f(x)} {f(y-54*s)}L{f(x+14*s)} {f(y-40*s)}Z", pick(BLUE, LAV)) + S(rd(x - 9 * s, y - 28 * s, 18 * s, 12 * s, 2), pick(BLUE, LAV))


def fish(x, y, s=1, col=None):
    return S(f"M{f(x-26*s)} {f(y)}Q{f(x)} {f(y-18*s)} {f(x+18*s)} {f(y)}Q{f(x)} {f(y+18*s)} {f(x-26*s)} {f(y)}ZM{f(x+16*s)} {f(y)}L{f(x+30*s)} {f(y-12*s)}V{f(y+12*s)}Z", col or pick(BLUE, LAV)) + dot(x - 14 * s, y - 3 * s, 2.5 * s)


def bird(x, y, s=1, col=None, fly=False):
    o = S(ed(x, y, 16 * s, 12 * s), col or pick(BLUE, Y)) + S(f"M{f(x+14*s)} {f(y-4*s)}l{f(9*s)} {f(3*s)}l{f(-9*s)} {f(3*s)}Z", O) + dot(x + 7 * s, y - 4 * s, 2 * s)
    w = f"M{f(x-6*s)} {f(y-2*s)}q{f(-6*s)} {f(-18*s)} {f(-16*s)} {f(-14*s)}q{f(4*s)} {f(10*s)} {f(16*s)} {f(14*s)}Z" if fly else f"M{f(x-10*s)} {f(y-2*s)}q{f(8*s)} {f(10*s)} {f(16*s)} 0Z"
    return o + S(w, col or pick(BLUE, Y))


def cloud(x, y, s=1, col=None):
    return S(f"M{f(x-30*s)} {f(y+10*s)}Q{f(x-44*s)} {f(y+10*s)} {f(x-40*s)} {f(y-4*s)}Q{f(x-36*s)} {f(y-16*s)} {f(x-20*s)} {f(y-12*s)}Q{f(x-12*s)} {f(y-30*s)} {f(x+6*s)} {f(y-24*s)}Q{f(x+22*s)} {f(y-30*s)} {f(x+26*s)} {f(y-12*s)}Q{f(x+42*s)} {f(y-10*s)} {f(x+38*s)} {f(y+10*s)}Z", col or C)


def crescent(x, y, s=1):
    return S(f"M{f(x+10*s)} {f(y-30*s)}A{f(32*s)} {f(32*s)} 0 1 0 {f(x+10*s)} {f(y+30*s)}A{f(24*s)} {f(24*s)} 0 1 1 {f(x+10*s)} {f(y-30*s)}Z", Y)


def sun_(x, y, r=20):
    o = "".join(ln(f"M{f(x+(r+5)*math.cos(i*math.pi/4))} {f(y+(r+5)*math.sin(i*math.pi/4))}L{f(x+(r+13)*math.cos(i*math.pi/4))} {f(y+(r+13)*math.sin(i*math.pi/4))}", 3, O) for i in range(8))
    return o + S(cd(x, y, r), Y)


def bench(x, y, s=1):
    return S(rd(x - 40 * s, y - 26 * s, 80 * s, 8 * s, 2), pick(O, RED)) + S(rd(x - 40 * s, y - 42 * s, 80 * s, 8 * s, 2), pick(O, RED)) + ln(f"M{f(x-32*s)} {f(y-18*s)}V{f(y)}M{f(x+32*s)} {f(y-18*s)}V{f(y)}", 4)


def bike(x, y, s=1, col=None):
    c = col or pick(RED, BLUE)
    o = f'<circle cx="{f(x-26*s)}" cy="{f(y-16*s)}" r="{f(16*s)}" fill="none" stroke="{B}" stroke-width="4"/><circle cx="{f(x+26*s)}" cy="{f(y-16*s)}" r="{f(16*s)}" fill="none" stroke="{B}" stroke-width="4"/>'
    return o + ln(f"M{f(x-26*s)} {f(y-16*s)}L{f(x-6*s)} {f(y-40*s)}H{f(x+16*s)}L{f(x+26*s)} {f(y-16*s)}M{f(x-6*s)} {f(y-40*s)}L{f(x+4*s)} {f(y-16*s)}L{f(x+16*s)} {f(y-40*s)}M{f(x+16*s)} {f(y-40*s)}l{f(-4*s)} {f(-10*s)}h{f(10*s)}", 5, c)


def plane(x, y, s=1):
    return (S(f"M{f(x-50*s)} {f(y)}Q{f(x-50*s)} {f(y-10*s)} {f(x-36*s)} {f(y-10*s)}H{f(x+40*s)}Q{f(x+56*s)} {f(y-6*s)} {f(x+40*s)} {f(y+4*s)}H{f(x-40*s)}Z", C)
            + S(f"M{f(x)} {f(y-6*s)}L{f(x-18*s)} {f(y+26*s)}H{f(x-6*s)}L{f(x+16*s)} {f(y-4*s)}Z", pick(BLUE, LAV)) + S(f"M{f(x-40*s)} {f(y-8*s)}L{f(x-50*s)} {f(y-28*s)}H{f(x-40*s)}L{f(x-28*s)} {f(y-10*s)}Z", pick(RED, O))
            + "".join(dot(x + i * 10 * s, y - 3 * s, 2.5 * s, pick(BLUE, LAV)) for i in range(-2, 4)))


def ticket(x, y, s=1, rot=0):
    return f'<g transform="rotate({rot} {f(x)} {f(y)})">' + S(rd(x - 30 * s, y - 16 * s, 60 * s, 32 * s, 4), pick(Y, O)) + ln(f"M{f(x+12*s)} {f(y-16*s)}v{f(32*s)}", 2, B) + txt(x - 9 * s, y, "★", 16 * s) + "</g>"


def phone(x, y, s=1, ring=False):
    o = S(rd(x - 14 * s, y - 26 * s, 28 * s, 52 * s, 6), B) + S(rd(x - 10 * s, y - 20 * s, 20 * s, 36 * s, 2), pick(LAV, BLUE))
    return o + (ln(f"M{f(x+22*s)} {f(y-20*s)}q8 8 0 16M{f(x+30*s)} {f(y-28*s)}q14 16 0 32M{f(x-22*s)} {f(y-20*s)}q-8 8 0 16M{f(x-30*s)} {f(y-28*s)}q-14 16 0 32", 3) if ring else "")


def laptop(x, y, s=1):
    return S(rd(x - 34 * s, y - 46 * s, 68 * s, 42 * s, 4), B) + S(rd(x - 28 * s, y - 40 * s, 56 * s, 30 * s, 2), pick(BLUE, LAV)) + S(f"M{f(x-44*s)} {f(y-4*s)}H{f(x+44*s)}L{f(x+38*s)} {f(y+4*s)}H{f(x-38*s)}Z", "#C9CED8")


def camera(x, y, s=1):
    return S(rd(x - 26 * s, y - 16 * s, 52 * s, 34 * s, 6), B) + S(rd(x - 12 * s, y - 22 * s, 18 * s, 8 * s, 2), B) + S(cd(x, y + 1 * s, 11 * s), pick(BLUE, LAV)) + dot(x + 18 * s, y - 9 * s, 3 * s, Y)


def envelope(x, y, s=1):
    return S(rd(x - 30 * s, y - 20 * s, 60 * s, 40 * s, 3), C) + ln(f"M{f(x-30*s)} {f(y-20*s)}L{f(x)} {f(y+2*s)}L{f(x+30*s)} {f(y-20*s)}", 2.5) + heart(x + 18 * s, y + 8 * s, .3 * s)


def tv(x, y, s=1, inner=""):
    return S(rd(x - 40 * s, y - 56 * s, 80 * s, 50 * s, 6), B) + S(rd(x - 34 * s, y - 50 * s, 68 * s, 38 * s, 3), pick(LAV, BLUE)) + inner + ln(f"M{f(x-14*s)} {f(y)}l{f(14*s)} {f(-6*s)}l{f(14*s)} {f(6*s)}", 3)


def pad(x, y, s=1):
    return S(f"M{f(x-30*s)} {f(y-10*s)}Q{f(x-30*s)} {f(y-20*s)} {f(x-20*s)} {f(y-20*s)}H{f(x+20*s)}Q{f(x+30*s)} {f(y-20*s)} {f(x+30*s)} {f(y-10*s)}L{f(x+34*s)} {f(y+8*s)}Q{f(x+30*s)} {f(y+16*s)} {f(x+18*s)} {f(y+6*s)}H{f(x-18*s)}Q{f(x-30*s)} {f(y+16*s)} {f(x-34*s)} {f(y+8*s)}Z", pick(B, BLUE)) + ln(f"M{f(x-20*s)} {f(y-6*s)}h{f(10*s)}M{f(x-15*s)} {f(y-11*s)}v{f(10*s)}", 2.5, C) + dot(x + 16 * s, y - 8 * s, 3 * s, RED) + dot(x + 22 * s, y - 2 * s, 3 * s, Y)


def hat(x, y, s=1, col=None):
    return S(ed(x, y, 30 * s, 6 * s), col or B) + S(rd(x - 18 * s, y - 24 * s, 36 * s, 24 * s, 6), col or B) + S(rd(x - 18 * s, y - 8 * s, 36 * s, 5 * s, 1), pick(RED, O))


def shirt(x, y, s=1, col=None):
    return S(f"M{f(x-12*s)} {f(y-30*s)}L{f(x-30*s)} {f(y-20*s)}L{f(x-24*s)} {f(y-6*s)}L{f(x-16*s)} {f(y-10*s)}V{f(y+22*s)}H{f(x+16*s)}V{f(y-10*s)}L{f(x+24*s)} {f(y-6*s)}L{f(x+30*s)} {f(y-20*s)}L{f(x+12*s)} {f(y-30*s)}Q{f(x)} {f(y-20*s)} {f(x-12*s)} {f(y-30*s)}Z", col or pick(BLUE, G))


def key_(x, y, s=1):
    return f'<circle cx="{f(x-16*s)}" cy="{f(y)}" r="{f(10*s)}" fill="{Y}" stroke="{B}" stroke-width="3"/>' + S(f"M{f(x-6*s)} {f(y-3*s)}H{f(x+22*s)}V{f(y+3*s)}H{f(x+18*s)}V{f(y+9*s)}H{f(x+13*s)}V{f(y+3*s)}H{f(x-6*s)}Z", Y)


def umbrella(x, y, s=1, col=None):
    return S(f"M{f(x-36*s)} {f(y)}Q{f(x)} {f(y-44*s)} {f(x+36*s)} {f(y)}Z", col or pick(RED, P)) + ln(f"M{f(x)} {f(y)}V{f(y+40*s)}q0 8 -8 8", 3.5)


def box(x, y, s=1, col=None, open_=False):
    o = S(rd(x - 28 * s, y - 40 * s, 56 * s, 40 * s, 2), col or "#D9A66B") + ln(f"M{f(x-28*s)} {f(y-30*s)}H{f(x+28*s)}", 2)
    return o + (S(f"M{f(x-28*s)} {f(y-40*s)}L{f(x-40*s)} {f(y-56*s)}L{f(x-14*s)} {f(y-52*s)}Z", col or "#D9A66B") + S(f"M{f(x+28*s)} {f(y-40*s)}L{f(x+40*s)} {f(y-56*s)}L{f(x+14*s)} {f(y-52*s)}Z", col or "#D9A66B") if open_ else "")


def bowl(x, y, s=1, col=None, food=None):
    return S(f"M{f(x-26*s)} {f(y-16*s)}H{f(x+26*s)}Q{f(x+24*s)} {f(y+4*s)} {f(x)} {f(y+4*s)}Q{f(x-24*s)} {f(y+4*s)} {f(x-26*s)} {f(y-16*s)}Z", col or pick(RED, O)) + (food or "")


def carrot(x, y, s=1, rot=0):
    return f'<g transform="rotate({rot} {f(x)} {f(y)})">' + S(f"M{f(x-8*s)} {f(y-20*s)}H{f(x+8*s)}L{f(x)} {f(y+20*s)}Z", O) + S(f"M{f(x)} {f(y-20*s)}l{f(-8*s)} {f(-12*s)}l{f(8*s)} {f(5*s)}l{f(8*s)} {f(-5*s)}Z", G) + "</g>"


def tear_face(x, y):
    return drop(x, y, 6, pick(BLUE, LAV))


def sweat(x, y):
    return drop(x, y, 6, "#9CC8F0")


def snowflake(x, y, r=8):
    return ln(f"M{f(x-r)} {f(y)}H{f(x+r)}M{f(x-r*.5)} {f(y-r*.87)}L{f(x+r*.5)} {f(y+r*.87)}M{f(x+r*.5)} {f(y-r*.87)}L{f(x-r*.5)} {f(y+r*.87)}", 2.2, "#6E9BD8")


def cake(x, y, s=1):
    o = S(rd(x - 34 * s, y - 30 * s, 68 * s, 30 * s, 6), pick(P, Y)) + S(rd(x - 24 * s, y - 52 * s, 48 * s, 22 * s, 6), pick(Y, C)) + ln(f"M{f(x-34*s)} {f(y-18*s)}q{f(8.5*s)} {f(8*s)} {f(17*s)} 0t{f(17*s)} 0t{f(17*s)} 0t{f(17*s)} 0", 3, C)
    return o + S(rd(x - 3 * s, y - 68 * s, 6 * s, 16 * s, 2), pick(BLUE, C)) + drop(x, y - 74 * s, 6 * s, pick(O, RED))


@sc("bread")
def _(): return fig(-46, GROUND, .95, "hold", pick(O, P), "open") + put("table", 40, GROUND - 40, .5) + loaf(40, GROUND - 46, .9) + put("day", 76, -70, .18)
@sc("egg")
def _(): return fig(-50, GROUND, .9, "point", pick(G, BLUE), "open") + egg(40, 10, 2.6) + sparkle(78, -40, 10, Y) + txt(80, -70, "!", 34)
@sc("milk")
def _(): return fig(-14, GROUND, .8, "hold", pick(Y, O), "smile", kid=True) + carton(16, -2, .8) + carton(66, GROUND - 4, 1.1)
@sc("rice")
def _(): return put("table", 0, GROUND - 52, .65) + bowl(-26, GROUND - 58, 1, pick(RED, O), S(f"M-46 {GROUND-74}Q-26 {GROUND-92} -6 {GROUND-74}Z", C)) + bowl(30, GROUND - 58, 1, pick(BLUE, LAV), S(f"M10 {GROUND-74}Q30 {GROUND-92} 50 {GROUND-74}Z", C)) + PP(-70, -50, .6) + PP(74, -50, .6, "smile", pick(G, BLUE), pick(O, B))
@sc("fish")
def _(): return put("cat", -40, 0, .45) + heart(-40, -66, .7) + plate(40, GROUND - 6, 1.1) + fish(40, GROUND - 16, 1)
@sc("meat")
def _(): return fig(-40, GROUND, .95, "stand", pick(BLUE, G), "flat") + plate(40, 30, 1.1) + S(ed(40, 22, 26, 16), "#B5653A") + ln("M60 30l16 6", 6, C) + ln("M24 -30L60 8M60 -30L24 8", 5, pick(RED, O))
@sc("fruit")
def _(): return S("M-96 -20H20V30H-96Z", pick(O, RED)) + "".join(S(cd(x, y, 12), c) for x, y, c in [(-80, -30, RED), (-58, -32, O), (-36, -30, Y), (-14, -32, G), (8, -30, RED)]) + fig(54, GROUND, .9, "point", pick(P, O), "smile", flip=True)
@sc("vegetable")
def _(): return fig(-50, GROUND, .9, "point", pick(G, BLUE), "open") + plate(36, 30, 1.2) + carrot(20, 18, .9, 60) + S(cd(44, 16, 12), G) + S(cd(56, 22, 9), G) + fig(76, GROUND, .55, "stand", pick(Y, O), "sad", kid=True)
@sc("tea")
def _(): return fig(-50, GROUND, .9, "give", pick(P, O), "smile") + cup(4, -6, 1, pick(G, Y)) + fig(56, GROUND, .9, "stand", pick(BLUE, G), "open", pick(O, B), flip=True)
@sc("coffee")
def _(): return fig(-30, GROUND, 1, "stand", pick(BLUE, G), "tired") + cup(40, 10, 1.4, "#8B5A3C") + zz(-10, -86, 14)
@sc("bird")
def _(): return tree(0, GROUND - 40, 2.1) + bird(26, -46, 1, pick(BLUE, Y)) + note(54, -76, 18, pick(P, RED)) + note(-40, -70, 14, pick(BLUE, P))
@sc("tree")
def _(): return tree(10, GROUND - 46, 2.4) + fig(-74, GROUND, .6, "point", pick(O, P), "open") + S(rd(60, GROUND - 22, 40, 22, 3), pick(C, Y))
@sc("sea")
def _(): return sea(-110, 110, 0) + PP(-40, -10, .6, "open") + PP(30, -6, .6, "smile", pick(G, BLUE), pick(O, B)) + sea(-110, 110, 20) + sun_(76, -62, 14)
@sc("sky")
def _(): return f'<rect x="-110" y="-100" width="220" height="170" fill="#BFDDFB"/>' + cloud(-40, -50, .9) + cloud(50, -66, .7) + sun_(70, -20, 14) + fig(-30, GROUND, .8, "up", pick(O, P), "open")
@sc("rain")
def _(): return cloud(0, -64, 1.5, "#C9CED8") + "".join(drop(x, y, 6, pick(BLUE, LAV)) for x, y in [(-50, -20), (-10, -10), (30, -24), (60, 0), (-70, 10)]) + fig(-6, GROUND, .8, "stand", pick(O, P), "sad") + put("time", 74, 30, .2)
@sc("snow")
def _(): return S("M-110 70L-40 -50L0 0L40 -70L110 70Z", pick(BLUE, LAV)) + S("M-40 -50L-60 -16L-40 -26L-24 -12Z", C) + S("M40 -70L16 -30L34 -36L50 -24L60 -36Z", C) + "".join(snowflake(x, y) for x, y in [(-80, -70), (-10, -84), (80, -40), (90, -86), (-90, -20)])
@sc("sun")
def _(): return sun_(30, -40, 34) + fig(-50, GROUND, .9, "stand", pick(O, P), "tired") + ln("M-66 -28h30", 6) + S(rd(-70, -36, 16, 10, 4), B) + S(rd(-48, -36, 16, 10, 4), B)
@sc("moon")
def _(): return f'<rect x="-110" y="-100" width="220" height="170" fill="#2E3557"/>' + crescent(30, -40, 1.2) + sparkle(-70, -70, 8, Y) + sparkle(80, 10, 6, Y) + sparkle(-20, -86, 6, Y) + fig(-50, GROUND, .8, "point", pick(O, P), "open")
@sc("star")
def _(): return f'<rect x="-110" y="-100" width="220" height="170" fill="#2E3557"/>' + "".join(sparkle(x, y, r, Y) for x, y, r in [(-80, -70, 10), (-30, -86, 8), (20, -60, 12), (70, -80, 9), (86, -30, 7), (-60, -30, 7), (40, -20, 8), (0, -30, 6)]) + fig(-20, GROUND, .8, "up", pick(O, P), "open")
@sc("park")
def _(): return tree(-80, GROUND - 40, 1) + tree(84, GROUND - 40, .9) + bench(0, GROUND, 1.1) + PP(-20, 0, .5, "smile") + PP(20, 0, .5, "open", pick(G, BLUE), pick(O, B)) + loaf(0, -2, .4)
@sc("hospital")
def _(): return S(rd(-30, -70, 120, 140, 4), C) + S(rd(16, -60, 28, 28, 2), RED) + S(rd(26, -66, 8, 40, 0), C) + S(rd(10, -50, 40, 8, 0), C) + "".join(S(rd(-18 + i * 28, -16, 18, 16, 2), pick(BLUE, LAV)) for i in range(4)) + S(rd(18, 34, 24, 36, 2), pick(BLUE, LAV)) + fig(-70, GROUND, .8, "stand", pick(P, O), "sad", "#C9CED8")
@sc("doctor")
def _(): return fig(-50, GROUND, .9, "stand", pick(O, P), "sad") + fig(46, GROUND, 1, "point", C, "smile", flip=True) + ln("M38 -2q-4 20 8 22q12 -2 8 -22", 2.5) + dot(46, 20, 4) + sweat(-66, -40)
@sc("bus")
def _(): return bus(30, 20, 1.1) + fig(-74, GROUND, .8, "stand", pick(O, P), "flat") + put("time", -40, -60, .22) + txt(84, -50, "!!", 26)
@sc("bike")
def _(): return bike(0, GROUND, 1.4) + fig(0, 16, .7, "sit", pick(Y, O), "open", kid=True) + put("school", 80, -40, .28) + lines_fast(-60, 0, 3, 20, 12)
@sc("plane")
def _(): return plane(20, -30, 1.3) + cloud(-60, -70, .6) + put("time", -66, 30, .26) + txt(-66, 64, "10:00", 14)
@sc("ticket")
def _(): return fig(-50, GROUND, .9, "give", pick(O, P), "smile") + ticket(16, -6, .9, -10) + ticket(28, 10, .9, 8) + num(76, -60, "2", 22)
@sc("phone")
def _(): return put("table", 0, GROUND - 56, .7) + phone(0, GROUND - 54, 1, True) + fig(-76, GROUND, .6, "point", pick(G, BLUE), "open")
@sc("computer")
def _(): return fig(-50, GROUND, .9, "sit", pick(BLUE, G), "flat") + put("table", 30, GROUND - 44, .55) + laptop(30, GROUND - 40, .8)
@sc("picture")
def _(): return fig(-56, GROUND, .8, "hold", pick(G, BLUE)) + camera(-24, -20, .7) + fig(36, GROUND, .8, "wave", pick(O, P), "open") + fig(72, GROUND, .8, "wave", pick(P, Y), "smile", pick(O, B), flip=True)
@sc("letter")
def _(): return fig(-50, GROUND, .9, "sit", pick(P, O), "smile") + put("table", 30, GROUND - 44, .55) + envelope(30, GROUND - 52, .8) + PP(76, -60, .42, "smile", pick(B, C), "#D0D0D0")
@sc("music")
def _(): return fig(-20, GROUND, 1, "stand", pick(G, BLUE), "sleepy") + ln("M-38 -14Q-38 -46 -20 -46Q-2 -46 -2 -14", 5) + S(rd(-44, -24, 10, 18, 4), B) + S(rd(-6, -24, 10, 18, 4), B) + note(40, -50, 22, pick(P, BLUE)) + note(66, -20, 18, pick(BLUE, P)) + heart(60, -80, .5)
@sc("movie")
def _(): return f'<rect x="-110" y="-100" width="220" height="170" fill="#2E3557"/>' + S(rd(-70, -80, 140, 70, 4), C) + S(f"M-10 -60L20 -45L-10 -30Z", pick(RED, O)) + PP(-50, 30, .55, "open") + PP(0, 30, .55, "smile", pick(G, BLUE), pick(O, B)) + PP(50, 30, .55, "open", pick(Y, O))
@sc("game")
def _(): return fig(-40, GROUND, .7, "hold", pick(Y, O), "open", kid=True) + pad(-12, -8, .6) + fig(46, GROUND, .7, "hold", pick(G, BLUE), "smile", pick(O, B), kid=True, flip=True) + pad(18, -8, .6)
@sc("ball")
def _(): return fig(-50, GROUND, .9, "up", pick(BLUE, G), "open") + ball(10, -50, 14) + lines_fast(-6, -50, 3, 16, 10) + fig(64, GROUND, .9, "wave", pick(O, P), "smile", pick(O, B), flip=True)
@sc("hat")
def _(): return fig(0, GROUND, 1.2, "stand", pick(G, BLUE), "smile") + hat(0, -38, 1.1) + sparkle(60, -60, 10, Y)
@sc("clothes")
def _(): return fig(-50, GROUND, .9, "point", pick(O, P), "open") + ln("M0 -50H100", 4) + shirt(24, -14, .9, pick(BLUE, G)) + shirt(72, -14, .9, pick(P, Y)) + ln("M24 -44v-6M72 -44v-6", 3)
@sc("key")
def _(): return fig(-40, GROUND, .95, "up", pick(O, P), "sad") + bubble(-20, -86, "?", 22) + sofa(50, 40, .5) + key_(60, 64, .7)
@sc("umbrella")
def _(): return fig(-30, GROUND, .95, "point", pick(O, P), "open") + umbrella(40, -10, 1) + drop(-80, -60, 7, pick(BLUE, LAV)) + drop(80, -70, 7, pick(BLUE, LAV))
@sc("week")
def _(): return calendar(ln("M-52 -12l6 6l10 -12", SW + 1, pick(G, RED)) + ln("M8 -12l6 6l10 -12", SW + 1, pick(G, RED)))
@sc("birthday")
def _(): return cake(0, GROUND, 1.1) + fig(-66, GROUND, .8, "up", pick(O, P), "open") + fig(66, GROUND, .8, "up", pick(G, BLUE), "open", pick(O, B), flip=True) + sparkle(-30, -84, 10, Y) + sparkle(40, -80, 8, Y)
@sc("play")
def _(): return tree(-84, GROUND - 40, .9) + fig(-30, GROUND, .7, "run", pick(Y, O), "open", kid=True) + fig(30, GROUND, .7, "up", pick(P, RED), "open", pick(O, B), kid=True) + ball(70, GROUND - 14, 12)
@sc("watch")
def _(): return sofa(-30, 40, .6) + PP(-30, 6, .5, "open") + tv(60, 30, .8) + put("night", 80, -70, .18)
@sc("study")
def _(): return fig(-50, GROUND, .9, "sit", pick(BLUE, G), "flat") + put("table", 30, GROUND - 44, .55) + put("book", 30, GROUND - 46, .28) + bubble(60, -70, "ABC", 18)
@sc("work")
def _(): return S(rd(10, -70, 90, 140, 4), C) + S("M0 -70H110L55 -96Z", pick(BLUE, LAV)) + "".join(S(rd(22 + i * 26, -50, 12, 70, 2), pick(LAV, C)) for i in range(3)) + fig(-50, GROUND, .9, "stand", pick(BLUE, G), "smile") + put("job", -20, 40, .2)
@sc("call")
def _(): return fig(-50, GROUND, .9, "wave", pick(O, P), "open") + phone(-26, -40, .5) + put("night", 70, -60, .22) + fig(56, GROUND, .8, "wave", pick(G, BLUE), "smile", pick(O, B), flip=True) + phone(36, -36, .45)
@sc("send")
def _(): return laptop(-30, 30, .9) + arrow(10, -10, 60, -40, pick(O, RED), 6) + envelope(76, -56, .6)
@sc("use")
def _(): return fig(-50, GROUND, .9, "point", pick(O, P), "open") + bubble(-34, -86, "?", 22) + f'<g transform="rotate(30 40 0)">{S(rd(34, -30, 12, 60, 3), pick(BLUE, G))}{S("M34 30H46L40 44Z", C)}</g>' + fig(70, GROUND, .8, "stand", pick(G, BLUE), "smile", pick(O, B), flip=True)
@sc("find")
def _(): return fig(-30, GROUND, 1, "point", pick(G, BLUE), "open") + coin(40, GROUND - 8, 10, Y) + sparkle(56, 40, 10, Y) + txt(60, -60, "!", 34)
@sc("lose")
def _(): return fig(-20, GROUND, 1, "up", pick(O, P), "sad") + bubble(40, -70, "?", 26) + S(rd(50, 10, 40, 28, 6), "#C9CED8") + ln("M50 10L90 38M90 10L50 38", 3, RED)
@sc("carry")
def _(): return fig(-30, GROUND, 1, "hold", pick(BLUE, G), "flat") + box(6, 0, 1.1) + sweat(-56, -60) + fig(70, GROUND, .8, "point", pick(O, P), "open", flip=True)
@sc("wash")
def _(): return S(rd(-10, 0, 110, 70, 4), "#C9CED8") + S(rd(0, 0, 90, 20, 3), pick(BLUE, LAV)) + fig(-50, GROUND, .9, "hold", pick(P, O), "smile") + plate(40, -4, .7) + "".join(S(cd(x, y, r), "#DDEFFF") for x, y, r in [(20, -14, 6), (60, -20, 5), (44, -26, 4)])
@sc("clean")
def _(): return fig(-20, GROUND, 1, "hold", pick(G, BLUE), "smile") + ln("M10 -10L40 66", 5, pick(O, Y)) + S("M28 58L54 58L60 72L24 72Z", pick(Y, O)) + sparkle(70, 40, 10, Y) + sparkle(-80, -40, 8, Y)
@sc("dance")
def _(): return fig(-40, GROUND, .9, "up", pick(P, RED), "open") + fig(40, GROUND, .9, "wave", pick(BLUE, G), "open", pick(O, B), flip=True) + note(0, -70, 20, pick(O, G)) + note(70, -80, 14, pick(BLUE, P))
@sc("draw")
def _(): return fig(-50, GROUND, .7, "point", pick(Y, O), "smile", kid=True) + S(rd(-10, -60, 100, 80, 4), C) + put("dog", 20, -22, .22) + put("cat", 64, -22, .2)
@sc("laugh")
def _(): return fig(-60, GROUND, .8, "up", pick(O, P), "open") + fig(0, GROUND, .8, "stand", pick(G, BLUE), "open", pick(O, B)) + fig(60, GROUND, .8, "up", pick(P, Y), "open", flip=True) + txt(-30, -80, "ha", 20) + txt(30, -86, "ha", 20) + txt(84, -70, "!", 24)
@sc("cry")
def _(): return S(ed(0, 40, 70, 26), pick(LAV, C)) + S(blob(0, 0, 40, random.Random(3)), "#FFE3C8") + fc(0, 0, 36, "sad") + drop(-24, 12, 6, pick(BLUE, LAV)) + drop(24, 12, 6, pick(BLUE, LAV)) + txt(64, -50, "!!", 26)
@sc("sit")
def _(): return put("chair", -10, 10, .45) + fig(56, GROUND, .9, "point", pick(BLUE, G), "smile", flip=True) + fig(-70, GROUND, .8, "sit", pick(O, P), "smile")
@sc("stand")
def _(): return fig(0, GROUND, 1.1, "up", pick(O, P), "open") + arrow(70, 40, 70, -50, pick(BLUE, G), 8) + put("chair", -60, 20, .35)
@sc("jump")
def _(): return put("table", 30, GROUND - 48, .6) + put("cat", 30, GROUND - 60, .3) + ln("M-60 40Q-30 -60 20 -30", 3) + arrow(0, -46, 18, -32, pick(O, RED), 4)
@sc("fly")
def _(): return f'<rect x="-110" y="-100" width="220" height="170" fill="#BFDDFB"/>' + bird(-40, -30, 1, BLUE, True) + bird(10, -50, .8, BLUE, True) + bird(50, -20, .9, BLUE, True) + arrow(-80, 30, 80, 30, pick(O, RED), 6) + txt(80, 50, "S", 18)
@sc("ride")
def _(): return bike(-10, GROUND, 1.5) + fig(-10, 10, .8, "sit", pick(BLUE, G), "open") + put("job", 70, 10, .3) + lines_fast(-70, -10, 3, 20, 12)
@sc("drive")
def _(): return put("car", 0, 10, .8) + PP(14, -26, .32, "smile", pick(P, O), pick(O, B)) + put("job", 76, -56, .24)
@sc("travel")
def _(): return fig(-50, GROUND, .95, "wave", pick(O, P), "open") + S(rd(-20, 20, 44, 50, 8), pick(RED, BLUE)) + ln("M-8 20v-12h20v12", 4) + plane(50, -50, .8)
@sc("visit")
def _(): return put("house", 40, -10, .55) + fig(-60, GROUND, .8, "wave", pick(O, P), "open") + fig(80, GROUND, .7, "wave", "#C9CED8", "smile", "#D0D0D0", flip=True)
@sc("meet")
def _(): return fig(-40, GROUND, .95, "give", pick(BLUE, G), "smile") + fig(40, GROUND, .95, "give", pick(O, P), "smile", pick(O, B), flip=True) + sparkle(0, -60, 10, Y)
@sc("love")
def _(): return fig(-30, GROUND, 1, "up", pick(P, O), "open") + note(40, -50, 26, pick(RED, P)) + heart(60, -80, .7) + heart(-70, -60, .5)
@sc("like")
def _(): return fig(-50, GROUND, .95, "point", pick(O, P), "open") + bubble(-34, -88, "?", 22) + put("cat", 44, 20, .45) + heart(60, -50, .6)
@sc("start")
def _(): return f'<rect x="-110" y="-100" width="220" height="170" fill="#2E3557"/>' + S(rd(-70, -80, 140, 70, 4), C) + S("M-10 -60L20 -45L-10 -30Z", pick(RED, O)) + put("time", 60, 30, .28) + txt(60, 64, "7:00", 14, C)
@sc("finish")
def _(): return fig(-50, GROUND, .9, "up", pick(Y, O), "open", kid=True) + put("table", 30, GROUND - 44, .55) + put("book", 30, GROUND - 46, .26) + ln("M60 -60l10 10l20 -24", 6, pick(G, RED))
@sc("choose")
def _(): return "".join(f'<g transform="rotate({r} {x} 0)">' + S(rd(x - 18, -30, 36, 54, 5), c) + txt(x, -3, "?", 20, C) + "</g>" for x, r, c in [(-60, -10, pick(BLUE, LAV)), (-20, -3, pick(RED, O)), (20, 3, pick(G, Y)), (60, 10, pick(P, Y))]) + hand(20, 60, 24, "#FFE3C8", 180)
@sc("light")
def _(): return fig(-30, GROUND, 1, "up", pick(O, P), "open") + put("bag", -30, -86, .26) + sparkle(30, -70, 10, Y) + txt(50, -30, "♪", 26)
@sc("heavy")
def _(): return fig(-30, GROUND, 1, "hold", pick(BLUE, G), "tired") + box(10, 6, 1.2, "#9C7A54") + sweat(-60, -60) + sweat(-50, -76) + txt(74, -40, "!!", 26)
@sc("dark")
def _(): return f'<rect x="-110" y="-100" width="220" height="170" fill="#4A5078"/>' + crescent(60, -60, .7) + put("house", -20, 0, .5) + fig(-80, GROUND, .6, "walk", pick(O, P), "open")
@sc("bright")
def _(): return put("window", 0, -20, .6) + "".join(ln(f"M{x} 30l{d} 30", 4, Y) for x, d in [(-40, -10), (0, 0), (40, 10)]) + fig(70, GROUND, .8, "up", pick(O, P), "open", flip=True) + sun_(-30, -40, 8)
@sc("dirty")
def _(): return put("shoe", 0, 0, .7) + "".join(S(ed(x, y, 8, 5), "#8B6B45") for x, y in [(-30, 10), (10, 0), (40, 16), (-10, 24)]) + txt(70, -50, "!", 30)
@sc("full")
def _(): return fig(-30, GROUND, 1, "hold", pick(O, P), "sleepy") + S(ed(-30, 26, 18, 14), pick(O, P)) + plate(50, 40, 1) + bowl(50, 34, .8)
@sc("empty")
def _(): return box(0, 40, 1.6, None, True) + fig(-76, GROUND, .7, "point", pick(G, BLUE), "open") + txt(60, -50, "?", 30)
@sc("quiet")
def _(): return "".join(S(rd(x, -60, 14, 60, 2), c) for x, c in [(-90, RED), (-74, BLUE), (-58, Y), (-42, G), (-26, P)]) + ln("M-96 0H-14", 4) + fig(40, GROUND, 1, "point", pick(BLUE, G), "flat", flip=True) + txt(70, -80, "Shh", 18)
@sc("noisy")
def _(): return put("city", 0, -10, .7) + bus(-40, 40, .5) + put("car", 50, 44, .3) + txt(-70, -80, "!!", 26) + txt(76, -70, "♪!", 22)
@sc("strong")
def _(): return fig(0, GROUND, 1.1, "up", pick(RED, O), "open") + S(rd(-60, -76, 120, 8, 3), B) + S(cd(-66, -72, 16), B) + S(cd(66, -72, 16), B)
@sc("weak")
def _(): return fig(-40, GROUND, .95, "hold", pick(G, BLUE), "sad") + phone(-10, -10, .7) + "".join(S(rd(30 + i * 14, 0 - i * 12, 10, 12 + i * 12, 2), "#C9CED8" if i else pick(G, BLUE)) for i in range(4))
@sc("tall")
def _(): return fig(-30, GROUND, 1.5, "stand", pick(BLUE, G), "smile") + fig(40, GROUND, .8, "point", pick(O, P), "open", pick(O, B), flip=True) + arrow(80, 60, 80, -80, pick(O, RED), 5)
@sc("sick")
def _(): return put("sleep", 0, 20, .7) + S(rd(-56, -14, 30, 10, 3), C) + "".join(drop(x, y, 5, "#9CC8F0") for x, y in [(-70, -40), (-30, -46)]) + put("hot", 70, -40, .22)
@sc("warm")
def _(): return sun_(60, -50, 24) + fig(-40, GROUND, 1, "up", pick(P, O), "smile") + put("flower", 40, 30, .26)
@sc("cool")
def _(): return f'<rect x="-110" y="-100" width="220" height="170" fill="#FBD9B0"/>' + S("M-30 -20A40 40 0 0 1 50 -20Z", O) + fig(-40, GROUND, .9, "stand", pick(BLUE, G), "smile") + ln("M10 -60q20 -8 40 0M30 -40q20 -8 40 0", 3, "#6E9BD8")
@sc("sweet")
def _(): return fig(-40, GROUND, .95, "hold", pick(P, O), "tired") + cake(40, 50, .7) + S(cd(10, -8, 10), C) + txt(70, -60, "!", 30)
@sc("delicious")
def _(): return fig(-40, GROUND, .95, "hold", pick(O, P), "open") + bowl(20, -10, 1, pick(RED, O), S("M0 -26Q20 -34 40 -26Z", "#F2C46B")) + ln("M14 -36q-4 -8 0 -16M26 -36q-4 -8 0 -16", 2.5) + heart(70, -60, .7) + sparkle(-80, -60, 10, Y)
@sc("interesting")
def _(): return fig(-40, GROUND, .95, "point", pick(BLUE, G), "open") + put("know", 30, -50, .3) + fig(56, GROUND, .8, "stand", pick(O, P), "smile", pick(O, B), flip=True)
@sc("angry")
def _(): return fig(0, GROUND, 1.1, "stand", pick(B, BLUE), "sad") + ln("M-14 -48l10 4M14 -48l-10 4", 3) + ln("M40 -76l8 8M56 -78v12M64 -68l-8 6", 4, RED)
@sc("sleepy")
def _(): return fig(0, GROUND, 1.1, "stand", pick(LAV, BLUE), "sleepy") + zz(30, -80, 22) + put("night", -70, -60, .24)
@sc("never")
def _(): return fig(-40, GROUND, .95, "stand", pick(O, P), "flat") + S("M50 -80L70 40H30Z", "#8A8F9C") + ln("M38 -20H62M42 -40H58", 3) + ln("M10 -86L90 50M90 -86L10 50", 5, RED)
@sc("sometimes")
def _(): return calendar(ln("M-22 -12l6 6l10 -12", SW + 1, pick(G, RED)) + ln("M38 40l6 6l10 -12", SW + 1, pick(G, RED)))
@sc("usually")
def _(): return fig(-40, GROUND, .95, "walk", pick(G, BLUE)) + put("job", -10, 30, .2) + put("often", 60, -40, .3)
@sc("early")
def _(): return put("morning", 50, -40, .5) + fig(-40, GROUND, .95, "up", pick(Y, O), "sleepy") + put("time", -70, -66, .2)
@sc("late")
def _(): return fig(-40, GROUND, .95, "run", pick(BLUE, G), "open") + sweat(-70, -66) + put("time", 50, -30, .4) + bubble(10, -90, "Sorry!", 16)
@sc("here")
def _(): return fig(-40, GROUND, .95, "wave", pick(O, P), "open") + bubble(-30, -86, "!", 24) + fig(56, GROUND, .7, "walk", pick(G, BLUE), "smile", pick(O, B), kid=True, flip=True) + arrow(36, 30, -4, 30, pick(BLUE, G), 4)
@sc("there")
def _(): return fig(-56, GROUND, .9, "point", pick(BLUE, G), "smile") + box(60, GROUND, .8) + arrow(-10, -30, 40, 10, pick(O, RED), 5)
@sc("now")
def _(): return fig(-40, GROUND, .95, "hold", pick(BLUE, G), "flat") + laptop(-10, -6, .5) + put("busy", 56, 20, .34) + sweat(-66, -66)
@sc("soon")
def _(): return fig(-50, GROUND, .9, "wave", pick(O, P), "smile") + fig(50, GROUND, .9, "wave", pick(G, BLUE), "smile", pick(O, B), flip=True) + heart(0, -70, .6)
@sc("together")
def _(): return put("table", 0, GROUND - 52, .65) + bowl(-26, GROUND - 58, .8) + bowl(28, GROUND - 58, .8) + PP(-70, -46, .55, "open") + PP(70, -46, .55, "smile", pick(G, BLUE), pick(O, B)) + PP(0, -70, .45, "open", pick(Y, O))


# ---------- 追加の100語(3回目)の例文の絵 ----------
def bed_(x, y, s=1, col=None):
    return S(rd(x - 50 * s, y - 30 * s, 100 * s, 22 * s, 6), col or pick(BLUE, LAV)) + S(rd(x - 56 * s, y - 52 * s, 12 * s, 52 * s, 4), pick(O, RED)) + S(rd(x + 44 * s, y - 40 * s, 12 * s, 40 * s, 4), pick(O, RED)) + S(rd(x - 42 * s, y - 42 * s, 26 * s, 14 * s, 6), C)


def building(x, y, w, h, col, mark=""):
    o = S(rd(x - w / 2, y - h, w, h, 3), col)
    for r in range(int((h - 30) // 26)):
        for c_ in range(int((w - 10) // 22)):
            o += S(rd(x - w / 2 + 8 + c_ * 22, y - h + 12 + r * 26, 12, 14, 2), pick(LAV, C))
    return o + mark


def horse(x, y, s=1, col=None):
    c = col or "#B5794A"
    o = S(rd(x - 34 * s, y - 52 * s, 60 * s, 26 * s, 12), c)
    for lx in (-28, -14, 8, 20):
        o += S(rd(x + lx * s, y - 30 * s, 7 * s, 30 * s, 2), c)
    o += S(f"M{f(x+18*s)} {f(y-46*s)}L{f(x+34*s)} {f(y-78*s)}L{f(x+54*s)} {f(y-70*s)}L{f(x+50*s)} {f(y-60*s)}L{f(x+34*s)} {f(y-56*s)}L{f(x+26*s)} {f(y-40*s)}Z", c)
    o += ln(f"M{f(x+30*s)} {f(y-74*s)}Q{f(x+16*s)} {f(y-64*s)} {f(x+14*s)} {f(y-48*s)}", 5, B) + ln(f"M{f(x-34*s)} {f(y-46*s)}q{f(-14*s)} {f(6*s)} {f(-12*s)} {f(24*s)}", 5, B)
    return o + dot(x + 40 * s, y - 70 * s, 2.5 * s)


def cow(x, y, s=1):
    o = S(rd(x - 36 * s, y - 52 * s, 64 * s, 30 * s, 12), C)
    for lx in (-30, -16, 8, 20):
        o += S(rd(x + lx * s, y - 26 * s, 7 * s, 26 * s, 2), C)
    o += S(ed(x - 14 * s, y - 42 * s, 10 * s, 7 * s), B) + S(ed(x + 10 * s, y - 34 * s, 8 * s, 5 * s), B)
    o += S(rd(x + 22 * s, y - 70 * s, 26 * s, 26 * s, 8), C) + S(ed(x + 35 * s, y - 48 * s, 12 * s, 7 * s), P) + dot(x + 30 * s, y - 60 * s, 2.5 * s) + dot(x + 40 * s, y - 60 * s, 2.5 * s)
    return o + ln(f"M{f(x+22*s)} {f(y-70*s)}l{f(-6*s)} {f(-8*s)}M{f(x+48*s)} {f(y-70*s)}l{f(6*s)} {f(-8*s)}", 3)


def pig(x, y, s=1):
    o = S(ed(x, y - 26 * s, 34 * s, 22 * s), P) + S(cd(x + 28 * s, y - 34 * s, 16 * s), P) + S(ed(x + 40 * s, y - 32 * s, 7 * s, 6 * s), "#F28DAA")
    o += dot(x + 38 * s, y - 33 * s, 1.5 * s) + dot(x + 42 * s, y - 33 * s, 1.5 * s) + ln(f"M{f(x+24*s)} {f(y-40*s)}q3 3 6 0", 2) + S(f"M{f(x+20*s)} {f(y-48*s)}l{f(4*s)} {f(-10*s)}l{f(6*s)} {f(8*s)}Z", P)
    return o + ln(f"M{f(x-34*s)} {f(y-30*s)}q{f(-8*s)} {f(-4*s)} {f(-4*s)} {f(-10*s)}", 2.5)


def rabbit(x, y, s=1):
    o = S(ed(x - 8 * s, y - 60 * s, 6 * s, 20 * s), C) + S(ed(x + 8 * s, y - 60 * s, 6 * s, 20 * s), C) + S(ed(x, y - 20 * s, 22 * s, 20 * s), C) + S(cd(x, y - 40 * s, 15 * s), C)
    return o + dot(x - 5 * s, y - 42 * s, 2 * s) + dot(x + 5 * s, y - 42 * s, 2 * s) + dot(x, y - 37 * s, 2 * s, P) + S(ed(x - 8 * s, y - 60 * s, 2.5 * s, 12 * s), P)


def palm(x, y, s=1):
    o = ln(f"M{f(x)} {f(y)}Q{f(x+6*s)} {f(y-30*s)} {f(x)} {f(y-60*s)}", 8 * s, "#B5794A")
    for a in (-150, -110, -70, -30):
        r = math.radians(a)
        o += S(f"M{f(x)} {f(y-60*s)}Q{f(x+30*s*math.cos(r))} {f(y-60*s+30*s*math.sin(r)-10*s)} {f(x+44*s*math.cos(r))} {f(y-60*s+44*s*math.sin(r)+10*s)}Q{f(x+20*s*math.cos(r))} {f(y-60*s+20*s*math.sin(r))} {f(x)} {f(y-60*s)}Z", G)
    return o


def boat(x, y, s=1):
    return S(f"M{f(x-30*s)} {f(y-10*s)}H{f(x+30*s)}L{f(x+20*s)} {f(y+4*s)}H{f(x-20*s)}Z", pick(RED, O)) + ln(f"M{f(x)} {f(y-10*s)}V{f(y-44*s)}", 3) + S(f"M{f(x+2*s)} {f(y-42*s)}L{f(x+24*s)} {f(y-14*s)}H{f(x+2*s)}Z", C)


def shelf(x, y, s=1):
    o = S(rd(x - 50 * s, y - 90 * s, 100 * s, 90 * s, 3), "#B5794A") + ln(f"M{f(x-50*s)} {f(y-60*s)}H{f(x+50*s)}M{f(x-50*s)} {f(y-30*s)}H{f(x+50*s)}", 3)
    cols = [RED, BLUE, Y, G, P, O, LAV]
    for r in range(3):
        for i in range(7):
            o += S(rd(x - 44 * s + i * 12 * s, y - 86 * s + r * 30 * s, 10 * s, 24 * s, 1), cols[(i + r) % 7], 2)
    return o


def glasses_(x, y, s=1):
    return f'<circle cx="{f(x-12*s)}" cy="{f(y)}" r="{f(9*s)}" fill="#DDEFFF" stroke="{B}" stroke-width="3"/><circle cx="{f(x+12*s)}" cy="{f(y)}" r="{f(9*s)}" fill="#DDEFFF" stroke="{B}" stroke-width="3"/>' + ln(f"M{f(x-3*s)} {f(y)}h{f(6*s)}", 3)


def lemon(x, y, s=1):
    return S(ed(x, y, 20 * s, 14 * s), Y) + dot(x - 20 * s, y, 2.5 * s) + dot(x + 20 * s, y, 2.5 * s)


def tomato(x, y, s=1):
    return S(cd(x, y, 10 * s), RED) + S(f"M{f(x-6*s)} {f(y-9*s)}l{f(6*s)} {f(4*s)}l{f(6*s)} {f(-4*s)}", G)


def puppy(x, y, s=1):
    return put("dog", x, y, .3 * s)


@sc("breakfast")
def _(): return put("morning", 60, -50, .4) + put("table", 0, GROUND - 52, .65) + plate(0, GROUND - 58, .9) + egg(-6, GROUND - 64, .7) + loaf(16, GROUND - 58, .4) + put("time", -70, -40, .24)
@sc("lunch")
def _(): return put("day", 70, -66, .24) + put("table", 0, GROUND - 52, .65) + bowl(-22, GROUND - 58, .7) + bowl(22, GROUND - 58, .7) + PP(-64, -46, .5, "open") + PP(64, -46, .5, "smile", pick(G, BLUE), pick(O, B))
@sc("dinner")
def _(): return put("night", 70, -60, .24) + fig(-40, GROUND, .95, "hold", pick(P, O), "open") + bowl(-10, -8, 1, pick(RED, O), S("M-30 -24Q-10 -34 10 -24Z", "#F2C46B")) + ln("M-16 -34q-4 -8 0 -16M-4 -34q-4 -8 0 -16", 2.5) + fig(56, GROUND, .6, "up", pick(Y, O), "open", kid=True, flip=True)
@sc("kitchen")
def _(): return S(rd(-100, -10, 200, 80, 3), "#D9D2C2") + S(rd(-60, -24, 60, 14, 2), B) + put("cook", -30, -44, .28) + S(rd(20, -80, 70, 40, 3), "#C9CED8") + fig(50, GROUND, .9, "hold", pick(G, BLUE), "smile", flip=True)
@sc("bathroom")
def _(): return fig(-50, GROUND, .95, "point", pick(O, P), "open") + bubble(-34, -86, "?", 22) + S(rd(30, -70, 60, 140, 4), pick(BLUE, LAV)) + S(cd(60, -40, 9), C) + S("M52 -28H68L66 0H54Z", C) + S(cd(60, 10, 9), C) + S("M50 22H70L64 50H56Z", C)
@sc("bed")
def _(): return bed_(0, GROUND, 1.4) + S(blob(-34, GROUND - 52, 14, random.Random(3)), "#FFE3C8") + fc(-34, GROUND - 50, 13, "sleepy") + S(rd(-20, GROUND - 58, 76, 22, 8), pick(P, Y)) + put("time", 70, -60, .24) + txt(70, -22, "11:00", 14)
@sc("garden")
def _(): return put("house", -60, -10, .45) + "".join(put("flower", x, GROUND - 26, .22) for x in (0, 30, 60, 90)) + ln("M-110 50H110", 3, "#8B6B45")
@sc("street")
def _(): return put("shop", -50, -6, .45) + put("shop", 30, -6, .45) + put("shop", 96, -6, .3) + fig(-10, GROUND, .55, "walk", pick(O, P)) + fig(60, GROUND, .55, "walk", pick(G, BLUE), "smile", pick(O, B), flip=True)
@sc("bridge")
def _(): return S(f"M-110 {GROUND}V{GROUND-40}H110V{GROUND}H90Q0 {GROUND-80} -90 {GROUND}Z", pick(O, RED)) + sea(-110, 110, GROUND - 14) + fig(-30, GROUND - 40, .6, "walk", pick(BLUE, G)) + fig(10, GROUND - 40, .6, "walk", pick(P, Y), "smile", pick(O, B))
@sc("airport")
def _(): return plane(10, -50, 1.1) + S(rd(40, -20, 30, 90, 3), C) + S(rd(30, -40, 50, 24, 6), pick(BLUE, LAV)) + fig(-60, GROUND, .8, "point", pick(O, P), "open") + bubble(-44, -86, "?", 20) + S(rd(-30, 30, 30, 40, 6), pick(RED, BLUE))
@sc("hotel")
def _(): return building(30, GROUND, 110, 150, pick(Y, O), S(rd(10, GROUND - 168, 40, 22, 4), pick(RED, BLUE)) + txt(30, GROUND - 157, "★★★", 12, C)) + put("station", -70, 20, .36)
@sc("restaurant")
def _(): return put("table", -10, GROUND - 52, .65) + plate(-30, GROUND - 58, .5) + plate(10, GROUND - 58, .5) + fig(70, GROUND, .9, "hold", C, "smile", flip=True) + "".join(PP(x, -66, .32, "smile", c) for x, c in [(-70, pick(O, P)), (-40, pick(G, BLUE)), (-10, pick(P, Y))]) + heart(30, -84, .5)
@sc("library")
def _(): return shelf(-40, GROUND, 1) + fig(46, GROUND, .9, "hold", pick(BLUE, G), "smile", flip=True) + put("book", 26, -8, .24)
@sc("office")
def _(): return building(30, GROUND, 100, 170, pick(BLUE, LAV)) + num(30, GROUND - 190 + 10, "10", 20) + fig(-60, GROUND, .8, "point", pick(G, BLUE), "smile")
@sc("bank")
def _(): return S("M-60 -40H60L0 -76Z", pick(LAV, C)) + S(rd(-60, -40, 120, 110, 3), C) + "".join(S(rd(x, -30, 12, 90, 3), "#D9D2C2") for x in (-46, -16, 14, 40)) + coin(0, -56, 9, Y) + put("time", 80, -50, .2) + txt(80, -16, "3:00", 12)
@sc("market")
def _(): return S("M-96 -20H40V40H-96Z", pick(O, RED)) + "".join(S(cd(x, y, 12), c) for x, y, c in [(-80, -30, RED), (-58, -32, O), (-36, -30, Y), (-14, -32, G), (8, -30, RED), (28, -32, O)]) + S("M-100 -80H80L70 -56H-90Z", pick(RED, O)) + fig(80, GROUND, .6, "wave", pick(G, BLUE), "smile", flip=True)
@sc("beach")
def _(): return S(f"M-110 {GROUND-30}H110V{GROUND}H-110Z", "#F3DDA6") + sea(-110, 110, GROUND - 60) + umbrella(-50, -30, .9, pick(RED, O)) + fig(10, GROUND - 30, .5, "up", pick(Y, O), "open", kid=True) + ball(50, GROUND - 42, 9) + sun_(76, -70, 12)
@sc("island")
def _(): return sea(-110, 110, 0) + S("M-60 20Q0 -40 60 20Z", "#F3DDA6") + palm(0, -10, .8) + palm(-30, 6, .5) + sea(-110, 110, 30) + sun_(70, -66, 12)
@sc("lake")
def _(): return S(ed(0, 30, 100, 34), pick(BLUE, LAV)) + boat(0, 20, 1) + tree(-90, GROUND - 40, .6) + tree(90, GROUND - 40, .7) + put("mountain", 0, -50, .4)
@sc("forest")
def _(): return "".join(tree(x, GROUND - 40 - abs(x) * .1, s) for x, s in [(-90, 1.1), (-40, 1.4), (20, 1.2), (80, 1.3)]) + fig(-6, GROUND, .55, "walk", pick(O, P)) + fig(16, GROUND, .55, "walk", pick(P, Y), "smile", pick(O, B))
@sc("animal")
def _(): return put("dog", -60, 10, .35) + put("cat", 0, 10, .35) + rabbit(60, GROUND - 2, .9) + bubble(0, -76, "?", 24)
@sc("horse")
def _(): return horse(-10, GROUND, 1.4) + lines_fast(-80, -30, 3, 20, 12)
@sc("cow")
def _(): return cow(-10, GROUND, 1.3) + carton(76, GROUND, 1)
@sc("pig")
def _(): return S(ed(0, GROUND - 6, 90, 14), "#8B6B45") + pig(-6, GROUND - 6, 1.4) + zz(40, -50, 20)
@sc("rabbit")
def _(): return rabbit(0, GROUND, 1.8) + arrow(60, -40, 60, -100, pick(O, RED), 4) + sparkle(-60, -50, 10, Y)
@sc("baby")
def _(): return S(ed(0, 40, 70, 22), pick(LAV, C)) + S(blob(0, 6, 36, random.Random(4)), "#FFE3C8") + fc(0, 6, 32, "sleepy") + zz(40, -50, 20)
@sc("boy")
def _(): return fig(-40, GROUND, .95, "point", pick(BLUE, G), "smile") + fig(40, GROUND, .65, "wave", pick(Y, O), "open", kid=True, flip=True)
@sc("girl")
def _(): return fig(0, GROUND, .8, "hold", pick(P, RED), "smile", pick(O, B), kid=True) + put("book", 30, -4, .22) + sparkle(70, -50, 10, Y)
@sc("man")
def _(): return fig(-50, GROUND, .85, "point", pick(O, P), "open") + bubble(-34, -82, "?", 22) + fig(46, GROUND, 1, "stand", pick(B, BLUE), "flat", flip=True) + hat(46, -38, .6)
@sc("woman")
def _(): return fig(-50, GROUND, .85, "point", pick(O, P), "smile") + fig(46, GROUND, 1, "stand", C, "smile", pick(O, B), flip=True) + ln("M38 -2q-4 20 8 22q12 -2 8 -22", 2.5)
@sc("brother")
def _(): return fig(-30, GROUND, 1, "wave", pick(BLUE, G), "smile") + fig(34, GROUND, .8, "wave", pick(G, Y), "open", flip=True) + heart(0, -80, .5)
@sc("sister")
def _(): return put("city", 50, -10, .5) + fig(-40, GROUND, 1, "wave", pick(P, O), "smile", pick(O, B)) + bubble(50, -80, "Tokyo", 14)
@sc("mother")
def _(): return fig(-20, GROUND, 1.05, "stand", C, "smile", pick(O, B)) + S(rd(-34, -76, 28, 10, 4), C) + S(rd(-24, -80, 8, 14, 0), pick(RED, P)) + fig(50, GROUND, .6, "wave", pick(Y, O), "open", kid=True, flip=True)
@sc("father")
def _(): return sea(-10, 110, GROUND - 26) + fig(-40, GROUND, 1, "hold", pick(G, BLUE), "smile") + ln("M-10 -30L60 -80", 3) + ln("M60 -80V20", 1.5) + fish(66, 30, .5)
@sc("son")
def _(): return fig(-40, GROUND, 1, "point", pick(BLUE, G), "smile") + fig(40, GROUND, .55, "up", pick(Y, O), "open", kid=True, flip=True) + num(60, -60, "5", 22)
@sc("daughter")
def _(): return fig(-56, GROUND, .8, "stand", pick(BLUE, G)) + fig(-20, GROUND, .8, "stand", pick(P, O), "smile", pick(O, B)) + fig(50, GROUND, .85, "hold", pick(Y, O), "smile", pick(O, B), flip=True) + put("learn", 50, -70, .22)
@sc("glasses")
def _(): return fig(-20, GROUND, 1.05, "hold", pick(O, P), "flat") + put("book", 10, -10, .26) + glasses_(60, -50, 1.4) + txt(60, -20, "?", 26)
@sc("pen")
def _(): return fig(-50, GROUND, .9, "point", pick(G, BLUE), "open") + bubble(-34, -86, "?", 20) + f'<g transform="rotate(30 40 -10)">{S(rd(34, -40, 12, 60, 3), pick(BLUE, G))}{S("M34 20H46L40 34Z", C)}</g>' + fig(76, GROUND, .8, "stand", pick(O, P), "smile", pick(O, B), flip=True)
@sc("cake")
def _(): return fig(-50, GROUND, .9, "up", pick(P, O), "open") + cake(30, GROUND, 1) + S(rd(4, GROUND - 32, 52, 10, 3), "#6B3E26")
@sc("chocolate")
def _(): return fig(-40, GROUND, .95, "point", pick(O, P), "open") + bubble(-24, -86, "?", 20) + S(rd(20, -30, 60, 40, 4), "#6B3E26") + ln("M40 -30V10M60 -30V10M20 -10H80", 2.5, "#4A2A18") + S("M18 -32H82V-14H18Z", pick(RED, Y))
@sc("understand")
def _(): return fig(-20, GROUND, 1.05, "stand", pick(BLUE, G), "flat") + txt(30, -70, "?", 40) + txt(60, -40, "?", 26) + txt(10, -90, "?", 20)
@sc("answer")
def _(): return S(rd(-96, -74, 110, 70, 6), pick(G, B)) + txt(-41, -40, "Q?", 26, C) + fig(50, GROUND, 1, "up", pick(O, P), "open", flip=True) + bubble(60, -88, "A!", 20)
@sc("ask")
def _(): return fig(-46, GROUND, .95, "point", pick(G, BLUE), "smile") + bubble(-30, -86, "?", 24) + fig(50, GROUND, .95, "stand", pick(O, P), "open", pick(O, B), flip=True)
@sc("smile")
def _(): return fig(0, GROUND, 1.2, "wave", pick(P, O), "smile", pick(O, B)) + sparkle(-60, -60, 12, Y) + sparkle(60, -70, 10, Y) + heart(70, -20, .5)
@sc("throw")
def _(): return fig(-40, GROUND, 1, "wave", pick(O, P), "open") + S(cd(30, -50, 10), "#9AA1B0") + ln("M-6 -40L40 -60", 2.5) + ln("M10 -86L90 20M90 -86L10 20", 5, RED)
@sc("catch")
def _(): return fig(20, GROUND, 1, "up", pick(BLUE, G), "open") + ball(20, -96, 12) + lines_fast(-20, -90, 3, 20, 10) + fig(-70, GROUND, .7, "wave", pick(O, P), "smile")
@sc("push")
def _(): return S(rd(20, -60, 40, 70, 6), "#C9CED8") + S(cd(40, -24, 12), RED) + fig(-30, GROUND, 1, "point", pick(G, BLUE), "smile") + sparkle(70, -40, 10, Y)
@sc("pull")
def _(): return put("door", 50, -6, .56) + fig(-30, GROUND, 1, "hold", pick(P, O), "smile") + arrow(30, -30, -6, -30, pick(O, RED), 4)
@sc("cut")
def _(): return cake(0, GROUND, 1.2) + ln("M-30 -60L40 30", 4, pick(BLUE, B)) + ln("M-40 -70L-30 -60", 8, pick(O, RED)) + num(70, -60, "6", 22)
@sc("break")
def _(): return fig(-40, GROUND, 1, "up", pick(O, P), "open") + S("M30 50L40 30L50 52Z", "#DDEFFF") + S("M54 56L64 36L74 54Z", "#DDEFFF") + S("M44 66L52 54L62 68Z", "#DDEFFF") + txt(70, -40, "!!", 28)
@sc("fix")
def _(): return bike(30, GROUND, 1.1) + fig(-50, GROUND, .9, "hold", pick(BLUE, G), "smile") + put("make", -14, -6, .22)
@sc("build")
def _(): return S(rd(0, -40, 90, 110, 2), "#D9A66B") + ln("M0 -40H90M0 -10H90M0 20H90M45 -40V70", 2.5) + S("M-10 -40L45 -90L100 -40Z", pick(RED, O)) + fig(-60, GROUND, .8, "hold", pick(Y, O), "open") + hat(-60, -52, .5, Y)
@sc("grow")
def _(): return S(rd(-100, 40, 200, 30, 3), "#8B6B45") + "".join(ln(f"M{x} 40V-10", 4, G) + tomato(x - 6, -4, .9) + tomato(x + 6, 12, .8) for x in (-20, 30, 80)) + fig(-70, GROUND, .8, "hold", pick(O, P), "smile")
@sc("hold")
def _(): return fig(-40, GROUND, .95, "give", pick(P, O), "smile") + put("bag", 0, -6, .26) + fig(50, GROUND, .95, "hold", pick(G, BLUE), "open", pick(O, B), flip=True)
@sc("bring")
def _(): return fig(-30, GROUND, 1, "hold", pick(Y, O), "smile", kid=True) + S(rd(0, -20, 40, 30, 6), pick(BLUE, RED)) + ln("M6 -20V-30H34V-20", 3) + put("school", 70, -10, .3)
@sc("pay")
def _(): return fig(-40, GROUND, .95, "give", pick(BLUE, G), "smile") + S(rd(0, -16, 36, 22, 4), pick(Y, O)) + ln("M0 -10H36", 3) + bubble(-20, -86, "?", 20) + S(rd(50, -10, 50, 80, 4), "#C9CED8")
@sc("wake")
def _(): return put("sleep", 0, 20, .75) + put("time", 66, -50, .3) + ln("M40 -80l-8 -8M92 -80l8 -8", 3) + txt(66, -14, "6:00", 14)
@sc("wear")
def _(): return fig(0, GROUND, 1.2, "stand", pick(B, BLUE), "smile") + S("M-4 -6L0 -2L4 -6L2 26H-2Z", pick(RED, O)) + put("job", 50, 40, .22)
@sc("climb")
def _(): return S("M-110 70L20 -80L110 70Z", pick(G, BLUE)) + fig(-20, 0, .5, "up", pick(O, RED), "open") + fig(-50, 34, .5, "walk", pick(BLUE, G)) + S("M20 -80V-104L40 -96L20 -88Z", RED)
@sc("fall")
def _(): return f'<g transform="rotate(-30 0 40)">{fig(0, GROUND, .9, "up", pick(O, P), "open")}</g>' + S(ed(-50, GROUND - 4, 14, 5), "#9CC8F0") + txt(60, -50, "!", 36)
@sc("hug")
def _(): return fig(-14, GROUND, 1, "hold", pick(P, O), "smile", pick(O, B)) + fig(20, GROUND, .6, "hold", pick(Y, O), "smile", kid=True, flip=True) + heart(4, -86, .7)
@sc("shout")
def _(): return fig(-40, GROUND, 1, "up", pick(RED, O), "open") + ln("M0 -50l30 -10M0 -40h36M0 -30l30 10", 4, pick(RED, O)) + txt(70, -40, "!!", 36)
@sc("smell")
def _(): return fig(-30, GROUND, 1, "hold", pick(P, O), "sleepy") + put("flower", 20, -30, .26) + ln("M20 -70q10 -10 0 -20t0 -20M40 -66q10 -10 0 -20", 2.5, P)
@sc("taste")
def _(): return fig(-30, GROUND, 1, "hold", pick(G, BLUE), "open") + bowl(20, -6, .8, pick(RED, O), S("M4 -18Q20 -24 36 -18Z", "#F2C46B")) + heart(60, -60, .6) + sparkle(-80, -60, 10, Y)
@sc("try")
def _(): return fig(-30, GROUND, 1, "up", pick(O, P), "open") + ball(40, -40, 14) + ln("M40 -20Q60 20 80 60", 3) + fig(70, GROUND, .6, "wave", pick(G, BLUE), "smile", kid=True, flip=True)
@sc("remember")
def _(): return fig(-40, GROUND, .95, "point", pick(BLUE, G), "smile") + bubble(-24, -88, "?", 22) + fig(46, GROUND, .95, "stand", pick(O, P), "open", pick(O, B), flip=True) + S(rd(60, -96, 40, 30, 4), C) + PP(80, -80, .25)
@sc("believe")
def _(): return fig(0, GROUND, 1.1, "up", pick(O, P), "open") + txt(-60, -60, "!?", 30) + sparkle(60, -60, 12, Y) + sparkle(70, -20, 8, Y)
@sc("change")
def _(): return PP(-50, -10, .9, "smile", pick(O, P)) + arrow(-10, 0, 20, 0, pick(BLUE, G), 6) + PP(60, -10, .9, "open", pick(O, P), pick(O, B)) + sparkle(90, -60, 10, Y)
@sc("arrive")
def _(): return put("train", 0, 10, .7) + put("time", 76, -60, .24) + txt(76, -26, "9:00", 12)
@sc("leave")
def _(): return put("house", -50, -6, .5) + fig(30, GROUND, .9, "walk", pick(BLUE, G), "smile") + put("time", 76, -60, .24) + txt(76, -26, "8:00", 12)
@sc("soft")
def _(): return S(rd(-60, -20, 120, 60, 24), C) + ln("M-30 10q30 10 60 0", 2.5) + fig(70, GROUND, .8, "hold", pick(P, O), "sleepy", flip=True) + heart(-60, -60, .5)
@sc("hard")
def _(): return fig(-40, GROUND, 1, "hold", pick(O, P), "sad") + loaf(30, 10, 1.2) + txt(70, -40, "!?", 26)
@sc("wet")
def _(): return put("shoe", 0, 10, .6) + "".join(drop(x, y, 7, "#6E9BD8") for x, y in [(-50, -40), (-20, -60), (20, -50), (50, -64), (70, -30)]) + S(ed(0, 50, 80, 10), "#9CC8F0")
@sc("dry")
def _(): return ln("M-100 -60H100", 3) + S(rd(-60, -60, 50, 70, 3), pick(BLUE, LAV)) + S(rd(10, -60, 50, 70, 3), pick(P, Y)) + sun_(80, -80, 14)
@sc("thick")
def _(): return S(rd(-50, -30, 100, 90, 6), pick(RED, BLUE)) + ln("M-44 -24V54", 3, C) + fig(76, GROUND, .7, "point", pick(O, P), "open", flip=True) + arrow(-80, 60, -80, -30, pick(O, RED), 4)
@sc("thin")
def _(): return S(rd(-60, 40, 120, 10, 2), pick(Y, O)) + fig(76, GROUND, .7, "point", pick(G, BLUE), "smile", flip=True) + put("write", -10, -20, .4)
@sc("wide")
def _(): return S("M-110 70L-30 -60H30L110 70Z", "#9AA1B0") + ln("M0 -50V-30M0 -10V10M0 30V50", 4, C) + put("car", -30, 30, .3) + put("car", 40, 30, .3) + arrow(-100, 80, 100, 80, pick(O, RED), 3)
@sc("narrow")
def _(): return S(rd(-100, -70, 80, 140, 2), "#D9D2C2") + S(rd(20, -70, 80, 140, 2), "#D9D2C2") + S(rd(-20, -70, 40, 140, 0), "#9AA1B0") + fig(0, GROUND, .6, "walk", pick(O, P))
@sc("deep")
def _(): return S(rd(-100, -40, 200, 110, 0), "#3D6AE0") + boat(0, -40, .9) + ln("M0 -30V60", 2, C) + fish(40, 30, .6, Y) + fish(-50, 50, .5, O)
@sc("famous")
def _(): return fig(0, GROUND, 1.1, "up", pick(Y, O), "open") + note(-60, -60, 20, pick(P, RED)) + sparkle(60, -70, 12, Y) + sparkle(-80, -10, 8, Y) + "".join(PP(x, 50, .4, "open", c) for x, c in [(-70, pick(G, BLUE)), (70, pick(P, O))])
@sc("popular")
def _(): return pad(0, -40, 1.2) + "".join(fig(x, GROUND, .55, "up", c, "open", kid=True) for x, c in [(-70, pick(Y, O)), (-24, pick(P, RED)), (24, pick(G, BLUE)), (70, pick(O, P))])
@sc("dangerous")
def _(): return sea(-110, 110, 0) + S("M-20 -80L20 -10H-60Z", Y) + txt(-20, -36, "!", 30) + fig(70, GROUND, .8, "point", pick(RED, O), "open", flip=True)
@sc("safe")
def _(): return put("house", -40, -6, .5) + put("house", 30, 0, .4) + fig(80, GROUND, .6, "wave", pick(G, BLUE), "smile", flip=True) + S("M-80 -70L-60 -78L-40 -70V-50Q-60 -36 -80 -50Z", pick(G, BLUE))
@sc("free")
def _(): return S(rd(-40, -60, 110, 120, 3), C) + "".join(S(rd(-30 + i * 34, -46, 24, 30, 2), c) for i, c in enumerate([RED, BLUE, Y])) + fig(-80, GROUND, .7, "up", pick(O, P), "open") + txt(16, 30, "¥0", 26, pick(RED, B))
@sc("rich")
def _(): return fig(-30, GROUND, 1, "up", pick(Y, O), "open") + coin(40, 40, 12, Y) + coin(60, 26, 12, Y) + coin(50, 54, 12, Y) + put("money", 60, -40, .3)
@sc("poor")
def _(): return put("house", 0, -10, .5) + fig(-60, GROUND, .8, "stand", pick(LAV, BLUE), "smile") + fig(60, GROUND, .7, "stand", pick(O, P), "smile", pick(O, B), kid=True) + heart(0, -86, .6)
@sc("lucky")
def _(): return fig(-30, GROUND, 1, "up", pick(G, BLUE), "open") + S("M50 -40l10 -20l10 20l-10 20z", G) + S("M40 -50l20 10l-20 10l-20 -10z", G) + sparkle(80, -70, 12, Y) + sparkle(-80, -60, 10, Y)
@sc("sour")
def _(): return fig(-30, GROUND, 1, "hold", pick(Y, O), "flat") + lemon(10, -10, 1) + txt(50, -50, "!!", 30)
@sc("spicy")
def _(): return fig(-30, GROUND, 1, "stand", pick(RED, O), "open") + bowl(40, 20, 1, pick(B, BLUE), S("M14 4Q40 -6 66 4Z", "#C8402B")) + ln("M-26 -30h-30", 4, RED) + drop(-60, -70, 6, "#9CC8F0")
@sc("cute")
def _(): return put("dog", 20, 10, .45) + fig(-60, GROUND, .85, "up", pick(P, O), "open") + heart(20, -70, .7) + heart(60, -50, .4)
@sc("again")
def _(): return fig(-40, GROUND, .95, "point", pick(G, BLUE), "open") + bubble(-24, -86, "?", 22) + fig(50, GROUND, .95, "stand", pick(O, P), "smile", pick(O, B), flip=True) + arrow(30, -70, 70, -70, pick(O, RED), 3) + arrow(70, -50, 30, -50, pick(O, RED), 3)
@sc("already")
def _(): return fig(-30, GROUND, 1, "stand", pick(O, P), "smile") + S(ed(-30, 26, 16, 12), pick(O, P)) + plate(50, 40, 1) + ln("M70 -40l10 10l20 -24", 6, pick(G, RED))
@sc("still")
def _(): return put("window", 0, -16, .6) + "".join(drop(x, y, 6, pick(BLUE, LAV)) for x, y in [(-20, -40), (10, -20), (30, -50)]) + fig(70, GROUND, .8, "stand", pick(O, P), "sad", flip=True)
@sc("very")
def _(): return fig(-20, GROUND, 1.05, "hold", pick(BLUE, LAV), "tired") + "".join(snowflake(x, y, 10) for x, y in [(-80, -70), (40, -60), (70, -20), (-60, -10), (0, -90)])
@sc("maybe")
def _(): return fig(-40, GROUND, .95, "stand", pick(G, BLUE), "flat") + cloud(40, -40, 1, C) + snowflake(30, 0, 8) + snowflake(56, -6, 8) + txt(80, -80, "?", 30)
@sc("quickly")
def _(): return fig(0, GROUND, 1, "run", pick(O, RED), "open") + lines_fast(-36, -20, 4, 30, 12) + bubble(-50, -80, "!", 24)
@sc("slowly")
def _(): return fig(-40, GROUND, .95, "point", pick(G, BLUE), "smile") + put("slow", 50, 20, .4) + bubble(-24, -86, "…", 20)
@sc("before")
def _(): return put("hand", -50, -10, .45) + "".join(S(cd(x, y, r), "#DDEFFF") for x, y, r in [(-70, -50, 8), (-30, -60, 6), (-60, -80, 5)]) + arrow(-10, 0, 20, 0, pick(O, RED), 4) + put("food", 60, 0, .4)
@sc("after")
def _(): return put("night", 70, -60, .24) + fig(-50, GROUND, .9, "walk", pick(BLUE, G)) + fig(-10, GROUND, .9, "walk", pick(P, O), "smile", pick(O, B)) + put("dog", 50, 50, .26)
@sc("also")
def _(): return fig(-40, GROUND, .95, "point", pick(O, P), "open") + heart(-20, -80, .5) + fig(30, GROUND, .95, "up", pick(G, BLUE), "open", pick(O, B), flip=True) + heart(40, -90, .5) + put("dog", 80, 50, .26)


# ---------- 追加の100語(4回目)の例文の絵 ----------
def bigface(x=0, y=-10, s=1.6, mood="smile", hair=B):
    return PP(x, y, s, mood, pick(O, P), hair)


def point_at(x1, y1, x2, y2):
    return arrow(x1, y1, x2, y2, pick(RED, O), 4)


def blossom_tree(x, y, s, col):
    o = S(rd(x - 7 * s, y - 10 * s, 14 * s, 50 * s, 3), "#B5794A") + S(blob(x, y - 28 * s, 34 * s, random.Random(int(x) + 7), .08), col)
    return o


@sc("face")
def _(): return fig(-20, GROUND, 1.1, "hold", pick(G, BLUE), "sleepy") + "".join(S(cd(x, y, r), "#DDEFFF") for x, y, r in [(-50, -70, 6), (10, -80, 5), (-30, -90, 4)]) + S(rd(30, 0, 60, 70, 4), "#C9CED8") + S(rd(36, 6, 48, 14, 3), pick(BLUE, LAV))
@sc("mouth")
def _(): return bigface(-20, -20, 1.5, "open") + point_at(60, 20, 0, 6) + fig(70, GROUND, .7, "stand", C, "smile", flip=True)
@sc("ear")
def _(): return put("dog", 0, 0, .75) + point_at(-80, -60, -50, -30) + point_at(80, -60, 50, -30)
@sc("nose")
def _(): return bigface(0, -10, 1.6, "flat") + S(ed(0, 6, 8, 6), RED) + "".join(snowflake(x, y, 7) for x, y in [(-70, -70), (70, -60), (80, 0), (-80, 0)])
@sc("hair")
def _(): return fig(0, GROUND, 1.1, "stand", pick(P, O), "smile", pick(O, B)) + S("M-18 -64Q-26 -20 -20 10L-12 -40ZM18 -64Q26 -20 20 10L12 -40Z", pick(O, B)) + sparkle(50, -60, 10, Y)
@sc("foot")
def _(): return fig(-20, GROUND, 1, "stand", pick(BLUE, G), "sad") + S(cd(-12, GROUND - 4, 12), "none") + ln("M10 50l14 -6M14 60l16 0", 3, RED) + txt(50, -40, "!", 30)
@sc("arm")
def _(): return fig(0, GROUND, 1.05, "stand", pick(G, BLUE), "sad") + S(rd(6, -40, 18, 34, 4), C) + ln("M6 -30L24 -40M6 -20L24 -30", 2)
@sc("tooth")
def _(): return fig(-20, GROUND, 1.05, "hold", pick(Y, O), "open", kid=True) + ln("M0 -40L30 -60", 5, pick(BLUE, G)) + S(rd(26, -68, 14, 8, 2), C) + put("night", 70, -60, .2)
@sc("body")
def _(): return fig(0, GROUND, 1, "up", pick(RED, O), "open") + heart(-60, -40, .6) + sparkle(60, -60, 10, Y) + lines_fast(-50, 20, 3, 20, 12)
@sc("spring")
def _(): return blossom_tree(-30, GROUND - 40, 1.8, "#F8C8D8") + "".join(S(cd(x, y, 4), "#F4A6BD") for x, y in [(30, -40), (60, -20), (40, 10), (80, -50)]) + fig(70, GROUND, .6, "up", pick(Y, O), "open", kid=True, flip=True)
@sc("summer")
def _(): return sun_(60, -60, 24) + sea(-110, 110, 30) + fig(-30, 30, .7, "up", pick(RED, O), "open") + umbrella(-80, -10, .6, pick(Y, O))
@sc("autumn")
def _(): return blossom_tree(-20, GROUND - 40, 1.8, "#E4572E") + "".join(S(ed(x, y, 6, 4), c) for x, y, c in [(40, -10, O), (60, 20, RED), (30, 40, Y), (80, 50, O)])
@sc("winter")
def _(): return S(f"M-110 {GROUND-10}H110V{GROUND}H-110Z", C) + "".join(snowflake(x, y, 7) for x, y in [(-80, -70), (-30, -86), (20, -60), (70, -80), (90, -30), (-60, -20)]) + S(cd(40, 40, 22), C) + S(cd(40, 6, 16), C) + dot(35, 2, 2.5) + dot(45, 2, 2.5) + S("M40 8l12 4l-12 2Z", O)
@sc("year")
def _(): return S(rd(-60, -60, 120, 90, 8), C) + txt(0, -30, "2027", 36, pick(RED, B)) + sparkle(-80, -70, 12, Y) + sparkle(80, -60, 10, Y) + sparkle(70, 40, 8, Y)
@sc("month")
def _(): return calendar(ln("M-52 -12l6 6l10 -12", SW + 1, pick(G, RED))) + put("train", 70, 50, .25)
@sc("hour")
def _(): return S(rd(-70, -80, 110, 70, 4), C) + S("M-30 -60L0 -45L-30 -30Z", pick(RED, O)) + put("wait", 70, 0, .4) + num(70, -66, "2h", 20)
@sc("color")
def _(): return "".join(S(cd(x, -20, 18), c) for x, c in [(-80, RED), (-40, O), (0, Y), (40, G), (80, BLUE)]) + fig(0, GROUND, .6, "point", pick(P, O), "open") + bubble(40, -76, "?", 20)
@sc("number")
def _(): return phone(-30, 0, 1.6) + txt(-30, -10, "123", 14, C) + fig(50, GROUND, .9, "point", pick(G, BLUE), "open", flip=True) + bubble(60, -86, "?", 20)
@sc("question")
def _(): return S(rd(-96, -70, 110, 70, 6), pick(G, B)) + fig(60, GROUND, .9, "point", pick(BLUE, G), "smile", flip=True) + fig(-60, GROUND, .55, "up", pick(Y, O), "open", kid=True) + txt(-40, -36, "?", 34, C)
@sc("idea")
def _(): return fig(-20, GROUND, 1.05, "up", pick(O, P), "open") + put("know", 50, -60, .34)
@sc("problem")
def _(): return fig(-40, GROUND, 1, "wave", pick(G, BLUE), "smile") + bubble(-20, -86, "OK!", 18) + fig(50, GROUND, .8, "stand", pick(P, O), "smile", pick(O, B), flip=True) + put("good", 60, -60, .2)
@sc("story")
def _(): return fig(-40, GROUND, 1, "hold", pick(P, O), "smile") + put("book", -10, -10, .3) + fig(50, GROUND, .6, "sit", pick(Y, O), "open", kid=True, flip=True) + put("house", 50, -70, .2)
@sc("song")
def _(): return fig(0, GROUND, 1.05, "up", pick(P, O), "open") + note(-50, -60, 22, pick(RED, P)) + note(50, -70, 18, pick(BLUE, P)) + "".join(PP(x, 50, .35, "open", c) for x, c in [(-70, pick(G, BLUE)), (70, pick(O, Y))])
@sc("shirt")
def _(): return shirt(-20, -10, 1.8, C) + fig(70, GROUND, .8, "point", pick(BLUE, G), "smile", flip=True) + S(rd(-40, 40, 40, 20, 3), "#C9CED8")
@sc("coat")
def _(): return fig(0, GROUND, 1.1, "stand", "#8B5A3C", "smile") + S(rd(-18, -4, 36, 48, 8), "#8B5A3C") + "".join(snowflake(x, y, 7) for x, y in [(-70, -60), (70, -40), (60, -80)])
@sc("cup")
def _(): return cup(0, 30, 2.4, pick(G, Y)) + fig(-70, GROUND, .7, "point", pick(O, P), "open")
@sc("bottle")
def _(): return S(rd(-14, -60, 28, 110, 10), "#BFDDFB") + S(rd(-6, -76, 12, 18, 3), pick(BLUE, LAV)) + S(rd(-14, -20, 28, 30, 2), C) + fig(-70, GROUND, .8, "point", pick(G, BLUE), "smile") + coin(60, 40, 10, Y)
@sc("box")
def _(): return box(0, GROUND, 2) + txt(0, 0, "?", 40) + fig(-80, GROUND, .6, "point", pick(O, P), "open")
@sc("desk")
def _(): return put("table", 0, GROUND - 52, .65) + "".join(S(rd(x, GROUND - 66 + d, 24, 14, 2), c) for x, d, c in [(-40, 0, C), (-20, -10, Y), (0, -4, C), (16, -14, P)]) + put("book", 30, GROUND - 74, .16) + txt(60, -60, "!?", 24)
@sc("wall")
def _(): return S(rd(-110, -100, 220, 170, 0), "#EADFCB") + S(rd(-40, -70, 80, 60, 3), "#B5794A") + S(rd(-32, -62, 64, 44, 2), pick(BLUE, LAV)) + put("mountain", 0, -40, .2) + fig(70, GROUND, .6, "point", pick(O, P), "open", flip=True)
@sc("floor")
def _(): return S(f"M-110 {GROUND-20}H110V{GROUND}H-110Z", "#D9A66B") + put("cat", 0, GROUND - 40, .5) + zz(40, -20, 18)
@sc("fire")
def _(): return S("M0 -60Q30 -20 20 20Q10 40 0 40Q-10 40 -20 20Q-30 -20 0 -60Z", O) + S("M0 -20Q14 0 8 26Q0 32 -8 26Q-14 0 0 -20Z", Y) + ln("M-40 40L40 50M-40 50L40 40", 8, "#8B5A3C") + S("M60 -60L80 -20H40Z", Y) + txt(60, -32, "!", 20)
@sc("wind")
def _(): return ln("M-100 -40q40 -20 80 0t80 0M-90 0q40 -20 80 0t80 0M-100 40q40 -20 80 0t80 0", 4, "#9CC8F0") + tree(70, GROUND - 40, 1) + fig(-40, GROUND, .8, "stand", pick(O, P), "sad") + hat(30, -60, .6)
@sc("cloud")
def _(): return f'<rect x="-110" y="-100" width="220" height="170" fill="#BFDDFB"/>' + sun_(0, -40, 26) + fig(-60, GROUND, .7, "up", pick(O, P), "open")
@sc("leaf")
def _(): return tree(-40, GROUND - 40, 1.6) + S("M30 -10q16 -10 20 10q-16 10 -20 -10Z", O) + ln("M30 -10l20 10", 2) + ln("M10 -30q20 10 20 20", 2, "#9AA1B0")
@sc("grass")
def _(): return S(f"M-110 {GROUND-30}H110V{GROUND}H-110Z", "#7BC67E") + "".join(ln(f"M{x} {GROUND-30}l4 -10l4 10", 2, G) for x in range(-100, 110, 14)) + PP(-20, GROUND - 76, .5, "smile") + PP(30, GROUND - 76, .5, "open", pick(G, BLUE), pick(O, B)) + sun_(80, -70, 12)
@sc("stone")
def _(): return S(blob(10, 30, 40, random.Random(9), .1), "#9AA1B0") + fig(-60, GROUND, .9, "hold", pick(BLUE, G), "tired") + sweat(-86, -60)
@sc("gift")
def _(): return fig(-50, GROUND, .9, "give", pick(P, O), "smile") + S(rd(-14, -20, 30, 26, 3), pick(RED, P)) + ln("M1 -20V6", 4, Y) + fig(50, GROUND, .9, "up", pick(G, BLUE), "open", pick(O, B), flip=True) + heart(50, -86, .5)
@sc("holiday")
def _(): return calendar(S(cd(0, 22, 20), pick(RED, O)) + txt(0, 22, "★", 18, C)) + sparkle(80, -60, 10, Y)
@sc("party")
def _(): return "".join(S(ed(x, y, 12, 15), c) + ln(f"M{x} {y+15}q4 12 -2 24", 2) for x, y, c in [(-80, -70, RED), (-50, -80, Y), (60, -76, BLUE), (86, -60, G)]) + "".join(fig(x, GROUND, .6, "up", c, "open", h) for x, c, h in [(-50, pick(O, P), B), (0, pick(G, BLUE), pick(O, B)), (50, pick(P, Y), B)])
@sc("want")
def _(): return fig(-40, GROUND, .95, "point", pick(Y, O), "open", kid=True) + bike(40, GROUND, 1.1, pick(BLUE, G)) + sparkle(60, -40, 10, Y) + heart(-30, -84, .5)
@sc("need")
def _(): return fig(-40, GROUND, .95, "up", pick(O, P), "sad") + S(rd(-60, -10, 40, 40, 3), "#D9A66B") + bubble(-20, -86, "!?", 18) + fig(50, GROUND, .9, "stand", pick(G, BLUE), "smile", pick(O, B), flip=True)
@sc("hope")
def _(): return fig(-40, GROUND, .9, "give", pick(P, O), "smile") + S(rd(-6, -16, 26, 22, 3), pick(RED, P)) + fig(50, GROUND, .9, "stand", pick(G, BLUE), "open", pick(O, B), flip=True) + heart(-40, -80, .5) + txt(0, -70, "?", 22)
@sc("enjoy")
def _(): return S(rd(-20, 20, 40, 46, 8), pick(RED, BLUE)) + fig(-60, GROUND, .9, "wave", pick(O, P), "open") + plane(50, -50, .7) + sparkle(-10, -60, 10, Y)
@sc("say")
def _(): return fig(-40, GROUND, .95, "stand", pick(G, BLUE), "flat") + bubble(-20, -86, "?", 22) + fig(50, GROUND, .95, "stand", pick(O, P), "open", pick(O, B), flip=True) + ln("M30 -60q-10 -10 -20 0", 2.5)
@sc("tell")
def _(): return fig(-40, GROUND, .95, "point", pick(BLUE, G), "smile") + bubble(-20, -86, "?", 22) + fig(50, GROUND, .95, "stand", pick(O, P), "open", pick(O, B), flip=True) + put("name", 56, -70, .2)
@sc("show")
def _(): return fig(-50, GROUND, .9, "give", pick(G, BLUE), "smile") + ticket(0, -12, .7) + fig(56, GROUND, .9, "point", B, "smile", flip=True) + hat(56, -54, .5)
@sc("put")
def _(): return fig(-50, GROUND, .9, "point", pick(BLUE, G), "smile") + put("bag", 40, 30, .35) + arrow(40, -40, 40, 0, pick(O, RED), 4)
@sc("turn")
def _(): return S("M-30 70V-20H-110V-60H30V70Z", "#9AA1B0") + arrow(0, 60, 0, -40, pick(O, RED), 5) + arrow(0, -40, -70, -40, pick(O, RED), 5) + put("car", 50, 40, .22)
@sc("get")
def _(): return fig(-20, GROUND, 1, "hold", pick(P, O), "open") + envelope(16, -20, .7) + heart(50, -60, .5) + sparkle(-70, -60, 10, Y)
@sc("keep")
def _(): return fig(-50, GROUND, .9, "give", pick(G, BLUE), "smile") + S(rd(-14, -20, 30, 26, 3), pick(RED, P)) + fig(50, GROUND, .9, "hold", pick(O, P), "open", pick(O, B), flip=True) + bubble(-30, -86, "OK!", 16)
@sc("borrow")
def _(): return fig(-50, GROUND, .9, "point", pick(O, P), "open") + bubble(-34, -86, "?", 20) + umbrella(20, -20, .6) + fig(60, GROUND, .9, "stand", pick(G, BLUE), "smile", pick(O, B), flip=True) + drop(-80, -40, 6, pick(BLUE, LAV))
@sc("lend")
def _(): return fig(-50, GROUND, .9, "give", pick(G, BLUE), "smile") + coin(0, -10, 10, Y) + coin(14, -4, 10, Y) + fig(56, GROUND, .9, "hold", pick(O, P), "open", pick(O, B), flip=True)
@sc("return")
def _(): return fig(-50, GROUND, .9, "give", pick(BLUE, G), "smile") + put("book", 0, -10, .26) + shelf(70, GROUND, .55)
@sc("rest")
def _(): return bench(0, GROUND, 1.2) + PP(-20, 0, .55, "sleepy") + PP(24, 0, .55, "sleepy", pick(G, BLUE), pick(O, B)) + cup(70, 30, .7) + tree(-90, GROUND - 40, .7)
@sc("practice")
def _(): return fig(-56, GROUND, .85, "sit", pick(P, O), "smile") + S(rd(-30, 6, 110, 40, 6), B) + "".join(S(rd(-24 + i * 15, 10, 12, 30, 2), C) for i in range(7)) + note(60, -50, 20, pick(BLUE, P)) + put("often", 70, -80, .2)
@sc("check")
def _(): return S(rd(-30, -70, 90, 120, 4), C) + "".join(ln(f"M-16 {-50+i*24}h40", 3, "#B9AE95") + ln(f"M34 {-56+i*24}l6 6l10 -12", 4, pick(G, RED)) for i in range(4)) + fig(-76, GROUND, .7, "point", pick(BLUE, G), "smile")
@sc("explain")
def _(): return S(rd(-100, -76, 120, 76, 6), pick(G, B)) + ln("M-86 -50h40M-86 -36h60M-86 -22h30", 3, C) + fig(50, GROUND, .95, "point", pick(O, P), "smile", flip=True) + bubble(60, -88, "?", 18)
@sc("decide")
def _(): return fig(0, GROUND, 1.05, "stand", pick(G, BLUE), "flat") + bowl(-60, -40, .8, pick(RED, O)) + loaf(60, -30, .7) + txt(-20, -80, "?", 24) + txt(20, -86, "?", 20)
@sc("feel")
def _(): return fig(0, GROUND, 1.1, "up", pick(Y, O), "open") + heart(-50, -60, .7) + heart(50, -70, .5) + sun_(80, -40, 10)
@sc("hear")
def _(): return phone(-40, 0, 1.4, True) + fig(50, GROUND, .95, "hold", pick(O, P), "open", flip=True) + bubble(60, -88, "?", 20)
@sc("look")
def _(): return fig(-50, GROUND, .95, "point", pick(P, O), "open") + bird(40, -50, 1.2, pick(BLUE, Y), True) + fig(0, GROUND, .6, "stand", pick(Y, O), "open", kid=True)
@sc("worry")
def _(): return fig(-40, GROUND, .9, "stand", pick(LAV, BLUE), "sad") + fig(40, GROUND, .9, "wave", pick(O, P), "smile", pick(O, B), flip=True) + heart(40, -84, .5)
@sc("thank")
def _(): return fig(-40, GROUND, .95, "hold", pick(O, P), "smile") + S(rd(-14, -20, 30, 26, 3), pick(RED, P)) + fig(50, GROUND, .95, "wave", pick(G, BLUE), "smile", pick(O, B), flip=True) + heart(0, -80, .6) + heart(30, -94, .4)
@sc("invite")
def _(): return fig(-50, GROUND, .9, "give", pick(P, O), "smile") + envelope(0, -10, .6) + fig(56, GROUND, .9, "up", pick(G, BLUE), "open", pick(O, B), flip=True) + sparkle(60, -80, 10, Y)
@sc("join")
def _(): return fig(-60, GROUND, .7, "stand", pick(O, P), "smile") + fig(-20, GROUND, .7, "stand", pick(G, BLUE), "smile", pick(O, B)) + fig(60, GROUND, .8, "wave", pick(P, Y), "open", flip=True) + bubble(60, -76, "?", 18)
@sc("win")
def _(): return S("M-20 -60H20V-40Q20 -10 0 -10Q-20 -10 -20 -40Z", Y) + S(rd(-6, -10, 12, 20, 2), Y) + S(rd(-18, 10, 36, 8, 2), Y) + fig(-60, GROUND, .8, "up", pick(RED, O), "open") + fig(60, GROUND, .8, "up", pick(RED, O), "open", pick(O, B), flip=True) + sparkle(0, -84, 12, Y)
@sc("count")
def _(): return fig(-50, GROUND, .9, "hold", pick(Y, O), "open", kid=True) + "".join(num(-10 + i * 28, -40 + (i % 2) * 20, str(i + 1), 18) for i in range(4))
@sc("kick")
def _(): return fig(-30, GROUND, 1.1, "kick", pick(BLUE, G), "open") + ball(40, GROUND - 40, 16) + lines_fast(70, GROUND - 50, 3, 18, 10)
@sc("move")
def _(): return put("house", 60, -6, .45) + box(-20, GROUND, .9) + box(-20, GROUND - 36, .7) + fig(-70, GROUND, .8, "hold", pick(O, P), "smile") + arrow(10, 0, 30, 0, pick(BLUE, G), 4)
@sc("same")
def _(): return put("bag", -40, 0, .5) + put("bag", 40, 0, .5) + txt(0, 0, "=", 40)
@sc("different")
def _(): return cup(-40, 30, 1.6, pick(RED, O)) + bowl(40, 20, 1.4, pick(BLUE, G)) + txt(0, 0, "≠", 40)
@sc("important")
def _(): return put("sleep", 0, 10, .75) + S("M60 -80L70 -50H50Z", pick(RED, O)) + txt(60, -64, "!", 16, C) + heart(-60, -60, .5)
@sc("right")
def _(): return S(rd(-30, -60, 90, 110, 4), C) + S(cd(15, -5, 34), "none") + f'<circle cx="15" cy="-5" r="34" fill="none" stroke="{RED}" stroke-width="7"/>' + fig(-76, GROUND, .7, "up", pick(Y, O), "open")
@sc("wrong")
def _(): return S(rd(-30, -60, 90, 110, 4), C) + ln("M-10 -40L40 30M40 -40L-10 30", 8, RED) + fig(-76, GROUND, .7, "stand", pick(BLUE, G), "sad")
@sc("true")
def _(): return fig(-40, GROUND, .95, "stand", pick(O, P), "open") + bubble(-20, -86, "?!", 20) + fig(50, GROUND, .95, "point", pick(G, BLUE), "smile", pick(O, B), flip=True)
@sc("special")
def _(): return cake(0, GROUND, 1) + sparkle(-60, -60, 14, Y) + sparkle(60, -70, 12, Y) + sparkle(-80, 0, 8, Y) + sparkle(80, 10, 8, Y) + heart(0, -96, .5)
@sc("bored")
def _(): return sofa(0, 40, .7) + PP(0, 6, .55, "flat") + txt(50, -40, "…", 30) + put("time", -70, -60, .2)
@sc("excited")
def _(): return "".join(fig(x, GROUND, .6, "up", c, "open", h, kid=True) for x, c, h in [(-50, pick(Y, O), B), (0, pick(P, RED), pick(O, B)), (50, pick(G, BLUE), B)]) + sparkle(-80, -60, 10, Y) + sparkle(80, -70, 12, Y) + txt(0, -90, "!!", 24)
@sc("surprised")
def _(): return fig(-30, GROUND, 1, "up", pick(O, P), "open") + S(rd(20, -30, 60, 40, 4), C) + ln("M28 -20h44M28 -10h40M28 0h30", 2.5) + txt(-30, -96, "!!", 26)
@sc("afraid")
def _(): return fig(-50, GROUND, .95, "stand", pick(BLUE, LAV), "sad") + sweat(-76, -60) + put("dog", 50, 20, .5) + txt(-10, -80, "!", 26)
@sc("nervous")
def _(): return fig(-40, GROUND, 1, "stand", pick(G, BLUE), "sad") + sweat(-66, -60) + sweat(-14, -70) + S(rd(20, -30, 60, 70, 4), C) + ln("M30 -16h40M30 -2h40M30 12h30", 2.5)
@sc("careful")
def _(): return fig(-40, GROUND, .95, "point", pick(O, P), "open") + bubble(-24, -86, "!", 22) + S(ed(50, GROUND - 4, 30, 8), "#9CC8F0") + fig(50, GROUND, .55, "walk", pick(Y, O), "open", kid=True)
@sc("healthy")
def _(): return fig(-40, GROUND, 1, "up", pick(G, BLUE), "open") + plate(40, 30, 1.1) + carrot(30, 18, .8, 60) + S(cd(50, 20, 10), G) + heart(-40, -86, .5)
@sc("fresh")
def _(): return S(rd(-60, 10, 120, 40, 8), "#D9A66B") + "".join(egg(x, 0, .9) for x in (-36, -12, 12, 36)) + sparkle(60, -40, 10, Y) + sparkle(-60, -30, 8, Y)
@sc("ready")
def _(): return fig(-40, GROUND, .95, "wave", pick(BLUE, G), "smile") + S(rd(-6, 20, 40, 46, 8), pick(RED, BLUE)) + bubble(-20, -86, "?", 20) + fig(60, GROUND, .85, "up", pick(O, P), "open", pick(O, B), flip=True)
@sc("perfect")
def _(): return S(rd(-30, -60, 90, 110, 4), C) + txt(15, -30, "100", 28, pick(RED, O)) + sparkle(60, 20, 12, Y) + fig(-76, GROUND, .7, "up", pick(O, P), "open")
@sc("round")
def _(): return S(ed(0, 20, 70, 20), pick(O, RED)) + S(rd(-6, 34, 12, 36, 2), pick(O, RED)) + plate(-20, 12, .6) + plate(30, 16, .6)
@sc("loud")
def _(): return S(rd(-30, -60, 60, 100, 6), B) + S(cd(0, -26, 16), "#9AA1B0") + S(cd(0, 16, 12), "#9AA1B0") + ln("M40 -40q14 14 0 28M52 -52q24 26 0 52", 4) + note(80, -70, 18, pick(P, RED)) + fig(-76, GROUND, .7, "stand", pick(G, BLUE), "sad")
@sc("lonely")
def _(): return f'<rect x="-110" y="-100" width="220" height="170" fill="#E4E6F0"/>' + bench(0, GROUND, 1) + PP(0, 0, .55, "sad", pick(LAV, BLUE)) + crescent(60, -50, .6)
@sc("almost")
def _(): return fig(0, GROUND, 1.05, "hold", pick(P, O), "smile") + hat(0, -54, .6, pick(RED, B)) + S(rd(50, -50, 40, 10, 4), "#E4E6F0") + S(rd(50, -50, 34, 10, 4), pick(G, BLUE))
@sc("only")
def _(): return fig(-40, GROUND, .95, "stand", pick(BLUE, G), "smile") + fig(30, GROUND, .8, "stand", pick(G, Y), "smile") + num(80, -60, "1", 22)
@sc("really")
def _(): return f'<rect x="-110" y="-100" width="220" height="170" fill="#2E3557"/>' + S(rd(-70, -80, 140, 70, 4), C) + S("M-10 -60L20 -45L-10 -30Z", pick(RED, O)) + PP(0, 30, .6, "open", pick(O, P)) + heart(60, 10, .7) + heart(-60, 10, .5)
@sc("too")
def _(): return fig(-30, GROUND, 1, "hold", pick(G, BLUE), "open") + cup(20, -10, 1, "#8B5A3C") + ln("M10 -46q-6 -10 0 -20M24 -46q-6 -10 0 -20", 3, RED) + txt(60, -60, "!!", 28)
@sc("enough")
def _(): return put("time", -30, -10, .6) + fig(60, GROUND, .9, "wave", pick(O, P), "smile", flip=True) + ln("M-70 -80l10 10l20 -24", 5, pick(G, RED))
@sc("outside")
def _(): return put("house", -60, -10, .45) + tree(80, GROUND - 40, .8) + fig(-6, GROUND, .6, "run", pick(Y, O), "open", kid=True) + fig(36, GROUND, .6, "up", pick(P, RED), "open", pick(O, B), kid=True) + sun_(60, -70, 12)
@sc("inside")
def _(): return S(rd(-90, -60, 180, 130, 4), "#FBE7CE") + put("window", 40, -24, .35) + "".join(drop(x, y, 5, pick(BLUE, LAV)) for x, y in [(30, -36), (50, -20)]) + sofa(-30, 46, .5) + PP(-30, 16, .45, "smile")
@sc("everywhere")
def _(): return fig(0, GROUND, .9, "up", pick(O, P), "sad") + sofa(-60, 46, .4) + put("bag", 70, 30, .25) + txt(-60, -60, "?", 24) + txt(50, -70, "?", 24) + txt(80, 0, "?", 20)
@sc("someday")
def _(): return fig(-40, GROUND, .95, "stand", pick(G, BLUE), "smile") + bubble(30, -50, "Italia", 16) + plane(50, -86, .5) + heart(-40, -84, .5)
@sc("finally")
def _(): return S("M30 -90V-50L60 -80Z", RED) + ln("M30 -90V60", 3) + fig(-30, GROUND, .9, "up", pick(O, P), "tired") + fig(0, GROUND, .8, "up", pick(G, BLUE), "tired", pick(O, B)) + sparkle(70, -30, 12, Y)


# ---------- 追加の100語(5回目)の例文の絵 ----------
def wall_clock(x, y, s=1, h=-90, m=60):
    import math
    o = S(cd(x, y, 26 * s), C) + dot(x, y, 2.5 * s)
    for a, L in ((h, 12), (m, 18)):
        r = math.radians(a - 90)
        o += ln(f"M{f(x)} {f(y)}L{f(x + math.cos(r) * L * s)} {f(y + math.sin(r) * L * s)}", 3 * s)
    return o


def banana(x, y, s=1, rot=0):
    return f'<g transform="translate({f(x)} {f(y)}) rotate({rot}) scale({s})">' + S("M-20 -6Q0 18 22 -8Q22 -2 18 2Q0 20 -20 2Z", Y) + ln("M22 -8l4 -4", 3) + "</g>"


def animal_head(x, y, s, col, ears="round"):
    o = ""
    if ears == "round":
        o += S(cd(x - 16 * s, y - 16 * s, 8 * s), col) + S(cd(x + 16 * s, y - 16 * s, 8 * s), col)
    o += S(cd(x, y, 22 * s), col) + dot(x - 8 * s, y - 3 * s, 2.5 * s) + dot(x + 8 * s, y - 3 * s, 2.5 * s)
    return o


def bear_(x, y, s=1):
    return S(ed(x, y - 30 * s, 34 * s, 30 * s), "#8B5A3C") + animal_head(x, y - 70 * s, s * 1.1, "#8B5A3C") + S(ed(x, y - 62 * s, 9 * s, 6 * s), "#D9B38C") + dot(x, y - 64 * s, 2.5 * s)


def monkey_(x, y, s=1):
    o = ln(f"M{f(x+20*s)} {f(y-10*s)}q30 -10 20 -40", 5 * s, "#8B5A3C")
    o += S(ed(x, y - 24 * s, 22 * s, 26 * s), "#A86B42")
    o += S(cd(x - 24 * s, y - 62 * s, 9 * s), "#E9C29A") + S(cd(x + 24 * s, y - 62 * s, 9 * s), "#E9C29A")
    o += S(cd(x, y - 62 * s, 22 * s), "#A86B42") + S(ed(x, y - 58 * s, 15 * s, 13 * s), "#E9C29A")
    return o + dot(x - 6 * s, y - 62 * s, 2.5 * s) + dot(x + 6 * s, y - 62 * s, 2.5 * s) + ln(f"M{f(x-5*s)} {f(y-52*s)}q5 4 10 0", 2)


def elephant_(x, y, s=1):
    g = "#B8C0CC"
    o = "".join(S(rd(x + dx * s, y - 30 * s, 14 * s, 30 * s, 3), g) for dx in (-36, -14, 10, 30))
    o += S(ed(x, y - 44 * s, 48 * s, 30 * s), g)
    o += S(ed(x - 40 * s, y - 66 * s, 26 * s, 30 * s), "#A3ACBA")
    o += S(cd(x - 58 * s, y - 64 * s, 22 * s), g) + dot(x - 64 * s, y - 70 * s, 2.5 * s)
    o += ln(f"M{f(x-76*s)} {f(y-56*s)}q-10 20 0 40", 9 * s, g)
    return o


def lion_(x, y, s=1):
    o = S(ed(x + 20 * s, y - 20 * s, 44 * s, 18 * s), "#E8B04B")
    o += S(blob(x - 26 * s, y - 34 * s, 34 * s, random.Random(3), .12), "#B5652B")
    o += S(cd(x - 26 * s, y - 34 * s, 22 * s), "#E8B04B")
    o += ln(f"M{f(x-36*s)} {f(y-36*s)}q4 3 8 0M{f(x-22*s)} {f(y-36*s)}q4 3 8 0", 2.5) + dot(x - 26 * s, y - 26 * s, 3 * s)
    return o + ln(f"M{f(x+62*s)} {f(y-24*s)}q14 -4 10 -18", 3)


def duck_(x, y, s=1):
    return S(ed(x, y, 22 * s, 13 * s), pick("#8B5A3C", C)) + S(cd(x - 18 * s, y - 16 * s, 10 * s), G) + S(f"M{f(x-27*s)} {f(y-16*s)}l-10 3l10 3Z", O) + dot(x - 20 * s, y - 18 * s, 1.8 * s)


def frog_(x, y, s=1):
    return S(ed(x, y, 24 * s, 16 * s), "#6FBF73") + S(cd(x - 12 * s, y - 16 * s, 8 * s), "#6FBF73") + S(cd(x + 12 * s, y - 16 * s, 8 * s), "#6FBF73") + dot(x - 12 * s, y - 16 * s, 3 * s) + dot(x + 12 * s, y - 16 * s, 3 * s) + ln(f"M{f(x-8*s)} {f(y-2*s)}q8 6 16 0", 2)


def giraffe_(x, y, s=1):
    c = "#F0C35A"
    o = "".join(S(rd(x + dx * s, y - 34 * s, 8 * s, 34 * s, 2), c) for dx in (-26, -12, 8, 20))
    o += S(ed(x, y - 44 * s, 32 * s, 16 * s), c)
    o += S(f"M{f(x-26*s)} {f(y-50*s)}L{f(x-40*s)} {f(y-130*s)}L{f(x-26*s)} {f(y-132*s)}L{f(x-12*s)} {f(y-52*s)}Z", c)
    o += S(ed(x - 40 * s, y - 136 * s, 16 * s, 9 * s), c) + dot(x - 44 * s, y - 140 * s, 2 * s)
    o += "".join(S(cd(x + a * s, y + b * s, 4 * s), "#B5794A") for a, b in [(-10, -46), (10, -40), (-30, -80), (-34, -110), (14, -52)])
    return o


def knife(x, y, s=1, rot=0):
    return f'<g transform="translate({f(x)} {f(y)}) rotate({rot}) scale({s})">' + S(rd(-30, -4, 22, 8, 3), "#8B5A3C") + S("M-8 -5H30L22 5H-8Z", "#D7DCE4") + "</g>"


def candle(x, y, s=1):
    return S(rd(x - 3 * s, y - 20 * s, 6 * s, 20 * s, 1), pick(BLUE, P)) + S(f"M{f(x)} {f(y-32*s)}q6 6 0 10q-6 -4 0 -10Z", O)


def lamp_(x, y, s=1, on=True):
    o = ""
    if on:
        o += f'<path d="M{f(x-40*s)} {f(y-30*s)}L{f(x-6*s)} {f(y-56*s)}H{f(x+6*s)}L{f(x+40*s)} {f(y-30*s)}Z" fill="#FFF3B0" opacity=".8"/>'
    o += S(rd(x - 16 * s, y - 4 * s, 32 * s, 6 * s, 2), B) + ln(f"M{f(x)} {f(y-4*s)}V{f(y-50*s)}", 3)
    return o + S(f"M{f(x-18*s)} {f(y-46*s)}L{f(x-10*s)} {f(y-70*s)}H{f(x+10*s)}L{f(x+18*s)} {f(y-46*s)}Z", Y)


def mirror_(x, y, s=1):
    return S(ed(x, y, 26 * s, 36 * s), "#B5794A") + S(ed(x, y, 20 * s, 30 * s), "#DDEFFF") + ln(f"M{f(x-8*s)} {f(y-14*s)}l10 -8", 2.5, C)


def pond(x, y, rx=70, ry=16):
    return S(ed(x, y, rx, ry), "#9CC8F0")


@sc("finger")
def _(): return fig(-50, GROUND, 1, "stand", pick(BLUE, G), "sad") + S(ed(40, -10, 26, 30), "#FFE3C8") + "".join(S(rd(x, -60, 11, 34, 5), "#FFE3C8") for x in (18, 31, 44)) + S(rd(57, -40, 11, 26, 5), "#FFE3C8") + S(rd(16, -52, 15, 9, 3), "#F4A6BD") + drop(24, -70, 5, RED)
@sc("knee")
def _(): return fig(-10, GROUND, 1.1, "walk", pick(G, BLUE), "sad") + S(cd(4, GROUND - 26, 8), "none") + ln("M20 36l14 -4M20 46l16 2", 3, RED) + sweat(-34, -60)
@sc("neck")
def _(): return giraffe_(20, GROUND, .95) + giraffe_(90, GROUND, .6) + tree(-80, GROUND - 40, 1)
@sc("voice")
def _(): return fig(-40, GROUND, 1.05, "up", pick(P, RED), "open", pick(O, B)) + note(10, -60, 20, pick(BLUE, P)) + note(40, -40, 16, pick(RED, P)) + note(70, -70, 18, pick(G, P)) + heart(70, -20, .5)
@sc("dream")
def _(): return bed_(0, GROUND, 1.1) + PP(-36, 22, .45, "sleepy") + S(cd(20, -30, 4), C) + S(cd(34, -46, 6), C) + S(ed(60, -70, 40, 24), C) + put("cat", 50, -72, .16) + num(80, -70, "?", 16)
@sc("plan")
def _(): return calendar(ln("M-30 -14l6 6l10 -12", 4, pick(G, RED)) + ln("M10 -14l6 6l10 -12", 4, pick(G, RED))) + ball(-80, 40, 12) + fig(80, GROUND, .6, "point", pick(O, P), "open", flip=True)
@sc("trip")
def _(): return ln("M20 -60H100M28 -44H92", 9, RED) + S(rd(34, -44, 10, 114, 1), RED) + S(rd(76, -44, 10, 114, 1), RED) + fig(-20, GROUND, .9, "walk", pick(BLUE, G), "smile") + S(rd(-4, 20, 18, 24, 3), pick(O, Y)) + fig(-70, GROUND, .8, "walk", pick(P, O), "smile", pick(O, B)) + camera(-50, -20, .5)
@sc("weekend")
def _(): return calendar(S(cd(30, 0, 16), "none").replace(f'stroke="{B}"', f'stroke="{RED}"') + S(cd(50, 0, 16), "none").replace(f'stroke="{B}"', f'stroke="{RED}"')) + fig(-80, GROUND, .55, "up", pick(Y, O), "open") + ball(-50, 40, 8, Y)
@sc("season")
def _(): return "".join(S(rd(x, -70, 50, 60, 6), bg) + s_ for x, bg, s_ in [(-110, "#FCE4EC", S(cd(-85, -40, 10), "#F4A6BD")), (-55, "#FFF3B0", sun_(-30, -40, 12)), (0, "#FFE0C2", S("M25 -50q10 -8 14 6q-10 8 -14 -6Z", O)), (55, "#E4EEFA", snowflake(80, -40, 9))]) + fig(0, GROUND, .55, "point", pick(G, BLUE), "open") + bubble(40, 20, "?", 18)
@sc("minute")
def _(): return wall_clock(-40, -30, 1.4, 0, 30) + fig(50, GROUND, .9, "stand", pick(O, P), "smile", flip=True) + bubble(60, -86, "5", 18)
@sc("future")
def _(): return fig(-50, GROUND, .8, "stand", pick(Y, O), "open", kid=True) + S(ed(30, -40, 50, 32), C) + fig(30, 0, .55, "stand", C, "smile") + S("M30 -60m-6 4h12M30 -60v8", "none") + ln("M24 -26a6 6 0 1 0 12 0", 2.5) + S(cd(-28, -60, 4), C) + S(cd(-14, -72, 6), C)
@sc("map")
def _(): return S("M-60 -50L-20 -60L20 -50L60 -60V20L20 30L-20 20L-60 30Z", "#F4E9C8") + ln("M-50 0Q-20 -30 10 -10T50 -30", 3, "#9AA1B0") + S(cd(50, -30, 6), RED) + fig(-80, GROUND, .55, "point", pick(G, BLUE), "open") + fig(80, GROUND, .55, "stand", pick(O, P), "open", pick(O, B), flip=True)
@sc("newspaper")
def _(): return sofa(0, 40, .8) + fig(0, 40, .8, "sit", pick(BLUE, G), "smile", "#9AA1B0") + S(rd(-34, -36, 68, 46, 2), "#EFEFEF") + ln("M-26 -26h22M-26 -16h52M-26 -6h52M-26 4h40", 2.5, "#9AA1B0") + S(rd(6, -30, 20, 12, 1), "#C9CED8") + cup(80, 30, .6)
@sc("magazine")
def _(): return S(rd(-30, -60, 70, 96, 4), pick(P, RED)) + S(rd(-20, -44, 50, 56, 3), C) + fig(5, 10, .45, "stand", pick(Y, O), "smile", pick(O, B)) + coin(70, 40, 10, Y) + fig(-80, GROUND, .6, "hold", pick(G, BLUE), "open")
@sc("camera")
def _(): return camera(0, -10, 2.4) + fig(-80, GROUND, .6, "point", pick(O, P), "open") + "".join(ln(f"M{x} 40l6 -6", 2, "#9AA1B0") for x in (50, 60))
@sc("clock")
def _(): return S(rd(-110, -100, 220, 170, 0), "#EADFCB") + wall_clock(-30, -40, 1.5, 60, 90) + fig(60, GROUND, .8, "point", pick(O, P), "open", flip=True) + bubble(70, -84, "?", 18) + phone(20, 30, .6)
@sc("calendar")
def _(): return calendar(S(cd(10, 0, 14), "none").replace(f'stroke="{B}"', f'stroke="{RED}"')) + fig(-80, GROUND, .6, "hold", pick(G, BLUE), "smile") + ln("M-60 20L-40 -10", 4, pick(BLUE, P))
@sc("toy")
def _(): return S(rd(-110, 50, 220, 20, 0), "#F4E9C8") + fig(-40, GROUND, .9, "sit", pick(Y, O), "open", kid=True) + S(rd(10, 20, 44, 26, 4), pick(RED, BLUE)) + S(cd(20, 48, 8), B) + S(cd(46, 48, 8), B) + S(rd(18, 6, 22, 14, 3), pick(Y, G)) + S(rd(70, 30, 22, 22, 2), pick(G, P)) + S(rd(76, 10, 14, 20, 2), pick(Y, BLUE))
@sc("sofa")
def _(): return sofa(0, 40, 1.1) + put("cat", 0, 8, .4) + zz(50, -40, 18)
@sc("mirror")
def _(): return mirror_(30, -20, 1.6) + PP(30, -24, .4, "smile", pick(P, O), pick(O, B)) + fig(-50, GROUND, 1, "stand", pick(P, O), "smile", pick(O, B))
@sc("student")
def _(): return building(40, GROUND, 120, 100, "#E8D7B5", "") + S(rd(30, -20, 20, 14, 2), pick(BLUE, G)) + fig(-50, GROUND, 1, "hold", pick(BLUE, G), "smile") + put("book", -26, -6, .2)
@sc("soap")
def _(): return S(rd(-60, 20, 120, 18, 4), "#C9CED8") + ln("M40 20V-50H10", 6, "#9AA1B0") + drop(10, -36, 5, "#9CC8F0") + fig(-60, GROUND, .9, "give", pick(O, P), "smile") + S(ed(0, -14, 18, 10), "#FFE3C8") + "".join(S(cd(x, y, r), "#E4F2FF") for x, y, r in [(-20, -30, 7), (-8, -44, 5), (16, -32, 6), (20, -16, 4), (4, -58, 4)]) + S(rd(60, 8, 30, 14, 6), pick(P, Y))
@sc("neighbor")
def _(): return put("house", -60, -10, .32) + put("house", 60, -10, .32) + fig(-24, GROUND, .75, "give", pick(O, P), "smile", pick(O, B)) + fig(24, GROUND, .75, "hold", pick(G, BLUE), "smile", flip=True) + S(rd(-6, 6, 16, 12, 3), pick(RED, Y))
@sc("lamp")
def _(): return f'<rect x="-110" y="-100" width="220" height="170" fill="#3A4256"/>' + put("table", 30, GROUND - 52, .5) + lamp_(30, GROUND - 52, 1) + crescent(-70, -60, .6) + fig(-40, GROUND, .8, "point", pick(O, P), "smile")
@sc("sugar")
def _(): return cup(10, 30, 2, "#8B5A3C", True) + "".join(S(rd(x, y, 12, 12, 2), C) for x, y in [(-40, -60), (-24, -40), (-44, -30)]) + fig(80, GROUND, .6, "point", pick(G, BLUE), "open", flip=True) + bubble(80, -60, "?", 16)
@sc("salt")
def _(): return put("table", 0, GROUND - 52, .9) + S(rd(-6, -10, 14, 26, 4), C) + "".join(dot(x, -16, 1.6) for x in (-2, 2, 6)) + fig(-70, GROUND, .8, "point", pick(G, BLUE), "open") + fig(70, GROUND, .8, "give", pick(O, P), "smile", pick(O, B), flip=True) + plate(-30, -6, .5)
@sc("soup")
def _(): return bowl(0, 20, 1.8, pick(O, Y)) + ln("M-20 -20q-8 -12 0 -24M0 -24q-8 -12 0 -24M20 -20q-8 -12 0 -24", 3, "#C9CED8") + fig(-80, GROUND, .6, "stand", pick(BLUE, G), "sad") + sweat(-96, -40)
@sc("sandwich")
def _(): return S("M-60 20L60 20L0 -40Z", "#F4D9A0") + S("M-50 14L50 14L0 -30Z", "none") + ln("M-54 18L54 18", 6, G) + ln("M-48 10L48 10", 5, RED) + ln("M-44 4L44 4", 5, Y) + S("M-40 0L40 0L0 -36Z", "#F4D9A0") + fig(80, GROUND, .6, "point", pick(O, P), "open", flip=True)
@sc("ice cream")
def _(): return "".join(S(f"M{x-12} -10L{x} 30L{x+12} -10Z", "#E0B36A") + S(cd(x, -20, 14), c) + S(cd(x, -40, 12), c2) for x, c, c2 in [(-30, "#F8C8D8", C), (30, "#C8E6C9", "#8B5A3C")]) + sun_(80, -70, 14) + sparkle(0, -70, 10, Y)
@sc("juice")
def _(): return S("M-20 -40H20L14 40H-14Z", "#FFB74D") + S("M-20 -40H20L18 -30H-18Z", "#FFE0B2") + ln("M8 -60L0 -10", 3, pick(RED, P)) + S(cd(50, 20, 22), O) + S(cd(50, 20, 14), "#FFCC80") + fig(-80, GROUND, .6, "point", pick(G, BLUE), "open")
@sc("banana")
def _(): return monkey_(-40, GROUND, 1.1) + banana(40, 20, 1.5, -20) + banana(60, 36, 1.5, -10) + heart(-40, -86, .5)
@sc("potato")
def _(): return "".join(S(blob(x, y, 16, random.Random(int(x) + 30), .12), "#C9A66B") for x, y in [(-50, 30), (-20, 40), (-40, 50)]) + S(blob(30, 30, 16, random.Random(44), .1), "#F3E2B3") + knife(60, 10, 1, -30) + ln("M10 50q10 10 20 0", 3, "#C9A66B") + fig(-80, GROUND, .5, "stand", pick(G, BLUE), "smile")
@sc("cheese")
def _(): return S("M-50 30L50 30L50 -10L-30 -40Z", "#FFD54F") + S("M-50 30L-30 -40", "none") + "".join(S(cd(x, y, r), "#FFB300") for x, y, r in [(0, 0, 8), (30, 14, 6), (-20, 16, 5), (26, -16, 5)]) + heart(70, -60, .6) + fig(-86, GROUND, .55, "up", pick(O, P), "open")
@sc("bear")
def _(): return tree(-80, GROUND - 40, 1.1) + tree(80, GROUND - 40, 1) + tree(-30, GROUND - 40, .7) + bear_(20, GROUND, 1)
@sc("monkey")
def _(): return monkey_(0, GROUND, 1.4) + banana(30, -10, 1.3, -40) + tree(-80, GROUND - 40, .9)
@sc("elephant")
def _(): return elephant_(20, GROUND, 1.2) + sun_(80, -70, 14)
@sc("lion")
def _(): return S(f"M-110 {GROUND-10}H110V{GROUND}H-110Z", "#E8D7B5") + lion_(0, GROUND, 1.2) + zz(40, -50, 20) + palm(90, GROUND - 40, .7)
@sc("duck")
def _(): return pond(0, 30, 100, 26) + duck_(-40, 26, 1.2) + duck_(30, 34, 1) + duck_(60, 20, .8) + tree(-90, GROUND - 60, .7)
@sc("frog")
def _(): return pond(20, 40, 80, 20) + frog_(-40, -20, 1.1) + arrow(-30, -40, 10, 20, pick(BLUE, G), 3) + ln("M0 40q10 -10 20 0q10 -10 20 0", 2.5, "#5E9ED6") + S(ed(70, 36, 14, 6), "#6FBF73")
@sc("police officer")
def _(): return fig(40, GROUND, 1.05, "point", "#2F4A86", "smile", flip=True) + S(rd(27, -44, 26, 9, 2), "#2F4A86") + S(ed(40, -36, 18, 4), "#2F4A86") + S(cd(46, 18, 4), Y) + fig(-50, GROUND, .9, "stand", pick(O, P), "open") + bubble(-40, -86, "?", 20)
@sc("pick")
def _(): return fig(-20, GROUND, 1, "give", pick(G, BLUE), "smile", pick(O, B)) + S(rd(20, GROUND - 24, 12, 16, 2), "#C9CED8") + S(rd(50, GROUND - 14, 14, 10, 2), "#D7C49E") + S(rd(70, GROUND - 40, 30, 40, 4), pick(BLUE, G)) + arrow(30, 20, 30, -4, pick(O, RED), 3)
@sc("drop")
def _(): return fig(-30, GROUND, 1, "up", pick(O, P), "open") + phone(30, 20, .9) + lines_fast(30, -20, 3, 12, 10) + txt(60, -40, "!", 26)
@sc("hide")
def _(): return bed_(0, GROUND, 1.2) + S(rd(-60, GROUND - 22, 120, 22, 0), "#3A4256") + S(ed(4, GROUND - 11, 5, 4), Y) + S(ed(20, GROUND - 11, 5, 4), Y) + dot(4, GROUND - 11, 1.8) + dot(20, GROUND - 11, 1.8) + fig(-90, GROUND, .55, "point", pick(G, BLUE), "open")
@sc("share")
def _(): return cake(0, 30, .9) + ln("M0 -10V40", 3) + fig(-70, GROUND, .8, "point", pick(P, O), "smile", pick(O, B)) + fig(70, GROUND, .8, "point", pick(G, BLUE), "smile", flip=True) + heart(0, -70, .5)
@sc("paint")
def _(): return S(rd(-110, -100, 140, 170, 0), "#F2F2F2") + S(rd(30, -100, 80, 170, 0), "#E9C79A") + fig(-10, GROUND, 1, "up", pick(BLUE, G), "smile") + S(rd(10, -76, 30, 12, 3), "#F2F2F2") + ln("M24 -64v20", 4, "#8B5A3C") + S(rd(60, 40, 26, 30, 3), "#C9CED8")
@sc("pour")
def _(): return carton(-30, -10, 1.2) + ln("M-14 -20q20 0 26 40", 5, C) + S("M10 20H40L36 66H14Z", "#E4F2FF") + S("M12 40H38L36 66H14Z", C) + fig(-80, GROUND, .6, "stand", pick(O, P), "smile")
@sc("bake")
def _(): return S(rd(-20, -30, 100, 90, 6), "#C9CED8") + S(rd(-10, -10, 80, 54, 4), "#3A4256") + S(rd(-4, -4, 68, 42, 3), "#FFB74D") + loaf(30, 26, .8) + fig(-70, GROUND, .9, "hold", pick(P, O), "smile", pick(O, B)) + put("sun", -80, -80, .0001) if False else S(rd(-20, -30, 100, 90, 6), "#C9CED8") + S(rd(-10, -10, 80, 54, 4), "#3A4256") + S(rd(-4, -4, 68, 42, 3), "#FFB74D") + loaf(30, 26, .8) + fig(-70, GROUND, .9, "hold", pick(P, O), "smile", pick(O, B))
@sc("plant")
def _(): return S(f"M-110 {GROUND-14}H110V{GROUND}H-110Z", "#B5794A") + fig(-40, GROUND, .9, "give", pick(G, BLUE), "smile") + "".join(ln(f"M{x} {GROUND-14}v-18", 3, G) + S(cd(x, GROUND - 38, 7), c) for x, c in [(20, RED), (50, Y), (80, P)])
@sc("feed")
def _(): return fig(-40, GROUND, .95, "give", pick(O, P), "smile") + "".join(dot(x, 50, 2.5, "#C9A66B") for x in (10, 20, 30, 40)) + bird(30, 40, .8, pick(BLUE, Y)) + bird(60, 46, .8, pick(G, Y)) + f'<circle cx="70" cy="-60" r="22" fill="{C}" stroke="{RED}" stroke-width="6"/>' + ln("M55 -75L85 -45", 6, RED) + bird(70, -60, .4, "#9AA1B0")
@sc("cross")
def _(): return S(rd(-110, 0, 220, 60, 0), "#9AA1B0") + "".join(S(rd(-50 + i * 24, 4, 14, 52, 0), C) for i in range(5)) + fig(-10, 50, .7, "walk", pick(Y, O), "smile") + S(rd(80, -70, 20, 40, 3), B) + S(cd(90, -60, 6), "#5BC07A")
@sc("follow")
def _(): return fig(-50, GROUND, .8, "walk", pick(G, BLUE), "open") + fig(30, GROUND, .9, "wave", B, "smile") + S(rd(40, -60, 30, 20, 2), pick(Y, O)) + ln("M40 -60V-20", 3) + arrow(60, 40, 100, 40, pick(O, RED), 4)
@sc("save")
def _(): return pig(0, GROUND, 1.1) + coin(-10, -50, 10, Y) + arrow(-10, -36, -10, -16, pick(O, RED), 3) + plane(70, -60, .5)
@sc("spend")
def _(): return fig(-30, GROUND, 1, "stand", pick(BLUE, G), "sad") + S(rd(10, -20, 40, 26, 6), "#8B5A3C") + S(rd(14, -16, 32, 18, 4), "#3A4256") + "".join(put("bag", x, 40, .22) for x in (60, 90)) + txt(30, -50, "0", 20, RED)
@sc("order")
def _(): return put("table", -30, GROUND - 52, .8) + fig(-60, GROUND, .8, "sit", pick(O, P), "smile") + fig(60, GROUND, .95, "stand", C, "smile", flip=True) + S(rd(30, -30, 24, 30, 2), "#F4E9C8") + ln("M52 -20l10 -6", 3) + bubble(-30, -80, "?", 18)
@sc("wrap")
def _(): return S(rd(-30, 0, 60, 40, 3), pick(P, RED)) + ln("M0 0V40M-30 20H30", 4, Y) + S("M0 0l-10 -10l10 4l10 -4Z", Y) + fig(-80, GROUND, .8, "point", pick(G, BLUE), "smile") + fig(70, GROUND, .8, "give", pick(O, Y), "smile", flip=True)
@sc("tie")
def _(): return S("M-60 30Q-60 0 -20 0H40Q60 0 60 30Z", pick(RED, BLUE)) + S(rd(-60, 30, 120, 10, 3), C) + ln("M-10 0Q-30 -30 -4 -20M10 0Q30 -30 4 -20", 3) + ln("M-4 -6l-16 30M4 -6l16 30", 3) + fig(-90, GROUND, .5, "point", pick(G, BLUE), "open")
@sc("fold")
def _(): return "".join(S(rd(-40, y, 80, 14, 4), c) for y, c in [(40, "#9CC8F0"), (26, "#F4A6BD"), (12, "#C8E6C9")]) + S(rd(10, -40, 80, 40, 4), "#FFF3B0") + arrow(80, -40, 60, -10, pick(O, RED), 3) + fig(-80, GROUND, .7, "give", pick(O, P), "smile")
@sc("knock")
def _(): return S(rd(10, -70, 70, 140, 4), "#B5794A") + dot(66, 0, 4) + fig(-40, GROUND, 1, "point", pick(G, BLUE), "smile") + ln("M-4 -40l-8 -8M-2 -26l-12 0M-4 -12l-8 8", 2.5) + ln("M90 -40q8 10 0 20M98 -46q12 16 0 32", 2.5)
@sc("ring")
def _(): return put("table", 0, GROUND - 52, .9) + phone(0, -24, 1.1, True) + ln("M-40 -50l-12 -8M-44 -30h-14M40 -50l12 -8M44 -30h14", 3) + fig(-90, GROUND, .55, "stand", pick(O, P), "open")
@sc("shine")
def _(): return f'<rect x="-110" y="-100" width="220" height="170" fill="#DDEFFF"/>' + sun_(0, -40, 40) + "".join(ln(f"M{x} {y}l{dx} {dy}", 4, O) for x, y, dx, dy in [(-60, -40, -20, 0), (60, -40, 20, 0), (0, -100, 0, 0), (-44, -84, -12, -12), (44, -84, 12, -12), (-44, 4, -12, 12), (44, 4, 12, 12)]) + S(f"M-110 {GROUND-10}H110V{GROUND}H-110Z", "#7BC67E")
@sc("blow")
def _(): return cake(30, GROUND, 1) + candle(10, -24, 1) + candle(30, -28, 1) + candle(50, -24, 1) + fig(-60, GROUND, .9, "stand", pick(Y, O), "open", kid=True) + ln("M-34 -54q10 4 20 0M-34 -44q10 4 20 0", 2.5, "#9CC8F0")
@sc("melt")
def _(): return sun_(60, -60, 24) + S(f"M-110 {GROUND-10}H110V{GROUND}H-110Z", "#7BC67E") + S(ed(-30, GROUND - 14, 50, 10), "#E4F2FF") + S("M-50 40Q-50 10 -30 10Q-10 10 -10 40Z", C) + drop(-60, 40, 5, "#9CC8F0") + drop(0, 44, 5, "#9CC8F0") + ln("M-36 20l3 3M-24 20l3 3", 2)
@sc("float")
def _(): return S(rd(-110, -10, 220, 80, 0), "#9CC8F0") + ln("M-110 -10q20 -8 40 0t40 0t40 0t40 0t40 0t40 0", 3, "#5E9ED6") + "".join(S(f"M{x} {y}q14 -10 20 8q-14 8 -20 -8Z", c) for x, y, c in [(-70, 0, O), (-10, 10, RED), (40, -2, Y), (70, 20, O)])
@sc("shake")
def _(): return S(rd(-14, -60, 28, 90, 10), "#FFCC80") + S(rd(-6, -76, 12, 18, 3), pick(BLUE, LAV)) + ln("M-30 -50q-10 20 0 40M-42 -56q-14 26 0 52M30 -50q10 20 0 40M42 -56q14 26 0 52", 3) + fig(-80, GROUND, .6, "up", pick(G, BLUE), "open")
@sc("point")
def _(): return fig(-50, GROUND, 1, "point", pick(O, P), "flat") + fig(50, GROUND, 1, "stand", pick(G, BLUE), "sad", flip=True) + ln("M-10 -96l20 20M10 -96l-20 20", 6, RED)
@sc("wave")
def _(): return "".join(fig(x, GROUND, .6, "wave", c, "open", h, kid=True) for x, c, h in [(-70, pick(Y, O), B), (-30, pick(P, RED), pick(O, B)), (10, pick(G, BLUE), B)]) + bus(80, 30, .5)
@sc("whisper")
def _(): return fig(-26, GROUND, 1, "point", pick(P, O), "smile", pick(O, B)) + fig(26, GROUND, 1, "stand", pick(G, BLUE), "open", flip=True) + ln("M-6 -60q6 -4 10 0M-4 -52q6 -4 10 0", 2, "#9AA1B0") + S(cd(-60, -86, 4), C) + S(cd(60, -86, 4), C)
@sc("stay")
def _(): return building(10, GROUND, 110, 120, "#F4E9C8", "") + "".join(S(rd(x, y, 16, 16, 2), "#9CC8F0") for x in (-30, -2, 26) for y in (-30, 0)) + S(rd(0, 30, 20, 40, 2), "#B5794A") + fig(-80, GROUND, .7, "hold", pick(O, P), "smile") + S(rd(-66, 30, 16, 26, 3), pick(BLUE, G)) + crescent(80, -80, .4)
@sc("hurry")
def _(): return bus(60, 40, .8) + fig(-40, GROUND, 1, "run", pick(RED, O), "open") + lines_fast(-80, -20, 3, 26, 12) + sweat(-20, -70)
@sc("relax")
def _(): return S("M-80 10H80V40Q80 60 60 60H-60Q-80 60 -80 40Z", C) + S(rd(-80, 10, 160, 14, 2), "#9CC8F0") + PP(-20, -10, .55, "sleepy") + "".join(ln(f"M{x} -40q-6 -10 0 -20", 3, "#C9CED8") for x in (20, 40, 60)) + S(cd(60, 8, 8), Y)
@sc("thirsty")
def _(): return sun_(70, -60, 24) + fig(-30, GROUND, 1, "stand", pick(O, Y), "open") + sweat(-56, -60) + sweat(-4, -70) + S("M20 -20H40L36 20H24Z", "#E4F2FF") + bubble(-40, -86, "…", 18)
@sc("shy")
def _(): return fig(40, GROUND, 1.05, "stand", pick(G, BLUE), "smile", flip=True) + fig(-20, GROUND, .6, "stand", pick(Y, O), "flat", kid=True) + S(ed(-28, -16, 5, 3), "#F4A6BD") + S(ed(-12, -16, 5, 3), "#F4A6BD")
@sc("brave")
def _(): return building(60, GROUND, 80, 120, "#E8D7B5", "") + S("M40 -40Q50 -70 60 -40Q70 -60 76 -36Z", O) + fig(-40, GROUND, 1.05, "up", "#C62828", "flat") + S(ed(-40, -34, 20, 6), Y) + S("M-54 -36Q-40 -56 -26 -36Z", Y) + ln("M-20 -40L30 -60", 6, "#9AA1B0") + drop(40, -50, 5, "#9CC8F0")
@sc("proud")
def _(): return fig(-50, GROUND, 1, "stand", pick(P, O), "smile", pick(O, B)) + fig(30, GROUND, .7, "up", pick(Y, O), "open", kid=True) + S("M20 -50H44V-36Q44 -24 32 -24Q20 -24 20 -36Z", Y) + heart(-50, -90, .5) + sparkle(70, -60, 10, Y)
@sc("funny")
def _(): return fig(-40, GROUND, 1, "stand", pick(O, P), "open") + fig(40, GROUND, 1, "up", pick(G, BLUE), "open", pick(O, B), flip=True) + txt(-40, -96, "♪", 0.1) + ln("M-70 -90l-6 -6M-60 -96l0 -8M60 -90l6 -6M70 -84l8 -2", 3)
@sc("smart")
def _(): return sea(-110, 110, 30) + S("M-40 0Q0 -50 50 -10Q30 0 40 20Q20 10 0 10Q-30 20 -40 0Z", "#8FB8DE") + dot(20, -16, 3) + ball(-50, -50, 12) + sparkle(70, -60, 10, Y)
@sc("lazy")
def _(): return sofa(0, 40, 1) + PP(-10, 4, .55, "sleepy") + S(rd(10, 0, 50, 14, 6), pick(BLUE, G)) + S(rd(60, 30, 30, 20, 3), "#C9CED8") + zz(50, -50, 16)
@sc("polite")
def _(): return fig(-40, GROUND, 1, "stand", B, "smile") + fig(50, GROUND, .9, "stand", pick(O, P), "smile", pick(O, B), flip=True) + heart(0, -50, .5) + sparkle(0, -80, 10, Y)
@sc("strange")
def _(): return f'<rect x="-110" y="-100" width="220" height="170" fill="#3A4256"/>' + fig(-30, GROUND, 1, "stand", pick(G, BLUE), "open") + txt(40, -40, "?!", 30, C) + ln("M60 0q10 -10 20 0t20 0", 3, C) + crescent(-80, -70, .5)
@sc("square")
def _(): return box(0, GROUND, 1.8, pick(O, "#D9A66B")) + S(rd(-80, -80, 30, 30, 0), "none") + fig(-80, GROUND, .6, "point", pick(G, BLUE), "open") + S(rd(60, -80, 30, 30, 0), pick(BLUE, P))
@sc("sharp")
def _(): return knife(0, -10, 2.4, -10) + tomato(-50, 40, .8) + S(rd(-30, 30, 30, 20, 8), RED) + sparkle(60, -40, 10, C) + sparkle(60, -40, 6, Y)
@sc("crowded")
def _(): return S(rd(-110, -90, 220, 160, 8), "#C9CED8") + "".join(S(rd(x, -70, 30, 24, 3), "#DDEFFF") for x in (-90, -40, 10, 60)) + "".join(PP(x, y, .32, "flat", c) for x, y, c in [(-80, 20, BLUE), (-50, 10, O), (-20, 22, G), (10, 12, P), (40, 20, RED), (70, 10, Y), (-66, 44, P), (-30, 46, O), (6, 44, BLUE), (46, 46, G), (80, 44, O)])
@sc("comfortable")
def _(): return put("chair", 0, 0, .7) + PP(-4, -30, .45, "smile", pick(G, BLUE)) + heart(60, -60, .5) + sparkle(-60, -60, 10, Y)
@sc("colorful")
def _(): return S(f"M-110 {GROUND-20}H110V{GROUND}H-110Z", "#7BC67E") + "".join(ln(f"M{x} {GROUND-20}v-30", 3, G) + S(cd(x, GROUND - 56, 9), c) for x, c in zip(range(-96, 110, 24), [RED, Y, P, BLUE, O, "#F4A6BD", LAV, RED, Y])) + sun_(80, -70, 12)
@sc("messy")
def _(): return S(rd(-110, 40, 220, 30, 0), "#E8D7B5") + "".join(S(rd(x, y, w_, h_, 2), c) for x, y, w_, h_, c in [(-80, 30, 30, 10, C), (-40, 40, 20, 14, pick(RED, BLUE)), (20, 34, 36, 10, Y), (60, 44, 20, 20, G)]) + put("book", -10, 20, .2) + shirt(50, 0, .7) + fig(-80, GROUND, .6, "stand", pick(O, P), "sad") + txt(0, -60, "!?", 22)
@sc("favorite")
def _(): return "".join(S(cd(x, -10, 18), c) for x, c in [(-60, RED), (-20, Y), (20, BLUE), (60, G)]) + S(cd(20, -10, 26), "none") + heart(20, -60, .6) + fig(-80, GROUND, .55, "point", pick(BLUE, G), "smile")
@sc("awake")
def _(): return f'<rect x="-110" y="-100" width="220" height="170" fill="#3A4256"/>' + bed_(0, GROUND, 1.1) + PP(-36, 22, .45, "open") + crescent(70, -70, .5) + bubble(40, -30, "?", 18) + phone(30, 30, .4)
@sc("alone")
def _(): return put("house", 20, -10, .5) + fig(-70, GROUND, .8, "stand", pick(P, O), "smile", pick(O, B)) + put("cat", -40, 50, .18)
@sc("broken")
def _(): return S(cd(0, -10, 40), "#C9CED8") + S(cd(0, -10, 32), C) + ln("M-20 -40L0 -10L10 -30L24 10", 3) + ln("M0 -10L-14 -2", 3) + S(rd(-12, 30, 24, 30, 3), "#8B5A3C") + S(rd(-12, -84, 24, 34, 3), "#8B5A3C") + fig(80, GROUND, .6, "stand", pick(BLUE, G), "sad", flip=True)
@sc("sunny")
def _(): return f'<rect x="-110" y="-100" width="220" height="170" fill="#DDEFFF"/>' + sun_(50, -50, 30) + S(f"M-110 {GROUND-10}H110V{GROUND}H-110Z", "#7BC67E") + fig(-50, GROUND, .8, "up", pick(Y, O), "open") + hat(-50, -50, .5, Y)
@sc("later")
def _(): return fig(-50, GROUND, .9, "wave", pick(G, BLUE), "smile") + fig(50, GROUND, .9, "wave", pick(O, P), "smile", pick(O, B), flip=True) + wall_clock(0, -70, .8, 120, 0) + arrow(-10, -40, 10, -40, pick(BLUE, P), 3)
@sc("once")
def _(): return S("M0 -80L-16 60H16Z", "#9AA1B0") + ln("M-12 -20H12M-14 20H14", 3) + fig(-70, GROUND, .8, "up", pick(O, P), "open") + S(cd(70, -60, 16), C) + num(70, -60, "1", 18)
@sc("twice")
def _(): return fig(-20, GROUND, 1, "hold", pick(Y, O), "smile") + ln("M10 -40L36 -60", 5, pick(BLUE, G)) + sun_(70, -70, 12) + crescent(70, -30, .4) + num(40, 30, "2", 22)
@sc("probably")
def _(): return cloud(-20, -50, 1.2, "#C9CED8") + "".join(drop(x, -10, 5, "#9CC8F0") for x in (-40, -20, 0)) + calendar("").replace("translate(", "translate(") if False else cloud(-30, -50, 1.2, "#C9CED8") + "".join(drop(x, -10, 5, "#9CC8F0") for x in (-50, -30, -10)) + fig(60, GROUND, .9, "stand", pick(G, BLUE), "flat", flip=True) + umbrella(60, -30, .5) + bubble(30, -86, "?", 16)
@sc("suddenly")
def _(): return f'<rect x="-110" y="-100" width="220" height="170" fill="#1F2433"/>' + fig(-30, GROUND, 1, "up", "#4A5266", "open") + txt(40, -60, "!", 40, Y) + ln("M-60 -90v20", 4, "#4A5266") + S(cd(-60, -66, 8), "#4A5266")
@sc("carefully")
def _(): return fig(-50, GROUND, .9, "stand", pick(P, O), "open", pick(O, B)) + "".join(ln(f"M{-20+i*10} -60q6 10 0 20", 3, "#9AA1B0") for i in range(3)) + fig(50, GROUND, .9, "point", pick(G, BLUE), "smile", flip=True) + bubble(60, -86, "!", 18)
@sc("abroad")
def _(): return plane(0, -50, 1.2) + S(cd(60, 30, 30), "#9CC8F0") + S(blob(54, 24, 14, random.Random(5), .2), "#7BC67E") + fig(-60, GROUND, .8, "hold", pick(BLUE, G), "smile") + put("book", -36, -4, .16)
@sc("upstairs")
def _(): return "".join(S(rd(-80 + i * 24, GROUND - 16 - i * 16, 24, 16 + i * 16, 0), "#D9A66B") for i in range(6)) + S(rd(50, -110, 60, 40, 0), "#9CC8F0") + bed_(80, -70, .4) + fig(-10, GROUND - 48, .6, "walk", pick(Y, O), "open", kid=True) + arrow(-60, -20, -20, -60, pick(O, RED), 3)
@sc("tonight")
def _(): return f'<rect x="-110" y="-100" width="220" height="170" fill="#2E3650"/>' + crescent(-60, -60, .6) + "".join(S(cd(x, y, 2.5), Y) for x, y in [(0, -80), (40, -60), (80, -86), (-90, -30)]) + fig(30, GROUND, .9, "stand", pick(O, P), "smile") + bubble(40, -40, "?", 18)
@sc("ago")
def _(): return calendar(S(cd(-20, 0, 14), "none").replace(f'stroke="{B}"', f'stroke="{RED}"')) + arrow(70, -60, 30, -60, pick(BLUE, P), 3) + plane(70, -20, .4) + num(70, -90, "2", 16)


# ---------- 追加の100語(6回目)の例文の絵 ----------
def fork_(x, y, s=1, rot=0):
    return f'<g transform="translate({f(x)} {f(y)}) rotate({rot}) scale({s})">' + S(rd(-3, -4, 6, 40, 3), "#C9CED8") + S("M-9 -24H9V-4H-9Z", "#C9CED8") + ln("M-3 -24v-10M3 -24v-10M-9 -24v-10M9 -24v-10", 2.5, "#9AA1B0") + "</g>"


def spoon_(x, y, s=1, rot=0):
    return f'<g transform="translate({f(x)} {f(y)}) rotate({rot}) scale({s})">' + S(rd(-3, -4, 6, 40, 3), "#C9CED8") + S(ed(0, -16, 10, 14), "#C9CED8") + "</g>"


def balloon_(x, y, s=1, col=None):
    col = col or pick(RED, P)
    return S(ed(x, y, 16 * s, 20 * s), col) + S(f"M{f(x)} {f(y+20*s)}l-4 6h8Z", col) + ln(f"M{f(x)} {f(y+26*s)}q-6 20 4 40", 1.8)


def guitar_(x, y, s=1, rot=-30):
    return f'<g transform="translate({f(x)} {f(y)}) rotate({rot}) scale({s})">' + S(rd(-4, -60, 8, 50, 2), "#8B5A3C") + S(cd(0, 4, 18), "#E0A458") + S(cd(0, -14, 13), "#E0A458") + S(cd(0, -2, 5), B) + "</g>"


def tent_(x, y, s=1, col=None):
    col = col or pick(O, G)
    return S(f"M{f(x-50*s)} {f(y)}L{f(x)} {f(y-60*s)}L{f(x+50*s)} {f(y)}Z", col) + S(f"M{f(x-12*s)} {f(y)}L{f(x)} {f(y-36*s)}L{f(x+12*s)} {f(y)}Z", "#3A4256")


def kite_(x, y, s=1):
    return S(f"M{f(x)} {f(y-24*s)}L{f(x+18*s)} {f(y)}L{f(x)} {f(y+28*s)}L{f(x-18*s)} {f(y)}Z", pick(RED, Y)) + ln(f"M{f(x)} {f(y-24*s)}V{f(y+28*s)}M{f(x-18*s)} {f(y)}H{f(x+18*s)}", 2) + ln(f"M{f(x)} {f(y+28*s)}q-6 14 4 24", 2)


def wallet_(x, y, s=1):
    return S(rd(x - 24 * s, y - 16 * s, 48 * s, 32 * s, 5), "#8B5A3C") + S(rd(x + 8 * s, y - 6 * s, 18 * s, 12 * s, 3), "#A86B42") + dot(x + 18 * s, y, 2 * s, Y)


def stamp(x, y, s=1, col=None):
    return S(rd(x - 12 * s, y - 14 * s, 24 * s, 28 * s, 1), C) + S(rd(x - 8 * s, y - 10 * s, 16 * s, 20 * s, 1), col or pick(BLUE, G))


def ship(x, y, s=1):
    return S(f"M{f(x-80*s)} {f(y-20*s)}H{f(x+80*s)}L{f(x+60*s)} {f(y+10*s)}H{f(x-60*s)}Z", "#3A4256") + S(rd(x - 50 * s, y - 50 * s, 90 * s, 30 * s, 3), C) + "".join(S(cd(x + d * s, y - 36 * s, 5 * s), "#9CC8F0") for d in (-36, -16, 4, 24)) + S(rd(x - 10 * s, y - 76 * s, 18 * s, 26 * s, 2), RED)


def bug(x, y, s=1):
    return S(ed(x, y, 6 * s, 5 * s), RED) + dot(x - 6 * s, y, 2.5 * s) + ln(f"M{f(x)} {f(y-5*s)}V{f(y+5*s)}", 1.2)


@sc("shoulder")
def _(): return fig(0, GROUND, 1.1, "stand", pick(G, BLUE), "tired") + ln("M-30 -46l-10 -8M-30 -40l-14 -2M30 -46l10 -8M30 -40l14 -2", 3, RED) + sweat(-30, -80)
@sc("stomach")
def _(): return fig(0, GROUND, 1.1, "hold", pick(O, Y), "sad") + ln("M-50 -20l-10 0M-48 -6l-12 6M50 -20l10 0M48 -6l12 6", 3, RED) + sweat(26, -80)
@sc("heart")
def _(): return fig(-30, GROUND, 1, "stand", pick(P, O), "open", pick(O, B)) + heart(40, -40, 1.1, RED) + ln("M70 -60l10 -6M72 -40h14M70 -20l10 6", 3, RED) + fig(80, GROUND, .45, "stand", pick(G, BLUE), "smile", flip=True)
@sc("hill")
def _(): return S("M-110 70Q-30 -60 60 -10Q90 10 110 30V70Z", "#7BC67E") + put("house", -20, -52, .3) + tree(70, 0, .6) + sun_(80, -70, 14)
@sc("sand")
def _(): return S(f"M-110 {GROUND-30}H110V{GROUND}H-110Z", "#F3E2B3") + S("M-10 40L10 10L30 40Z", "#E8CF94") + S(rd(-6, 0, 20, 14, 0), "#E8CF94") + fig(-60, GROUND, .6, "sit", pick(Y, O), "open", kid=True) + fig(60, GROUND, .6, "sit", pick(RED, P), "open", pick(O, B), kid=True, flip=True) + S(rd(80, 20, 20, 16, 3), pick(BLUE, G))
@sc("rainbow")
def _(): return "".join(f'<path d="M-90 40A{r} {r} 0 0 1 {-90+2*r} 40" fill="none" stroke="{c}" stroke-width="9"/>' for r, c in [(100, "#E4572E"), (91, "#F2A541"), (82, "#F3D34A"), (73, "#6FBF73"), (64, "#5E9ED6"), (55, "#9B7FD1")]) + fig(80, GROUND, .6, "point", pick(O, P), "open", flip=True)
@sc("ice")
def _(): return S("M-30 -40H30L24 50H-24Z", "#E4F2FF") + S("M-28 -10H28L24 50H-24Z", "#FFB74D") + "".join(S(rd(x, y, 14, 14, 3), "#DDEFFF") for x, y in [(-16, -6, ), (0, 6), (-8, 18)]) + "".join(S(rd(x, y, 14, 14, 3), "#DDEFFF") for x, y in [(60, -10), (74, 4)]) + fig(-80, GROUND, .6, "point", pick(G, BLUE), "open")
@sc("storm")
def _(): return f'<rect x="-110" y="-100" width="220" height="170" fill="#596173"/>' + cloud(-30, -60, 1.3, "#3A4256") + cloud(40, -50, 1.1, "#3A4256") + S("M10 -30L-6 0H6L-10 30L20 -10H6L16 -30Z", Y) + "".join(ln(f"M{x} -10l-8 20", 2.5, "#9CC8F0") for x in (-80, -50, 50, 80)) + tree(-80, GROUND - 40, .6)
@sc("world")
def _(): return S(cd(0, -10, 56), "#9CC8F0") + S(blob(-20, -30, 20, random.Random(11), .25), "#7BC67E") + S(blob(20, 10, 22, random.Random(12), .25), "#7BC67E") + plane(60, -70, .6) + fig(-80, GROUND, .6, "up", pick(O, P), "open")
@sc("museum")
def _(): return S("M-90 -40L0 -80L90 -40Z", "#E8D7B5") + S(rd(-80, -40, 160, 10, 0), "#E8D7B5") + "".join(S(rd(x, -30, 14, 90, 0), C) for x in (-70, -36, 22, 56)) + S(rd(-14, 10, 28, 50, 2), "#B5794A") + fig(-100, GROUND, .45, "point", pick(G, BLUE), "smile")
@sc("zoo")
def _(): return S(rd(-110, -20, 220, 6, 0), "#9AA1B0") + "".join(ln(f"M{x} -20V60", 3, "#9AA1B0") for x in range(-100, 110, 20)) + animal_head(-30, 10, 1.2, C) + S(ed(-44, 4, 7, 8), B) + S(ed(-16, 4, 7, 8), B) + fig(60, GROUND, .6, "point", pick(O, P), "open", flip=True)
@sc("post office")
def _(): return building(0, GROUND, 140, 110, "#F4E9C8", "") + S(rd(-60, -20, 30, 50, 6), RED) + S(rd(-54, -10, 18, 4, 1), B) + envelope(30, -10, .8) + fig(80, GROUND, .6, "stand", pick(G, BLUE), "open", flip=True) + bubble(80, -60, "?", 16)
@sc("supermarket")
def _(): return S(rd(-100, -70, 200, 130, 4), C) + "".join(S(rd(-90, y, 180, 6, 1), "#C9CED8") for y in (-40, -10, 20)) + "".join(S(rd(x, y, 14, 18, 2), c) for x, y, c in [(-80, -58, RED), (-60, -58, Y), (-30, -58, G), (20, -28, O), (50, -28, BLUE), (-50, 2, P), (60, 2, G)]) + fig(10, GROUND, .7, "hold", pick(O, P), "smile") + S(rd(26, 30, 40, 24, 3), "#9AA1B0")
@sc("village")
def _(): return S(f"M-110 {GROUND-20}H110V{GROUND}H-110Z", "#7BC67E") + put("house", -60, 10, .22) + put("house", 0, 0, .25) + put("house", 60, 14, .2) + tree(-100, GROUND - 40, .5) + tree(95, GROUND - 40, .5) + put("mountain", 0, -70, .3)
@sc("road")
def _(): return S("M-30 70L-10 -80H10L30 70Z", "#9AA1B0") + ln("M0 60V40M0 20V0M0 -20V-40M0 -60V-76", 3, C) + S("M-110 70V-80H-12L-32 70Z", "#7BC67E") + S("M110 70V-80H12L32 70Z", "#7BC67E") + put("car", -2, 40, .2)
@sc("corner")
def _(): return S("M-110 70V-20H-20V70Z", "#9AA1B0") + building(40, GROUND - 20, 90, 100, "#FDE6C8", "") + loaf(40, -30, .7) + S("M-110 -20H110", "none") + fig(-70, GROUND - 20, .6, "point", pick(G, BLUE), "smile")
@sc("roof")
def _(): return put("house", 0, 20, .7) + put("cat", 0, -54, .28) + crescent(80, -80, .4)
@sc("fence")
def _(): return "".join(S(f"M{x} 70V10L{x+7} 0L{x+14} 10V70Z", C) for x in range(-100, 110, 20)) + ln("M-110 30H110M-110 56H110", 5, "#D9B38C") + put("dog", 20, -40, .4) + lines_fast(-30, -50, 3, 20, 10)
@sc("elevator")
def _(): return S(rd(-50, -80, 100, 150, 4), "#C9CED8") + S(rd(-40, -60, 38, 130, 2), "#E4E6F0") + S(rd(2, -60, 38, 130, 2), "#E4E6F0") + S("M-6 -76l6 -8l6 8Z", G) + fig(80, GROUND, .7, "point", pick(O, P), "smile", flip=True) + fig(-80, GROUND, .7, "stand", pick(G, BLUE), "smile")
@sc("towel")
def _(): return S(rd(-30, -60, 60, 100, 6), pick("#9CC8F0", "#F4A6BD")) + ln("M-30 -40H30M-30 20H30", 3, C) + fig(-80, GROUND, .8, "point", pick(G, BLUE), "open") + bubble(-60, -86, "?", 18) + drop(-60, -30, 5, "#9CC8F0")
@sc("knife")
def _(): return knife(0, -10, 2.2, 0) + S(rd(-60, 20, 120, 20, 4), "#D9A66B") + carrot(-30, 10, .8, 0) + fig(80, GROUND, .6, "point", pick(O, P), "open", flip=True) + bubble(80, -60, "!", 18)
@sc("fork")
def _(): return plate(0, 20, 1.6) + ln("M-30 10q10 -10 20 0t20 0t20 0M-30 20q10 -10 20 0t20 0t20 0", 4, Y) + fork_(50, -20, 1.4, 20) + tomato(-20, 16, .4)
@sc("spoon")
def _(): return bowl(-20, 30, 1.4, pick(O, Y)) + spoon_(60, -20, 1.5, 20) + fig(-90, GROUND, .55, "point", pick(G, BLUE), "open") + bubble(-80, -50, "?", 14)
@sc("plate")
def _(): return S(ed(0, 30, 60, 16), C) + S(ed(0, 30, 44, 10), "#F2F2F2") + cake(0, 30, .6) + arrow(-70, -40, -30, 0, pick(O, RED), 3)
@sc("pocket")
def _(): return S(rd(-50, -70, 100, 140, 10), "#3A5B8C") + S("M-30 0H30V40Q0 54 -30 40Z", "#4A6FA5") + key_(0, -10, .8) + ln("M-30 0H30", 3)
@sc("wallet")
def _(): return fig(-30, GROUND, 1, "stand", pick(BLUE, G), "sad") + wallet_(50, 50, 1) + txt(50, 0, "?", 28) + sweat(-56, -60)
@sc("button")
def _(): return S(rd(-40, -60, 80, 110, 6), "#C9CED8") + S(cd(0, -20, 18), RED) + S(cd(0, 26, 12), G) + fig(-80, GROUND, .7, "point", pick(O, P), "open") + arrow(-50, -40, -22, -24, pick(BLUE, P), 3)
@sc("candle")
def _(): return f'<rect x="-110" y="-100" width="220" height="170" fill="#3A4256"/>' + S(cd(0, -10, 40), "#5A6178") + S(rd(-10, -10, 20, 60, 2), C) + S("M0 -40q12 12 0 24q-12 -12 0 -24Z", O) + fig(-70, GROUND, .8, "give", pick(O, P), "smile")
@sc("balloon")
def _(): return balloon_(50, -70, 1.3, RED) + fig(-20, GROUND, .8, "up", pick(Y, O), "open", kid=True) + lines_fast(30, -40, 3, 14, 8) + txt(-60, -60, "!", 24)
@sc("kite")
def _(): return f'<rect x="-110" y="-100" width="220" height="170" fill="#DDEFFF"/>' + kite_(40, -60, 1.4) + ln("M40 -20Q10 20 -40 10", 1.5) + fig(-50, GROUND, .8, "up", pick(G, BLUE), "open", kid=True) + S(f"M-110 {GROUND-10}H110V{GROUND}H-110Z", "#7BC67E")
@sc("doll")
def _(): return fig(-40, GROUND, .9, "hold", pick(P, RED), "smile", pick(O, B), kid=True) + fig(-4, 26, .42, "stand", pick(Y, LAV), "smile", O, kid=True) + heart(40, -40, .6) + heart(60, -70, .4)
@sc("guitar")
def _(): return fig(-10, GROUND, 1, "sit", pick(BLUE, G), "smile") + guitar_(-4, 10, 1.1, -40) + note(50, -50, 20, pick(P, RED)) + note(70, -80, 16, pick(BLUE, P))
@sc("piano")
def _(): return S(rd(-20, -30, 120, 60, 4), B) + S(rd(-20, 10, 120, 16, 0), C) + "".join(ln(f"M{x} 10v16", 1.5) for x in range(-8, 100, 12)) + fig(-60, GROUND, .9, "sit", pick(P, O), "smile", pick(O, B)) + note(40, -70, 20, pick(BLUE, P))
@sc("tent")
def _(): return f'<rect x="-110" y="-100" width="220" height="170" fill="#2E3650"/>' + tent_(0, GROUND, 1.4) + "".join(S(cd(x, y, 2.5), Y) for x, y in [(-80, -70), (-40, -86), (60, -80), (90, -50)]) + crescent(70, -60, .4) + zz(40, -30, 14)
@sc("grandmother")
def _(): return fig(0, GROUND, 1.05, "stand", pick(P, LAV), "smile", "#D7DCE4") + glasses_(0, -16, .5) + cake(70, GROUND, .6) + txt(70, -40, "90", 20, pick(RED, O))
@sc("grandfather")
def _(): return sea(-110, 110, 40) + fig(-40, 40, .9, "sit", pick(G, BLUE), "smile", "#D7DCE4") + ln("M-20 -10L60 -60", 3, "#8B5A3C") + ln("M60 -60Q70 0 60 40", 1.2) + fish(60, 56, .5)
@sc("uncle")
def _(): return fig(-10, GROUND, 1, "wave", pick(RED, O), "smile") + S("M50 -80H90V-40H50Z", C) + S("M70 -76l6 12h8l-6 8l4 10l-12 -6l-12 6l4 -10l-6 -8h8Z", RED) + ln("M50 -80V70", 3)
@sc("nurse")
def _(): return bed_(40, GROUND, 1) + PP(10, 22, .4, "sleepy") + fig(-60, GROUND, 1, "give", "#F4A6BD", "smile", pick(O, B)) + S(rd(-71, -38, 22, 9, 2), C) + S(cd(-60, -34, 3), RED)
@sc("farmer")
def _(): return S(f"M-110 {GROUND-20}H110V{GROUND}H-110Z", "#9CC8F0") + "".join(ln(f"M{x} {GROUND-20}v-24", 3, G) + S(ed(x + 3, GROUND - 48, 4, 8), Y) for x in range(-10, 110, 16)) + fig(-60, GROUND, .9, "hold", pick(BLUE, G), "smile") + S("M-80 -64H-40L-50 -76H-70Z", Y)
@sc("pillow")
def _(): return bed_(0, GROUND, 1.3) + S(rd(-70, 20, 50, 26, 10), C) + PP(-30, 6, .45, "sad") + txt(40, -40, "…", 24)
@sc("lift")
def _(): return fig(0, GROUND, 1.05, "up", pick(RED, O), "open") + box(0, -60, .9) + sweat(-30, -70) + bubble(70, -70, "?", 18)
@sc("dig")
def _(): return S(f"M-110 {GROUND-14}H110V{GROUND}H-110Z", "#B5794A") + S(ed(10, GROUND - 14, 30, 10), "#5E3B22") + put("dog", -30, 20, .4) + "".join(dot(x, y, 3, "#8B5A3C") for x, y in [(40, 20), (50, 10), (60, 30)])
@sc("roll")
def _(): return S("M-110 -40Q20 0 110 70H-110Z", "#7BC67E") + ball(0, -20, 14) + lines_fast(-40, -30, 3, 20, 8) + arrow(30, 0, 70, 30, pick(O, RED), 3)
@sc("bite")
def _(): return put("dog", 20, 20, .6) + fig(-60, GROUND, .95, "wave", pick(G, BLUE), "smile") + bubble(-40, -86, "OK!", 16) + heart(30, -60, .5)
@sc("lick")
def _(): return put("cat", 0, 10, .7) + S(ed(30, 20, 8, 5), "#F4A6BD") + sparkle(-60, -50, 10, Y)
@sc("boil")
def _(): return S(rd(-50, -10, 100, 60, 6), "#9AA1B0") + ln("M-50 -10h-14M50 -10h14", 5) + "".join(egg(x, -16, .7) for x in (-24, 0, 24)) + "".join(S(cd(x, y, 4), "#E4F2FF") for x, y in [(-30, -30), (10, -36), (30, -24)]) + ln("M-60 56H60", 6, O) + wall_clock(80, -60, .6, 60, 120)
@sc("mix")
def _(): return bowl(0, 30, 2, "#C9CED8") + ln("M10 -30L-6 20", 5, "#8B5A3C") + ln("M-30 10q15 -10 30 0t30 0", 3, "#E8D7B5") + S(rd(60, -40, 30, 36, 3), C) + fig(-80, GROUND, .6, "stand", pick(O, P), "smile")
@sc("peel")
def _(): return S(cd(0, 0, 34), O) + S("M30 10q30 10 40 40q-10 10 -20 0q0 -20 -20 -30Z", O) + dot(-10, -10, 2, "#D97A1E") + dot(10, 6, 2, "#D97A1E") + fig(-80, GROUND, .6, "point", pick(G, BLUE), "open") + bubble(-70, -50, "?", 14)
@sc("fill")
def _(): return S("M-24 -30H24L18 60H-18Z", "#E4F2FF") + S("M-23 -20H23L18 60H-18Z", "#9CC8F0") + ln("M40 -80V-40H10", 6, "#9AA1B0") + drop(10, -30, 5, "#9CC8F0") + fig(-80, GROUND, .6, "point", pick(O, P), "open")
@sc("spill")
def _(): return fig(-20, GROUND, 1.05, "stand", "#E4E6F0", "open") + S(ed(-22, 16, 8, 10), "#8B5A3C") + cup(40, 40, .8, pick(BLUE, G), False) + S(ed(50, 62, 22, 5), "#8B5A3C") + txt(-60, -80, "!", 28)
@sc("sweep")
def _(): return S(f"M-110 {GROUND-10}H110V{GROUND}H-110Z", "#D9A66B") + fig(-30, GROUND, 1, "hold", pick(G, BLUE), "smile") + ln("M0 -20L30 50", 4, "#8B5A3C") + S("M20 48L50 40L56 60H24Z", Y) + "".join(dot(x, 60, 2.5, "#8B5A3C") for x in (66, 76, 86))
@sc("lock")
def _(): return S(rd(-20, -70, 80, 140, 4), "#B5794A") + S(rd(36, -10, 16, 20, 3), "#C9CED8") + key_(54, 0, .7) + fig(-70, GROUND, .9, "point", pick(O, P), "open") + bubble(-60, -86, "?", 18)
@sc("hang")
def _(): return S(rd(-110, -100, 220, 170, 0), "#EADFCB") + ln("M-20 -70H40", 5, "#8B5A3C") + ln("M10 -70V-60", 3) + S("M-10 -60H30L36 30H-16Z", "#8B5A3C") + fig(-80, GROUND, .8, "point", pick(G, BLUE), "smile") + fig(70, GROUND, .8, "stand", pick(O, P), "smile", flip=True)
@sc("pack")
def _(): return S(rd(-40, 10, 100, 50, 6), pick(BLUE, RED)) + S("M-40 10L-60 -20H80L60 10Z", pick(BLUE, RED)) + shirt(-10, 0, .5) + S(rd(20, 0, 20, 14, 3), Y) + fig(-80, GROUND, .7, "give", pick(O, P), "smile")
@sc("swing")
def _(): return ln("M-80 -80H80M-70 -80L-80 70M70 -80L80 70", 5, "#8B5A3C") + ln("M-30 -80L-40 20M10 -80L0 20", 2) + S(rd(-46, 18, 52, 6, 2), Y) + fig(-20, 20, .6, "up", pick(RED, P), "open", kid=True) + lines_fast(20, 0, 3, 16, 8)
@sc("skate")
def _(): return S(rd(-110, 30, 220, 40, 0), "#DDEFFF") + fig(0, 30, .9, "run", pick(RED, O), "open") + ln("M-20 30h20M10 26h20", 4, "#9AA1B0") + lines_fast(-50, -10, 3, 20, 10) + bubble(60, -70, "?", 18)
@sc("ski")
def _(): return S("M-110 -40L110 60V70H-110Z", C) + fig(0, 10, .8, "run", pick(BLUE, G), "open") + ln("M-30 18L30 30", 4, RED) + ln("M-20 -30L-30 20M20 -30L10 20", 2.5) + "".join(snowflake(x, y, 6) for x, y in [(-80, -80), (60, -70), (90, -30)])
@sc("sneeze")
def _(): return fig(-30, GROUND, 1, "stand", pick(O, P), "open") + "".join(dot(x, y, 2, "#9CC8F0") for x, y in [(0, -60), (8, -66), (12, -56), (20, -62)]) + txt(50, -60, "!!", 26) + "".join(S(ed(x, y, 5, 3), "#F4E9C8") for x, y in [(60, 0), (80, 20)])
@sc("yawn")
def _(): return S(rd(-100, -50, 70, 50, 4), pick(G, B)) + "".join(fig(x, GROUND, .6, "stand", c, "flat") for x, c in [(-40, BLUE), (60, Y)]) + fig(10, GROUND, .7, "up", pick(O, P), "open") + zz(40, -60, 14)
@sc("nod")
def _(): return fig(-40, GROUND, 1, "stand", pick(P, O), "smile", pick(O, B)) + ln("M-40 -96v-10M-46 -100l6 -8l6 8", 2.5) + fig(50, GROUND, 1, "point", pick(G, BLUE), "open", flip=True) + bubble(60, -88, "?", 18)
@sc("breathe")
def _(): return fig(0, GROUND, 1.05, "up", pick(G, BLUE), "sleepy") + ln("M-30 -60q-14 -6 -24 0M-30 -50q-14 -6 -24 0", 2.5, "#9CC8F0") + tree(70, GROUND - 40, .7) + sun_(-80, -70, 12)
@sc("agree")
def _(): return fig(-40, GROUND, 1, "wave", pick(O, P), "smile") + fig(40, GROUND, 1, "wave", pick(G, BLUE), "smile", pick(O, B), flip=True) + thumb(True, pick(Y, O)) if False else fig(-40, GROUND, 1, "point", pick(O, P), "smile") + fig(40, GROUND, 1, "up", pick(G, BLUE), "smile", pick(O, B), flip=True) + bubble(40, -96, "OK!", 16)
@sc("promise")
def _(): return fig(-40, GROUND, 1, "give", pick(P, O), "smile", pick(O, B)) + fig(40, GROUND, 1, "give", pick(G, BLUE), "smile", flip=True) + S(cd(0, -16, 8), "#FFE3C8") + wall_clock(0, -70, .7, 270, 0) + heart(60, -90, .4)
@sc("wish")
def _(): return f'<rect x="-110" y="-100" width="220" height="170" fill="#2E3650"/>' + star(50, -60, 14, Y) + ln("M66 -56L100 -40", 3, Y) + fig(-40, GROUND, .9, "hold", pick(P, O), "sleepy", pick(O, B))
@sc("guess")
def _(): return box(10, GROUND, 1.6, pick(RED, P)) + txt(10, 10, "?", 40, C) + fig(-70, GROUND, .8, "point", pick(G, BLUE), "open") + bubble(-50, -76, "?", 18)
@sc("cheer")
def _(): return "".join(fig(x, GROUND, .6, "up", c, "open", h) for x, c, h in [(-70, RED, B), (-30, RED, pick(O, B)), (10, RED, B)]) + S(rd(40, -60, 50, 34, 2), RED) + ln("M40 -60V60", 3) + star(64, -44, 8, Y)
@sc("celebrate")
def _(): return cake(0, GROUND, 1) + "".join(fig(x, GROUND, .6, "up", c, "open", h) for x, c, h in [(-70, pick(O, P), B), (70, pick(G, BLUE), pick(O, B))]) + "".join(S(rd(x, y, 6, 10, 1), c) for x, y, c in [(-40, -70, RED), (-10, -86, Y), (30, -76, BLUE), (50, -90, G)])
@sc("repeat")
def _(): return fig(-50, GROUND, 1, "point", pick(O, P), "open") + bubble(-30, -86, "A", 18) + fig(50, GROUND, .8, "stand", pick(G, BLUE), "open", flip=True) + bubble(60, -70, "A", 16) + arrow(-10, -40, 20, -40, pick(BLUE, P), 3)
@sc("collect")
def _(): return S(rd(-60, -60, 120, 90, 4), "#F4E9C8") + "".join(stamp(x, y, .9, c) for x, y, c in [(-40, -36, BLUE), (-10, -36, RED), (20, -36, G), (-40, 4, Y), (-10, 4, P), (20, 4, O)]) + fig(80, GROUND, .6, "point", pick(Y, O), "open", kid=True, flip=True)
@sc("deliver")
def _(): return f'<rect x="-110" y="-100" width="220" height="170" fill="#2E3650"/>' + bike(-30, GROUND, 1, RED) + S(rd(-80, -20, 30, 24, 2), RED) + fig(-30, GROUND - 10, .7, "hold", RED, "smile") + crescent(60, -60, .5) + S(rd(50, 20, 40, 8, 2), "#E0A458")
@sc("straight")
def _(): return S("M-24 70L-10 -80H10L24 70Z", "#9AA1B0") + arrow(0, 50, 0, -60, pick(O, RED), 6) + fig(-70, GROUND, .7, "point", pick(G, BLUE), "smile")
@sc("curly")
def _(): return fig(0, GROUND, 1.1, "stand", pick(P, O), "smile", "#B5652B") + "".join(S(cd(x, y, 8), "#B5652B") for x, y in [(-20, -88), (-6, -94), (10, -94), (22, -86), (-24, -74), (26, -72)]) + sparkle(60, -60, 10, Y)
@sc("asleep")
def _(): return f'<rect x="-110" y="-100" width="220" height="170" fill="#3A4256"/>' + S(rd(-50, 10, 100, 40, 6), "#F4E9C8") + PP(0, 0, .5, "sleepy", Y, "#FFE3C8") + zz(40, -40, 18) + crescent(-70, -60, .5)
@sc("rainy")
def _(): return cloud(0, -60, 1.4, "#9AA1B0") + "".join(drop(x, y, 5, "#9CC8F0") for x, y in [(-60, -10), (-30, 0), (0, -10), (30, 0), (60, -10)]) + fig(-60, GROUND, .7, "stand", pick(G, BLUE), "sad") + umbrella(-60, -10, .4)
@sc("cloudy")
def _(): return f'<rect x="-110" y="-100" width="220" height="170" fill="#D7DCE4"/>' + cloud(-40, -50, 1.2, "#B8C0CC") + cloud(40, -30, 1.3, "#9AA1B0") + S(f"M-110 {GROUND-10}H110V{GROUND}H-110Z", "#9EC79F")
@sc("windy")
def _(): return ln("M-100 -60q40 -20 80 0t80 0M-90 -20q40 -20 80 0t80 0M-100 20q40 -20 80 0t80 0", 4, "#9CC8F0") + fig(-20, GROUND, .9, "stand", pick(O, P), "open") + hat(40, -60, .6) + S("M-80 40q10 -6 12 4", "none") + tree(80, GROUND - 40, .9)
@sc("snowy")
def _(): return S(f"M-110 {GROUND-16}H110V{GROUND}H-110Z", C) + put("house", -30, 0, .4) + "".join(snowflake(x, y, 6) for x, y in [(-90, -80), (-20, -90), (30, -70), (80, -86), (60, -30), (90, 0), (-90, -20)]) + fig(60, GROUND - 6, .6, "up", pick(RED, O), "open", kid=True)
@sc("gentle")
def _(): return fig(-40, GROUND, 1, "give", pick(G, BLUE), "smile", "#D7DCE4") + fig(30, GROUND, .55, "up", pick(Y, O), "open", kid=True) + heart(-10, -80, .5) + S(cd(10, -16, 6), RED)
@sc("honest")
def _(): return fig(-40, GROUND, 1, "stand", pick(O, P), "smile") + S(rd(-6, -20, 16, 30, 3), C) + fig(50, GROUND, 1, "stand", pick(G, BLUE), "flat", pick(O, B), flip=True) + heart(-40, -94, .4) + bubble(-10, -80, "…", 14)
@sc("friendly")
def _(): return "".join(fig(x, GROUND, .7, "wave", c, "smile", h) for x, c, h in [(-60, pick(O, P), B), (0, pick(G, BLUE), pick(O, B)), (60, pick(P, Y), B)]) + heart(-30, -70, .4) + heart(30, -76, .4)
@sc("low")
def _(): return S(rd(-50, 40, 100, 8, 2), "#B5794A") + S(rd(-44, 48, 8, 14, 0), "#B5794A") + S(rd(36, 48, 8, 14, 0), "#B5794A") + fig(60, GROUND, 1.1, "stand", pick(G, BLUE), "sad", flip=True) + ln("M-60 40v30M-66 46l6 -6l6 6M-66 64l6 6l6 -6", 2.5, RED)
@sc("flat")
def _(): return S(rd(-110, 30, 220, 40, 0), "#D9C49A") + ln("M-110 30H110", 3) + fig(-40, 30, .6, "walk", pick(O, P), "smile") + S("M50 30L80 -30L110 30Z", "#9AA1B0") + ln("M-90 10H-10", 2.5, pick(BLUE, G))
@sc("tiny")
def _(): return S(rd(-110, 20, 220, 50, 0), "#9EC79F") + bug(10, 10, 1) + fig(-50, GROUND, 1, "point", pick(Y, O), "open", kid=True) + S(cd(20, 6, 26), "none")
@sc("huge")
def _(): return sea(-110, 110, 30) + ship(10, 30, 1.2) + fig(-90, 30, .3, "stand", pick(O, P), "open")
@sc("boring")
def _(): return tv(20, -10, 1.3, "…") + sofa(-40, 50, .6) + PP(-40, 20, .45, "sleepy") + zz(-10, -30, 12)
@sc("exciting")
def _(): return S(rd(-110, -20, 220, 90, 0), "#7BC67E") + ball(0, 10, 12) + "".join(fig(x, GROUND, .55, "up", c, "open") for x, c in [(-70, RED), (-40, RED), (50, BLUE), (80, BLUE)]) + txt(0, -60, "!!", 28)
@sc("scary")
def _(): return f'<rect x="-110" y="-100" width="220" height="170" fill="#1F2433"/>' + S(rd(-80, -80, 160, 90, 4), "#3A4256") + S("M0 -70Q30 -70 30 -30V-6L20 -14L10 -6L0 -14L-10 -6L-20 -14L-30 -6V-30Q-30 -70 0 -70Z", C) + dot(-10, -40, 4) + dot(10, -40, 4) + PP(-40, 40, .4, "open", BLUE) + PP(40, 40, .4, "sad", O)
@sc("useful")
def _(): return phone(-20, 0, 1.8) + S(rd(-40, -36, 18, 18, 4), G) + S(rd(-14, -36, 18, 18, 4), O) + S(rd(-40, -10, 18, 18, 4), BLUE) + fig(60, GROUND, .9, "up", pick(O, P), "open", flip=True) + thumb(True, Y).replace("translate(", "translate(") if False else phone(-20, 0, 1.8) + fig(60, GROUND, .9, "up", pick(O, P), "open", flip=True) + sparkle(20, -60, 10, Y)
@sc("simple")
def _(): return S(rd(-60, -70, 120, 120, 4), C) + num(-30, -40, "1", 18) + ln("M-14 -44h50", 3) + num(-30, -10, "2", 18) + ln("M-14 -14h50", 3) + num(-30, 20, "3", 18) + ln("M-14 16h40", 3) + fig(90, GROUND, .55, "up", pick(G, BLUE), "smile", flip=True)
@sc("wonderful")
def _(): return put("mountain", 0, -10, .6) + sun_(70, -70, 14) + S(f"M-110 {GROUND-20}H110V{GROUND}H-110Z", "#7BC67E") + fig(-60, GROUND, .6, "up", pick(O, P), "open") + sparkle(-80, -60, 10, Y) + sparkle(20, -86, 8, Y)
@sc("yet")
def _(): return put("table", 0, GROUND - 52, .9) + plate(0, -10, .9, "full") if False else put("table", 0, GROUND - 52, .9) + bowl(0, -10, .9, pick(O, Y)) + fig(-80, GROUND, .8, "stand", pick(G, BLUE), "smile") + spoon_(30, -30, .6, 20)
@sc("ever")
def _(): return fig(-40, GROUND, .9, "point", pick(O, P), "open") + "".join(snowflake(x, y, 8) for x, y in [(40, -70), (70, -40), (20, -30), (60, -90)]) + bubble(-20, -86, "?", 20) + fig(60, GROUND, .8, "stand", pick(G, BLUE), "open", pick(O, B), flip=True)
@sc("nearby")
def _(): return put("station", 50, -10, .4) + fig(-60, GROUND, .9, "point", pick(O, P), "open") + bubble(-40, -86, "?", 18) + ln("M-30 50H20", 3, "#9AA1B0")
@sc("away")
def _(): return bird(40, -60, 1.2, pick(BLUE, Y), True) + bird(80, -80, .7, pick(BLUE, Y), True) + lines_fast(0, -60, 3, 20, 8) + fig(-60, GROUND, .8, "up", pick(Y, O), "open", kid=True) + tree(-80, GROUND - 40, .5)
@sc("back")
def _(): return S(rd(20, -70, 70, 140, 4), "#B5794A") + fig(-30, GROUND, .95, "wave", pick(O, P), "smile") + wall_clock(-60, -70, .6, 0, 300) + arrow(0, 0, 30, 0, pick(BLUE, G), 3)
@sc("downstairs")
def _(): return "".join(S(rd(-80 + i * 24, GROUND - 16 - i * 16, 24, 16 + i * 16, 0), "#D9A66B") for i in range(6)) + fig(28, GROUND - 64, .6, "walk", pick(Y, O), "open", kid=True, flip=True) + arrow(-10, -70, -60, -30, pick(O, RED), 3) + bowl(-80, 40, .6, pick(O, Y)) + fig(-95, GROUND, .45, "wave", pick(P, O), "smile", pick(O, B))
@sc("rarely")
def _(): return plate(-10, 30, 1.2) + carrot(-20, 20, .7, 50) + S(cd(10, 20, 10), G) + fig(-80, GROUND, .7, "stand", pick(G, BLUE), "smile") + S(ed(70, -40, 20, 12), "#C9665A") + ln("M48 -60L92 -20", 5, RED)
@sc("recently")
def _(): return S(rd(-90, 50, 120, 10, 3), pick(P, LAV)) + fig(-30, 50, .9, "up", pick(G, BLUE), "smile") + sparkle(60, -40, 10, Y) + calendar("").replace('<g', '<g transform="translate(70 0) scale(.3)"><g', 1).replace("</g>", "</g></g>", 1) if False else S(rd(-90, 56, 120, 10, 3), pick(P, LAV)) + fig(-30, 56, .9, "up", pick(G, BLUE), "smile") + sparkle(60, -40, 10, Y) + sparkle(80, -10, 6, Y)
@sc("loudly")
def _(): return put("book", 0, 30, .3) + shelf(80, GROUND, .5) + fig(-50, GROUND, .9, "stand", pick(O, P), "open") + ln("M-20 -60l12 -8M-18 -50h14", 3) + fig(40, GROUND, .8, "point", pick(G, BLUE), "flat", flip=True) + bubble(50, -76, "!", 16)
@sc("quietly")
def _(): return f'<rect x="-110" y="-100" width="220" height="170" fill="#3A4256"/>' + put("cat", 0, 20, .5) + crescent(70, -70, .5) + "".join(dot(x, 64, 2, "#9AA1B0") for x in (-60, -40, -20))


# ---------- 追加の100語(7回目)の例文の絵 ----------
def tiger_(x, y, s=1):
    c = "#F2A541"
    o = S(ed(x + 20 * s, y - 24 * s, 46 * s, 20 * s), c) + "".join(ln(f"M{f(x+dx*s)} {f(y-42*s)}v14", 4 * s, B) for dx in (0, 14, 28, 42))
    o += "".join(S(rd(x + dx * s, y - 14 * s, 9 * s, 14 * s, 2), c) for dx in (-16, 0, 40, 54))
    o += animal_head(x - 30 * s, y - 40 * s, s * 1.05, c) + ln(f"M{f(x-30*s)} {f(y-62*s)}v8M{f(x-40*s)} {f(y-58*s)}l4 6M{f(x-20*s)} {f(y-58*s)}l-4 6", 3 * s, B)
    return o + ln(f"M{f(x+64*s)} {f(y-30*s)}q16 -4 12 -20", 4 * s, c) + S(ed(x - 30 * s, y - 32 * s, 8 * s, 5 * s), C)


def snake_(x, y, s=1, col=None):
    col = col or "#6FBF73"
    return ln(f"M{f(x-60*s)} {f(y)}q20 -30 40 0t40 0t40 0", 12 * s, col) + S(ed(x + 64 * s, y - 4 * s, 12 * s, 9 * s), col) + dot(x + 66 * s, y - 7 * s, 2 * s) + ln(f"M{f(x+76*s)} {f(y-2*s)}l8 0l3 -3M{f(x+84*s)} {f(y-2*s)}l3 3", 1.8, RED)


def mouse_(x, y, s=1):
    g = "#9AA1B0"
    return ln(f"M{f(x+16*s)} {f(y-4*s)}q16 0 18 -14", 2.5 * s, g) + S(ed(x, y - 8 * s, 18 * s, 10 * s), g) + S(cd(x - 12 * s, y - 18 * s, 6 * s), "#C9CED8") + S(f"M{f(x-18*s)} {f(y-12*s)}l-10 4l10 4Z", g) + dot(x - 20 * s, y - 10 * s, 1.6 * s)


def sheep_(x, y, s=1):
    o = "".join(S(rd(x + dx * s, y - 14 * s, 6 * s, 14 * s, 2), B) for dx in (-16, -6, 6, 14))
    o += S(blob(x, y - 26 * s, 24 * s, random.Random(int(x) + 7), .18), C)
    return o + S(ed(x - 24 * s, y - 30 * s, 9 * s, 11 * s), "#3A4256") + dot(x - 27 * s, y - 32 * s, 1.6 * s, C)


def chicken_(x, y, s=1):
    o = ln(f"M{f(x-4*s)} {f(y-6*s)}v6M{f(x+4*s)} {f(y-6*s)}v6", 2.5 * s, O)
    o += S(ed(x, y - 20 * s, 16 * s, 14 * s), C) + S(cd(x - 12 * s, y - 34 * s, 8 * s), C)
    return o + S(f"M{f(x-16*s)} {f(y-44*s)}l4 -6l4 6l4 -6l2 6Z", RED) + S(f"M{f(x-20*s)} {f(y-34*s)}l-8 2l8 3Z", O) + dot(x - 13 * s, y - 36 * s, 1.6 * s)


def bee_(x, y, s=1):
    return S(ed(x - 4 * s, y - 10 * s, 7 * s, 9 * s), "#E4F2FF") + S(ed(x + 6 * s, y - 10 * s, 7 * s, 9 * s), "#E4F2FF") + S(ed(x, y, 12 * s, 8 * s), Y) + ln(f"M{f(x-3*s)} {f(y-7*s)}v14M{f(x+4*s)} {f(y-7*s)}v14", 2.5 * s, B) + dot(x - 9 * s, y - 2 * s, 1.5 * s)


def butterfly_(x, y, s=1, col=None):
    col = col or pick(P, LAV)
    return S(ed(x - 12 * s, y - 8 * s, 12 * s, 10 * s), col) + S(ed(x + 12 * s, y - 8 * s, 12 * s, 10 * s), col) + S(ed(x - 9 * s, y + 8 * s, 8 * s, 7 * s), col) + S(ed(x + 9 * s, y + 8 * s, 8 * s, 7 * s), col) + S(rd(x - 2 * s, y - 14 * s, 4 * s, 28 * s, 2), B)


def whale_(x, y, s=1):
    c = "#5E7FB8"
    return S(f"M{f(x-60*s)} {f(y)}Q{f(x-60*s)} {f(y-40*s)} {f(x)} {f(y-40*s)}Q{f(x+50*s)} {f(y-40*s)} {f(x+60*s)} {f(y-10*s)}L{f(x+80*s)} {f(y-30*s)}L{f(x+76*s)} {f(y)}Z", c) + dot(x - 36 * s, y - 20 * s, 2.5 * s) + ln(f"M{f(x-20*s)} {f(y-44*s)}q-4 -14 -12 -18M{f(x-20*s)} {f(y-44*s)}q4 -14 12 -18", 2.5, "#9CC8F0")


def turtle_(x, y, s=1):
    return "".join(S(ed(x + dx * s, y - 4 * s, 6 * s, 6 * s), "#8BC48A") for dx in (-18, 18)) + S(cd(x - 32 * s, y - 14 * s, 9 * s), "#8BC48A") + dot(x - 35 * s, y - 16 * s, 1.8 * s) + S(f"M{f(x-28*s)} {f(y-6*s)}Q{f(x)} {f(y-50*s)} {f(x+28*s)} {f(y-6*s)}Z", "#5E9E5E") + ln(f"M{f(x-12*s)} {f(y-24*s)}l12 6l12 -6M{f(x)} {f(y-18*s)}v10", 2, "#3E6E3E")


def owl_(x, y, s=1):
    c = "#A86B42"
    return S(ed(x, y, 20 * s, 26 * s), c) + S(f"M{f(x-18*s)} {f(y-18*s)}l2 -14l10 8Z", c) + S(f"M{f(x+18*s)} {f(y-18*s)}l-2 -14l-10 8Z", c) + S(cd(x - 8 * s, y - 8 * s, 7 * s), C) + S(cd(x + 8 * s, y - 8 * s, 7 * s), C) + dot(x - 8 * s, y - 8 * s, 3 * s) + dot(x + 8 * s, y - 8 * s, 3 * s) + S(f"M{f(x-3*s)} {f(y)}l3 6l3 -6Z", O) + S(ed(x, y + 12 * s, 11 * s, 9 * s), "#E9C29A")


def scissors_(x, y, s=1, rot=0):
    return f'<g transform="translate({f(x)} {f(y)}) rotate({rot}) scale({s})">' + S("M-4 0L30 -10L32 -6Z", "#C9CED8") + S("M-4 0L30 10L32 6Z", "#C9CED8") + S(cd(-14, -8, 8), "none") + S(cd(-14, 8, 8), "none") + f'<circle cx="-14" cy="-8" r="8" fill="none" stroke="{RED}" stroke-width="4"/><circle cx="-14" cy="8" r="8" fill="none" stroke="{RED}" stroke-width="4"/>' + "</g>"


def ladder_(x, y, h=130, s=1):
    o = ln(f"M{f(x-14*s)} {f(y)}L{f(x-8*s)} {f(y-h*s)}M{f(x+14*s)} {f(y)}L{f(x+20*s)} {f(y-h*s)}", 4, "#B5794A")
    return o + "".join(ln(f"M{f(x-13*s+i*0.6)} {f(y-i*s)}H{f(x+15*s+i*0.04)}", 3, "#B5794A") for i in range(14, int(h), 20))


def bucket_(x, y, s=1, col=None):
    col = col or pick(BLUE, RED)
    return S(f"M{f(x-20*s)} {f(y-30*s)}H{f(x+20*s)}L{f(x+15*s)} {f(y)}H{f(x-15*s)}Z", col) + ln(f"M{f(x-20*s)} {f(y-30*s)}Q{f(x)} {f(y-56*s)} {f(x+20*s)} {f(y-30*s)}", 2.5)


def sock_(x, y, s=1, col=None, flip=False):
    col = col or pick(RED, BLUE)
    d = -1 if flip else 1
    return S(f"M{f(x-8*s)} {f(y-40*s)}H{f(x+8*s)}V{f(y-10*s)}Q{f(x+8*s)} {f(y)} {f(x+8*s+d*18*s)} {f(y)}Q{f(x+8*s+d*24*s)} {f(y-6*s)} {f(x+8*s+d*18*s)} {f(y-14*s)}H{f(x+(0 if not flip else 16)*s - 8*s)}Z", col) if False else S(rd(x - 8 * s, y - 40 * s, 16 * s, 34 * s, 3), col) + S(ed(x + d * 10 * s, y - 6 * s, 16 * s, 8 * s), col) + ln(f"M{f(x-8*s)} {f(y-34*s)}h{f(16*s)}", 2.5, C)


def glove_(x, y, s=1, col=None):
    col = col or pick(RED, BLUE)
    return S(rd(x - 12 * s, y - 20 * s, 24 * s, 26 * s, 8), col) + "".join(S(rd(x + dx * s, y - 34 * s, 6 * s, 18 * s, 3), col) for dx in (-11, -4, 3)) + S(ed(x + 14 * s, y - 10 * s, 5 * s, 9 * s), col) + S(rd(x - 12 * s, y + 4 * s, 24 * s, 8 * s, 2), C)


def strawberry_(x, y, s=1):
    return S(f"M{f(x-12*s)} {f(y-12*s)}Q{f(x)} {f(y-18*s)} {f(x+12*s)} {f(y-12*s)}Q{f(x+10*s)} {f(y+8*s)} {f(x)} {f(y+14*s)}Q{f(x-10*s)} {f(y+8*s)} {f(x-12*s)} {f(y-12*s)}Z", RED) + S(f"M{f(x-8*s)} {f(y-14*s)}l8 -6l8 6Z", G) + "".join(dot(x + a * s, y + b * s, 1.2 * s, Y) for a, b in [(-4, -4), (4, -2), (0, 4), (-5, 6), (5, 6)])


def grapes_(x, y, s=1):
    return "".join(S(cd(x + a * s, y + b * s, 7 * s), "#8E5BB8") for a, b in [(-14, -14), (0, -14), (14, -14), (-7, -2), (7, -2), (0, 10)]) + ln(f"M{f(x)} {f(y-22*s)}v-8", 3, "#8B5A3C") + S(ed(x + 8 * s, y - 28 * s, 8 * s, 4 * s), G)


def peach_(x, y, s=1):
    return S(cd(x, y, 22 * s), "#FFB49A") + ln(f"M{f(x)} {f(y-20*s)}q-6 16 0 36", 2, "#E8866B") + S(ed(x + 8 * s, y - 24 * s, 8 * s, 4 * s), G)


def cookie_(x, y, s=1):
    return S(cd(x, y, 16 * s), "#D9A66B") + "".join(dot(x + a * s, y + b * s, 2.5 * s, "#5E3B22") for a, b in [(-6, -4), (5, -6), (0, 5), (7, 4)])


def pizza_(x, y, s=1):
    return S(cd(x, y, 44 * s), "#E0A458") + S(cd(x, y, 38 * s), "#E4572E") + "".join(S(cd(x + a * s, y + b * s, 7 * s), "#C0392B") for a, b in [(-16, -14), (14, -16), (0, 6), (-18, 16), (18, 14)]) + ln(f"M{f(x-38*s)} {f(y)}H{f(x+38*s)}M{f(x)} {f(y-38*s)}V{f(y+38*s)}", 2, "#F3D34A")


def onion_(x, y, s=1):
    return S(f"M{f(x)} {f(y-26*s)}Q{f(x+24*s)} {f(y-4*s)} {f(x+18*s)} {f(y+12*s)}Q{f(x)} {f(y+24*s)} {f(x-18*s)} {f(y+12*s)}Q{f(x-24*s)} {f(y-4*s)} {f(x)} {f(y-26*s)}Z", "#E8C79A") + ln(f"M{f(x)} {f(y-22*s)}q-8 18 0 40M{f(x)} {f(y-22*s)}q8 18 0 40", 1.5, "#B5794A")


def toothbrush_(x, y, s=1, rot=-20):
    return f'<g transform="translate({f(x)} {f(y)}) rotate({rot}) scale({s})">' + S(rd(-40, -4, 64, 8, 4), pick(BLUE, G)) + S(rd(10, -14, 22, 10, 2), C) + "".join(ln(f"M{x_} -14v-6", 2, "#9CC8F0") for x_ in (13, 18, 23, 28)) + "</g>"


@sc("aunt")
def _(): return fig(-20, GROUND, 1.05, "stand", pick(P, LAV), "smile", pick(O, B)) + S(rd(30, -60, 60, 44, 3), "#3E6E4E") + ln("M40 -44h24M40 -34h36", 2.5, C) + fig(70, GROUND, .45, "stand", pick(Y, O), "open", kid=True)
@sc("cousin")
def _(): return put("house", 50, 0, .45) + fig(-60, GROUND, .8, "walk", pick(O, P), "smile") + fig(20, GROUND, .7, "wave", pick(G, BLUE), "smile", pick(O, B), kid=True) + heart(-20, -80, .4)
@sc("wife")
def _(): return fig(-30, GROUND, 1, "point", pick(BLUE, G), "smile") + fig(30, GROUND, 1, "stand", pick(P, RED), "smile", pick(O, B), flip=True) + S(cd(20, -20, 4), Y) + fig(90, GROUND, .6, "stand", pick(O, Y), "smile", flip=True)
@sc("husband")
def _(): return f'<rect x="-110" y="-100" width="220" height="170" fill="#3A4256"/>' + fig(-20, GROUND, 1, "hold", pick(G, BLUE), "smile") + S(rd(10, -10, 50, 26, 6), "#9AA1B0") + ln("M60 0h20", 5) + ln("M20 -30q-6 -10 0 -20M40 -30q-6 -10 0 -20", 3, "#C9CED8") + crescent(70, -70, .5)
@sc("chef")
def _(): return fig(-30, GROUND, 1.05, "give", C, "smile") + S("M-46 -38q-6 -20 10 -20q6 -12 16 0q16 0 10 20Z", C) + S(rd(-44, -40, 28, 8, 2), C) + plate(40, -10, .9) + S(ed(40, -16, 18, 8), pick(O, RED)) + sparkle(70, -50, 10, Y)
@sc("firefighter")
def _(): return building(60, GROUND, 80, 120, "#E8D7B5", "") + S("M40 -40Q50 -80 60 -40Q70 -70 80 -40Z", O) + fig(-40, GROUND, 1.05, "up", "#C62828", "flat") + S(ed(-40, -34, 20, 6), Y) + S("M-54 -36Q-40 -56 -26 -36Z", Y) + ln("M-20 -40Q20 -70 50 -50", 6, "#9CC8F0") + drop(56, -46, 6, "#9CC8F0")
@sc("pilot")
def _(): return f'<rect x="-110" y="-100" width="220" height="170" fill="#DDEFFF"/>' + plane(40, -40, 1.1) + fig(-50, GROUND, .9, "stand", "#2F4A86", "smile") + S(rd(-63, -26, 26, 8, 2), "#2F4A86") + S(cd(-50, -22, 3), Y) + cloud(-60, -80, .5, C)
@sc("artist")
def _(): return ln("M20 70L40 -40M80 70L60 -40", 4, "#B5794A") + S(rd(16, -60, 68, 70, 2), C) + sun_(40, -40, 10) + S("M24 0L50 -26L76 0Z", G) + fig(-50, GROUND, 1, "point", pick(P, O), "smile", pick(O, B)) + S("M-64 -28q-6 -12 14 -12q20 0 14 12Z", RED)
@sc("dentist")
def _(): return put("chair", -30, 0, .6) + PP(-34, -24, .4, "open", pick(Y, O)) + fig(50, GROUND, 1, "point", C, "smile", flip=True) + S(rd(39, -14, 22, 10, 3), "#9CC8F0") + S("M-70 -90q10 -10 20 0q-4 20 -10 20q-6 0 -10 -20Z", C)
@sc("waiter")
def _(): return put("table", -40, GROUND - 52, .8) + fig(-70, GROUND, .7, "sit", pick(O, P), "smile") + fig(50, GROUND, 1, "give", B, "smile", flip=True) + S(ed(20, -30, 24, 4), "#C9CED8") + S("M10 -34h10l-2 -14h-6Z", "#FFB74D") + S("M24 -34h10l-2 -14h-6Z", "#C0392B")
@sc("toothbrush")
def _(): return toothbrush_(0, -10, 2, -20) + toothbrush_(40, 40, 1.1, -10).replace(pick(BLUE, G), "#C9CED8") + sparkle(70, -60, 10, Y) + fig(-90, GROUND, .5, "point", pick(G, BLUE), "smile")
@sc("scissors")
def _(): return scissors_(10, -20, 2.2, -20) + S(rd(-70, 30, 60, 30, 2), "#F4E9C8") + ln("M-70 45h60", 2, "#9AA1B0") + fig(80, GROUND, .6, "point", pick(O, P), "open", flip=True) + bubble(80, -60, "?", 16)
@sc("ladder")
def _(): return S(rd(-110, -100, 140, 170, 0), "#FDE6C8") + ladder_(0, GROUND, 150, 1) + fig(10, GROUND - 70, .7, "up", pick(G, BLUE), "smile") + tree(80, GROUND - 40, .8)
@sc("bucket")
def _(): return bucket_(10, GROUND, 1.6, pick(BLUE, RED)) + S(ed(10, GROUND - 48, 30, 6), "#9CC8F0") + ln("M60 -80V-50H30", 6, "#9AA1B0") + drop(30, -40, 5, "#9CC8F0") + fig(-70, GROUND, .8, "point", pick(O, P), "open")
@sc("envelope")
def _(): return envelope(30, -10, 1.6) + S(rd(-60, -60, 40, 54, 2), C) + ln("M-52 -48h24M-52 -38h24M-52 -28h16", 2, "#9AA1B0") + fig(-85, GROUND, .5, "give", pick(G, BLUE), "smile")
@sc("stamp")
def _(): return envelope(0, 0, 2) + stamp(40, -24, 1.2, RED) + fig(-85, GROUND, .55, "point", pick(O, P), "open") + bubble(-70, -60, "?", 14)
@sc("paper")
def _(): return S(rd(-10, -60, 60, 80, 2), C) + S(rd(-4, -54, 60, 80, 2), C) + fig(-60, GROUND, 1, "give", pick(G, BLUE), "open") + pencil(70, 20, 1) if False else S(rd(0, -60, 60, 80, 2), C) + S(rd(8, -52, 60, 80, 2), C) + fig(-60, GROUND, 1, "give", pick(G, BLUE), "open") + bubble(-40, -86, "?", 18)
@sc("sock")
def _(): return sock_(-30, 10, 1.6, RED) + S(ed(40, 40, 30, 14), "#E8D7B5") + txt(40, -40, "?", 30) + fig(80, GROUND, .55, "stand", pick(O, P), "sad", flip=True)
@sc("glove")
def _(): return "".join(snowflake(x, y, 6) for x, y in [(-90, -80), (90, -70), (-20, -90), (60, -20)]) + glove_(-30, 0, 1.6, RED) + glove_(30, 0, 1.6, RED) + fig(80, GROUND, .55, "stand", pick(BLUE, G), "smile", flip=True)
@sc("scarf")
def _(): return fig(0, GROUND, 1.1, "stand", pick(BLUE, "#3A4256"), "smile", pick(O, B)) + S(rd(-20, -6, 40, 12, 6), RED) + S(rd(4, 0, 12, 34, 3), RED) + "".join(snowflake(x, y, 6) for x, y in [(-70, -70), (70, -60), (60, 0)])
@sc("carrot")
def _(): return rabbit(-30, GROUND, 1.1) + carrot(40, 20, 1.4, 30) + carrot(70, 30, 1.1, 50) + heart(-20, -70, .5)
@sc("onion")
def _(): return onion_(10, 10, 1.6) + knife(60, 40, .8, -20) + fig(-70, GROUND, .9, "stand", pick(O, P), "sad") + drop(-60, -50, 4, "#9CC8F0") + drop(-80, -50, 4, "#9CC8F0")
@sc("strawberry")
def _(): return bowl(0, 40, 1.5, C) + "".join(strawberry_(x, y, 1.1) for x, y in [(-24, 12), (0, 4), (24, 12), (-12, -10), (12, -12)]) + sparkle(70, -50, 10, Y) + heart(-70, -60, .5)
@sc("grape")
def _(): return grapes_(-10, 0, 2) + grapes_(60, 30, 1.2) + bag_(0, 0, 0) if False else grapes_(-10, 0, 2) + grapes_(60, 30, 1.2) + fig(-85, GROUND, .55, "hold", pick(O, P), "smile")
@sc("peach")
def _(): return peach_(0, 0, 2) + drop(40, 20, 5, "#FFB49A") + sparkle(-50, -40, 10, Y) + plate(0, 50, 1)
@sc("cookie")
def _(): return "".join(cookie_(x, y, 1.2) for x, y in [(-30, 40), (0, 30), (30, 40), (-14, 10), (16, 10)]) + fig(-80, GROUND, .8, "hold", pick(G, BLUE), "smile") + fig(70, GROUND, .55, "up", pick(Y, O), "open", kid=True, flip=True)
@sc("pizza")
def _(): return pizza_(0, 0, 1.4) + phone(80, -40, .6) + fig(-90, GROUND, .5, "point", pick(G, BLUE), "smile")
@sc("noodles")
def _(): return bowl(0, 30, 2, pick(O, RED)) + ln("M-30 0q10 -10 20 0t20 0t20 0M-30 10q10 -10 20 0t20 0t20 0", 4, Y) + ln("M30 -60L0 10M40 -56L10 12", 3, "#B5794A") + ln("M-20 -20q-6 -10 0 -20M10 -24q-6 -10 0 -20", 3, "#C9CED8")
@sc("honey")
def _(): return S(rd(-50, -30, 50, 70, 10), "#F2A541") + S(rd(-46, -40, 42, 14, 3), "#B5794A") + bee_(50, -50, 1.4) + cup(40, 40, .9, C, True) + ln("M10 -10q20 0 26 30", 4, "#F2A541")
@sc("butter")
def _(): return loaf(-30, 40, .9) + S(rd(30, 10, 46, 24, 3), "#FFE082") + knife(-10, -20, 1, 20) + S(ed(-30, 10, 18, 4), "#FFE082")
@sc("tiger")
def _(): return tiger_(10, GROUND, 1.1) + tree(-90, GROUND - 40, .7) + S(f"M-110 {GROUND-6}H110V{GROUND}H-110Z", "#9EC79F")
@sc("snake")
def _(): return snake_(-10, 30, 1) + fig(80, GROUND, .8, "stand", pick(O, P), "open", flip=True) + sweat(64, -60) + txt(60, -80, "!", 22)
@sc("mouse")
def _(): return mouse_(-50, GROUND, 1.4) + lines_fast(-20, 50, 3, 16, 8) + put("cat", 50, 20, .5)
@sc("sheep")
def _(): return S(f"M-110 {GROUND-20}H110V{GROUND}H-110Z", "#9EC79F") + ln("M-110 -10H110M-110 6H110", 3, "#D9B38C") + "".join(sheep_(x, GROUND - 6, s_) for x, s_ in [(-60, 1.1), (10, 1.2), (75, 1)])
@sc("chicken")
def _(): return "".join(chicken_(x, GROUND, s_) for x, s_ in [(-50, 1.3), (20, 1.1), (70, .9)]) + "".join(dot(x, 64, 2.5, Y) for x in (-70, -60, 0, 4, 50))
@sc("bee")
def _(): return ln("M0 70V-10", 4, G) + "".join(S(ed(math.cos(a) * 20, -20 + math.sin(a) * 20, 12, 12), Y) for a in [i * 1.0472 for i in range(6)]) + S(cd(0, -20, 12), O) + bee_(0, -46, 1.4) + ln("M-60 -60q10 10 20 0t20 0", 2, "#9AA1B0")
@sc("butterfly")
def _(): return S(f"M-110 {GROUND-20}H110V{GROUND}H-110Z", "#9EC79F") + "".join(ln(f"M{x} {GROUND-20}v-20", 3, G) + S(cd(x, GROUND - 44, 7), c) for x, c in [(-80, RED), (-50, Y), (60, P), (90, BLUE)]) + butterfly_(0, -30, 1.8) + ln("M-60 -40q20 -20 40 0", 2, "#9AA1B0")
@sc("whale")
def _(): return sea(-110, 110, 40) + whale_(-10, 30, 1.1) + boat(80, 10, .6) + fig(80, -14, .35, "point", pick(O, P), "open", flip=True)
@sc("turtle")
def _(): return S(f"M-110 {GROUND-10}H110V{GROUND}H-110Z", "#F3E2B3") + turtle_(0, GROUND - 6, 1.6) + ln("M50 40h30", 2, "#9AA1B0") + S(cd(-80, 40, 4), "#9AA1B0")
@sc("owl")
def _(): return f'<rect x="-110" y="-100" width="220" height="170" fill="#2E3650"/>' + ln("M-110 0H40", 8, "#8B5A3C") + S(blob(-60, -30, 40, random.Random(9), .2), "#3E6E4E") + owl_(0, -30, 1.3) + crescent(70, -70, .5)
@sc("chase")
def _(): return put("dog", -40, 20, .5) + lines_fast(-90, 10, 3, 20, 10) + ball(60, 40, 12) + lines_fast(80, 40, 3, 12, 6)
@sc("fight")
def _(): return fig(-30, GROUND, .9, "point", pick(RED, O), "flat", kid=True) + fig(30, GROUND, .9, "point", pick(BLUE, G), "flat", kid=True, flip=True) + txt(0, -90, "!!", 24) + fig(80, GROUND, .6, "stand", pick(P, O), "sad", pick(O, B), flip=True)
@sc("sew")
def _(): return fig(-40, GROUND, 1, "sit", pick(P, LAV), "smile", "#D7DCE4") + S(rd(0, -10, 50, 40, 6), pick(BLUE, O)) + ln("M0 -10q25 -20 50 0", 3) + ln("M10 10h30", 2, C) + ln("M30 -40l10 20", 2) + S(cd(60, 40, 8), RED)
@sc("iron")
def _(): return S(rd(-80, 20, 160, 10, 3), "#C9CED8") + shirt(-20, -10, .9) + S("M20 0H70Q70 -24 40 -24Q20 -24 20 0Z", pick(BLUE, P)) + ln("M36 -24q6 -14 20 -10", 4) + ln("M30 -30q-4 -8 0 -14", 2, "#C9CED8")
@sc("fry")
def _(): return S(ed(0, 10, 50, 12), "#3A4256") + ln("M50 10h40", 6) + "".join(S(blob(x, 4, 14, random.Random(int(x) + 3), .1), C) + S(cd(x, 4, 6), Y) for x in (-18, 18)) + ln("M-30 50H30", 6, O) + "".join(dot(x, y, 2, Y) for x, y in [(-40, -10), (40, -14), (0, -20)])
@sc("slice")
def _(): return loaf(-10, 30, 1.2) + "".join(S(rd(x, 10, 6, 36, 2), "#F4D9A0") for x in (40, 50, 60)) + knife(10, -20, 1.2, 70) + fig(-90, GROUND, .5, "point", pick(G, BLUE), "smile")
@sc("chew")
def _(): return fig(-20, GROUND, 1.05, "sit", pick(O, Y), "smile", kid=True) + put("table", 40, GROUND - 52, .7) + plate(40, -4, .6) + ln("M0 -60l6 -6M4 -50l8 0", 2.5) + num(70, -70, "30", 16)
@sc("swallow")
def _(): return fig(-20, GROUND, 1.05, "hold", pick(BLUE, G), "open") + S("M10 -40H30L28 -4H12Z", "#E4F2FF") + S(ed(-14, -66, 5, 3), C) + S(rd(50, 20, 30, 20, 3), C) + S(ed(60, 30, 4, 3), RED) + S(ed(70, 30, 4, 3), Y)
@sc("hit")
def _(): return fig(-40, GROUND, 1, "point", pick(RED, BLUE), "flat") + ln("M-14 -40L30 -70", 6, "#B5794A") + ball(60, -70, 10, C) + lines_fast(80, -70, 3, 14, 8)
@sc("touch")
def _(): return S(rd(-70, -70, 90, 70, 3), "#B5794A") + S(rd(-62, -62, 74, 54, 2), "#9CC8F0") + sun_(-20, -40, 10) + ln("M-110 30H110", 3, RED) + fig(70, GROUND, .9, "point", pick(G, BLUE), "open", flip=True) + ln("M20 -20l20 20M40 -20l-20 20", 5, RED)
@sc("bow")
def _(): return fig(-40, GROUND, 1, "stand", "#3A4256", "smile").replace('transform="translate(', 'transform="rotate(-0) translate(', 1) + fig(40, GROUND, 1, "stand", "#3A4256", "smile", pick(O, B), flip=True) + S(rd(-60, -100, 40, 6, 3), "none") + ln("M-40 -96q-10 -10 -20 0M40 -96q10 -10 20 0", 2.5) + put("mountain", 0, -80, .0001) if False else f'<g transform="rotate(-18 -40 {GROUND})">' + fig(-40, GROUND, 1, "stand", "#3A4256", "smile") + '</g>' + f'<g transform="rotate(18 40 {GROUND})">' + fig(40, GROUND, 1, "stand", "#3A4256", "smile", pick(O, B), flip=True) + "</g>"
@sc("clap")
def _(): return "".join(fig(x, GROUND, .6, "give", c, "smile", h) for x, c, h in [(-70, BLUE, B), (-30, P, pick(O, B)), (10, G, B), (50, O, B)]) + ln("M-60 -20l-6 -6M-20 -20l-6 -6M20 -20l-6 -6M60 -20l-6 -6", 2.5, Y) + S(rd(70, -80, 40, 30, 2), pick(RED, P))
@sc("jog")
def _(): return S(f"M-110 {GROUND-10}H110V{GROUND}H-110Z", "#D9C49A") + fig(-10, GROUND, 1, "run", pick(BLUE, G), "smile") + tree(70, GROUND - 40, .9) + tree(-80, GROUND - 40, .6) + sun_(-70, -70, 12) + sweat(14, -76)
@sc("stretch")
def _(): return fig(-30, GROUND, 1.05, "up", pick(G, BLUE), "smile") + ln("M-50 -100l-6 -8M-10 -100l6 -8", 3, O) + S(f"M-110 {GROUND-6}H110V{GROUND}H-110Z", "#D9C49A") + fig(60, GROUND, .8, "run", pick(O, P), "open", flip=True)
@sc("dive")
def _(): return S(rd(-110, 10, 220, 60, 0), "#9CC8F0") + ln("M-110 10h220", 3, "#5E9ED6") + f'<g transform="rotate(150 10 -20)">' + fig(10, -20, .8, "up", pick(RED, O), "flat") + "</g>" + ln("M-10 20q10 -14 20 0q10 -14 20 0", 3, C) + S(rd(-110, -40, 50, 10, 0), "#C9CED8")
@sc("surf")
def _(): return sea(-110, 110, 10) + ln("M-110 10q60 -60 120 0", 18, "#5E9ED6") + S("M-50 10Q0 0 50 10Q0 20 -50 10Z", pick(Y, O)) + fig(0, 6, .7, "wave", pick(RED, G), "open") + sun_(80, -70, 14)
@sc("camp")
def _(): return pond(40, 50, 70, 14) + tent_(-40, GROUND - 10, 1.1) + S("M60 40l-10 0l5 -14Z", O) + ln("M40 40h40", 4, "#8B5A3C") + tree(90, GROUND - 60, .6) + f'<rect x="-110" y="-100" width="220" height="60" fill="#FDE6C8" opacity=".5"/>'
@sc("hike")
def _(): return put("mountain", 20, -10, .7) + fig(-60, GROUND, .8, "walk", pick(G, O), "smile") + S(rd(-50, -50, 18, 26, 4), pick(RED, BLUE)) + ln("M-30 -20L-20 60", 3, "#8B5A3C") + sun_(80, -80, 10)
@sc("rent")
def _(): return palm(-80, GROUND - 40, .8) + put("car", 20, 20, .6) + key_(60, -60, 1) + fig(-40, GROUND, .7, "point", pick(O, Y), "smile") + sea(-110, 110, 10) if False else palm(-90, GROUND - 40, .7) + put("car", 20, 20, .6) + key_(60, -60, 1) + fig(-50, GROUND, .7, "point", pick(O, Y), "smile")
@sc("earn")
def _(): return S(rd(10, -30, 100, 60, 4), B) + S(rd(10, 10, 100, 12, 0), C) + fig(-20, GROUND, .9, "point", pick(P, O), "smile", pick(O, B)) + fig(60, GROUND, .55, "sit", pick(Y, O), "open", kid=True) + coin(-70, -60, 10, Y) + coin(-80, -40, 10, Y)
@sc("cost")
def _(): return shirt(-10, -10, 1.4) + S(rd(30, -60, 40, 24, 3), "#FFF3B0") + ln("M30 -48h-14", 2) + txt(50, -44, "?", 18) + fig(-80, GROUND, .7, "point", pick(G, BLUE), "open")
@sc("print")
def _(): return S(rd(-50, -20, 100, 50, 6), "#C9CED8") + S(rd(-40, -40, 80, 24, 2), C) + S(rd(-34, 20, 68, 40, 2), C) + ln("M-26 34h50M-26 44h40", 2.5, "#9AA1B0") + S(cd(36, -4, 4), G) + arrow(0, 40, 0, 64, pick(O, RED), 3)
@sc("copy")
def _(): return S(rd(-90, -60, 70, 50, 3), "#3E6E4E") + txt(-55, -30, "A B C", 12, C) + S(rd(10, -10, 80, 60, 3), C) + txt(50, 26, "A B C", 12) + fig(-60, GROUND, .6, "point", pick(O, P), "open") + arrow(-20, -20, 10, 0, pick(BLUE, P), 3)
@sc("type")
def _(): return laptop(20, 0, 1.4) + fig(-60, GROUND, .9, "sit", pick(P, O), "smile", pick(O, B)) + lines_fast(60, -60, 3, 16, 8)
@sc("search")
def _(): return laptop(10, 10, 1.3) + S(cd(60, -40, 16), "none") + f'<circle cx="60" cy="-40" r="16" fill="#E4F2FF" stroke="{B}" stroke-width="4"/>' + ln("M72 -28l16 16", 6) + fig(-70, GROUND, .8, "sit", pick(G, BLUE), "open") + bubble(-60, -80, "?", 16)
@sc("charge")
def _(): return phone(-10, -10, 1.6) + S(rd(-20, -40, 20, 30, 2), "#9EC79F") + ln("M-10 30Q-10 60 40 60H80", 3) + S(rd(76, 50, 20, 20, 3), C) + S("M-14 -30l6 0l-6 10h8l-10 14l2 -10h-6Z", Y)
@sc("recycle")
def _(): return "".join(bucket_(x, GROUND, 1.2, c) for x, c in [(-50, BLUE), (10, G), (70, Y)]) + S(rd(-60, -30, 14, 30, 4), "#9CC8F0") + S(rd(4, -20, 14, 20, 3), "#C9CED8") + arrow(-20, -60, 20, -60, pick(G, O), 3)
@sc("waste")
def _(): return ln("M-20 -80V-50H-50", 6, "#9AA1B0") + "".join(drop(-50, y, 5, "#9CC8F0") for y in (-30, -10, 10)) + S(rd(-80, 30, 60, 14, 2), "#C9CED8") + fig(50, GROUND, 1, "point", pick(G, BLUE), "flat", flip=True) + ln("M-70 -40l40 40M-30 -40l-40 40", 5, RED) if False else ln("M-20 -80V-50H-50", 6, "#9AA1B0") + "".join(drop(-50, y, 5, "#9CC8F0") for y in (-30, -10, 10)) + S(rd(-80, 30, 60, 14, 2), "#C9CED8") + fig(50, GROUND, 1, "point", pick(G, BLUE), "flat", flip=True) + bubble(60, -90, "!", 16)
@sc("protect")
def _(): return sun_(-70, -70, 20) + fig(20, GROUND, 1.1, "stand", pick(O, P), "smile") + S(rd(5, -24, 14, 9, 4), B) + S(rd(21, -24, 14, 9, 4), B) + ln("M19 -21h2", 3) + ln("M-50 -50l30 20M-46 -30l26 10", 3, Y)
@sc("forgive")
def _(): return fig(-30, GROUND, .9, "stand", pick(BLUE, G), "sad", kid=True) + fig(40, GROUND, 1, "give", pick(P, O), "smile", pick(O, B), flip=True) + heart(10, -70, .6) + drop(-46, -40, 4, "#9CC8F0")
@sc("wild")
def _(): return "".join(tree(x, GROUND - 40, s_) for x, s_ in [(-90, .9), (90, .8), (-50, .6)]) + S(ed(20, 20, 30, 14), "#B5794A") + "".join(S(rd(x, 26, 5, 30, 2), "#B5794A") for x in (0, 10, 30, 40)) + S(ed(-10, -6, 10, 14), "#B5794A") + ln("M-14 -20l-8 -14M-6 -20l4 -14", 3, "#8B5A3C") + dot(-12, -6, 2)
@sc("sticky")
def _(): return hand(-20, 0, 2, "#FFE3C8") + hand(40, 0, 2, "#FFE3C8") if False else fig(-20, GROUND, 1.1, "give", pick(Y, O), "open", kid=True) + S(ed(14, -16, 14, 8), "#F2A541") + ln("M8 -8v10M18 -8v14", 3, "#F2A541") + S(rd(40, 20, 30, 40, 10), "#F2A541") + sweat(-40, -80)
@sc("smooth")
def _(): return S(ed(0, 20, 50, 26), "#B8C0CC") + ln("M-30 6q20 -10 40 -6", 4, C) + sparkle(30, -20, 8, C) + sparkle(-40, -10, 6, C) + fig(80, GROUND, .6, "give", pick(G, BLUE), "smile", flip=True) + pond(0, 60, 110, 10)
@sc("crispy")
def _(): return plate(0, 40, 1.4) + "".join(S(blob(x, y, 16, random.Random(int(x) + 20), .25), "#D9893D") for x, y in [(-20, 20), (14, 16), (0, 0)]) + ln("M40 -20l10 -6M44 -6l12 0M-50 -20l-10 -6", 2.5) + sparkle(60, -40, 8, Y)
@sc("juicy")
def _(): return S("M-60 20A60 60 0 0 0 60 20Z", "#5BAA5B") + S("M-52 20A52 52 0 0 0 52 20Z", "#E4572E") + "".join(S(ed(x, y, 2.5, 4), B) for x, y in [(-30, 34), (-10, 44), (12, 40), (30, 30)]) + drop(40, -10, 6, "#E4572E") + drop(-40, -20, 5, "#E4572E") + sparkle(0, -40, 10, Y)
@sc("raw")
def _(): return plate(0, 30, 1.6) + "".join(S(f"M{x} 20q14 -14 28 0q-14 10 -28 0Z", c) for x, c in [(-40, "#F28B6E"), (-10, "#F4A6BD"), (14, "#F28B6E")]) + ln("M50 -40L20 20M60 -36L30 22", 3, "#B5794A") + fig(-90, GROUND, .5, "point", pick(G, BLUE), "open") + bubble(-70, -50, "?", 14)
@sc("ripe")
def _(): return "".join(banana(x, y, 1.6, r) for x, y, r in [(-20, 0, -20), (0, 16, -10), (20, 30, 0)]).replace(Y, "#B7D46A") + fig(-90, GROUND, .55, "point", pick(O, P), "open") + wall_clock(70, -60, .7, 60, 120)
@sc("frozen")
def _(): return S(ed(0, 30, 100, 26), "#DDEFFF") + ln("M-60 20l20 10M10 30l30 -6M-20 40l10 6", 2, C) + fig(0, 30, .7, "wave", pick(RED, O), "open", kid=True) + "".join(snowflake(x, y, 6) for x, y in [(-80, -60), (70, -70), (30, -90)]) + tree(-90, GROUND - 60, .5)
@sc("salty")
def _(): return bowl(-10, 30, 1.5, pick(O, Y)) + S(rd(50, -40, 16, 30, 4), C) + "".join(dot(x, y, 2, "#9AA1B0") for x, y in [(56, -54), (60, -60), (48, -58)]) + fig(-80, GROUND, .8, "stand", pick(G, BLUE), "sad") + sweat(-100, -60)
@sc("bitter")
def _(): return fig(-20, GROUND, 1.05, "stand", pick(O, P), "sad") + S(rd(30, -10, 30, 14, 7), "#F4F4F4") + S(rd(30, -10, 15, 14, 7), RED) + S("M60 20H80L78 50H62Z", "#E4F2FF") + ln("M-50 -90l-6 -8M10 -90l6 -8", 2.5)
@sc("modern")
def _(): return S(rd(-50, -100, 60, 170, 0), "#9CC8F0") + "".join(ln(f"M-50 {y}h60", 2, C) for y in range(-90, 70, 14)) + S(rd(20, -60, 50, 130, 0), "#B8C0CC") + "".join(ln(f"M{x} -60v130", 2, C) for x in range(26, 70, 10)) + fig(90, GROUND, .45, "point", pick(O, P), "open", flip=True)
@sc("ancient")
def _(): return S("M-90 60V-20L0 -70L90 -20V60Z", "#D9C49A") + "".join(S(rd(x, -10, 14, 70, 0), "#C9B48A") for x in (-70, -30, 16, 56)) + S("M-90 -20L0 -70L90 -20Z", "#B8A578") + ln("M-50 -40l10 10M40 30l8 -8M-60 40l6 6", 2, "#8B7B55") + tree(100, GROUND - 40, .4)
@sc("calm")
def _(): return f'<rect x="-110" y="-100" width="220" height="170" fill="#FDE6C8"/>' + sun_(0, -10, 26) + S(rd(-110, 10, 220, 60, 0), "#9CC8F0") + ln("M-80 30h40M20 44h50M-40 56h30", 2, C) + boat(60, 6, .5)
@sc("serious")
def _(): return fig(-30, GROUND, 1.1, "stand", "#3A4256", "flat") + ln("M-44 -76l8 3M-16 -76l-8 3", 3) + fig(60, GROUND, .8, "point", pick(Y, O), "smile", flip=True) + bubble(70, -76, "!", 16)
@sc("rude")
def _(): return put("table", 0, GROUND - 52, 1) + fig(-50, GROUND, .9, "sit", pick(O, Y), "open") + S(ed(-36, -50, 5, 3), "#E9C29A") + "".join(dot(x, y, 2, "#E9C29A") for x, y in [(-20, -56), (-14, -46)]) + fig(60, GROUND, .9, "sit", pick(P, LAV), "flat", pick(O, B), flip=True) + plate(0, -12, .6)
@sc("jealous")
def _(): return put("cat", 30, 20, .45) + fig(60, GROUND, .9, "give", pick(G, BLUE), "smile", flip=True) + put("dog", -60, 30, .45) + S(blob(-60, -40, 14, random.Random(4), .1), "#C9CED8") + txt(-60, -36, "!?", 12)
@sc("wooden")
def _(): return S(rd(-70, -10, 140, 16, 3), "#C68B59") + S(rd(-60, 6, 12, 60, 2), "#C68B59") + S(rd(48, 6, 12, 60, 2), "#C68B59") + ln("M-60 -4q30 4 60 0t60 2M-50 2h20", 1.8, "#8B5A3C") + cup(-20, -14, .6) + S(rd(10, -26, 20, 16, 4), G)
@sc("striped")
def _(): return fig(0, GROUND, 1.15, "stand", C, "smile") + "".join(ln(f"M-18 {y}h36", 4, pick(BLUE, RED)) for y in (-4, 6, 16, 26)) + sparkle(60, -60, 10, Y)
@sc("golden")
def _(): return S(f"M-110 -10H110V70H-110Z", "#F3C64A") + "".join(ln(f"M{x} -10v-20", 2.5, "#C99A2E") + S(ed(x + 2, -34, 3, 7), "#C99A2E") for x in range(-100, 110, 14)) + sun_(60, -70, 16) + "".join(S(f"M{x} -70q8 -8 14 2q-8 8 -14 -2Z", O) for x in (-80, -40))
@sc("fluffy")
def _(): return S(blob(0, 0, 44, random.Random(77), .18), "#FFF3E0") + S(blob(-34, -30, 14, random.Random(78), .15), "#FFF3E0") + S(blob(34, -30, 14, random.Random(79), .15), "#FFF3E0") + dot(-14, -4, 3) + dot(14, -4, 3) + S(ed(0, 8, 5, 4), B) + heart(70, -60, .5)
@sc("even")
def _(): return fig(-50, GROUND, .6, "up", pick(Y, O), "open", kid=True) + S(rd(-20, 20, 60, 50, 4), pick(BLUE, RED)) + S(rd(-10, 0, 40, 20, 4), pick(Y, G)) + fig(70, GROUND, .9, "stand", pick(G, BLUE), "open", flip=True) + txt(80, -90, "!", 20)
@sc("quite")
def _(): return "".join(snowflake(x, y, 7) for x, y in [(-80, -70), (-20, -90), (50, -80), (90, -40)]) + fig(0, GROUND, 1.05, "stand", pick(BLUE, "#3A4256"), "sad") + S(rd(-20, -3, 40, 12, 6), RED) + ln("M-30 -20l-8 0M30 -20l8 0", 3, "#9CC8F0")
@sc("anytime")
def _(): return phone(30, -10, 1.6) + wall_clock(-50, -60, .7, 0, 0) + sun_(-80, -10, 10) + crescent(-30, -10, .35) + fig(-60, GROUND, .6, "wave", pick(O, P), "smile")
@sc("forever")
def _(): return f'<rect x="-110" y="-100" width="220" height="170" fill="#FDE6C8"/>' + sun_(0, 10, 30) + S(rd(-110, 30, 220, 40, 0), "#E8A87C") + fig(-40, 30, .7, "stand", pick(O, P), "smile") + fig(10, 30, .7, "stand", pick(G, BLUE), "smile", pick(O, B), flip=True) + heart(-15, -70, .6)
@sc("ahead")
def _(): return S("M-110 60L-20 -40H20L110 60Z", "#D9C49A") + fig(40, GROUND, .6, "walk", pick(O, P), "smile", flip=True) + arrow(10, -10, 40, -40, pick(BLUE, G), 3) + fig(-60, GROUND, .9, "wave", pick(G, BLUE), "smile")
@sc("upside down")
def _(): return S(rd(-50, -70, 100, 80, 3), "#B5794A") + S(rd(-42, -62, 84, 64, 2), "#DDEFFF") + f'<g transform="rotate(180 0 -30)">' + put("house", 0, -30, .25) + "</g>" + fig(80, GROUND, .7, "point", pick(G, BLUE), "open", flip=True) + bubble(80, -70, "?", 16)
@sc("immediately")
def _(): return phone(-30, -10, 1.4) + ln("M-60 -50l-12 -8M-62 -30h-14M0 -50l12 -8M2 -30h14", 3) + lines_fast(50, 0, 3, 24, 10) + fig(70, GROUND, .8, "run", pick(RED, O), "open")
@sc("definitely")
def _(): return calendar(S(cd(10, 0, 14), "none").replace(f'stroke="{B}"', f'stroke="{RED}"')) + fig(-80, GROUND, .6, "up", pick(O, P), "smile") + ln("M30 -16l8 8l16 -18", 5, G)
@sc("exactly")
def _(): return wall_clock(0, -20, 2, 90, 0) + fig(-85, GROUND, .55, "point", pick(G, BLUE), "open") + fig(85, GROUND, .55, "stand", pick(O, P), "smile", flip=True)
@sc("luckily")
def _(): return cloud(-50, -60, 1, "#C9CED8") + sun_(40, -60, 22) + fig(-10, GROUND, .9, "up", pick(Y, O), "smile") + umbrella(-60, 30, .5) + sparkle(-80, 0, 8, Y)


# ---------- 追加の100語(8回目)の例文の絵 ----------
def pencil_(x, y, s=1, rot=-30, col=None):
    col = col or Y
    return f'<g transform="translate({f(x)} {f(y)}) rotate({rot}) scale({s})">' + S(rd(-34, -5, 52, 10, 1), col) + S("M18 -5L30 0L18 5Z", "#F3E2B3") + S("M26 -1.6L30 0L26 1.6Z", B) + S(rd(-40, -5, 8, 10, 2), "#F4A6BD") + "</g>"


def fridge_(x, y, s=1):
    return S(rd(x - 30 * s, y - 120 * s, 60 * s, 120 * s, 6), "#E4E6F0") + ln(f"M{f(x-30*s)} {f(y-80*s)}h{f(60*s)}", 3) + ln(f"M{f(x+20*s)} {f(y-104*s)}v12M{f(x+20*s)} {f(y-66*s)}v20", 4)


def truck_(x, y, s=1, col=None):
    col = col or pick(BLUE, O)
    return S(rd(x - 60 * s, y - 60 * s, 80 * s, 50 * s, 3), col) + S(f"M{f(x+20*s)} {f(y-46*s)}H{f(x+44*s)}L{f(x+58*s)} {f(y-28*s)}V{f(y-10*s)}H{f(x+20*s)}Z", RED) + S(rd(x + 26 * s, y - 42 * s, 16 * s, 12 * s, 2), "#9CC8F0") + "".join(S(cd(x + d * s, y - 8 * s, 9 * s), B) for d in (-40, -10, 40))


def taxi_(x, y, s=1):
    return put("car", x, y, s).replace(RED, Y) + S(rd(x - 10 * s * 40, y - 90 * s * 0, 0, 0, 0), "none")


def deer_(x, y, s=1):
    c = "#B5794A"
    o = "".join(S(rd(x + dx * s, y - 30 * s, 6 * s, 30 * s, 2), c) for dx in (-22, -10, 10, 20))
    o += S(ed(x, y - 36 * s, 30 * s, 14 * s), c) + "".join(dot(x + a * s, y + b * s, 2.5 * s, C) for a, b in [(-10, -40), (4, -36), (14, -42)])
    o += S(f"M{f(x-24*s)} {f(y-42*s)}L{f(x-32*s)} {f(y-70*s)}L{f(x-22*s)} {f(y-72*s)}L{f(x-14*s)} {f(y-44*s)}Z", c) + S(ed(x - 30 * s, y - 76 * s, 11 * s, 8 * s), c)
    return o + ln(f"M{f(x-34*s)} {f(y-82*s)}l-6 -14l-6 2M{f(x-26*s)} {f(y-82*s)}l4 -14l6 2", 2.5 * s, "#8B5A3C") + dot(x - 34 * s, y - 78 * s, 1.8 * s)


def fox_(x, y, s=1):
    c = "#E8863A"
    o = S(f"M{f(x+24*s)} {f(y-20*s)}Q{f(x+60*s)} {f(y-30*s)} {f(x+56*s)} {f(y-56*s)}Q{f(x+40*s)} {f(y-30*s)} {f(x+20*s)} {f(y-28*s)}Z", c)
    o += S(ed(x, y - 22 * s, 28 * s, 14 * s), c) + "".join(S(rd(x + dx * s, y - 12 * s, 5 * s, 12 * s, 2), B) for dx in (-20, -8, 8, 18))
    o += S(f"M{f(x-40*s)} {f(y-40*s)}L{f(x-30*s)} {f(y-62*s)}L{f(x-22*s)} {f(y-44*s)}L{f(x-14*s)} {f(y-62*s)}L{f(x-6*s)} {f(y-38*s)}L{f(x-26*s)} {f(y-22*s)}Z", c)
    return o + dot(x - 28 * s, y - 40 * s, 1.8 * s) + dot(x - 16 * s, y - 40 * s, 1.8 * s) + S(cd(x - 24 * s, y - 26 * s, 2.5 * s), B)


def panda_(x, y, s=1):
    o = S(ed(x, y - 26 * s, 28 * s, 26 * s), C) + S(ed(x - 18 * s, y - 10 * s, 10 * s, 10 * s), B) + S(ed(x + 18 * s, y - 10 * s, 10 * s, 10 * s), B)
    o += S(cd(x - 16 * s, y - 80 * s, 8 * s), B) + S(cd(x + 16 * s, y - 80 * s, 8 * s), B) + S(cd(x, y - 64 * s, 20 * s), C)
    return o + S(ed(x - 8 * s, y - 66 * s, 5 * s, 7 * s), B) + S(ed(x + 8 * s, y - 66 * s, 5 * s, 7 * s), B) + dot(x, y - 56 * s, 2.5 * s)


def penguin_(x, y, s=1):
    return S(ed(x, y - 30 * s, 20 * s, 30 * s), "#2E3650") + S(ed(x, y - 24 * s, 13 * s, 22 * s), C) + dot(x - 5 * s, y - 46 * s, 2 * s, C) + dot(x + 5 * s, y - 46 * s, 2 * s, C) + S(f"M{f(x-4*s)} {f(y-40*s)}l4 6l4 -6Z", O) + S(ed(x - 7 * s, y, 6 * s, 3 * s), O) + S(ed(x + 7 * s, y, 6 * s, 3 * s), O)


def shark_(x, y, s=1):
    g = "#8DA3BE"
    return S(f"M{f(x-60*s)} {f(y)}Q{f(x)} {f(y-30*s)} {f(x+50*s)} {f(y)}Q{f(x)} {f(y+18*s)} {f(x-60*s)} {f(y)}Z", g) + S(f"M{f(x-4*s)} {f(y-14*s)}L{f(x+8*s)} {f(y-40*s)}L{f(x+16*s)} {f(y-12*s)}Z", g) + S(f"M{f(x+46*s)} {f(y)}L{f(x+66*s)} {f(y-20*s)}L{f(x+62*s)} {f(y+14*s)}Z", g) + dot(x - 40 * s, y - 4 * s, 2 * s) + ln(f"M{f(x-50*s)} {f(y+6*s)}h16", 2)


def ant_(x, y, s=1):
    return "".join(S(cd(x + a * s, y, r * s), B) for a, r in [(-8, 3.5), (0, 3), (8, 4.5)]) + ln(f"M{f(x-2*s)} {f(y)}l-4 6M{f(x+2*s)} {f(y)}l4 6M{f(x)} {f(y)}v6M{f(x-10*s)} {f(y-3*s)}l-4 -5", 1.2)


def suitcase_(x, y, s=1, col=None):
    col = col or pick(RED, BLUE)
    return S(rd(x - 26 * s, y - 60 * s, 52 * s, 60 * s, 6), col) + ln(f"M{f(x-10*s)} {f(y-60*s)}v-10h{f(20*s)}v10", 4) + ln(f"M{f(x-26*s)} {f(y-40*s)}h{f(52*s)}", 2.5)


def flag_(x, y, s=1, col=None):
    col = col or pick(RED, BLUE)
    return ln(f"M{f(x)} {f(y)}V{f(y-110*s)}", 4, "#8B5A3C") + S(f"M{f(x)} {f(y-110*s)}Q{f(x+20*s)} {f(y-120*s)} {f(x+40*s)} {f(y-108*s)}T{f(x+70*s)} {f(y-106*s)}V{f(y-70*s)}Q{f(x+50*s)} {f(y-80*s)} {f(x+30*s)} {f(y-72*s)}T{f(x)} {f(y-74*s)}Z", col)


def mushroom_(x, y, s=1):
    return S(rd(x - 7 * s, y - 20 * s, 14 * s, 20 * s, 4), "#F4E9C8") + S(f"M{f(x-22*s)} {f(y-18*s)}Q{f(x)} {f(y-50*s)} {f(x+22*s)} {f(y-18*s)}Z", RED) + dot(x - 8 * s, y - 28 * s, 3 * s, C) + dot(x + 8 * s, y - 26 * s, 2.5 * s, C)


@sc("cheek")
def _(): return bigface(0, -10, 1.3, "smile") + S(ed(-34, 0, 12, 8), "#F48C9B") + S(ed(34, 0, 12, 8), "#F48C9B")
@sc("lip")
def _(): return "".join(snowflake(x, y, 7) for x, y in [(-80, -70), (80, -60), (70, 20)]) + bigface(0, -10, 1.3, "flat") + S("M-18 10q18 -10 36 0q-18 14 -36 0Z", "#E07A86") + ln("M-6 8l4 6M6 8l-2 6", 1.5, C)
@sc("thumb")
def _(): return fig(-20, GROUND, 1.05, "up", pick(G, BLUE), "smile") + S(rd(30, -60, 34, 30, 8), "#FFE3C8") + S(rd(26, -84, 12, 30, 6), "#FFE3C8") + ln("M40 -50h20M40 -42h20", 2) + sparkle(80, -70, 10, Y)
@sc("beard")
def _(): return fig(0, GROUND, 1.1, "stand", pick(BLUE, G), "smile", "#8B8B8B") + S("M-16 -16Q0 20 16 -16Q0 -6 -16 -16Z", "#8B8B8B") + glasses_(0, -22, .45)
@sc("blanket")
def _(): return bed_(0, GROUND, 1.2) + S(rd(-40, 10, 100, 30, 6), pick(BLUE, P)) + S(rd(-30, -10, 90, 24, 6), pick(Y, G)) + PP(-50, 6, .45, "smile") + "".join(snowflake(x, y, 6) for x, y in [(-80, -70), (70, -80)])
@sc("curtain")
def _(): return S(rd(-60, -80, 120, 120, 2), "#2E3650") + crescent(0, -40, .4) + S("M-66 -84H-4Q-14 0 -6 46H-66Z", pick(P, "#9B7FD1")) + S("M66 -84H4Q14 0 6 46H66Z", pick(P, "#9B7FD1")) + ln("M-70 -86H70", 4, "#8B5A3C") + arrow(-90, 0, -70, 0, pick(O, RED), 3) + arrow(90, 0, 70, 0, pick(O, RED), 3)
@sc("shelf")
def _(): return ln("M-60 -20H60M-60 30H60", 6, "#B5794A") + "".join(S(rd(x, -50, 10, 30, 1), c) for x, c in [(-50, RED), (-38, BLUE), (-26, G), (-14, Y)]) + "".join(S(rd(x, 0, 10, 30, 1), c) for x, c in [(10, P), (22, O), (34, BLUE)]) + put("book", -60, 50, .18) + fig(80, GROUND, .6, "point", pick(O, P), "smile", flip=True)
@sc("drawer")
def _(): return S(rd(-60, -40, 120, 110, 3), "#C68B59") + S(rd(-50, -30, 100, 28, 2), "#D9A66B") + S(rd(-50, 6, 100, 28, 2), "#D9A66B") + S(rd(-60, 0, 120, 10, 0), "none") + S(rd(-40, 14, 100, 28, 2), "#E0B37B") + scissors_(10, 20, .7, 0) + dot(0, -16, 4)
@sc("fridge")
def _(): return fridge_(-20, GROUND, 1) + S(rd(10, -110, 60, 108, 4), "#DDEFFF") + carton(40, -60, .6) + S(rd(30, -30, 20, 14, 3), RED) + fig(90, GROUND, .55, "point", pick(G, BLUE), "smile", flip=True)
@sc("trash")
def _(): return bucket_(30, GROUND, 1.4, "#9AA1B0") + S(rd(14, GROUND - 60, 34, 16, 4), "#3A4256") + fig(-40, GROUND, 1, "hold", pick(O, P), "smile") + S(blob(-10, 10, 16, random.Random(31), .2), "#3A4256")
@sc("homework")
def _(): return put("table", 10, GROUND - 52, .9) + fig(-50, GROUND, .8, "sit", pick(Y, O), "open", kid=True) + S(rd(-10, -24, 40, 10, 2), C) + pencil_(20, -34, .6, -40) + fig(70, GROUND, .8, "point", pick(P, O), "open", pick(O, B), flip=True) + bubble(80, -70, "?", 16)
@sc("test")
def _(): return S(rd(-50, -70, 100, 130, 3), C) + "".join(ln(f"M-36 {y}h50", 2.5, "#9AA1B0") + ln(f"M24 {y-4}l4 4l8 -10", 3, RED) for y in (-40, -10, 20)) + txt(0, -54, "1 + 2 = 3", 12) + fig(-90, GROUND, .5, "stand", pick(G, BLUE), "flat")
@sc("eraser")
def _(): return S(rd(-30, -10, 60, 30, 4), C) + S(rd(-30, -10, 24, 30, 4), BLUE) + "".join(dot(x, 34, 1.5, "#C9CED8") for x in (36, 44, 50)) + pencil_(-50, 40, .8, 0) + fig(80, GROUND, .6, "point", pick(O, P), "open", flip=True) + bubble(80, -60, "?", 14)
@sc("ruler")
def _(): return S(rd(-60, 0, 120, 20, 2), "#FFE082") + "".join(ln(f"M{x} 0v{6 if x % 20 else 10}", 1.5) for x in range(-54, 60, 10)) + ln("M-60 -10H60", 3, RED) + pencil_(70, -20, .8, -60)
@sc("notebook")
def _(): return S(rd(-50, -50, 90, 110, 4), pick(BLUE, G)) + S(rd(-40, -40, 74, 94, 2), C) + "".join(ln(f"M-34 {y}h60", 1.5, "#9CC8F0") for y in range(-28, 50, 12)) + pencil_(50, 0, 1, -60) + fig(-90, GROUND, .55, "point", pick(O, P), "open")
@sc("pencil")
def _(): return pencil_(0, 0, 2.2, -30) + S(rd(-80, 30, 50, 30, 2), C) + ln("M-74 40h30M-74 50h20", 2, "#9AA1B0") + fig(80, GROUND, .6, "point", pick(G, BLUE), "smile", flip=True)
@sc("sunrise")
def _(): return f'<rect x="-110" y="-100" width="220" height="170" fill="#FFE0C2"/>' + sun_(0, 0, 24) + S("M-110 70L-40 -10L10 30L60 -20L110 30V70Z", "#5E7FB8") + fig(-60, 10, .5, "up", pick(O, Y), "open") + "".join(ln(f"M{x} -40l{dx} -14", 3, O) for x, dx in [(-30, -6), (0, 0), (30, 6)])
@sc("sunset")
def _(): return f'<rect x="-110" y="-100" width="220" height="170" fill="#F8B88B"/>' + S(cd(0, 10, 30), "#E4572E") + S(rd(-110, 10, 220, 60, 0), "#5E7FB8") + ln("M-50 26h30M20 36h40M-20 50h40", 3, "#F8B88B") + palm(-80, GROUND - 40, .6)
@sc("field")
def _(): return S(f"M-110 -10H110V70H-110Z", "#9EC79F") + cow(-30, 40, .8) + cow(50, 30, .6) + ln("M-110 -10h220", 3, "#6FA86F") + tree(90, -10, .5) + sun_(-80, -70, 12)
@sc("cave")
def _(): return S("M-110 70V-20Q-60 -100 0 -90Q60 -100 110 -20V70Z", "#9AA1B0") + S("M-50 70V20Q0 -40 50 20V70Z", "#2E3650") + "".join(S(f"M{x} {y}l-10 -6l4 8l6 -4l6 4l4 -8Z", B) for x, y in [(-10, 10), (14, 0), (0, 30)])
@sc("waterfall")
def _(): return S("M-110 70V-60L-40 -80V70Z", "#8C8C8C") + S("M110 70V-60L40 -80V70Z", "#8C8C8C") + S("M-40 -80H40V40H-40Z", "#9CC8F0") + "".join(ln(f"M{x} -80V40", 2.5, C) for x in (-24, -6, 12, 28)) + S(ed(0, 50, 70, 16), "#9CC8F0") + "".join(S(cd(x, 40, 6), C) for x in (-40, -20, 20, 40))
@sc("taxi")
def _(): return put("car", 20, 20, .7).replace(RED, Y) + S(rd(0, -26, 30, 10, 2), B) + fig(-70, GROUND, .9, "wave", pick(G, BLUE), "open")
@sc("ship")
def _(): return sea(-110, 110, 30) + ship(30, 30, .9) + S(rd(-110, 10, 50, 60, 0), "#9AA1B0") + ln("M60 -60q10 -10 20 0", 2, "#9CC8F0") + lines_fast(-30, 0, 3, 20, 8)
@sc("truck")
def _(): return truck_(0, GROUND, 1.2) + building(-90, GROUND, 40, 80, "#F4E9C8", "")
@sc("boat")
def _(): return S(rd(-110, -10, 220, 80, 0), "#9CC8F0") + boat(0, 10, 1.2) + fig(0, 0, .5, "give", pick(O, P), "smile") + ln("M-30 -10L-60 30M30 -10L60 30", 4, "#8B5A3C") + tree(-90, -30, .5)
@sc("salad")
def _(): return bowl(0, 30, 2, C) + "".join(S(blob(x, y, 12, random.Random(int(x + y) + 40), .3), c) for x, y, c in [(-30, 0, "#7BC67E"), (0, -6, "#5BAA5B"), (28, 0, "#7BC67E")]) + tomato(-10, 6, .4) + S(cd(16, 8, 6), RED) + fig(-90, GROUND, .55, "point", pick(G, BLUE), "smile")
@sc("popcorn")
def _(): return S("M-30 -20H30L22 50H-22Z", C) + "".join(ln(f"M{x} -20l{(x//12)} 70", 6, RED) for x in (-24, 0, 24)) + "".join(S(cd(x, y, 9), "#FFF3B0") for x, y in [(-20, -26), (-4, -32), (12, -28), (26, -22), (4, -44)]) + tv(70, -40, .7)
@sc("lemon")
def _(): return lemon(0, 0, 2) + fig(-70, GROUND, 1, "stand", pick(O, P), "flat") + ln("M-90 -84l-6 -8M-50 -84l6 -8", 2.5) + sweat(-40, -80)
@sc("watermelon")
def _(): return S(f"M-110 {GROUND-30}H110V{GROUND}H-110Z", "#F3E2B3") + S("M-40 0A40 40 0 0 0 40 0Z", "#5BAA5B") + S("M-34 0A34 34 0 0 0 34 0Z", "#E4572E") + "".join(dot(x, y, 2.5) for x, y in [(-14, 10), (0, 18), (14, 10)]) + fig(-80, GROUND, .6, "up", pick(Y, O), "open", kid=True) + sea(-110, 110, -40) if False else S(f"M-110 {GROUND-30}H110V{GROUND}H-110Z", "#F3E2B3") + S(rd(-110, -30, 220, 30, 0), "#9CC8F0") + S("M-40 10A40 40 0 0 0 40 10Z", "#5BAA5B") + S("M-34 10A34 34 0 0 0 34 10Z", "#E4572E") + "".join(dot(x, y, 2.5) for x, y in [(-14, 20), (0, 28), (14, 20)]) + fig(-80, GROUND, .6, "up", pick(Y, O), "open", kid=True) + sun_(80, -70, 14)
@sc("corn")
def _(): return S(ed(0, 0, 18, 50), "#F3D34A") + "".join(dot(x, y, 2.5, "#E0B32E") for x in (-8, 0, 8) for y in range(-40, 44, 10)) + S("M-18 30Q-40 -10 -24 -50Q-14 0 -4 46Z", "#7BC67E") + S("M18 30Q40 -10 24 -50Q14 0 4 46Z", "#7BC67E") + ln("M-60 60h120", 5, O) + "".join(ln(f"M{x} 54q4 -6 0 -12", 2, "#C9CED8") for x in (-40, 40))
@sc("mushroom")
def _(): return "".join(mushroom_(x, y, s_) for x, y, s_ in [(-20, 40, 1.4), (20, 50, 1)]) + fig(-80, GROUND, .8, "stand", pick(G, BLUE), "flat") + ln("M60 -40l30 30M90 -40l-30 30", 5, RED)
@sc("deer")
def _(): return deer_(20, GROUND, 1.2) + deer_(-60, GROUND, .8) + "".join(S(f"M{x} {y}q8 -8 12 4q-8 6 -12 -4Z", O) for x, y in [(70, -60), (-80, -70)]) + building(90, GROUND, 30, 60, "#C0392B", "")
@sc("fox")
def _(): return S(rd(-110, 10, 220, 30, 0), "#9AA1B0") + ln("M-80 25h20M-20 25h20M40 25h20", 3, C) + fox_(0, 30, 1.2) + lines_fast(-70, 0, 3, 18, 8) + tree(-90, -10, .6)
@sc("panda")
def _(): return panda_(0, GROUND, 1.1) + ln("M50 70V-80M70 70V-60", 5, "#7BC67E") + S("M50 -40q16 -10 26 0", "none") + "".join(S(f"M{x} {y}q12 -6 18 4q-12 4 -18 -4Z", "#7BC67E") for x, y in [(50, -60), (70, -30), (30, -10)])
@sc("penguin")
def _(): return S(f"M-110 {GROUND-20}H110V{GROUND}H-110Z", C) + "".join(penguin_(x, GROUND - 10, s_) for x, s_ in [(-50, 1.3), (10, 1.1), (60, .9)]) + S(rd(-110, -10, 220, 20, 0), "#9CC8F0") + bird(70, -70, .7, "#9AA1B0") + ln("M60 -86l20 30M80 -86l-20 30", 4, RED)
@sc("shark")
def _(): return S(rd(-110, -100, 220, 170, 6), "#5E9ED6") + shark_(10, -10, 1.2) + "".join(S(cd(x, y, 3), "#BFE0FF") for x, y in [(-80, -60), (-70, -40), (80, 30)]) + fig(-70, GROUND, .5, "point", pick(O, P), "open")
@sc("ant")
def _(): return "".join(ant_(x, 50, 1.5) for x in (-80, -40, 0)) + "".join(S(rd(x - 3, 40, 6, 6, 1), C) for x in (-80, -40, 0)) + S(blob(60, 40, 20, random.Random(66), .2), C) + S(rd(40, -10, 40, 50, 4), "#C9CED8")
@sc("passport")
def _(): return S(rd(-30, -60, 60, 84, 4), "#7A1E3A") + S(cd(0, -24, 14), "none") + f'<circle cx="0" cy="-24" r="14" fill="none" stroke="{Y}" stroke-width="3"/>' + suitcase_(70, GROUND, 1, pick(BLUE, G)) + fig(-80, GROUND, .7, "point", pick(G, BLUE), "open") + bubble(-70, -70, "!", 16)
@sc("suitcase")
def _(): return suitcase_(30, GROUND, 1.5, pick(RED, BLUE)) + fig(-40, GROUND, 1, "hold", pick(G, O), "sad") + sweat(-60, -60) + ln("M10 -10l-6 -10M50 -10l6 -10", 3)
@sc("flag")
def _(): return f'<rect x="-110" y="-100" width="220" height="170" fill="#DDEFFF"/>' + flag_(-20, GROUND, 1.1, pick(RED, BLUE)) + ln("M-100 -60q20 -10 40 0M-100 -30q20 -10 40 0", 3, "#9CC8F0")
@sc("marry")
def _(): return fig(-30, GROUND, 1, "stand", "#3A4256", "smile") + fig(30, GROUND, 1, "stand", C, "smile", pick(O, B), flip=True) + S("M14 -96Q30 -110 46 -96L50 -60H10Z", "#F4F4F4") + heart(0, -96, .6) + "".join(S(cd(x, y, 3), c) for x, y, c in [(-70, -70, P), (70, -80, Y), (-60, -40, BLUE)])
@sc("hate")
def _(): return "".join(fig(x, GROUND, .55, "stand", c, "flat") for x, c in [(-70, BLUE), (-40, G), (-10, P), (20, O)]) + fig(70, GROUND, .8, "stand", pick(RED, O), "sad", flip=True) + S(blob(76, -80, 12, random.Random(5), .1), "#C9CED8") + ln("M70 -84l12 -6M70 -76l12 6", 2.5, RED)
@sc("brush")
def _(): return fig(-10, GROUND, 1.1, "stand", pick(G, BLUE), "smile", kid=True) + toothbrush_(16, -56, .7, -10) + "".join(S(cd(x, y, 4), C) for x, y in [(30, -64), (36, -54)]) + crescent(70, -70, .5) + mirror_(-70, -30, .9)
@sc("comb")
def _(): return mirror_(50, -30, 1.4) + fig(-30, GROUND, 1.05, "stand", pick(P, O), "smile", pick(O, B)) + S(rd(-12, -94, 30, 8, 2), pick(BLUE, P)) + "".join(ln(f"M{x} -86v6", 1.5) for x in range(-10, 18, 4))
@sc("wipe")
def _(): return put("table", 0, GROUND - 52, 1) + S(rd(-10, -20, 30, 16, 4), "#9CC8F0") + "".join(sparkle(x, -30, 6, C) for x in (-50, 40)) + fig(-80, GROUND, .8, "give", pick(O, P), "smile") + ln("M-30 -24q20 -6 40 0", 2, "#9AA1B0")
@sc("squeeze")
def _(): return lemon(0, -20, 1.5) + "".join(drop(x, y, 4, "#F3D34A") for x, y in [(-10, 20), (6, 30), (0, 44)]) + S("M-20 50H20L16 70H-16Z", "#E4F2FF") + ln("M-40 -20h-14M40 -20h14", 4, "#FFE3C8")
@sc("stir")
def _(): return S(rd(-40, -10, 80, 50, 6), "#9AA1B0") + S(ed(0, -10, 40, 8), "#E8A87C") + ln("M10 -60L-4 -10", 5, "#B5794A") + ln("M-20 -14q20 10 40 0", 2.5, "#B5794A") + ln("M-30 -30q-6 -10 0 -20M30 -30q-6 -10 0 -20", 3, "#C9CED8") + ln("M-50 50H50", 6, O)
@sc("measure")
def _(): return S(rd(-100, -80, 200, 150, 0), "#F4E9C8") + ln("M-80 50H80", 6, "#FFE082") + "".join(ln(f"M{x} 46v8", 1.5) for x in range(-76, 80, 12)) + fig(-90, GROUND, .6, "give", pick(G, BLUE), "smile") + fig(90, GROUND, .6, "give", pick(O, P), "smile", flip=True) + arrow(-40, 20, 40, 20, pick(BLUE, P), 3) + arrow(40, 20, -40, 20, pick(BLUE, P), 3)
@sc("weigh")
def _(): return S(rd(-50, 30, 100, 30, 4), "#C9CED8") + S(cd(0, 45, 10), C) + ln("M0 45l6 -6", 2, RED) + put("bag", 0, -10, .4) + fig(80, GROUND, .6, "point", pick(G, BLUE), "open", flip=True)
@sc("bark")
def _(): return f'<rect x="-110" y="-100" width="220" height="170" fill="#2E3650"/>' + put("dog", 0, 20, .6) + ln("M40 -10l14 -8M42 4h16M40 18l14 8", 3, Y) + crescent(-70, -70, .5)
@sc("crawl")
def _(): return S(rd(-110, 40, 220, 30, 0), "#F4E9C8") + f'<g transform="rotate(-70 0 60)">' + fig(0, 60, .7, "walk", pick(Y, O), "open", kid=True) + "</g>" + ball(70, 50, 10) + lines_fast(-60, 30, 3, 14, 6)
@sc("hop")
def _(): return rabbit(10, 0, 1.1) + ln("M-80 60q20 -50 40 0", 2.5, "#9AA1B0") + ln("M-40 60q30 -70 60 -40", 2.5, "#9AA1B0") + S(f"M-110 {GROUND-6}H110V{GROUND}H-110Z", "#9EC79F")
@sc("spin")
def _(): return fig(0, GROUND, 1.05, "up", pick(P, RED), "smile", pick(O, B)) + S("M-40 30Q0 10 40 30Q0 60 -40 30Z", pick(P, RED)) + ln("M-60 -20a60 20 0 0 0 120 0", 3, "#9AA1B0")
@sc("bounce")
def _(): return ball(30, -60, 14) + ln("M-80 -40Q-50 70 -20 60Q0 -20 20 -40", 2.5, "#9AA1B0") + ln("M-30 64h20", 3) + S(f"M-110 {GROUND-6}H110V{GROUND}H-110Z", "#D9C49A")
@sc("kneel")
def _(): return fig(-30, GROUND, .9, "give", "#3A4256", "smile").replace('translate(', 'translate(', 1) + S(cd(0, -20, 8), "#C9CED8") + S(cd(0, -26, 4), "#9CC8F0") + fig(50, GROUND, 1, "stand", pick(P, RED), "open", pick(O, B), flip=True) + heart(20, -90, .6) if False else f'<g transform="translate(0 26)">' + fig(-30, GROUND - 26, .9, "give", "#3A4256", "smile") + "</g>" + S(rd(-6, -4, 14, 12, 2), RED) + S(cd(1, -8, 4), "#9CC8F0") + fig(50, GROUND, 1, "stand", pick(P, RED), "open", pick(O, B), flip=True) + heart(20, -90, .6)
@sc("lean")
def _(): return S(rd(10, -80, 70, 150, 4), "#B5794A") + dot(20, 0, 4) + f'<g transform="rotate(14 0 {GROUND})">' + fig(0, GROUND, 1, "stand", pick(O, P), "smile") + "</g>" + ln("M-80 -60l40 40M-40 -60l-40 40", 5, RED)
@sc("bend")
def _(): return fig(0, GROUND, 1.1, "sit", pick(G, BLUE), "open") + fig(80, GROUND, .6, "point", pick(O, P), "smile", flip=True)
@sc("shiver")
def _(): return "".join(snowflake(x, y, 7) for x, y in [(-80, -70), (70, -80), (90, -20), (-90, 0)]) + fig(0, GROUND, 1.1, "hold", pick(BLUE, "#9CC8F0"), "sad") + ln("M-40 -60l-8 4l8 4l-8 4M40 -60l8 4l-8 4l8 4", 2.5, "#5E9ED6")
@sc("blink")
def _(): return bigface(0, -10, 1.3, "smile") + ln("M-30 -20q10 6 20 0M10 -20q10 6 20 0", 4) + ln("M-30 -30l-6 -6M30 -30l6 -6", 2.5) + camera(80, 30, .8)
@sc("frown")
def _(): return bigface(0, -10, 1.3, "sad") + ln("M-36 -38l18 6M36 -38l-18 6", 4) + S(blob(70, -60, 14, random.Random(8), .15), "#C9CED8")
@sc("giggle")
def _(): return "".join(fig(x, GROUND, .8, "give", c, "smile", h, kid=True) for x, c, h in [(-40, pick(P, RED), pick(O, B)), (20, pick(Y, LAV), B)]) + ln("M-60 -70l-6 -6M-50 -76l0 -8M40 -76l6 -6M50 -70l8 -2", 2.5, O) + S(cd(-10, -50, 4), "#F4A6BD")
@sc("scream")
def _(): return fig(-30, GROUND, 1.05, "up", pick(P, O), "open", pick(O, B)) + ln("M-70 -90l-8 -6M-70 -76l-12 0M10 -90l8 -6M10 -76l12 0", 3, RED) + spider(60, -20, 1) if False else fig(-30, GROUND, 1.05, "up", pick(P, O), "open", pick(O, B)) + ln("M-70 -90l-8 -6M-70 -76l-12 0M10 -90l8 -6M10 -76l12 0", 3, RED) + ln("M60 -100V-30", 1.5) + S(cd(60, -24, 9), B) + ln("M50 -28l-10 -6M50 -22l-12 2M50 -16l-10 6M70 -28l10 -6M70 -22l12 2M70 -16l10 6", 2)
@sc("cough")
def _(): return fig(-20, GROUND, 1.05, "hold", pick(BLUE, G), "sad") + ln("M10 -60l12 -4M10 -50l14 0M10 -40l12 4", 2.5, "#9AA1B0") + bed_(70, GROUND, .5) + crescent(80, -70, .4)
@sc("snore")
def _(): return bed_(0, GROUND, 1.3) + PP(-36, 18, .5, "open") + zz(30, -30, 26) + zz(60, -60, 18)
@sc("imagine")
def _(): return fig(-50, GROUND, 1, "stand", pick(G, BLUE), "sleepy") + S(cd(-20, -80, 4), C) + S(cd(-6, -88, 6), C) + S(ed(50, -60, 50, 30), C) + bird(50, -60, 1, pick(BLUE, Y), True)
@sc("notice")
def _(): return S(rd(40, -60, 50, 40, 3), Y) + txt(65, -36, "!", 20) + ln("M65 -20V60", 4, "#9AA1B0") + fig(-30, GROUND, 1, "walk", pick(O, P), "flat") + phone(-10, -30, .5)
@sc("prefer")
def _(): return cup(-40, 20, 1.3, "#8B5A3C", True) + cup(40, 20, 1.3, "#E8A87C", True) + heart(40, -50, .7) + ln("M-60 -50l40 0", 4, "#C9CED8")
@sc("allow")
def _(): return S(rd(-50, -80, 100, 100, 50), C) + f'<circle cx="0" cy="-30" r="44" fill="none" stroke="{RED}" stroke-width="7"/>' + ln("M-30 -60L30 0", 7, RED) + put("dog", 0, -30, .3) + ln("M0 20V70", 4, "#9AA1B0")
@sc("refuse")
def _(): return fig(-40, GROUND, .8, "stand", pick(Y, O), "flat", kid=True) + plate(30, 0, 1) + carrot(20, -8, .6, 30) + S(cd(44, -6, 7), G) + ln("M-70 -60l-10 0M-10 -60l10 0", 3) + fig(80, GROUND, .8, "point", pick(P, O), "open", pick(O, B), flip=True)
@sc("apologize")
def _(): return f'<g transform="rotate(-20 -40 {GROUND})">' + fig(-40, GROUND, 1, "stand", "#3A4256", "sad") + "</g>" + wall_clock(-80, -70, .6, 30, 60) + fig(50, GROUND, 1, "stand", pick(O, P), "flat", flip=True) + sweat(-60, -50)
@sc("pretty")
def _(): return fig(0, GROUND, 1.1, "stand", pick(P, RED), "smile", pick(O, B)) + S("M-18 6L18 6L38 52H-38Z", pick(P, RED)) + "".join(sparkle(x, y, 8, Y) for x, y in [(-60, -60), (60, -40), (50, 20)])
@sc("handsome")
def _(): return fig(0, GROUND, 1.15, "stand", "#3A4256", "smile") + S("M-5 0l5 22l5 -22Z", RED) + S(rd(-14, -48, 28, 8, 2), Y) + "".join(S(f"M{x} -48l5 -10l5 10Z", Y) for x in (-14, -5, 4)) + sparkle(60, -60, 10, Y)
@sc("curious")
def _(): return box(30, GROUND, 1.3, "#D9A66B") + put("cat", -10, 0, .5) + bubble(-50, -70, "?", 18)
@sc("patient")
def _(): return "".join(fig(x, GROUND, .7, "stand", c, "smile" if x < -40 else "flat") for x, c in [(-70, pick(O, P)), (-30, G), (10, BLUE), (50, P)]) + wall_clock(80, -70, .6, 30, 150)
@sc("generous")
def _(): return fig(-40, GROUND, 1, "give", pick(G, BLUE), "smile") + "".join(S(rd(x, y, 24, 20, 3), c) for x, y, c in [(0, -10, RED), (20, 10, Y), (-6, 14, BLUE)]) + fig(60, GROUND, .7, "up", pick(Y, O), "open", kid=True, flip=True) + heart(20, -60, .5)
@sc("creative")
def _(): return S(rd(-30, -60, 100, 90, 3), C) + "".join(S(cd(x, y, r), c) for x, y, r, c in [(0, -30, 14, RED), (30, -10, 18, Y), (50, -40, 10, BLUE)]) + S("M-10 10L20 -20L40 10Z", G) + fig(-70, GROUND, .7, "point", pick(Y, O), "open", kid=True) + sparkle(-80, -60, 10, Y)
@sc("careless")
def _(): return S(rd(-30, -60, 80, 100, 3), C) + txt(10, -20, "2 + 2 = 5", 14) + ln("M-20 0l60 0", 2.5, "#9AA1B0") + ln("M34 -40l16 16M50 -40l-16 16", 4, RED) + fig(-80, GROUND, .8, "stand", pick(G, BLUE), "sad") + sweat(-100, -60)
@sc("foggy")
def _(): return f'<rect x="-110" y="-100" width="220" height="170" fill="#E4E6EB"/>' + tree(-60, GROUND - 40, .9).replace('fill="', 'opacity=".5" fill="', 1) + building(50, GROUND, 60, 110, "#D0D4DC", "") + "".join(f'<rect x="-110" y="{y}" width="220" height="18" rx="9" fill="#FFFFFF" opacity=".8"/>' for y in (-60, -20, 20)) + fig(-10, GROUND, .6, "walk", "#9AA1B0", "flat")
@sc("humid")
def _(): return sun_(70, -70, 20) + fig(-20, GROUND, 1.05, "stand", pick(O, Y), "sad") + sweat(-46, -70) + sweat(6, -76) + sweat(-30, -30) + "".join(ln(f"M{x} -40q6 -6 0 -12q-6 -6 0 -12", 2, "#9CC8F0") for x in (40, 60, 80))
@sc("freezing")
def _(): return f'<rect x="-110" y="-100" width="220" height="170" fill="#DDEFFF"/>' + "".join(snowflake(x, y, 8) for x, y in [(-80, -70), (-20, -90), (50, -80), (90, -30), (-90, 0)]) + fig(0, GROUND, 1.05, "hold", pick(BLUE, G), "sad") + S(rd(-20, -3, 40, 12, 6), RED) + ln("M-40 -20l-8 0M40 -20l8 0", 3, "#5E9ED6") + S(f"M-110 {GROUND-10}H110V{GROUND}H-110Z", C)
@sc("shallow")
def _(): return S(rd(-110, 30, 220, 40, 0), "#BFE0FF") + fig(-20, GROUND, .9, "stand", pick(Y, O), "smile", kid=True) + ln("M-110 30h220", 2.5, "#5E9ED6") + S(rd(-110, 60, 220, 10, 0), "#F3E2B3") + duck_(60, 30, .8)
@sc("steep")
def _(): return S("M-110 70L60 -80L110 -80V70Z", "#B5794A") + fig(-30, 10, .7, "walk", pick(G, BLUE), "open") + sweat(-10, -60) + tree(80, -80, .5)
@sc("fancy")
def _(): return f'<rect x="-110" y="-100" width="220" height="170" fill="#3A2E3E"/>' + put("table", 0, GROUND - 52, 1) + S(rd(-60, -22, 120, 10, 2), C) + candle(0, -22, 1.2) + "".join(S(f"M{x} -40v14h-8v-14", "#E4F2FF") for x in (-30, 40)) + "".join(S(cd(x, -80, 10), "#F3D34A") for x in (-60, 60))
@sc("cozy")
def _(): return S(rd(-110, -100, 220, 170, 0), "#FDE6C8") + sofa(-10, 40, .8) + cup(60, 30, .7, pick(O, RED), True) + lamp_(-80, GROUND, .8) + S(rd(10, -60, 50, 40, 3), "#9CC8F0") + "".join(snowflake(x, -40, 5) for x in (24, 44))
@sc("tidy")
def _(): return bed_(-40, GROUND, .8) + shelf(60, GROUND, .6) + S(rd(-110, 50, 220, 20, 0), "#E8D7B5") + sparkle(0, -60, 10, Y) + sparkle(-80, -40, 8, Y)
@sc("dizzy")
def _(): return fig(0, GROUND, 1.05, "stand", pick(G, BLUE), "sleepy") + ln("M-30 -100a30 10 0 1 0 60 0a30 10 0 1 0 -60 0", 2.5, "#9AA1B0") + "".join(S(f"M{x} {y}l3 -8l3 8l-8 -5h10Z", Y) for x, y in [(-30, -104), (24, -96)])
@sc("awful")
def _(): return f'<rect x="-110" y="-100" width="220" height="170" fill="#596173"/>' + cloud(0, -60, 1.4, "#3A4256") + "".join(ln(f"M{x} -20l-10 30", 3, "#9CC8F0") for x in (-60, -30, 0, 30, 60)) + fig(-30, GROUND, .9, "stand", pick(O, P), "sad") + umbrella(-30, -10, .5)
@sc("sore")
def _(): return S(f"M-110 {GROUND-6}H110V{GROUND}H-110Z", "#D9C49A") + fig(0, GROUND, 1.05, "sit", pick(RED, O), "sad") + ln("M20 30l10 -6M24 44l12 0M20 56l10 6", 3, RED) + sweat(-30, -60)
@sc("excellent")
def _(): return S(rd(-40, -70, 80, 100, 3), C) + txt(0, -20, "A+", 32, RED) + f'<circle cx="0" cy="-26" r="30" fill="none" stroke="{RED}" stroke-width="4"/>' + fig(-90, GROUND, .55, "up", pick(Y, O), "open", kid=True) + sparkle(70, -60, 10, Y)
@sc("loose")
def _(): return fig(0, GROUND, 1.1, "up", pick(Y, O), "open", kid=True) + S("M-30 28H30L40 72H-40Z", "#5E7FB8") + ln("M0 34V72", 2, "#3A4256") + ln("M-60 -10l-10 -6M60 -10l10 -6", 2.5)
@sc("actually")
def _(): return fig(-40, GROUND, 1, "point", pick(G, BLUE), "smile") + bubble(-20, -88, "…", 16) + fig(50, GROUND, .9, "stand", pick(O, P), "open", pick(O, B), flip=True) + put("mountain", 70, -70, .2) + ln("M50 -90l40 40M90 -90l-40 40", 3, RED)
@sc("especially")
def _(): return "".join(c_ for c_ in [banana(-60, 30, 1, -10), lemon(-20, 30, .8), grapes_(10, 26, .8)]) + S(cd(60, 20, 22), RED) + S(ed(66, -4, 8, 4), G) + heart(60, -40, .7) + sparkle(90, -10, 8, Y)
@sc("somewhere")
def _(): return S(rd(-110, -100, 220, 170, 0), "#FDE6C8") + sofa(0, 40, .8) + fig(-70, GROUND, .8, "stand", pick(G, BLUE), "open") + bubble(-60, -80, "?", 18) + key_(40, 34, .6) + shelf(80, GROUND, .4)
@sc("nowhere")
def _(): return "".join(fig(x, GROUND, .5, "sit", c, "flat") for x, c in [(-70, BLUE), (-46, G), (-22, P), (2, O), (26, Y)]) + S(rd(-90, 30, 140, 10, 2), "#B5794A") + fig(80, GROUND, .8, "stand", pick(RED, O), "sad", flip=True) + bubble(70, -70, "?", 16)
@sc("anyway")
def _(): return cloud(-10, -60, 1.2, "#9AA1B0") + "".join(drop(x, -10, 5, "#9CC8F0") for x in (-60, -30, 0, 30, 60)) + fig(-20, GROUND, .9, "walk", pick(Y, O), "smile") + umbrella(-20, -10, .5) + fig(40, GROUND, .7, "walk", pick(G, BLUE), "smile", kid=True)
@sc("instead")
def _(): return cup(-50, 20, 1.2, "#E8A87C", True) + ln("M-80 -20l60 60M-20 -20l-60 60", 4, RED) + arrow(-10, 20, 20, 20, pick(BLUE, P), 3) + cup(60, 20, 1.2, "#8B5A3C", True) + heart(60, -40, .5)
@sc("outdoors")
def _(): return S(f"M-110 {GROUND-14}H110V{GROUND}H-110Z", "#7BC67E") + S(rd(-60, 30, 120, 30, 3), "#F4A6BD") + "".join(fig(x, GROUND - 14, .55, "sit", c, "smile") for x, c in [(-50, BLUE), (40, O)]) + S(rd(-20, 20, 30, 16, 4), pick(Y, G)) + tree(-90, GROUND - 60, .7) + sun_(80, -70, 14)
@sc("overnight")
def _(): return f'<rect x="-110" y="-100" width="220" height="170" fill="#2E3650"/>' + S(f"M-110 {GROUND-20}H110V{GROUND}H-110Z", C) + put("house", 0, 0, .4) + "".join(snowflake(x, y, 6) for x, y in [(-80, -70), (-30, -90), (40, -80), (80, -50), (-90, -20)]) + crescent(70, -80, .4)
@sc("apart")
def _(): return mini_house(-80, GROUND, .8, "#FDE6C8", RED) if False else put("house", -70, 0, .3) + put("house", 70, 0, .3) + fig(-70, GROUND, .5, "wave", pick(O, P), "smile") + fig(70, GROUND, .5, "wave", pick(G, BLUE), "smile", flip=True) + ln("M-30 30H30", 3, "#9AA1B0") + arrow(-10, 30, -30, 30, "#9AA1B0", 2) + arrow(10, 30, 30, 30, "#9AA1B0", 2)
@sc("aloud")
def _(): return fig(-30, GROUND, 1.05, "hold", pick(Y, O), "open", kid=True) + put("book", -6, -20, .22) + note(30, -70, 18, pick(BLUE, P)) + ln("M30 -40l14 -6M30 -28h16", 3) + fig(80, GROUND, .6, "stand", pick(P, O), "smile", pick(O, B), flip=True)


# ---------- 追加の100語(9回目)の例文の絵 ----------
def kettle_(x, y, s=1):
    return S(f"M{f(x-26*s)} {f(y)}Q{f(x-30*s)} {f(y-40*s)} {f(x)} {f(y-40*s)}Q{f(x+30*s)} {f(y-40*s)} {f(x+26*s)} {f(y)}Z", "#C9CED8") + ln(f"M{f(x+24*s)} {f(y-20*s)}l{f(18*s)} {f(-14*s)}", 6 * s, "#C9CED8") + ln(f"M{f(x-16*s)} {f(y-40*s)}Q{f(x)} {f(y-62*s)} {f(x+16*s)} {f(y-40*s)}", 4, B)


def castle_(x, y, s=1, col="#D7DCE4"):
    o = S(rd(x - 50 * s, y - 60 * s, 100 * s, 60 * s, 0), col)
    for dx in (-50, 26):
        o += S(rd(x + dx * s, y - 90 * s, 24 * s, 90 * s, 0), col) + S(f"M{f(x+dx*s-4*s)} {f(y-90*s)}L{f(x+dx*s+12*s)} {f(y-112*s)}L{f(x+dx*s+28*s)} {f(y-90*s)}Z", RED)
    return o + S(f"M{f(x-12*s)} {f(y)}V{f(y-24*s)}Q{f(x)} {f(y-36*s)} {f(x+12*s)} {f(y-24*s)}V{f(y)}Z", "#8B5A3C") + "".join(S(rd(x + dx * s, y - 70 * s, 10 * s, 6 * s, 0), col) for dx in (-26, -10, 6))


def goat_(x, y, s=1):
    c = "#F2EFE8"
    o = "".join(S(rd(x + dx * s, y - 22 * s, 6 * s, 22 * s, 2), c) for dx in (-18, -8, 8, 16))
    o += S(ed(x, y - 28 * s, 26 * s, 12 * s), c) + S(ed(x - 28 * s, y - 42 * s, 10 * s, 12 * s), c)
    return o + ln(f"M{f(x-32*s)} {f(y-52*s)}q-4 -10 4 -12M{f(x-24*s)} {f(y-52*s)}q4 -10 10 -8", 2.5, "#9AA1B0") + dot(x - 30 * s, y - 44 * s, 1.6 * s) + S(f"M{f(x-30*s)} {f(y-30*s)}l2 8l2 -8Z", "#9AA1B0")


def squirrel_(x, y, s=1):
    c = "#C0703A"
    return S(f"M{f(x+10*s)} {f(y)}Q{f(x+44*s)} {f(y-10*s)} {f(x+30*s)} {f(y-50*s)}Q{f(x+20*s)} {f(y-30*s)} {f(x+6*s)} {f(y-14*s)}Z", c) + S(ed(x, y - 14 * s, 13 * s, 16 * s), c) + S(cd(x - 4 * s, y - 34 * s, 10 * s), c) + S(f"M{f(x-8*s)} {f(y-42*s)}l-2 -8l6 4Z", c) + dot(x - 8 * s, y - 36 * s, 1.8 * s) + S(ed(x - 12 * s, y - 16 * s, 6 * s, 5 * s), "#8B5A3C")


def kangaroo_(x, y, s=1):
    c = "#C68B59"
    return S(f"M{f(x+10*s)} {f(y-10*s)}Q{f(x+50*s)} {f(y)} {f(x+60*s)} {f(y+2*s)}Q{f(x+40*s)} {f(y-14*s)} {f(x+14*s)} {f(y-24*s)}Z", c) + S(ed(x, y - 30 * s, 20 * s, 30 * s), c) + S(ed(x - 4 * s, y, 18 * s, 5 * s), c) + S(ed(x - 12 * s, y - 66 * s, 12 * s, 10 * s), c) + S(ed(x - 6 * s, y - 80 * s, 4 * s, 10 * s), c) + dot(x - 14 * s, y - 68 * s, 1.8 * s) + S(ed(x - 2 * s, y - 26 * s, 9 * s, 8 * s), "#E0B37B")


def dolphin_(x, y, s=1, rot=-30):
    c = "#7FA7D6"
    return f'<g transform="translate({f(x)} {f(y)}) rotate({rot}) scale({s})">' + S("M-50 0Q-20 -24 30 -10Q46 -4 54 0Q40 8 30 6Q-10 18 -50 0Z", c) + S("M0 -16L8 -32L16 -14Z", c) + S("M-48 0L-64 -12L-60 8Z", c) + dot(34, -4, 2) + "</g>"


def octopus_(x, y, s=1):
    c = "#E8736B"
    o = "".join(ln(f"M{f(x+dx*s)} {f(y-10*s)}q{f(dx*0.4*s)} {f(20*s)} {f(dx*0.8*s)} {f(24*s)}", 6 * s, c) for dx in (-24, -16, -8, 0, 8, 16, 24, 30))
    return o + S(ed(x, y - 30 * s, 28 * s, 26 * s), c) + dot(x - 10 * s, y - 30 * s, 2.5 * s) + dot(x + 10 * s, y - 30 * s, 2.5 * s)


def crab_(x, y, s=1):
    c = "#E4572E"
    o = "".join(ln(f"M{f(x+d*16*s)} {f(y-6*s)}l{f(d*10*s)} {f(8*s)}M{f(x+d*12*s)} {f(y-2*s)}l{f(d*8*s)} {f(10*s)}", 3, c) for d in (-1, 1))
    o += S(ed(x, y - 10 * s, 22 * s, 13 * s), c) + "".join(S(cd(x + d * 30 * s, y - 30 * s, 8 * s), c) + ln(f"M{f(x+d*18*s)} {f(y-16*s)}L{f(x+d*28*s)} {f(y-24*s)}", 3, c) for d in (-1, 1))
    return o + ln(f"M{f(x-6*s)} {f(y-22*s)}v-6M{f(x+6*s)} {f(y-22*s)}v-6", 2) + dot(x - 6 * s, y - 30 * s, 2.5 * s) + dot(x + 6 * s, y - 30 * s, 2.5 * s)


def camel_(x, y, s=1):
    c = "#D9A66B"
    o = "".join(S(rd(x + dx * s, y - 34 * s, 6 * s, 34 * s, 2), c) for dx in (-24, -12, 12, 22))
    o += S(f"M{f(x-30*s)} {f(y-30*s)}Q{f(x-24*s)} {f(y-70*s)} {f(x-6*s)} {f(y-46*s)}Q{f(x+8*s)} {f(y-72*s)} {f(x+30*s)} {f(y-30*s)}Z", c)
    return o + S(f"M{f(x-28*s)} {f(y-40*s)}Q{f(x-50*s)} {f(y-50*s)} {f(x-46*s)} {f(y-72*s)}L{f(x-36*s)} {f(y-70*s)}Q{f(x-38*s)} {f(y-54*s)} {f(x-22*s)} {f(y-48*s)}Z", c) + S(ed(x - 48 * s, y - 72 * s, 10 * s, 6 * s), c) + dot(x - 48 * s, y - 74 * s, 1.6 * s)


def robot_(x, y, s=1):
    g = "#B8C0CC"
    return S(rd(x - 20 * s, y - 50 * s, 40 * s, 40 * s, 6), g) + S(rd(x - 16 * s, y - 84 * s, 32 * s, 28 * s, 6), g) + S(cd(x - 7 * s, y - 70 * s, 4 * s), "#5BC0EB") + S(cd(x + 7 * s, y - 70 * s, 4 * s), "#5BC0EB") + ln(f"M{f(x)} {f(y-84*s)}v-10", 3) + S(cd(x, y - 96 * s, 4 * s), RED) + "".join(S(cd(x + d * 12 * s, y - 6 * s, 7 * s), "#3A4256") for d in (-1, 1)) + S(rd(x - 10 * s, y - 40 * s, 20 * s, 10 * s, 2), "#5BC0EB")


def rocket_(x, y, s=1, rot=30):
    return f'<g transform="translate({f(x)} {f(y)}) rotate({rot}) scale({s})">' + S("M-14 30V-20Q0 -50 14 -20V30Z", C) + S("M-14 10L-26 34H-14Z", RED) + S("M14 10L26 34H14Z", RED) + S(cd(0, -10, 6), "#9CC8F0") + S("M-8 30Q0 56 8 30Z", O) + "</g>"


def crown_(x, y, s=1):
    return S(f"M{f(x-26*s)} {f(y)}V{f(y-26*s)}L{f(x-13*s)} {f(y-12*s)}L{f(x)} {f(y-32*s)}L{f(x+13*s)} {f(y-12*s)}L{f(x+26*s)} {f(y-26*s)}V{f(y)}Z", "#F3C64A") + "".join(S(cd(x + d * s, y - 8 * s, 3 * s), c) for d, c in ((-14, RED), (0, BLUE), (14, G)))


def vase_(x, y, s=1, col=None):
    col = col or pick(BLUE, "#5E9ED6")
    return S(f"M{f(x-10*s)} {f(y-50*s)}H{f(x+10*s)}Q{f(x+6*s)} {f(y-36*s)} {f(x+18*s)} {f(y-20*s)}Q{f(x+20*s)} {f(y)} {f(x)} {f(y)}Q{f(x-20*s)} {f(y)} {f(x-18*s)} {f(y-20*s)}Q{f(x-6*s)} {f(y-36*s)} {f(x-10*s)} {f(y-50*s)}Z", col)


def colorcard(col, other):
    """色の例文: その色のものを大きく見せる"""
    return other


@sc("elbow")
def _(): return put("table", 20, GROUND - 52, 1) + fig(-40, GROUND, 1, "sit", pick(G, BLUE), "sad") + ln("M-14 -14l-10 -10M-8 -8h-14M-14 0l-10 8", 2.5, RED) + txt(-60, -70, "!", 22)
@sc("tongue")
def _(): return put("dog", 0, 20, .7) + S("M-10 44q10 30 20 0Z", "#F48C9B") + sparkle(60, -50, 8, Y)
@sc("toe")
def _(): return S(ed(-10, 40, 50, 18), "#FFE3C8") + "".join(S(cd(x, y, r), "#FFE3C8") for x, y, r in [(36, 26, 9), (40, 42, 7), (38, 54, 6)]) + ln("M50 10l10 -8M54 26l14 -2M52 40l12 6", 3, RED) + S(rd(28, 16, 14, 10, 3), "#F4F4F4")
@sc("stairs")
def _(): return "".join(S(rd(-80 + i * 24, GROUND - 16 - i * 16, 24, 16 + i * 16, 0), "#D9A66B") for i in range(6)) + fig(10, GROUND - 48, .6, "walk", pick(O, P), "open") + txt(-70, -50, "!", 24) + ln("M60 -100V0", 4, "#8B5A3C")
@sc("balcony")
def _(): return building(0, GROUND, 160, 170, "#F4E9C8", "") + S(rd(-50, -10, 100, 40, 0), "#9CC8F0") + ln("M-60 30H60M-60 10H60", 3, "#9AA1B0") + "".join(ln(f"M{x} 10v20", 2, "#9AA1B0") for x in range(-56, 60, 12)) + ln("M-40 -10H40", 2) + shirt(-20, 4, .4) + S(rd(10, -6, 16, 20, 2), pick(P, BLUE))
@sc("carpet")
def _(): return S("M-80 60L-60 20H60L80 60Z", pick(RED, "#9B7FD1")) + ln("M-66 52L-50 28H50L66 52Z", 2.5, Y) + put("cat", 0, 30, .4) + zz(40, -20, 14)
@sc("vase")
def _(): return put("table", 0, GROUND - 52, .9) + vase_(0, -16, 1.2) + "".join(ln(f"M{x0} -76L{x} -110", 2.5, G) + S(cd(x, -112, 9), c) for x0, x, c in [(0, -20, RED), (0, 0, Y), (0, 22, P)])
@sc("bowl")
def _(): return bowl(0, 30, 2, "#5E7FB8") + "".join(S(cd(x, y, 12), C) for x, y in [(-24, 0), (0, -8), (24, 0), (-10, 6), (12, 6)]) + ln("M40 -40L10 0M48 -36L18 2", 3, "#B5794A")
@sc("kettle")
def _(): return kettle_(0, 20, 1.6) + ln("M60 -30q10 -14 0 -28q-10 -14 0 -28", 3, "#C9CED8") + ln("M-50 30H50", 6, O)
@sc("pan")
def _(): return S(ed(0, 10, 54, 14), "#3A4256") + ln("M54 10h50", 7) + ln("M-30 60H30", 6, O) + "".join(ln(f"M{x} -10q-6 -10 0 -20", 2.5, "#C9CED8") for x in (-20, 0, 20)) + fig(-90, GROUND, .55, "point", pick(G, BLUE), "smile")
@sc("castle")
def _(): return castle_(0, GROUND, 1.1) + flag_(-38, -52, .3, RED) + cloud(70, -80, .5, C)
@sc("tower")
def _(): return f'<rect x="-110" y="-100" width="220" height="170" fill="#DDEFFF"/>' + S("M-14 70L-6 -80H6L14 70Z", RED) + S(rd(-20, -40, 40, 16, 4), C) + ln("M0 -80V-100", 3) + "".join(building(x, GROUND, 30, h, "#C9CED8", "") for x, h in [(-80, 60), (-50, 40), (50, 50), (85, 70)])
@sc("temple")
def _(): return S("M-90 -30L0 -70L90 -30Z", "#5E4A3A") + S(rd(-70, -30, 140, 90, 0), "#C0392B") + S(rd(-60, -20, 120, 80, 0), "#E8D7B5") + S(rd(-20, 0, 40, 60, 0), "#8B5A3C") + S(f"M-110 {GROUND-6}H110V{GROUND}H-110Z", "#C9CED8") + "".join(S(f"M{x} -80q10 -8 14 4q-10 6 -14 -4Z", O) for x in (-80, 70))
@sc("factory")
def _(): return S("M-90 70V-10L-50 -40V-10L-10 -40V-10L30 -40V70Z", "#B8C0CC") + S(rd(40, -90, 20, 160, 0), "#9AA1B0") + "".join(S(cd(x, y, r), "#D7DCE4") for x, y, r in [(50, -100, 8), (60, -114, 10)]) + put("car", 70, 50, .3) + "".join(S(rd(x, 10, 20, 16, 2), "#9CC8F0") for x in (-80, -40, 0))
@sc("farm")
def _(): return S(f"M-110 {GROUND-30}H110V{GROUND}H-110Z", "#9EC79F") + S("M-90 40V-10L-60 -40L-30 -10V40Z", RED) + S(rd(-70, 10, 20, 30, 0), C) + cow(30, 50, .6) + chicken_(80, 60, .6) + fig(0, GROUND, .6, "wave", pick(G, BLUE), "smile")
@sc("stadium")
def _(): return S("M-110 -40Q0 -80 110 -40V40H-110Z", "#C9CED8") + "".join(dot(x, y, 3, c) for x in range(-100, 104, 10) for y, c in [(-44, RED), (-30, BLUE), (-16, Y)]) + S("M-110 20H110V70H-110Z", "#7BC67E") + ln("M0 20V70", 2.5, C) + S(cd(0, 45, 12), "none")
@sc("desert")
def _(): return f'<rect x="-110" y="-100" width="220" height="170" fill="#FFF3B0"/>' + S("M-110 70Q-60 0 0 30Q60 -10 110 40V70Z", "#E8CF94") + sun_(60, -60, 26) + S("M-50 30V-10M-50 0h-10V-14M-50 -6h10V-20", "none") + ln("M-50 34V-14M-50 4h-12V-10M-50 -4h12V-18", 9, "#6FA86F")
@sc("volcano")
def _(): return S("M-100 70L-30 -40H30L100 70Z", "#8C6A55") + S("M-30 -40L-20 -20L-6 -34L6 -18L20 -34L30 -40Z", O) + "".join(S(cd(x, y, r), "#9AA1B0") for x, y, r in [(-6, -60, 12), (10, -76, 16), (-10, -94, 14)]) + S("M-40 -40Q-60 -70 -46 -80", "none")
@sc("pond")
def _(): return S(f"M-110 {GROUND-40}H110V{GROUND}H-110Z", "#9EC79F") + pond(0, 40, 80, 22) + fish(-20, 40, .5) + fish(30, 44, .4) + S(ed(-50, 30, 12, 5), "#6FBF73") + tree(-90, GROUND - 60, .6)
@sc("puddle")
def _(): return cloud(0, -80, .9, "#C9CED8") + S(ed(0, 56, 60, 12), "#9CC8F0") + fig(0, 56, .8, "up", pick(Y, O), "open", kid=True) + "".join(drop(x, y, 5, "#9CC8F0") for x, y in [(-50, 30), (-40, 10), (44, 20), (56, 4)]) + S(rd(-20, 46, 14, 10, 3), Y) + S(rd(6, 46, 14, 10, 3), Y)
@sc("branch")
def _(): return ln("M-110 -10Q-20 -20 60 -40", 8, "#8B5A3C") + "".join(S(f"M{x} {y}q10 -10 18 2q-10 8 -18 -2Z", "#7BC67E") for x, y in [(-60, -20), (20, -40), (50, -50), (-20, -10)]) + bird(10, -48, 1, pick(BLUE, RED))
@sc("seed")
def _(): return S(f"M-110 {GROUND-16}H110V{GROUND}H-110Z", "#B5794A") + fig(-40, GROUND, .9, "give", pick(G, BLUE), "smile") + "".join(S(ed(x, GROUND - 20, 3, 4), "#5E3B22") for x in (0, 20, 40, 60, 80)) + ln("M0 -20v30M20 -20v30", 1.2, "#9AA1B0")
@sc("pancake")
def _(): return plate(0, 40, 1.6) + "".join(S(ed(0, y, 44, 9), "#E0B37B") for y in (30, 20, 10, 0)) + S(rd(-10, -14, 20, 10, 3), "#FFE082") + ln("M-20 -6q10 20 0 40", 4, "#B5652B") + fig(-90, GROUND, .5, "hold", pick(O, P), "smile")
@sc("curry")
def _(): return plate(0, 30, 1.8) + S("M-50 26Q-50 6 0 6Q10 26 0 40Q-40 44 -50 26Z", C) + S("M0 6Q50 6 50 26Q40 44 0 40Q10 26 0 6Z", "#C0702A") + "".join(S(rd(x, y, 8, 8, 2), c) for x, y, c in [(14, 16, O), (30, 24, "#F3E2B3"), (20, 30, O)]) + sweat(70, -30) + spoon_(70, 10, 1, 30)
@sc("sushi")
def _(): return S(rd(-80, 20, 160, 20, 4), "#B5794A") + "".join(S(ed(x, 14, 16, 8), C) + S(ed(x, 8, 18, 6), c) for x, c in [(-50, "#F28B6E"), (-10, "#E4572E"), (30, "#F3D34A")]) + S(rd(54, 0, 20, 14, 3), "#2E3650") + ln("M70 -50L30 -10M78 -46L38 -6", 3, "#B5794A")
@sc("jam")
def _(): return S(rd(-60, -20, 50, 60, 8), RED) + S(rd(-64, -30, 58, 14, 4), C) + strawberry_(-36, 16, .8) + loaf(40, 30, .8) + S(ed(40, 12, 18, 5), RED) + knife(10, -20, .8, 30)
@sc("cereal")
def _(): return bowl(0, 30, 2, C) + "".join(S(cd(x, y, 5), "#E0B37B") for x, y in [(-24, 4), (-12, 0), (0, 6), (14, 0), (26, 4), (-6, -4), (8, -6)]) + carton(70, 0, .8) + spoon_(-50, -10, 1, -30)
@sc("pie")
def _(): return S(ed(0, 30, 56, 18), "#E0B37B") + S(ed(0, 26, 48, 14), "#F4D9A0") + ln("M-30 20l60 0M-20 12l40 24M20 12l-40 24", 3, "#C68B59") + fig(-80, GROUND, .8, "give", pick(P, LAV), "smile", "#D7DCE4") + ln("M-14 -10q-6 -10 0 -20M10 -10q-6 -10 0 -20", 3, "#C9CED8")
@sc("pepper")
def _(): return S(rd(-30, -40, 24, 50, 6), "#3A4256") + S(rd(10, -40, 24, 50, 6), C) + "".join(dot(x, y, 2, B) for x, y in [(-20, 20), (-14, 30), (-24, 36)]) + bowl(0, 60, 1.4, pick(O, Y))
@sc("goat")
def _(): return S(f"M-110 {GROUND-20}H110V{GROUND}H-110Z", "#9EC79F") + goat_(0, GROUND - 6, 1.5) + "".join(ln(f"M{x} {GROUND-20}v-10", 2, G) for x in (-60, -50, -40))
@sc("squirrel")
def _(): return ln("M-110 50Q-20 40 80 20", 8, "#8B5A3C") + squirrel_(0, 40, 1.5) + S(ed(-20, 14, 6, 7), "#8B5A3C") + tree(-90, -10, .4)
@sc("kangaroo")
def _(): return f'<rect x="-110" y="-100" width="220" height="170" fill="#FDE6C8"/>' + S(f"M-110 {GROUND-14}H110V{GROUND}H-110Z", "#E0A458") + kangaroo_(-10, GROUND - 14, 1.3) + sun_(70, -60, 18)
@sc("dolphin")
def _(): return sea(-110, 110, 30) + dolphin_(0, -20, 1.4, -30) + "".join(drop(x, y, 4, "#9CC8F0") for x, y in [(-40, 10), (40, 0), (50, 16)])
@sc("octopus")
def _(): return S(rd(-110, -100, 220, 170, 6), "#5E9ED6") + octopus_(0, 40, 1.6) + "".join(S(cd(x, y, 3), "#BFE0FF") for x, y in [(-80, -60), (70, -40), (80, -70)])
@sc("crab")
def _(): return S(f"M-110 {GROUND-30}H110V{GROUND}H-110Z", "#F3E2B3") + S(rd(-110, -10, 220, 50, 0), "#9CC8F0") + crab_(0, 50, 1.4) + lines_fast(-60, 40, 3, 14, 6)
@sc("camel")
def _(): return f'<rect x="-110" y="-100" width="220" height="170" fill="#FFF3B0"/>' + S("M-110 70Q-40 30 20 50Q70 30 110 50V70Z", "#E8CF94") + camel_(10, 60, 1.3) + fig(4, -8, .5, "sit", pick(BLUE, G), "smile") + sun_(-70, -70, 16)
@sc("robot")
def _(): return S(f"M-110 {GROUND-10}H110V{GROUND}H-110Z", "#D9A66B") + robot_(0, GROUND - 10, 1.2) + "".join(sparkle(x, 50, 6, C) for x in (-60, 60)) + ln("M-40 56h-30", 3, "#9AA1B0")
@sc("rocket")
def _(): return f'<rect x="-110" y="-100" width="220" height="170" fill="#1F2433"/>' + rocket_(0, -10, 1.6, 30) + "".join(S(cd(x, y, 2.5), Y) for x, y in [(-80, -70), (60, -80), (80, 20), (-60, 30)]) + S(cd(-70, -50, 12), "#9CC8F0")
@sc("coin")
def _(): return S(rd(-110, 40, 220, 30, 0), "#9AA1B0") + coin(0, 40, 16, Y) + sparkle(20, 10, 8, Y) + fig(-60, GROUND, .9, "point", pick(O, P), "open")
@sc("crown")
def _(): return fig(0, GROUND, 1.1, "stand", "#8E3B5C", "smile") + crown_(0, -42, 1) + S("M-26 0H26L40 70H-40Z", "#C0392B") + sparkle(60, -60, 10, Y)
@sc("sigh")
def _(): return fig(-20, GROUND, 1.05, "stand", pick(BLUE, G), "sleepy") + ln("M6 -14q20 -6 30 4q10 10 26 2", 2.5, "#9AA1B0") + S(blob(-24, -86, 12, random.Random(3), .1), "#C9CED8")
@sc("whistle")
def _(): return fig(-20, GROUND, 1.05, "hold", pick(O, P), "smile") + S(cd(-6, -12, 3), B) + note(30, -40, 18, pick(BLUE, P)) + note(60, -70, 14, pick(G, P)) + box(60, GROUND, .8, "#D9A66B")
@sc("hum")
def _(): return fig(-30, GROUND, 1.05, "give", pick(P, O), "sleepy", pick(O, B)) + S(rd(0, -10, 50, 26, 6), "#9AA1B0") + note(-60, -80, 16, pick(BLUE, P)) + note(-80, -60, 12, pick(G, P)) + ln("M20 -20q-6 -10 0 -20", 3, "#C9CED8")
@sc("tickle")
def _(): return fig(-20, GROUND, .9, "up", pick(Y, O), "open", kid=True) + fig(50, GROUND, 1, "give", pick(G, BLUE), "smile", flip=True) + ln("M-50 -10l-8 -4M-46 4l-10 0M14 -10l8 -4", 2.5, O) + txt(-20, -90, "!!", 18)
@sc("pinch")
def _(): return fig(-20, GROUND, 1.05, "stand", pick(G, BLUE), "open") + S(ed(10, -22, 6, 5), "#F48C9B") + ln("M30 -30l10 -6M32 -20h12", 2.5, RED) + S(ed(60, -60, 40, 24), C) + fig(60, -40, .35, "stand", pick(O, P), "smile") + S(cd(30, -80, 3), C)
@sc("scratch")
def _(): return put("cat", -30, 10, .55) + S(ed(50, 10, 26, 14), "#FFE3C8") + ln("M36 0l20 14M40 -6l20 14M44 -12l20 14", 2.5, RED) + txt(70, -40, "!", 24)
@sc("rub")
def _(): return fig(0, GROUND, 1.1, "up", pick(O, Y), "sleepy") + ln("M-14 -30l-8 -4M14 -30l8 -4", 2.5, RED) + bubble(60, -80, "!", 18)
@sc("pat")
def _(): return fig(-30, GROUND, 1, "give", pick(G, BLUE), "smile") + fig(30, GROUND, 1, "stand", pick(O, P), "smile", flip=True) + ln("M2 -24l-6 -8M10 -30l-2 -10", 2.5, O) + heart(30, -90, .4)
@sc("pet")
def _(): return put("dog", 30, 20, .6) + fig(-50, GROUND, .9, "give", pick(Y, O), "smile", kid=True) + heart(30, -50, .5) + bubble(-40, -80, "?", 14)
@sc("splash")
def _(): return S(rd(-110, 0, 220, 70, 0), "#9CC8F0") + ln("M-110 0h220", 3, "#5E9ED6") + "".join(fig(x, 30, .6, "up", c, "open", kid=True) for x, c in [(-40, pick(RED, O)), (30, pick(BLUE, G))]) + "".join(drop(x, y, 5, "#5E9ED6") for x, y in [(-70, -30), (-10, -40), (60, -30), (0, -10), (-60, -6)])
@sc("soak")
def _(): return cloud(0, -80, 1.2, "#9AA1B0") + "".join(ln(f"M{x} -50l-6 18", 2.5, "#9CC8F0") for x in range(-80, 90, 20)) + fig(0, GROUND, 1.05, "stand", pick(BLUE, G), "sad") + "".join(drop(x, y, 4, "#5E9ED6") for x, y in [(-30, -30), (30, -20), (-20, 30), (26, 40)])
@sc("sink")
def _(): return S(rd(-110, -40, 220, 110, 0), "#9CC8F0") + ln("M-110 -40h220", 3, "#5E9ED6") + S(ed(0, 50, 16, 10), "#9AA1B0") + arrow(0, -20, 0, 30, pick(O, RED), 3) + "".join(S(cd(x, y, 3), C) for x, y in [(6, 20), (-4, 6), (4, -6)]) + S(f"M-110 64H110V70H-110Z", "#E8CF94")
@sc("sail")
def _(): return sea(-110, 110, 30) + S("M-40 20H40L30 40H-30Z", "#B5794A") + ln("M0 20V-70", 3) + S("M2 -70L50 10H2Z", C) + S("M-2 -60L-40 10H-2Z", pick(RED, Y)) + put("mountain", -80, -10, .25) + sun_(70, -70, 12)
@sc("row")
def _(): return S(rd(-110, -10, 220, 80, 0), "#9CC8F0") + boat(0, 20, 1.2) + fig(0, 10, .55, "give", pick(O, P), "smile") + ln("M-30 0L-70 40M30 0L70 40", 4, "#8B5A3C") + S(blob(80, -30, 24, random.Random(12), .2), "#7BC67E") + palm(84, -40, .4)
@sc("slip")
def _(): return S(rd(-110, 40, 220, 30, 0), "#DDEFFF") + f'<g transform="rotate(-50 0 {GROUND})">' + fig(0, GROUND, 1, "up", pick(RED, O), "open") + "</g>" + ln("M-60 56h40", 3, C) + txt(40, -60, "!", 30)
@sc("crash")
def _(): return tree(30, GROUND - 40, 1.1) + put("car", -30, 20, .6) + "".join(ln(f"M{x} {y}l{dx} {dy}", 3, O) for x, y, dx, dy in [(10, -20, 10, -12), (14, 0, 14, 0), (10, 20, 10, 12)]) + txt(50, -60, "!", 30)
@sc("rescue")
def _(): return put("tree", 40, GROUND - 40, 1.2) if False else tree(50, GROUND - 40, 1.3) + put("cat", 50, -50, .25) + ladder_(10, GROUND, 120, .9) + fig(10, GROUND - 60, .7, "up", "#C62828", "flat") + S(ed(10, -24, 14, 4), Y)
@sc("explore")
def _(): return S(blob(0, 30, 80, random.Random(42), .1), "#E8CF94") + "".join(palm(x, 20, .5) for x in (-40, 30)) + fig(-10, 40, .6, "walk", pick(G, O), "open") + S(rd(-4, -6, 12, 16, 3), pick(RED, BLUE)) + sea(-110, 110, 50) + S(rd(50, -80, 40, 30, 3), "#F4E9C8")
@sc("discover")
def _(): return f'<rect x="-110" y="-100" width="220" height="170" fill="#1F2433"/>' + star(40, -60, 14, Y) + "".join(S(cd(x, y, 2), C) for x, y in [(-80, -80), (-20, -70), (80, -40)]) + ln("M-40 40L10 -20", 8, "#C9CED8") + fig(-70, GROUND, .8, "stand", pick(O, P), "open") + sparkle(60, -76, 8, Y)
@sc("invent")
def _(): return fig(-40, GROUND, 1, "up", C, "open", "#D7DCE4") + S(cd(30, -50, 18), "#FFF3B0") + S(rd(22, -34, 16, 12, 2), "#9AA1B0") + "".join(ln(f"M{x} {y}l{dx} {dy}", 3, Y) for x, y, dx, dy in [(30, -76, 0, -10), (56, -50, 10, 0), (4, -50, -10, 0)]) + phone(60, 30, .6)
@sc("guide")
def _(): return fig(-50, GROUND, .9, "point", pick(G, BLUE), "smile") + S(rd(-66, -70, 30, 20, 2), pick(Y, O)) + ln("M-66 -70V-20", 2.5) + "".join(fig(x, GROUND, .6, "walk", c, "smile") for x, c in [(10, O), (40, P), (70, BLUE)]) + castle_(70, -10, .4)
@sc("accept")
def _(): return S(rd(-60, -20, 60, 80, 4), "#C9CED8") + S(rd(-50, -10, 40, 24, 2), "#9EC79F") + S(rd(10, 0, 50, 30, 4), pick(BLUE, P)) + S(rd(14, 8, 42, 6, 0), B) + ln("M70 -20l6 8l14 -18", 4, G) + bubble(-30, -60, "?", 14)
@sc("complain")
def _(): return put("table", 0, GROUND - 52, .9) + bowl(0, -12, .8, pick(O, Y)) + fig(-60, GROUND, .9, "point", pick(RED, O), "flat") + S(blob(-50, -80, 14, random.Random(6), .1), "#C9CED8") + txt(-50, -78, "!", 14) + fig(70, GROUND, .9, "stand", C, "sad", flip=True)
@sc("argue")
def _(): return fig(-30, GROUND, 1, "point", pick(RED, O), "open") + fig(30, GROUND, 1, "point", pick(BLUE, G), "open", pick(O, B), flip=True) + txt(0, -90, "!!", 22) + S(blob(-50, -80, 12, random.Random(2), .15), "#C9CED8") + S(blob(50, -80, 12, random.Random(3), .15), "#C9CED8") + fig(80, GROUND, .45, "stand", pick(Y, O), "sad", kid=True, flip=True)
@sc("joke")
def _(): return fig(-40, GROUND, 1, "point", pick(O, Y), "smile") + fig(40, GROUND, 1, "up", pick(G, BLUE), "open", flip=True) + bubble(-30, -86, "!", 16) + ln("M60 -96l6 -8M74 -90l8 -4", 2.5, O)
@sc("lie")
def _(): return fig(-40, GROUND, 1, "stand", pick(O, P), "smile") + ln("M-34 -26h30", 6, "#FFE3C8") + fig(50, GROUND, .9, "point", pick(G, BLUE), "flat", pick(O, B), flip=True) + ln("M-70 -90l30 30M-40 -90l-30 30", 4, RED)
@sc("trust")
def _(): return fig(-30, GROUND, 1, "give", pick(G, BLUE), "smile") + fig(30, GROUND, 1, "give", pick(O, P), "smile", pick(O, B), flip=True) + S(cd(0, -14, 8), "#FFE3C8") + heart(0, -70, .7)
@sc("greet")
def _(): return S(rd(20, -80, 70, 150, 4), "#B5794A") + fig(50, GROUND, .9, "wave", pick(O, P), "smile", flip=True) + put("dog", -30, 30, .5) + heart(-10, -40, .4) + lines_fast(-80, 30, 3, 12, 6)
@sc("bloom")
def _(): return S(f"M-110 {GROUND-20}H110V{GROUND}H-110Z", "#9EC79F") + "".join(ln(f"M{x} {GROUND-20}V{y+10}", 3, G) + S(blob(x, y, 14, random.Random(x + 200), .3), RED) + S(cd(x, y, 5), "#C0392B") for x, y in [(-60, -10), (-10, -30), (40, -6), (80, -24)]) + sun_(-80, -70, 12)
@sc("freeze")
def _(): return S(rd(-60, -30, 50, 80, 4), "#E4F2FF") + S(rd(-56, 0, 42, 46, 2), "#9CC8F0") + arrow(-4, 10, 26, 10, pick(BLUE, P), 3) + S(rd(30, -30, 50, 80, 4), "#E4F2FF") + "".join(S(rd(x, y, 14, 14, 3), "#DDEFFF") for x, y in [(36, 10), (54, 14), (44, 28)]) + snowflake(55, -50, 10) + txt(0, -70, "0°", 20, BLUE)
@sc("red")
def _(): return umbrella(10, -10, 1.1).replace(BLUE, RED) + fig(10, GROUND, .9, "hold", pick(P, O), "smile", pick(O, B)) + S(cd(-80, -70, 10), RED)
@sc("blue")
def _(): return f'<rect x="-110" y="-100" width="220" height="170" fill="#7FB8F0"/>' + sun_(60, -60, 18) + S(f"M-110 {GROUND-20}H110V{GROUND}H-110Z", "#9EC79F") + bird(-40, -40, .8, C, True)
@sc("green")
def _(): return "".join(tree(x, GROUND - 40, s_) for x, s_ in [(-60, 1.2), (20, 1.4), (80, .9)]) + sun_(-90, -80, 10)
@sc("yellow")
def _(): return fig(0, GROUND, 1.1, "stand", Y, "smile") + S("M-24 -4H24L34 54H-34Z", Y) + S(rd(-14, -42, 28, 10, 4), Y) + "".join(drop(x, y, 5, "#9CC8F0") for x, y in [(-70, -40), (60, -60), (70, 0), (-60, 10)])
@sc("white")
def _(): return f'<rect x="-110" y="-100" width="220" height="170" fill="#DDEFFF"/>' + S(f"M-110 {GROUND-30}Q0 {GROUND-60} 110 {GROUND-30}V{GROUND}H-110Z", C) + S(cd(0, 30, 20), C) + S(cd(0, 0, 14), C) + dot(-5, -2, 2) + dot(5, -2, 2) + "".join(snowflake(x, y, 7) for x, y in [(-80, -70), (60, -60), (-30, -80)])
@sc("black")
def _(): return put("cat", 0, 20, .75).replace(O, "#2E3650").replace("#F28C3A", "#2E3650") + S(cd(-12, 10, 4), Y) + S(cd(12, 10, 4), Y)
@sc("pink")
def _(): return blossom_tree(0, GROUND - 52, 1.3, "#F4A6BD") + "".join(S(f"M{x} {y}q4 -6 8 0q-4 6 -8 0Z", "#F4A6BD") for x, y in [(-80, 20), (70, 0), (60, 40), (-60, 50)])
@sc("purple")
def _(): return grapes_(-20, 0, 2.2) + grapes_(60, 30, 1.2) + S(cd(-80, -70, 10), "#8E5BB8")
@sc("brown")
def _(): return tree(-80, GROUND - 40, .7) + bear_(20, GROUND, 1.1)
@sc("gray")
def _(): return f'<rect x="-110" y="-100" width="220" height="170" fill="#B8C0CC"/>' + cloud(-30, -50, 1.4, "#9AA1B0") + cloud(50, -30, 1.2, "#8C939F") + S(f"M-110 {GROUND-10}H110V{GROUND}H-110Z", "#9AA1B0") + fig(70, GROUND - 10, .5, "stand", "#5E6578", "flat", flip=True)
@sc("cheerful")
def _(): return fig(0, GROUND, 1.1, "up", pick(Y, O), "smile", pick(O, B)) + sun_(70, -70, 16) + "".join(sparkle(x, y, 8, Y) for x, y in [(-60, -60), (50, -10), (-50, 0)]) + note(-80, -40, 14, pick(P, RED))
@sc("clumsy")
def _(): return fig(-30, GROUND, 1, "up", pick(G, BLUE), "open") + cup(30, 50, .8, pick(BLUE, P), False) + ln("M20 40l-10 -6M40 40l10 -6M30 30v-10", 2.5, O) + txt(-30, -90, "!", 22) + sweat(-56, -70)
@sc("silly")
def _(): return bigface(0, -10, 1.3, "open") + S(ed(0, 24, 8, 12), "#F48C9B") + ln("M-40 -40l20 6M40 -40l-20 6", 4) + "".join(S(cd(x, -24, 6), C) for x in (-20, 20)) + dot(-24, -24, 3) + dot(24, -22, 3)
@sc("wise")
def _(): return fig(-20, GROUND, 1.05, "sit", pick(LAV, "#5E7FB8"), "smile", "#D7DCE4") + glasses_(-20, -2, .45) + S("M-34 -6Q-20 30 -6 -6Z", "#D7DCE4") + put("book", 40, 30, .25) + owl_(70, -50, .8)
@sc("real")
def _(): return S("M-30 -20L0 -60L30 -20L0 30Z", "#BFE6FF") + ln("M-30 -20H30M-12 -20L0 30M12 -20L0 30M-12 -20L0 -60M12 -20L0 -60", 2, "#7FB8F0") + "".join(sparkle(x, y, 8, C) for x, y in [(-50, -50), (50, -40), (40, 20)]) + fig(-80, GROUND, .6, "point", pick(O, P), "open") + bubble(-70, -60, "?", 14)
@sc("shiny")
def _(): return put("car", 0, 20, .8).replace(RED, "#2E7DD1") + "".join(sparkle(x, y, 10, Y) for x, y in [(-50, -30), (40, -40), (70, 10)]) + fig(-90, GROUND, .55, "up", pick(O, P), "smile")
@sc("rusty")
def _(): return bike(0, GROUND, 1.3, "#B5652B") + "".join(S(cd(x, y, 4), "#8B4A1E") for x, y in [(-20, 30), (10, 20), (30, 40), (-40, 50)]) + S(blob(70, -60, 14, random.Random(1), .1), "#C9CED8")
@sc("muddy")
def _(): return S(ed(0, 50, 80, 14), "#8B5A3C") + "".join(S(f"M{x} 20h30v20h-34Z", pick(BLUE, RED)) + S(ed(x + 14, 38, 18, 6), "#8B5A3C") for x in (-50, 10)) + "".join(dot(x, y, 4, "#8B5A3C") for x, y in [(-40, 20), (30, 10), (60, 30)]) + fig(80, GROUND, .6, "point", pick(P, O), "open", pick(O, B), flip=True)
@sc("bumpy")
def _(): return S("M-110 70V30Q-90 10 -70 30T-30 30T10 30T50 30T90 30T110 30V70Z", "#B5794A") + put("car", 0, 0, .5) + "".join(ln(f"M{x} -30l-4 -8M{x+10} -30l4 -8", 2, O) for x in (-10,)) + txt(50, -60, "!", 20)
@sc("slippery")
def _(): return S(rd(-110, 40, 220, 30, 0), "#BFE0FF") + "".join(sparkle(x, 50, 6, C) for x in (-70, -20, 40, 80)) + S("M-20 -60L20 -60L0 -94Z", Y) + ln("M0 -60V40", 3, "#9AA1B0") + f'<g transform="rotate(-20 50 {GROUND})">' + fig(50, GROUND, .7, "up", pick(O, P), "open") + "</g>" + fig(-70, GROUND, .7, "walk", pick(G, BLUE), "flat")
@sc("certainly")
def _(): return fig(40, GROUND, 1, "give", C, "smile", flip=True) + fig(-50, GROUND, .9, "point", pick(O, P), "open") + bubble(50, -90, "OK!", 16) + sparkle(80, -40, 8, Y)
@sc("clearly")
def _(): return fig(-50, GROUND, 1, "point", pick(G, BLUE), "open") + ln("M-20 -60l20 -10M-18 -46h24M-20 -32l20 10", 3, O) + fig(60, GROUND, .9, "stand", pick(O, P), "smile", flip=True) + S(ed(44, -50, 6, 10), "#FFE3C8")
@sc("easily")
def _(): return S(rd(-50, -50, 90, 90, 4), "#F4E9C8") + "".join(S(rd(-46 + (i % 3) * 28, -46 + (i // 3) * 28, 26, 26, 2), c) for i, c in enumerate([RED, Y, BLUE, G, P, O, LAV, "#5BC0EB", "#F4A6BD"])) + fig(80, GROUND, .7, "up", pick(Y, O), "smile", kid=True, flip=True) + sparkle(60, -60, 8, Y)
@sc("gently")
def _(): return fig(-10, GROUND, 1.05, "hold", pick(P, LAV), "smile", pick(O, B)) + S(ed(14, -24, 18, 12), "#F4E9C8") + S(cd(24, -30, 8), "#FFE3C8") + heart(50, -60, .5) + heart(70, -86, .3)
@sc("happily")
def _(): return S(f"M-110 {GROUND-6}H110V{GROUND}H-110Z", "#9EC79F") + "".join(fig(x, GROUND, .65, "up", c, "smile", h, kid=True) for x, c, h in [(-60, pick(RED, O), B), (0, pick(Y, G), pick(O, B)), (60, pick(BLUE, P), B)]) + ball(30, -20, 10) + sun_(-90, -80, 10)
@sc("safely")
def _(): return plane(-40, -60, .7) + S(rd(-110, 30, 220, 40, 0), "#9AA1B0") + fig(40, 30, .8, "wave", pick(O, P), "smile") + suitcase_(70, 30, .6) + heart(40, -60, .5) + ln("M-110 50h220", 3, C)
@sc("badly")
def _(): return fig(-20, GROUND, 1.05, "up", pick(O, Y), "open") + "".join(S(f"M{x} {y}l6 -10l6 10Z", "#9AA1B0") for x, y in [(20, -60), (40, -80), (60, -50)]) + fig(80, GROUND, .6, "stand", pick(G, BLUE), "sad", flip=True) + sweat(64, -40)
@sc("nearly")
def _(): return put("train", 30, 10, .5) + fig(-60, GROUND, .9, "run", pick(RED, O), "open") + lines_fast(-100, -20, 3, 20, 8) + sweat(-40, -70) + wall_clock(-80, -70, .5, 0, 330)
@sc("secretly")
def _(): return f'<rect x="-110" y="-100" width="220" height="170" fill="#3A4256"/>' + fridge_(50, GROUND, .9) + S(rd(50, -100, 36, 90, 3), "#FFF3B0") + cake(20, 20, .5) + fig(-30, GROUND, .9, "hold", pick(G, BLUE), "smile")
@sc("neatly")
def _(): return S(rd(-50, -60, 100, 120, 3), C) + "".join(ln(f"M-36 {y}h{w}", 3, "#5E7FB8") for y, w in [(-40, 70), (-26, 60), (-12, 70), (2, 50), (16, 66)]) + pencil_(70, 20, 1, -60) + sparkle(-70, -50, 8, Y)


# ---------- 追加の100語(10回目)の例文の絵 ----------
def bell_(x, y, s=1, col=None):
    col = col or Y
    return S(f"M{f(x-20*s)} {f(y)}Q{f(x-20*s)} {f(y-34*s)} {f(x)} {f(y-36*s)}Q{f(x+20*s)} {f(y-34*s)} {f(x+20*s)} {f(y)}Z", col) + S(rd(x - 24 * s, y - 2 * s, 48 * s, 6 * s, 3), col) + S(cd(x, y + 8 * s, 5 * s), col)


def backpack_(x, y, s=1, col=None):
    col = col or pick(RED, BLUE)
    return S(rd(x - 24 * s, y - 60 * s, 48 * s, 60 * s, 12), col) + S(rd(x - 16 * s, y - 30 * s, 32 * s, 22 * s, 6), col) + ln(f"M{f(x-10*s)} {f(y-60*s)}q10 -14 20 0", 4)


def pumpkin_(x, y, s=1):
    return "".join(S(ed(x + d * s, y, 14 * s, 18 * s), "#F28C28") for d in (-14, 14)) + S(ed(x, y, 16 * s, 20 * s), "#F7A13B") + ln(f"M{f(x)} {f(y-20*s)}v-8", 4, "#5E8B3A")


def pineapple_(x, y, s=1):
    return S(ed(x, y, 16 * s, 24 * s), "#F3C64A") + ln(f"M{f(x-12*s)} {f(y-10*s)}l24 20M{f(x+12*s)} {f(y-10*s)}l-24 20", 1.5, "#C99A2E") + "".join(S(f"M{f(x)} {f(y-22*s)}L{f(x+d*s)} {f(y-46*s)}L{f(x+d*0.3*s)} {f(y-22*s)}Z", "#5BAA5B") for d in (-12, 0, 12))


def cherry_(x, y, s=1):
    return ln(f"M{f(x-8*s)} {f(y)}Q{f(x)} {f(y-30*s)} {f(x+6*s)} {f(y-36*s)}M{f(x+10*s)} {f(y+2*s)}Q{f(x+8*s)} {f(y-26*s)} {f(x+6*s)} {f(y-36*s)}", 2.5, "#5E8B3A") + S(cd(x - 8 * s, y, 9 * s), "#C0392B") + S(cd(x + 10 * s, y + 2 * s, 9 * s), "#C0392B")


def parrot_(x, y, s=1):
    return S(ed(x, y, 14 * s, 22 * s), "#2FA36B") + S(f"M{f(x+4*s)} {f(y+16*s)}L{f(x+10*s)} {f(y+44*s)}L{f(x-2*s)} {f(y+20*s)}Z", "#E4572E") + S(cd(x - 2 * s, y - 24 * s, 11 * s), "#E4572E") + S(f"M{f(x-12*s)} {f(y-26*s)}q-10 2 -6 12q4 -4 6 -4Z", "#F3D34A") + dot(x - 4 * s, y - 28 * s, 2 * s) + S(ed(x + 6 * s, y + 2 * s, 6 * s, 14 * s), "#5BC0EB")


def eagle_(x, y, s=1):
    c = "#8B5A3C"
    return S(f"M{f(x)} {f(y)}Q{f(x-40*s)} {f(y-30*s)} {f(x-80*s)} {f(y-10*s)}Q{f(x-40*s)} {f(y)} {f(x)} {f(y+10*s)}Q{f(x+40*s)} {f(y)} {f(x+80*s)} {f(y-10*s)}Q{f(x+40*s)} {f(y-30*s)} {f(x)} {f(y)}Z", c) + S(cd(x, y - 6 * s, 8 * s), C) + S(f"M{f(x-6*s)} {f(y-4*s)}l-6 4l6 2Z", Y)


def swan_(x, y, s=1):
    return S(f"M{f(x-26*s)} {f(y)}Q{f(x)} {f(y+12*s)} {f(x+26*s)} {f(y-6*s)}Q{f(x+10*s)} {f(y-20*s)} {f(x-20*s)} {f(y-12*s)}Z", C) + ln(f"M{f(x-18*s)} {f(y-10*s)}Q{f(x-26*s)} {f(y-40*s)} {f(x-12*s)} {f(y-42*s)}", 6 * s, C) + S(f"M{f(x-10*s)} {f(y-42*s)}l8 2l-8 4Z", O) + dot(x - 13 * s, y - 43 * s, 1.5 * s)


def bat_(x, y, s=1):
    c = "#3A3550"
    return S(f"M{f(x)} {f(y)}Q{f(x-20*s)} {f(y-16*s)} {f(x-36*s)} {f(y-6*s)}Q{f(x-30*s)} {f(y+2*s)} {f(x-24*s)} {f(y+8*s)}Q{f(x-14*s)} {f(y+2*s)} {f(x)} {f(y+8*s)}Q{f(x+14*s)} {f(y+2*s)} {f(x+24*s)} {f(y+8*s)}Q{f(x+30*s)} {f(y+2*s)} {f(x+36*s)} {f(y-6*s)}Q{f(x+20*s)} {f(y-16*s)} {f(x)} {f(y)}Z", c) + S(cd(x, y, 7 * s), c) + dot(x - 3 * s, y - 1 * s, 1.2 * s, Y) + dot(x + 3 * s, y - 1 * s, 1.2 * s, Y)


def wolf_(x, y, s=1):
    c = "#8C939F"
    o = "".join(S(rd(x + dx * s, y - 26 * s, 7 * s, 26 * s, 2), c) for dx in (-20, -8, 10, 20))
    o += S(ed(x + 6 * s, y - 32 * s, 30 * s, 13 * s), c) + ln(f"M{f(x+34*s)} {f(y-34*s)}q16 6 18 -10", 6 * s, c)
    o += S(f"M{f(x-20*s)} {f(y-40*s)}L{f(x-28*s)} {f(y-80*s)}L{f(x-14*s)} {f(y-70*s)}L{f(x-4*s)} {f(y-78*s)}L{f(x-2*s)} {f(y-40*s)}Z", c) + S(f"M{f(x-28*s)} {f(y-74*s)}l-18 -6l16 12Z", c)
    return o + dot(x - 18 * s, y - 70 * s, 1.8 * s)


def zebra_(x, y, s=1):
    o = "".join(S(rd(x + dx * s, y - 30 * s, 7 * s, 30 * s, 2), C) for dx in (-22, -10, 10, 20))
    o += S(ed(x, y - 36 * s, 30 * s, 14 * s), C) + "".join(ln(f"M{f(x+dx*s)} {f(y-48*s)}v22", 4 * s, B) for dx in (-16, -6, 4, 14))
    o += S(f"M{f(x-22*s)} {f(y-42*s)}L{f(x-36*s)} {f(y-74*s)}L{f(x-24*s)} {f(y-78*s)}L{f(x-12*s)} {f(y-44*s)}Z", C) + ln(f"M{f(x-28*s)} {f(y-60*s)}l8 2M{f(x-30*s)} {f(y-68*s)}l8 2", 3 * s, B)
    return o + S(ed(x - 32 * s, y - 80 * s, 10 * s, 7 * s), C) + dot(x - 33 * s, y - 82 * s, 1.6 * s)


def koala_(x, y, s=1):
    g = "#9AA1B0"
    return S(cd(x - 18 * s, y - 18 * s, 10 * s), g) + S(cd(x + 18 * s, y - 18 * s, 10 * s), g) + S(cd(x, y, 18 * s), g) + S(ed(x, y + 4 * s, 6 * s, 7 * s), B) + ln(f"M{f(x-8*s)} {f(y-4*s)}q3 3 6 0M{f(x+2*s)} {f(y-4*s)}q3 3 6 0", 2) + S(ed(x, y + 30 * s, 16 * s, 16 * s), g)


def jelly_(x, y, s=1):
    c = "#C7B6F0"
    return S(f"M{f(x-20*s)} {f(y)}Q{f(x-20*s)} {f(y-26*s)} {f(x)} {f(y-26*s)}Q{f(x+20*s)} {f(y-26*s)} {f(x+20*s)} {f(y)}Z", c) + "".join(ln(f"M{f(x+d*s)} {f(y)}q4 10 0 20t0 16", 2, c) for d in (-12, -4, 4, 12))


def snail_(x, y, s=1):
    return S(f"M{f(x-30*s)} {f(y)}H{f(x+20*s)}Q{f(x+30*s)} {f(y)} {f(x+30*s)} {f(y-10*s)}V{f(y-14*s)}H{f(x-30*s)}Z", "#E9C29A") + S(cd(x, y - 22 * s, 16 * s), "#C68B59") + ln(f"M{f(x)} {f(y-22*s)}m-8 0a8 8 0 1 1 8 8", 2.5, "#8B5A3C") + ln(f"M{f(x+24*s)} {f(y-12*s)}l4 -14M{f(x+28*s)} {f(y-12*s)}l8 -12", 2) + dot(x + 28 * s, y - 26 * s, 2) + dot(x + 36 * s, y - 24 * s, 2)


def boots_(x, y, s=1, col=None):
    col = col or Y
    return "".join(S(f"M{f(x+d*s)} {f(y-40*s)}h{f(14*s)}v{f(28*s)}h{f(10*s)}q4 0 4 6v6h{f(-28*s)}Z", col) for d in (-20, 10))


@sc("gym")
def _(): return S(rd(-110, -100, 220, 170, 0), "#E4E6F0") + fig(-30, GROUND, 1, "up", pick(RED, O), "open") + ln("M-60 -94H0", 5) + S(rd(-70, -104, 10, 20, 2), B) + S(rd(0, -104, 10, 20, 2), B) + S(rd(30, 30, 60, 30, 4), "#9AA1B0") + ln("M40 30V0H80V30", 3)
@sc("pool")
def _(): return S(rd(-100, -20, 200, 90, 6), "#9CC8F0") + ln("M-100 10H100M-100 40H100", 2, C) + "".join(fig(x, 40, .5, "up", c, "open", kid=True) for x, c in [(-40, pick(RED, O)), (30, pick(Y, G))]) + ln("M80 -20V-70M90 -20V-70M80 -40h10M80 -56h10", 3, "#9AA1B0")
@sc("theater")
def _(): return S(rd(-90, -80, 180, 150, 4), "#B5394A") + S("M-90 -80Q-60 -20 -80 70H-90Z", "#8E2B3A") + S("M90 -80Q60 -20 80 70H90Z", "#8E2B3A") + S(rd(-60, -60, 120, 70, 2), "#2E3650") + star(0, -26, 10, Y) + fig(-30, GROUND, .55, "wave", pick(O, P), "smile") + fig(30, GROUND, .55, "wave", pick(G, BLUE), "smile", flip=True)
@sc("bakery")
def _(): return building(0, GROUND, 160, 130, "#FDE6C8", "") + S("M-80 -60H80L70 -40H-70Z", "#E4572E") + "".join(loaf(x, 30, .6) for x in (-40, 0, 40)) + ln("M-30 -80q-6 -10 0 -20M30 -80q-6 -10 0 -20", 3, "#C9CED8")
@sc("pharmacy")
def _(): return building(0, GROUND, 140, 120, C, "") + S(rd(-14, -40, 28, 8, 2), G) + S(rd(-4, -50, 8, 28, 2), G) + S(rd(-20, 10, 40, 60, 2), "#9CC8F0") + fig(80, GROUND, .6, "hold", pick(O, P), "smile", flip=True) + S(rd(60, 0, 16, 20, 3), C)
@sc("playground")
def _(): return S(f"M-110 {GROUND-10}H110V{GROUND}H-110Z", "#D9C49A") + ln("M-90 60L-60 -20H-40L-10 60", 4, RED) + ln("M-60 -20V60M-40 -20V60", 3, "#9AA1B0") + ln("M20 -40H90M30 -40V60M80 -40V60", 4, "#8B5A3C") + ln("M50 -40V20M64 -40V20", 2) + S(rd(46, 18, 22, 5, 2), Y) + fig(-50, -16, .45, "up", pick(Y, O), "open", kid=True) + fig(56, 18, .45, "up", pick(BLUE, P), "open", kid=True)
@sc("bus stop")
def _(): return ln("M-60 70V-60", 4, "#9AA1B0") + S(cd(-60, -66, 14), BLUE) + bus(-60, -66, .12) + S(rd(-70, -72, 20, 12, 3), C) + fig(-10, GROUND, .9, "stand", pick(O, P), "smile") + wall_clock(70, -60, .6, 30, 0) + S(rd(40, 40, 60, 8, 2), "#B5794A")
@sc("port")
def _(): return sea(-110, 110, 20) + S(rd(-110, 10, 70, 60, 0), "#9AA1B0") + ship(40, 20, .6) + boat(-10, 30, .5) + ln("M-60 -60V10M-60 -60H-20M-30 -60V-30", 4, O)
@sc("tunnel")
def _(): return S("M-110 70V-50Q0 -110 110 -50V70Z", "#7BC67E") + S("M-50 70V0Q0 -60 50 0V70Z", "#3A4256") + put("train", -10, 30, .45) + ln("M-110 66H110", 3)
@sc("classroom")
def _(): return S(rd(-100, -80, 120, 60, 3), "#3E6E4E") + ln("M-90 -60h40M-90 -46h60", 2.5, C) + "".join(fig(x, GROUND, .5, "sit", c, "open", kid=True) + S(rd(x - 6, GROUND - 30, 30, 6, 2), "#D9A66B") for x, c in [(-60, RED), (-10, BLUE), (40, Y)]) + fig(80, GROUND, .8, "point", pick(P, O), "smile", pick(O, B), flip=True)
@sc("bell")
def _(): return building(0, GROUND, 120, 110, "#F4E9C8", "") + bell_(0, -50, 1.2) + ln("M-40 -50l-12 -8M-40 -40h-14M40 -50l12 -8M40 -40h14", 3)
@sc("rope")
def _(): return sea(-110, 110, 30) + ln("M-110 -60Q-40 -20 10 10", 6, "#C68B59") + fig(30, 50, .7, "up", pick(RED, O), "open") + boat(-80, -50, .5)
@sc("ribbon")
def _(): return fig(0, GROUND, 1.1, "stand", pick(P, Y), "smile", pick(O, B)) + S("M-10 -44l-16 -10v20Z", RED) + S("M2 -44l16 -10v20Z", RED) + S(cd(-4, -44, 5), RED) + sparkle(60, -60, 8, Y)
@sc("necklace")
def _(): return f'<path d="M-50 -60Q0 40 50 -60" fill="none" stroke="#F3C64A" stroke-width="3"/>' + "".join(S(cd(x, y, 5), C) for x, y in [(-40, -36), (-26, -14), (-12, 0), (12, 0), (26, -14), (40, -36)]) + S(cd(0, 8, 10), "#7FB8F0") + heart(70, -60, .5) + box(70, GROUND, .6, pick(P, "#F4A6BD"))
@sc("belt")
def _(): return put("car", 0, 0, 0.0001) if False else S(rd(-90, -40, 180, 110, 10), "#C9CED8") + fig(0, GROUND, 1, "sit", pick(G, BLUE), "smile") + ln("M-30 -20L20 30", 6, "#3A4256") + S(rd(10, 22, 16, 12, 2), "#9AA1B0") + S(rd(-110, -60, 40, 30, 4), "#9CC8F0")
@sc("boots")
def _(): return cloud(0, -80, 1, "#9AA1B0") + "".join(drop(x, -40, 5, "#9CC8F0") for x in (-50, -20, 10, 40)) + boots_(0, 60, 1.4, Y) + S(ed(0, 64, 60, 6), "#9CC8F0")
@sc("pajamas")
def _(): return f'<rect x="-110" y="-100" width="220" height="170" fill="#2E3650"/>' + fig(-10, GROUND, 1.05, "stand", "#9CC8F0", "sleepy", kid=True) + "".join(S(cd(x, y, 3), Y) for x, y in [(-20, 0), (4, 10), (-6, 30), (6, -10)]) + crescent(70, -70, .5) + bed_(70, GROUND, .5)
@sc("backpack")
def _(): return backpack_(20, GROUND, 1.5, pick(RED, BLUE)) + fig(-60, GROUND, .9, "stand", pick(G, O), "sad") + sweat(-80, -60)
@sc("tissue")
def _(): return S(rd(-30, 0, 60, 34, 4), "#9CC8F0") + S("M-10 0Q0 -30 10 0Z", C) + fig(-80, GROUND, .8, "point", pick(O, P), "sad") + drop(-74, -40, 4, "#9CC8F0") + bubble(-60, -80, "?", 14)
@sc("battery")
def _(): return phone(0, -10, 1.6) + S(rd(-14, -30, 28, 14, 2), C) + S(rd(-12, -28, 6, 10, 1), RED) + S(rd(14, -26, 3, 6, 1), B) + txt(40, -60, "!", 24, RED)
@sc("garlic")
def _(): return S(f"M0 -40Q30 -10 24 20Q0 40 -24 20Q-30 -10 0 -40Z", "#F4F0E6") + ln("M0 -36Q-10 0 -6 30M0 -36Q10 0 6 30", 1.5, "#C9B48A") + ln("M0 -40v-12", 4, "#C9B48A") + plate(50, 50, .8) + fig(-80, GROUND, .6, "stand", pick(G, BLUE), "smile")
@sc("cabbage")
def _(): return S(cd(-20, 10, 36), "#9BD27F") + ln("M-20 -20Q0 10 -20 40M-40 -10Q-20 10 -36 34", 2, "#6FA86F") + S(rd(30, 30, 60, 30, 3), "#D9A66B") + "".join(ln(f"M{x} 34l6 20", 2, "#9BD27F") for x in (40, 50, 60, 70)) + knife(60, 0, .8, 30)
@sc("pumpkin")
def _(): return pumpkin_(-40, 30, 1.6) + bowl(50, 40, 1.2, "#F7A13B") + ln("M40 10q-6 -10 0 -20M60 10q-6 -10 0 -20", 3, "#C9CED8")
@sc("cherry")
def _(): return "".join(cherry_(x, y, 1.2) for x, y in [(-40, 20), (0, 10), (40, 26)]) + sparkle(70, -40, 8, Y) + heart(-70, -50, .5)
@sc("pineapple")
def _(): return pineapple_(-20, 20, 1.8) + "".join(S(f"M{x} 40L{x+20} 40L{x+10} 60Z", "#F3C64A") for x in (40, 66)) + sun_(80, -70, 12)
@sc("beans")
def _(): return bowl(0, 30, 1.8, C) + "".join(S(ed(x, y, 7, 5), "#8B5A3C") for x, y in [(-20, 0), (-6, -4), (8, 0), (20, -4), (-12, 8), (4, 8)]) + fig(-90, GROUND, .55, "stand", pick(Y, O), "flat", kid=True) + ln("M60 -40l30 30M90 -40l-30 30", 4, RED)
@sc("toast")
def _(): return S(rd(-30, -30, 60, 60, 12), "#E0A458") + S(rd(-24, -24, 48, 48, 10), "#F4D9A0") + S(rd(-14, -10, 24, 14, 3), "#FFE082") + plate(0, 50, 1.2) + cup(70, 30, .7) + sun_(-80, -70, 12)
@sc("yogurt")
def _(): return S("M-30 -20H30L24 50H-24Z", C) + S(ed(0, -20, 30, 6), "#F4F4F4") + strawberry_(0, -30, .7) + spoon_(50, 0, 1, 20) + sun_(-80, -70, 12)
@sc("candy")
def _(): return "".join(S(cd(x, y, 12), c) + S(f"M{x-12} {y}l-10 -8v16Z", c) + S(f"M{x+12} {y}l10 -8v16Z", c) for x, y, c in [(-40, 20, RED), (0, 0, Y), (40, 24, BLUE), (0, 44, G)]) + fig(-90, GROUND, .55, "point", pick(P, O), "flat", pick(O, B))
@sc("dessert")
def _(): return plate(0, 40, 1.4) + cake(0, 40, .6) + S("M50 -10H80L74 40H56Z", "#F4F4F4") + S(cd(65, -16, 12), "#F8C8D8") + fig(-80, GROUND, .6, "up", pick(O, P), "open") + bubble(-60, -60, "?", 14)
@sc("parrot")
def _(): return ln("M-60 30H60", 5, "#8B5A3C") + parrot_(0, -4, 1.3) + bubble(50, -70, "Hi!", 16)
@sc("eagle")
def _(): return f'<rect x="-110" y="-100" width="220" height="170" fill="#DDEFFF"/>' + eagle_(0, -40, 1) + put("mountain", -50, 20, .5) + cloud(70, -80, .5, C)
@sc("swan")
def _(): return S(rd(-110, -10, 220, 80, 0), "#9CC8F0") + swan_(-30, 30, 1.4) + swan_(50, 40, 1.1) + tree(-90, -40, .5)
@sc("bat")
def _(): return f'<rect x="-110" y="-100" width="220" height="170" fill="#2E3650"/>' + S("M-110 -100H110V-70Q0 -60 -110 -70Z", "#5A6178") + "".join(f'<g transform="rotate(180 {x} -50)">' + bat_(x, -50, 1.1).replace("#3A3550", "#9A90C0") + "</g>" for x in (-50, 0, 50)) + sun_(80, 30, 14)
@sc("wolf")
def _(): return f'<rect x="-110" y="-100" width="220" height="170" fill="#2E3650"/>' + S(cd(60, -60, 22), "#FFF3B0") + S("M-110 70L-60 30L0 50L110 40V70Z", "#5A6178") + wolf_(-10, 50, 1.1) + ln("M-48 -36l-10 -10M-44 -26l-14 -2", 2.5, C)
@sc("zebra")
def _(): return S(f"M-110 {GROUND-20}H110V{GROUND}H-110Z", "#E8CF94") + zebra_(10, GROUND, 1.4) + palm(-90, GROUND - 40, .6)
@sc("giraffe")
def _(): return tree(50, -30, 1.3) + giraffe_(10, GROUND, 1.0) + S(f"M-110 {GROUND-6}H110V{GROUND}H-110Z", "#E8CF94")
@sc("koala")
def _(): return ln("M10 70V-100", 16, "#8B5A3C") + koala_(-6, -20, 1.2) + S(blob(60, -60, 20, random.Random(5), .3), "#7BC67E") + zz(50, -20, 14)
@sc("jellyfish")
def _(): return S(rd(-110, -100, 220, 170, 6), "#5E9ED6") + jelly_(-30, -10, 1.6) + jelly_(40, 20, 1.1) + "".join(S(cd(x, y, 3), "#BFE0FF") for x, y in [(-80, -60), (70, -60), (60, -20)])
@sc("snail")
def _(): return S(blob(0, 30, 60, random.Random(14), .15), "#7BC67E") + snail_(0, 30, 1.4) + "".join(drop(x, y, 4, "#9CC8F0") for x, y in [(-60, -40), (60, -30)])
@sc("tear")
def _(): return S("M-50 -40H-4L-10 -10L0 20L-6 50H-50Z", C) + S("M10 -40H50V50H6L14 20L4 -10Z", C) + ln("M-40 -26h28M-40 -14h24M20 -26h24M20 -14h20", 2, "#9AA1B0") + fig(80, GROUND, .6, "point", pick(G, BLUE), "open", flip=True) + ln("M-90 -80l30 30M-60 -80l-30 30", 4, RED)
@sc("bury")
def _(): return S(f"M-110 {GROUND-20}H110V{GROUND}H-110Z", "#B5794A") + put("dog", -30, 10, .5) + S(ed(40, GROUND - 20, 30, 10), "#5E3B22") + S(rd(30, GROUND - 30, 24, 8, 4), C) + "".join(dot(x, y, 3, "#8B5A3C") for x, y in [(70, 30), (80, 20), (60, 20)])
@sc("nap")
def _(): return sofa(0, 40, 1) + PP(-20, 6, .5, "sleepy", pick(G, BLUE), "#FFE3C8") + S(rd(0, 0, 50, 16, 6), pick(BLUE, G)) + zz(30, -40, 18) + sun_(80, -70, 12) + wall_clock(-80, -60, .6, 30, 0)
@sc("shave")
def _(): return mirror_(50, -30, 1.4) + fig(-30, GROUND, 1.05, "hold", pick(BLUE, G), "smile") + S("M-48 -24Q-30 -6 -12 -24", "none") + S(ed(-30, -14, 14, 8), C) + S(rd(-8, -30, 6, 20, 2), "#9AA1B0")
@sc("sweat")
def _(): return sun_(70, -70, 24) + fig(-20, GROUND, 1.1, "stand", pick(O, Y), "sad") + "".join(drop(x, y, 5, "#9CC8F0") for x, y in [(-50, -50), (10, -60), (-40, -10), (20, -20)])
@sc("tap")
def _(): return fig(-30, GROUND, 1, "stand", pick(G, BLUE), "open") + fig(40, GROUND, 1, "give", pick(O, P), "smile", flip=True) + ln("M-14 -16l-6 -8M-8 -24l-2 -10", 2.5, O) + bubble(-40, -90, "?", 14)
@sc("press")
def _(): return S(rd(-40, -60, 80, 110, 6), "#C9CED8") + S(cd(0, -10, 22), G) + S(rd(-20, 30, 40, 10, 2), "#9AA1B0") + fig(80, GROUND, .7, "point", pick(O, P), "open", flip=True) + arrow(60, -30, 26, -14, pick(BLUE, P), 3)
@sc("sprinkle")
def _(): return plate(0, 40, 1.6) + ln("M-40 30q10 -10 20 0t20 0t20 0t20 0", 4, Y) + S(rd(10, -70, 26, 30, 4), C) + "".join(dot(x, y, 2, "#FFE082") for x, y in [(14, -30), (20, -18), (26, -6), (16, 6), (30, 10)])
@sc("spread")
def _(): return S(f"M-110 {GROUND-20}H110V{GROUND}H-110Z", "#9EC79F") + S("M-70 40L-40 10H60L80 40Z", pick(RED, BLUE)) + ln("M-55 25H70M-30 10L-20 40M10 10L20 40", 2, C) + fig(-90, GROUND, .6, "give", pick(O, P), "smile") + fig(90, GROUND, .6, "give", pick(G, BLUE), "smile", flip=True) + tree(0, -40, .5)
@sc("grill")
def _(): return ln("M-50 20H50", 4, "#3A4256") + "".join(ln(f"M{x} 10v20", 2, "#3A4256") for x in range(-40, 50, 14)) + "".join(S(f"M{x} 30l6 -20l6 20Z", O) for x in (-30, -6, 18)) + fish(0, 0, .9) + ln("M-20 -20q-6 -10 0 -20M20 -20q-6 -10 0 -20", 3, "#C9CED8")
@sc("chop")
def _(): return S(rd(-60, 20, 120, 20, 4), "#D9A66B") + onion_(-30, 0, .8) + "".join(S(rd(x, 10, 6, 6, 1), "#E8C79A") for x in (10, 18, 26, 14, 22)) + knife(20, -30, 1, 40)
@sc("serve")
def _(): return put("table", 0, GROUND - 52, 1) + fig(60, GROUND, 1, "give", B, "smile", flip=True) + plate(10, -12, .9) + S(ed(10, -18, 20, 8), pick(O, RED)) + wall_clock(-70, -70, .6, 210, 0)
@sc("decorate")
def _(): return S("M0 -90L-50 30H50Z", "#5BAA5B") + S(rd(-8, 30, 16, 20, 2), "#8B5A3C") + star(0, -92, 10, Y) + "".join(S(cd(x, y, 5), c) for x, y, c in [(-20, -20, RED), (14, -40, BLUE), (-30, 10, Y), (24, 0, P), (0, -60, RED)]) + fig(-80, GROUND, .7, "up", pick(Y, O), "open", kid=True)
@sc("harvest")
def _(): return S(f"M-110 -10H110V70H-110Z", "#F3C64A") + "".join(ln(f"M{x} -10v-20", 2.5, "#C99A2E") + S(ed(x + 2, -34, 3, 7), "#C99A2E") for x in range(30, 110, 12)) + fig(-40, GROUND, .9, "hold", pick(BLUE, G), "smile") + S("M-60 -64H-20L-30 -76H-50Z", Y) + S("M-20 0q20 -20 30 0Z", "#C99A2E")
@sc("hunt")
def _(): return put("cat", -30, 20, .5) + mouse_(60, GROUND, 1) + lines_fast(-80, 20, 3, 14, 6) + ln("M10 30h20", 2, "#9AA1B0")
@sc("escape")
def _(): return S(rd(-60, -60, 60, 80, 6), "none") + ln("M-60 -60H0M-60 -60V20H0V-60M-48 -60V20M-36 -60V20M-24 -60V20M-12 -60V20", 2.5, "#9AA1B0") + S(f"M-30 -70Q-30 -90 -30 -100", "none") + bird(50, -40, 1.1, pick(Y, BLUE), True) + lines_fast(10, -40, 3, 16, 6) + ln("M0 -40l20 -10", 2.5, "#9AA1B0")
@sc("attack")
def _(): return S(rd(-110, -100, 220, 170, 6), "#5E9ED6") + shark_(-20, 0, 1) + fish(70, -10, .6) + lines_fast(40, -10, 3, 14, 6) + txt(70, -50, "!", 22)
@sc("wink")
def _(): return bigface(0, -10, 1.3, "smile") + S(cd(-24, -20, 10), "#FFE3C8") + ln("M-32 -20q8 6 16 0", 3) + heart(60, -60, .6) + sparkle(-60, -60, 8, Y)
@sc("shrug")
def _(): return fig(0, GROUND, 1.1, "up", pick(G, BLUE), "flat") + ln("M-36 -60l-8 -8M36 -60l8 -8", 2.5) + bubble(50, -90, "?", 18)
@sc("stare")
def _(): return fig(-40, GROUND, 1, "stand", pick(O, P), "flat") + ln("M-20 -40L40 -40", 2, "#9AA1B0").replace('stroke-width', 'stroke-dasharray="4 4" stroke-width') + fig(60, GROUND, .9, "stand", pick(G, BLUE), "sad", flip=True) + sweat(40, -60)
@sc("peek")
def _(): return S(rd(-20, -80, 70, 150, 4), "#B5794A") + bigface(-50, -20, .6, "open") + fig(80, GROUND, .7, "hold", pick(P, O), "open", pick(O, B), flip=True) + box(80, -10, .4, pick(RED, Y)) + txt(-80, -70, "!", 20)
@sc("sniff")
def _(): return put("dog", -20, 20, .55) + put("bag", 50, 20, .4) + ln("M20 0q6 -4 12 0M22 10q6 -4 12 0", 2, "#9AA1B0") + bubble(-40, -60, "?", 14)
@sc("grab")
def _(): return S(rd(-110, 20, 100, 50, 0), "#9CC8F0") + fig(-60, 60, .7, "up", pick(RED, O), "open") + fig(40, GROUND, 1, "give", pick(G, BLUE), "flat", flip=True) + S(cd(-28, -12, 8), "#FFE3C8") + txt(-60, -60, "!", 22)
@sc("toss")
def _(): return fig(-50, GROUND, 1, "give", pick(O, P), "smile") + ln("M-20 -20Q10 -70 50 -30", 2, "#9AA1B0").replace('stroke-width', 'stroke-dasharray="4 4" stroke-width') + key_(30, -50, .8) + fig(70, GROUND, 1, "up", pick(G, BLUE), "open", flip=True)
@sc("sort")
def _(): return "".join(bucket_(x, GROUND, 1.1, c) for x, c in [(-60, BLUE), (0, G), (60, Y)]) + S(rd(-66, -30, 12, 24, 3), "#9CC8F0") + S(rd(-4, -26, 14, 16, 3), "#C9CED8") + S(blob(60, -20, 10, random.Random(33), .2), "#E8D7B5") + arrow(-20, -60, 20, -60, pick(O, P), 3)
@sc("untie")
def _(): return ln("M-60 0Q-20 -30 0 0Q20 30 60 0", 6, "#C68B59") + ln("M0 0Q-14 20 -20 -10Q-6 -20 0 0", 6, "#C68B59") + fig(80, GROUND, .6, "point", pick(G, BLUE), "open", flip=True) + bubble(60, -60, "?", 14)
@sc("unpack")
def _(): return S(rd(-60, 20, 100, 40, 6), pick(RED, BLUE)) + S("M-60 20L-70 -20H50L40 20Z", pick(RED, BLUE)) + shirt(80, 0, .6) + S(rd(60, 40, 30, 20, 3), Y) + fig(-90, GROUND, .55, "sit", pick(G, O), "sleepy")
@sc("wander")
def _(): return S(f"M-110 {GROUND-10}H110V{GROUND}H-110Z", "#D9C49A") + "".join(building(x, GROUND - 10, 34, h, c, "") for x, h, c in [(-80, 80, "#F4E9C8"), (-40, 100, "#FDE6C8"), (40, 90, "#E8D7B5"), (85, 70, "#F4E9C8")]) + fig(0, GROUND - 10, .7, "walk", pick(O, P), "smile") + fig(20, GROUND - 10, .7, "walk", pick(G, BLUE), "smile", pick(O, B))
@sc("gather")
def _(): return f'<rect x="-110" y="-100" width="220" height="170" fill="#2E3650"/>' + S("M-10 40l10 -40l10 40Z", O) + S("M-6 40l6 -24l6 24Z", Y) + ln("M-20 44h40", 5, "#8B5A3C") + "".join(fig(x, GROUND, .55, "sit", c, "smile") for x, c in [(-70, BLUE), (-40, P), (40, G), (70, O)])
@sc("hatch")
def _(): return S(ed(0, 40, 60, 14), "#E8CF94") + S("M-30 40Q-30 0 0 -4Q30 0 30 40Z", C) + ln("M-30 10l10 6l10 -10l10 8l10 -6l10 8", 2.5) + S(cd(0, -10, 16), "#F3D34A") + dot(-5, -14, 2) + S("M4 -10l6 2l-6 3Z", O) + egg(60, 30, .8)
@sc("crooked")
def _(): return S(rd(-110, -100, 220, 170, 0), "#EADFCB") + f'<g transform="rotate(14 0 -20)">' + S(rd(-50, -60, 100, 70, 3), "#B5794A") + S(rd(-42, -52, 84, 54, 2), "#9CC8F0") + sun_(-10, -30, 10) + "</g>" + fig(80, GROUND, .6, "point", pick(G, BLUE), "open", flip=True)
@sc("spotted")
def _(): return fig(0, GROUND, 1.1, "stand", "#2E7DD1", "smile", pick(O, B)) + S("M-18 6L18 6L38 52H-38Z", "#2E7DD1") + "".join(S(cd(x, y, 4), C) for x, y in [(-20, 20), (0, 14), (18, 24), (-10, 36), (12, 40), (-28, 46), (26, 46)])
@sc("dull")
def _(): return put("table", 0, GROUND - 52, 1) + "".join(fig(x, GROUND, .65, "sit", c, "sleepy") for x, c in [(-60, BLUE), (60, G)]) + S(rd(-20, -24, 40, 8, 1), C) + zz(70, -60, 14) + wall_clock(0, -70, .6, 90, 180)
@sc("silent")
def _(): return f'<rect x="-110" y="-100" width="220" height="170" fill="#E4EEFA"/>' + "".join(tree(x, GROUND - 40, s_) for x, s_ in [(-80, 1), (-30, .8), (30, 1), (80, .8)]) + S(f"M-110 {GROUND-10}H110V{GROUND}H-110Z", "#C9E2C2") + crescent(0, -80, .4)
@sc("upset")
def _(): return fig(-20, GROUND, 1.05, "stand", pick(BLUE, G), "sad") + phone(30, -20, .7) + txt(30, -26, "!", 14, RED) + S(blob(-30, -94, 12, random.Random(9), .1), "#C9CED8")
@sc("grateful")
def _(): return fig(-30, GROUND, 1, "give", pick(P, O), "smile", pick(O, B)) + fig(40, GROUND, 1, "give", pick(G, BLUE), "smile", flip=True) + heart(0, -80, .8) + box(0, 10, .4, pick(Y, RED))
@sc("embarrassed")
def _(): return fig(0, GROUND, 1.1, "up", pick(O, P), "flat") + S(ed(-10, -18, 6, 4), "#F48C9B") + S(ed(10, -18, 6, 4), "#F48C9B") + sweat(30, -60) + "".join(fig(x, GROUND, .45, "point", c, "open") for x, c in [(-80, BLUE), (80, G)])
@sc("confused")
def _(): return fig(-20, GROUND, 1.05, "stand", pick(G, BLUE), "open") + "".join(txt(x, y, "?", 20) for x, y in [(-40, -90), (0, -100), (30, -80)]) + S(rd(40, -40, 60, 50, 3), "#3E6E4E") + ln("M48 -28l40 20M50 -10l30 -20", 2, C)
@sc("disappointed")
def _(): return f'<g transform="rotate(10 -20 {GROUND})">' + fig(-20, GROUND, 1.05, "stand", pick(BLUE, G), "sad") + "</g>" + S(rd(30, -40, 60, 70, 3), C) + txt(60, 0, "×", 30, RED) + S(blob(-40, -90, 12, random.Random(4), .1), "#9AA1B0")
@sc("relieved")
def _(): return fig(0, GROUND, 1.05, "stand", pick(G, BLUE), "smile") + ln("M24 -14q16 -4 26 4", 2.5, "#9AA1B0") + phone(-60, -30, .6) + heart(60, -60, .5) + sparkle(-60, -70, 8, Y)
@sc("annoyed")
def _(): return fig(-20, GROUND, 1.05, "stand", pick(RED, O), "flat") + wall_clock(60, -60, .8, 0, 120) + ln("M-48 -96l8 6M-30 -100v10M-12 -96l-8 6", 3, RED) + "".join(ln(f"M{x} 60v8", 3) for x in (-30, -26))
@sc("shocked")
def _(): return "".join(fig(x, GROUND, .9, "up", c, "open", h) for x, c, h in [(-30, pick(O, P), B), (30, pick(G, BLUE), pick(O, B))]) + tv(0, -70, .6, "!") + txt(0, -100, "!", 20)
@sc("fake")
def _(): return put("bag", -30, 20, .6) + S(rd(-30, -30, 30, 16, 3), "#F3C64A") + txt(-15, -18, "?", 12) + fig(60, GROUND, .9, "point", pick(G, BLUE), "flat", flip=True) + ln("M-80 -70l30 30M-50 -70l-30 30", 4, RED)
@sc("elderly")
def _(): return S(rd(-110, -100, 220, 170, 6), "#E4E6F0") + fig(-40, GROUND, .9, "stand", pick(LAV, "#9B7FD1"), "smile", "#D7DCE4") + ln("M-20 -20L-10 70", 3, "#8B5A3C") + fig(40, GROUND, .9, "sit", pick(G, BLUE), "smile", flip=True) + S(rd(20, 30, 60, 10, 2), "#5E7FB8")
@sc("hollow")
def _(): return S(rd(-40, -80, 80, 150, 10), "#8B5A3C") + S(ed(0, 0, 20, 30), "#3A2A1E") + owl_(0, 4, .6) + S(blob(0, -90, 50, random.Random(21), .2), "#7BC67E")
@sc("starving")
def _(): return fig(-20, GROUND, 1.05, "hold", pick(O, Y), "sad") + ln("M-34 0q14 8 28 0", 2.5, "#9AA1B0") + bubble(30, -80, "…", 16) + bowl(60, 30, .8, pick(RED, O))
@sc("rough")
def _(): return S(rd(-60, -80, 80, 150, 0), "#B8A578") + "".join(dot(x, y, 2.5, "#8B7B55") for x, y in [(-40, -60), (-20, -40), (-50, -20), (0, -50), (-30, 0), (-10, 20), (-44, 40), (4, 0)]) + fig(60, GROUND, .9, "point", pick(G, BLUE), "open", flip=True)
@sc("smelly")
def _(): return sock_(-20, 20, 1.4, pick(RED, "#9AA1B0")) + "".join(ln(f"M{x} -40q-8 -8 0 -16q8 -8 0 -16", 2.5, "#9BBF6A") for x in (-30, -10, 10)) + fig(70, GROUND, .8, "stand", pick(O, P), "sad", flip=True)
@sc("tight")
def _(): return fig(-20, GROUND, 1.05, "sit", pick(G, BLUE), "sad") + S(ed(28, GROUND - 4, 22, 9), RED) + S(rd(10, GROUND - 16, 24, 10, 4), RED) + ln("M54 50l10 -8M56 62h14M10 40l-6 -10", 3, RED) + sweat(-40, -40)
@sc("plain")
def _(): return "".join(shirt(x, -10, 1, c) for x, c in [(-50, C), (10, "#9AA1B0"), (70, "#2E3650")]) + ln("M-110 -60H110", 3, "#8B5A3C")
@sc("sadly")
def _(): return put("dog", 0, 20, .6) + drop(-14, -6, 4, "#9CC8F0") + S(rd(40, -40, 40, 80, 4), "#B5794A") + fig(70, GROUND, .6, "walk", pick(O, P), "smile")
@sc("angrily")
def _(): return fig(0, GROUND, 1.1, "up", pick(RED, O), "open") + ln("M-50 -90l-10 -10M-50 -76h-14M50 -90l10 -10M50 -76h14", 3, RED) + txt(0, -100, "!!", 20)
@sc("politely")
def _(): return f'<g transform="rotate(-15 -40 {GROUND})">' + fig(-40, GROUND, 1, "stand", B, "smile") + "</g>" + fig(50, GROUND, .9, "stand", pick(O, P), "smile", pick(O, B), flip=True) + bubble(60, -80, "?", 14) + bubble(-20, -86, "…", 14)
@sc("proudly")
def _(): return fig(0, GROUND, 1.1, "stand", pick(BLUE, G), "smile") + S(cd(0, 4, 12), "#F3C64A") + ln("M-8 -14L0 -6L8 -14", 3, RED) + "".join(sparkle(x, y, 8, Y) for x, y in [(-60, -60), (60, -40), (40, 20)]) + fig(-80, GROUND, .5, "up", pick(O, P), "open")
@sc("tightly")
def _(): return fig(-30, GROUND, 1, "give", pick(P, O), "smile", pick(O, B)) + fig(30, GROUND, .7, "give", pick(Y, O), "open", kid=True, flip=True) + S(cd(-4, -8, 8), "#FFE3C8") + S(f"M-110 {GROUND-6}H110V{GROUND}H-110Z", "#9AA1B0") + building(80, GROUND, 30, 80, "#F4E9C8", "")
@sc("deeply")
def _(): return bed_(0, GROUND, 1.2) + PP(-36, 22, .4, "sleepy", Y) + zz(10, -10, 24) + zz(40, -50, 18) + crescent(70, -70, .5)
@sc("regularly")
def _(): return calendar(ln("M-34 -14l4 4l8 -10", 3, G) + ln("M6 -14l4 4l8 -10", 3, G) + ln("M-34 6l4 4l8 -10", 3, G) + ln("M6 6l4 4l8 -10", 3, G)) + fig(-80, GROUND, .6, "run", pick(RED, O), "smile")
@sc("seriously")
def _(): return fig(-50, GROUND, 1, "point", pick(P, O), "flat", pick(O, B)) + "".join(fig(x, GROUND, .6, "sit", c, "flat") for x, c in [(20, G), (60, BLUE), (90, Y)]) + bubble(-30, -86, "!", 16)
@sc("hardly")
def _(): return f'<rect x="-110" y="-100" width="220" height="170" fill="#2E3650"/>' + bed_(0, GROUND, 1.2) + PP(-36, 22, .4, "open", Y) + wall_clock(60, -60, .7, 90, 0) + crescent(-70, -70, .5) + sweat(-20, -10)
@sc("unfortunately")
def _(): return building(0, GROUND, 140, 110, "#FDE6C8", "") + S(rd(-30, 0, 60, 70, 2), "#9AA1B0") + S(rd(-24, -14, 48, 18, 3), RED) + ln("M-16 -5h32", 3, C) + fig(-90, GROUND, .6, "stand", pick(G, BLUE), "sad")


# ---------- 追加の100語(11回目)の例文の絵 ----------
def hammer_(x, y, s=1, rot=-30):
    return f'<g transform="translate({f(x)} {f(y)}) rotate({rot}) scale({s})">' + S(rd(-4, -10, 8, 50, 3), "#B5794A") + S(rd(-18, -20, 36, 14, 3), "#9AA1B0") + "</g>"


def broom_(x, y, s=1, rot=20):
    return f'<g transform="translate({f(x)} {f(y)}) rotate({rot}) scale({s})">' + S(rd(-3, -70, 6, 70, 2), "#B5794A") + S("M-14 0H14L20 30H-20Z", "#E0B32E") + ln("M-12 8l-4 22M0 8v22M12 8l4 22", 1.5, "#B5894A") + "</g>"


def basket_(x, y, s=1):
    return ln(f"M{f(x-30*s)} {f(y-30*s)}Q{f(x)} {f(y-70*s)} {f(x+30*s)} {f(y-30*s)}", 4, "#B5794A") + S(f"M{f(x-34*s)} {f(y-30*s)}H{f(x+34*s)}L{f(x+26*s)} {f(y)}H{f(x-26*s)}Z", "#D9A66B") + ln(f"M{f(x-30*s)} {f(y-18*s)}h{f(60*s)}M{f(x-28*s)} {f(y-8*s)}h{f(56*s)}", 1.5, "#B5794A")


def jar_(x, y, s=1, fill="#F2A541"):
    return S(rd(x - 20 * s, y - 44 * s, 40 * s, 44 * s, 8), "#E4F2FF") + S(rd(x - 18 * s, y - 30 * s, 36 * s, 28 * s, 6), fill) + S(rd(x - 22 * s, y - 54 * s, 44 * s, 12 * s, 3), RED)


def planet_(x, y, s=1, col="#E4572E"):
    return S(cd(x, y, 24 * s), col) + f'<ellipse cx="{f(x)}" cy="{f(y)}" rx="{f(40*s)}" ry="{f(10*s)}" fill="none" stroke="{B}" stroke-width="2.5" opacity=".0"/>'


def shell_(x, y, s=1):
    return S(f"M{f(x)} {f(y+14*s)}L{f(x-22*s)} {f(y-6*s)}Q{f(x)} {f(y-30*s)} {f(x+22*s)} {f(y-6*s)}Z", "#F8C8B8") + ln(f"M{f(x)} {f(y+14*s)}L{f(x-12*s)} {f(y-18*s)}M{f(x)} {f(y+14*s)}V{f(y-22*s)}M{f(x)} {f(y+14*s)}L{f(x+12*s)} {f(y-18*s)}", 1.5, "#D98B78")


def feather_(x, y, s=1, rot=-30, col="#9CC8F0"):
    return f'<g transform="translate({f(x)} {f(y)}) rotate({rot}) scale({s})">' + S("M0 -40Q18 -10 4 30L0 36L-4 30Q-18 -10 0 -40Z", col) + ln("M0 -36V40", 2) + "</g>"


def trophy_(x, y, s=1):
    return S(f"M{f(x-18*s)} {f(y-50*s)}H{f(x+18*s)}V{f(y-34*s)}Q{f(x+18*s)} {f(y-20*s)} {f(x)} {f(y-18*s)}Q{f(x-18*s)} {f(y-20*s)} {f(x-18*s)} {f(y-34*s)}Z", "#F3C64A") + S(rd(x - 4 * s, y - 18 * s, 8 * s, 10 * s, 1), "#F3C64A") + S(rd(x - 14 * s, y - 8 * s, 28 * s, 8 * s, 2), "#B5794A")


@sc("king")
def _(): return castle_(60, GROUND, .7) + fig(-30, GROUND, 1.1, "stand", "#8E3B5C", "smile", "#8B5A3C") + crown_(-30, -42, .9) + S("M-56 0H-4L8 70H-68Z", "#C0392B") + S("M-38 -14Q-30 4 -22 -14Z", "#8B5A3C")
@sc("queen")
def _(): return "".join(fig(x, GROUND, .45, "wave", c, "smile") for x, c in [(-90, BLUE), (-70, G), (80, O)]) + fig(0, GROUND, 1.1, "wave", "#9B7FD1", "smile", pick(O, B)) + crown_(0, -42, .8) + S("M-20 6H20L40 70H-40Z", "#9B7FD1")
@sc("princess")
def _(): return fig(0, GROUND, 1.1, "stand", "#F4A6BD", "smile", "#E0B32E") + crown_(0, -42, .7) + S("M-18 6L18 6L44 70H-44Z", "#F4A6BD") + "".join(sparkle(x, y, 8, Y) for x, y in [(-60, -60), (60, -50), (-50, 30)])
@sc("twin")
def _(): return "".join(fig(x, GROUND, .9, "stand", pick(Y, O), "smile", B, kid=True) for x in (-30, 30)) + sparkle(0, -80, 10, Y)
@sc("guest")
def _(): return f'<rect x="-110" y="-100" width="220" height="170" fill="#2E3650"/>' + S(rd(-30, -70, 60, 140, 4), "#B5794A") + S(rd(-26, -66, 52, 132, 2), "#FFF3B0") + fig(-60, GROUND, .8, "wave", pick(G, BLUE), "smile") + fig(60, GROUND, .8, "wave", pick(P, O), "smile", pick(O, B), flip=True) + S(rd(70, -10, 20, 16, 3), RED)
@sc("customer")
def _(): return building(0, GROUND, 170, 120, "#FDE6C8", "") + S("M-85 -60H85L75 -40H-75Z", pick(BLUE, G)) + "".join(fig(x, GROUND, .55, "walk", c, "smile") for x, c in [(-60, P), (-30, O), (0, G), (30, BLUE), (60, Y)])
@sc("driver")
def _(): return bus(0, 20, .9) + PP(-50, -6, .35, "smile", "#2F4A86") + fig(80, GROUND, .55, "wave", pick(O, P), "smile", flip=True) + heart(-50, -60, .4)
@sc("singer")
def _(): return S(rd(-110, 40, 220, 30, 0), "#8E3B5C") + fig(0, 40, 1, "up", pick(P, RED), "open", pick(O, B)) + ln("M24 -50V20", 3, "#9AA1B0") + S(cd(24, -54, 6), "#3A4256") + note(-50, -60, 18, Y) + note(60, -40, 14, Y) + "".join(sparkle(x, -90, 8, Y) for x in (-80, 80))
@sc("scientist")
def _(): return fig(-30, GROUND, 1, "hold", C, "smile", "#D7DCE4") + glasses_(-30, -14, .45) + S("M20 -40H40V-10L56 30H4L20 -10Z", "#E4F2FF") + S("M10 10H50L56 30H4Z", "#5BC07A") + "".join(S(cd(x, y, 4), "#BDF0C9") for x, y in [(30, -50), (36, -64)])
@sc("baker")
def _(): return f'<rect x="-110" y="-100" width="220" height="170" fill="#2E3650"/>' + fig(-30, GROUND, 1.05, "give", C, "sleepy") + S("M-46 -38q-6 -20 10 -20q6 -12 16 0q16 0 10 20Z", C) + wall_clock(60, -60, .7, 120, 0) + loaf(40, 30, .8) + crescent(-80, -80, .4)
@sc("hammer")
def _(): return hammer_(30, -20, 1.6, -30) + S(rd(-70, 30, 100, 16, 2), "#D9A66B") + fig(-80, GROUND, .6, "give", pick(G, BLUE), "smile") + bubble(-70, -50, "?", 14)
@sc("nail")
def _(): return S(rd(-80, 20, 160, 50, 0), "#D9A66B") + ln("M0 20V-10", 4, "#9AA1B0") + S(rd(-8, -14, 16, 5, 2), "#9AA1B0") + hammer_(30, -40, 1.3, -60) + ln("M-14 -20l-8 -6M14 -20l8 -6", 2.5, O)
@sc("tape")
def _(): return S(cd(0, 0, 30), "#E4F2FF") + S(cd(0, 0, 14), C) + S("M28 -10L70 -6L70 8L28 10Z", "#E4F2FF") + box(-60, GROUND, .8, "#D9A66B") + fig(80, GROUND, .6, "point", pick(O, P), "open", flip=True)
@sc("glue")
def _(): return S(rd(-60, -40, 24, 60, 6), C) + S(rd(-54, -54, 12, 16, 3), O) + cup(40, 20, 1.2, pick(BLUE, P), True) + ln("M28 0l8 20l-6 10", 3, B) + sparkle(70, -30, 8, Y)
@sc("needle")
def _(): return ln("M-40 40L40 -40", 3, "#9AA1B0") + S(ed(34, -34, 6, 3), "none") + ln("M40 -40Q60 -50 70 -20Q80 20 40 40", 2, RED) + sparkle(-40, 40, 8, C) + fig(-80, GROUND, .6, "stand", pick(P, O), "open", pick(O, B)) + txt(-60, -50, "!", 22)
@sc("broom")
def _(): return S(f"M-110 {GROUND-10}H110V{GROUND}H-110Z", "#D9A66B") + fig(-30, GROUND, 1, "hold", pick(G, BLUE), "smile") + broom_(10, 40, 1.1, 30) + "".join(dot(x, 62, 2.5, "#8B5A3C") for x in (40, 50, 58))
@sc("sponge")
def _(): return S(rd(-30, -20, 60, 34, 6), "#F3D34A") + S(rd(-30, -20, 60, 10, 4), "#5BAA5B") + "".join(S(cd(x, y, r), "#E4F2FF") for x, y, r in [(-40, -30, 7), (36, -36, 5), (20, -50, 6)]) + plate(0, 50, 1.2)
@sc("basket")
def _(): return basket_(0, GROUND, 1.5) + "".join(S(cd(x, y, 12), RED) for x, y in [(-24, 12), (0, 8), (24, 12), (-12, 0), (12, 0)])
@sc("jar")
def _(): return jar_(0, GROUND, 1.5) + fig(-80, GROUND, .8, "hold", pick(G, BLUE), "sad") + sweat(-100, -50) + ln("M-30 -30l-6 -6M30 -30l6 -6", 2.5)
@sc("tray")
def _(): return fig(-20, GROUND, 1.05, "give", pick(P, O), "smile", pick(O, B)) + S(ed(30, -20, 40, 6), "#C9CED8") + cup(16, -26, .5) + cup(44, -26, .5)
@sc("earth")
def _(): return f'<rect x="-110" y="-100" width="220" height="170" fill="#1F2433"/>' + S(cd(-40, 0, 30), "#5E9ED6") + S(blob(-46, -8, 12, random.Random(1), .3), "#7BC67E") + S(cd(60, -40, 22), Y) + ln("M-40 -50A50 50 0 0 1 10 0", 2, "#9AA1B0").replace('stroke-width', 'stroke-dasharray="4 4" stroke-width')
@sc("planet")
def _(): return f'<rect x="-110" y="-100" width="220" height="170" fill="#1F2433"/>' + S(cd(0, 0, 36), "#C0502E") + S(cd(-10, -10, 8), "#A3401E") + S(cd(14, 10, 6), "#A3401E") + "".join(S(cd(x, y, 2), C) for x, y in [(-80, -70), (70, -60), (80, 40), (-70, 50)])
@sc("shadow")
def _(): return f'<rect x="-110" y="-100" width="220" height="170" fill="#FDE6C8"/>' + sun_(-80, 20, 16) + S(f"M-110 {GROUND-10}H110V{GROUND}H-110Z", "#D9C49A") + fig(-30, GROUND - 10, .9, "stand", pick(G, BLUE), "smile") + S(f"M-20 {GROUND-10}L110 {GROUND-26}L110 {GROUND-6}Z", "#8B7B55")
@sc("smoke")
def _(): return put("house", 0, 20, .6) + "".join(S(cd(x, y, r), "#C9CED8") for x, y, r in [(30, -50, 10), (40, -66, 14), (56, -84, 18)])
@sc("lightning")
def _(): return f'<rect x="-110" y="-100" width="220" height="170" fill="#3A4256"/>' + cloud(0, -70, 1.3, "#5A6178") + S("M10 -40L-10 0H6L-14 50L30 -10H12L24 -40Z", Y) + fig(-70, GROUND, .6, "point", pick(O, P), "open")
@sc("thunder")
def _(): return f'<rect x="-110" y="-100" width="220" height="170" fill="#596173"/>' + cloud(0, -70, 1.3, "#3A4256") + ln("M-60 -40l-10 -10M-60 -26h-16M60 -40l10 -10M60 -26h16", 3, Y) + fig(0, GROUND, 1, "up", pick(O, P), "open") + txt(40, -10, "!", 24, C)
@sc("mud")
def _(): return S(ed(0, 50, 90, 20), "#8B5A3C") + pig(0, 50, 1.1) + "".join(S(cd(x, y, 5), "#8B5A3C") for x, y in [(-30, 20), (20, 10), (40, 30)])
@sc("dust")
def _(): return shelf(0, GROUND, 1.2) + "".join(dot(x, y, 1.5, "#9AA1B0") for x in range(-40, 50, 8) for y in (-40, -6)) + ln("M50 -60q10 -6 20 0", 2, "#C9CED8") + fig(-90, GROUND, .55, "stand", pick(P, O), "sad", pick(O, B))
@sc("shell")
def _(): return S(f"M-110 {GROUND-30}H110V{GROUND}H-110Z", "#F3E2B3") + S(rd(-110, -20, 220, 60, 0), "#9CC8F0") + shell_(0, 40, 1.8) + sparkle(30, 0, 8, Y) + fig(-80, GROUND, .6, "point", pick(Y, O), "open", kid=True)
@sc("feather")
def _(): return feather_(0, 0, 1.6, -30, "#9CC8F0") + feather_(60, 30, .9, 20, "#F4A6BD") + "".join(sparkle(x, y, 6, C) for x, y in [(-50, -40), (40, -50)])
@sc("puzzle")
def _(): return S(rd(-60, -40, 120, 80, 3), "#9CC8F0") + "".join(ln(f"M{x} -40V40", 2, "#5E9ED6") for x in (-20, 20)) + ln("M-60 0H60", 2, "#5E9ED6") + S(rd(20, 0, 40, 40, 0), "#E4E6F0") + S(rd(70, 30, 30, 30, 3), "#9CC8F0") + "".join(fig(x, GROUND, .5, "up", c, "smile", kid=True) for x, c in [(-90, RED), (90, Y)])
@sc("secret")
def _(): return fig(-26, GROUND, 1, "point", pick(P, O), "smile", pick(O, B)) + fig(26, GROUND, 1, "stand", pick(G, BLUE), "open", flip=True) + ln("M-6 -24v-14", 3) + bubble(-50, -86, "…", 14) + txt(60, -80, "?", 18)
@sc("prize")
def _(): return trophy_(40, 0, 1.6) + fig(-40, GROUND, 1, "up", pick(RED, O), "smile", pick(O, B)) + "".join(sparkle(x, y, 8, Y) for x, y in [(70, -80), (0, -90), (80, -20)])
@sc("race")
def _(): return S(f"M-110 {GROUND-20}H110V{GROUND}H-110Z", "#E4572E") + ln("M-110 56H110", 2, C) + "".join(fig(x, GROUND - 6, .6, "run", c, "open") for x, c in [(-60, BLUE), (-20, G), (30, RED)]) + ln("M70 70V-20", 3) + ln("M70 -20h30v16h-30", 3) + S(rd(70, -20, 30, 16, 0), C)
@sc("noise")
def _(): return f'<rect x="-110" y="-100" width="220" height="170" fill="#2E3650"/>' + bed_(0, GROUND, 1) + PP(-30, 24, .4, "open") + ln("M50 -40l10 -6M54 -26h14M50 -12l10 6", 3, Y) + txt(80, -60, "?", 20, C)
@sc("sound")
def _(): return cloud(0, -70, 1.1, "#9AA1B0") + "".join(drop(x, -30, 5, "#9CC8F0") for x in (-40, -10, 20, 50)) + fig(-20, GROUND, .9, "stand", pick(G, BLUE), "sleepy") + note(50, 10, 16, "#5E9ED6") + heart(-60, -10, .4)
@sc("message")
def _(): return phone(-20, 0, 1.8) + S(rd(-40, -30, 40, 16, 6), "#5BC07A") + ln("M-34 -22h28", 2, C) + arrow(30, -20, 70, -40, pick(BLUE, P), 3) + fig(80, GROUND, .6, "stand", pick(P, O), "smile", pick(O, B), flip=True)
@sc("address")
def _(): return envelope(0, 0, 2) + ln("M-30 6h60M-30 16h40", 3, "#5E7FB8") + pencil_(60, 40, 1, -40)
@sc("list")
def _(): return S(rd(-40, -70, 80, 130, 3), C) + "".join(S(rd(-30, y, 8, 8, 1), "none") + ln(f"M-14 {y+4}h40", 3, "#9AA1B0") for y in (-50, -30, -10, 10, 30)) + ln("M-30 -46l3 3l6 -8M-30 -26l3 3l6 -8", 2.5, G) + put("bag", 70, 30, .3)
@sc("price")
def _(): return shirt(-20, -10, 1.3) + S(rd(20, -50, 50, 26, 3), "#FFF3B0") + txt(45, -32, "¥¥¥", 12, RED) + fig(80, GROUND, .6, "stand", pick(G, BLUE), "open", flip=True) + txt(80, -60, "!", 20)
@sc("knit")
def _(): return sofa(0, 40, .8) + fig(-10, 40, .8, "sit", pick(LAV, P), "smile", "#D7DCE4") + S(rd(10, 0, 40, 30, 6), RED) + ln("M10 -10L40 30M50 -10L20 30", 2.5, "#9AA1B0") + S(cd(60, 50, 10), RED)
@sc("sketch")
def _(): return put("mountain", 40, -40, .4) + fig(-50, GROUND, .9, "sit", pick(G, BLUE), "smile") + S(rd(-30, -20, 50, 40, 3), C) + ln("M-26 10L-10 -10L0 4L10 -6L16 10", 2) + pencil_(10, 20, .5, -40)
@sc("carve")
def _(): return pumpkin_(0, 20, 1.8) + S("M-20 6l6 -10l6 10ZM8 6l6 -10l6 10Z", "#3A2A1E") + S("M-16 26Q0 40 16 26Z", "#3A2A1E") + knife(60, -20, .8, 30)
@sc("connect")
def _(): return tv(30, -20, 1.2) + ln("M-80 40Q-40 60 0 30L20 10", 3) + S(rd(-90, 30, 20, 16, 3), "#3A4256") + S(rd(14, 4, 14, 10, 2), "#3A4256")
@sc("divide")
def _(): return cake(0, 30, 1.1) + ln("M0 -30V60M-60 16H60", 3, "#9AA1B0").replace('stroke-width', 'stroke-dasharray="5 4" stroke-width') + knife(60, -40, .8, 30)
@sc("add")
def _(): return S(rd(-90, -60, 180, 90, 4), "#3E6E4E") + txt(0, -6, "2 + 3 = ?", 30, C) + fig(80, GROUND, .6, "point", pick(P, O), "smile", flip=True)
@sc("calculate")
def _(): return S(rd(-30, -60, 60, 100, 6), "#3A4256") + S(rd(-22, -52, 44, 18, 2), "#BDF0C9") + "".join(S(rd(-22 + i * 16, -26 + j * 16, 12, 12, 2), "#C9CED8") for i in range(3) for j in range(4)) + fig(-80, GROUND, .6, "point", pick(G, BLUE), "open")
@sc("spell")
def _(): return S(rd(-90, -60, 180, 70, 4), "#3E6E4E") + "".join(S(rd(-70 + i * 30, -46, 24, 30, 3), C) + txt(-58 + i * 30, -26, ch, 16) for i, ch in enumerate("ABCDE")) + fig(-30, GROUND, .7, "stand", pick(Y, O), "open", kid=True) + bubble(-10, -10, "?", 0.1) if False else S(rd(-90, -60, 180, 70, 4), "#3E6E4E") + "".join(S(rd(-70 + i * 30, -46, 24, 30, 3), C) + txt(-58 + i * 30, -26, ch, 16) for i, ch in enumerate("ABCDE")) + fig(-40, GROUND, .6, "stand", pick(Y, O), "open", kid=True) + fig(60, GROUND, .6, "point", pick(P, O), "smile", pick(O, B), flip=True)
@sc("translate")
def _(): return S(rd(-90, -60, 70, 80, 3), C) + txt(-55, -20, "Hello", 14) + arrow(-14, -20, 14, -20, pick(BLUE, P), 3) + S(rd(20, -60, 70, 80, 3), C) + txt(55, -20, "こんにちは", 11) + fig(0, GROUND, .6, "stand", pick(G, BLUE), "smile")
@sc("pronounce")
def _(): return bigface(-30, -10, 1, "open") + S(ed(-30, 20, 14, 10), "#E07A86") + ln("M20 -10q10 -10 20 0M24 6q14 -14 28 0", 3, pick(BLUE, P)) + bubble(60, -60, "?", 16)
@sc("memorize")
def _(): return fig(-40, GROUND, 1, "hold", pick(G, BLUE), "sleepy") + S(rd(-20, -20, 40, 30, 3), C) + S(ed(40, -60, 40, 26), C) + "".join(S(rd(x, -66, 14, 12, 2), c) for x, c in [(16, RED), (34, Y), (52, BLUE)]) + S(cd(-10, -80, 4), C)
@sc("review")
def _(): return put("table", 0, GROUND - 52, 1) + S(rd(-40, -24, 60, 10, 2), C) + put("book", 20, -30, .2) + fig(-70, GROUND, .8, "sit", pick(Y, O), "open", kid=True) + arrow(70, -60, 40, -60, pick(BLUE, P), 3)
@sc("prepare")
def _(): return S(rd(-110, 20, 220, 50, 0), "#E8D7B5") + fig(-40, GROUND, 1, "give", pick(O, P), "smile") + S(rd(-10, 0, 60, 30, 6), "#9AA1B0") + carrot(60, 10, .6, 30) + S(cd(80, 20, 8), RED) + ln("M10 -10q-6 -10 0 -20M30 -10q-6 -10 0 -20", 3, "#C9CED8")
@sc("post")
def _(): return phone(0, -10, 1.8) + S(rd(-20, -40, 40, 30, 2), "#9CC8F0") + sun_(-6, -30, 6) + "".join(heart(x, y, .3) for x, y in [(50, -40), (60, -60), (70, -30)]) + fig(-80, GROUND, .6, "point", pick(P, O), "smile", pick(O, B))
@sc("reply")
def _(): return phone(0, -10, 1.8) + S(rd(-30, -40, 36, 14, 6), "#E4E6F0") + S(rd(-6, -20, 36, 14, 6), "#5BC07A") + arrow(60, 0, 30, -10, pick(BLUE, P), 3) + wall_clock(70, -60, .5, 0, 0)
@sc("introduce")
def _(): return fig(0, GROUND, 1, "point", pick(G, BLUE), "smile") + fig(-60, GROUND, .9, "wave", pick(O, P), "smile") + fig(60, GROUND, .9, "wave", pick(P, Y), "smile", pick(O, B), flip=True) + heart(-30, -80, .4) + heart(30, -80, .4)
@sc("recommend")
def _(): return fig(-40, GROUND, 1, "point", pick(O, P), "smile") + building(60, GROUND, 70, 90, "#FDE6C8", "") + S("M25 -20H95L90 -10H30Z", RED) + star(60, -60, 10, Y) + bubble(-20, -86, "!", 14)
@sc("compare")
def _(): return S(rd(-90, -50, 70, 60, 3), C) + sun_(-56, -24, 10) + S(rd(20, -50, 70, 60, 3), C) + sun_(54, -24, 10) + S(cd(66, -36, 4), RED) + txt(0, -20, "?", 22) + fig(0, GROUND, .6, "point", pick(G, BLUE), "open")
@sc("suggest")
def _(): return "".join(fig(x, GROUND, .7, "sit", c, "flat") for x, c in [(-60, BLUE), (60, G)]) + fig(0, GROUND, .8, "up", pick(O, P), "smile") + S(cd(0, -96, 12), "#FFF3B0") + cup(-30, 30, .5) + cup(30, 30, .5)
@sc("describe")
def _(): return fig(-50, GROUND, 1, "point", pick(O, P), "open") + fig(40, GROUND, .9, "hold", "#2F4A86", "smile", flip=True) + S(rd(10, -20, 40, 30, 3), C) + ln("M16 -10h28M16 0h20", 2, "#9AA1B0") + S(ed(-10, -70, 30, 20), C) + PP(-10, -66, .25, "flat", BLUE, "#FFE3C8")
@sc("continue")
def _(): return fig(-20, GROUND, 1, "hold", pick(Y, O), "open", kid=True) + put("book", 6, -20, .25) + arrow(40, -60, 80, -60, pick(BLUE, P), 3) + fig(80, GROUND, .6, "point", pick(P, O), "smile", pick(O, B), flip=True)
@sc("stop")
def _(): return ln("M-60 70V-60", 4, "#9AA1B0") + S(rd(-76, -100, 32, 60, 6), B) + S(cd(-60, -86, 8), RED) + S(cd(-60, -66, 8), "#5A6178") + fig(20, GROUND, .9, "stand", pick(Y, O), "open", kid=True) + fig(70, GROUND, .9, "wave", pick(P, O), "open", pick(O, B), flip=True) + txt(70, -80, "!", 20)
@sc("unlock")
def _(): return S(rd(-20, -70, 80, 140, 4), "#B5794A") + S(rd(36, -10, 16, 20, 3), "#C9CED8") + key_(54, 0, .7) + arrow(30, 30, 60, 30, pick(G, O), 3) + fig(-70, GROUND, .9, "point", pick(O, P), "open")
@sc("fasten")
def _(): return S(rd(-90, -40, 180, 110, 10), "#C9CED8") + fig(0, GROUND, 1, "sit", pick(G, BLUE), "smile") + ln("M-26 -16L24 30", 6, "#3A4256") + S(rd(14, 22, 16, 12, 2), "#9AA1B0") + S(rd(-110, -60, 40, 30, 4), "#9CC8F0") + plane(-90, -46, .2)
@sc("land")
def _(): return f'<rect x="-110" y="-100" width="220" height="170" fill="#DDEFFF"/>' + S(rd(-110, 40, 220, 30, 0), "#9AA1B0") + ln("M-80 55h30M-20 55h30M40 55h30", 3, C) + plane(-20, 10, 1) + arrow(-60, -30, -30, 0, "#9AA1B0", 2)
@sc("board")
def _(): return plane(40, -30, .9) + ln("M-40 70L10 -10", 8, "#C9CED8") + "".join(fig(x, y, .45, "walk", c, "smile") for x, y, c in [(-60, GROUND, O), (-40, 40, G), (-20, 10, P)]) + wall_clock(-80, -70, .5, 270, 0)
@sc("miss")
def _(): return bus(40, 30, .8) + lines_fast(100, 20, 3, 14, 6) + fig(-60, GROUND, 1, "run", pick(RED, O), "open") + sweat(-40, -70) + wall_clock(-80, -70, .5, 0, 150)
@sc("skip")
def _(): return S(f"M-110 {GROUND-6}H110V{GROUND}H-110Z", "#D9C49A") + fig(0, GROUND - 10, .9, "run", pick(P, Y), "smile", pick(O, B), kid=True) + ln("M-60 60q20 -30 40 0q20 -30 40 0", 2, "#9AA1B0") + note(60, -40, 14, pick(BLUE, P)) + building(90, GROUND, 30, 80, "#F4E9C8", "")
@sc("rise")
def _(): return f'<rect x="-110" y="-100" width="220" height="170" fill="#FFE0C2"/>' + sun_(40, 10, 26) + S("M-110 70V30Q0 10 110 30V70Z", "#5E7FB8") + arrow(40, -30, 40, -70, O, 3) + txt(-80, -70, "E", 18, "#5E7FB8")
@sc("sparkle")
def _(): return f'<rect x="-110" y="-100" width="220" height="170" fill="#1F2433"/>' + "".join(sparkle(x, y, r, Y) for x, y, r in [(-70, -60, 12), (-20, -80, 8), (30, -50, 14), (80, -70, 9), (-50, 0, 10), (60, 10, 8), (0, -10, 6)]) + S(f"M-110 {GROUND-10}Q0 {GROUND-30} 110 {GROUND-10}V{GROUND}H-110Z", "#2E3650")
@sc("fragile")
def _(): return box(0, GROUND, 1.6, "#D9A66B") + S(rd(-30, -10, 60, 24, 2), C) + S("M-14 -4h8v10h-8zM6 -4h8v10h-8z", "none") + cup(0, 2, .5, RED, False) + ln("M-8 4l-6 8M8 4l6 8", 2, RED) + fig(80, GROUND, .6, "point", pick(G, BLUE), "open", flip=True) + txt(80, -60, "!", 20)
@sc("stiff")
def _(): return fig(0, GROUND, 1.1, "stand", pick(BLUE, G), "sad") + ln("M-14 -8l-8 -8M14 -8l8 -8M-16 0h-12M16 0h12", 2.5, RED) + laptop(70, 40, .6)
@sc("blunt")
def _(): return knife(-10, -20, 2, 0) + tomato(30, 40, 1) + ln("M10 20q10 10 20 0", 2, "#9AA1B0") + fig(-80, GROUND, .7, "stand", pick(O, P), "sad") + txt(60, -40, "?", 20)
@sc("dim")
def _(): return f'<rect x="-110" y="-100" width="220" height="170" fill="#5A5048"/>' + lamp_(-60, GROUND, .8, False) + S(cd(-60, -40, 26), "#8A7A5A") + fig(30, GROUND, .9, "stand", "#7A7068", "flat") + bed_(70, GROUND, .3)
@sc("ordinary")
def _(): return put("house", -50, 10, .4) + fig(20, GROUND, .8, "walk", pick(G, BLUE), "smile") + sun_(80, -70, 14) + tree(80, GROUND - 40, .6)
@sc("strict")
def _(): return fig(-40, GROUND, 1.05, "point", "#3A4256", "flat") + glasses_(-40, -16, .45) + ln("M-52 -26l8 3M-28 -26l-8 3", 3) + "".join(fig(x, GROUND, .5, "sit", c, "sad", kid=True) for x, c in [(30, BLUE), (60, Y), (90, P)])
@sc("talkative")
def _(): return fig(-30, GROUND, 1, "point", pick(P, O), "open", pick(O, B)) + "".join(bubble(x, y, "…", 12) for x, y in [(-10, -90), (30, -70), (60, -96)]) + fig(70, GROUND, .8, "stand", pick(G, BLUE), "sleepy", flip=True)
@sc("chewy")
def _(): return S(ed(-20, 20, 40, 24), "#F4E4C8") + S(ed(-20, 14, 34, 14), "#FAF0DC") + ln("M10 10Q30 -10 50 10", 4, "#F4E4C8") + S(ed(56, 10, 14, 12), "#F4E4C8") + heart(70, -50, .5)
@sc("creamy")
def _(): return bowl(0, 30, 2, C) + S(ed(0, 0, 50, 10), "#FFF3E0") + ln("M-30 0q20 -10 40 0", 3, "#F4D9A0") + spoon_(60, -20, 1.2, 30) + sparkle(-60, -40, 8, Y)
@sc("mild")
def _(): return plate(0, 30, 1.8) + S("M0 6Q50 6 50 26Q40 44 0 40Q10 26 0 6Z", "#E0A458") + S("M-50 26Q-50 6 0 6Q10 26 0 40Q-40 44 -50 26Z", C) + fig(-90, GROUND, .55, "stand", pick(Y, O), "smile", kid=True) + heart(70, -40, .5)
@sc("rotten")
def _(): return S(cd(0, 10, 34), "#9B7B4A") + S(cd(-10, 0, 10), "#6B5B3A") + S(cd(14, 20, 8), "#6B5B3A") + ln("M0 -24v-10", 3, "#5E3B22") + "".join(ln(f"M{x} -40q-8 -8 0 -16q8 -8 0 -16", 2.5, "#9BBF6A") for x in (-30, 30)) + S(ed(50, 30, 6, 4), "#3A3A3A")
@sc("burnt")
def _(): return S(rd(-34, -30, 68, 68, 12), "#3A2A1E") + S(rd(-28, -24, 56, 56, 10), "#5E3B22") + "".join(ln(f"M{x} -40q-6 -10 0 -20", 3, "#5A6178") for x in (-20, 0, 20)) + fig(-80, GROUND, .7, "stand", pick(G, BLUE), "sad") + plate(0, 50, 1.2)
@sc("stormy")
def _(): return f'<rect x="-110" y="-100" width="220" height="170" fill="#2E3650"/>' + cloud(-20, -70, 1.3, "#3A4256") + S("M20 -40L6 -10H18L4 20L40 -20H26L36 -40Z", Y) + "".join(ln(f"M{x} -20l-12 30", 3, "#9CC8F0") for x in (-80, -50, -20, 60, 90)) + sea(-110, 110, 50) + boat(-40, 40, .5)
@sc("chilly")
def _(): return f'<rect x="-110" y="-100" width="220" height="170" fill="#E4EEFA"/>' + fig(0, GROUND, 1.05, "hold", pick(BLUE, "#3A4256"), "sad") + ln("M-40 -10l-6 2l6 2M40 -10l6 2l-6 2", 2.5, "#5E9ED6") + "".join(S(f"M{x} {y}q8 -8 12 4q-8 6 -12 -4Z", O) for x, y in [(-70, -50), (60, -40), (70, 20)]) + sun_(-80, -80, 10)
@sc("invisible")
def _(): return f'<rect x="-110" y="-100" width="220" height="170" fill="#DDEFFF"/>' + "".join(ln(f"M-100 {y}q40 -10 80 0t80 0t80 0", 2.5, "#B8D8F4").replace('stroke-width', 'stroke-dasharray="6 6" stroke-width') for y in (-60, -20, 20)) + fig(0, GROUND, .8, "up", pick(Y, O), "smile") + txt(70, -70, "?", 20)
@sc("hidden")
def _(): return shelf(0, GROUND, 1.4) + S(rd(10, -60, 50, 120, 0), "#3A2A1E") + S(rd(12, -58, 46, 116, 0), "#5E3B22") + fig(-80, GROUND, .6, "point", pick(G, BLUE), "open") + txt(36, 0, "?", 22, Y)
@sc("local")
def _(): return building(0, GROUND, 140, 100, "#FDE6C8", "") + S("M-70 -40H70L60 -26H-60Z", RED) + "".join(fig(x, GROUND, .55, "sit", c, "smile") for x, c in [(-40, BLUE), (40, G)]) + S(rd(-20, 20, 40, 10, 2), "#B5794A") + put("house", -90, 10, .15) + put("house", 90, 10, .15)
@sc("foreign")
def _(): return put("book", -40, 0, .4) + txt(30, -30, "¿?", 18) + txt(60, 0, "ß", 16) + txt(30, 30, "語", 18) + txt(70, -50, "é", 16) + fig(-90, GROUND, .55, "hold", pick(O, P), "smile")
@sc("extra")
def _(): return bed_(0, GROUND, 1.2) + S(rd(-60, 16, 40, 20, 8), C) + S(rd(-50, -10, 40, 20, 8), "#9CC8F0") + txt(-10, -30, "+1", 18, G) + fig(80, GROUND, .6, "point", pick(G, BLUE), "smile", flip=True)
@sc("whole")
def _(): return S(cd(0, 10, 40), "#E0A458") + S(cd(0, 10, 34), "#E4572E") + "".join(S(cd(x, y, 6), "#C0392B") for x, y in [(-16, 0), (14, -2), (0, 20), (-18, 26)]) + fig(-80, GROUND, .8, "stand", pick(G, BLUE), "smile") + S(ed(-80, -20, 6, 4), "#F4A6BD") + txt(70, -50, "!", 22)
@sc("slightly")
def _(): return S(rd(-60, -80, 100, 150, 0), "#EADFCB") + S(rd(-40, -70, 50, 140, 2), "#B5794A") + S("M10 -70L30 -64V64L10 70Z", "#8B5A3C") + ln("M12 -70V70", 3, "#FFF3B0") + fig(70, GROUND, .6, "point", pick(G, BLUE), "open", flip=True)
@sc("completely")
def _(): return fig(-20, GROUND, 1.05, "up", pick(O, P), "open") + ln("M-50 -80l-8 -6M10 -80l8 -6", 2.5) + calendar(S(cd(10, 0, 14), "none").replace(f'stroke="{B}"', f'stroke="{RED}"')).replace('<g', '<g transform="translate(60 -10) scale(.4)"', 1) if False else fig(-30, GROUND, 1.05, "up", pick(O, P), "open") + ln("M-60 -90l-8 -6M0 -90l8 -6", 2.5) + cake(60, GROUND, .7) + txt(60, -30, "!", 22) + txt(-30, -100, "!!", 18)
@sc("mostly")
def _(): return f'<rect x="-110" y="-100" width="220" height="170" fill="#9CC8F0"/>' + sun_(-40, -40, 24) + cloud(70, -70, .7, C) + S(f"M-110 {GROUND-20}H110V{GROUND}H-110Z", "#7BC67E")
@sc("daily")
def _(): return laptop(10, 10, 1.3) + calendar("").replace("<g", '<g transform="translate(-80 -60) scale(.35)"', 1) if False else laptop(10, 10, 1.3) + envelope(10, -20, .6) + "".join(S(rd(-100 + i * 20, -90, 16, 16, 3), "#5BC07A") for i in range(7)) + "".join(ln(f"M{-96 + i * 20} -82l3 3l6 -6", 2, C) for i in range(7))
@sc("occasionally")
def _(): return building(10, GROUND, 140, 110, "#FDE6C8", "") + S("M-60 -40H80L70 -26H-50Z", "#E4572E") + "".join(fig(x, GROUND, .55, "walk", c, "smile", h) for x, c, h in [(-80, BLUE, B), (-56, P, pick(O, B))]) + S(rd(-10, 20, 40, 40, 2), "#9CC8F0")
@sc("indoors")
def _(): return S(rd(-110, -100, 220, 170, 0), "#FDE6C8") + S(rd(30, -70, 60, 50, 3), "#9CA8BC") + "".join(ln(f"M{x} -64l-4 10", 2, "#DDEFFF") for x in (44, 60, 76)) + "".join(fig(x, GROUND, .55, "sit", c, "smile", kid=True) for x, c in [(-60, RED), (-20, BLUE)]) + S(rd(-50, 50, 30, 16, 3), Y)
@sc("backward")
def _(): return fig(0, GROUND, 1, "walk", pick(G, BLUE), "open", flip=True) + arrow(-20, 30, -70, 30, pick(O, RED), 4) + S(cd(60, 50, 12), RED) if False else fig(20, GROUND, 1, "stand", pick(G, BLUE), "open") + arrow(-10, 40, -70, 40, pick(O, RED), 4) + S(rd(50, 50, 40, 20, 3), "#C9CED8") + txt(-40, -40, "1", 18)
@sc("forward")
def _(): return "".join(fig(x, GROUND, .7, "walk", c, "smile") for x, c in [(-60, BLUE), (-20, G), (20, P)]) + arrow(40, 20, 90, 20, pick(O, RED), 4) + fig(-90, GROUND, .55, "point", "#2F4A86", "smile")
@sc("sideways")
def _(): return S(f"M-110 {GROUND-30}H110V{GROUND}H-110Z", "#F3E2B3") + crab_(0, 50, 1.5) + arrow(-70, 30, -100, 30, pick(O, RED), 3) + arrow(70, 30, 100, 30, pick(O, RED), 3)
@sc("halfway")
def _(): return S("M-110 70L0 -70L110 70Z", "#7BC67E") + S("M-30 -32L0 -70L30 -32Z", C) + fig(-50, 10, .45, "walk", pick(RED, O), "smile") + ln("M-110 0H110", 2, "#9AA1B0").replace('stroke-width', 'stroke-dasharray="6 5" stroke-width') + flag_(0, -70, .25, RED)


# ---------- 追加の100語(12回目)の例文の絵 ----------
def hamster_(x, y, s=1):
    c = "#E9B07A"
    return S(ed(x, y - 14 * s, 20 * s, 14 * s), c) + S(ed(x + 2 * s, y - 10 * s, 12 * s, 8 * s), "#FFF3E0") + S(cd(x - 12 * s, y - 26 * s, 5 * s), c) + S(cd(x + 10 * s, y - 26 * s, 5 * s), c) + dot(x - 8 * s, y - 18 * s, 1.8 * s) + dot(x + 6 * s, y - 18 * s, 1.8 * s) + S(cd(x - 1 * s, y - 12 * s, 1.8 * s), "#F48C9B")


def peacock_(x, y, s=1):
    o = "".join(S(ed(x + math.cos(a) * 46 * s, y - 40 * s + math.sin(a) * 46 * s, 12 * s, 18 * s), "#2FA36B") + S(cd(x + math.cos(a) * 52 * s, y - 40 * s + math.sin(a) * 52 * s, 5 * s), "#5BC0EB") for a in [3.4 + i * 0.32 for i in range(9)])
    return o + S(ed(x, y - 26 * s, 12 * s, 20 * s), "#2E5FB8") + ln(f"M{f(x)} {f(y-44*s)}V{f(y-60*s)}", 6 * s, "#2E5FB8") + S(cd(x, y - 62 * s, 7 * s), "#2E5FB8") + dot(x - 2 * s, y - 64 * s, 1.5 * s) + ln(f"M{f(x-4*s)} {f(y)}V{f(y+10*s)}M{f(x+4*s)} {f(y)}V{f(y+10*s)}", 2, O)


def flamingo_(x, y, s=1):
    p = "#F48C9B"
    return ln(f"M{f(x)} {f(y)}V{f(y-40*s)}", 2.5, p) + ln(f"M{f(x)} {f(y-22*s)}l{f(10*s)} -6l{f(-8*s)} -8", 2.5, p) + S(ed(x + 4 * s, y - 48 * s, 18 * s, 10 * s), p) + ln(f"M{f(x-8*s)} {f(y-50*s)}Q{f(x-20*s)} {f(y-80*s)} {f(x-6*s)} {f(y-86*s)}", 4 * s, p) + S(cd(x - 6 * s, y - 86 * s, 5 * s), p) + S(f"M{f(x-10*s)} {f(y-86*s)}l-6 6l4 -1Z", B)


def seal_(x, y, s=1):
    g = "#8C939F"
    return S(f"M{f(x-30*s)} {f(y)}Q{f(x-36*s)} {f(y-30*s)} {f(x-10*s)} {f(y-34*s)}Q{f(x+20*s)} {f(y-24*s)} {f(x+40*s)} {f(y-6*s)}L{f(x+50*s)} {f(y-12*s)}L{f(x+48*s)} {f(y+2*s)}Z", g) + S(cd(x - 20 * s, y - 36 * s, 12 * s), g) + dot(x - 24 * s, y - 38 * s, 2 * s) + dot(x - 16 * s, y - 38 * s, 2 * s) + S(cd(x - 20 * s, y - 32 * s, 2 * s), B)


def polarbear_(x, y, s=1):
    return bear_(x, y, s).replace("#8B5A3C", "#F4F4F4").replace("#D9B38C", "#E4E6F0")


def dino_(x, y, s=1, col="#6FBF73"):
    o = S(f"M{f(x-50*s)} {f(y-30*s)}Q{f(x-10*s)} {f(y-60*s)} {f(x+20*s)} {f(y-40*s)}L{f(x+30*s)} {f(y-90*s)}Q{f(x+40*s)} {f(y-104*s)} {f(x+50*s)} {f(y-90*s)}L{f(x+40*s)} {f(y-30*s)}Q{f(x+30*s)} {f(y-10*s)} {f(x)} {f(y-14*s)}Q{f(x-30*s)} {f(y-14*s)} {f(x-50*s)} {f(y-30*s)}Z", col)
    o += "".join(S(rd(x + dx * s, y - 20 * s, 10 * s, 20 * s, 3), col) for dx in (-20, 0, 16))
    return o + dot(x + 42 * s, y - 92 * s, 2 * s) + "".join(S(f"M{f(x+dx*s)} {f(y-48*s+dx*0.2*s)}l6 -10l6 10Z", "#F3C64A") for dx in (-30, -16, -2))


def worm_(x, y, s=1):
    return ln(f"M{f(x-20*s)} {f(y)}q8 -10 16 0t16 0t14 -4", 6 * s, "#E8866B") + dot(x + 26 * s, y - 6 * s, 1.5 * s)


def statue_(x, y, s=1):
    g = "#B8C0CC"
    return S(rd(x - 24 * s, y - 30 * s, 48 * s, 30 * s, 2), "#9AA1B0") + fig(x, y - 30 * s, .9 * s, "up", g, "flat", g).replace("#FFE3C8", g).replace(B, "#8C939F")


def fountain_(x, y, s=1):
    return S(ed(x, y - 8 * s, 60 * s, 12 * s), "#C9CED8") + S(ed(x, y - 12 * s, 52 * s, 8 * s), "#9CC8F0") + S(rd(x - 6 * s, y - 50 * s, 12 * s, 40 * s, 3), "#C9CED8") + ln(f"M{f(x)} {f(y-50*s)}Q{f(x-30*s)} {f(y-80*s)} {f(x-40*s)} {f(y-16*s)}M{f(x)} {f(y-50*s)}Q{f(x+30*s)} {f(y-80*s)} {f(x+40*s)} {f(y-16*s)}", 3, "#5E9ED6")


def lighthouse_(x, y, s=1):
    return S(f"M{f(x-16*s)} {f(y)}L{f(x-10*s)} {f(y-90*s)}H{f(x+10*s)}L{f(x+16*s)} {f(y)}Z", C) + "".join(S(f"M{f(x-15*s+i)} {f(y-yy*s)}H{f(x+15*s-i)}V{f(y-yy*s-12*s)}H{f(x-15*s+i)}Z", RED) for i, yy in ((1, 20), (2, 50))) + S(rd(x - 12 * s, y - 106 * s, 24 * s, 16 * s, 2), Y) + S(f"M{f(x-14*s)} {f(y-106*s)}L{f(x)} {f(y-118*s)}L{f(x+14*s)} {f(y-106*s)}Z", RED)


def iceberg_(x, y, s=1):
    return S(f"M{f(x-40*s)} {f(y)}L{f(x-20*s)} {f(y-50*s)}L{f(x)} {f(y-30*s)}L{f(x+16*s)} {f(y-70*s)}L{f(x+44*s)} {f(y)}Z", "#E4F2FF") + f'<path d="M{f(x-50*s)} {f(y)}L{f(x-30*s)} {f(y+40*s)}H{f(x+40*s)}L{f(x+56*s)} {f(y)}Z" fill="#BFE0FF" opacity=".7"/>'


def doorbell_(x, y, s=1):
    return S(rd(x - 10 * s, y - 16 * s, 20 * s, 32 * s, 4), "#C9CED8") + S(cd(x, y, 6 * s), Y)


def mailbox_(x, y, s=1):
    return ln(f"M{f(x)} {f(y)}V{f(y-50*s)}", 5, "#8B5A3C") + S(f"M{f(x-24*s)} {f(y-50*s)}V{f(y-74*s)}Q{f(x-24*s)} {f(y-86*s)} {f(x-6*s)} {f(y-86*s)}H{f(x+24*s)}V{f(y-50*s)}Z", RED) + ln(f"M{f(x+24*s)} {f(y-80*s)}v-14h10v8", 3, Y)


@sc("captain")
def _(): return sea(-110, 110, 30) + ship(0, 30, .8) + fig(-6, -20, .5, "hold", C, "smile") + S(rd(-14, -54, 16, 5, 2), "#2F4A86") + S(cd(-20, -30, 8), "none")
@sc("actor")
def _(): return S(rd(-110, 30, 220, 40, 0), "#8E3B5C") + fig(0, 30, 1, "up", pick(BLUE, "#3A4256"), "smile") + "".join(sparkle(x, y, 8, Y) for x, y in [(-60, -60), (60, -50)]) + "".join(fig(x, GROUND, .35, "up", c, "open") for x, c in [(-80, O), (-60, G), (70, P), (90, BLUE)])
@sc("author")
def _(): return put("book", -20, 10, .45) + fig(60, GROUND, .9, "hold", pick(G, BLUE), "smile", "#D7DCE4", flip=True) + pencil_(40, -30, .6, -40) + bubble(-60, -70, "?", 16)
@sc("hero")
def _(): return fig(-10, GROUND, 1.1, "up", pick(RED, BLUE), "smile") + S("M-26 -2Q-50 40 -40 70H20Q30 40 6 -2Z", RED) + star(-10, 20, 8, Y) + fig(70, GROUND, .55, "up", pick(Y, O), "open", kid=True, flip=True) + heart(60, -50, .5)
@sc("passenger")
def _(): return bus(0, 30, 1.1) + "".join(PP(x, -6, .22, "smile", c) for x, c in [(-44, O), (-18, G), (8, P), (34, BLUE)])
@sc("visitor")
def _(): return S("M-90 -30L0 -70L90 -30Z", "#5E4A3A") + S(rd(-70, -30, 140, 60, 0), "#C0392B") + "".join(fig(x, GROUND, .55, "walk", c, "smile") for x, c in [(-70, BLUE), (-40, O), (40, G), (70, P)]) + camera(-40, -10, .4)
@sc("nephew")
def _(): return fig(-30, GROUND, 1, "give", pick(G, BLUE), "smile") + fig(40, GROUND, .6, "up", pick(Y, O), "open", kid=True, flip=True) + cake(40, -50, .3) + txt(40, -90, "5", 18, RED)
@sc("niece")
def _(): return fig(-30, GROUND, 1, "give", pick(P, O), "smile", pick(O, B)) + box(10, -6, .5, pick(RED, Y)) + fig(50, GROUND, .6, "up", pick(Y, LAV), "open", pick(O, B), kid=True, flip=True) + heart(40, -70, .5)
@sc("forehead")
def _(): return bed_(0, GROUND, 1.1) + PP(-34, 22, .45, "sleepy", Y) + S(ed(-34, 4, 10, 4), "#F48C9B") + fig(50, GROUND, .9, "give", pick(P, O), "sad", pick(O, B), flip=True) + ln("M-50 -10l-6 -8M-40 -14l0 -10", 2.5, RED)
@sc("chest")
def _(): return fig(0, GROUND, 1.1, "hold", pick(BLUE, G), "sad") + ln("M-30 -10l-10 -6M30 -10l10 -6M-30 4h-12M30 4h12", 2.5, RED) + sweat(30, -50)
@sc("eyebrow")
def _(): return bigface(0, -10, 1.3, "open") + ln("M-34 -46q10 -10 20 0M14 -46q10 -10 20 0", 4, "#5E3B22") + txt(60, -60, "?", 22)
@sc("chimney")
def _(): return f'<rect x="-110" y="-100" width="220" height="170" fill="#2E3650"/>' + put("house", 0, 30, .6) + S(rd(30, -60, 20, 40, 0), RED) + fig(40, -60, .4, "up", RED, "smile", C) + "".join(snowflake(x, y, 5) for x, y in [(-80, -70), (80, -40), (-60, -10)])
@sc("gate")
def _(): return ln("M-80 70V-40M80 70V-40", 8, "#8B5A3C") + "".join(ln(f"M{x} 70V-20", 3, "#5E3B22") for x in range(-70, 80, 14)) + ln("M-80 -10H80M-80 40H80", 4, "#5E3B22") + put("house", 0, -60, .3) + arrow(60, 0, 20, 0, pick(O, RED), 3)
@sc("mailbox")
def _(): return mailbox_(0, GROUND, 1.4) + envelope(-4, -86, .5) + fig(-80, GROUND, .6, "point", pick(G, BLUE), "smile")
@sc("doorbell")
def _(): return S(rd(-20, -80, 80, 150, 4), "#B5794A") + doorbell_(-50, -20, 1.2) + ln("M-70 -40l-10 -8M-70 -20h-14M-30 -40l10 -8", 3, Y) + fig(-90, GROUND, .5, "point", pick(O, P), "smile")
@sc("ceiling")
def _(): return S(rd(-110, -100, 220, 24, 0), "#E8D7B5") + ln("M0 -76V-40", 1.5) + S(cd(0, -36, 7), B) + ln("M-6 -38l-8 -6M-6 -34l-10 0M-6 -30l-8 6M6 -38l8 -6M6 -34l10 0M6 -30l8 6", 1.5) + fig(-50, GROUND, 1, "point", pick(P, O), "open", pick(O, B)) + txt(60, -20, "!", 22)
@sc("statue")
def _(): return S(f"M-110 {GROUND-10}H110V{GROUND}H-110Z", "#9EC79F") + statue_(0, GROUND - 10, 1.2) + tree(-80, GROUND - 50, .7) + bench(70, GROUND - 10, .6)
@sc("fountain")
def _(): return S(f"M-110 {GROUND-6}H110V{GROUND}H-110Z", "#C9CED8") + fountain_(0, 50, 1.3) + fig(-80, GROUND, .55, "up", pick(Y, O), "open", kid=True) + fig(80, GROUND, .55, "up", pick(RED, P), "open", kid=True, flip=True)
@sc("traffic light")
def _(): return ln("M0 70V-40", 5, "#9AA1B0") + S(rd(-16, -96, 32, 70, 6), B) + S(cd(0, -82, 9), "#5A6178") + S(cd(0, -60, 9), "#5A6178") + S(cd(0, -38, 9), "#3DDC84") + fig(-60, GROUND, .8, "walk", pick(O, P), "smile") + arrow(-40, 40, -10, 40, "#3DDC84", 3)
@sc("crosswalk")
def _(): return S(rd(-110, 0, 220, 60, 0), "#9AA1B0") + "".join(S(rd(-50 + i * 24, 4, 14, 52, 0), C) for i in range(5)) + fig(-10, 50, .7, "walk", pick(Y, O), "smile", kid=True) + fig(20, 50, .8, "walk", pick(P, O), "smile", pick(O, B))
@sc("lighthouse")
def _(): return f'<rect x="-110" y="-100" width="220" height="170" fill="#FDE6C8"/>' + sea(-110, 110, 40) + S("M-110 70V20Q0 -10 60 40L110 70Z", "#7BC67E") + lighthouse_(0, 10, 1) + f'<path d="M12 -90L110 -110V-60Z" fill="#FFF3B0" opacity=".7"/>'
@sc("valley")
def _(): return S("M-110 70V-60L-20 50H20L110 -60V70Z", "#7BC67E") + S("M-110 -60L-20 50L-30 -40Z", "#5E8B5E") + ln("M-14 70Q0 40 0 10Q0 -10 10 -20", 8, "#5E9ED6") + sun_(0, -70, 14)
@sc("ocean")
def _(): return f'<rect x="-110" y="-100" width="220" height="170" fill="#DDEFFF"/>' + S(rd(-110, -30, 220, 100, 0), "#3E7DD1") + "".join(ln(f"M{x} {y}q10 -6 20 0", 2.5, C) for x, y in [(-80, -10), (-20, 10), (40, -6), (60, 40), (-60, 40)]) + boat(-40, -34, .3) + whale_(40, 30, .5)
@sc("iceberg")
def _(): return f'<rect x="-110" y="-100" width="220" height="170" fill="#DDEFFF"/>' + S(rd(-110, 10, 220, 60, 0), "#3E7DD1") + iceberg_(20, 10, 1.3) + ship(-60, 4, .35) + txt(-30, -40, "!", 22)
@sc("footprint")
def _(): return S(rd(-110, -100, 220, 170, 0), "#F4F8FC") + "".join(S(ed(x, y, 7, 11), "#C9D6E6") + S(cd(x, y - 14, 3), "#C9D6E6") for x, y in [(-70, 50), (-50, 30), (-30, 50), (-10, 30), (10, 50), (30, 30), (50, 50)]) + "".join(snowflake(x, y, 6) for x, y in [(-80, -60), (60, -70)]) + tree(80, -20, .5)
@sc("steak")
def _(): return S(ed(0, 30, 60, 18), C) + S(blob(-4, 20, 30, random.Random(17), .15), "#8B4A2B") + ln("M-20 10l30 20M-10 4l30 20", 3, "#5E2E1A") + fork_(-60, -20, 1, -20) + knife(60, -20, .8, 60)
@sc("dumpling")
def _(): return plate(0, 40, 1.6) + "".join(S(f"M{x-16} 30Q{x} 0 {x+16} 30Z", "#F4E9C8") + ln(f"M{x-10} 22q5 -6 10 0q5 -6 10 0", 1.5, "#D9C49A") for x in (-30, 0, 30)) + "".join(fig(x, GROUND, .5, "give", c, "smile") for x, c in [(-90, BLUE), (90, O)])
@sc("muffin")
def _(): return S("M-30 0H30L22 50H-22Z", "#F4A6BD") + ln("M-20 0l4 50M0 0v50M20 0l-4 50", 1.5, "#D98B9B") + S(blob(0, -10, 32, random.Random(23), .12), "#C68B59") + "".join(S(cd(x, y, 4), "#4A5DB8") for x, y in [(-14, -14), (6, -22), (16, -6), (-4, -2)])
@sc("peanut")
def _(): return elephant_(-20, GROUND, 1) + "".join(S(f"M{x-8} {y}a7 7 0 1 1 8 -8a7 7 0 1 1 8 8a7 7 0 1 1 -8 8a7 7 0 1 1 -8 -8Z", "#D9A66B") for x, y in [(60, 40), (80, 50), (70, 60)])
@sc("olive")
def _(): return bowl(0, 40, 1.4, C) + "".join(S(ed(x, y, 8, 10), "#6B8E23") for x, y in [(-16, 14), (0, 10), (16, 14)]) + fig(-80, GROUND, .7, "stand", pick(G, BLUE), "sad") + ln("M60 -40l30 30M90 -40l-30 30", 4, RED)
@sc("spinach")
def _(): return "".join(S(f"M{x} 40Q{x-24} 0 {x} -30Q{x+24} 0 {x} 40Z", "#2F8F4E") + ln(f"M{x} 40V-20", 2, "#8BC48A") for x in (-30, 0, 30)) + heart(70, -50, .6) + fig(-90, GROUND, .55, "up", pick(O, Y), "smile")
@sc("broccoli")
def _(): return S(rd(-8, 0, 16, 40, 4), "#8BC48A") + S(blob(0, -14, 30, random.Random(29), .2), "#2F8F4E") + fig(70, GROUND, .7, "stand", pick(Y, O), "flat", kid=True, flip=True) + ln("M40 -60l30 30M70 -60l-30 30", 4, RED)
@sc("lettuce")
def _(): return S(blob(-10, 10, 34, random.Random(31), .25), "#9BD27F") + S(blob(-10, 10, 20, random.Random(32), .2), "#C5E8A8") + ln("M50 -60V-30H20", 6, "#9AA1B0") + drop(20, -20, 5, "#9CC8F0") + drop(30, -6, 4, "#9CC8F0")
@sc("hamster")
def _(): return f'<circle cx="10" cy="0" r="46" fill="none" stroke="#9AA1B0" stroke-width="4"/>' + "".join(ln(f"M10 0L{10+46*math.cos(a):.1f} {46*math.sin(a):.1f}", 2, "#C9CED8") for a in [i * 0.785 for i in range(8)]) + hamster_(10, 46, 1.4) + lines_fast(-50, 30, 3, 14, 6)
@sc("peacock")
def _(): return S(f"M-110 {GROUND-10}H110V{GROUND}H-110Z", "#9EC79F") + peacock_(0, GROUND - 10, 1.2)
@sc("flamingo")
def _(): return pond(0, 60, 100, 14) + flamingo_(-30, 60, 1.2) + flamingo_(40, 60, 1) + palm(90, GROUND - 60, .5)
@sc("seal")
def _(): return sea(-110, 110, 40) + S("M-80 40Q-40 10 40 20Q70 30 80 40Z", "#9AA1B0") + seal_(0, 24, 1.2) + sun_(70, -70, 14)
@sc("polar bear")
def _(): return f'<rect x="-110" y="-100" width="220" height="170" fill="#DDEFFF"/>' + S("M-110 70V30Q0 10 110 30V70Z", C) + polarbear_(0, 40, 1.2) + "".join(snowflake(x, y, 6) for x, y in [(-80, -70), (70, -60), (60, 0)])
@sc("dinosaur")
def _(): return dino_(10, GROUND, 1.2) + fig(-70, GROUND, .6, "up", pick(Y, O), "open", kid=True) + heart(-70, -50, .4) + palm(90, GROUND - 40, .5)
@sc("worm")
def _(): return S(f"M-110 {GROUND-20}H110V{GROUND}H-110Z", "#B5794A") + bird(-20, 20, 1.2, pick(BLUE, Y)) + worm_(16, 22, 1.2)
@sc("dip")
def _(): return bowl(10, 40, 1.8, pick(O, RED)) + S(rd(-30, -30, 30, 40, 6), "#F4D9A0") + arrow(-40, -60, -20, -30, pick(BLUE, P), 3)
@sc("scoop")
def _(): return bowl(-10, 40, 1.6, C) + S(cd(-10, 10, 18), "#F8C8D8") + S(cd(40, -30, 14), "#F8C8D8") + ln("M40 -30L80 -70", 5, "#C9CED8") + S(ed(40, -24, 16, 8), "#C9CED8")
@sc("knead")
def _(): return S(rd(-80, 30, 160, 16, 3), "#D9A66B") + S(blob(0, 14, 34, random.Random(41), .1), "#F4E9C8") + S(ed(-32, 14, 9, 7), "#FFE3C8") + S(ed(32, 14, 9, 7), "#FFE3C8") + ln("M-20 0q20 10 40 0", 2, "#D9C49A") + wall_clock(70, -60, .6, 0, 60)
@sc("flip")
def _(): return S(ed(0, 40, 50, 12), "#3A4256") + ln("M50 40h40", 6) + S(ed(0, -30, 30, 8), "#E0B37B") + ln("M-30 -10Q0 -60 30 -10", 2.5, "#9AA1B0").replace('stroke-width', 'stroke-dasharray="4 4" stroke-width') + arrow(20, -50, 30, -30, "#9AA1B0", 2)
@sc("crack")
def _(): return bowl(0, 40, 1.8, C) + egg(-10, -20, 1) + ln("M-20 -20l6 -6l4 6l6 -6l4 6", 2.5) + S(ed(10, 30, 12, 8), Y) + fig(-90, GROUND, .55, "give", pick(O, P), "smile")
@sc("whisk")
def _(): return bowl(0, 40, 1.8, C) + S(ed(0, 20, 40, 10), "#FFF8EC") + ln("M20 -60L0 10", 4, "#9AA1B0") + "".join(ln(f"M0 10q{d} -20 {d/2} -40", 1.5, "#9AA1B0") for d in (-12, -4, 4, 12)) + ln("M-40 0l-10 -6M40 0l10 -6", 2.5, "#9AA1B0")
@sc("heat")
def _(): return S(rd(-40, -10, 80, 50, 6), "#9AA1B0") + ln("M-40 -10h-14", 5) + S(ed(0, -10, 40, 8), C) + ln("M-50 50H50", 6, O) + "".join(S(f"M{x} 50l6 -14l6 14Z", O) for x in (-30, -6, 18)) + ln("M-14 -24q-6 -10 0 -20M10 -24q-6 -10 0 -20", 3, "#C9CED8")
@sc("rinse")
def _(): return bowl(0, 40, 1.8, C) + "".join(S(ed(x, y, 4, 2.5), C) for x, y in [(-20, 16), (-6, 20), (10, 14), (20, 22)]) + S(ed(0, 18, 36, 6), "#BFE0FF") + ln("M50 -60V-30H20", 6, "#9AA1B0") + drop(20, -16, 5, "#9CC8F0") + num(70, 30, "3", 16)
@sc("polish")
def _(): return fig(-30, GROUND, 1, "sit", pick(G, BLUE), "smile") + S("M10 40h40q8 0 8 10v6H6Z", "#5E3B22") + S(rd(30, 20, 20, 14, 4), "#F4E9C8") + "".join(sparkle(x, y, 7, C) for x, y in [(60, 20), (20, 30)])
@sc("vacuum")
def _(): return fig(-20, GROUND, 1, "hold", pick(O, P), "smile") + ln("M0 -10L40 50", 4, "#9AA1B0") + S(rd(30, 46, 30, 12, 4), "#3A4256") + S(rd(-80, 20, 30, 40, 8), RED) + ln("M-50 40Q-30 30 0 -6", 3) + calendar("").replace("<g", '<g transform="translate(70 -60) scale(.3)"', 1) if False else fig(-20, GROUND, 1, "hold", pick(O, P), "smile") + ln("M0 -10L40 50", 4, "#9AA1B0") + S(rd(30, 46, 30, 12, 4), "#3A4256") + S(rd(-80, 20, 30, 40, 8), RED) + ln("M-50 40Q-30 30 0 -6", 3)
@sc("scrub")
def _(): return S("M-90 10H90V40Q90 60 70 60H-70Q-90 60 -90 40Z", C) + S(rd(-20, -20, 40, 14, 4), "#F3D34A") + "".join(ln(f"M{x} -30v-12", 2, "#5E3B22") for x in range(-16, 20, 6)) + ln("M-40 -20q10 -8 20 0M20 -20q10 -8 20 0", 2.5, "#9AA1B0") + "".join(S(cd(x, y, 5), "#E4F2FF") for x, y in [(-50, 0), (50, -4), (30, 10)])
@sc("slide")
def _(): return ln("M-80 70V-40L-60 -40", 4, "#9AA1B0") + ln("M-70 -40L60 60", 10, RED) + fig(-10, 0, .55, "up", pick(Y, O), "open", kid=True) + fig(60, GROUND, .55, "up", pick(BLUE, G), "open", kid=True)
@sc("balance")
def _(): return S(rd(-60, 40, 120, 10, 4), "#B5794A") + S(rd(-50, 50, 10, 20, 2), "#8B5A3C") + S(rd(40, 50, 10, 20, 2), "#8B5A3C") + fig(0, 40, .95, "up", pick(P, Y), "smile", pick(O, B)) + ln("M-60 -40h-20M60 -40h20", 2, "#9AA1B0")
@sc("juggle")
def _(): return fig(0, GROUND, 1.05, "up", pick(RED, Y), "open") + S(cd(0, -6, 5), RED) + "".join(ball(x, y, 8, c) for x, y, c in [(-40, -80, RED), (0, -100, Y), (40, -80, BLUE)]) + ln("M-40 -80Q0 -120 40 -80", 1.5, "#9AA1B0").replace('stroke-width', 'stroke-dasharray="3 4" stroke-width')
@sc("march")
def _(): return S(f"M-110 {GROUND-6}H110V{GROUND}H-110Z", "#C9CED8") + "".join(fig(x, GROUND, .6, "walk", "#C0392B", "smile", B) + S(rd(x - 8, GROUND - 68, 16, 10, 2), "#2F4A86") for x in (-70, -30, 10, 50)) + S(cd(10, GROUND - 30, 10), Y) + flag_(90, GROUND, .6, BLUE)
@sc("tiptoe")
def _(): return bed_(60, GROUND, .9) + PP(32, 28, .35, "sleepy", Y) + fig(-40, GROUND - 6, .9, "walk", pick(P, LAV), "flat", pick(O, B)) + txt(-40, -90, "…", 16)
@sc("stumble")
def _(): return f'<g transform="rotate(30 0 {GROUND})">' + fig(0, GROUND, 1, "up", pick(O, P), "open") + "</g>" + S(ed(-30, GROUND - 6, 14, 8), "#9AA1B0") + txt(-40, -70, "!", 22)
@sc("congratulate")
def _(): return fig(0, GROUND, 1, "up", pick(P, O), "smile", pick(O, B)) + "".join(fig(x, GROUND, .7, "give", c, "smile") for x, c in [(-70, BLUE), (70, G)]) + "".join(S(rd(x, y, 6, 10, 1), c) for x, y, c in [(-40, -70, RED), (-10, -90, Y), (30, -76, BLUE), (50, -96, G)]) + heart(0, -100, .4)
@sc("remind")
def _(): return fig(-40, GROUND, 1, "point", pick(G, BLUE), "smile") + phone(40, -30, .9) + ln("M20 -60l-8 -6M60 -60l8 -6", 2.5, Y) + S(rd(26, -46, 28, 14, 3), Y)
@sc("warn")
def _(): return S(rd(-110, 30, 220, 40, 0), "#DDEFFF") + "".join(sparkle(x, 50, 6, C) for x in (-60, 0, 60)) + fig(-50, GROUND, 1, "point", pick(O, P), "open") + fig(50, GROUND, .9, "walk", pick(G, BLUE), "smile", flip=True) + S("M0 -90L20 -60H-20Z", Y) + txt(0, -66, "!", 16)
@sc("tease")
def _(): return fig(-30, GROUND, .9, "point", pick(G, BLUE), "smile", kid=True) + S(ed(-30, -4, 4, 6), "#F48C9B") + fig(40, GROUND, .8, "stand", pick(P, Y), "sad", pick(O, B), kid=True, flip=True) + drop(30, -30, 4, "#9CC8F0")
@sc("interrupt")
def _(): return fig(-40, GROUND, 1, "point", pick(G, BLUE), "open") + fig(40, GROUND, 1, "stand", pick(O, P), "open", flip=True) + bubble(-30, -86, "…", 14) + fig(90, GROUND, .6, "wave", pick(P, Y), "flat", pick(O, B), flip=True) + txt(70, -60, "!", 18)
@sc("blame")
def _(): return fig(-40, GROUND, 1, "point", pick(RED, O), "flat") + fig(50, GROUND, 1, "up", pick(G, BLUE), "sad", flip=True) + cup(0, 50, .7, BLUE, False) + ln("M-10 40l-10 -6M10 40l10 -6", 2.5, O)
@sc("encourage")
def _(): return S(f"M-110 {GROUND-6}H110V{GROUND}H-110Z", "#9EC79F") + fig(-50, GROUND, 1, "up", pick(BLUE, "#3A4256"), "open") + fig(50, GROUND, .9, "run", pick(RED, O), "smile", flip=True) + ball(80, 50, 8) + bubble(-40, -86, "!", 16)
@sc("praise")
def _(): return S(rd(-60, -60, 50, 50, 2), C) + sun_(-36, -36, 10) + S(cd(-20, -20, 6), RED) + fig(-80, GROUND, .9, "give", pick(P, O), "smile", pick(O, B)) + fig(40, GROUND, .7, "up", pick(Y, O), "smile", kid=True) + star(70, -60, 10, Y)
@sc("scold")
def _(): return fig(-40, GROUND, 1.05, "point", pick(P, O), "flat", pick(O, B)) + ln("M-52 -26l8 3M-28 -26l-8 3", 3) + fig(40, GROUND, .7, "stand", pick(Y, O), "sad", kid=True, flip=True) + wall_clock(70, -70, .5, 270, 0) + txt(-10, -90, "!", 20)
@sc("comfort")
def _(): return fig(-20, GROUND, 1, "give", pick(P, O), "smile", pick(O, B)) + fig(30, GROUND, .6, "stand", pick(Y, O), "sad", kid=True, flip=True) + drop(22, -10, 4, "#9CC8F0") + heart(0, -70, .5)
@sc("chat")
def _(): return put("table", 0, GROUND - 52, .8) + cup(-20, -14, .5) + cup(20, -14, .5) + fig(-60, GROUND, .8, "sit", pick(O, P), "smile") + fig(60, GROUND, .8, "sit", pick(G, BLUE), "smile", pick(O, B), flip=True) + bubble(-40, -70, "…", 12) + bubble(40, -76, "…", 12)
@sc("trade")
def _(): return fig(-40, GROUND, .8, "give", pick(Y, O), "smile", kid=True) + fig(40, GROUND, .8, "give", pick(BLUE, G), "smile", kid=True, flip=True) + star(-10, -16, 7, Y) + heart(12, -16, .3) + arrow(-14, -40, 14, -40, pick(O, P), 2) + arrow(14, -50, -14, -50, pick(O, P), 2)
@sc("sneak")
def _(): return S(rd(20, -80, 80, 150, 4), "#FDE6C8") + bowl(70, 10, .8, C) + fish(70, 0, .5) + put("cat", -20, 30, .45) + txt(-30, -40, "…", 16)
@sc("gloomy")
def _(): return f'<rect x="-110" y="-100" width="220" height="170" fill="#9AA1B0"/>' + cloud(-30, -60, 1.3, "#6B7385") + cloud(50, -50, 1.1, "#5A6178") + fig(0, GROUND, .8, "stand", "#5E6578", "sad") + S(f"M-110 {GROUND-6}H110V{GROUND}H-110Z", "#7A8290")
@sc("breezy")
def _(): return S(f"M-110 {GROUND-10}H110V{GROUND}H-110Z", "#9EC79F") + ln("M-100 -50q40 -10 80 0t80 0M-90 -20q40 -10 80 0", 2.5, "#9CC8F0") + fig(-20, GROUND, .9, "stand", pick(P, Y), "smile", pick(O, B)) + "".join(S(f"M{x} {y}q8 -8 12 4q-8 6 -12 -4Z", "#7BC67E") for x, y in [(40, -40), (70, -20)]) + sun_(80, -80, 10)
@sc("frosty")
def _(): return f'<rect x="-110" y="-100" width="220" height="170" fill="#E4EEFA"/>' + S(f"M-110 {GROUND-20}H110V{GROUND}H-110Z", "#F4F8FC") + "".join(ln(f"M{x} {GROUND-20}v-16", 2.5, "#B8D8F4") for x in range(-100, 110, 12)) + sun_(60, -60, 16) + "".join(sparkle(x, 40, 5, C) for x in (-60, 0, 50))
@sc("icy")
def _(): return S(rd(-110, 20, 220, 50, 0), "#BFE0FF") + "".join(sparkle(x, 40, 6, C) for x in (-70, -10, 50)) + put("car", 0, 10, .5) + txt(60, -40, "!", 22) + snowflake(-70, -60, 8)
@sc("sandy")
def _(): return f'<rect x="-110" y="-100" width="220" height="170" fill="#DDEFFF"/>' + S(rd(-110, -20, 220, 40, 0), "#5E9ED6") + S(f"M-110 20H110V70H-110Z", "#F3E2B3") + "".join(dot(x, y, 1.5, "#D9C49A") for x in range(-100, 110, 14) for y in (34, 50)) + fig(-20, 60, .6, "walk", pick(O, P), "smile") + fig(10, 60, .6, "walk", pick(G, BLUE), "smile", pick(O, B))
@sc("rocky")
def _(): return S(f"M-110 {GROUND-30}H110V{GROUND}H-110Z", "#C9B48A") + "".join(S(blob(x, y, r, random.Random(x + 300), .2), "#9AA1B0") for x, y, r in [(-70, 40, 14), (-30, 50, 10), (10, 36, 16), (50, 52, 10), (80, 40, 12)]) + fig(-10, 30, .6, "walk", pick(G, O), "open")
@sc("hilly")
def _(): return S("M-110 70V0Q-80 -40 -50 0Q-20 -60 20 -10Q50 -50 80 -10Q100 -30 110 -20V70Z", "#7BC67E") + "".join(put("house", x, y, .14) for x, y in [(-50, -10), (20, -20), (80, -20)]) + ln("M-110 50Q-40 20 0 40T110 20", 4, "#D9C49A")
@sc("fierce")
def _(): return tiger_(0, GROUND, 1.2) + ln("M-60 -60l-8 4M-60 -50l-10 0", 3, RED) + txt(60, -60, "!", 22)
@sc("tame")
def _(): return fig(-20, GROUND, 1, "give", pick(G, BLUE), "smile") + parrot_(20, -20, .6) + heart(50, -60, .5)
@sc("loyal")
def _(): return fig(-30, GROUND, 1, "walk", pick(O, P), "smile") + put("dog", 40, 30, .45) + heart(40, -30, .5)
@sc("selfish")
def _(): return fig(-20, GROUND, .9, "hold", pick(RED, O), "flat", kid=True) + "".join(ball(x, y, 8, c) for x, y, c in [(-30, 26, RED), (-10, 24, Y), (-20, 12, BLUE)]) + fig(60, GROUND, .7, "stand", pick(G, BLUE), "sad", kid=True, flip=True)
@sc("bossy")
def _(): return fig(-30, GROUND, .9, "point", pick(P, RED), "open", pick(O, B), kid=True) + crown_(-30, -36, .4) + "".join(fig(x, GROUND, .6, "stand", c, "sad", kid=True) for x, c in [(40, BLUE), (80, Y)])
@sc("adorable")
def _(): return put("dog", 0, 20, .7) + "".join(heart(x, y, .4) for x, y in [(-60, -50), (60, -60), (50, 0)]) + sparkle(-50, 10, 8, Y)
@sc("gorgeous")
def _(): return f'<rect x="-110" y="-100" width="220" height="170" fill="#FBD3B0"/>' + S(cd(0, 0, 30), "#F28C28") + put("mountain", 0, 10, .7) + S(rd(-110, 40, 220, 30, 0), "#5E9ED6") + sparkle(-70, -60, 10, Y)
@sc("giant")
def _(): return tree(0, GROUND - 60, 2.2) + fig(70, GROUND, .4, "up", pick(O, P), "open") + fig(-70, GROUND, .4, "point", pick(G, BLUE), "open")
@sc("furry")
def _(): return put("cat", 0, 20, .7).replace(O, "#C9CED8") + "".join(ln(f"M{x} {y}l-4 -6", 2, "#9AA1B0") for x, y in [(-40, 40), (40, 40), (-30, 0), (30, 0)]) + heart(60, -50, .4)
@sc("brand-new")
def _(): return bike(0, GROUND, 1.3, pick(RED, BLUE)) + "".join(sparkle(x, y, 9, Y) for x, y in [(-60, -40), (60, -50), (0, -70)]) + S(rd(30, -10, 30, 16, 3), "#FFF3B0")
@sc("secondhand")
def _(): return shelf(0, GROUND, 1.2) + put("book", -60, 40, .2) + S(rd(50, -10, 40, 20, 3), "#F3D34A") + txt(70, 4, "50%", 10, RED)
@sc("waterproof")
def _(): return S(rd(-110, -10, 220, 80, 0), "#9CC8F0") + wall_clock(0, 10, 1.2, 60, 180) + S(rd(-10, -40, 20, 20, 2), "#3A4256") + S(rd(-10, 40, 20, 20, 2), "#3A4256") + "".join(S(cd(x, y, r), "#E4F2FF") for x, y, r in [(-50, -30, 5), (40, -40, 4), (50, 0, 6)])
@sc("dusty")
def _(): return box(0, GROUND, 1.6, "#C9B48A") + "".join(dot(x, y, 1.5, "#9AA1B0") for x in range(-30, 40, 8) for y in (-20, -10)) + ln("M40 -50q10 -6 20 0M50 -40q10 -6 20 0", 2, "#C9CED8") + fig(-80, GROUND, .7, "stand", pick(G, BLUE), "sad")
@sc("briefly")
def _(): return fig(-40, GROUND, 1, "point", pick(G, BLUE), "smile") + S(rd(10, -60, 80, 60, 3), C) + ln("M20 -46h50M20 -34h40", 3, "#9AA1B0") + wall_clock(-60, -80, .5, 0, 30)
@sc("gradually")
def _(): return "".join(S(rd(-90 + i * 36, 50 - h, 26, h, 3), c) for i, (h, c) in enumerate([(20, "#9CC8F0"), (40, "#9EC79F"), (60, "#F3D34A"), (80, "#F2A541"), (100, "#E4572E")])) + sun_(80, -80, 10)
@sc("instantly")
def _(): return PP(-30, 10, .6, "smile", Y) + S(ed(-30, 60, 30, 10), C) + toy_ if False else PP(-30, 10, .6, "smile", Y) + ball(30, 0, 14, RED) + lines_fast(50, -10, 3, 14, 6) + sparkle(-60, -40, 8, Y)
@sc("softly")
def _(): return f'<rect x="-110" y="-100" width="220" height="170" fill="#2E3650"/>' + fig(-20, GROUND, 1, "hold", pick(P, LAV), "smile", pick(O, B)) + S(ed(4, -18, 18, 12), "#F4E9C8") + S(cd(14, -24, 7), "#FFE3C8") + note(50, -50, 12, "#B8C0CC") + note(70, -70, 10, "#B8C0CC") + crescent(80, -80, .4)
@sc("warmly")
def _(): return S(rd(-20, -80, 80, 150, 4), "#FDE6C8") + fig(20, GROUND, .9, "up", pick(O, P), "smile", pick(O, B)) + "".join(fig(x, GROUND, .7, "wave", c, "smile") for x, c in [(-80, BLUE), (-50, G)]) + heart(0, -80, .5)
@sc("firmly")
def _(): return fig(-30, GROUND, 1, "give", "#3A4256", "smile") + fig(30, GROUND, 1, "give", pick(O, P), "smile", flip=True) + S(cd(0, -14, 9), "#FFE3C8") + ln("M-12 -30l-6 -6M12 -30l6 -6", 2.5, O)
@sc("barely")
def _(): return put("train", 30, 10, .5) + fig(-30, GROUND, .9, "run", pick(RED, O), "open") + lines_fast(-80, -10, 3, 18, 8) + sweat(-10, -60) + txt(-30, -90, "!", 18)
@sc("frequently")
def _(): return calendar("".join(drop(x, y, 3, "#5E9ED6") for x, y in [(-34, -14), (-14, -14), (6, -14), (-34, 6), (6, 6), (26, 6)])) + cloud(-80, -70, .6, "#9AA1B0") + umbrella(80, 20, .5)
@sc("eventually")
def _(): return building(40, GROUND, 90, 120, "#F4E9C8", "") + S(rd(20, -40, 40, 10, 2), RED) + fig(-50, GROUND, .8, "walk", pick(O, P), "smile") + suitcase_(-20, GROUND, .6) + ln("M-100 60Q-80 20 -60 50", 2, "#9AA1B0").replace('stroke-width', 'stroke-dasharray="4 4" stroke-width') + txt(-90, -40, "?", 16)
@sc("lightly")
def _(): return S(rd(-40, -60, 80, 110, 6), "#C9CED8") + S(cd(0, -10, 20), G) + fig(80, GROUND, .7, "point", pick(O, P), "smile", flip=True) + feather_(-60, -40, .6, 30, "#9CC8F0")


# ---------- 追加の100語(13回目)の例文の絵 ----------
def hedgehog_(x, y, s=1):
    o = "".join(S(f"M{f(x+math.cos(a)*22*s)} {f(y-14*s+math.sin(a)*16*s)}L{f(x+math.cos(a)*34*s)} {f(y-14*s+math.sin(a)*26*s)}L{f(x+math.cos(a+.25)*22*s)} {f(y-14*s+math.sin(a+.25)*16*s)}Z", "#8B5A3C") for a in [3.0 + i * 0.3 for i in range(12)])
    return o + S(ed(x, y - 14 * s, 26 * s, 16 * s), "#B5794A") + S(f"M{f(x+16*s)} {f(y-22*s)}Q{f(x+40*s)} {f(y-10*s)} {f(x+40*s)} {f(y-4*s)}L{f(x+16*s)} {f(y)}Z", "#F2D3B0") + dot(x + 40 * s, y - 6 * s, 2.5 * s) + dot(x + 26 * s, y - 12 * s, 1.8 * s)


def beaver_(x, y, s=1):
    c = "#8B5A3C"
    return S(ed(x - 30 * s, y - 6 * s, 18 * s, 7 * s), "#5E3B22") + S(ed(x, y - 18 * s, 22 * s, 18 * s), c) + S(cd(x + 14 * s, y - 38 * s, 13 * s), c) + dot(x + 18 * s, y - 42 * s, 2 * s) + S(rd(x + 18 * s, y - 32 * s, 6 * s, 6 * s, 1), C) + S(cd(x + 26 * s, y - 38 * s, 3 * s), B)


def raccoon_(x, y, s=1):
    g = "#9AA1B0"
    o = S(ed(x - 26 * s, y - 14 * s, 16 * s, 6 * s), g) + "".join(S(rd(x - 34 * s + i * 8 * s, y - 20 * s, 3 * s, 12 * s, 1), B) for i in range(3))
    o += S(ed(x, y - 18 * s, 18 * s, 18 * s), g) + S(cd(x + 6 * s, y - 44 * s, 15 * s), g) + S(cd(x - 4 * s, y - 56 * s, 5 * s), g) + S(cd(x + 16 * s, y - 56 * s, 5 * s), g)
    return o + S(ed(x + 6 * s, y - 46 * s, 13 * s, 5 * s), B) + dot(x, y - 46 * s, 1.8 * s, C) + dot(x + 12 * s, y - 46 * s, 1.8 * s, C) + dot(x + 6 * s, y - 38 * s, 2.2 * s)


def gorilla_(x, y, s=1):
    g = "#4A4E5A"
    o = S(rd(x - 30 * s, y - 70 * s, 60 * s, 60 * s, 24 * s), g) + S(rd(x - 34 * s, y - 14 * s, 26 * s, 14 * s, 6), g) + S(rd(x + 8 * s, y - 14 * s, 26 * s, 14 * s, 6), g)
    o += S(cd(x, y - 86 * s, 18 * s), g) + S(ed(x, y - 80 * s, 12 * s, 8 * s), "#8C939F") + dot(x - 6 * s, y - 92 * s, 2 * s) + dot(x + 6 * s, y - 92 * s, 2 * s)
    return o + S(ed(x, y - 50 * s, 16 * s, 12 * s), "#8C939F")


def hippo_(x, y, s=1):
    c = "#A99BC9"
    o = S(ed(x - 10 * s, y - 30 * s, 46 * s, 30 * s), c) + "".join(S(rd(x + dx * s, y - 14 * s, 12 * s, 14 * s, 3), c) for dx in (-44, -24, 0, 18))
    o += S(f"M{f(x+20*s)} {f(y-40*s)}L{f(x+70*s)} {f(y-70*s)}L{f(x+76*s)} {f(y-56*s)}Z", c) + S(f"M{f(x+20*s)} {f(y-36*s)}L{f(x+74*s)} {f(y-26*s)}L{f(x+70*s)} {f(y-14*s)}Z", c)
    o += S(f"M{f(x+30*s)} {f(y-38*s)}L{f(x+70*s)} {f(y-58*s)}L{f(x+70*s)} {f(y-28*s)}Z", "#E88A9A") + S(rd(x + 50 * s, y - 52 * s, 5 * s, 8 * s, 1), C) + S(rd(x + 56 * s, y - 34 * s, 5 * s, 8 * s, 1), C)
    return o + S(cd(x + 26 * s, y - 52 * s, 5 * s), c) + dot(x + 26 * s, y - 52 * s, 2 * s)


def rhino_(x, y, s=1):
    c = "#9AA1B0"
    o = S(ed(x - 6 * s, y - 32 * s, 44 * s, 26 * s), c) + "".join(S(rd(x + dx * s, y - 16 * s, 12 * s, 16 * s, 3), c) for dx in (-40, -22, 4, 20))
    o += S(f"M{f(x+30*s)} {f(y-50*s)}Q{f(x+66*s)} {f(y-46*s)} {f(x+70*s)} {f(y-30*s)}Q{f(x+60*s)} {f(y-18*s)} {f(x+30*s)} {f(y-20*s)}Z", c)
    o += S(f"M{f(x+56*s)} {f(y-42*s)}L{f(x+66*s)} {f(y-70*s)}L{f(x+70*s)} {f(y-38*s)}Z", "#F4EBDD") + S(f"M{f(x+44*s)} {f(y-46*s)}L{f(x+48*s)} {f(y-58*s)}L{f(x+54*s)} {f(y-46*s)}Z", "#F4EBDD")
    return o + dot(x + 42 * s, y - 38 * s, 2 * s) + S(ed(x + 30 * s, y - 52 * s, 4 * s, 7 * s), c)


def ostrich_(x, y, s=1):
    o = ln(f"M{f(x-8*s)} {f(y-40*s)}L{f(x-14*s)} {f(y)}M{f(x+8*s)} {f(y-40*s)}L{f(x+16*s)} {f(y)}", 4, "#F2B8A0")
    o += S(ed(x, y - 50 * s, 28 * s, 18 * s), "#3A4256") + S(ed(x - 20 * s, y - 56 * s, 10 * s, 8 * s), C)
    o += ln(f"M{f(x+18*s)} {f(y-58*s)}Q{f(x+26*s)} {f(y-80*s)} {f(x+24*s)} {f(y-98*s)}", 6, "#F2B8A0") + S(cd(x + 26 * s, y - 100 * s, 7 * s), "#F2B8A0") + dot(x + 28 * s, y - 102 * s, 1.5 * s) + S(f"M{f(x+32*s)} {f(y-102*s)}l8 2l-8 3Z", Y)
    return o


def kitten_(x, y, s=1, col="#F0A35E"):
    o = S(ed(x, y - 12 * s, 18 * s, 12 * s), col) + S(cd(x + 16 * s, y - 26 * s, 12 * s), col)
    o += S(f"M{f(x+6*s)} {f(y-34*s)}l2 -12l8 8Z", col) + S(f"M{f(x+18*s)} {f(y-37*s)}l6 -10l5 10Z", col)
    o += ln(f"M{f(x-16*s)} {f(y-14*s)}q-14 -4 -12 -20", 4 * s, col) + dot(x + 12 * s, y - 28 * s, 1.6 * s) + dot(x + 21 * s, y - 28 * s, 1.6 * s)
    return o


def ladybug_(x, y, s=1):
    return S(cd(x, y, 12 * s), RED) + S(cd(x + 12 * s, y, 6 * s), B) + ln(f"M{f(x)} {f(y-12*s)}V{f(y+12*s)}", 2) + "".join(dot(x + a * s, y + b * s, 2.2 * s) for a, b in [(-6, -5), (6, -5), (-5, 5), (5, 5)])


def spider_(x, y, s=1):
    o = "".join(ln(f"M{f(x)} {f(y)}l{f(d*14*s)} {f(k*s)}l{f(d*6*s)} {f(8*s)}", 2) for d in (-1, 1) for k in (-10, -4, 2, 8))
    return o + S(cd(x, y, 8 * s), B) + S(cd(x, y - 9 * s, 5 * s), B) + dot(x - 2 * s, y - 10 * s, 1.2, C) + dot(x + 2 * s, y - 10 * s, 1.2, C)


def web_(x, y, r):
    o = "".join(ln(f"M{f(x)} {f(y)}L{f(x+math.cos(a)*r)} {f(y+math.sin(a)*r)}", 1.5, "#9AA1B0") for a in [i * math.pi / 4 for i in range(8)])
    return o + "".join(f'<circle cx="{f(x)}" cy="{f(y)}" r="{f(r*k)}" fill="none" stroke="#9AA1B0" stroke-width="1.5"/>' for k in (.3, .6, .9))


def mosquito_(x, y, s=1):
    return ln(f"M{f(x-6*s)} {f(y)}l-6 8M{f(x)} {f(y)}l0 9M{f(x+6*s)} {f(y)}l6 8", 1.5) + S(ed(x - 7 * s, y - 8 * s, 6 * s, 3 * s), "#DDEFFF") + S(ed(x + 7 * s, y - 8 * s, 6 * s, 3 * s), "#DDEFFF") + S(ed(x, y, 10 * s, 3 * s), "#5A6178") + ln(f"M{f(x-10*s)} {f(y)}l-10 4", 1.5)


def telescope_(x, y, s=1):
    return ln(f"M{f(x)} {f(y)}L{f(x-14*s)} {f(y+36*s)}M{f(x)} {f(y)}L{f(x+14*s)} {f(y+36*s)}M{f(x)} {f(y)}V{f(y+36*s)}", 3) + f'<g transform="rotate(-30 {f(x)} {f(y)})">' + S(rd(x - 30 * s, y - 8 * s, 60 * s, 14 * s, 3), "#3D6AE0") + S(rd(x + 26 * s, y - 10 * s, 12 * s, 18 * s, 3), "#2F4A86") + "</g>"


def microscope_(x, y, s=1):
    return S(rd(x - 24 * s, y - 8 * s, 48 * s, 8 * s, 2), "#5A6178") + ln(f"M{f(x+12*s)} {f(y-8*s)}Q{f(x+22*s)} {f(y-40*s)} {f(x+4*s)} {f(y-60*s)}", 6, "#5A6178") + S(rd(x - 20 * s, y - 30 * s, 30 * s, 5 * s, 1), "#C9CED8") + f'<g transform="rotate(20 {f(x)} {f(y-60*s)})">' + S(rd(x - 6 * s, y - 72 * s, 12 * s, 36 * s, 3), C) + "</g>"


def magnet_(x, y, s=1):
    return ln(f"M{f(x-16*s)} {f(y)}V{f(y-20*s)}A{f(16*s)} {f(16*s)} 0 0 1 {f(x+16*s)} {f(y-20*s)}V{f(y)}", 12 * s, RED) + S(rd(x - 22 * s, y - 6 * s, 12 * s, 10 * s, 0), "#C9CED8") + S(rd(x + 10 * s, y - 6 * s, 12 * s, 10 * s, 0), "#C9CED8")


def flashlight_(x, y, s=1, rot=0):
    return f'<g transform="rotate({rot} {f(x)} {f(y)})">' + S(rd(x - 24 * s, y - 6 * s, 34 * s, 12 * s, 3), "#3D6AE0") + S(f"M{f(x+10*s)} {f(y-6*s)}L{f(x+20*s)} {f(y-10*s)}V{f(y+10*s)}L{f(x+10*s)} {f(y+6*s)}Z", "#9AA1B0") + f'<path d="M{f(x+20*s)} {f(y-10*s)}L{f(x+90*s)} {f(y-36*s)}V{f(y+36*s)}L{f(x+20*s)} {f(y+10*s)}Z" fill="#FFF3B0" opacity=".8"/>' + "</g>"


def drum_(x, y, s=1):
    return S(rd(x - 24 * s, y - 34 * s, 48 * s, 34 * s, 4), RED) + S(ed(x, y - 34 * s, 24 * s, 7 * s), "#F4F4F4") + ln(f"M{f(x-24*s)} {f(y-28*s)}L{f(x-8*s)} {f(y-4*s)}L{f(x+8*s)} {f(y-28*s)}L{f(x+24*s)} {f(y-4*s)}", 2, Y)


def violin_(x, y, s=1, rot=-30):
    return f'<g transform="rotate({rot} {f(x)} {f(y)})">' + S(f"M{f(x)} {f(y-20*s)}C{f(x-16*s)} {f(y-20*s)} {f(x-8*s)} {f(y-4*s)} {f(x-14*s)} {f(y+4*s)}C{f(x-20*s)} {f(y+20*s)} {f(x-8*s)} {f(y+24*s)} {f(x)} {f(y+24*s)}C{f(x+8*s)} {f(y+24*s)} {f(x+20*s)} {f(y+20*s)} {f(x+14*s)} {f(y+4*s)}C{f(x+8*s)} {f(y-4*s)} {f(x+16*s)} {f(y-20*s)} {f(x)} {f(y-20*s)}Z", "#B5652A") + S(rd(x - 3 * s, y - 50 * s, 6 * s, 32 * s, 1), "#5E3B22") + "</g>"


def trumpet_(x, y, s=1):
    return S(rd(x - 30 * s, y - 4 * s, 44 * s, 8 * s, 2), Y) + S(f"M{f(x+14*s)} {f(y-4*s)}L{f(x+34*s)} {f(y-16*s)}V{f(y+16*s)}L{f(x+14*s)} {f(y+4*s)}Z", Y) + "".join(S(rd(x + dx * s, y - 12 * s, 4 * s, 8 * s, 1), "#D9A520") for dx in (-14, -6, 2))


def flute_(x, y, s=1, rot=0):
    return f'<g transform="rotate({rot} {f(x)} {f(y)})">' + S(rd(x - 40 * s, y - 3 * s, 80 * s, 6 * s, 3), "#C9CED8") + "".join(dot(x + dx * s, y, 1.6 * s) for dx in (-20, -10, 0, 10, 20)) + "</g>"


def compass_(x, y, s=1):
    return S(cd(x, y, 30 * s), "#C9CED8") + S(cd(x, y, 24 * s), C) + S(f"M{f(x)} {f(y-20*s)}L{f(x+5*s)} {f(y)}L{f(x-5*s)} {f(y)}Z", RED) + S(f"M{f(x)} {f(y+20*s)}L{f(x+5*s)} {f(y)}L{f(x-5*s)} {f(y)}Z", "#9AA1B0") + txt(x, y - 34 * s, "N", 14 * s)


def helmet_(x, y, s=1, col=None):
    return S(f"M{f(x-18*s)} {f(y)}Q{f(x-18*s)} {f(y-22*s)} {f(x)} {f(y-22*s)}Q{f(x+18*s)} {f(y-22*s)} {f(x+20*s)} {f(y)}Z", col or RED)


def hammock_(x, y, s=1):
    return ln(f"M{f(x-80*s)} {f(y-30*s)}Q{f(x)} {f(y+20*s)} {f(x+80*s)} {f(y-30*s)}", 10, "#F08A3C") + ln(f"M{f(x-80*s)} {f(y-30*s)}Q{f(x)} {f(y+20*s)} {f(x+80*s)} {f(y-30*s)}", 3, Y)


def cushion_(x, y, s=1, col=None):
    return S(f"M{f(x-18*s)} {f(y-14*s)}Q{f(x)} {f(y-10*s)} {f(x+18*s)} {f(y-14*s)}Q{f(x+14*s)} {f(y)} {f(x+18*s)} {f(y+14*s)}Q{f(x)} {f(y+10*s)} {f(x-18*s)} {f(y+14*s)}Q{f(x-14*s)} {f(y)} {f(x-18*s)} {f(y-14*s)}Z", col or Y)


def donut_(x, y, s=1, col="#7A4A2E"):
    return S(cd(x, y, 18 * s), "#E8B86B") + S(blob(x, y, 15 * s, random.Random(int(x) + 99), .08), col) + S(cd(x, y, 5 * s), PAPER)


def waffle_(x, y, s=1):
    o = S(rd(x - 28 * s, y - 20 * s, 56 * s, 40 * s, 6), "#E8B86B")
    return o + "".join(ln(f"M{f(x+d*s)} {f(y-20*s)}V{f(y+20*s)}", 1.5, "#B5794A") for d in (-14, 0, 14)) + "".join(ln(f"M{f(x-28*s)} {f(y+d*s)}H{f(x+28*s)}", 1.5, "#B5794A") for d in (-7, 7))


def pear_(x, y, s=1):
    return S(f"M{f(x)} {f(y-24*s)}C{f(x-8*s)} {f(y-24*s)} {f(x-8*s)} {f(y-8*s)} {f(x-14*s)} {f(y)}C{f(x-22*s)} {f(y+18*s)} {f(x+22*s)} {f(y+18*s)} {f(x+14*s)} {f(y)}C{f(x+8*s)} {f(y-8*s)} {f(x+8*s)} {f(y-24*s)} {f(x)} {f(y-24*s)}Z", "#C9D94A") + ln(f"M{f(x)} {f(y-24*s)}l2 -8", 3, "#5E3B22")


def coconut_(x, y, s=1):
    return S(cd(x, y, 10 * s), "#7A4A2E") + dot(x - 3 * s, y - 2 * s, 1.5 * s, "#3E2416") + dot(x + 3 * s, y - 2 * s, 1.5 * s, "#3E2416")


def lollipop_(x, y, s=1, rot=0):
    o = ln(f"M{f(x)} {f(y)}V{f(y+40*s)}", 3, "#F4F4F4") + S(cd(x, y, 14 * s), P) + ln(f"M{f(x)} {f(y)}m-8 0a8 8 0 0 1 16 0a5 5 0 0 1 -10 0", 2.5, C)
    return f'<g transform="rotate({rot} {f(x)} {f(y+40*s)})">{o}</g>'


def avocado_(x, y, s=1):
    return S(ed(x, y, 18 * s, 24 * s), "#3F6B2A") + S(ed(x, y, 14 * s, 20 * s), "#D7E89A") + S(cd(x, y + 5 * s, 8 * s), "#8B5A3C")


def sausage_(x, y, s=1):
    return S(rd(x - 20 * s, y - 6 * s, 40 * s, 12 * s, 6 * s), "#C4553A") + ln(f"M{f(x-10*s)} {f(y-6*s)}l4 12M{f(x)} {f(y-6*s)}l4 12M{f(x+10*s)} {f(y-6*s)}l4 12", 1.5, "#8B2E1A")


def cucumber_(x, y, s=1, rot=0):
    return f'<g transform="rotate({rot} {f(x)} {f(y)})">' + S(rd(x - 30 * s, y - 7 * s, 60 * s, 14 * s, 7 * s), "#2F8F4E") + "".join(dot(x + d * s, y - 2 * s, 1.2, "#C5E8A8") for d in (-18, -6, 6, 18)) + "</g>"


def cuke_slice(x, y, s=1):
    return S(cd(x, y, 7 * s), "#2F8F4E") + S(cd(x, y, 5 * s), "#C5E8A8")


def firefly_(x, y):
    return f'<circle cx="{f(x)}" cy="{f(y)}" r="9" fill="#FFF3B0" opacity=".7"/>' + S(cd(x, y, 3), Y, 1.5)


def faucet_(x, y, s=1):
    return ln(f"M{f(x-30*s)} {f(y-20*s)}H{f(x)}V{f(y)}", 8 * s, "#9AA1B0") + S(rd(x - 24 * s, y - 32 * s, 10 * s, 10 * s, 2), "#9AA1B0")


def books_shelf(x, y, s=1):
    cols = [RED, BLUE, Y, G, O, LAV, P]
    return S(rd(x - 50 * s, y - 70 * s, 100 * s, 70 * s, 2), "#C68B59") + "".join(S(rd(x - 44 * s + i * 13 * s, y - 64 * s + r * 34 * s, 10 * s, 28 * s, 1), cols[(i + r * 3) % 7]) for i in range(7) for r in range(2))


@sc("magician")
def _(): return fig(-40, GROUND, 1, "hold", "#3A4256", "smile") + rabbit(6, -4, .7) + f'<g transform="rotate(180 6 6)">' + S(rd(-12, -10, 36, 26, 2), B) + S(rd(-20, 12, 52, 6, 2), B) + "</g>" + "".join(sparkle(x, y, 7, Y) for x, y in [(40, -60), (60, -20), (-10, -80)])
@sc("clown")
def _(): return fig(0, GROUND, 1.1, "up", pick(RED, Y), "smile", "#F08A3C") + S(cd(0, -60, 5), RED) + ball(-26, -110, 9, BLUE) + ball(0, -124, 9, Y) + ball(26, -110, 9, G)
@sc("astronaut")
def _(): return f'<rect x="-174" y="-131" width="348" height="262" fill="#2E3650"/>' + "".join(dot(x, y, 2, C) for x, y in [(-140, -90), (-90, 40), (-60, -110), (90, -100), (130, 30), (150, -50), (-150, 60), (40, 80)]) + S(cd(110, -70, 22), "#7BB6F0") + '<g transform="rotate(-20)">' + fig(0, 50, 1, "up", "#F4F4F4", "smile") + f'<circle cx="0" cy="-34" r="24" fill="#DDEFFF" fill-opacity=".35" stroke="{B}" stroke-width="3"/>' + "</g>"
@sc("mechanic")
def _(): return put("car", -40, 10, .55) + fig(70, GROUND, .9, "hold", "#3D6AE0", "smile", flip=True) + ln("M44 -10l-20 6", 5, "#9AA1B0") + S(cd(22, -4, 5), "#9AA1B0")
@sc("librarian")
def _(): return books_shelf(-70, GROUND, 1.1) + fig(20, GROUND, .9, "give", pick(P, LAV), "smile", pick(O, B)) + glasses_(20, -34, .5) + put("book", 56, -12, .22) + fig(100, GROUND, .6, "up", pick(Y, O), "open", kid=True, flip=True)
@sc("photographer")
def _(): return fig(-80, GROUND, .9, "hold", pick(G, BLUE), "smile") + camera(-52, -16, .45) + "".join(fig(x, GROUND, .7, "wave", c, "smile") for x, c in [(30, O), (70, P), (110, Y)]) + sparkle(-20, -40, 10, Y)
@sc("wrist")
def _(): return f'<g transform="translate(0 20)">' + S("M-120 0Q-60 -10 0 -10H60Q90 -10 90 10Q90 30 60 30H0Q-60 30 -120 30Z", "#FFE3C8") + S(rd(-30, -16, 34, 52, 6), "#3A4256") + S(cd(-13, 10, 16), C) + ln("M-13 10V0M-13 10h8", 2.5) + "</g>"
@sc("ankle")
def _(): return fig(-20, GROUND, 1.1, "stand", pick(BLUE, G), "sad") + f'<circle cx="-11" cy="{GROUND-4}" r="13" fill="none" stroke="{RED}" stroke-width="3" stroke-dasharray="4 3"/>' + ln("M6 54l10 -6M8 66l12 0M-28 54l-10 -6", 2.5, RED) + sweat(10, -50)
@sc("chin")
def _(): return fig(0, GROUND, 1.3, "stand", pick(G, BLUE), "smile") + S("M-15 -30Q-13 -8 0 -6Q13 -8 15 -30Q8 -22 0 -24Q-8 -22 -15 -30Z", "#5E3B22") + arrow(80, -14, 24, -14, RED, 3)
@sc("cushion")
def _(): return sofa(0, GROUND, 1.3) + cushion_(-34, 14, 1.1, Y) + cushion_(34, 14, 1.1, BLUE)
@sc("hammock")
def _(): return tree(-110, GROUND - 60, .9) + tree(110, GROUND - 60, .9) + hammock_(0, 10, 1.2) + fig(0, 6, .7, "sit", pick(O, BLUE), "sleepy") + zz(40, -40, 1)
@sc("sleeve")
def _(): return shirt(0, 0, 2.2, pick(BLUE, G)) + arrow(-90, -40, -60, -30, RED, 3) + arrow(90, -40, 60, -30, RED, 3)
@sc("zipper")
def _(): return S(rd(-70, -50, 140, 100, 14), pick(RED, BLUE)) + ln("M-60 -40H60", 6, "#C9CED8") + ln("M-60 -40H60", 2, B) + S(rd(10, -46, 10, 18, 2), "#9AA1B0") + ln("M12 -40l8 6l-6 2", 3, RED) + txt(80, -70, "!", 24) + ln("M-40 -40l-6 -8M-30 -40l4 -10", 2, B)
@sc("helmet")
def _(): return bike(0, GROUND, 1.2) + fig(4, GROUND - 26, .8, "hold", pick(O, G), "smile", kid=True) + helmet_(4, -26, 1.05, RED)
@sc("mask")
def _(): return fig(0, GROUND, 1.1, "up", pick(G, BLUE), "smile", kid=True) + S(cd(0, -44, 26), "#F7B03C") + "".join(ln(f"M{x} -66l4 12", 4, B) for x in (-12, 0, 10)) + S(cd(-18, -64, 7), "#F7B03C") + S(cd(18, -64, 7), "#F7B03C") + dot(-9, -48, 3) + dot(9, -48, 3) + S(ed(0, -36, 6, 4), B)
@sc("apron")
def _(): return fig(0, GROUND, 1.1, "hold", pick(BLUE, G), "smile", pick(O, B)) + S("M-16 -4H16L20 40H-20Z", P) + S(rd(-8, 14, 16, 10, 2), C) + ln("M-16 -4L-10 -24M16 -4L10 -24", 3) + bowl(40, -20, .5)
@sc("sunglasses")
def _(): return S("M-174 0H174V40H-174Z", "#5E9ED6") + S("M-174 40H174V70H-174Z", "#F4DCA8") + fig(0, GROUND, 1, "stand", pick(RED, O), "smile") + S(rd(-14, -18, 12, 8, 3), B) + S(rd(2, -18, 12, 8, 3), B) + ln("M-2 -14h4", 2) + sun_(110, -80, 20) + palm(-110, GROUND, .6)
@sc("raincoat")
def _(): return "".join(drop(x, y, 4, "#5E9ED6") for x, y in [(-120, -80), (-60, -100), (60, -90), (120, -70), (-100, -20), (100, -10)]) + fig(0, GROUND, 1.1, "stand", Y, "smile", kid=True) + S("M-16 -4H16L22 44H-22Z", Y) + S("M-26 -22Q-26 -66 0 -66Q26 -66 26 -22Q20 -50 0 -50Q-20 -50 -26 -22Z", Y)
@sc("slippers")
def _(): return "".join(S(f"M{x-14} 60Q{x-14} 30 {x} 30Q{x+14} 30 {x+14} 60Z", P) + S(ed(x, 62, 16, 6), "#F4F4F4") for x in (-24, 24)) + fig(-100, GROUND, .8, "give", pick(G, BLUE), "smile") + S(rd(-174, 66, 348, 6, 0), "#C68B59")
@sc("bench")
def _(): return tree(-110, GROUND - 50, .8) + bench(30, GROUND, 1.4) + fig(-80, GROUND, .8, "point", pick(O, P), "smile") + fig(-50, GROUND, .7, "walk", pick(G, BLUE), "smile")
@sc("cucumber")
def _(): return bowl(0, 40, 1.6, C) + S(blob(0, 20, 34, random.Random(41), .2), "#9BD27F") + "".join(cuke_slice(x, y) for x, y in [(-18, 14), (2, 8), (18, 18), (-6, 24)]) + cucumber_(-90, -30, 1, -20) + knife(90, -30, .8, 30)
@sc("tomato")
def _(): return "".join(tomato(x, y, 2.2) for x, y in [(-40, 30), (0, 10), (40, 30)]) + "".join(sparkle(x, y, 7, Y) for x, y in [(-70, -30), (70, -40)])
@sc("avocado")
def _(): return S(rd(-90, 30, 180, 30, 4), "#D9A66B") + avocado_(-26, 0, 1.6) + S(ed(26, 0, 18 * 1.6, 24 * 1.6), "#3F6B2A") + S(ed(26, 0, 14 * 1.6, 20 * 1.6), "#D7E89A") + knife(80, -50, .7, 30)
@sc("sausage")
def _(): return S(rd(-80, 0, 160, 20, 4), "#5A6178") + ln("M-76 4H76M-76 12H76", 2, "#9AA1B0") + "".join(sausage_(x, -6, 1) for x in (-46, 0, 46)) + "".join(ln(f"M{x} -30q-6 -10 0 -20", 2, "#C9CED8") for x in (-30, 20)) + fig(110, GROUND, .8, "hold", pick(O, BLUE), "smile", flip=True)
@sc("bacon")
def _(): return plate(0, 30, 1.8) + "".join(ln(f"M{x} 0q8 -8 16 0t16 0t16 0", 9, "#C4553A") + ln(f"M{x} 0q8 -8 16 0t16 0t16 0", 3, "#F4C9B0") for x in (-60,)) + egg(20, 20, 1.2) + ln("M-64 30q8 -8 16 0t16 0t16 0", 9, "#C4553A") + ln("M-64 30q8 -8 16 0t16 0t16 0", 3, "#F4C9B0")
@sc("waffle")
def _(): return plate(0, 40, 1.8) + waffle_(0, 20, 1.4) + "".join(S(f"M{x} {y-8}Q{x+9} {y-8} {x+7} {y+2}Q{x} {y+10} {x-7} {y+2}Q{x-9} {y-8} {x} {y-8}Z", RED) for x, y in [(-18, 4), (0, -2), (18, 6)])
@sc("donut")
def _(): return S(rd(-100, 30, 200, 30, 4), "#D9A66B") + donut_(-40, 10, 1.6) + donut_(20, 10, 1.6, P) + fig(110, GROUND, .8, "point", pick(G, BLUE), "smile", kid=True, flip=True)
@sc("pear")
def _(): return pear_(-10, 10, 2.4) + "".join(drop(x, y, 4, "#9CC8F0") for x, y in [(50, -20), (60, 0)]) + sparkle(-60, -50, 9, Y)
@sc("coconut")
def _(): return palm(0, GROUND, 1.4) + "".join(coconut_(x, y, 1.2) for x, y in [(-8, -76), (8, -76), (0, -66)]) + fig(-90, GROUND, .8, "point", pick(O, Y), "smile")
@sc("lollipop")
def _(): return fig(0, GROUND, 1, "hold", pick(P, Y), "smile", pick(O, B), kid=True) + lollipop_(34, -50, 1.2) + S(ed(14, -40, 5, 3), "#E5484D")
@sc("hedgehog")
def _(): return "".join(S(ed(x, y, 10, 5), c) for x, y, c in [(-80, 60, O), (-50, 64, RED), (60, 62, Y), (90, 58, O), (-20, 66, Y), (30, 66, RED)]) + hedgehog_(0, GROUND - 4, 1.8) + zz(60, -40, 1)
@sc("beaver")
def _(): return f'<rect x="-174" y="20" width="348" height="50" fill="#9CC8F0"/>' + "".join(ln(f"M{x} 70L{x+10} 0", 6, "#8B5A3C") for x in range(-40, 60, 12)) + beaver_(-90, 20, 1.3) + ln("M-60 -10l30 -6", 5, "#8B5A3C")
@sc("raccoon")
def _(): return pond(10, 60, 90, 12) + raccoon_(0, 54, 1.5) + S(cd(40, 40, 8), RED) + ln("M32 40l-6 -6M48 40l6 -6", 2, "#5E9ED6") + drop(52, 20, 4, "#5E9ED6")
@sc("gorilla")
def _(): return gorilla_(0, GROUND, 1.3) + ln("M-40 -60l-14 -6M-40 -46l-16 0M40 -60l14 -6M40 -46l16 0", 3, RED) + tree(-130, GROUND - 60, .7)
@sc("hippo")
def _(): return f'<rect x="-174" y="30" width="348" height="40" fill="#9CC8F0"/>' + hippo_(-30, GROUND, 1.3)
@sc("rhino")
def _(): return rhino_(-20, GROUND, 1.4) + arrow(110, -80, 76, -40, RED, 3) + palm(-130, GROUND, .5)
@sc("ostrich")
def _(): return ostrich_(0, GROUND, 1.3) + lines_fast(-90, -30, 3, 40, 16) + S(f"M-174 {GROUND}H174", "none")
@sc("puppy")
def _(): return S(ed(20, 40, 40, 22), "#F3C64A") + "".join(S(rd(x, 50, 10, 20, 3), "#F3C64A") for x in (-8, 6, 30, 44)) + ln("M60 30q20 -10 24 -30M62 34q24 0 30 -16", 5, "#F3C64A") + ln("M86 -10l8 -6M92 10l10 0", 2) + put("dog", -20, -6, .45) + heart(-70, -60, .5)
@sc("kitten")
def _(): return kitten_(-20, GROUND, 1.8) + S(cd(60, 50, 18), RED) + ln("M44 50Q20 80 0 60M60 32q20 -10 10 20", 2, "#B23A3F")
@sc("ladybug")
def _(): return S("M-120 40Q-20 -60 110 -20Q20 60 -120 40Z", "#4CAF7A") + ln("M-120 40Q0 0 110 -20", 2.5, "#2F8F4E") + ladybug_(0, 4, 2)
@sc("spider")
def _(): return web_(0, -10, 90) + spider_(0, -14, 1.8)
@sc("mosquito")
def _(): return S("M-160 20Q-40 0 40 10H60Q80 10 80 30Q80 50 60 50H40Q-40 60 -160 50Z", "#FFE3C8") + S(cd(-30, 30, 8), "#F48C9B") + mosquito_(-20, -10, 2.2) + ln("M-60 -30l-10 -10M20 -40l10 -10", 2, RED)
@sc("cafe")
def _(): return S("M-100 -60H100L90 -40H-90Z", RED) + "".join(S(f"M{x} -60h20l-4 20h-20Z", C) for x in (-80, -40, 0, 40)) + S(rd(-90, -40, 180, 110, 0), "#F4EBDD") + put("table", 0, GROUND - 40, .45) + cup(0, 22, .5) + fig(-50, GROUND, .7, "wave", pick(O, P), "smile") + fig(50, GROUND, .7, "wave", pick(G, BLUE), "smile", flip=True)
@sc("bookstore")
def _(): return books_shelf(-60, GROUND, 1.2) + books_shelf(60, GROUND, 1.2) + S(rd(-30, -112, 60, 24, 4), C) + put("book", 0, -100, .16) + fig(0, GROUND, .8, "hold", pick(Y, O), "smile") + put("book", 22, -14, .2)
@sc("aquarium")
def _(): return S(rd(-140, -100, 280, 170, 10), "#5E9ED6") + shark_(-10, -20, 1.2) + fish(80, 20, .5) + "".join(fig(x, GROUND, .6, "point", c, "open", kid=True) for x, c in [(-110, Y), (-70, O)])
@sc("cliff")
def _(): return S("M-174 70V-30H20L40 70Z", "#8B7355") + S("M-174 -30H20", "none") + S("M-174 -40H20V-30H-174Z", "#7BC67E") + sea(40, 174, 50) + fig(-60, -30, .7, "point", pick(O, Y), "open", kid=True) + S(rd(-14, -70, 30, 26, 2), Y) + txt(1, -52, "!", 20, RED)
@sc("compass")
def _(): return compass_(0, 10, 2.4)
@sc("telescope")
def _(): return f'<rect x="-174" y="-131" width="348" height="201" fill="#2E3650"/>' + crescent(100, -80, 1) + "".join(dot(x, y, 2, C) for x, y in [(-140, -90), (-60, -110), (20, -100), (150, -20), (-120, -10)]) + telescope_(20, 20, 1.2) + fig(-40, GROUND, .8, "hold", pick(Y, O), "smile")
@sc("microscope")
def _(): return put("table", 0, GROUND - 50, .7) + microscope_(-10, 10, 1.3) + fig(60, GROUND, .8, "hold", pick(G, BLUE), "open", kid=True, flip=True) + S(cd(-110, -60, 26), "#E6F5EC") + "".join(S(ed(x, y, 6, 3), "#4CAF7A") for x, y in [(-118, -66), (-104, -54), (-110, -70)])
@sc("magnet")
def _(): return magnet_(0, -10, 2.2) + "".join(ln(f"M{x} {y}h12q4 0 4 4t-4 4h-10q-3 0 -3 -3", 2.5, "#9AA1B0") for x, y in [(-50, 6), (20, 6), (-20, 40), (40, 60), (-80, 60)])
@sc("flashlight")
def _(): return f'<rect x="-174" y="-131" width="348" height="262" fill="#2E3650"/>' + fig(-90, GROUND, 1, "hold", pick(O, Y), "smile") + flashlight_(-56, -24, 1.1, -10) + tent_(110, GROUND, .8)
@sc("drum")
def _(): return drum_(-20, GROUND, 2) + fig(60, GROUND, .9, "up", pick(RED, BLUE), "open", flip=True) + ln("M40 -40L0 0M80 -40L30 -10", 3, "#B5794A") + ln("M-80 -30l-10 -8M-80 -14l-14 0", 2.5) + txt(-110, -60, "♪", 0.1)
@sc("violin")
def _(): return fig(0, GROUND, 1.1, "hold", pick(LAV, P), "sleepy", pick(O, B)) + violin_(28, 0, .9, -70) + ln("M10 -30L70 20", 2.5, "#5E3B22") + note(80, -70, 1, B)
@sc("trumpet")
def _(): return fig(-40, GROUND, 1.1, "hold", pick(BLUE, RED), "open") + trumpet_(14, -16, 1.2) + ln("M60 -36l20 -14M64 -16h26M60 4l20 14", 3, Y)
@sc("flute")
def _(): return fig(-10, GROUND, 1.1, "hold", pick(G, Y), "flat", pick(O, B)) + flute_(30, -15, .8, 0) + "".join(txt(x, y, "♪", 22, BLUE) for x, y in [(90, -70), (120, -40)])
@sc("rake")
def _(): return tree(-120, GROUND - 60, .8).replace("#4CAF7A", O) + "".join(S(ed(x, y, 10, 5), c) for x, y, c in [(40, 64, O), (60, 60, RED), (80, 66, Y), (100, 62, O), (70, 50, RED), (90, 52, Y)]) + fig(-10, GROUND, 1, "hold", pick(BLUE, G), "smile") + ln("M20 -20L60 60", 4, "#8B5A3C") + ln("M48 64l26 -10M52 66l6 -14M62 62l2 -12", 3, "#5A6178")
@sc("mop")
def _(): return S(rd(-174, 60, 348, 10, 0), "#C9D6E6") + fig(-20, GROUND, 1, "hold", pick(G, O), "smile") + ln("M10 -20L40 60", 4, "#8B5A3C") + "".join(ln(f"M40 60l{d} 8", 3, "#9AA1B0") for d in (-12, -6, 0, 6, 12)) + sparkle(80, 50, 8, "#9CC8F0") + sparkle(110, 40, 6, "#9CC8F0")
@sc("stack")
def _(): return put("table", 0, GROUND - 40, .7) + "".join(S(ed(0, 20 - i * 8, 36, 6), C) for i in range(5)) + fig(90, GROUND, .8, "give", pick(Y, P), "smile", flip=True)
@sc("paddle")
def _(): return f'<rect x="-174" y="30" width="348" height="40" fill="#9CC8F0"/>' + S("M-60 30Q0 50 60 30L50 20H-50Z", RED) + fig(-10, 30, .7, "hold", pick(Y, O), "smile") + fig(30, 30, .7, "hold", pick(G, BLUE), "smile") + ln("M-20 -10L10 50M20 -10L50 50", 3, "#8B5A3C") + "".join(ln(f"M{x} 44q6 -4 12 0", 2, C) for x in (-120, 80, 120))
@sc("roar")
def _(): return lion_(-20, GROUND, 1.4) + "".join(ln(f"M{40+i*14} {-40-i*4}q10 20 0 40", 3, RED) for i in range(3))
@sc("buzz")
def _(): return "".join(S(blob(x, y, 14, random.Random(x), .1), c) + S(cd(x, y, 5), Y) for x, y, c in [(-60, 20, P), (0, 0, RED), (60, 24, LAV)]) + "".join(ln(f"M{x} {y+14}V70", 3, G) for x, y in [(-60, 20), (0, 0), (60, 24)]) + bee_(-30, -50, 1) + bee_(40, -60, 1)
@sc("chirp")
def _(): return tree(60, GROUND - 60, 1.2) + bird(-40, -40, 1, Y) + bird(0, -60, 1, BLUE) + sun_(-120, -80, 18) + txt(-60, -80, "♪", 22, BLUE) + txt(-20, -100, "♪", 18, BLUE)
@sc("drip")
def _(): return faucet_(-10, -40, 1.6) + drop(-10, -10, 5, "#5E9ED6") + drop(-10, 20, 5, "#5E9ED6") + S(ed(-10, 60, 40, 8), "#C9CED8") + ln("M-30 56q20 -8 40 0", 2, "#5E9ED6")
@sc("glow")
def _(): return f'<rect x="-174" y="-131" width="348" height="262" fill="#2E3650"/>' + "".join(firefly_(x, y) for x, y in [(-100, -40), (-40, -80), (20, -20), (80, -70), (120, 0), (-60, 10), (50, 30)]) + "".join(ln(f"M{x} 70q-6 -30 4 -60", 3, "#2F8F4E") for x in (-140, -120, 130, 150))
@sc("flow")
def _(): return S("M-174 70V-40L-60 -90L40 -30L174 -60V70Z", "#7BC67E") + ln("M-120 -60Q-80 -20 -20 -10T60 40T120 60", 16, "#5E9ED6") + S("M90 70Q120 46 174 40V70Z", "#3E7DD1") + arrow(-40, -40, 10, -20, BLUE, 3)
@sc("pop")
def _(): return fig(-50, GROUND, 1, "up", pick(O, Y), "open", kid=True) + ln("M-30 -40Q0 -40 30 -56", 1.5) + "".join(ln(f"M{40+math.cos(a)*14:.0f} {-60+math.sin(a)*14:.0f}L{40+math.cos(a)*34:.0f} {-60+math.sin(a)*34:.0f}", 3, RED) for a in [i * 0.785 for i in range(8)]) + "".join(S(f"M{x} {y}l6 -4l2 8Z", RED) for x, y in [(20, -40), (60, -80), (54, -36)])
@sc("tilt")
def _(): return f'<g transform="rotate(-20 0 0)">' + put("dog", 0, 0, .7) + "</g>" + txt(80, -70, "?", 30)
@sc("nibble")
def _(): return rabbit(-20, GROUND, 1.6) + carrot(30, 30, 1.2, -30) + S(f"M22 20l6 -4l2 6Z", PAPER)
@sc("sip")
def _(): return fig(-20, GROUND, 1.1, "hold", pick(P, LAV), "sleepy", pick(O, B)) + cup(20, -46, .5) + "".join(ln(f"M{x} -80q-6 -8 0 -16", 2, "#9AA1B0") for x in (16, 26))
@sc("gulp")
def _(): return fig(-10, GROUND, 1.1, "hold", pick(BLUE, RED), "open") + f'<g transform="rotate(-50 12 -20)">' + S(rd(2, -40, 20, 34, 3), "#DDEFFF") + S(rd(2, -24, 20, 18, 3), "#9CC8F0") + "</g>" + sweat(-40, -50) + sun_(110, -80, 18)
@sc("mumble")
def _(): return bed_(0, GROUND, 1.2) + PP(-40, 20, .5, "sleepy", Y) + bubble(30, -50, "...mm", 18) + zz(-70, -20, .8)
@sc("dash")
def _(): return S(rd(80, -60, 40, 130, 4), "#B5794A") + dot(110, 10, 3, Y) + fig(-10, GROUND, 1, "run", pick(Y, O), "open", kid=True) + lines_fast(-90, -10, 3, 40, 16)
@sc("stroll")
def _(): return S("M-174 0H174V30H-174Z", "#5E9ED6") + S("M-174 30H174V70H-174Z", "#F4DCA8") + fig(-30, GROUND, .9, "walk", pick(O, P), "smile", pick(O, B)) + fig(20, GROUND, .95, "walk", pick(BLUE, G), "smile") + sun_(110, -80, 18) + "".join(S(ed(x, 60, 4, 2), "#C9B48A") for x in (-80, -110, 70))
@sc("fetch")
def _(): return fig(-90, GROUND, .9, "give", pick(G, BLUE), "smile") + put("dog", 30, 20, .5) + ball(14, 50, 10, RED) + lines_fast(110, 20, 3, 30, 12)
@sc("unwrap")
def _(): return fig(-30, GROUND, 1, "up", pick(P, Y), "open", pick(O, B), kid=True) + box(40, 30, .7, BLUE, True) + ln("M40 -20q20 -40 40 -20M40 -20q-10 -40 -30 -30", 3, RED) + "".join(sparkle(x, y, 7, Y) for x, y in [(80, -50), (20, -60)])
@sc("erase")
def _(): return S(rd(-120, -100, 200, 120, 4), "#2F5D4A") + S(rd(-124, -104, 208, 128, 6), "none") + txt(-80, -40, "ABC", 26, C) + f'<path d="M-20 -70H70V-20H-20Z" fill="#2F5D4A"/>' + S(rd(10, -64, 30, 16, 3), Y) + fig(110, GROUND, .9, "point", pick(BLUE, O), "smile", flip=True)
@sc("underline")
def _(): return S(rd(-110, -90, 200, 140, 4), C) + "".join(ln(f"M-90 {y}H{60 if y!=-20 else 30}", 3, "#C9CED8") for y in (-60, -40, -20, 0, 20)) + txt(-56, -14, "new", 18) + ln("M-80 -6H-30", 4, RED) + pencil_(10, -20, .6, -40)
@sc("doze")
def _(): return sofa(0, GROUND, 1.4) + fig(-6, GROUND - 2, 1, "sit", pick(BLUE, G), "sleepy", "#D7DCE4") + zz(40, -50, 1)
@sc("flap")
def _(): return bird(0, -10, 2.4, BLUE, True) + ln("M-60 -60q-10 -10 -20 0M60 -60q10 -10 20 0M-70 -30h-20M70 -30h20", 3) + cloud(-110, -80, .6)
@sc("drag")
def _(): return box(60, GROUND, 1.2, "#C68B59") + fig(-40, GROUND, 1, "hold", pick(O, RED), "sad") + ln("M-14 -10L30 20", 3) + sweat(-60, -60) + lines_fast(110, 40, 3, 20, 10)
@sc("spiky")
def _(): return hedgehog_(0, GROUND - 4, 2.2) + "".join(sparkle(x, y, 6, Y) for x, y in [(-80, -50), (80, -40)])
@sc("soggy")
def _(): return bowl(0, 40, 1.8, C) + S(ed(0, 22, 44, 8), "#F4F4F4") + "".join(S(cd(x, y, 6), "#D9A66B") for x, y in [(-20, 20), (0, 24), (20, 18), (-8, 14), (10, 12)]) + fig(-100, GROUND, .8, "stand", pick(Y, O), "sad", kid=True)
@sc("greasy")
def _(): return S("M-40 -20H40L30 60H-30Z", RED) + "".join(S(rd(x, -50 + (x % 3) * 6, 8, 50, 2), "#F3C64A") for x in range(-34, 34, 10)) + "".join(drop(x, y, 4, "#E8C547") for x, y in [(-50, 20), (50, 30), (60, 0)]) + fig(110, GROUND, .8, "stand", pick(G, BLUE), "sad", flip=True)
@sc("tangled")
def _(): return ln("M-100 -40C-20 -120 40 40 -40 20S60 -80 80 0S-20 60 -60 -10S20 -40 100 40", 4, "#3A4256") + ln("M-100 40C0 -60 30 60 -20 -20S80 30 100 -40", 4, "#E5484D") + S(rd(-110, -46, 14, 12, 2), "#9AA1B0") + S(rd(96, 34, 14, 12, 2), "#9AA1B0")
@sc("wrinkled")
def _(): return shirt(0, 0, 2.2, "#F4F4F4") + ln("M-30 -20l14 10l-8 10l16 6M10 -10l-6 16l14 4M-10 30l10 -6l6 10", 2.5, "#9AA1B0") + fig(110, GROUND, .8, "stand", pick(BLUE, G), "sad", flip=True)
@sc("checkered")
def _(): return fig(0, GROUND, 1.1, "stand", C, "smile", pick(O, B)) + S("M-18 26H18L28 60H-28Z", RED) + "".join(S(rd(-22 + i * 11 + (j % 2) * 5.5, 30 + j * 10, 5.5, 10, 0), C, 0) for i in range(4) for j in range(3))
@sc("bald")
def _(): return fig(0, GROUND, 1.2, "stand", pick(G, BLUE), "smile", "#FFE3C8") + S("M-21 -64Q-26 -70 -19 -74", "#D7DCE4") + ln("M-20 -60q-6 -4 -2 -12M20 -60q6 -4 2 -12", 4, "#D7DCE4") + sparkle(0, -110, 8, Y)
@sc("muscular")
def _(): return fig(0, GROUND, 1.2, "up", pick(RED, O), "smile") + S(cd(-20, -14, 9), "#FFE3C8") + S(cd(20, -14, 9), "#FFE3C8") + "".join(sparkle(x, y, 7, Y) for x, y in [(-60, -80), (60, -80)])
@sc("pale")
def _(): return bigface(0, -10, 1.6, "sad", B).replace("#FFE3C8", "#E6ECD8") + ln("M-20 -24l-6 -8M-10 -26v-10M20 -24l6 -8", 2.5, "#7BA05B") + fig(110, GROUND, .7, "stand", pick(P, O), "open", pick(O, B), flip=True)
@sc("itchy")
def _(): return fig(0, GROUND, 1.1, "wave", pick(G, Y), "sad") + ln("M-30 -40l-10 -6M-30 -30h-14M-30 -20l-10 6", 2.5, RED) + "".join(dot(x, y, 2.5, RED) for x, y in [(-6, -30), (6, -20), (-4, -10)])
@sc("sweaty")
def _(): return sun_(110, -80, 22) + fig(-10, GROUND, 1.1, "stand", pick(BLUE, RED), "open") + sweat(20, -80) + sweat(-30, -70) + drop(16, -30, 4, "#5E9ED6") + lines_fast(-90, -10, 3, 30, 14)
@sc("misty")
def _(): return tree(-90, GROUND - 60, 1) + tree(90, GROUND - 50, .8) + "".join(f'<rect x="-174" y="{y}" width="348" height="16" rx="8" fill="#FFFFFF" opacity=".75"/>' for y in (-70, -30, 10, 40)) + sun_(0, -90, 14)
@sc("starry")
def _(): return f'<rect x="-174" y="-131" width="348" height="201" fill="#2E3650"/>' + "".join(star(x, y, r, Y, 2) for x, y, r in [(-140, -100, 6), (-90, -60, 5), (-40, -110, 7), (20, -70, 5), (70, -100, 6), (130, -60, 7), (-120, -20, 4), (100, -10, 4), (0, -30, 5), (50, -40, 3)]) + fig(-40, GROUND, .6, "point", pick(Y, O), "open", kid=True) + fig(-10, GROUND, .7, "stand", pick(BLUE, G), "smile")
@sc("wavy")
def _(): return fig(0, GROUND, 1.1, "stand", pick(P, LAV), "smile", "#8B5A3C") + ln("M-17 -26q-7 8 0 16t0 16t0 16", 7, "#8B5A3C") + ln("M17 -26q7 8 0 16t0 16t0 16", 7, "#8B5A3C")
@sc("shaggy")
def _(): return S(blob(0, 10, 60, random.Random(7), .18), "#C9A06B") + "".join(ln(f"M{x} {y}l-4 10", 3, "#8B6A3F") for x, y in [(-40, -10), (-20, 20), (10, -20), (30, 10), (-10, 40), (40, 40), (0, 0)]) + S(cd(-60, -30, 26), "#C9A06B") + S(f"M-80 -46q-10 20 0 34", "#C9A06B") + dot(-66, -32, 3) + dot(-84, -24, 4) + S(rd(-30, 56, 12, 18, 3), "#C9A06B") + S(rd(20, 56, 12, 18, 3), "#C9A06B")
@sc("upward")
def _(): return fig(-40, GROUND, .8, "point", pick(Y, O), "open", kid=True) + balloon_(40, -60, 1.2, RED) + arrow(90, 0, 90, -90, BLUE, 4)
@sc("downward")
def _(): return S("M-174 -60Q-40 -50 40 30Q80 60 174 64V70H-174Z", "#9AA1B0") + S("M-174 -131V-60Q-40 -50 40 30Q80 60 174 64V-131Z", "none") + sea(60, 174, 56) + arrow(-120, -40, 0, 20, C, 3) + put("car", -60, -30, .25)
@sc("patiently")
def _(): return put("cat", -40, 20, .6) + S(rd(40, -50, 70, 110, 4), "#B5794A") + dot(100, 0, 3, Y) + wall_clock(110, -90, .6) + txt(-40, -90, "...", 24)
@sc("bravely")
def _(): return put("house", 50, 20, .6) + "".join(S(f"M{x} {y}q-10 -20 6 -36q0 20 10 16q6 -20 -2 -30q20 16 6 50Z", O) for x, y in [(30, -20), (70, -30)]) + fig(-50, GROUND, 1, "hold", RED, "smile") + helmet_(-50, -16, 1.0, Y) + fig(-20, GROUND - 40, .5, "up", pick(BLUE, G), "open", kid=True)
@sc("calmly")
def _(): return fig(-40, GROUND, 1.1, "give", pick(G, BLUE), "smile") + fig(60, GROUND, .9, "stand", pick(Y, O), "flat", kid=True, flip=True) + bubble(-10, -100, "...", 16)


# ---------- 追加の100語(14回目)の例文の絵 ----------
def donkey_(x, y, s=1):
    return horse(x, y, s, "#9AA1B0") + S(ed(x + 40 * s, y - 84 * s, 4 * s, 12 * s), "#9AA1B0") + S(ed(x + 48 * s, y - 82 * s, 4 * s, 12 * s), "#9AA1B0")


def lamb_(x, y, s=1):
    return sheep_(x, y, s * .7)


def beetle_(x, y, s=1):
    return "".join(ln(f"M{f(x+d*8*s)} {f(y)}l{f(d*12*s)} {f(k*s)}", 2) for d in (-1, 1) for k in (-6, 2, 10)) + S(ed(x, y, 14 * s, 18 * s), "#5E3B22") + ln(f"M{f(x)} {f(y-18*s)}V{f(y+18*s)}", 2) + S(cd(x, y - 22 * s, 7 * s), "#3E2416") + ln(f"M{f(x)} {f(y-28*s)}q-2 -10 8 -16", 3, "#3E2416")


def caterpillar_(x, y, s=1):
    return "".join(S(cd(x + i * 12 * s, y - 8 * s - (6 * s if i in (2, 3) else 0), 8 * s), "#7BC67E") for i in range(5)) + S(cd(x + 60 * s, y - 12 * s, 10 * s), "#5BAA5E") + dot(x + 63 * s, y - 14 * s, 1.8 * s) + ln(f"M{f(x+58*s)} {f(y-22*s)}l-2 -6M{f(x+64*s)} {f(y-22*s)}l2 -6", 2)


def goldfish_(x, y, s=1, flip=False):
    o = S(ed(x, y, 14 * s, 9 * s), "#F08A3C") + S(f"M{f(x-12*s)} {f(y)}L{f(x-24*s)} {f(y-9*s)}V{f(y+9*s)}Z", "#F08A3C") + dot(x + 7 * s, y - 2 * s, 1.6 * s)
    return f'<g transform="translate({f(2*x)} 0) scale(-1 1)">{o}</g>' if flip else o


def pigeon_(x, y, s=1):
    g = "#9AA1B0"
    return ln(f"M{f(x-4*s)} {f(y-6*s)}v6M{f(x+4*s)} {f(y-6*s)}v6", 2, "#F48C9B") + S(ed(x, y - 16 * s, 16 * s, 11 * s), g) + S(f"M{f(x-14*s)} {f(y-18*s)}L{f(x-26*s)} {f(y-12*s)}L{f(x-14*s)} {f(y-10*s)}Z", "#7A8190") + S(cd(x + 12 * s, y - 28 * s, 7 * s), "#7A8190") + dot(x + 14 * s, y - 30 * s, 1.4 * s) + S(f"M{f(x+18*s)} {f(y-28*s)}l5 2l-5 2Z", "#F3C64A")


def seagull_(x, y, s=1):
    return ln(f"M{f(x-30*s)} {f(y)}Q{f(x-14*s)} {f(y-16*s)} {f(x)} {f(y)}Q{f(x+14*s)} {f(y-16*s)} {f(x+30*s)} {f(y)}", 4, B) + S(ed(x, y + 2 * s, 8 * s, 4 * s), C)


def lizard_(x, y, s=1):
    c = "#6FBF73"
    return ln(f"M{f(x-20*s)} {f(y)}q-20 0 -30 10", 5 * s, c) + S(ed(x, y, 22 * s, 7 * s), c) + S(ed(x + 26 * s, y - 2 * s, 9 * s, 6 * s), c) + dot(x + 28 * s, y - 4 * s, 1.5 * s) + "".join(ln(f"M{f(x+dx*s)} {f(y)}l{f(-4*s)} {f(9*s)}", 3, c) for dx in (-12, 12))


def otter_(x, y, s=1):
    c = "#8B5A3C"
    return S(ed(x, y, 34 * s, 12 * s), c) + S(ed(x, y - 2 * s, 20 * s, 7 * s), "#D9B38C") + S(cd(x + 36 * s, y - 6 * s, 11 * s), c) + S(ed(x + 38 * s, y - 3 * s, 7 * s, 5 * s), "#D9B38C") + dot(x + 34 * s, y - 9 * s, 1.5 * s) + dot(x + 42 * s, y - 9 * s, 1.5 * s) + S(cd(x + 6 * s, y - 14 * s, 6 * s), "#C68B59")


def croc_(x, y, s=1, open_=True):
    c = "#4E9A5A"
    o = S(f"M{f(x-70*s)} {f(y-6*s)}Q{f(x-40*s)} {f(y-20*s)} {f(x)} {f(y-20*s)}H{f(x+20*s)}V{f(y)}H{f(x-40*s)}Z", c) + "".join(S(rd(x + dx * s, y - 4 * s, 8 * s, 8 * s, 2), c) for dx in (-34, 0))
    if open_:
        o += S(f"M{f(x+16*s)} {f(y-18*s)}L{f(x+70*s)} {f(y-40*s)}L{f(x+72*s)} {f(y-30*s)}L{f(x+20*s)} {f(y-10*s)}Z", c) + S(f"M{f(x+16*s)} {f(y-8*s)}L{f(x+72*s)} {f(y-4*s)}V{f(y+4*s)}H{f(x+16*s)}Z", c)
        o += "".join(S(f"M{f(x+(26+i*9)*s)} {f(y-14*s-i*3.6*s)}l{f(3*s)} {f(7*s)}l{f(3*s)} {f(-8*s)}Z", C, 1.5) + S(f"M{f(x+(26+i*9)*s)} {f(y-4*s)}l{f(3*s)} {f(-7*s)}l{f(3*s)} {f(7*s)}Z", C, 1.5) for i in range(5))
    return o + dot(x + 18 * s, y - 24 * s, 2.5 * s)


def barn_(x, y, s=1):
    return S(f"M{f(x-50*s)} {f(y)}V{f(y-60*s)}L{f(x)} {f(y-96*s)}L{f(x+50*s)} {f(y-60*s)}V{f(y)}Z", RED) + S(rd(x - 18 * s, y - 44 * s, 36 * s, 44 * s, 0), C) + ln(f"M{f(x-18*s)} {f(y-44*s)}L{f(x+18*s)} {f(y)}M{f(x+18*s)} {f(y-44*s)}L{f(x-18*s)} {f(y)}", 3, RED)


def cabin_(x, y, s=1):
    o = S(rd(x - 44 * s, y - 50 * s, 88 * s, 50 * s, 0), "#B5794A") + "".join(ln(f"M{f(x-44*s)} {f(y-k*s)}H{f(x+44*s)}", 2, "#8B5A3C") for k in (12, 24, 36))
    return o + S(f"M{f(x-54*s)} {f(y-50*s)}L{f(x)} {f(y-86*s)}L{f(x+54*s)} {f(y-50*s)}Z", "#5E3B22") + S(rd(x - 10 * s, y - 30 * s, 20 * s, 30 * s, 2), "#5E3B22") + S(rd(x + 18 * s, y - 40 * s, 16 * s, 14 * s, 1), Y)


def tower_(x, y, w, h, col):
    o = S(rd(x - w / 2, y - h, w, h, 0), col)
    return o + "".join(S(rd(x - w / 2 + 5 + i * 11, y - h + 8 + j * 14, 6, 8, 0), "#FFF3B0", 1.5) for i in range(int((w - 6) // 11)) for j in range(int((h - 14) // 14)))


def cactus_(x, y, s=1):
    c = "#4CAF7A"
    return S(rd(x - 10 * s, y - 70 * s, 20 * s, 70 * s, 10 * s), c) + ln(f"M{f(x-10*s)} {f(y-30*s)}h-12v-20M{f(x+10*s)} {f(y-40*s)}h12v-16", 9 * s, c) + "".join(ln(f"M{f(x+a*s)} {f(y-b*s)}l{f(a/abs(a)*4*s)} -2", 1.5) for a, b in [(-10, 50), (10, 20), (-10, 14), (10, 56)])


def sunflower_(x, y, s=1):
    o = ln(f"M{f(x)} {f(y)}V{f(y-90*s)}", 4, G) + S(f"M{f(x)} {f(y-40*s)}q16 -14 24 0q-12 10 -24 0Z", G)
    o += "".join(S(ed(x + math.cos(a) * 16 * s, y - 100 * s + math.sin(a) * 16 * s, 8 * s, 8 * s), Y) for a in [i * math.pi / 5 for i in range(10)])
    return o + S(cd(x, y - 100 * s, 12 * s), "#7A4A2E")


def acorn_(x, y, s=1):
    return S(ed(x, y + 4 * s, 9 * s, 11 * s), "#C68B59") + S(f"M{f(x-11*s)} {f(y)}Q{f(x)} {f(y-14*s)} {f(x+11*s)} {f(y)}Z", "#8B5A3C") + ln(f"M{f(x)} {f(y-7*s)}v-5", 2.5)


def sled_(x, y, s=1):
    return ln(f"M{f(x-40*s)} {f(y)}H{f(x+36*s)}q10 0 10 -10", 3, B) + S(rd(x - 36 * s, y - 14 * s, 64 * s, 8 * s, 3), RED) + ln(f"M{f(x-24*s)} {f(y-6*s)}V{f(y)}M{f(x+16*s)} {f(y-6*s)}V{f(y)}", 3)


def skateboard_(x, y, s=1):
    return S(rd(x - 30 * s, y - 14 * s, 60 * s, 7 * s, 3), "#3D6AE0") + S(cd(x - 20 * s, y - 4 * s, 4 * s), Y) + S(cd(x + 20 * s, y - 4 * s, 4 * s), Y)


def dice_(x, y, s=1, n=5):
    pts = {1: [(0, 0)], 3: [(-1, -1), (0, 0), (1, 1)], 5: [(-1, -1), (1, -1), (0, 0), (-1, 1), (1, 1)], 6: [(-1, -1), (1, -1), (-1, 0), (1, 0), (-1, 1), (1, 1)], 2: [(-1, -1), (1, 1)], 4: [(-1, -1), (1, -1), (-1, 1), (1, 1)]}[n]
    return S(rd(x - 12 * s, y - 12 * s, 24 * s, 24 * s, 5 * s), C) + "".join(dot(x + a * 6 * s, y + b * 6 * s, 2.2 * s, RED if n == 1 else B) for a, b in pts)


def yoyo_(x, y, s=1):
    return S(cd(x, y, 10 * s), RED) + S(cd(x, y, 3 * s), C)


def oven_(x, y, s=1, inner=""):
    return S(rd(x - 44 * s, y - 80 * s, 88 * s, 80 * s, 4), "#C9CED8") + S(rd(x - 34 * s, y - 56 * s, 68 * s, 44 * s, 4), "#5A3A2A") + f'<rect x="{f(x-34*s)}" y="{f(y-56*s)}" width="{f(68*s)}" height="{f(44*s)}" fill="#F7A84A" opacity=".35"/>' + inner + "".join(S(cd(x + dx * s, y - 70 * s, 4 * s), B) for dx in (-24, -8, 8, 24))


def microwave_(x, y, s=1, inner=""):
    return S(rd(x - 44 * s, y - 50 * s, 88 * s, 50 * s, 6), "#E4E6F0") + S(rd(x - 36 * s, y - 42 * s, 50 * s, 34 * s, 3), "#3A4256") + inner + "".join(S(rd(x + 22 * s, y - (40 - k * 10) * s, 12 * s, 6 * s, 1), "#9AA1B0") for k in range(3))


def toaster_(x, y, s=1):
    return S(rd(x - 34 * s, y - 40 * s, 68 * s, 40 * s, 10 * s), "#C9CED8") + S(rd(x - 20 * s, y - 42 * s, 14 * s, 4 * s, 1), B) + S(rd(x + 6 * s, y - 42 * s, 14 * s, 4 * s, 1), B) + S(rd(x + 34 * s, y - 26 * s, 6 * s, 10 * s, 2), B)


def toast_(x, y, s=1, rot=0):
    return f'<g transform="rotate({rot} {f(x)} {f(y)})">' + S(f"M{f(x-12*s)} {f(y+14*s)}V{f(y-6*s)}Q{f(x-14*s)} {f(y-16*s)} {f(x)} {f(y-16*s)}Q{f(x+14*s)} {f(y-16*s)} {f(x+12*s)} {f(y-6*s)}V{f(y+14*s)}Z", "#E8B86B") + "</g>"


def hanger_(x, y, s=1):
    return ln(f"M{f(x)} {f(y)}q0 -10 6 -10q6 0 4 8L{f(x+40*s)} {f(y+24*s)}H{f(x-40*s)}Z", 3, "#9AA1B0")


def alarm_(x, y, s=1, ring=False):
    o = S(cd(x - 14 * s, y - 30 * s, 8 * s), RED) + S(cd(x + 14 * s, y - 30 * s, 8 * s), RED) + ln(f"M{f(x-14*s)} {f(y)}l-6 6M{f(x+14*s)} {f(y)}l6 6", 4) + S(cd(x, y - 14 * s, 18 * s), RED) + S(cd(x, y - 14 * s, 13 * s), C) + ln(f"M{f(x)} {f(y-14*s)}v-8M{f(x)} {f(y-14*s)}h6", 2)
    if ring:
        o += ln(f"M{f(x-30*s)} {f(y-40*s)}l-8 -8M{f(x+30*s)} {f(y-40*s)}l8 -8M{f(x-34*s)} {f(y-22*s)}h-10M{f(x+34*s)} {f(y-22*s)}h10", 3, RED)
    return o


def bathtub_(x, y, s=1):
    o = S(f"M{f(x-60*s)} {f(y-40*s)}H{f(x+60*s)}V{f(y-20*s)}Q{f(x+60*s)} {f(y-4*s)} {f(x+44*s)} {f(y-4*s)}H{f(x-44*s)}Q{f(x-60*s)} {f(y-4*s)} {f(x-60*s)} {f(y-20*s)}Z", C) + ln(f"M{f(x-44*s)} {f(y-4*s)}v4M{f(x+44*s)} {f(y-4*s)}v4", 4)
    return o


def bubbles_(pts):
    return "".join(f'<circle cx="{f(x)}" cy="{f(y)}" r="{f(r)}" fill="#EAF6FF" stroke="{B}" stroke-width="2"/>' for x, y, r in pts)


def bush_(x, y, s=1):
    return S(blob(x, y - 20 * s, 30 * s, random.Random(int(x) + 3), .2), "#4CAF7A")


def register_(x, y, s=1):
    return S(rd(x - 30 * s, y - 40 * s, 60 * s, 40 * s, 4), "#5A6178") + S(rd(x - 20 * s, y - 56 * s, 40 * s, 16 * s, 3), "#3A4256") + S(rd(x - 14 * s, y - 52 * s, 28 * s, 8 * s, 1), "#7BE0A0")


def comet_(x, y, s=1):
    return f'<path d="M{f(x)} {f(y-8*s)}L{f(x-90*s)} {f(y-40*s)}L{f(x-80*s)} {f(y-14*s)}L{f(x-96*s)} {f(y+4*s)}Z" fill="#FFF3B0" opacity=".8"/>' + star(x, y, 10 * s, Y, 2)


def ghost_(x, y, s=1):
    return S(f"M{f(x-20*s)} {f(y)}V{f(y-30*s)}A{f(20*s)} {f(20*s)} 0 0 1 {f(x+20*s)} {f(y-30*s)}V{f(y)}l-7 -6l-6 6l-7 -6l-7 6l-6 -6Z", "#F4F4F4") + dot(x - 7 * s, y - 32 * s, 2.5 * s) + dot(x + 7 * s, y - 32 * s, 2.5 * s)


def glass_(x, y, s=1, col="#FFF3B0", bubbles=False):
    o = S(f"M{f(x-12*s)} {f(y-40*s)}L{f(x-10*s)} {f(y)}H{f(x+10*s)}L{f(x+12*s)} {f(y-40*s)}Z", "#EAF6FF") + S(f"M{f(x-11*s)} {f(y-30*s)}L{f(x-10*s)} {f(y)}H{f(x+10*s)}L{f(x+11*s)} {f(y-30*s)}Z", col)
    if bubbles:
        o += "".join(f'<circle cx="{f(x+a*s)}" cy="{f(y-b*s)}" r="{f(1.8*s)}" fill="none" stroke="{B}" stroke-width="1.2"/>' for a, b in [(-4, 8), (3, 14), (-2, 20), (5, 24), (0, 36), (-5, 42), (4, 46)])
    return o


@sc("dancer")
def _(): return S(rd(-140, 40, 280, 30, 0), "#B5794A") + fig(0, 40, 1, "up", pick(P, LAV), "smile", pick(O, B)) + S("M-14 0H14L30 20H-30Z", pick(P, LAV)) + ln("M-40 -60q-14 10 -10 26M40 -60q14 10 10 26", 2.5) + sparkle(-80, -70, 9, Y) + sparkle(80, -60, 9, Y)
@sc("sailor")
def _(): return sea(-174, 174, 50) + S("M-120 50L-100 20H100L120 50Z", "#C4553A") + fig(-20, 20, .8, "hold", C, "smile") + S(rd(-34, -58, 28, 6, 2), C) + ln("M4 -24Q60 -60 100 -110", 3, "#B5794A")
@sc("carpenter")
def _(): return S(rd(20, -80, 100, 8, 1), "#C68B59") + S(rd(20, -40, 100, 8, 1), "#C68B59") + ln("M24 -72V-40M116 -72V-40", 4, "#8B5A3C") + fig(-50, GROUND, 1, "hold", pick(BLUE, O), "smile") + hammer_(-14, -26, .8)
@sc("plumber")
def _(): return S(rd(-30, -10, 100, 14, 2), "#C9CED8") + S(rd(-20, 4, 80, 66, 0), "#E4E6F0") + ln("M20 -10v-24h14", 5, "#9AA1B0") + ln("M20 70V40H44", 5, "#9AA1B0") + fig(-80, GROUND, .9, "hold", "#3D6AE0", "smile") + ln("M-52 -14l30 10", 5, RED) + sparkle(60, -40, 8, "#9CC8F0")
@sc("gardener")
def _(): return bush_(-10, GROUND, 1.2) + bush_(60, GROUND, 1.2) + "".join(S(ed(x, 64, 5, 2), "#4CAF7A") for x in (20, 30, 44)) + fig(-90, GROUND, 1, "hold", pick(G, O), "smile") + hat(-90, -26, .5, Y) + ln("M-60 -36l26 -10M-60 -34l26 4", 4, "#9AA1B0")
@sc("cashier")
def _(): return fig(-80, GROUND, 1, "give", pick(RED, BLUE), "smile") + S(rd(-150, 20, 150, 50, 0), "#C68B59") + register_(-110, 20, .8) + fig(80, GROUND, 1, "hold", pick(O, P), "smile", flip=True) + "".join(coin(x, y, 6, Y) for x, y in [(-30, 14), (-16, 18)])
@sc("tourist")
def _(): return put("mountain", 0, -40, .6) + "".join(fig(x, GROUND, .8, "hold", c, "smile") + camera(x + 26, GROUND - 46, .3) for x, c in [(-110, O), (-40, P)]) + fig(60, GROUND, .8, "point", pick(G, BLUE), "open") + hat(60, -6, .45, Y)
@sc("champion")
def _(): return S(rd(-40, 30, 80, 40, 2), "#C9CED8") + S(rd(-30, 30, 60, 6, 0), Y) + fig(0, 30, .9, "up", pick(RED, BLUE), "smile", pick(O, B)) + trophy_(0, -80, .7) + "".join(sparkle(x, y, 8, Y) for x, y in [(-70, -60), (70, -70)]) + ball(110, 50, 10, "#C9E265")
@sc("toddler")
def _(): return fig(40, GROUND, .55, "up", pick(Y, P), "open", kid=True, flip=True) + fig(-50, GROUND, 1, "give", pick(BLUE, G), "smile") + heart(80, -40, .4) + "".join(S(ed(x, 66, 5, 2), "#C9CED8") for x in (70, 90))
@sc("heel")
def _(): return S("M-80 40H40Q70 40 70 20V-10H20V-40H-50V0Q-80 10 -80 40Z", RED) + S("M-80 40H70V50H-80Z", B) + f'<circle cx="-56" cy="10" r="20" fill="none" stroke="{RED}" stroke-width="3" stroke-dasharray="5 4"/>' + ln("M-86 -16l-10 -8M-90 0h-14M-86 18l-10 8", 2.5, RED)
@sc("fist")
def _(): return fig(0, GROUND, 1.1, "up", pick(RED, O), "open") + S(cd(22, -32, 9), "#FFE3C8") + ln("M16 -34h12M16 -30h12", 1.5) + sparkle(50, -70, 8, Y)
@sc("lap")
def _(): return sofa(0, GROUND, 1.4) + fig(-10, GROUND - 2, 1, "sit", pick(BLUE, G), "smile") + put("cat", 16, 18, .3) + zz(40, -10, .6)
@sc("bathtub")
def _(): return bathtub_(0, GROUND, 1.5) + bubbles_([(-60, 0, 12), (-40, -10, 14), (-16, -6, 12), (10, -12, 16), (36, -4, 12), (60, -10, 13), (80, 0, 10), (-30, -30, 8), (30, -34, 7), (0, -40, 6)])
@sc("oven")
def _(): return oven_(0, GROUND, 1.3, loaf(0, 30, .5)) + "".join(ln(f"M{x} -60q-6 -8 0 -16", 2, "#9AA1B0") for x in (-20, 0, 20))
@sc("microwave")
def _(): return S(rd(-120, 20, 240, 50, 0), "#C68B59") + microwave_(-10, 20, 1.3, bowl(-22, -2, .5, C)) + fig(110, GROUND, .8, "point", pick(G, O), "smile", flip=True)
@sc("toaster")
def _(): return toaster_(0, 50, 1.3) + toast_(-16, -30, 1.2, -15) + toast_(16, -40, 1.2, 15) + ln("M-30 -60l-6 -10M30 -70l6 -10", 2.5)
@sc("closet")
def _(): return S(rd(-30, -100, 110, 170, 4), "#C68B59") + S(rd(-22, -92, 94, 154, 2), "#F4EBDD") + ln("M-22 -80H72", 3, "#9AA1B0") + "".join(shirt(x, -50, .5, c) for x, c in [(0, BLUE), (24, RED)]) + fig(-90, GROUND, .9, "give", pick(O, Y), "smile") + S("M-62 -24H-44L-40 20H-66Z", G)
@sc("attic")
def _(): return S("M-150 70L0 -100L150 70Z", "#B5794A") + S("M-110 70L0 -56L110 70Z", "#F4EBDD") + "".join(box(x, 70, .55, "#C68B59") for x in (-50, 0)) + box(-26, 40, .45, "#D9A66B") + S(cd(0, -24, 10), "#FFF3B0") + "".join(ln(f"M{x} {y}l10 6", 1.5, "#9AA1B0") for x, y in [(50, 10), (-80, 30)])
@sc("hanger")
def _(): return ln("M-120 -80H120", 4, "#9AA1B0") + hanger_(0, -80, 1.3) + shirt(0, -2, 1.3, pick(BLUE, G)) + fig(-110, GROUND, .8, "give", pick(O, P), "smile")
@sc("alarm clock")
def _(): return bed_(-30, GROUND, 1.1) + PP(-70, 20, .45, "sleepy", Y) + alarm_(90, 10, 1.2, True) + S(rd(70, 10, 40, 60, 2), "#C68B59") + sun_(110, -80, 16)
@sc("bookmark")
def _(): return S("M-80 40L0 20L80 40V-40L0 -60L-80 -40Z", C) + ln("M0 20V-60", 3) + "".join(ln(f"M-70 {-34+k*12}H-12M12 {-34+k*12}H70", 2, "#C9CED8") for k in range(5)) + S("M30 -90H44V-30L37 -36L30 -30Z", RED)
@sc("sticker")
def _(): return S(rd(-70, -60, 120, 120, 6), BLUE) + ln("M-60 -60V60", 3, "#2F4A86") + star(-10, -10, 22, Y, 3) + fig(100, GROUND, .8, "point", pick(P, O), "smile", pick(O, B), flip=True)
@sc("plum")
def _(): return bowl(0, 40, 1.6, C) + "".join(S(cd(x, y, 14), "#7A4A9E") + S(ed(x + 4, y - 4, 3, 5), "#A57CC8") for x, y in [(-24, 16), (0, 8), (24, 16), (-10, -8), (14, -8)])
@sc("mango")
def _(): return S(f"M-40 10Q-50 -50 10 -50Q60 -40 40 20Q20 50 -40 10Z", "#F7B03C") + S(f"M-40 10Q-50 -50 10 -50Q-10 -20 -40 10Z", "#F28C38") + ln("M10 -50l4 -10", 3, "#5E3B22") + S("M14 -58q16 -14 26 0q-12 8 -26 0Z", G) + sparkle(70, -50, 9, Y)
@sc("melon")
def _(): return S(rd(-110, 40, 220, 30, 4), "#D9A66B") + S(cd(-30, 10, 34), "#9BD27F") + "".join(ln(f"M{-30+math.cos(a)*34:.0f} {10+math.sin(a)*34:.0f}L{-30-math.cos(a)*34:.0f} {10-math.sin(a)*34:.0f}", 1.5, C) for a in (0.5, 1.5, 2.6)) + knife(50, 0, .9, -30) + fig(110, GROUND, .7, "point", pick(Y, O), "open", kid=True, flip=True)
@sc("blueberry")
def _(): return glass_(0, 50, 2, "#F4F4F4") + "".join(S(cd(x, y, 6), "#4A5DB8") for x, y in [(-10, -12), (4, -14), (12, -6), (-4, -4), (-14, -2)]) + "".join(S(cd(x, 50, 6), "#4A5DB8") for x in (50, 64, 78))
@sc("omelet")
def _(): return S(ed(0, 40, 60, 12), "#3A4256") + ln("M60 40H120", 6, "#3A4256") + S(f"M-40 34Q0 0 40 34Z", "#F7D046") + ln("M-20 20l20 -4", 2, "#E8A930") + fig(-110, GROUND, .9, "hold", pick(BLUE, G), "smile")
@sc("spaghetti")
def _(): return plate(0, 40, 1.8) + ln("M-30 30q10 -20 20 0t20 0t20 0M-26 22q10 -16 20 0t20 0t18 0M-20 14q10 -14 20 0t20 0", 3, "#F3C64A") + S(blob(0, 14, 14, random.Random(5), .1), RED) + fork_(60, -20, 1, 30)
@sc("hamburger")
def _(): return fig(-50, GROUND, 1.1, "hold", pick(O, BLUE), "open") + '<g transform="translate(-14 40)">' + S("M0 -40Q20 -66 40 -40Z", "#E8B86B") + S(rd(0, -40, 40, 8, 3), "#7A4A2E") + S(rd(-2, -32, 44, 4, 2), G) + S("M0 -28H40Q40 -20 20 -20Q0 -20 0 -28Z", "#E8B86B") + "</g>"
@sc("pretzel")
def _(): return put("station", -70, 0, .5) + ln("M40 10C0 -40 70 -60 60 -10S20 30 10 -10S70 -40 80 10", 9, "#B5652A") + fig(120, GROUND, .8, "hold", pick(G, P), "smile", flip=True)
@sc("porridge")
def _(): return bowl(0, 40, 1.8, "#C4553A") + S(ed(0, 12, 50, 8), "#F4EBDD") + spoon_(40, -20, 1, 30) + "".join(ln(f"M{x} -10q-6 -10 0 -20", 2, "#9AA1B0") for x in (-20, 0, 20)) + "".join(snowflake(x, y, 6) for x, y in [(-110, -70), (110, -60)])
@sc("lemonade")
def _(): return glass_(0, 50, 2.2) + S(f"M16 -40a10 10 0 1 1 0 0.1Z", Y) + ln("M-6 -50l10 -30", 3, RED) + "".join(S(rd(x, y, 8, 8, 1), "#DDEFFF") for x, y in [(-10, 10), (4, 0)]) + lemon(-80, 40, 1.4)
@sc("donkey")
def _(): return donkey_(-10, GROUND, 1.1) + S(rd(-42, 4, 18, 24, 3), "#C68B59") + S(rd(-16, 4, 18, 24, 3), "#C68B59") + ln("M-34 4V0H-8V4", 2)
@sc("lamb")
def _(): return fig(70, GROUND, 1, "give", pick(P, Y), "smile", pick(O, B), flip=True) + S(rd(18, 10, 12, 22, 3), "#F4F4F4") + S(rd(18, 22, 12, 10, 2), "#FFF8E8") + '<g transform="translate(-30 0) scale(-1 1)">' + lamb_(0, GROUND, 2) + "</g>"
@sc("beetle")
def _(): return fig(-50, GROUND, 1, "hold", pick(G, Y), "open", kid=True) + beetle_(-12, -36, 1.2) + tree(90, GROUND - 60, .8)
@sc("caterpillar")
def _(): return S("M-120 40Q-20 -60 110 -20Q20 60 -120 40Z", "#4CAF7A") + S("M60 -20Q80 -30 110 -20Q90 0 70 10Z", PAPER) + caterpillar_(-40, 20, 1.4)
@sc("goldfish")
def _(): return S("M-70 -40H70V50Q70 66 54 66H-54Q-70 66 -70 50Z", "#DDEFFF") + S("M-70 -20H70V50Q70 66 54 66H-54Q-70 66 -70 50Z", "#9CC8F0") + goldfish_(-20, 10, 1.4) + goldfish_(30, 36, 1.2, True) + ln("M-30 66q-6 -20 4 -30M40 66q6 -16 -4 -26", 3, G)
@sc("pigeon")
def _(): return tree(-120, GROUND - 60, .7) + bench(110, GROUND, .8) + "".join(pigeon_(x, GROUND, 1.2) for x in (-40, 20)) + pigeon_(60, GROUND, 1)
@sc("seagull")
def _(): return S(rd(-174, 30, 348, 40, 0), "#5E9ED6") + "".join(ln(f"M{x} {y}q8 -6 16 0", 2, C) for x, y in [(-120, 44), (-30, 56), (60, 46), (120, 60)]) + seagull_(-20, -40, 1.6) + seagull_(80, -70, 1) + sun_(-110, -80, 16)
@sc("lizard")
def _(): return S("M-90 70Q-90 20 -30 10Q50 0 80 40L90 70Z", "#9AA1B0") + lizard_(0, 6, 1.6) + sun_(110, -80, 18)
@sc("otter")
def _(): return S(rd(-174, 0, 348, 70, 0), "#5E9ED6") + otter_(-20, 6, 1.6) + "".join(ln(f"M{x} {y}q8 -6 16 0", 2, C) for x, y in [(-120, 30), (60, 40), (110, 20)])
@sc("crocodile")
def _(): return S(rd(-174, 40, 348, 30, 0), "#7FB2B0") + croc_(-30, 46, 1.5)
@sc("barn")
def _(): return barn_(-30, GROUND, 1.3) + cow(-30, GROUND, .5) + ln("M40 70V30M60 70V30M80 70V30M100 70V30M40 40H110M40 56H110", 3, "#8B5A3C")
@sc("cabin")
def _(): return "".join(tree(x, GROUND - 60, s) for x, s in [(-130, .8), (-90, .6), (110, .8), (140, .6)]) + ln("M30 -6V-40", 8, "#8B5A3C") + cabin_(0, GROUND, 1.2) + ln("M30 -46q-6 -10 2 -18", 2, "#9AA1B0")
@sc("skyscraper")
def _(): return tower_(-90, GROUND, 50, 150, "#5E7AB8") + tower_(-30, GROUND, 46, 190, "#7B8FC6") + tower_(30, GROUND, 54, 170, "#4A64A8") + tower_(95, GROUND, 46, 130, "#8C9FD0")
@sc("cactus")
def _(): return S(rd(-174, 50, 348, 20, 0), "#F4DCA8") + cactus_(-10, 60, 1.4) + sun_(100, -80, 22)
@sc("sunflower")
def _(): return sunflower_(-50, GROUND, 1.5) + sunflower_(40, GROUND, 1.4) + fig(0, GROUND, .8, "point", pick(Y, O), "open", kid=True)
@sc("acorn")
def _(): return squirrel_(-10, GROUND, 1.4) + acorn_(28, -12, 1.4) + "".join(acorn_(x, 60, 1) for x in (70, 100))
@sc("pebble")
def _(): return S(rd(-174, 20, 348, 50, 0), "#5E9ED6") + fig(-110, 20, .8, "give", pick(O, G), "smile") + ln("M-80 -20Q-20 -80 40 0", 2, B).replace(f'stroke-width="2"', 'stroke-width="2" stroke-dasharray="4 5"') + S(ed(40, 2, 7, 5), "#9AA1B0") + "".join(f'<ellipse cx="40" cy="30" rx="{r}" ry="{r/3:.0f}" fill="none" stroke="{C}" stroke-width="2"/>' for r in (10, 20))
@sc("comet")
def _(): return f'<rect x="-174" y="-131" width="348" height="201" fill="#2E3650"/>' + comet_(80, -70, 1.4) + "".join(dot(x, y, 2, C) for x, y in [(-140, -100), (-60, -60), (0, -110), (130, -10), (-110, 0)]) + fig(-40, GROUND, .6, "point", pick(Y, O), "open", kid=True) + fig(-80, GROUND, .8, "stand", pick(BLUE, G), "smile")
@sc("sled")
def _(): return S("M-174 -10L174 70H-174Z", "#F4F8FC") + f'<g transform="rotate(13)">' + sled_(0, 20, 1.6) + fig(-20, 0, .6, "hold", RED, "open", kid=True) + fig(20, 0, .6, "up", BLUE, "open", kid=True) + "</g>" + "".join(snowflake(x, y, 6) for x, y in [(-120, -80), (100, -90)])
@sc("skateboard")
def _(): return put("school", 100, -10, .5) + skateboard_(-30, GROUND, 1.3) + fig(-30, GROUND - 10, 1, "run", pick(O, RED), "smile") + lines_fast(-120, 0, 3, 30, 14)
@sc("seesaw")
def _(): return S("M-10 70L0 40L10 70Z", "#9AA1B0") + f'<g transform="rotate(-12 0 40)">' + S(rd(-110, 34, 220, 10, 4), RED) + "</g>" + fig(-90, 54, .55, "hold", pick(Y, O), "smile", kid=True) + fig(90, 20, .55, "up", pick(BLUE, G), "open", kid=True, flip=True)
@sc("yo-yo")
def _(): return fig(-20, GROUND, 1.1, "hold", pick(G, O), "smile", kid=True) + ln("M12 -16V40", 1.5) + yoyo_(12, 50, 1.4)
@sc("dice")
def _(): return put("table", 0, GROUND - 40, .8) + dice_(-20, -6, 1.5, 6) + dice_(30, 0, 1.5, 3) + ln("M-60 -40q10 -10 20 0M60 -40q-10 -10 -20 0", 2) + fig(-110, GROUND, .8, "give", pick(P, Y), "open", pick(O, B))
@sc("pedal")
def _(): return S(f"M-174 70L174 -40V70Z", "#9EC79F") + f'<g transform="rotate(-17)">' + bike(0, 30, 1.2) + fig(4, 4, .8, "hold", pick(Y, RED), "smile", pick(O, B)) + "</g>" + sweat(-20, -60)
@sc("steer")
def _(): return S(rd(-174, 30, 348, 40, 0), "#5E9ED6") + S("M-100 30Q0 60 100 30L90 10H-90Z", C) + fig(10, 10, .8, "hold", pick(BLUE, G), "smile") + f'<circle cx="42" cy="-30" r="16" fill="none" stroke="#8B5A3C" stroke-width="5"/>' + ln("M42 -46V-14M26 -30H58", 3, "#8B5A3C")
@sc("honk")
def _(): return S(rd(-30, -30, 130, 60, 12), Y) + S(rd(0, -50, 70, 26, 6), "#FFF3B0") + S(cd(0, 32, 14), B) + S(cd(70, 32, 14), B) + S(rd(26, -66, 20, 10, 2), "#F3C64A") + ln("M-40 -20l-14 -8M-40 0h-18M-40 18l-14 8", 3, RED) + txt(-80, -40, "!", 24, RED) + fig(-120, GROUND, .7, "stand", pick(G, BLUE), "open")
@sc("brake")
def _(): return put("car", 20, 10, .65) + ln("M-110 50H-50M-110 60H-40", 3, B) + "".join(f'<circle cx="{x}" cy="56" r="{r}" fill="#C9CED8" opacity=".8"/>' for x, r in [(-40, 8), (-56, 6), (-24, 6)]) + fig(110, GROUND, .6, "stand", pick(Y, O), "open", kid=True) + txt(110, -40, "!", 24, RED)
@sc("scramble")
def _(): return S(ed(0, 40, 60, 12), "#3A4256") + ln("M60 40H120", 6, "#3A4256") + "".join(S(blob(x, y, 10, random.Random(x + 50), .25), "#F7D046") for x, y in [(-20, 30), (6, 26), (26, 32), (-4, 36)]) + "".join(egg(x, -40, .9) for x in (-60,)) + S("M-50 -60l20 0l-4 10Z", "#F4EBDD") + spoon_(0, -10, 1, 20)
@sc("wag")
def _(): return S(ed(10, 40, 40, 22), "#C68B59") + "".join(S(rd(x, 50, 10, 20, 3), "#C68B59") for x in (-22, -6, 24, 38)) + put("dog", -36, -6, .45) + ln("M50 30q20 -10 24 -30", 5, "#C68B59") + ln("M54 36q26 0 30 -18", 5, "#C68B59") + ln("M84 -10l8 -6M92 10l10 0M88 26l10 6", 2)
@sc("purr")
def _(): return sofa(0, GROUND, 1.4) + fig(-10, GROUND - 2, 1, "sit", pick(P, G), "smile", pick(O, B)) + kitten_(14, 50, 1.1, "#9AA1B0") + ln("M60 -10q6 6 0 12q6 6 0 12M70 -14q8 8 0 16q8 8 0 16", 2.5)
@sc("hiss")
def _(): return snake_(-30, GROUND, 1.6) + ln("M30 -10l20 -10M34 2h24M30 14l20 10", 3, RED) + fig(110, GROUND, .8, "stand", pick(BLUE, O), "open", flip=True) + sweat(90, -70)
@sc("howl")
def _(): return f'<rect x="-174" y="-131" width="348" height="201" fill="#2E3650"/>' + S(cd(90, -70, 26), "#FFF3B0") + S("M-174 70V40Q-60 10 0 30Q80 20 174 50V70Z", "#5E6B8A") + wolf_(-40, 34, 1.3) + ln("M10 -40q10 -10 20 0M18 -56q14 -14 28 0", 2.5, C)
@sc("peck")
def _(): return chicken_(-40, GROUND, 1.4) + chicken_(50, GROUND, 1.2) + "".join(S(cd(x, 64, 3), Y) for x in (-10, -4, 2, 80, 86, 92, 20, 26))
@sc("wobble")
def _(): return f'<g transform="rotate(-6 0 60)">' + put("table", 0, GROUND - 46, .8) + cup(0, -10, .6) + "</g>" + ln("M-80 -40q-6 6 0 12M80 -40q6 6 0 12M-90 -10q-6 6 0 12M90 -10q6 6 0 12", 2.5) + S(rd(-60, 60, 14, 10, 1), "#C68B59")
@sc("sway")
def _(): return "".join(f'<g transform="rotate({r} {x} 70)">' + tree(x, GROUND - 60, 1) + "</g>" for x, r in [(-80, 12), (40, 14)]) + "".join(ln(f"M{x} {y}q20 -8 40 0", 3, "#9AA1B0") for x, y in [(-160, -40), (-40, -70), (80, -30)])
@sc("snuggle")
def _(): return fig(-20, GROUND, 1.1, "hold", pick(O, P), "smile", pick(O, B)) + S(ed(30, -6, 26, 14), "#F3C64A") + put("dog", 46, -30, .32) + heart(-60, -80, .5) + heart(70, -80, .4)
@sc("sunbathe")
def _(): return S("M-174 20H174V70H-174Z", "#F4DCA8") + S(rd(-80, 34, 160, 10, 2), "#5BC0EB") + S(rd(-60, 20, 50, 14, 7), "#FFE3C8") + S(cd(-76, 26, 12), "#FFE3C8") + S(rd(-30, 22, 60, 10, 5), RED) + sun_(100, -80, 24) + palm(130, 50, .6) + umbrella(-120, 20, .6, Y)
@sc("crouch")
def _(): return kitten_(40, 40, 1.6) + sofa(-10, GROUND, 1.4) + txt(-110, -70, "?", 24) + fig(-140, GROUND, .6, "stand", pick(BLUE, G), "open", kid=True)
@sc("dodge")
def _(): return f'<g transform="rotate(-20 0 70)">' + fig(0, GROUND, 1, "wave", pick(RED, O), "open") + "</g>" + ball(40, -30, 14, RED) + lines_fast(80, -30, 3, 30, 10)
@sc("aim")
def _(): return "".join(f'<circle cx="80" cy="-10" r="{r}" fill="{c}" stroke="{B}" stroke-width="3"/>' for r, c in [(50, C), (36, RED), (22, C), (10, RED)]) + fig(-90, GROUND, 1, "point", pick(G, BLUE), "flat") + S(f"M-40 -30L60 -12l-6 -6M60 -12l-6 6", "none") + arrow(-50, -30, 70, -12, "#8B5A3C", 3)
@sc("score")
def _(): return ln("M40 70V-40H150V70", 5, C) + "".join(ln(f"M{x} -40V70", 1, "#C9CED8") for x in range(52, 150, 12)) + "".join(ln(f"M40 {y}H150", 1, "#C9CED8") for y in range(-28, 70, 12)) + ball(100, 20, 12, C) + fig(-60, GROUND, 1, "kick", pick(P, RED), "open", pick(O, B)) + lines_fast(10, 20, 3, 30, 10)
@sc("tumble")
def _(): return f'<g transform="rotate(-70 -40 40)">' + S("M-70 20H-10L-16 70H-64Z", "#C68B59") + "</g>" + "".join(put("apple", x, y, .22) for x, y in [(10, 50), (40, 56), (70, 60), (100, 56)]) + "".join(ln(f"M{x} 40q6 -10 12 0", 2) for x in (30, 60))
@sc("drill")
def _(): return S(rd(40, -131, 134, 201, 0), "#E8D7B5") + fig(-40, GROUND, 1, "hold", pick(BLUE, O), "smile") + S(rd(-14, -26, 30, 16, 4), Y) + S(rd(-6, -12, 12, 18, 3), Y) + ln("M16 -18H40", 3, "#9AA1B0") + "".join(dot(x, y, 2, "#B5794A") for x, y in [(46, -10), (50, -26), (44, -24)])
@sc("staple")
def _(): return "".join(S(rd(-60 + i * 4, -40 + i * 4, 100, 120, 2), C) for i in range(3)) + S(f"M30 -50H110V-30H30Z", RED) + S(f"M30 -30H110V-22H30Z", "#5A6178") + ln("M40 -40h10", 3, "#9AA1B0")
@sc("browse")
def _(): return books_shelf(20, GROUND, 1.2) + fig(-90, GROUND, 1, "point", pick(P, Y), "smile", pick(O, B)) + bubble(-60, -100, "...", 16)
@sc("text")
def _(): return fig(-40, GROUND, 1.1, "hold", pick(G, BLUE), "smile") + S(rd(-4, -60, 22, 36, 4), "#3A4256") + S(rd(-1, -56, 16, 26, 2), "#9CC8F0") + bubble(80, -70, "...", 18, None, True) + envelope(80, 10, .5)
@sc("unplug")
def _(): return S(rd(80, -30, 34, 46, 4), C) + ln("M90 -14v8M104 -14v8", 3) + S(rd(26, -24, 30, 30, 4), "#3A4256") + ln("M26 -10H-40Q-80 -10 -80 30", 4, "#3A4256") + ln("M60 -18h10M60 -2h10", 2.5, RED) + S("M-110 40H-50L-60 60H-120Z", "#9AA1B0") + arrow(40, -50, 0, -50, RED, 3)
@sc("sharpen")
def _(): return S(rd(-10, -10, 50, 40, 6), BLUE) + S(cd(15, 10, 8), "#2F4A86") + pencil_(-50, 10, 1.1, 0) + "".join(S(f"M{x} 54q6 -8 12 0q-6 6 -12 0Z", "#F3C64A") for x in (0, 20, 36))
@sc("fizzy")
def _(): return glass_(-10, 60, 2.6, "#E5484D", True) + "".join(f'<circle cx="{x}" cy="{y}" r="2.5" fill="none" stroke="{B}" stroke-width="1.5"/>' for x, y in [(-20, -60), (0, -70), (14, -56)]) + fig(100, GROUND, .8, "stand", pick(Y, O), "smile", flip=True)
@sc("foamy")
def _(): return S(rd(-40, -30, 80, 90, 10), "#7BB6F0") + ln("M40 -10q30 0 30 24t-30 24", 7, "#7BB6F0") + S(ed(0, -32, 46, 16), C) + "".join(f'<circle cx="{x}" cy="{y}" r="6" fill="{C}" stroke="{B}" stroke-width="2"/>' for x, y in [(-26, -40), (20, -42), (-2, -46), (34, -36)])
@sc("crunchy")
def _(): return fig(-40, GROUND, 1.1, "hold", pick(O, G), "open", kid=True) + carrot(8, -40, 1.1, -60) + ln("M40 -70l10 -8M44 -54h14M40 -40l10 8", 3)
@sc("bushy")
def _(): return fox_(0, GROUND, 1.5) + "".join(sparkle(x, y, 7, Y) for x, y in [(-90, -40), (100, -60)])
@sc("steamy")
def _(): return bathtub_(0, GROUND, 1.4) + "".join(f'<path d="M{x} 20q-14 -20 0 -40t0 -40" fill="none" stroke="#C9CED8" stroke-width="10" stroke-linecap="round" opacity=".8"/>' for x in (-60, -20, 20, 60)) + S(cd(-30, -4, 12), "#FFE3C8")
@sc("leafy")
def _(): return "".join(tree(x, GROUND - 60, 1.1) for x in (-130, -60, 60, 130)) + S("M-30 70L-10 -10H10L30 70Z", "#C9CED8") + fig(-6, GROUND, .5, "walk", pick(O, P), "smile") + fig(14, GROUND, .5, "walk", pick(BLUE, G), "smile")
@sc("shady")
def _(): return sun_(110, -90, 22) + tree(-20, GROUND - 60, 1.6) + S(ed(-20, 66, 80, 8), "#7FA37F") + fig(-40, GROUND, .8, "sit", pick(Y, O), "smile") + fig(0, GROUND, .8, "sit", pick(BLUE, G), "smile", flip=True)
@sc("puffy")
def _(): return bigface(0, -10, 1.6, "sleepy") + S(ed(-18, -2, 10, 5), "#F4A6BD") + S(ed(18, -2, 10, 5), "#F4A6BD") + put("morning", 100, -70, .3)
@sc("oval")
def _(): return S(rd(-174, -131, 348, 201, 0), "#F0EBFF") + S(ed(0, -20, 44, 66), "#C68B59") + S(ed(0, -20, 36, 58), "#DDEFFF") + ln("M-16 -60l20 -20M-6 -40l20 -20", 3, C)
@sc("triangular")
def _(): return plate(0, 40, 1.8) + S("M-50 30L-10 -40L30 30Z", "#F4EBDD") + S("M-46 26L-10 -34L26 26", "none") + ln("M-44 20H24", 4, G) + ln("M-40 12H20", 4, Y) + S("M10 30L50 -40L60 30Z", "#F4EBDD")
@sc("spooky")
def _(): return f'<rect x="-174" y="-131" width="348" height="201" fill="#3A3460"/>' + crescent(110, -90, 1) + S("M-60 70V-30L-10 -70L40 -30V70Z", "#5A5470") + S(rd(-40, -20, 20, 20, 0), "#2E2A46") + S(rd(0, -20, 20, 20, 0), "#FFF3B0") + ln("M-40 -10l20 -6", 2, "#2E2A46") + ghost_(80, 20, 1.2) + bat_(-110, -60, .8)
@sc("grumpy")
def _(): return bed_(-40, GROUND, 1) + fig(60, GROUND, 1.1, "stand", pick(BLUE, G), "sad", flip=True) + ln("M46 -34l10 4M74 -34l-10 4", 3) + ln("M40 -70q4 -8 10 0q4 -8 10 0", 2, B) + put("morning", -110, -70, .3)
@sc("barefoot")
def _(): return S(rd(-174, 40, 348, 30, 0), "#9EC79F") + "".join(fig(x, GROUND, .6, "run", c, "open", kid=True).replace("#3A4256", "#FFE3C8") for x, c in [(-60, Y), (20, RED), (90, BLUE)]) + lines_fast(-140, 0, 3, 30, 12)
@sc("sleeveless")
def _(): return fig(0, GROUND, 1.2, "stand", pick(Y, P), "smile", pick(O, B)) + S("M-16 -12H16L28 60H-28Z", pick(Y, P)) + sun_(100, -80, 18)
@sc("homemade")
def _(): return put("table", 0, GROUND - 40, .8) + loaf(0, -14, 1.1) + fig(-100, GROUND, .9, "give", pick(P, O), "smile", pick(O, B)) + S("M-112 -10H-88L-84 30H-116Z", C) + heart(60, -70, .5)
@sc("noisily")
def _(): return put("table", 0, GROUND - 40, .8) + fig(-10, GROUND - 6, .9, "hold", pick(O, G), "open") + bowl(26, 22, .5, C) + ln("M50 -30l12 -10M54 -14h16M50 0l12 8", 3, RED) + fig(110, GROUND, .7, "stand", pick(P, Y), "sad", pick(O, B), flip=True)
@sc("lazily")
def _(): return S(f"M-140 60H140V70H-140Z", "#C68B59") + S(f"M-90 60Q-80 30 -40 36Q0 40 30 30L60 20L70 40L40 50Q20 60 -90 60Z", "#F0A35E") + S(cd(60, 30, 14), "#F0A35E") + S("M50 20l2 -12l8 8Z", "#F0A35E") + S("M64 18l6 -10l4 10Z", "#F0A35E") + ln("M54 30h4M64 30h4", 2) + ln("M-90 50l-30 -10", 5, "#F0A35E") + sun_(100, -80, 18) + zz(-30, -10, .8)
@sc("hungrily")
def _(): return put("table", 0, GROUND - 40, .8) + fig(-10, GROUND - 6, .9, "hold", pick(BLUE, Y), "open", kid=True) + plate(40, 24, .7) + "".join(S(cd(x, 18, 4), "#E8B86B") for x, in [(34,), (44,)]) + "".join(ln(f"M{x} -70l4 -10", 2.5) for x in (-40, -30, 20)) + sweat(-50, -50)
@sc("smoothly")
def _(): return S(rd(-174, 30, 348, 40, 0), "#DDEFFF") + ln("M-160 60Q-60 30 40 50T160 40", 2.5, "#9CC8F0") + f'<g transform="rotate(-10 0 50)">' + fig(0, 40, 1, "run", pick(RED, LAV), "smile", pick(O, B)) + "</g>" + ln("M-14 40h-18M14 40h18", 3, "#9AA1B0")
@sc("loosely")
def _(): return box(0, GROUND, 1.6, BLUE) + ln("M0 -40V70M-60 20H60", 6, RED) + S("M0 -42Q-40 -90 -36 -50Z", RED) + S("M0 -42Q40 -90 36 -50Z", RED) + ln("M0 -40l-20 40M0 -40l24 36", 5, RED)


# ---------- 追加の100語(15回目)の例文の絵 ----------
def piano_(x, y, s=1):
    o = S(rd(x - 50 * s, y - 60 * s, 100 * s, 40 * s, 4), "#2E3650") + S(rd(x - 46 * s, y - 30 * s, 92 * s, 12 * s, 1), C)
    o += "".join(ln(f"M{f(x-46*s+i*11.5*s)} {f(y-30*s)}v{f(12*s)}", 1.2) for i in range(1, 8)) + "".join(S(rd(x - 40 * s + i * 11.5 * s, y - 30 * s, 5 * s, 7 * s, 0), B, 1) for i in (0, 1, 3, 4, 5))
    return o + ln(f"M{f(x-44*s)} {f(y-20*s)}V{f(y)}M{f(x+44*s)} {f(y-20*s)}V{f(y)}", 5, "#2E3650")


def whistle_(x, y, s=1):
    return S(rd(x - 10 * s, y - 5 * s, 16 * s, 10 * s, 3), "#9AA1B0") + S(cd(x + 6 * s, y + 2 * s, 7 * s), "#9AA1B0")


def bouquet_(x, y, s=1):
    o = S(f"M{f(x-10*s)} {f(y+30*s)}L{f(x-20*s)} {f(y-6*s)}H{f(x+20*s)}L{f(x+10*s)} {f(y+30*s)}Z", "#F4A6BD")
    return o + "".join(S(cd(x + a * s, y + b * s, 8 * s), c) + S(cd(x + a * s, y + b * s, 3 * s), Y) for a, b, c in [(-14, -14, RED), (0, -22, LAV), (14, -14, C), (-6, -4, O), (8, -4, P)])


def showerhead_(x, y, s=1):
    return ln(f"M{f(x+40*s)} {f(y+40*s)}V{f(y)}H{f(x+10*s)}", 5, "#9AA1B0") + S(f"M{f(x-10*s)} {f(y)}H{f(x+16*s)}L{f(x+12*s)} {f(y+10*s)}H{f(x-6*s)}Z", "#9AA1B0") + "".join(ln(f"M{f(x+dx*s)} {f(y+14*s)}l{f(dx*.3*s)} {f(60*s)}", 2, "#5E9ED6") for dx in (-4, 2, 8))


def stool_(x, y, s=1, col=None):
    return S(ed(x, y - 50 * s, 22 * s, 6 * s), col or RED) + ln(f"M{f(x-16*s)} {f(y-46*s)}L{f(x-20*s)} {f(y)}M{f(x+16*s)} {f(y-46*s)}L{f(x+20*s)} {f(y)}M{f(x)} {f(y-44*s)}V{f(y)}", 4, "#8B5A3C")


def teapot_(x, y, s=1):
    c = "#5EA4C9"
    return S(ed(x, y - 18 * s, 26 * s, 20 * s), c) + ln(f"M{f(x+24*s)} {f(y-20*s)}l{f(16*s)} {f(-14*s)}", 6 * s, c) + ln(f"M{f(x-24*s)} {f(y-28*s)}q{f(-16*s)} {f(4*s)} {f(-4*s)} {f(20*s)}", 4, c) + S(ed(x, y - 38 * s, 12 * s, 4 * s), c) + S(cd(x, y - 44 * s, 4 * s), c)


def pod_(x, y, s=1, n=5):
    return S(f"M{f(x-50*s)} {f(y)}Q{f(x)} {f(y-30*s)} {f(x+50*s)} {f(y)}Q{f(x)} {f(y+26*s)} {f(x-50*s)} {f(y)}Z", "#6FBF73") + "".join(S(cd(x + (-32 + i * 16) * s, y - 2 * s, 7 * s), "#9BD27F") for i in range(n))


def eggplant_(x, y, s=1, rot=0):
    return f'<g transform="rotate({rot} {f(x)} {f(y)})">' + S(f"M{f(x-30*s)} {f(y)}Q{f(x-36*s)} {f(y-24*s)} {f(x-6*s)} {f(y-18*s)}Q{f(x+20*s)} {f(y-14*s)} {f(x+30*s)} {f(y-6*s)}Q{f(x+34*s)} {f(y+14*s)} {f(x)} {f(y+16*s)}Q{f(x-26*s)} {f(y+18*s)} {f(x-30*s)} {f(y)}Z", "#6B3FA0") + S(f"M{f(x+24*s)} {f(y-12*s)}l{f(14*s)} {f(-4*s)}l{f(-2*s)} {f(14*s)}Z", G) + "</g>"


def radish_(x, y, s=1):
    return S(f"M{f(x-14*s)} {f(y)}Q{f(x-16*s)} {f(y+50*s)} {f(x)} {f(y+70*s)}Q{f(x+16*s)} {f(y+50*s)} {f(x+14*s)} {f(y)}Z", "#F4F4F4") + "".join(S(f"M{f(x)} {f(y)}Q{f(x+a*s)} {f(y-30*s)} {f(x+a*1.4*s)} {f(y-40*s)}Q{f(x+a*.4*s)} {f(y-24*s)} {f(x)} {f(y)}Z", G) for a in (-16, 0, 16))


def chestnut_(x, y, s=1):
    return S(f"M{f(x-10*s)} {f(y)}Q{f(x-10*s)} {f(y-14*s)} {f(x)} {f(y-18*s)}Q{f(x+10*s)} {f(y-14*s)} {f(x+10*s)} {f(y)}Q{f(x)} {f(y+4*s)} {f(x-10*s)} {f(y)}Z", "#7A4A2E") + S(ed(x, y - 1 * s, 9 * s, 3 * s), "#D9B38C", 1.5)


def cupcake_(x, y, s=1):
    return S(f"M{f(x-18*s)} {f(y-24*s)}H{f(x+18*s)}L{f(x+12*s)} {f(y)}H{f(x-12*s)}Z", "#5EA4C9") + S(blob(x, y - 32 * s, 20 * s, random.Random(int(x) + 7), .1), "#F8D7E3") + S(cd(x, y - 52 * s, 6 * s), RED)


def pudding_(x, y, s=1):
    return S(f"M{f(x-28*s)} {f(y)}L{f(x-20*s)} {f(y-40*s)}H{f(x+20*s)}L{f(x+28*s)} {f(y)}Z", "#F7D046") + S(f"M{f(x-20*s)} {f(y-40*s)}H{f(x+20*s)}L{f(x+18*s)} {f(y-32*s)}Q{f(x)} {f(y-26*s)} {f(x-18*s)} {f(y-32*s)}Z", "#8B4A2B")


def ketchup_(x, y, s=1, rot=0):
    return f'<g transform="rotate({rot} {f(x)} {f(y)})">' + S(rd(x - 12 * s, y - 40 * s, 24 * s, 40 * s, 8 * s), RED) + S(f"M{f(x-5*s)} {f(y-40*s)}L{f(x-2*s)} {f(y-52*s)}H{f(x+2*s)}L{f(x+5*s)} {f(y-40*s)}Z", C) + "</g>"


def cotton_(x, y, s=1):
    return ln(f"M{f(x)} {f(y)}V{f(y+50*s)}", 3, "#F4F4F4") + S(blob(x, y - 16 * s, 24 * s, random.Random(int(x) + 11), .15), "#F8BBD0")


def rooster_(x, y, s=1):
    return chicken_(x, y, s) + "".join(S(f"M{f(x+(-36+i*8)*s)} {f(y-30*s)}q{f(-14*s)} {f(-16*s)} {f(-4*s)} {f(-30*s)}q{f(4*s)} {f(14*s)} {f(8*s)} {f(28*s)}Z", c) for i, c in enumerate([G, "#2E5FB8", RED]))


def moth_(x, y, s=1):
    return S(f"M{f(x)} {f(y)}L{f(x-26*s)} {f(y-14*s)}Q{f(x-30*s)} {f(y+10*s)} {f(x)} {f(y)}Z", "#C9B48A") + S(f"M{f(x)} {f(y)}L{f(x+26*s)} {f(y-14*s)}Q{f(x+30*s)} {f(y+10*s)} {f(x)} {f(y)}Z", "#C9B48A") + S(ed(x, y, 3 * s, 10 * s), "#8B6A3F") + ln(f"M{f(x-2*s)} {f(y-10*s)}l-4 -8M{f(x+2*s)} {f(y-10*s)}l4 -8", 1.5)


def dragonfly_(x, y, s=1, rot=0):
    o = "".join(f'<ellipse cx="{f(x+a*s)}" cy="{f(y+b*s)}" rx="{f(18*s)}" ry="{f(5*s)}" fill="#DDEFFF" stroke="{B}" stroke-width="2" transform="rotate({r} {f(x+a*s)} {f(y+b*s)})"/>' for a, b, r in [(-14, -6, 20), (14, -6, -20), (-14, 4, -10), (14, 4, 10)])
    o += S(rd(x - 3 * s, y - 14 * s, 6 * s, 44 * s, 3 * s), "#3D9AE0") + S(cd(x, y - 16 * s, 6 * s), "#3D9AE0")
    return f'<g transform="rotate({rot} {f(x)} {f(y)})">{o}</g>'


def grasshopper_(x, y, s=1):
    c = "#7BC67E"
    return S(ed(x, y - 10 * s, 24 * s, 7 * s), c) + S(cd(x + 24 * s, y - 14 * s, 7 * s), c) + dot(x + 26 * s, y - 16 * s, 1.5 * s) + ln(f"M{f(x-6*s)} {f(y-12*s)}L{f(x-22*s)} {f(y-28*s)}L{f(x-30*s)} {f(y)}", 3, "#4E9A5A") + ln(f"M{f(x+28*s)} {f(y-20*s)}q10 -14 20 -12", 1.5)


def seahorse_(x, y, s=1):
    c = "#F3A43A"
    return ln(f"M{f(x)} {f(y-40*s)}Q{f(x+16*s)} {f(y-20*s)} {f(x+4*s)} {f(y)}Q{f(x-6*s)} {f(y+16*s)} {f(x+6*s)} {f(y+24*s)}q8 4 2 10", 10 * s, c) + S(cd(x, y - 44 * s, 9 * s), c) + S(f"M{f(x+6*s)} {f(y-46*s)}l{f(14*s)} {f(2*s)}l{f(-14*s)} {f(4*s)}Z", c) + dot(x + 2 * s, y - 46 * s, 1.6 * s)


def starfish_(x, y, s=1):
    return star(x, y, 22 * s, "#F08A3C", 3) + "".join(dot(x + math.cos(a) * 9 * s, y + math.sin(a) * 9 * s, 1.5 * s, "#C45E1E") for a in [i * 1.2566 - 1.57 for i in range(5)])


def pelican_(x, y, s=1):
    return S(ed(x, y - 30 * s, 26 * s, 18 * s), C) + ln(f"M{f(x+16*s)} {f(y-42*s)}Q{f(x+24*s)} {f(y-70*s)} {f(x+14*s)} {f(y-80*s)}", 8 * s, C) + S(cd(x + 14 * s, y - 84 * s, 9 * s), C) + S(f"M{f(x+20*s)} {f(y-86*s)}L{f(x+60*s)} {f(y-78*s)}Q{f(x+40*s)} {f(y-56*s)} {f(x+20*s)} {f(y-78*s)}Z", Y) + dot(x + 14 * s, y - 86 * s, 1.6 * s) + ln(f"M{f(x-6*s)} {f(y-12*s)}V{f(y)}M{f(x+6*s)} {f(y-12*s)}V{f(y)}", 3, Y)


def llama_(x, y, s=1):
    c = "#F4EBDD"
    o = S(rd(x - 30 * s, y - 50 * s, 56 * s, 26 * s, 12), c) + "".join(S(rd(x + dx * s, y - 28 * s, 8 * s, 28 * s, 2), c) for dx in (-26, -12, 6, 16))
    o += S(rd(x + 14 * s, y - 92 * s, 14 * s, 48 * s, 6), c) + S(ed(x + 26 * s, y - 92 * s, 14 * s, 9 * s), c) + S(ed(x + 16 * s, y - 104 * s, 3 * s, 8 * s), c) + S(ed(x + 24 * s, y - 104 * s, 3 * s, 8 * s), c) + dot(x + 26 * s, y - 94 * s, 1.8 * s)
    return o


def windmill_(x, y, s=1, rot=15):
    o = S(f"M{f(x-20*s)} {f(y)}L{f(x-12*s)} {f(y-80*s)}H{f(x+12*s)}L{f(x+20*s)} {f(y)}Z", "#E8D7B5") + S(rd(x - 6 * s, y - 20 * s, 12 * s, 20 * s, 2), "#8B5A3C")
    o += f'<g transform="rotate({rot} {f(x)} {f(y-84*s)})">' + "".join(f'<g transform="rotate({a} {f(x)} {f(y-84*s)})">' + S(rd(x - 6 * s, y - 150 * s, 12 * s, 64 * s, 2), C) + "</g>" for a in (0, 90, 180, 270)) + "</g>"
    return o + S(cd(x, y - 84 * s, 5 * s), RED)


def igloo_(x, y, s=1):
    o = S(f"M{f(x-50*s)} {f(y)}A{f(50*s)} {f(50*s)} 0 0 1 {f(x+50*s)} {f(y)}Z", "#EAF6FF") + S(f"M{f(x+20*s)} {f(y)}V{f(y-14*s)}A{f(14*s)} {f(14*s)} 0 0 1 {f(x+48*s)} {f(y-14*s)}V{f(y)}Z", "#2E3650")
    return o + ln(f"M{f(x-48*s)} {f(y-16*s)}H{f(x+16*s)}M{f(x-40*s)} {f(y-32*s)}H{f(x+40*s)}M{f(x-24*s)} {f(y-44*s)}H{f(x+24*s)}M{f(x-20*s)} {f(y)}V{f(y-16*s)}M{f(x)} {f(y-16*s)}V{f(y-32*s)}M{f(x-20*s)} {f(y-32*s)}V{f(y-44*s)}", 2, "#9CC8F0")


def campfire_(x, y, s=1):
    return ln(f"M{f(x-24*s)} {f(y)}L{f(x+24*s)} {f(y-12*s)}M{f(x+24*s)} {f(y)}L{f(x-24*s)} {f(y-12*s)}", 7 * s, "#8B5A3C") + S(f"M{f(x-16*s)} {f(y-8*s)}Q{f(x-20*s)} {f(y-40*s)} {f(x)} {f(y-60*s)}Q{f(x+2*s)} {f(y-36*s)} {f(x+10*s)} {f(y-40*s)}Q{f(x+22*s)} {f(y-24*s)} {f(x+16*s)} {f(y-8*s)}Z", O) + S(f"M{f(x-6*s)} {f(y-8*s)}Q{f(x-8*s)} {f(y-24*s)} {f(x)} {f(y-34*s)}Q{f(x+10*s)} {f(y-20*s)} {f(x+6*s)} {f(y-8*s)}Z", Y)


def snowman_(x, y, s=1):
    return S(cd(x, y - 24 * s, 26 * s), C) + S(cd(x, y - 64 * s, 18 * s), C) + dot(x - 6 * s, y - 68 * s, 2.2 * s) + dot(x + 6 * s, y - 68 * s, 2.2 * s) + S(f"M{f(x)} {f(y-63*s)}l{f(12*s)} {f(3*s)}l{f(-12*s)} {f(3*s)}Z", O) + dot(x, y - 30 * s, 2.2 * s) + dot(x, y - 18 * s, 2.2 * s) + ln(f"M{f(x-24*s)} {f(y-40*s)}l{f(-20*s)} {f(-14*s)}M{f(x+24*s)} {f(y-40*s)}l{f(20*s)} {f(-14*s)}", 3, "#8B5A3C")


def sandcastle_(x, y, s=1):
    c = "#E8C07D"
    o = S(rd(x - 40 * s, y - 34 * s, 80 * s, 34 * s, 2), c) + S(rd(x - 50 * s, y - 56 * s, 24 * s, 56 * s, 2), c) + S(rd(x + 26 * s, y - 56 * s, 24 * s, 56 * s, 2), c) + S(rd(x - 14 * s, y - 64 * s, 28 * s, 30 * s, 2), c)
    o += "".join(S(rd(x + a * s, y - (b + 8) * s, 6 * s, 8 * s, 0), c, 2) for a, b in [(-50, 56), (-38, 56), (26, 56), (38, 56), (-14, 64), (-2, 64), (8, 64)])
    return o + S(rd(x - 6 * s, y - 16 * s, 12 * s, 16 * s, 6 * s), "#B5894A") + ln(f"M{f(x)} {f(y-64*s)}V{f(y-84*s)}", 2) + S(f"M{f(x)} {f(y-84*s)}l12 4l-12 4Z", RED)


def binoculars_(x, y, s=1):
    return S(rd(x - 20 * s, y - 8 * s, 16 * s, 22 * s, 5), "#3A4256") + S(rd(x + 4 * s, y - 8 * s, 16 * s, 22 * s, 5), "#3A4256") + S(rd(x - 6 * s, y - 2 * s, 12 * s, 8 * s, 2), "#3A4256")


def parachute_(x, y, s=1, col=None):
    o = S(f"M{f(x-50*s)} {f(y)}Q{f(x-50*s)} {f(y-50*s)} {f(x)} {f(y-50*s)}Q{f(x+50*s)} {f(y-50*s)} {f(x+50*s)} {f(y)}Q{f(x+25*s)} {f(y-10*s)} {f(x)} {f(y)}Q{f(x-25*s)} {f(y-10*s)} {f(x-50*s)} {f(y)}Z", col or RED)
    return o + ln(f"M{f(x-50*s)} {f(y)}L{f(x)} {f(y+50*s)}L{f(x+50*s)} {f(y)}M{f(x)} {f(y)}V{f(y+50*s)}", 1.5)


def anchor_(x, y, s=1):
    return ln(f"M{f(x)} {f(y-30*s)}V{f(y+26*s)}M{f(x-12*s)} {f(y-18*s)}H{f(x+12*s)}M{f(x-24*s)} {f(y+8*s)}Q{f(x-20*s)} {f(y+30*s)} {f(x)} {f(y+30*s)}Q{f(x+20*s)} {f(y+30*s)} {f(x+24*s)} {f(y+8*s)}", 6 * s, "#5A6178") + f'<circle cx="{f(x)}" cy="{f(y-36*s)}" r="{f(6*s)}" fill="none" stroke="#5A6178" stroke-width="{f(5*s)}"/>'


def lantern_(x, y, s=1):
    return f'<circle cx="{f(x)}" cy="{f(y)}" r="{f(36*s)}" fill="#FFF3B0" opacity=".55"/>' + ln(f"M{f(x)} {f(y-24*s)}V{f(y-34*s)}", 2) + S(rd(x - 12 * s, y - 24 * s, 24 * s, 6 * s, 2), "#3A4256") + S(rd(x - 10 * s, y - 18 * s, 20 * s, 30 * s, 4), Y) + S(rd(x - 12 * s, y + 12 * s, 24 * s, 6 * s, 2), "#3A4256")


def hourglass_(x, y, s=1):
    o = S(rd(x - 26 * s, y - 50 * s, 52 * s, 6 * s, 2), "#8B5A3C") + S(rd(x - 26 * s, y + 44 * s, 52 * s, 6 * s, 2), "#8B5A3C")
    o += S(f"M{f(x-20*s)} {f(y-44*s)}H{f(x+20*s)}Q{f(x+20*s)} {f(y-10*s)} {f(x+3*s)} {f(y)}Q{f(x+20*s)} {f(y+10*s)} {f(x+20*s)} {f(y+44*s)}H{f(x-20*s)}Q{f(x-20*s)} {f(y+10*s)} {f(x-3*s)} {f(y)}Q{f(x-20*s)} {f(y-10*s)} {f(x-20*s)} {f(y-44*s)}Z", "#EAF6FF")
    return o + S(f"M{f(x-12*s)} {f(y-24*s)}H{f(x+12*s)}Q{f(x+8*s)} {f(y-8*s)} {f(x)} {f(y-2*s)}Q{f(x-8*s)} {f(y-8*s)} {f(x-12*s)} {f(y-24*s)}Z", Y, 0) + ln(f"M{f(x)} {f(y)}V{f(y+30*s)}", 1.5, "#D9A520") + S(f"M{f(x-18*s)} {f(y+44*s)}Q{f(x)} {f(y+20*s)} {f(x+18*s)} {f(y+44*s)}Z", Y, 0)


def piggy_(x, y, s=1):
    p = "#F4A6BD"
    return S(ed(x, y - 26 * s, 36 * s, 26 * s), p) + "".join(S(rd(x + dx * s, y - 8 * s, 9 * s, 10 * s, 2), p) for dx in (-26, -8, 4, 18)) + S(ed(x + 36 * s, y - 28 * s, 8 * s, 10 * s), p) + dot(x + 34 * s, y - 30 * s, 1.5 * s) + dot(x + 38 * s, y - 26 * s, 1.5 * s) + S(f"M{f(x+14*s)} {f(y-50*s)}l4 -12l8 10Z", p) + S(rd(x - 8 * s, y - 52 * s, 16 * s, 4 * s, 2), B) + dot(x + 22 * s, y - 36 * s, 2 * s)


def globe_(x, y, s=1, rot=0):
    o = ln(f"M{f(x)} {f(y)}V{f(y-20*s)}", 5, "#8B5A3C") + S(ed(x, y, 24 * s, 6 * s), "#8B5A3C") + f'<circle cx="{f(x)}" cy="{f(y-60*s)}" r="{f(46*s)}" fill="none" stroke="#9AA1B0" stroke-width="4"/>'
    o += S(cd(x, y - 60 * s, 40 * s), "#5E9ED6") + S(blob(x - 12 * s + rot, y - 70 * s, 16 * s, random.Random(3), .3), G) + S(blob(x + 16 * s + rot * .5, y - 44 * s, 12 * s, random.Random(4), .3), G)
    return o


def wheelbarrow_(x, y, s=1):
    return S(f"M{f(x-40*s)} {f(y-44*s)}H{f(x+30*s)}L{f(x+16*s)} {f(y-14*s)}H{f(x-30*s)}Z", G) + S(blob(x - 4 * s, y - 46 * s, 26 * s, random.Random(9), .2), "#8B5A3C") + S(f"M{f(x-40*s)} {f(y-44*s)}H{f(x+30*s)}L{f(x+16*s)} {f(y-14*s)}H{f(x-30*s)}Z", G) + S(cd(x + 22 * s, y - 10 * s, 10 * s), "#3A4256") + ln(f"M{f(x-30*s)} {f(y-30*s)}L{f(x-60*s)} {f(y-40*s)}M{f(x-20*s)} {f(y-14*s)}L{f(x-24*s)} {f(y)}", 4, "#8B5A3C")


def tire_(x, y, s=1):
    return f'<circle cx="{f(x)}" cy="{f(y)}" r="{f(26*s)}" fill="none" stroke="{B}" stroke-width="{f(9*s)}"/>' + f'<circle cx="{f(x)}" cy="{f(y)}" r="{f(4*s)}" fill="#9AA1B0" stroke="{B}" stroke-width="2"/>'


def peach_fuzz(x, y, s=1):
    return peach_(x, y, s) + "".join(ln(f"M{f(x+a*s)} {f(y+b*s)}l2 -2", 1, "#E8866B") for a, b in [(-8, -4), (0, 6), (8, -2), (-4, 10), (6, 12)])


@sc("pianist")
def _(): return piano_(30, GROUND, 1.3) + stool_(-50, GROUND, .8) + fig(-50, GROUND - 2, 1, "sit", "#2E3650", "sleepy") + "".join(txt(x, y, "♪", 22, BLUE) for x, y in [(60, -70), (100, -90)])
@sc("referee")
def _(): return S(rd(-174, 40, 348, 30, 0), "#7BC67E") + ln("M-174 56H174", 2, C) + fig(0, GROUND, 1.1, "hold", "#2E3650", "open") + "".join(S(rd(-14 + i * 10, -6, 5, 50, 0), C, 0) for i in range(3)) + whistle_(-4, -14, 1) + ln("M20 -30l14 -8M22 -16h16M20 -2l14 8", 3, "#5E9ED6") + ball(100, 50, 12, C)
@sc("lifeguard")
def _(): return S("M-174 20H174V70H-174Z", "#5E9ED6") + S("M-174 50H174V70H-174Z", "#F4DCA8") + ln("M80 50L90 -40M120 50L110 -40M84 10H116M86 -20H114", 5, C) + S(rd(80, -48, 40, 10, 2), RED) + fig(100, -48, .6, "point", RED, "smile", flip=True) + "".join(PP(x, 30, .2, "smile", c) for x, c in [(-110, Y), (-60, P), (-10, G)])
@sc("mail carrier")
def _(): return mailbox_(-80, GROUND, 1.1) + fig(20, GROUND, 1, "give", "#3D6AE0", "smile") + hat(20, -18, .5, "#3D6AE0") + envelope(60, -10, .5) + S(f"M0 10H-30V50H0Z", "#8B5A3C")
@sc("florist")
def _(): return S(rd(-174, 20, 120, 50, 0), "#C68B59") + "".join(S(cd(x, 12, 9), c) for x, c in [(-150, RED), (-130, Y), (-110, LAV), (-90, P), (-70, O)]) + fig(-20, GROUND, 1, "give", pick(G, P), "smile", pick(O, B)) + bouquet_(28, -20, 1) + fig(110, GROUND, .9, "stand", pick(BLUE, O), "smile", flip=True)
@sc("vet")
def _(): return S(rd(-60, 20, 140, 10, 2), C) + ln("M-50 30V70M70 30V70", 4, "#9AA1B0") + put("dog", 10, -6, .4) + S(ed(14, 12, 34, 10), "#F3C64A") + fig(110, GROUND, 1, "hold", C, "smile", flip=True) + ln("M90 -30q-20 20 -40 10", 2.5, "#5A6178") + S(cd(50, -20, 5), "#9AA1B0") + fig(-120, GROUND, .8, "stand", pick(O, P), "sad")
@sc("shepherd")
def _(): return S(f"M-174 {GROUND}V20Q0 0 174 20V{GROUND}Z", "#9EC79F") + fig(-100, GROUND, 1, "hold", "#8B5A3C", "smile") + ln("M-70 -30V70M-70 -30q0 -16 -12 -12", 4, "#8B5A3C") + "".join(sheep_(x, GROUND, .7) for x in (0, 60, 120))
@sc("belly")
def _(): return "".join(ln(f"M{a} {b}l{c} -22", 7, "#F3C64A") for a, b, c in [(-14, 30, -4), (4, 26, -2), (24, 26, 4), (40, 32, 8)]) + S(ed(14, 46, 46, 20), "#F3C64A") + S(ed(14, 42, 28, 10), "#FFF3D6") + ln("M58 50q16 4 20 -6", 5, "#F3C64A") + put("dog", -46, 34, .4) + heart(70, -40, .5) + fig(120, GROUND, .8, "stand", pick(O, G), "smile", flip=True)
@sc("waist")
def _(): return fig(0, GROUND, 1.3, "stand", pick(P, LAV), "smile", pick(O, B)) + S(rd(-19, 18, 38, 8, 2), "#8B5A3C") + S(rd(-5, 16, 10, 12, 2), Y) + arrow(80, 22, 30, 22, RED, 3)
@sc("shower")
def _(): return S(rd(-90, -131, 180, 201, 0), "#DDEFFF") + "".join(ln(f"M{x} -131V70", 1, "#C9D6E6") for x in range(-80, 90, 20)) + showerhead_(10, -100, 1.3) + fig(10, GROUND, 1, "up", "#FFE3C8", "sleepy") + bubbles_([(-10, -30, 6), (28, -40, 5)])
@sc("doorknob")
def _(): return S(rd(-60, -110, 120, 180, 4), "#B5794A") + S(rd(-48, -96, 96, 70, 4), "#C68B59") + S(rd(-48, -10, 96, 70, 4), "#C68B59") + S(cd(40, -10, 10), Y) + fig(110, GROUND, .9, "point", pick(O, G), "smile", flip=True) + ln("M26 -24q-10 14 0 28", 2, RED) + S("M24 6l4 -6l4 6Z", RED)
@sc("light switch")
def _(): return S(rd(-60, -110, 70, 180, 2), "#B5794A") + S(rd(30, -30, 26, 40, 4), C) + S(rd(38, -22, 10, 14, 2), "#9AA1B0") + fig(110, GROUND, .9, "point", pick(G, BLUE), "smile", flip=True) + lamp_(-120, -60, .6)
@sc("rug")
def _(): return S(ed(0, 50, 120, 22), RED) + S(ed(0, 50, 100, 16), "#F3C64A") + S(ed(0, 50, 70, 10), RED) + S(f"M-20 46Q-30 30 0 30Q40 30 40 40L60 36L66 46L40 50Q0 56 -20 46Z", "#F0A35E") + S(cd(58, 32, 12), "#F0A35E") + S("M50 22l2 -10l7 7Z", "#F0A35E") + S("M62 21l5 -9l3 9Z", "#F0A35E") + ln("M52 32h4M61 32h4", 2)
@sc("stool")
def _(): return stool_(0, GROUND, 1.4) + fig(0, GROUND - 46, .9, "sit", pick(O, BLUE), "smile")
@sc("cupboard")
def _(): return S(rd(-80, -110, 160, 120, 4), "#C68B59") + S(rd(-72, -102, 72, 104, 2), "#DDEFFF") + S(rd(0, -102, 72, 104, 2), "#E0B888") + ln("M-72 -56H0", 3, "#8B5A3C") + "".join(cup(x, y, .35, c) for x, y, c in [(-56, -64, RED), (-30, -64, BLUE), (-50, -14, Y), (-22, -14, G)]) + S(cd(10, -50, 3), Y) + fig(110, GROUND, .8, "point", pick(P, O), "smile", flip=True)
@sc("bunk bed")
def _(): return ln("M-90 70V-110M90 70V-110", 6, "#8B5A3C") + S(rd(-90, -40, 180, 14, 2), "#8B5A3C") + S(rd(-90, 40, 180, 14, 2), "#8B5A3C") + S(rd(-84, -54, 168, 14, 4), BLUE) + S(rd(-84, 26, 168, 14, 4), RED) + PP(-60, -70, .4, "sleepy", Y) + ln("M60 -40V40M76 -40V40M60 -20H76M60 0H76M60 20H76", 3, "#8B5A3C") + zz(-20, -100, .6)
@sc("laundry")
def _(): return ln("M-150 -70H150", 2) + ln("M-150 -70V70M150 -70V70", 4, "#9AA1B0") + shirt(-90, -40, .7, BLUE) + sock_(-30, -56, .7) + shirt(20, -40, .7, Y)
@sc("teapot")
def _(): return teapot_(-20, -10, 1.5) + f'<path d="M30 -44Q40 -20 40 20" fill="none" stroke="#C68B59" stroke-width="5" stroke-linecap="round"/>' + cup(40, 50, .7, C) + ln("M30 -60q-6 -10 0 -20M42 -60q-6 -10 0 -20", 2, "#9AA1B0")
@sc("pea")
def _(): return pod_(0, 10, 2) + "".join(sparkle(x, y, 7, Y) for x, y in [(-90, -50), (90, -40)])
@sc("eggplant")
def _(): return S(rd(-90, 20, 180, 10, 2), "#3A4256") + "".join(ln(f"M{x} 20v10", 2, "#9AA1B0") for x in range(-80, 90, 16)) + eggplant_(-20, 0, 1.6, -10) + ln("M-60 -30q-6 -10 0 -20M0 -40q-6 -10 0 -20M40 -30q-6 -10 0 -20", 2, "#9AA1B0") + fork_(80, -50, .8, 20)
@sc("radish")
def _(): return S(rd(-174, 40, 348, 30, 0), "#8B5A3C") + radish_(0, -30, 1.3) + fig(-60, GROUND, 1, "up", pick(O, Y), "open", kid=True) + fig(70, GROUND, 1, "up", pick(BLUE, G), "open", flip=True) + sweat(-100, -60)
@sc("chestnut")
def _(): return tree(0, GROUND - 60, 1.3).replace(G, "#D98A3C") + basket_(-80, GROUND, 1) + "".join(chestnut_(x, y, 1.2) for x, y in [(-84, 22), (-72, 24), (20, 64), (50, 66), (90, 62)]) + fig(110, GROUND, .8, "give", pick(G, O), "smile", flip=True)
@sc("cupcake")
def _(): return cupcake_(0, 50, 2) + fig(-100, GROUND, .9, "give", pick(P, Y), "smile", pick(O, B)) + sparkle(70, -40, 8, Y)
@sc("pudding")
def _(): return plate(0, 50, 1.6) + pudding_(0, 46, 1.4) + ln("M-50 -20q-6 6 0 12M50 -20q6 6 0 12M-56 4q-6 6 0 12M56 4q6 6 0 12", 2.5) + spoon_(80, 0, 1, 20)
@sc("ketchup")
def _(): return S("M-40 -20H40L30 60H-30Z", RED) + "".join(S(rd(x, -50 + (x % 3) * 6, 8, 50, 2), "#F3C64A") for x in range(-34, 34, 10)) + ketchup_(50, -60, 1.3, 150) + ln("M30 -40q-10 0 -14 8", 4, "#C0392B")
@sc("cotton candy")
def _(): return "".join(fig(x, GROUND, .8, "hold", c, "smile", kid=True) for x, c in [(-60, Y), (40, P)]) + cotton_(-30, -40, 1.1) + cotton_(70, -40, 1.1) + "".join(S(f"M{x} -110l10 16h-20Z", c) for x, c in [(-120, RED), (-90, Y), (-60, BLUE), (90, G), (120, RED)]) + ln("M-140 -110H140", 1.5)
@sc("smoothie")
def _(): return glass_(-20, 60, 2.4, "#F7D046") + ln("M-14 -50l14 -30", 4, RED) + banana(60, 30, 1.2) + S(rd(50, -40, 40, 50, 6), "#C9CED8") + S(rd(56, -60, 28, 20, 4), "#DDEFFF")
@sc("cracker")
def _(): return plate(0, 50, 1.6) + "".join(S(rd(x, 20, 40, 30, 3), "#E8B86B") + "".join(dot(x + a, 28 + b, 1.5, "#B5794A") for a in (10, 20, 30) for b in (0, 12)) for x in (-60,)) + S(rd(0, 14, 40, 30, 3), "#E8B86B") + S(f"M4 14L36 14L30 4H10Z", Y) + fig(110, GROUND, .8, "hold", pick(G, BLUE), "smile", flip=True)
@sc("rooster")
def _(): return S(rd(-80, 0, 100, 70, 0), "#8B5A3C") + rooster_(-20, 0, 1.3) + sun_(100, -40, 26) + ln("M20 -60l14 -8M24 -46h16M20 -32l14 8", 3, RED)
@sc("cub")
def _(): return bear_(-40, GROUND, 1.4) + bear_(50, GROUND, .7) + heart(10, -60, .5) + tree(140, GROUND - 60, .7)
@sc("moth")
def _(): return f'<rect x="-174" y="-131" width="348" height="201" fill="#2E3650"/>' + ln("M0 70V-40", 5, "#5A6178") + lamp_(0, -40, .9) + f'<circle cx="0" cy="-70" r="50" fill="#FFF3B0" opacity=".35"/>' + moth_(-50, -90, 1) + moth_(50, -60, .8)
@sc("dragonfly")
def _(): return S(rd(-174, -131, 348, 201, 0), "#EAF6FF") + S("M-174 70V30Q-80 10 0 30Q80 10 174 30V70Z", "#9EC79F") + S(f"M60 70L80 -20Q110 -30 120 20L130 70Z", "#FFE3C8") + S(rd(76, -60, 12, 42, 6), "#FFE3C8") + dragonfly_(82, -78, 1, 30)
@sc("firefly")
def _(): return f'<rect x="-174" y="-131" width="348" height="201" fill="#2E3650"/>' + S("M-174 40Q0 20 174 50V70H-174Z", "#3A5A80") + "".join(firefly_(x, y) for x, y in [(-100, -40), (-40, -70), (20, -20), (80, -60), (120, 0), (-60, 0)]) + fig(-120, GROUND, .6, "point", pick(Y, O), "open", kid=True) + fig(-90, GROUND, .7, "stand", pick(BLUE, G), "smile")
@sc("grasshopper")
def _(): return "".join(ln(f"M{x} 70q-6 -30 4 -60", 3, "#4E9A5A") for x in range(-40, 160, 12)) + grasshopper_(-60, -30, 1.6) + ln("M-110 0q20 -40 40 -30", 2, B).replace('stroke-width="2"', 'stroke-width="2" stroke-dasharray="4 5"')
@sc("seahorse")
def _(): return S(rd(-174, -131, 348, 201, 0), "#5E9ED6") + seahorse_(0, 0, 1.6) + "".join(f'<circle cx="{x}" cy="{y}" r="4" fill="none" stroke="{C}" stroke-width="2"/>' for x, y in [(30, -80), (40, -100), (26, -110)]) + "".join(ln(f"M{x} 70q-10 -30 4 -60", 5, "#2F8F4E") for x in (-110, -96, 110, 124))
@sc("starfish")
def _(): return S("M-174 0H174V70H-174Z", "#F4DCA8") + S("M-174 -131H174V0H-174Z", "#5E9ED6") + starfish_(0, 30, 1.8) + fig(110, GROUND, .8, "point", pick(Y, O), "open", kid=True, flip=True) + shell_(-90, 50, 1)
@sc("pelican")
def _(): return S(rd(-174, 30, 348, 40, 0), "#5E9ED6") + S(rd(-140, 10, 110, 20, 0), "#8B5A3C") + pelican_(-80, 10, 1.1) + fish(-12, -74, .4)
@sc("llama")
def _(): return S(f"M-174 {GROUND}V40Q-60 0 40 30Q120 10 174 30V{GROUND}Z", "#9EC79F") + llama_(-10, GROUND, 1.4) + put("mountain", 110, -40, .4)
@sc("orchard")
def _(): return "".join(tree(x, GROUND - 60, .9) + "".join(S(cd(x + a, GROUND - 90 + b, 5), RED) for a, b in [(-14, -10), (10, -20), (4, 4)]) for x in (-120, -40, 40, 120)) + basket_(0, GROUND, .8) + fig(70, GROUND, .8, "up", pick(Y, O), "smile")
@sc("greenhouse")
def _(): return S("M-110 70V-20L-60 -80H60L110 -20V70Z", "#DDEFFF") + ln("M-110 -20H110M-60 -80V70M0 -80V70M60 -80V70", 3, "#9AA1B0") + "".join(ln(f"M{x} 70V20", 3, G) + tomato(x - 6, 30, 1) + tomato(x + 6, 44, 1) for x in (-80, -30, 30, 80))
@sc("windmill")
def _(): return S(f"M-174 {GROUND}V40Q0 20 174 40V{GROUND}Z", "#9EC79F") + windmill_(0, GROUND, 1.1) + "".join(ln(f"M{x} {y}q20 -8 40 0", 3, "#9AA1B0") for x, y in [(-160, -60), (100, -90), (90, 0)])
@sc("igloo")
def _(): return S(rd(-174, -131, 348, 201, 0), "#DDEFFF") + S("M-174 70V40Q0 30 174 40V70Z", C) + igloo_(-10, 46, 1.4) + fig(90, GROUND, .8, "wave", pick(RED, BLUE), "smile", flip=True) + "".join(snowflake(x, y, 6) for x, y in [(-130, -80), (110, -90)])
@sc("treehouse")
def _(): return ln("M0 70V-30", 22, "#8B5A3C") + S(blob(0, -70, 80, random.Random(77), .15), "#4CAF7A") + S(rd(-50, -60, 100, 50, 2), "#C68B59") + S(f"M-60 -60L0 -100L60 -60Z", RED) + S(rd(-10, -46, 20, 22, 2), Y) + fig(30, -10, .45, "wave", pick(BLUE, O), "smile", kid=True) + ladder_(70, GROUND, 80, .6)
@sc("campfire")
def _(): return f'<rect x="-174" y="-131" width="348" height="201" fill="#2E3650"/>' + S("M-174 50H174V70H-174Z", "#3A4256") + campfire_(0, 60, 1.4) + fig(-90, GROUND, .9, "sit", pick(O, Y), "smile") + fig(90, GROUND, .9, "sit", pick(BLUE, G), "smile", flip=True) + "".join(dot(x, y, 2, C) for x, y in [(-120, -100), (100, -80), (20, -110)])
@sc("snowman")
def _(): return S(rd(-174, -131, 348, 201, 0), "#DDEFFF") + S("M-174 70V40Q0 30 174 40V70Z", C) + snowman_(0, 60, 1.4) + hat(0, -46, .5, RED) + fig(-100, GROUND, .8, "up", pick(Y, O), "open", kid=True) + "".join(snowflake(x, y, 6) for x, y in [(-130, -80), (110, -90), (80, -20)])
@sc("sandcastle")
def _(): return S("M-174 0H174V-131H-174Z", "#DDEFFF") + sea(-174, 174, 0) + S("M-174 30H174V70H-174Z", "#F4DCA8") + sandcastle_(-10, 60, 1.2) + bucket_(90, 60, .8)
@sc("binoculars")
def _(): return tree(100, GROUND - 60, 1) + bird(80, -60, .8, Y) + fig(-60, GROUND, 1.1, "hold", pick(G, O), "smile") + binoculars_(-50, -20, 1)
@sc("parachute")
def _(): return S(rd(-174, -131, 348, 201, 0), "#DDEFFF") + parachute_(0, -60, 1.2, pick(O, RED)) + fig(0, 40, .7, "up", BLUE, "smile") + cloud(-110, -40, .7) + cloud(110, 10, .6)
@sc("anchor")
def _(): return S(rd(-174, -20, 348, 90, 0), "#5E9ED6") + ship(-40, -20, .6) + ln("M-20 -20V20", 2) + anchor_(-20, 50, .8) + "".join(fig(x, -50, .35, "point", C, "smile") for x in (-60, -40))
@sc("lantern")
def _(): return f'<rect x="-174" y="-131" width="348" height="201" fill="#2E3650"/>' + fig(-20, GROUND, 1.1, "hold", pick(P, O), "smile", pick(O, B)) + lantern_(20, 0, 1.2) + tree(-130, GROUND - 60, .7).replace(G, "#2E5A44") + tree(130, GROUND - 60, .7).replace(G, "#2E5A44")
@sc("hourglass")
def _(): return hourglass_(0, 0, 1.6) + "".join(dot(0, y, 1.6, "#D9A520") for y in (14, 24, 34))
@sc("piggy bank")
def _(): return piggy_(0, 40, 1.6) + coin(0, -70, 10, Y) + arrow(0, -56, 0, -40, RED, 3) + fig(-110, GROUND, .8, "give", pick(Y, G), "smile", kid=True)
@sc("globe")
def _(): return put("table", 0, GROUND - 40, .8) + globe_(0, 22, .9) + ln("M-50 -50q-14 14 0 28M50 -50q14 14 0 28", 2.5) + fig(-110, GROUND, .9, "point", pick(BLUE, O), "smile")
@sc("wheelbarrow")
def _(): return fig(-80, GROUND, 1, "hold", pick(G, O), "smile") + wheelbarrow_(10, GROUND, 1.4) + sweat(-100, -60)
@sc("snorkel")
def _(): return S(rd(-174, -60, 348, 130, 0), "#5E9ED6") + ln("M-174 -60q20 -8 40 0t40 0t40 0t40 0t40 0t40 0t40 0t40 0t40 0", 3, C) + f'<g transform="rotate(-80 0 0)">' + fig(0, 40, 1, "stand", "#F3C64A", "smile") + "</g>" + S(rd(-46, -10, 26, 14, 4), "#9CC8F0") + ln("M-40 -10V-74", 5, Y) + "".join(goldfish_(x, y, 1) for x, y in [(60, 30), (100, 0), (80, 50)])
@sc("rock")
def _(): return fig(0, GROUND, 1.1, "hold", pick(P, LAV), "sleepy", pick(O, B)) + S(ed(30, -8, 26, 14), C) + PP(42, -14, .3, "sleepy", Y) + ln("M-30 -60q-8 8 0 16M60 -60q8 8 0 16", 2.5) + crescent(110, -80, .8)
@sc("bathe")
def _(): return S(ed(10, 50, 70, 20), "#C9CED8") + S(ed(10, 44, 62, 14), "#9CC8F0") + put("dog", 10, 0, .5) + bubbles_([(-30, 20, 8), (50, 24, 9), (0, -50, 7), (30, -56, 5)]) + fig(-110, GROUND, .9, "give", pick(G, Y), "smile")
@sc("squirt")
def _(): return fig(-80, GROUND, 1, "hold", pick(G, O), "smile", kid=True) + S(rd(-56, -14, 24, 12, 4), "#3D6AE0") + ln("M-30 -10Q20 -40 70 -20", 3, "#5E9ED6") + "".join(drop(x, y, 4, "#5E9ED6") for x, y in [(74, -24), (84, -16), (70, -10)]) + fig(100, GROUND, 1, "stand", pick(RED, P), "open", kid=True, flip=True)
@sc("wade")
def _(): return S(rd(-174, 20, 348, 50, 0), "#9CC8F0") + "".join(S(ed(x, 66, 10, 5), "#9AA1B0") for x in (-130, -40, 90)) + fig(-30, GROUND, 1, "walk", pick(O, Y), "smile", kid=True) + fig(30, GROUND, 1.1, "walk", pick(BLUE, G), "smile") + f'<rect x="-174" y="40" width="348" height="30" fill="#9CC8F0" opacity=".7"/>' + "".join(ln(f"M{x} 40q8 -6 16 0", 2, C) for x in (-50, 10, 60))
@sc("pile")
def _(): return put("table", 0, GROUND - 40, .8) + "".join(S(rd(-30 + (i % 2) * 6, 14 - i * 12, 60, 12, 2), c) for i, c in enumerate([RED, BLUE, Y, G, LAV, O])) + fig(-110, GROUND, .9, "give", pick(G, O), "smile")
@sc("scatter")
def _(): return S(rd(-174, 40, 348, 30, 0), "#8B5A3C") + fig(-50, GROUND, 1, "give", pick(Y, P), "smile", pick(O, B)) + "".join(S(ed(x, y, 3, 2), "#F3E3B8") for x, y in [(0, 0), (12, 14), (24, 4), (36, 24), (18, 32), (50, 40), (30, 46), (64, 50), (8, 44)])
@sc("sprout")
def _(): return S(rd(-174, 30, 348, 40, 0), "#8B5A3C") + "".join(ln(f"M{x} 30V10", 3, G) + S(f"M{x} 12q-14 -4 -16 -14q14 0 16 14Z", "#7BC67E") + S(f"M{x} 12q14 -4 16 -14q-14 0 -16 14Z", "#7BC67E") for x in (-80, 0, 80)) + sun_(110, -80, 18)
@sc("wilt")
def _(): return sun_(100, -80, 26) + "".join(ln(f"M{x} 70V10Q{x} -14 {x+20} -6", 3, "#8BAA5E") + S(cd(x + 22, 4, 10), "#C9A0B0") for x in (-80, -20, 40)) + "".join(ln(f"M{x} -40l-6 -8", 2, O) for x in (60, 70))
@sc("ripen")
def _(): return sun_(-100, -80, 22) + ln("M-40 70V-20M40 70V-20", 3, G) + "".join(tomato(x, y, 1.6) for x, y, in [(-50, 0), (-30, 20)]) + tomato(50, 0, 1.6) + S(cd(30, 20, 16), "#9BD27F") + arrow(-4, 10, 14, 10, O, 3)
@sc("graze")
def _(): return S(f"M-174 {GROUND}V20Q0 0 174 20V{GROUND}Z", "#9EC79F") + cow(-40, GROUND, .9) + cow(80, GROUND, .7) + "".join(ln(f"M{x} 70l-2 -8M{x+4} 70l2 -8", 2, "#4E9A5A") for x in range(-160, 170, 30))
@sc("gallop")
def _(): return S(f"M-174 {GROUND}V40Q0 30 174 40V{GROUND}Z", "#9EC79F") + horse(0, GROUND, 1.3) + lines_fast(-120, -20, 3, 40, 16) + "".join(f'<circle cx="{x}" cy="62" r="{r}" fill="#C9B48A" opacity=".7"/>' for x, r in [(-80, 6), (-96, 8), (-110, 5)])
@sc("waddle")
def _(): return pond(80, 60, 70, 12) + "".join(duck_(x, GROUND, 1) for x in (-100, -50, 0)) + arrow(20, 20, 50, 30, O, 3)
@sc("slither")
def _(): return S("M-174 70V20H174V70Z", "#C9B48A") + snake_(-20, 50, 1.4) + "".join(S(ed(x, y, 5, 3), "#9AA1B0") for x, y in [(-120, 40), (100, 60)]) + "".join(ln(f"M{x} 20q-6 -20 4 -40", 3, "#4E9A5A") for x in (-160, -150, 150, 160))
@sc("flutter")
def _(): return "".join(ln(f"M{x} 70V20", 3, G) + S(cd(x, 14, 10), c) + S(cd(x, 14, 4), Y) for x, c in [(-80, RED), (-20, P), (40, LAV), (100, O)]) + butterfly_(-30, -50, 1) + ln("M-110 -20q20 -40 40 -20t40 -20", 2, B).replace('stroke-width="2"', 'stroke-width="2" stroke-dasharray="3 5"')
@sc("dangle")
def _(): return ln("M-174 -110H60", 8, "#8B5A3C") + S(blob(40, -114, 30, random.Random(8), .2), G) + ln("M-30 -60V-110", 5, "#8B5A3C") + monkey_(-30, 40, 1.1)
@sc("drift")
def _(): return S(rd(-174, 0, 348, 70, 0), "#5E9ED6") + "".join(ln(f"M{x} {y}q8 -6 16 0", 2, C) for x, y in [(-140, 20), (-60, 50), (40, 30), (120, 56)]) + boat(60, 0, .5) + S("M-174 70V40Q-120 20 -100 70Z", "#F4DCA8") + arrow(-20, -20, 40, -20, C, 3)
@sc("zoom")
def _(): return S(rd(-174, 50, 348, 20, 0), "#9AA1B0") + ln("M-174 60H174", 2, C).replace('stroke-width="2"', 'stroke-width="2" stroke-dasharray="14 10"') + S(f"M-40 50V30Q-30 14 0 12L30 0Q50 -4 70 10L90 30V50Z", RED) + S(cd(-20, 50, 12), B) + S(cd(60, 50, 12), B) + lines_fast(-120, 20, 3, 50, 12) + "".join(fig(x, GROUND, .5, "stand", c, "open") for x, c in [(130, Y), (150, G)])
@sc("skid")
def _(): return S(rd(-174, 40, 348, 30, 0), "#DDEFFF") + f'<g transform="rotate(-15 20 40)">' + put("car", 20, 10, .6) + "</g>" + ln("M-150 60Q-80 56 -30 64", 3, "#9AA1B0") + ln("M-150 50Q-80 46 -30 54", 3, "#9AA1B0") + "".join(snowflake(x, y, 6) for x, y in [(-100, -80), (110, -90)]) + txt(110, -30, "!", 24, RED)
@sc("tow")
def _(): return S(rd(-174, 56, 348, 14, 0), "#9AA1B0") + truck_(60, GROUND, 1, Y) + ln("M10 46L-20 46", 3) + f'<g transform="rotate(-6 -70 60)">' + put("car", -70, 20, .45) + "</g>"
@sc("pump")
def _(): return tire_(60, 40, 1.4) + ln("M-60 70V-10M-76 -10H-44", 6, "#3A4256") + S(rd(-66, 20, 12, 50, 2), RED) + ln("M-60 60Q0 80 34 50", 3) + fig(-110, GROUND, .9, "hold", pick(G, O), "smile") + "".join(ln(f"M{x} -10l6 -8", 2.5, "#9AA1B0") for x in (80, 96))
@sc("snap")
def _(): return fig(-20, GROUND, 1.2, "point", pick(BLUE, P), "smile") + S(cd(24, -18, 8), "#FFE3C8") + "".join(ln(f"M{30+math.cos(a)*14:.0f} {-26+math.sin(a)*14:.0f}l{math.cos(a)*10:.0f} {math.sin(a)*10:.0f}", 3, Y) for a in [-2.4, -1.6, -0.8, 0])
@sc("beg")
def _(): return put("table", 60, GROUND - 40, .8) + plate(60, 20, .7) + put("dog", -40, 10, .5) + S(ed(-40, 50, 26, 16), "#F3C64A") + heart(-10, -50, .4) + bubble(-60, -80, "...", 16)
@sc("poke")
def _(): return fig(-40, GROUND, 1, "point", pick(G, O), "smile", kid=True) + fig(40, GROUND, 1, "stand", pick(RED, BLUE), "open", kid=True, flip=True) + ln("M14 -10l8 -6M14 0h10", 2.5, RED)
@sc("smash")
def _(): return S(rd(-174, 50, 348, 20, 0), "#C9D6E6") + "".join(S(f"M{x} {y}l{a} {-10}l{b} 12Z", C) for x, y, a, b in [(-40, 56, 10, 8), (-10, 58, 14, 6), (20, 54, 8, 12), (50, 58, 12, 6), (-60, 60, 6, 10)]) + ln("M-30 30l-10 -10M0 26v-14M30 30l10 -10", 3, RED) + fig(110, GROUND, .8, "stand", pick(BLUE, Y), "open", flip=True)
@sc("fan")
def _(): return sun_(100, -80, 22) + fig(-20, GROUND, 1.1, "hold", pick(P, Y), "sad", pick(O, B)) + f'<g transform="rotate(-20 20 -20)">' + S(rd(10, -40, 26, 34, 2), C) + "</g>" + ln("M50 -30q8 6 0 12M58 -36q10 10 0 24", 2.5, "#9AA1B0") + sweat(-50, -50)
@sc("fuzzy")
def _(): return peach_fuzz(0, 0, 3) + "".join(sparkle(x, y, 7, Y) for x, y in [(-90, -50), (90, -40)])
@sc("sparkly")
def _(): return "".join(S(f"M{x-24} 50V30Q{x-24} 14 {x} 18L{x+24} 30V50Z", "#C9A0E0") for x in (-40, 40)) + "".join(sparkle(x, y, r, Y) for x, y, r in [(-60, 0, 8), (-20, -10, 6), (30, -6, 9), (64, 4, 6), (0, -40, 7)])
@sc("lumpy")
def _(): return S(blob(0, 20, 80, random.Random(21), .25), C) + ln("M-40 10q10 -10 20 0M10 30q10 -10 20 0", 2, "#C9CED8") + fig(120, GROUND, .8, "stand", pick(BLUE, G), "sad", flip=True)
@sc("dented")
def _(): return S(f"M-40 -50H40V60H-40V10Q-20 0 -40 -10Z", "#C9CED8") + S(rd(-40, -30, 80, 40, 0), RED) + ln("M-40 -10Q-20 0 -40 10", 2.5) + ln("M-40 -50H40M-40 60H40", 4, "#9AA1B0")
@sc("cracked")
def _(): return S(rd(-40, -80, 80, 150, 12), "#3A4256") + S(rd(-32, -66, 64, 120, 4), "#9CC8F0") + ln("M-20 -60L0 -20L-10 0L10 30L0 50M0 -20L24 -30", 2.5, C) + fig(110, GROUND, .8, "stand", pick(O, P), "sad", flip=True)
@sc("floppy")
def _(): return S(ed(0, 40, 36, 28), C) + S(cd(0, -10, 26), C) + S(f"M-20 -24Q-50 -10 -44 40Q-34 30 -16 -6Z", C) + S(f"M20 -24Q50 -10 44 40Q34 30 16 -6Z", C) + dot(-8, -12, 2.5) + dot(8, -12, 2.5) + dot(0, -4, 2.5, P)
@sc("pointy")
def _(): return fig(0, GROUND, 1.2, "stand", "#6B3FA0", "smile") + S("M-26 -26L0 -110L26 -26Z", "#3A2E60") + S(rd(-36, -30, 72, 8, 3), "#3A2E60") + star(10, -64, 6, Y, 1.5)
@sc("zigzag")
def _(): return shirt(0, 0, 2.2, C) + ln("M-34 -10l12 16l12 -16l12 16l12 -16l12 16", 5, RED)
@sc("slimy")
def _(): return snail_(30, GROUND, 1.4) + f'<path d="M-150 66Q-60 60 10 66" fill="none" stroke="#B8E0F0" stroke-width="8" stroke-linecap="round" opacity=".8"/>' + "".join(f'<circle cx="{x}" cy="64" r="3" fill="#DDEFFF" stroke="#9CC8F0"/>' for x in (-120, -80, -40))
@sc("gooey")
def _(): return plate(0, 50, 1.6) + pizza_(0, 30, 1) + "".join(ln(f"M{x} 10q4 30 -2 50", 4, "#F7D046") for x in (-20, 0, 24)) + fig(110, GROUND, .8, "hold", pick(O, G), "open", flip=True)
@sc("cluttered")
def _(): return put("table", 0, GROUND - 40, 1) + "".join(S(rd(x, y, w, h, 2), c) for x, y, w, h, c in [(-60, 6, 30, 10, RED), (-50, -4, 26, 10, BLUE), (-10, 2, 40, 6, C), (30, -10, 14, 20, Y), (50, 0, 30, 14, LAV)]) + cup(-20, -8, .4, G) + pencil_(10, -20, .5, 30) + "".join(S(f"M{x} 62l14 -4l2 8Z", C) for x in (-80, 60, 90))
@sc("spotless")
def _(): return S(rd(-120, -10, 240, 80, 4), C) + S(rd(-120, -20, 240, 12, 2), "#C9CED8") + faucet_(0, -50, 1.2) + "".join(sparkle(x, y, r, "#9CC8F0") for x, y, r in [(-80, -60, 9), (70, -70, 8), (100, 20, 7), (-40, 30, 6)])
@sc("faded")
def _(): return S("M-60 -60H20L30 70H-10L-20 0L-30 70H-70Z", "#B8C8E0") + ln("M-60 -50H20", 3, "#8C9FBF") + S("M60 -60H140L150 70H110L100 0L90 70H50Z", "#2F4A86") + ln("M60 -50H140", 3, "#1E3466") + ln("M-50 -20l20 10M-10 20l14 6", 2, C)
@sc("overflowing")
def _(): return bathtub_(0, GROUND - 6, 1.4) + S(f"M-84 6Q-110 40 -100 70H100Q110 40 84 6Z", "#9CC8F0") + bathtub_(0, GROUND - 6, 1.4) + "".join(drop(x, y, 5, "#5E9ED6") for x, y in [(-96, 30), (96, 36), (-110, 56), (110, 60)]) + S(rd(-80, 4, 160, 10, 4), "#9CC8F0")
@sc("drenched")
def _(): return "".join(ln(f"M{x} {y}l-6 14", 2, "#5E9ED6") for x in range(-160, 170, 30) for y in (-120, -80, -40)) + fig(0, GROUND, 1.1, "stand", pick(O, Y), "sad") + "".join(drop(x, y, 4, "#5E9ED6") for x, y in [(-24, -40), (24, -30), (-20, 20), (20, 40)]) + S(ed(0, 68, 40, 4), "#9CC8F0")
@sc("busily")
def _(): return S(f"M-174 {GROUND}V30Q-100 20 -60 40L-40 70Z", "#C9A06B") + "".join(ant_(x, GROUND - 2, 1.2) + S(rd(x - 2, GROUND - 22, 8, 6, 2), "#F3E3B8") for x in (-20, 20, 60, 100)) + arrow(120, 40, 150, 40, O, 3)
@sc("sleepily")
def _(): return bed_(-60, GROUND, .8) + fig(40, GROUND, 1.1, "wave", pick(P, LAV), "sleepy", pick(O, B)) + zz(80, -50, .8) + put("morning", -110, -80, .3)
@sc("cheerfully")
def _(): return fig(0, GROUND, 1.1, "wave", pick(Y, O), "smile") + sun_(-100, -80, 20) + "".join(sparkle(x, y, 7, Y) for x, y in [(60, -60), (80, -20)]) + ln("M40 -50q8 -6 4 -16M48 -40q10 -4 10 -14", 2.5)
@sc("nervously")
def _(): return "".join(fig(x, GROUND, .8, "stand", c, "flat") for x, c in [(-110, G), (-60, BLUE)]) + fig(20, GROUND, .9, "stand", pick(P, Y), "sad", pick(O, B)) + sweat(0, -50) + sweat(40, -40) + S(rd(80, -20, 70, 90, 2), "#B5794A")
@sc("curiously")
def _(): return box(40, GROUND, 1.3, "#C68B59", True) + kitten_(-50, GROUND, 1.6) + txt(-40, -60, "?", 26) + "".join(txt(x, y, "?", 16) for x, y in [(-20, -80)])


# ---------- 追加の100語(16回目)の例文の絵 ----------
def baton_(x, y, s=1, rot=-40):
    return f'<g transform="rotate({rot} {f(x)} {f(y)})">' + ln(f"M{f(x)} {f(y)}h{f(40*s)}", 2.5, C) + S(rd(x - 4 * s, y - 3 * s, 10 * s, 6 * s, 2), "#8B5A3C") + "</g>"


def honeycomb_(x, y, s=1):
    return "".join(S(f"M{f(x+a*s)} {f(y+b*s-8*s)}l{f(7*s)} {f(4*s)}v{f(8*s)}l{f(-7*s)} {f(4*s)}l{f(-7*s)} {f(-4*s)}v{f(-8*s)}Z", "#F3C64A", 2) for a, b in [(0, 0), (14, 0), (7, 12), (-7, 12), (21, 12), (0, 24), (14, 24)])


def goal_(x, y, s=1):
    return ln(f"M{f(x)} {f(y)}V{f(y-80*s)}H{f(x+120*s)}V{f(y)}", 5, C) + "".join(ln(f"M{f(x+i*12*s)} {f(y-80*s)}V{f(y)}", 1, "#C9CED8") for i in range(1, 10)) + "".join(ln(f"M{f(x)} {f(y-i*12*s)}H{f(x+120*s)}", 1, "#C9CED8") for i in range(1, 7))


def dishwasher_(x, y, s=1, open_=True):
    o = S(rd(x - 40 * s, y - 70 * s, 80 * s, 70 * s, 3), "#C9CED8") + S(rd(x - 40 * s, y - 70 * s, 80 * s, 10 * s, 2), "#9AA1B0")
    if open_:
        o += S(f"M{f(x-40*s)} {f(y)}L{f(x-56*s)} {f(y+10*s)}H{f(x+56*s)}L{f(x+40*s)} {f(y)}Z", "#E4E6F0") + S(rd(x - 34 * s, y - 54 * s, 68 * s, 46 * s, 2), "#5A6178") + "".join(S(ed(x + d * s, y - 30 * s, 4 * s, 16 * s), C) for d in (-20, -8, 4, 16))
    return o


def washer_(x, y, s=1, spin=True):
    o = S(rd(x - 40 * s, y - 90 * s, 80 * s, 90 * s, 6), "#F4F4F4") + S(rd(x - 40 * s, y - 90 * s, 80 * s, 16 * s, 4), "#E4E6F0") + S(cd(x + 26 * s, y - 82 * s, 4 * s), "#5E9ED6")
    o += S(cd(x, y - 40 * s, 28 * s), "#9AA1B0") + S(cd(x, y - 40 * s, 22 * s), "#9CC8F0")
    if spin:
        o += ln(f"M{f(x-12*s)} {f(y-50*s)}a{f(14*s)} {f(14*s)} 0 1 1 {f(-2*s)} {f(16*s)}", 3, C) + S(f"M{f(x-18*s)} {f(y-32*s)}l{f(4*s)} {f(-8*s)}l{f(6*s)} {f(6*s)}Z", C, 2)
    return o


def fireplace_(x, y, s=1):
    return S(rd(x - 60 * s, y - 90 * s, 120 * s, 90 * s, 2), "#C4553A") + S(rd(x - 70 * s, y - 100 * s, 140 * s, 12 * s, 2), "#8B5A3C") + S(f"M{f(x-36*s)} {f(y)}V{f(y-46*s)}Q{f(x)} {f(y-70*s)} {f(x+36*s)} {f(y-46*s)}V{f(y)}Z", "#2E2A2A") + campfire_(x, y - 2 * s, .8 * s)


def quilt_(x, y, s=1):
    cols = [RED, Y, BLUE, G, P, O]
    return "".join(S(rd(x + (i - 3) * 20 * s, y + j * 20 * s, 20 * s, 20 * s, 0), cols[(i + j * 2) % 6], 2) for i in range(6) for j in range(3))


def pot_(x, y, s=1, col="#5A6178"):
    return S(rd(x - 34 * s, y - 40 * s, 68 * s, 40 * s, 6), col) + ln(f"M{f(x-34*s)} {f(y-30*s)}h-12M{f(x+34*s)} {f(y-30*s)}h12", 6, col)


def jug_(x, y, s=1, fill=C):
    return S(f"M{f(x-18*s)} {f(y)}L{f(x-14*s)} {f(y-46*s)}L{f(x-22*s)} {f(y-54*s)}H{f(x+14*s)}L{f(x+18*s)} {f(y)}Z", "#EAF6FF") + S(f"M{f(x-17*s)} {f(y)}L{f(x-15*s)} {f(y-34*s)}H{f(x+15*s)}L{f(x+17*s)} {f(y)}Z", fill) + ln(f"M{f(x+16*s)} {f(y-40*s)}q{f(16*s)} {f(4*s)} {f(2*s)} {f(26*s)}", 4, "#9CC8F0")


def croissant_(x, y, s=1):
    return "".join(S(ed(x + a * s, y + abs(a) * .3 * s, (14 - abs(a) * .18) * s, (12 - abs(a) * .15) * s), "#E8A94F") for a in (-30, 30, -16, 16, 0))


def bagel_(x, y, s=1):
    return S(ed(x, y, 30 * s, 22 * s), "#D99A4E") + S(ed(x, y - 3 * s, 24 * s, 16 * s), "#F4F4F4", 0) + S(ed(x, y, 8 * s, 6 * s), PAPER)


def kiwi_(x, y, s=1):
    return S(cd(x, y, 22 * s), "#8B6A3F") + S(cd(x, y, 18 * s), "#8BC34A") + S(cd(x, y, 6 * s), "#F4F8DC", 0) + "".join(dot(x + math.cos(a) * 10 * s, y + math.sin(a) * 10 * s, 1.4 * s) for a in [i * .63 for i in range(10)])


def apricot_(x, y, s=1):
    return S(cd(x, y, 12 * s), "#F7A84A") + ln(f"M{f(x)} {f(y-10*s)}q{f(-3*s)} {f(10*s)} 0 {f(20*s)}", 1.5, "#E08A2E")


def raisin_bread(x, y, s=1):
    return loaf(x, y, s) + "".join(dot(x + a * s, y + b * s, 2.5 * s, "#4A2A3A") for a, b in [(-14, -6), (4, -10), (16, -2), (-4, 2)])


def pickle_(x, y, s=1, rot=0):
    return f'<g transform="rotate({rot} {f(x)} {f(y)})">' + S(rd(x - 22 * s, y - 8 * s, 44 * s, 16 * s, 8 * s), "#6B8E23") + "".join(dot(x + d * s, y - 2 * s, 1.3, "#C5E8A8") for d in (-12, 0, 12)) + "</g>"


def ice_(x, y, s=1):
    return f'<rect x="{f(x-8*s)}" y="{f(y-8*s)}" width="{f(16*s)}" height="{f(16*s)}" rx="3" fill="#EAF6FF" stroke="{B}" stroke-width="2" opacity=".9"/>' + ln(f"M{f(x-4*s)} {f(y-4*s)}l3 0", 1.5, C)


def marsh_(x, y, s=1, toast=False):
    return S(rd(x - 8 * s, y - 7 * s, 16 * s, 14 * s, 4 * s), "#E8B86B" if toast else C)


def ginger_(x, y, s=1):
    return S(blob(x, y, 14 * s, random.Random(int(x) + 61), .3), "#E8C07D") + S(blob(x + 16 * s, y - 8 * s, 9 * s, random.Random(int(x) + 62), .3), "#E8C07D")


def chick_(x, y, s=1):
    return S(cd(x, y - 12 * s, 12 * s), Y) + S(cd(x + 8 * s, y - 24 * s, 8 * s), Y) + dot(x + 10 * s, y - 26 * s, 1.5 * s) + S(f"M{f(x+15*s)} {f(y-25*s)}l5 2l-5 2Z", O) + ln(f"M{f(x-3*s)} {f(y)}v4M{f(x+3*s)} {f(y)}v4", 1.5, O)


def mole_(x, y, s=1):
    return S(ed(x, y + 6 * s, 30 * s, 8 * s), "#8B5A3C") + S(f"M{f(x-18*s)} {f(y+4*s)}Q{f(x-18*s)} {f(y-28*s)} {f(x)} {f(y-28*s)}Q{f(x+18*s)} {f(y-28*s)} {f(x+18*s)} {f(y+4*s)}Z", "#4A3A3A") + S(cd(x, y - 12 * s, 5 * s), "#F48C9B") + dot(x - 7 * s, y - 18 * s, 1.5 * s, C) + dot(x + 7 * s, y - 18 * s, 1.5 * s, C) + S(ed(x - 20 * s, y + 2 * s, 7 * s, 4 * s), "#F2B8A0") + S(ed(x + 20 * s, y + 2 * s, 7 * s, 4 * s), "#F2B8A0")


def hawk_(x, y, s=1):
    c = "#8B5A3C"
    return S(f"M{f(x)} {f(y)}L{f(x-50*s)} {f(y-14*s)}L{f(x-40*s)} {f(y+2*s)}L{f(x-16*s)} {f(y+6*s)}Z", c) + S(f"M{f(x)} {f(y)}L{f(x+50*s)} {f(y-14*s)}L{f(x+40*s)} {f(y+2*s)}L{f(x+16*s)} {f(y+6*s)}Z", c) + S(ed(x, y + 4 * s, 9 * s, 14 * s), c) + S(cd(x, y - 8 * s, 6 * s), C) + S(f"M{f(x-6*s)} {f(y+16*s)}H{f(x+6*s)}L{f(x+8*s)} {f(y+24*s)}H{f(x-8*s)}Z", c)


def toad_(x, y, s=1):
    c = "#9A8B4E"
    return S(ed(x, y - 14 * s, 26 * s, 16 * s), c) + S(cd(x - 12 * s, y - 28 * s, 7 * s), c) + S(cd(x + 12 * s, y - 28 * s, 7 * s), c) + dot(x - 12 * s, y - 29 * s, 2.5 * s) + dot(x + 12 * s, y - 29 * s, 2.5 * s) + ln(f"M{f(x-12*s)} {f(y-14*s)}q12 6 24 0", 2) + "".join(dot(x + a * s, y + b * s, 2 * s, "#6E6236") for a, b in [(-16, -8), (14, -6), (0, -4), (20, -14)])


def walrus_(x, y, s=1):
    o = seal_(x, y, s).replace("#8C939F", "#A07A5E")
    return o + ln(f"M{f(x-24*s)} {f(y-28*s)}v{f(16*s)}M{f(x-16*s)} {f(y-28*s)}v{f(16*s)}", 3.5 * s, C) + ln(f"M{f(x-28*s)} {f(y-30*s)}h-6M{f(x-12*s)} {f(y-30*s)}h6", 1.5)


def crow_(x, y, s=1):
    return bird(x, y, s, "#2E3036")


def hummingbird_(x, y, s=1):
    return S(ed(x, y, 12 * s, 7 * s), "#3DAA8A") + S(f"M{f(x-4*s)} {f(y-4*s)}L{f(x-14*s)} {f(y-24*s)}L{f(x+4*s)} {f(y-6*s)}Z", "#9CC8F0") + S(cd(x + 12 * s, y - 4 * s, 6 * s), "#3DAA8A") + ln(f"M{f(x+18*s)} {f(y-4*s)}h{f(18*s)}", 2) + dot(x + 13 * s, y - 6 * s, 1.3 * s) + S(f"M{f(x-12*s)} {f(y)}l-10 4l2 -8Z", "#2E8A6A")


def icicles_(x0, x1, y):
    return "".join(S(f"M{x-5} {y}L{x} {y+18+(x*7)%22}L{x+5} {y}Z", "#DDEFFF", 2) for x in range(int(x0), int(x1), 14))


def haystack_(x, y, s=1):
    return S(f"M{f(x-50*s)} {f(y)}Q{f(x-50*s)} {f(y-70*s)} {f(x)} {f(y-74*s)}Q{f(x+50*s)} {f(y-70*s)} {f(x+50*s)} {f(y)}Z", "#E8C547") + "".join(ln(f"M{f(x+a*s)} {f(y-b*s)}l{f(6*s)} {f(-8*s)}", 2, "#C9A030") for a, b in [(-30, 20), (-10, 40), (14, 26), (30, 50), (-20, 56)])


def scarecrow_(x, y, s=1):
    return ln(f"M{f(x)} {f(y)}V{f(y-80*s)}M{f(x-40*s)} {f(y-60*s)}H{f(x+40*s)}", 5, "#8B5A3C") + shirt(x, y - 50 * s, .7 * s, "#C4553A") + S(cd(x, y - 86 * s, 14 * s), "#E8D7B5") + dot(x - 5 * s, y - 88 * s, 2 * s) + dot(x + 5 * s, y - 88 * s, 2 * s) + ln(f"M{f(x-5*s)} {f(y-80*s)}q5 4 10 0", 1.5) + hat(x, y - 98 * s, .45 * s, "#C9A030")


def magnifier_(x, y, s=1, inner=""):
    return ln(f"M{f(x+20*s)} {f(y+20*s)}l{f(26*s)} {f(26*s)}", 7 * s, "#8B5A3C") + f'<circle cx="{f(x)}" cy="{f(y)}" r="{f(26*s)}" fill="#EAF6FF" stroke="{B}" stroke-width="5"/>' + inner


def wcan_(x, y, s=1, col=G):
    return S(rd(x - 24 * s, y - 34 * s, 48 * s, 34 * s, 6), col) + ln(f"M{f(x+22*s)} {f(y-24*s)}L{f(x+52*s)} {f(y-46*s)}", 6, col) + S(f"M{f(x+48*s)} {f(y-52*s)}l{f(12*s)} {f(-4*s)}l{f(-4*s)} {f(12*s)}Z", col) + ln(f"M{f(x-24*s)} {f(y-26*s)}q{f(-16*s)} {f(8*s)} 0 {f(20*s)}", 4, col)


def brush_(x, y, s=1, rot=0, tip=RED):
    return f'<g transform="rotate({rot} {f(x)} {f(y)})">' + S(rd(x - 3 * s, y - 40 * s, 6 * s, 34 * s, 3), "#C68B59") + S(rd(x - 4 * s, y - 8 * s, 8 * s, 6 * s, 1), "#C9CED8") + S(f"M{f(x-4*s)} {f(y-2*s)}Q{f(x)} {f(y+14*s)} {f(x+4*s)} {f(y-2*s)}Z", tip) + "</g>"


def crayon_(x, y, s=1, col=RED, rot=0):
    return f'<g transform="rotate({rot} {f(x)} {f(y)})">' + S(rd(x - 4 * s, y - 20 * s, 8 * s, 30 * s, 1), col) + S(f"M{f(x-4*s)} {f(y+10*s)}L{f(x)} {f(y+18*s)}L{f(x+4*s)} {f(y+10*s)}Z", col) + ln(f"M{f(x-4*s)} {f(y-12*s)}h{f(8*s)}", 1.5, C) + "</g>"


def marble_(x, y, r=7, col=BLUE):
    return S(cd(x, y, r), col) + ln(f"M{f(x-r*.5)} {f(y)}q{f(r*.4)} {f(-r*.6)} {f(r)} 0", 1.5, C)


def stapler_(x, y, s=1):
    return S(rd(x - 40 * s, y - 10 * s, 80 * s, 10 * s, 3), "#3A4256") + S(f"M{f(x-40*s)} {f(y-12*s)}Q{f(x-40*s)} {f(y-26*s)} {f(x-20*s)} {f(y-26*s)}H{f(x+40*s)}V{f(y-14*s)}H{f(x-30*s)}Z", RED)


@sc("juggler")
def _(): return fig(0, GROUND, 1.1, "up", pick(RED, Y), "smile") + "".join(ball(math.cos(a) * 46, -60 + math.sin(a) * 36, 8, c) for a, c in zip([3.4, 3.9, 4.7, 5.5, 6.0], [RED, Y, BLUE, G, O]))
@sc("acrobat")
def _(): return ln("M-174 -40H174", 2) + ln("M-150 -40V70M150 -40V70", 5, "#9AA1B0") + fig(0, -40, .8, "up", pick(P, Y), "smile") + ln("M-60 -70H60", 3, "#C68B59") + "".join(fig(x, GROUND, .45, "up", c, "open") for x, c in [(-90, O), (-60, G), (70, BLUE), (100, RED)])
@sc("conductor")
def _(): return fig(-20, GROUND, 1.1, "point", "#2E3650", "smile") + baton_(20, -24, 1, -30) + "".join(txt(x, y, "♪", 20, BLUE) for x, y in [(70, -70), (100, -40), (60, -20)]) + "".join(fig(x, GROUND, .45, "hold", c, "smile", flip=True) for x, c in [(80, B), (120, B), (150, B)])
@sc("barber")
def _(): return S(rd(-60, 0, 70, 10, 2), "#3A4256") + ln("M-25 10V70", 6, "#9AA1B0") + fig(-25, 10, .8, "sit", C, "smile") + S("M-50 -30Q-25 -10 0 -30L6 30H-56Z", "#F4F4F4") + fig(60, GROUND, 1, "hold", pick(BLUE, G), "smile", flip=True) + scissors_(10, -50, .6) + "".join(ln(f"M{x} {y}l2 4", 2, B) for x, y in [(-20, 20), (-30, 40), (-10, 50)])
@sc("tailor")
def _(): return fig(-50, GROUND, 1.1, "wave", pick(BLUE, G), "smile") + fig(60, GROUND, 1, "hold", pick(P, O), "smile", pick(O, B), flip=True) + ln("M-30 -40Q0 -30 34 -10", 4, Y) + "".join(ln(f"M{-30+i*8} {-40+i*3}v4", 1.5) for i in range(8))
@sc("fisherman")
def _(): return S(rd(-174, 30, 348, 40, 0), "#5E9ED6") + S(rd(-140, 10, 80, 20, 0), "#8B5A3C") + fig(-110, 10, .8, "hold", pick(Y, O), "smile") + hat(-110, -50, .4, "#4CAF7A") + ln("M-80 -30Q0 -110 40 -40", 3, "#8B5A3C") + ln("M40 -40V-10", 1.5) + fish(40, 0, 1.2, "#5E9ED6")
@sc("beekeeper")
def _(): return fig(-20, GROUND, 1.1, "hold", "#F4F4F4", "smile") + S("M-40 -50Q-20 -90 0 -50Z", "#F4F4F4") + f'<rect x="-40" y="-50" width="40" height="34" fill="#E4E6F0" opacity=".6"/>' + honeycomb_(10, -20, 1.2) + bee_(70, -60, .8) + bee_(100, -30, .7) + S(rd(80, 20, 50, 50, 4), "#F3C64A")
@sc("goalkeeper")
def _(): return S(rd(-174, 40, 348, 30, 0), "#7BC67E") + goal_(-60, GROUND, 1.3) + fig(0, GROUND, 1, "up", pick(Y, O), "open") + ball(0, -50, 12, C) + "".join(S(cd(x, -50, 6), "#9AA1B0") for x in (-18, 18))
@sc("eyelash")
def _(): return bigface(0, -10, 1.6, "smile", pick(O, B)) + "".join(ln(f"M{x} -13l{d} -7", 2.5) for x, d in [(-22, -4), (-17, -1), (-12, 2), (10, -2), (15, 1), (20, 4)])
@sc("palm")
def _(): return S("M-40 70V-10Q-40 -40 -24 -40V-80Q-24 -90 -16 -90Q-8 -90 -8 -80V-40H-4V-90Q-4 -100 4 -100Q12 -100 12 -90V-40H16V-84Q16 -94 24 -94Q32 -94 32 -84V-30H36V-60Q36 -70 44 -70Q52 -70 52 -60V0Q52 40 20 70Z", "#FFE3C8") + ln("M-20 0q20 10 50 -6M-10 20q16 6 34 0", 2, "#3D6AE0") + pencil_(90, 0, .8, -40)
@sc("wrinkle")
def _(): return bigface(0, -10, 1.6, "smile", "#D7DCE4") + ln("M-34 -20l-8 -4M-34 -14l-9 0M34 -20l8 -4M34 -14l9 0M-14 -52q14 -6 28 0M-10 -44q10 -4 20 0", 2, "#C9A08A")
@sc("freckle")
def _(): return bigface(0, -10, 1.6, "smile", "#C4553A") + "".join(dot(x, y, 2.2, "#C68B59") for x, y in [(-18, -6), (-12, -2), (-22, 0), (18, -6), (12, -2), (22, 0), (-4, -8), (4, -8)])
@sc("faucet")
def _(): return S(rd(-90, 20, 180, 50, 4), C) + faucet_(10, -30, 1.6) + "".join(drop(10, y, 4, "#5E9ED6") for y in (0, 14)) + fig(130, GROUND, .8, "point", pick(G, O), "open", flip=True)
@sc("doormat")
def _(): return S(rd(-60, -110, 120, 150, 2), "#B5794A") + S(cd(40, -40, 5), Y) + S(rd(-70, 50, 140, 16, 4), "#C9A06B") + "".join(ln(f"M{x} 52v12", 1.5, "#8B6A3F") for x in range(-64, 70, 8)) + fig(0, GROUND - 4, .6, "walk", pick(BLUE, O), "smile", kid=True)
@sc("dishwasher")
def _(): return S(rd(-174, -10, 348, 10, 0), "#C68B59") + dishwasher_(-10, GROUND - 10, 1.2) + fig(100, GROUND, .9, "give", pick(P, G), "smile", pick(O, B), flip=True) + S(ed(60, 10, 14, 4), C)
@sc("washing machine")
def _(): return washer_(0, GROUND, 1.4) + ln("M-80 -60q-8 8 0 16M80 -60q8 8 0 16", 2.5) + "".join(ln(f"M{x} 70l-4 -6", 2) for x in (-60, -50, 50, 60))
@sc("fireplace")
def _(): return fireplace_(0, GROUND, 1.1) + fig(-120, GROUND, .8, "sit", pick(O, Y), "smile") + fig(120, GROUND, .8, "sit", pick(BLUE, G), "smile", flip=True) + "".join(S(rd(x, -110, 14, 16, 2), c) for x, c in [(-50, RED), (30, G)])
@sc("bookshelf")
def _(): return books_shelf(0, GROUND, 2) + fig(120, GROUND, .8, "point", pick(Y, O), "smile", kid=True, flip=True)
@sc("quilt")
def _(): return quilt_(0, -40, 1.6) + fig(-140, GROUND, .8, "give", pick(P, LAV), "smile", "#D7DCE4")
@sc("lid")
def _(): return ln("M-60 70V60H60V70", 6, "#3A4256") + pot_(0, 56, 1.4) + S(ed(0, -6, 46, 8), "#5A6178") + S(rd(-8, -22, 16, 12, 4), "#3A4256") + arrow(0, -70, 0, -40, RED, 3)
@sc("jug")
def _(): return put("table", 0, GROUND - 40, .8) + jug_(0, 30, 1.4) + cup(50, 26, .5, C)
@sc("croissant")
def _(): return plate(0, 50, 1.6) + croissant_(0, 30, 1.4) + cup(90, 40, .6) + put("morning", -110, -70, .3)
@sc("bagel")
def _(): return plate(0, 50, 1.6) + bagel_(0, 30, 1.6) + knife(80, 0, .8, 30) + fig(-130, GROUND, .8, "hold", pick(P, O), "smile", pick(O, B))
@sc("kiwi")
def _(): return S(rd(-100, 40, 200, 26, 4), "#D9A66B") + kiwi_(-30, 14, 1.4) + kiwi_(30, 14, 1.4) + knife(90, -20, .8, 30)
@sc("apricot")
def _(): return tree(0, GROUND - 60, 1.4).replace(G, "#6FBF73") + "".join(apricot_(x, y, 1) for x, y in [(-30, -90), (20, -100), (40, -70), (-10, -60), (0, -110)]) + "".join(apricot_(x, 64, 1) for x in (-80, -60))
@sc("raisin")
def _(): return raisin_bread(0, 20, 2.4) + knife(100, -20, .8, 30)
@sc("pickle")
def _(): return S("M-80 10H80L70 40H-70Z", "#E8B86B") + S(rd(-80, -4, 160, 12, 4), "#7BC67E") + pickle_(0, -14, 1, 0) + S("M-80 -14Q0 -60 80 -14Z", "#E8B86B") + jar_(110, GROUND, .8) + "".join(pickle_(110, y, .4, 90) for y in (30, 46))
@sc("stew")
def _(): return ln("M-80 70V60H80V70", 6, "#3A4256") + pot_(0, 56, 1.6, "#C4553A") + S(ed(0, 4, 54, 10), "#8B4A2B") + "".join(S(cd(x, y, 6), c) for x, y, c in [(-20, 2, O), (10, 6, "#E8B86B"), (26, 0, O)]) + "".join(ln(f"M{x} -20q-6 -10 0 -20", 2, "#9AA1B0") for x in (-20, 0, 20)) + fig(-130, GROUND, .8, "give", pick(P, O), "smile", pick(O, B))
@sc("ice cube")
def _(): return glass_(0, 60, 2.4, "#F7A84A") + "".join(ice_(x, y, 1.3) for x, y in [(-8, -10), (10, -20), (2, -32)]) + "".join(ice_(x, y, 1.2) for x, y in [(70, -60), (90, -40)]) + arrow(80, -20, 40, -14, RED, 2)
@sc("marshmallow")
def _(): return f'<rect x="-174" y="-131" width="348" height="201" fill="#2E3650"/>' + campfire_(0, 60, 1.2) + fig(-110, GROUND, .9, "hold", pick(O, Y), "smile") + ln("M-80 -4L0 -30", 2.5, "#8B5A3C") + marsh_(0, -30, 1.2, True) + fig(110, GROUND, .9, "hold", pick(BLUE, G), "smile", flip=True) + ln("M80 -4L30 -20", 2.5, "#8B5A3C") + marsh_(28, -20, 1.2)
@sc("ginger")
def _(): return cup(10, 40, 1.4) + "".join(ln(f"M{x} -30q-6 -10 0 -20", 2, "#9AA1B0") for x in (0, 20)) + ginger_(-90, 40, 1.4) + fig(110, GROUND, .8, "hold", pick(P, O), "smile", pick(O, B), flip=True) + "".join(snowflake(x, y, 6) for x, y in [(-130, -80), (120, -90)])
@sc("chick")
def _(): return S(f"M-50 50Q-50 0 -20 0Q10 0 10 50Z", "#F4EBDD") + S(f"M-50 50L-40 40L-30 50L-20 40L-10 50L0 40L10 50V60H-50Z", "#F4EBDD") + chick_(40, GROUND - 6, 2) + ln("M-46 6l8 -8l8 6l8 -10l8 8l8 -4", 2)
@sc("duckling")
def _(): return pond(0, 60, 150, 12) + duck_(-80, GROUND - 2, 1.2) + "".join(chick_(x, GROUND - 2, 1) for x in (-10, 30, 70))
@sc("piglet")
def _(): return S(ed(0, 60, 120, 14), "#8B6A4A") + pig(-60, GROUND, .9) + pig(40, GROUND, .55) + "".join(S(cd(x, y, 4), "#8B6A4A") for x, y in [(70, 30), (20, 20), (80, 10)])
@sc("pony")
def _(): return S(f"M-174 {GROUND}V40Q0 30 174 40V{GROUND}Z", "#9EC79F") + horse(-10, GROUND, .8, "#C9A06B") + fig(-2, GROUND - 40, .5, "hold", pick(P, Y), "smile", pick(O, B), kid=True)
@sc("mole")
def _(): return S(rd(-174, 40, 348, 30, 0), "#8B5A3C") + S(f"M-40 44Q0 10 40 44Z", "#6E4A30") + mole_(0, 30, 1.6) + "".join(S(cd(x, y, 4), "#6E4A30") for x, y in [(-50, 30), (50, 28), (-60, 40)]) + tree(110, GROUND - 60, .6)
@sc("hawk")
def _(): return S(rd(-174, -131, 348, 201, 0), "#DDEFFF") + hawk_(0, -50, 1.6) + put("mountain", -100, 40, .45) + cloud(100, -80, .6)
@sc("toad")
def _(): return S(f"M-80 -40Q0 -100 80 -40Q20 -30 -80 -40Z", "#4CAF7A") + ln("M60 -40Q90 0 90 70", 3, "#2F8F4E") + toad_(0, 60, 1.8)
@sc("walrus")
def _(): return f'<rect x="-174" y="-131" width="348" height="201" fill="#DDEFFF"/>' + S("M-174 70V30Q0 10 174 30V70Z", C) + walrus_(0, 40, 1.6)
@sc("crow")
def _(): return ln("M-174 30H174M-174 50H174", 3, "#8B5A3C") + "".join(ln(f"M{x} 20V70", 6, "#8B5A3C") for x in range(-150, 170, 50)) + crow_(0, 10, 1.6)
@sc("hummingbird")
def _(): return ln("M60 70V-10", 3, G) + S("M60 -10Q40 -50 70 -60Q90 -40 60 -10Z", RED) + S("M60 -10Q50 -40 66 -48Z", "#B23A3F") + hummingbird_(-10, -40, 1.6)
@sc("stream")
def _(): return S(f"M-174 70V-20H174V70Z", "#9EC79F") + S("M-40 -131Q-60 -40 -10 0Q40 40 10 70H70Q90 30 40 -10Q0 -50 20 -131Z", "#9CC8F0") + "".join(S(ed(x, y, 8, 5), "#9AA1B0") for x, y in [(-6, 20), (20, 30), (34, 16)]) + fig(-60, 40, .6, "walk", pick(O, Y), "smile", kid=True) + fig(-100, 40, .6, "walk", pick(BLUE, G), "smile", kid=True)
@sc("meadow")
def _(): return S(f"M-174 {GROUND}V0Q-60 -30 0 -10Q80 -30 174 0V{GROUND}Z", "#9EC79F") + "".join(S(cd(x, y, 5), c) + S(cd(x, y, 2), Y, 1) for x, y, c in [(-140, 20, RED), (-100, 40, C), (-60, 10, P), (-20, 50, LAV), (20, 20, RED), (60, 50, C), (100, 30, P), (140, 50, LAV), (-120, 60, Y), (80, 0, C)]) + sun_(110, -90, 18) + butterfly_(-40, -50, .6)
@sc("pier")
def _(): return S(rd(-174, 0, 348, 70, 0), "#5E9ED6") + S(rd(-174, -10, 260, 12, 0), "#C68B59") + "".join(ln(f"M{x} 2V60", 5, "#8B5A3C") for x in range(-160, 90, 40)) + fig(70, -10, .6, "walk", pick(O, P), "smile", pick(O, B)) + fig(40, -10, .6, "walk", pick(BLUE, G), "smile") + sun_(130, -80, 16)
@sc("icicle")
def _(): return S("M-150 -60L0 -120L150 -60Z", "#C4553A") + S(rd(-130, -60, 260, 130, 0), "#E8D7B5") + S(rd(-150, -64, 300, 8, 0), C) + icicles_(-140, 150, -56) + S(rd(-30, 10, 60, 60, 2), "#8B5A3C") + "".join(snowflake(x, y, 6) for x, y in [(-160, -110), (150, -100)])
@sc("haystack")
def _(): return S(f"M-174 {GROUND}V40Q0 30 174 40V{GROUND}Z", "#C9D98A") + haystack_(0, GROUND, 1.6) + fig(-30, 10, .55, "up", pick(Y, RED), "open", kid=True) + fig(40, 0, .55, "up", pick(BLUE, G), "open", kid=True, flip=True) + "".join(ln(f"M{x} {y}l4 -6", 2, "#C9A030") for x, y in [(-60, -50), (70, -60), (-80, -20)])
@sc("scarecrow")
def _(): return S(f"M-174 {GROUND}V30H174V{GROUND}Z", "#C9A06B") + "".join(ln(f"M{x} 30v-14", 2, G) for x in range(-160, 170, 20)) + scarecrow_(0, GROUND, 1.2) + bird(100, -60, .7, "#2E3036", True)
@sc("magnifying glass")
def _(): return S(rd(-174, 50, 348, 20, 0), "#C9A06B") + fig(-110, GROUND, .9, "hold", pick(G, O), "open", kid=True) + magnifier_(10, 10, 1.6, ant_(10, 16, 1.6)) + ant_(60, 60, .8)
@sc("watering can")
def _(): return fig(-90, GROUND, 1, "hold", pick(P, Y), "smile", pick(O, B)) + wcan_(-40, 10, 1, G) + "".join(drop(x, y, 4, "#5E9ED6") for x, y in [(24, -20), (30, -6), (20, 4)]) + "".join(ln(f"M{x} 70V30", 3, G) + S(cd(x, 24, 9), c) + S(cd(x, 24, 3), Y) for x, c in [(30, RED), (70, P), (110, LAV)])
@sc("paintbrush")
def _(): return S(rd(-50, 10, 100, 60, 6), "#C9CED8") + S(rd(-40, 20, 80, 40, 4), "#9CC8F0") + brush_(0, 0, 1.6, 20, BLUE) + faucet_(20, -60, 1) + drop(20, -30, 4, "#5E9ED6")
@sc("crayon")
def _(): return S(rd(-90, -60, 140, 120, 3), C) + S("M-60 30L-30 -20L0 30Z", Y) + S(cd(10, -30, 14), RED) + ln("M-80 40H40", 4, G) + "".join(crayon_(x, 50, 1.4, c, r) for x, c, r in [(70, RED, 20), (90, BLUE, -10), (110, Y, 30)]) + fig(140, GROUND, .6, "hold", pick(G, O), "smile", kid=True, flip=True)
@sc("chalk")
def _(): return S(rd(-174, 20, 348, 50, 0), "#9AA1B0") + ln("M-120 60L-90 30L-60 60M-30 50a16 16 0 1 0 0.1 0M30 60l20 -30l20 30", 3, C) + S(f"M70 30l10 -6l4 8l-10 6Z", C) + fig(110, GROUND, .8, "hold", pick(P, Y), "smile", pick(O, B), kid=True, flip=True)
@sc("marble")
def _(): return S(rd(-174, 40, 348, 30, 0), "#C68B59") + "".join(marble_(x, 56, 7, c) for x, c in [(-60, BLUE), (-20, RED), (20, G), (60, Y), (100, LAV)]) + lines_fast(-110, 56, 2, 20, 8)
@sc("stapler")
def _(): return stapler_(20, 40, 1.6) + fig(-110, GROUND, .9, "point", pick(BLUE, G), "open") + bubble(-60, -90, "?", 18)
@sc("bandage")
def _(): return fig(-40, GROUND, 1, "stand", pick(Y, O), "sad", kid=True) + S(rd(-40, 46, 14, 10, 3), "#F2C79A") + fig(60, GROUND, 1, "give", C, "smile", pick(O, B), flip=True) + S(rd(36, -22, 8, 14, 2), RED)
@sc("tug")
def _(): return put("dog", -80, 0, .5) + ln("M-50 20H60", 5, "#C68B59") + fig(90, GROUND, 1, "hold", pick(G, O), "open", flip=True) + lines_fast(-120, 20, 2, 20, 10)
@sc("swat")
def _(): return fig(-40, GROUND, 1.1, "wave", pick(RED, O), "open") + S(rd(-30, -100, 26, 30, 2), "#9AA1B0") + mosquito_(20, -70, 1.2).replace("#DDEFFF", "#E4E6F0") + ln("M0 -90l10 -8M4 -76h12", 2.5, RED)
@sc("squash")
def _(): return S(rd(-50, -60, 100, 120, 10), "#5E9ED6") + S(f"M-36 20Q0 10 36 20V30Q0 24 -36 30Z", "#E8B86B") + ln("M-36 22H36", 3, G) + fig(110, GROUND, .8, "stand", pick(P, O), "sad", flip=True)
@sc("crumple")
def _(): return fig(-40, GROUND, 1.1, "hold", pick(BLUE, G), "sad") + S(blob(4, -6, 14, random.Random(41), .35), C) + ln("M-2 -10l8 6l-6 4", 1.5, "#9AA1B0") + "".join(S(blob(x, 60, 9, random.Random(x + 40), .35), C) for x in (60, 90, 120))
@sc("wring")
def _(): return fig(0, GROUND, 1.1, "hold", pick(P, Y), "smile", pick(O, B)) + f'<g transform="rotate(-10 26 -6)">' + S(rd(10, -14, 40, 16, 4), "#5EA4C9") + ln("M14 -14l8 16M24 -14l8 16M34 -14l8 16", 2, "#2F7FAF") + "</g>" + "".join(drop(x, y, 4, "#5E9ED6") for x, y in [(30, 20), (26, 40), (36, 34)])
@sc("mend")
def _(): return fig(-20, GROUND - 4, 1, "sit", pick(LAV, P), "smile", "#D7DCE4") + sock_(30, 34, 1) + ln("M30 24l16 -16", 1.5) + S(cd(48, 6, 2), "#9AA1B0") + ln("M30 24q-8 14 -24 8", 1.5, RED)
@sc("trace")
def _(): return S(rd(-90, -80, 160, 140, 4), C) + txt(-10, 20, "A", 110, "#C9CED8", 900, "sans-serif").replace(f'fill="#C9CED8"', 'fill="none" stroke="#9AA1B0" stroke-width="3" stroke-dasharray="6 6"') + fig(120, GROUND, .9, "point", pick(G, O), "smile", kid=True, flip=True)
@sc("doodle")
def _(): return S(rd(-80, -80, 140, 140, 4), C) + ln("M-60 -40q20 -20 40 0t40 0M-50 0a14 14 0 1 0 0.1 0M0 20l10 -16l10 16l10 -16", 3, BLUE) + star(40, -10, 10, "none", 3) + pencil_(80, 30, .8, -40)
@sc("scribble")
def _(): return S(rd(-174, -131, 348, 201, 0), "#FFF8E8") + ln("M-120 -60q30 40 60 -10t50 20t40 -30q-30 60 -110 40t70 -40", 4, RED) + ln("M-100 0q20 30 50 0t60 10", 4, BLUE) + fig(90, GROUND, .55, "up", pick(Y, O), "smile", kid=True) + crayon_(120, -20, 1.2, RED, 30)
@sc("weed")
def _(): return S(rd(-174, 30, 348, 40, 0), "#8B5A3C") + "".join(ln(f"M{x} 30l-6 -16M{x} 30l6 -18M{x} 30v-20", 2, "#7BC67E") for x in (-120, -60, 40, 100)) + fig(-20, GROUND - 4, 1, "sit", pick(G, O), "smile") + ln("M10 0l10 -20M14 0l-2 -22", 2, "#7BC67E") + basket_(80, GROUND, .7)
@sc("prune")
def _(): return tree(30, GROUND - 60, 1.3) + ladder_(-30, GROUND, 110, .9) + fig(-40, -20, .8, "hold", pick(BLUE, G), "smile") + ln("M-14 -60l20 -8M-14 -58l20 4", 4, "#9AA1B0") + "".join(S(f"M{x} 60q8 -8 16 0q-8 6 -16 0Z", G) for x in (60, 90))
@sc("roast")
def _(): return f'<rect x="-174" y="-131" width="348" height="201" fill="#3A3460"/>' + campfire_(0, 60, 1.3) + "".join(S(ed(x, 50, 12, 6), "#8B4A7A") for x in (-30, 34)) + fig(-110, GROUND, .9, "sit", pick(O, Y), "smile") + ln("M-80 30L-40 50", 3, "#8B5A3C")
@sc("simmer")
def _(): return ln("M-80 70V60H80V70", 6, "#3A4256") + S(rd(-30, 60, 60, 4, 1), "#5E9ED6") + pot_(0, 56, 1.6, "#C4553A") + S(ed(0, 4, 54, 10), "#F7A84A") + "".join(f'<circle cx="{x}" cy="{y}" r="3" fill="none" stroke="{B}" stroke-width="1.5"/>' for x, y in [(-20, 2), (8, 6), (24, 0)]) + wall_clock(100, -80, .6)
@sc("slurp")
def _(): return fig(-20, GROUND, 1.1, "hold", pick(O, BLUE), "open") + bowl(20, 0, .8, C) + ln("M2 -16q4 -10 0 -20M8 -14q4 -12 0 -22", 3, "#F3C64A") + ln("M40 -40l12 -6M42 -28h14", 2.5, RED)
@sc("munch")
def _(): return rabbit(-20, GROUND, 1.6) + S(blob(30, 40, 22, random.Random(31), .25), "#9BD27F") + ln("M40 -40l10 -6M44 -28h12M40 -16l10 6", 2.5)
@sc("hiccup")
def _(): return fig(0, GROUND, 1.1, "stand", pick(G, Y), "open") + txt(50, -60, "!", 24, RED) + "".join(f'<circle cx="{x}" cy="{y}" r="5" fill="none" stroke="{B}" stroke-width="2"/>' for x, y in [(30, -40), (44, -50)]) + glass_(100, 60, 1.6)
@sc("blush")
def _(): return fig(-50, GROUND, 1.1, "stand", pick(P, LAV), "smile", pick(O, B)) + S(ed(-60, -14, 5, 3), "#F48C9B") + S(ed(-40, -14, 5, 3), "#F48C9B") + fig(50, GROUND, 1.1, "stand", pick(BLUE, G), "smile", flip=True) + heart(0, -80, .5)
@sc("pout")
def _(): return fig(0, GROUND, 1.1, "stand", pick(P, Y), "sad", pick(O, B), kid=True) + S(ed(0, -10, 5, 4), "#F48C9B") + ln("M-24 -44l10 4M24 -44l-10 4", 3) + ln("M30 -70q4 -8 10 0q4 -8 10 0", 2)
@sc("grin")
def _(): return bigface(0, -10, 1.6, "smile") + S("M-24 -4Q0 30 24 -4Z", C) + ln("M-24 -4H24", 2)
@sc("sob")
def _(): return S(rd(80, -131, 94, 201, 0), "#C9CED8") + fig(110, GROUND, .8, "sit", pick(BLUE, O), "sad", kid=True, flip=True) + drop(100, -10, 4, "#5E9ED6") + drop(118, -10, 4, "#5E9ED6") + fig(-60, GROUND, .9, "stand", pick(P, G), "open", pick(O, B))
@sc("chuckle")
def _(): return sofa(0, GROUND, 1.4) + fig(0, GROUND - 2, 1, "sit", pick(G, O), "smile", "#D7DCE4") + ln("M40 -40q8 -6 4 -14M50 -30q10 -4 10 -14", 2.5)
@sc("nudge")
def _(): return fig(-30, GROUND, 1.1, "stand", pick(P, LAV), "smile", pick(O, B)) + ln("M-12 -2L8 -6", 6, "#FFE3C8") + fig(30, GROUND, 1.1, "stand", pick(BLUE, G), "open", flip=True) + ln("M10 -20l10 -8M8 -8h12", 2, RED)
@sc("unfold")
def _(): return fig(-80, GROUND, 1, "hold", pick(O, G), "smile") + S("M-50 -30H70V40H-50Z", "#F4EBDD") + ln("M-10 -30V40M30 -30V40", 1.5, "#C9B48A") + ln("M-40 20Q-10 -10 20 10T60 -10", 3, "#5E9ED6") + S(cd(50, 20, 5), RED) + S(blob(-30, -10, 10, random.Random(2), .3), "#9EC79F")
@sc("perch")
def _(): return ln("M-174 0Q-40 -10 60 10", 8, "#8B5A3C") + S(blob(70, 0, 30, random.Random(17), .2), G) + bird(-20, -10, 1.6, BLUE)
@sc("hover")
def _(): return tower_(-40, GROUND, 80, 100, "#7B8FC6") + S(ed(-40, -70, 40, 16), RED) + S(rd(-30, -86, 40, 10, 4), "#9CC8F0") + ln("M-110 -96H30M-40 -86V-96", 3) + ln("M0 -70h40l6 -10", 4, RED) + "".join(ln(f"M{x} -40l-4 10", 2, "#9AA1B0") for x in (-60, -40, -20))
@sc("frizzy")
def _(): return bigface(0, -10, 1.6, "sad", "#5E3B22") + "".join(ln(f"M{math.cos(a)*44:.0f} {-34+math.sin(a)*40:.0f}l{math.cos(a)*10:.0f} {math.sin(a)*10:.0f}l{math.cos(a+1)*6:.0f} {math.sin(a+1)*6:.0f}", 4, "#5E3B22") for a in [3.0 + i * .35 for i in range(10)]) + "".join(drop(x, y, 4, "#5E9ED6") for x, y in [(-110, -60), (100, -80), (120, -20)])
@sc("glossy")
def _(): return horse(0, GROUND, 1.5, "#7A3E22") + "".join(sparkle(x, y, 7, C) for x, y in [(-20, -40), (20, -50), (60, -90)]) + ln("M-30 -48q20 -6 40 0", 3, "#B5652A")
@sc("lopsided")
def _(): return plate(0, 50, 1.8) + f'<g transform="rotate(-12 0 40)">' + S(rd(-40, 0, 80, 40, 4), "#F8D7E3") + S(rd(-30, -30, 60, 30, 4), "#F8D7E3") + S(cd(0, -36, 6), RED) + "</g>" + txt(80, -40, "!", 22, RED)
@sc("speckled")
def _(): return S(ed(0, 50, 60, 16), "#C9A06B") + "".join(S(ed(x, 30, 14, 18), "#DDEFF0") + "".join(dot(x + a, 30 + b, 1.8, "#7A5A3A") for a, b in [(-6, -8), (4, -4), (-2, 6), (6, 8), (0, -12)]) for x in (-30, 0, 30)) + bird(60, -40, 1, "#8B6A4A")
@sc("transparent")
def _(): return S(rd(-174, -131, 348, 201, 0), "#E6F5EC") + tree(0, GROUND - 60, 1) + f'<rect x="-70" y="-90" width="140" height="150" fill="#EAF6FF" fill-opacity=".35" stroke="{B}" stroke-width="4"/>' + ln("M-50 -70l30 -10M-40 -50l20 -8", 3, C)
@sc("blank")
def _(): return S(rd(-60, -90, 120, 160, 2), C) + pencil_(80, 20, 1, -40) + fig(-120, GROUND, .8, "point", pick(G, O), "smile", kid=True)
@sc("deserted")
def _(): return S("M-174 0H174V-131H-174Z", "#DDEFFF") + sea(-174, 174, 0) + S("M-174 30H174V70H-174Z", "#F4DCA8") + umbrella(80, 30, .6, "#C9CED8") + "".join(snowflake(x, y, 6) for x, y in [(-120, -80), (40, -100), (130, -60)])
@sc("moonlit")
def _(): return f'<rect x="-174" y="-131" width="348" height="201" fill="#2E3650"/>' + S(cd(100, -80, 24), "#FFF3B0") + S("M-174 70V40Q0 20 174 40V70Z", "#3A5A80") + S("M-30 70L0 20H20L60 70Z", "#C9CED8") + tree(-120, GROUND - 60, .7).replace(G, "#2E5A44") + fig(10, 40, .5, "walk", pick(O, Y), "smile") + fig(30, 40, .5, "walk", pick(BLUE, P), "smile")
@sc("stuffed")
def _(): return put("table", 0, GROUND - 40, .8) + "".join(plate(x, 26, .6) for x in (-40, 0, 40)) + fig(-120, GROUND, 1, "stand", pick(O, G), "sleepy") + S(ed(-120, 4, 18, 14), pick(O, G)) + ln("M-90 -30q8 -6 0 -12", 2)
@sc("teary")
def _(): return sofa(0, GROUND, 1.4) + fig(0, GROUND - 2, 1, "sit", pick(P, LAV), "sad", pick(O, B)) + drop(-6, -10, 3, "#5E9ED6") + drop(8, -10, 3, "#5E9ED6")
@sc("upright")
def _(): return put("chair", 0, 20, .9) + fig(-6, GROUND - 14, 1, "sit", pick(BLUE, G), "smile", kid=True) + arrow(-70, 40, -70, -70, RED, 3)
@sc("torn")
def _(): return S("M-50 -70H50L60 70H16L0 -10L-16 70H-60Z", "#3D6AE0") + ln("M-50 -60H50", 3, "#2F4A86") + S("M-50 20l14 -4l2 10l-14 2Z", "#FFE3C8") + ln("M-52 18l6 -4l4 4l6 -4M-52 30l6 2l6 -2l4 2", 2, C)
@sc("bent")
def _(): return S(rd(-174, 40, 348, 30, 0), "#E8D7B5") + ln("M-20 50L10 0L60 -20", 5, "#9AA1B0") + ln("M60 -20l14 -12M60 -20l16 -6M60 -20l16 0", 3, "#9AA1B0") + fork_(-110, -20, 1, 0) + txt(100, -60, "?", 22)
@sc("knotted")
def _(): return ln("M-160 0Q-80 -10 -30 0", 6, "#C68B59") + S(cd(-10, 0, 18), "#C68B59") + ln("M-24 -8q14 20 28 0M-22 8q14 -18 28 0", 2.5, "#8B5A3C") + ln("M10 0Q80 10 160 0", 6, "#C68B59")
@sc("melted")
def _(): return sun_(100, -80, 24) + S("M-30 -20L0 50L30 -20Z", "#E8B86B") + S("M-34 -20Q-40 -50 0 -50Q40 -50 34 -20Q20 -10 10 10Q4 -4 0 -14Q-10 0 -20 -4Q-28 -10 -34 -20Z", P) + S(f"M-20 50Q-60 56 -70 66H40Q30 56 0 56Z", P)
@sc("silently")
def _(): return f'<rect x="-174" y="-131" width="348" height="201" fill="#2E3650"/>' + crescent(110, -90, .8) + kitten_(0, GROUND, 1.6, "#5A6178") + "".join(S(ed(x, 66, 4, 2), "#8C939F") for x in (-80, -50, -20))
@sc("gracefully")
def _(): return pond(0, 50, 150, 22) + swan_(0, 44, 1.4)
@sc("eagerly")
def _(): return put("table", 0, GROUND - 40, .9) + cake(0, -30, .6) + "".join(fig(x, GROUND, .6, "up", c, "open", kid=True) for x, c in [(-110, Y), (-70, RED), (80, BLUE), (120, G)]) + "".join(sparkle(x, y, 6, Y) for x, y in [(-40, -80), (40, -90)])
@sc("carelessly")
def _(): return fig(-30, GROUND, 1.1, "walk", pick(G, O), "smile") + f'<g transform="rotate(30 40 30)">' + S(rd(30, 10, 20, 34, 4), "#3A4256") + "</g>" + ln("M50 -10l6 10M60 0l8 6", 2, RED) + lines_fast(80, 0, 2, 14, 8)
@sc("steadily")
def _(): return f'<rect x="-174" y="-131" width="348" height="201" fill="#3A4A70"/>' + "".join(snowflake(x, y, 5) for x in range(-160, 170, 40) for y in (-110, -70, -30)) + S("M-174 70V40Q0 30 174 40V70Z", C) + put("house", 0, 30, .5) + crescent(120, -100, .6)


# ---------- 追加の100語(17回目)の例文の絵 ----------
def ski_(x, y, s=1):
    return ln(f"M{f(x-30*s)} {f(y)}H{f(x+34*s)}q6 0 8 -6", 3.5, RED)


def surfboard_(x, y, s=1, col=Y):
    return S(f"M{f(x-50*s)} {f(y)}Q{f(x)} {f(y-12*s)} {f(x+50*s)} {f(y)}Q{f(x)} {f(y+8*s)} {f(x-50*s)} {f(y)}Z", col)


def wave_(x, y, s=1):
    return S(f"M{f(x-100*s)} {f(y)}Q{f(x-40*s)} {f(y-10*s)} {f(x)} {f(y-60*s)}Q{f(x+30*s)} {f(y-90*s)} {f(x+50*s)} {f(y-60*s)}Q{f(x+30*s)} {f(y-64*s)} {f(x+20*s)} {f(y-40*s)}Q{f(x+40*s)} {f(y)} {f(x+100*s)} {f(y)}Z", "#5E9ED6")


def veil_(x, y, s=1):
    return f'<path d="M{f(x-14*s)} {f(y)}Q{f(x-30*s)} {f(y+40*s)} {f(x-26*s)} {f(y+70*s)}H{f(x+26*s)}Q{f(x+30*s)} {f(y+40*s)} {f(x+14*s)} {f(y)}Z" fill="#FFFFFF" fill-opacity=".7" stroke="{B}" stroke-width="2"/>'


def gown_(x, y, s=1):
    return S(f"M{f(x-14*s)} {f(y-64*s)}H{f(x+14*s)}L{f(x+34*s)} {f(y)}H{f(x-34*s)}Z", C)


def shark_jaw(x, y, s=1):
    return shark_(x, y, s)


def mattress_(x, y, s=1):
    return S(rd(x - 70 * s, y - 24 * s, 140 * s, 24 * s, 8 * s), "#DDEFFF") + "".join(dot(x + a * s, y - 12 * s, 1.5 * s, "#9CC8F0") for a in range(-56, 60, 16))


def vacuum_(x, y, s=1):
    return S(ed(x, y - 18 * s, 30 * s, 18 * s), RED) + S(cd(x - 18 * s, y - 4 * s, 6 * s), B) + S(cd(x + 18 * s, y - 4 * s, 6 * s), B) + ln(f"M{f(x+20*s)} {f(y-28*s)}Q{f(x+60*s)} {f(y-60*s)} {f(x+70*s)} {f(y-20*s)}L{f(x+90*s)} {f(y)}", 5 * s, "#5A6178") + S(rd(x + 80 * s, y - 6 * s, 30 * s, 8 * s, 2), "#5A6178")


def remote_(x, y, s=1, rot=0):
    return f'<g transform="rotate({rot} {f(x)} {f(y)})">' + S(rd(x - 8 * s, y - 26 * s, 16 * s, 52 * s, 5 * s), "#3A4256") + S(cd(x, y - 16 * s, 4 * s), RED) + "".join(S(cd(x + a * s, y + b * s, 2.5 * s), "#9AA1B0", 1.5) for a in (-4, 4) for b in (-4, 4, 12)) + "</g>"


def plug_(x, y, s=1):
    return S(rd(x - 12 * s, y - 10 * s, 24 * s, 20 * s, 4), C) + ln(f"M{f(x+12*s)} {f(y-4*s)}h{f(10*s)}M{f(x+12*s)} {f(y+4*s)}h{f(10*s)}", 3, "#9AA1B0") + ln(f"M{f(x-12*s)} {f(y)}Q{f(x-40*s)} {f(y)} {f(x-50*s)} {f(y+40*s)}", 4, C)


def socket_(x, y, s=1):
    return S(rd(x - 16 * s, y - 20 * s, 32 * s, 40 * s, 4), C) + S(cd(x - 6 * s, y, 2.5 * s), B) + S(cd(x + 6 * s, y, 2.5 * s), B)


def trashcan_(x, y, s=1, col="#5A6178"):
    return S(f"M{f(x-24*s)} {f(y-56*s)}H{f(x+24*s)}L{f(x+20*s)} {f(y)}H{f(x-20*s)}Z", col) + S(rd(x - 28 * s, y - 62 * s, 56 * s, 8 * s, 3), col) + ln(f"M{f(x-8*s)} {f(y-46*s)}v38M{f(x+8*s)} {f(y-46*s)}v38", 2, "#3A4256")


def dustpan_(x, y, s=1):
    return S(f"M{f(x-30*s)} {f(y)}L{f(x-24*s)} {f(y-20*s)}H{f(x+20*s)}L{f(x+30*s)} {f(y)}Z", "#5EA4C9") + ln(f"M{f(x)} {f(y-20*s)}v{f(-20*s)}", 5, "#5EA4C9")


def lime_(x, y, s=1, half=False):
    if half:
        return S(cd(x, y, 14 * s), "#6FBF3F") + S(cd(x, y, 11 * s), "#C5E8A8") + "".join(ln(f"M{f(x)} {f(y)}l{f(math.cos(a)*10*s)} {f(math.sin(a)*10*s)}", 1.2, "#8BC34A") for a in [i * 1.047 for i in range(6)])
    return S(ed(x, y, 16 * s, 13 * s), "#6FBF3F")


def papaya_(x, y, s=1):
    return S(ed(x, y, 34 * s, 22 * s), "#F7A84A") + S(ed(x, y, 26 * s, 15 * s), "#F28C38") + S(ed(x, y, 16 * s, 7 * s), "#F7D3A0", 0) + "".join(dot(x + a * s, y + b * s, 2 * s) for a, b in [(-10, -2), (-4, 2), (2, -2), (8, 2), (12, -1), (-14, 1)])


def celery_(x, y, s=1):
    return "".join(S(rd(x + a * s, y - 60 * s, 8 * s, 60 * s, 3), "#B5D98A") for a in (-12, -2, 8)) + S(blob(x, y - 64 * s, 16 * s, random.Random(5), .3), "#7BC67E")


def zucchini_(x, y, s=1, rot=0):
    return f'<g transform="rotate({rot} {f(x)} {f(y)})">' + S(rd(x - 36 * s, y - 8 * s, 72 * s, 16 * s, 8 * s), "#3F7A3A") + S(rd(x + 34 * s, y - 3 * s, 8 * s, 6 * s, 2), "#8BC34A") + "</g>"


def zuc_slice(x, y, s=1):
    return S(cd(x, y, 8 * s), "#3F7A3A") + S(cd(x, y, 6 * s), "#E6F0B8")


def asparagus_(x, y, s=1, rot=0):
    return f'<g transform="rotate({rot} {f(x)} {f(y)})">' + ln(f"M{f(x-30*s)} {f(y)}H{f(x+30*s)}", 5 * s, "#6FA84E") + S(f"M{f(x+28*s)} {f(y-4*s)}l{f(10*s)} {f(4*s)}l{f(-10*s)} {f(4*s)}Z", "#4E8A3A") + "</g>"


def almond_(x, y, s=1):
    return S(f"M{f(x)} {f(y-10*s)}Q{f(x+8*s)} {f(y)} {f(x)} {f(y+8*s)}Q{f(x-8*s)} {f(y)} {f(x)} {f(y-10*s)}Z", "#C68B59")


def walnut_(x, y, s=1):
    return S(cd(x, y, 12 * s), "#B5894A") + ln(f"M{f(x)} {f(y-12*s)}V{f(y+12*s)}M{f(x-6*s)} {f(y-6*s)}q4 6 0 12M{f(x+6*s)} {f(y-6*s)}q-4 6 0 12", 1.5, "#8B6A3F")


def brownie_(x, y, s=1):
    return S(rd(x - 16 * s, y - 12 * s, 32 * s, 24 * s, 3), "#5E3B22") + "".join(dot(x + a * s, y + b * s, 1.6 * s, "#8B5A3C") for a, b in [(-8, -4), (6, 2), (-2, 6), (8, -6)])


def flour_bag(x, y, s=1):
    return S(f"M{f(x-26*s)} {f(y)}L{f(x-22*s)} {f(y-56*s)}H{f(x+22*s)}L{f(x+26*s)} {f(y)}Z", "#F4EBDD") + S(rd(x - 12 * s, y - 36 * s, 24 * s, 16 * s, 3), "#F3C64A")


def chipmunk_(x, y, s=1):
    c = "#C68B59"
    return S(ed(x - 16 * s, y - 30 * s, 8 * s, 22 * s), "#8B5A3C") + S(ed(x, y - 20 * s, 16 * s, 20 * s), c) + ln(f"M{f(x-6*s)} {f(y-36*s)}V{f(y-6*s)}", 2.5, "#5E3B22") + S(cd(x + 4 * s, y - 44 * s, 13 * s), c) + S(cd(x + 14 * s, y - 40 * s, 8 * s), "#E8B886") + S(cd(x - 6 * s, y - 40 * s, 7 * s), "#E8B886") + dot(x + 6 * s, y - 48 * s, 1.8 * s) + S(cd(x - 2 * s, y - 56 * s, 4 * s), c) + S(cd(x + 12 * s, y - 56 * s, 4 * s), c)


def reindeer_(x, y, s=1):
    return deer_(x, y, s)


def cheetah_(x, y, s=1):
    c = "#F3C64A"
    o = S(f"M{f(x-50*s)} {f(y-40*s)}Q{f(x)} {f(y-54*s)} {f(x+40*s)} {f(y-40*s)}Q{f(x+40*s)} {f(y-26*s)} {f(x)} {f(y-26*s)}Q{f(x-40*s)} {f(y-24*s)} {f(x-50*s)} {f(y-40*s)}Z", c)
    o += ln(f"M{f(x-36*s)} {f(y-30*s)}L{f(x-60*s)} {f(y-14*s)}M{f(x-30*s)} {f(y-30*s)}L{f(x-40*s)} {f(y)}M{f(x+26*s)} {f(y-30*s)}L{f(x+50*s)} {f(y-10*s)}M{f(x+20*s)} {f(y-30*s)}L{f(x+30*s)} {f(y)}", 5 * s, c)
    o += S(cd(x + 50 * s, y - 46 * s, 11 * s), c) + dot(x + 54 * s, y - 48 * s, 1.8 * s) + ln(f"M{f(x-50*s)} {f(y-40*s)}q-20 -6 -30 6", 4 * s, c)
    return o + "".join(dot(x + a * s, y + b * s, 2 * s) for a, b in [(-30, -40), (-14, -44), (0, -36), (14, -42), (26, -34), (-20, -32)])


def toucan_(x, y, s=1):
    return S(ed(x, y - 20 * s, 14 * s, 22 * s), B) + S(cd(x + 4 * s, y - 40 * s, 10 * s), B) + S(ed(x + 4 * s, y - 34 * s, 8 * s, 6 * s), C, 0) + S(f"M{f(x+12*s)} {f(y-46*s)}Q{f(x+50*s)} {f(y-46*s)} {f(x+50*s)} {f(y-34*s)}Q{f(x+30*s)} {f(y-30*s)} {f(x+12*s)} {f(y-36*s)}Z", O) + ln(f"M{f(x+14*s)} {f(y-40*s)}h{f(30*s)}", 1.5) + S(f"M{f(x+40*s)} {f(y-44*s)}q8 2 10 10l-10 -2Z", RED) + dot(x + 6 * s, y - 44 * s, 1.6 * s, C)


def stork_(x, y, s=1):
    return ln(f"M{f(x)} {f(y)}V{f(y-50*s)}M{f(x)} {f(y-30*s)}l{f(12*s)} {f(-10*s)}l{f(-12*s)} {f(-8*s)}", 2.5, RED) + S(ed(x, y - 60 * s, 22 * s, 12 * s), C) + S(f"M{f(x-20*s)} {f(y-60*s)}Q{f(x-30*s)} {f(y-56*s)} {f(x-36*s)} {f(y-64*s)}L{f(x-6*s)} {f(y-68*s)}Z", B) + ln(f"M{f(x+14*s)} {f(y-66*s)}Q{f(x+20*s)} {f(y-90*s)} {f(x+14*s)} {f(y-100*s)}", 5 * s, C) + S(cd(x + 14 * s, y - 102 * s, 6 * s), C) + ln(f"M{f(x+20*s)} {f(y-102*s)}l{f(22*s)} {f(6*s)}", 3, RED) + dot(x + 14 * s, y - 104 * s, 1.3 * s)


def sloth_(x, y, s=1):
    c = "#A08A70"
    return S(ed(x, y + 24 * s, 24 * s, 18 * s), c) + ln(f"M{f(x-16*s)} {f(y+14*s)}L{f(x-24*s)} {f(y)}M{f(x+16*s)} {f(y+14*s)}L{f(x+24*s)} {f(y)}M{f(x-14*s)} {f(y+34*s)}L{f(x-24*s)} {f(y)}M{f(x+14*s)} {f(y+34*s)}L{f(x+24*s)} {f(y)}", 6 * s, c) + S(cd(x, y + 44 * s, 13 * s), c) + S(ed(x, y + 46 * s, 10 * s, 7 * s), "#E8D7B5") + S(ed(x - 5 * s, y + 45 * s, 3.5 * s, 2.5 * s), "#5E3B22") + S(ed(x + 5 * s, y + 45 * s, 3.5 * s, 2.5 * s), "#5E3B22") + ln(f"M{f(x-3*s)} {f(y+51*s)}q3 2 6 0", 1.5)


def lobster_(x, y, s=1):
    c = "#D9463B"
    o = S(ed(x, y, 30 * s, 10 * s), c) + S(f"M{f(x-30*s)} {f(y)}L{f(x-46*s)} {f(y-10*s)}V{f(y+10*s)}Z", c)
    o += "".join(ln(f"M{f(x+a*s)} {f(y+6*s)}l{f(-4*s)} {f(10*s)}", 2, c) for a in (-10, 0, 10))
    o += ln(f"M{f(x+24*s)} {f(y-4*s)}L{f(x+40*s)} {f(y-20*s)}M{f(x+24*s)} {f(y+4*s)}L{f(x+40*s)} {f(y+20*s)}", 4, c) + S(ed(x + 50 * s, y - 24 * s, 12 * s, 7 * s), c) + S(ed(x + 50 * s, y + 24 * s, 12 * s, 7 * s), c)
    return o + dot(x + 26 * s, y - 4 * s, 1.6 * s) + ln(f"M{f(x+28*s)} {f(y-2*s)}q20 -16 40 -14", 1.2)


def squid_(x, y, s=1):
    c = "#F4B8C8"
    o = "".join(ln(f"M{f(x+a*s)} {f(y+10*s)}q{f(a*.3*s)} {f(20*s)} {f(a*.1*s)} {f(36*s)}", 3, c) for a in (-12, -8, -4, 0, 4, 8, 12, -14, 14, 2))
    return o + S(f"M{f(x-14*s)} {f(y+12*s)}V{f(y-30*s)}L{f(x)} {f(y-56*s)}L{f(x+14*s)} {f(y-30*s)}V{f(y+12*s)}Z", c) + dot(x - 5 * s, y, 2 * s) + dot(x + 5 * s, y, 2 * s)


def oyster_(x, y, s=1):
    return S(f"M{f(x-30*s)} {f(y)}Q{f(x)} {f(y+20*s)} {f(x+30*s)} {f(y)}Z", "#9AA1B0") + S(f"M{f(x-30*s)} {f(y)}Q{f(x-20*s)} {f(y-30*s)} {f(x+30*s)} {f(y-6*s)}Z", "#B8C0CC") + S(ed(x, y + 2 * s, 22 * s, 5 * s), "#F4E3E8") + S(cd(x, y - 2 * s, 6 * s), "#FFFFFF") + ln(f"M{f(x-3*s)} {f(y-4*s)}l2 -1", 1.5, "#C9CED8")


def puffin_(x, y, s=1):
    return S(ed(x, y - 20 * s, 14 * s, 20 * s), B) + S(ed(x + 3 * s, y - 16 * s, 9 * s, 14 * s), C) + S(cd(x, y - 44 * s, 11 * s), B) + S(cd(x + 3 * s, y - 43 * s, 7 * s), C) + S(f"M{f(x+10*s)} {f(y-48*s)}L{f(x+24*s)} {f(y-42*s)}L{f(x+10*s)} {f(y-36*s)}Z", O) + dot(x + 4 * s, y - 46 * s, 1.5 * s) + ln(f"M{f(x-3*s)} {f(y)}v4M{f(x+3*s)} {f(y)}v4", 2, O)


def cocoon_(x, y, s=1):
    return ln(f"M{f(x)} {f(y-30*s)}V{f(y-40*s)}", 1.5) + S(f"M{f(x)} {f(y-30*s)}Q{f(x-12*s)} {f(y-10*s)} {f(x)} {f(y+14*s)}Q{f(x+12*s)} {f(y-10*s)} {f(x)} {f(y-30*s)}Z", "#C9B48A") + ln(f"M{f(x-8*s)} {f(y-12*s)}q8 4 16 0M{f(x-8*s)} {f(y-2*s)}q8 4 16 0", 1.2, "#8B6A3F")


def canyon_(x, y, s=1):
    return S(f"M-174 {f(y)}V-40L-60 -30L-30 {f(y)}Z", "#C4553A") + S(f"M174 {f(y)}V-50L60 -36L30 {f(y)}Z", "#C4553A") + S(f"M-174 -10L-80 0M174 -10L90 0", "none") + ln(f"M-170 -10H-70M170 -20H70M-170 20H-50M170 20H50", 2, "#9E3E2A") + S(f"M-30 {f(y)}Q0 40 30 {f(y)}Z", "#5E9ED6")


def toolbox_(x, y, s=1, open_=False):
    o = S(rd(x - 40 * s, y - 30 * s, 80 * s, 30 * s, 3), RED) + ln(f"M{f(x-16*s)} {f(y-30*s)}v{f(-10*s)}h{f(32*s)}v{f(10*s)}", 4, "#5A6178")
    if open_:
        o += ln(f"M{f(x-30*s)} {f(y-30*s)}l{f(6*s)} {f(-24*s)}M{f(x+20*s)} {f(y-30*s)}l{f(-4*s)} {f(-20*s)}", 5, "#9AA1B0")
    return o


def screwdriver_(x, y, s=1, rot=0):
    return f'<g transform="rotate({rot} {f(x)} {f(y)})">' + S(rd(x - 6 * s, y - 30 * s, 12 * s, 26 * s, 4), Y) + ln(f"M{f(x)} {f(y-4*s)}V{f(y+26*s)}", 3, "#9AA1B0") + "</g>"


def wrench_(x, y, s=1, rot=0):
    return f'<g transform="rotate({rot} {f(x)} {f(y)})">' + ln(f"M{f(x)} {f(y)}V{f(y+50*s)}", 7 * s, "#9AA1B0") + S(f"M{f(x-10*s)} {f(y-14*s)}Q{f(x-14*s)} {f(y+4*s)} {f(x)} {f(y+6*s)}Q{f(x+14*s)} {f(y+4*s)} {f(x+10*s)} {f(y-14*s)}L{f(x+4*s)} {f(y-14*s)}V{f(y-4*s)}H{f(x-4*s)}V{f(y-14*s)}Z", "#9AA1B0") + "</g>"


def padlock_(x, y, s=1):
    return f'<path d="M{f(x-12*s)} {f(y-14*s)}V{f(y-26*s)}A{f(12*s)} {f(12*s)} 0 0 1 {f(x+12*s)} {f(y-26*s)}V{f(y-14*s)}" fill="none" stroke="#9AA1B0" stroke-width="{f(5*s)}"/>' + S(rd(x - 18 * s, y - 16 * s, 36 * s, 30 * s, 4), Y) + S(cd(x, y - 4 * s, 3 * s), B)


def chain_(x0, y0, x1, y1, n=8, col="#5A6178"):
    return "".join(f'<ellipse cx="{f(x0+(x1-x0)*i/n)}" cy="{f(y0+(y1-y0)*i/n)}" rx="7" ry="4" fill="none" stroke="{col}" stroke-width="3" transform="rotate({0 if i%2 else 90} {f(x0+(x1-x0)*i/n)} {f(y0+(y1-y0)*i/n)})"/>' for i in range(n + 1))


def tape_m(x, y, s=1, length=100):
    return S(rd(x - 16 * s, y - 16 * s, 32 * s, 32 * s, 6), Y) + S(cd(x, y, 6 * s), "#3A4256") + S(rd(x + 16 * s, y + 6 * s, length * s, 8 * s, 1), "#F7D046") + "".join(ln(f"M{f(x+16*s+i*10*s)} {f(y+6*s)}v4", 1) for i in range(int(length / 10)))


def thermo_(x, y, s=1, lvl=.7):
    return S(rd(x - 7 * s, y - 70 * s, 14 * s, 64 * s, 7 * s), C) + S(cd(x, y, 12 * s), RED) + S(rd(x - 3 * s, y - (6 + 58 * lvl) * s, 6 * s, (58 * lvl + 2) * s, 3), RED, 0) + "".join(ln(f"M{f(x+7*s)} {f(y-14*s-i*10*s)}h5", 1.5) for i in range(6))


def teddy_(x, y, s=1):
    return bear_(x, y, s)


@sc("hiker")
def _(): return S("M-174 70L-40 -60L60 20L174 -40V70Z", "#7BA05B") + "".join(fig(x, y, .5, "walk", c, "smile") + S(rd(x - 12, y - 32, 8, 14, 2), "#8B5A3C") for x, y, c in [(-60, -20, RED), (-30, 0, BLUE), (0, 20, O)]) + S("M-40 -60L-54 -40H-26Z", C)
@sc("swimmer")
def _(): return S(rd(-174, 20, 348, 50, 0), "#5E9ED6") + "".join(ln(f"M-174 {y}H174", 1.5, C) for y in (40, 56)) + S(rd(-120, 0, 60, 20, 2), "#C9CED8") + f'<g transform="rotate(60 -30 0)">' + fig(-30, 0, .8, "up", RED, "smile") + "</g>" + "".join(f'<circle cx="{x}" cy="{y}" r="5" fill="#DDEFFF" stroke="{B}" stroke-width="2"/>' for x, y in [(40, 20), (54, 10)])
@sc("skier")
def _(): return S("M-174 -60L174 70H-174Z", C) + S(rd(-174, -131, 348, 70, 0), "#DDEFFF") + f'<g transform="rotate(20 0 0)">' + ski_(0, 30, 1.4) + fig(0, 28, .9, "hold", pick(RED, BLUE), "smile") + hat(0, -48, .45, Y) + ln("M24 -14l10 50M30 -16l14 50", 2.5, "#5A6178") + "</g>" + tree(-130, -40, .5)
@sc("surfer")
def _(): return S(rd(-174, -131, 348, 201, 0), "#DDEFFF") + wave_(0, 70, 1.6) + surfboard_(-10, 20, 1, Y) + fig(-10, 16, .75, "up", pick(RED, O), "smile") + sun_(-120, -90, 16)
@sc("bride")
def _(): return gown_(-30, GROUND, 1.1) + fig(-30, GROUND, 1.1, "hold", C, "smile", "#5E3B22") + veil_(-30, -46, 1) + bouquet_(4, -10, .8) + fig(60, GROUND, 1.1, "stand", "#2E3650", "smile", flip=True) + heart(20, -100, .5)
@sc("audience")
def _(): return S(rd(-140, -100, 280, 70, 4), "#8E3B5C") + fig(0, -30, .5, "up", Y, "smile") + "".join(PP(x, y, .3, "smile", c) for x, y, c in [(-120, 20, O), (-80, 24, G), (-40, 20, BLUE), (0, 24, P), (40, 20, Y), (80, 24, RED), (120, 20, LAV), (-100, 56, BLUE), (-60, 60, RED), (-20, 56, Y), (20, 60, G), (60, 56, O), (100, 60, P)]) + "".join(ln(f"M{x} -6l-4 -8M{x+8} -6l4 -8", 2) for x in (-124, -44, 36, 116))
@sc("crowd")
def _(): return put("station", 0, -60, .55) + "".join(fig(x, y, .55, "stand", c, "flat") for x, y, c in [(-140, 60, O), (-110, 66, BLUE), (-80, 60, G), (-50, 66, RED), (-20, 60, P), (10, 66, Y), (40, 60, LAV), (70, 66, O), (100, 60, G), (130, 66, BLUE), (-125, 70, Y), (-65, 70, P), (-5, 70, BLUE), (55, 70, RED), (115, 70, LAV)])
@sc("babysitter")
def _(): return sofa(0, GROUND, 1.5) + fig(0, GROUND - 2, 1, "hold", pick(G, LAV), "smile", pick(O, B)) + put("book", 26, 4, .22) + fig(-70, GROUND - 2, .55, "sit", Y, "open", kid=True) + fig(70, GROUND - 2, .55, "sit", RED, "open", kid=True, flip=True)
@sc("jaw")
def _(): return S(rd(-174, -131, 348, 201, 0), "#5E9ED6") + shark_(0, 0, 1.6) + "".join(S(f"M{x} -4l4 8l4 -8Z", C, 1.5) for x in range(56, 96, 8))
@sc("throat")
def _(): return fig(0, GROUND, 1.2, "stand", pick(BLUE, G), "sad") + S(rd(-12, -18, 24, 10, 4), RED) + ln("M20 -20l10 -6M22 -10h12", 2.5, RED) + cup(80, 40, .6) + "".join(ln(f"M{x} 10q-6 -8 0 -16", 2, "#9AA1B0") for x in (74, 86))
@sc("fingernail")
def _(): return S("M-80 60V0Q-80 -20 -60 -20H60Q80 -20 80 0V60Z", "#FFE3C8") + "".join(S(rd(x - 12, -80, 24, 70, 12), "#FFE3C8") + S(rd(x - 8, -78, 16, 18, 7), RED) for x in (-50, -18, 14, 46)) + brush_(110, -40, 1.2, 30, RED)
@sc("ponytail")
def _(): return fig(0, GROUND, 1.2, "stand", pick(P, Y), "smile", "#5E3B22", flip=True) + S(f"M18 -42Q50 -40 46 0Q40 -20 20 -30Z", "#5E3B22") + S(cd(20, -40, 4), RED)
@sc("braid")
def _(): return fig(0, GROUND, 1.2, "stand", pick(LAV, G), "smile", "#C68B59", kid=True) + "".join("".join(S(ed(x, -20 + i * 10, 5, 6), "#C68B59") for i in range(5)) + S(cd(x, 32, 3), RED) for x in (-26, 26))
@sc("hallway")
def _(): return S("M-174 -131L-60 -60V40L-174 70Z", "#E8D7B5") + S("M174 -131L60 -60V40L174 70Z", "#E8D7B5") + S("M-60 -60H60V40H-60Z", "#F4EBDD") + S("M-174 70L-60 40H60L174 70Z", "#C68B59") + S(rd(-120, -40, 30, 80, 2), "#8B5A3C") + fig(-10, 64, .55, "run", pick(Y, O), "open", kid=True) + fig(30, 56, .45, "run", pick(RED, BLUE), "open", kid=True)
@sc("porch")
def _(): return S(rd(-174, -131, 348, 201, 0), "#F4EBDD") + S("M-174 -60L0 -110L174 -60Z", "#C4553A") + S(rd(-174, 40, 348, 14, 0), "#C68B59") + ln("M-140 -60V40M140 -60V40", 6, C) + S(rd(-40, -40, 60, 80, 2), "#8B5A3C") + put("chair", 80, 10, .6) + fig(80, 40, .8, "sit", pick(G, BLUE), "smile", "#D7DCE4")
@sc("garage")
def _(): return S("M-120 70V-40L0 -90L120 -40V70Z", "#E8D7B5") + S(rd(-90, -30, 180, 100, 2), "#9AA1B0") + put("car", 0, 30, .6) + "".join(ln(f"M-90 {y}H90", 1.5, "#C9CED8") for y in (-20, -10))
@sc("mattress")
def _(): return mattress_(0, 50, 1.4) + fig(-30, 30, .9, "up", pick(Y, O), "smile", kid=True) + ln("M-60 -40q-8 8 0 16M20 -40q8 8 0 16", 2.5) + sparkle(80, -30, 8, Y)
@sc("vacuum cleaner")
def _(): return S(rd(-174, 60, 348, 10, 0), "#C9A06B") + fig(-70, GROUND, 1, "hold", pick(G, O), "sad") + vacuum_(-100, GROUND, 1) + ln("M40 -20l14 -8M44 -4h16M40 12l14 8", 3, RED)
@sc("remote control")
def _(): return sofa(0, GROUND, 1.5) + fig(-20, GROUND - 2, 1, "point", pick(BLUE, G), "open") + txt(40, -90, "?", 26) + remote_(70, 26, .9, 70)
@sc("plug")
def _(): return socket_(70, -10, 1.4) + plug_(20, -8, 1.4) + arrow(-30, -50, 30, -30, RED, 3)
@sc("trash can")
def _(): return trashcan_(40, GROUND, 1.4) + fig(-60, GROUND, 1, "give", pick(O, P), "smile") + S(blob(10, -40, 8, random.Random(3), .35), C) + arrow(0, -50, 26, -30, RED, 2)
@sc("dustpan")
def _(): return S(rd(-174, 60, 348, 10, 0), "#C9A06B") + dustpan_(40, 64, 1.3) + broom_(-20, GROUND, 1) + "".join(dot(x, 62, 2, "#8B6A3F") for x in (10, 18, 26)) + fig(-90, GROUND, .9, "hold", pick(Y, G), "smile")
@sc("lime")
def _(): return S(ed(0, 50, 60, 12), C) + fish(0, 36, 1.4, "#E8A97A") + fig(90, GROUND, .9, "hold", pick(G, O), "smile", flip=True) + lime_(40, -10, 1, True) + "".join(drop(x, y, 3, "#C5E8A8") for x, y in [(30, 8), (36, 20)])
@sc("papaya")
def _(): return S(rd(-100, 40, 200, 26, 4), "#D9A66B") + papaya_(-30, 20, 1.4) + S(ed(50, 22, 34, 22), "#F7A84A") + S(ed(50, 22, 26, 15), "#7BC67E", 0) + knife(100, -30, .8, 30)
@sc("celery")
def _(): return celery_(-40, 50, 1.3) + fig(60, GROUND, 1, "stand", pick(Y, BLUE), "sad", kid=True, flip=True) + ln("M20 -60l30 30M50 -60l-30 30", 4, RED)
@sc("zucchini")
def _(): return S(rd(-100, 40, 200, 26, 4), "#D9A66B") + zucchini_(-40, 20, 1.2, -10) + "".join(zuc_slice(x, 26, 1.2) for x in (20, 40, 60, 80)) + knife(100, -20, .8, 30)
@sc("asparagus")
def _(): return ln("M-90 50H90", 3) + "".join(ln(f"M{x} 40v10", 2, "#9AA1B0") for x in range(-86, 90, 12)) + "".join(asparagus_(0, y, 1.6, -5) for y in (16, 28, 40)) + "".join(ln(f"M{x} -20q-6 -10 0 -20", 2, "#9AA1B0") for x in (-30, 0, 30))
@sc("almond")
def _(): return bowl(0, 50, 1.4, C) + "".join(almond_(x, y, 1) for x, y in [(-14, 22), (0, 18), (14, 22), (-6, 12), (8, 10)]) + fig(-100, GROUND, .9, "hold", pick(G, O), "smile") + almond_(-68, -2, 1)
@sc("walnut")
def _(): return squirrel_(-20, GROUND, 1.4) + walnut_(20, -6, 1.2) + "".join(S(f"M{x} 64q8 -10 16 0Z", "#B5894A") for x in (50, 80))
@sc("brownie")
def _(): return oven_(-80, GROUND, .8) + S(rd(10, 20, 120, 12, 2), "#5A6178") + "".join(brownie_(x, 10, 1) for x in (30, 66, 102))
@sc("flour")
def _(): return bowl(0, 50, 1.6, C) + egg(-10, 10, 1) + flour_bag(-90, 50, 1.2) + S(blob(10, 20, 20, random.Random(9), .2), C) + spoon_(60, -20, 1, 30) + "".join(f'<circle cx="{x}" cy="{y}" r="3" fill="{C}" opacity=".8"/>' for x, y in [(-50, -10), (-40, -24), (-60, -30)])
@sc("dough")
def _(): return S(rd(-100, 40, 200, 26, 4), "#D9A66B") + S(ed(0, 34, 60, 10), "#F4E3C0") + S(rd(-50, 10, 100, 14, 7), "#C68B59") + ln("M-60 18h-14M60 18h14", 6, "#8B5A3C") + fig(-130, GROUND, .9, "hold", pick(BLUE, O), "smile")
@sc("chipmunk")
def _(): return chipmunk_(0, GROUND, 2) + "".join(acorn_(x, 60, 1) for x in (60, 80, -60))
@sc("reindeer")
def _(): return S(rd(-174, -131, 348, 201, 0), "#2E3650") + S("M-174 70V40Q0 30 174 40V70Z", C) + reindeer_(40, GROUND - 4, 1.1) + ln("M0 0L-40 20", 2.5, "#8B5A3C") + sled_(-80, 50, 1.2) + "".join(dot(x, y, 2, C) for x, y in [(-140, -100), (100, -110), (0, -90)])
@sc("cheetah")
def _(): return S(f"M-174 {GROUND}V40Q0 30 174 40V{GROUND}Z", "#E8D7A0") + cheetah_(0, GROUND, 1.5) + lines_fast(-150, 0, 3, 40, 14)
@sc("toucan")
def _(): return ln("M-120 10H120", 7, "#8B5A3C") + S(blob(-120, 0, 30, random.Random(4), .2), G) + toucan_(-10, 6, 2)
@sc("stork")
def _(): return pond(0, 60, 120, 12) + stork_(-10, 60, 1.4) + "".join(ln(f"M{x} 60q-4 -20 2 -36", 2.5, "#4E9A5A") for x in (90, 100, -100))
@sc("sloth")
def _(): return ln("M-174 -60H174", 10, "#8B5A3C") + S(blob(120, -70, 40, random.Random(6), .2), G) + sloth_(0, -60, 1.6)
@sc("lobster")
def _(): return S(rd(-174, -131, 348, 201, 0), "#5E9ED6") + S("M-174 70V40Q0 30 174 44V70Z", "#E8D7A0") + lobster_(-20, 20, 1.6)
@sc("squid")
def _(): return S(rd(-174, -131, 348, 201, 0), "#3E7DD1") + squid_(0, -10, 1.6) + "".join(f'<circle cx="{x}" cy="{y}" r="4" fill="none" stroke="{C}" stroke-width="2"/>' for x, y in [(40, -90), (50, -110)])
@sc("oyster")
def _(): return S(rd(-174, -131, 348, 201, 0), "#5E9ED6") + S("M-174 70V40Q0 30 174 44V70Z", "#E8D7A0") + oyster_(0, 30, 2.6) + sparkle(30, -30, 9, C)
@sc("puffin")
def _(): return S(rd(-174, 40, 348, 30, 0), "#5E9ED6") + S("M-120 40Q-60 0 20 10Q60 20 80 40Z", "#9AA1B0") + puffin_(-20, 14, 1.8) + "".join(ln(f"M{x} -66h14", 3, "#9AA1B0") for x in (24,)) + S(ed(30, -66, 8, 3), "#9AA1B0")
@sc("cocoon")
def _(): return ln("M-174 -80Q0 -90 174 -70", 6, "#8B5A3C") + cocoon_(-30, -20, 1.8) + S("M-24 10l-6 -10l10 6Z", "#C9B48A") + butterfly_(40, 0, 1, O)
@sc("jungle")
def _(): return S(rd(-174, -131, 348, 201, 0), "#2F6B44") + "".join(S(blob(x, y, r, random.Random(x + y), .3), c) for x, y, r, c in [(-140, -90, 50, "#3F8F55"), (0, -110, 60, "#4CAF7A"), (140, -90, 50, "#3F8F55")]) + parrot_(-60, -30, 1) + monkey_(60, 0, .8) + tiger_(0, GROUND, .6)
@sc("oasis")
def _(): return S(rd(-174, -131, 348, 201, 0), "#FDE6C8") + S("M-174 70V20Q-80 0 0 20Q80 0 174 20V70Z", "#F4DCA8") + pond(0, 40, 70, 12) + palm(-50, 40, .9) + palm(60, 36, .8) + camel_(-130, GROUND, .6) + sun_(110, -90, 22)
@sc("glacier")
def _(): return S(rd(-174, -131, 348, 201, 0), "#DDEFFF") + S("M-174 70V-40L-60 -90L40 -60L174 -100V70Z", "#BFE0FF") + S("M-174 -40L-60 -90L40 -60L174 -100V-60L40 -30L-60 -60L-174 -10Z", C) + "".join(drop(x, y, 4, "#5E9ED6") for x, y in [(-40, 20), (20, 30), (80, 10)]) + S(rd(-174, 50, 348, 20, 0), "#5E9ED6")
@sc("canyon")
def _(): return S(rd(-174, -131, 348, 201, 0), "#FDE6C8") + canyon_(0, 70) + fig(-120, -40, .6, "point", pick(BLUE, G), "open") + fig(-90, -38, .55, "stand", pick(Y, O), "smile")
@sc("riverbank")
def _(): return S(f"M-174 70V-20H174V70Z", "#9EC79F") + S("M-174 -60Q0 -40 174 -70V-20Q0 0 -174 -20Z", "#5E9ED6") + S(rd(-80, 20, 160, 40, 2), RED) + "".join(ln(f"M{x} 20v40M-80 {y}h160", 1.5, C) for x in (-40, 0, 40) for y in (40,)) + basket_(0, 30, .7) + fig(-110, GROUND, .8, "sit", pick(Y, O), "smile") + fig(110, GROUND, .8, "sit", pick(BLUE, G), "smile", flip=True)
@sc("toolbox")
def _(): return toolbox_(30, GROUND, 1.4, True) + fig(-90, GROUND, 1, "point", pick(BLUE, O), "smile") + fig(130, GROUND, .6, "give", pick(Y, G), "smile", kid=True, flip=True)
@sc("screwdriver")
def _(): return S(rd(-60, -10, 120, 70, 4), "#C68B59") + S(cd(0, 26, 6), "#9AA1B0") + ln("M-4 26h8", 2) + screwdriver_(0, -20, 1.6) + fig(-120, GROUND, .9, "point", pick(G, O), "smile")
@sc("wrench")
def _(): return ln("M-174 0H174", 12, "#9AA1B0") + S(rd(-12, -12, 24, 24, 2), "#5A6178") + wrench_(0, 0, 1.4, 160) + fig(110, GROUND, .9, "hold", pick(BLUE, Y), "smile", flip=True)
@sc("padlock")
def _(): return "".join(ln(f"M{x} -80V70", 4, "#5A6178") for x in range(-160, 170, 30)) + ln("M-174 -70H174M-174 60H174", 5, "#5A6178") + chain_(-60, 0, 60, 0, 10) + padlock_(0, 20, 1.6)
@sc("chain")
def _(): return bike(0, GROUND, 1.6) + chain_(-30, 40, 30, 54, 8, "#3A4256") + txt(60, -40, "!", 24, RED) + fig(-120, GROUND, .8, "stand", pick(O, P), "sad", kid=True)
@sc("tape measure")
def _(): return box(80, GROUND, 1.1, "#C68B59") + tape_m(-80, 40, 1, 120) + fig(-140, GROUND, .8, "hold", pick(G, Y), "smile")
@sc("thermometer")
def _(): return thermo_(0, 40, 1.8, .8) + sun_(90, -80, 24) + sweat(-60, -40) + fig(-110, GROUND, .8, "stand", pick(RED, O), "open")
@sc("zip")
def _(): return fig(0, GROUND, 1.2, "hold", pick(RED, BLUE), "smile", kid=True) + ln("M0 -4V44", 3, "#9AA1B0") + S(rd(-4, 0, 8, 10, 2), "#9AA1B0") + arrow(30, 40, 30, 0, RED, 3) + "".join(snowflake(x, y, 6) for x, y in [(-110, -80), (110, -60)])
@sc("buckle")
def _(): return S(rd(-140, -60, 280, 130, 10), "#E4E6F0") + S(rd(-60, -30, 70, 100, 10), "#5A6178") + fig(-25, GROUND, 1, "sit", pick(Y, O), "smile", kid=True) + ln("M-50 -10L10 40", 6, "#3A4256") + S(rd(2, 32, 16, 12, 2), "#C9CED8") + arrow(60, 0, 20, 30, RED, 3)
@sc("shovel")
def _(): return S("M-174 70V30H174V70Z", C) + "".join(S(blob(x, 30, 22, random.Random(x), .2), C) for x in (60, 100, 140)) + fig(-30, GROUND, 1, "hold", pick(RED, BLUE), "smile") + hat(-30, -14, .5, Y) + ln("M0 -10L40 50", 4, "#8B5A3C") + S("M34 44l16 -8l8 16l-16 8Z", "#9AA1B0") + "".join(snowflake(x, y, 6) for x, y in [(-120, -80), (100, -90)])
@sc("shear")
def _(): return sheep_(30, GROUND, 1.4) + fig(-80, GROUND, 1, "hold", pick(BLUE, O), "smile") + scissors_(-34, -10, .7) + "".join(S(blob(x, 64, 8, random.Random(x), .3), C) for x in (-20, 0, 20))
@sc("somersault")
def _(): return S(rd(-174, 40, 348, 30, 0), "#7BC67E") + f'<g transform="rotate(150 0 -40)">' + fig(0, -40, .8, "hold", pick(Y, O), "open", kid=True) + "</g>" + ln("M-50 -40a50 50 0 0 1 90 10", 2.5, B).replace('stroke-width="2.5"', 'stroke-width="2.5" stroke-dasharray="5 5"') + fig(100, GROUND, .7, "up", pick(BLUE, G), "smile", kid=True, flip=True)
@sc("sprint")
def _(): return S(rd(-174, 30, 348, 40, 0), "#C4553A") + "".join(ln(f"M-174 {y}H174", 2, C) for y in (44, 58)) + ln("M120 30V70", 4, C) + "".join(S(rd(120, 30 + i * 10, 6, 10, 0), B if i % 2 else C, 0) for i in range(4)) + fig(30, GROUND, 1.1, "run", pick(RED, BLUE), "open") + lines_fast(-80, 0, 3, 50, 14)
@sc("drool")
def _(): return put("table", 60, GROUND - 40, .8) + plate(60, 20, .7) + S(ed(60, 12, 16, 8), "#8B4A2B") + put("dog", -50, 10, .55) + S(ed(-50, 54, 30, 16), "#F3C64A") + drop(-46, 46, 4, "#9CC8F0") + drop(-38, 60, 3, "#9CC8F0")
@sc("gargle")
def _(): return fig(0, GROUND, 1.2, "hold", pick(G, BLUE), "open") + glass_(36, 0, 1.2, "#9CC8F0") + "".join(f'<circle cx="{x}" cy="{y}" r="4" fill="#DDEFFF" stroke="{B}" stroke-width="2"/>' for x, y in [(-6, -50), (4, -58), (-2, -66)])
@sc("floss")
def _(): return bigface(0, -10, 1.6, "open") + S(rd(-10, -4, 20, 8, 2), C) + ln("M-60 -20L-12 0M60 -20L12 0", 1.5) + S(cd(-60, -20, 5), "#FFE3C8") + S(cd(60, -20, 5), "#FFE3C8") + crescent(110, -90, .7)
@sc("shampoo")
def _(): return S(rd(-100, -131, 200, 201, 0), "#DDEFFF") + fig(0, GROUND, 1.1, "up", "#FFE3C8", "sleepy", pick(O, B)) + S(blob(0, -54, 30, random.Random(12), .25), C) + bubbles_([(-34, -80, 8), (30, -84, 7), (40, -60, 5), (-40, -56, 5)])
@sc("blow-dry")
def _(): return fig(-20, GROUND, 1.1, "hold", pick(BLUE, O), "smile") + S(rd(16, -40, 40, 16, 6), RED) + S(rd(30, -26, 10, 20, 3), RED) + "".join(ln(f"M10 {y}l-20 {d}", 2, "#9AA1B0") for y, d in [(-36, -4), (-30, 0), (-24, 4)])
@sc("tuck")
def _(): return fig(0, GROUND, 1.2, "hold", pick(C, Y), "smile") + S("M-18 16H18V24H-18Z", "#3A4256") + ln("M-14 16q14 -6 28 0", 2.5) + arrow(50, -10, 24, 18, RED, 3)
@sc("squint")
def _(): return sun_(100, -80, 30) + "".join(ln(f"M{70+math.cos(a)*46:.0f} {-60+math.sin(a)*46:.0f}L{70+math.cos(a)*60:.0f} {-60+math.sin(a)*60:.0f}", 3, Y) for a in (2.2, 2.6, 3.0)) + fig(-40, GROUND, 1.2, "wave", pick(P, G), "sleepy", pick(O, B)) + ln("M-52 -38l6 2M-28 -38l-6 2", 2.5)
@sc("gaze")
def _(): return f'<rect x="-174" y="-131" width="348" height="201" fill="#2E3650"/>' + "".join(star(x, y, r, Y, 2) for x, y, r in [(-120, -100, 6), (-60, -70, 5), (0, -110, 7), (60, -80, 5), (120, -100, 6), (30, -40, 4), (-100, -40, 4)]) + S("M-174 70V40Q0 30 174 40V70Z", "#3A5A80") + fig(-30, GROUND, .8, "sit", pick(O, Y), "smile") + fig(10, GROUND, .8, "sit", pick(BLUE, P), "smile")
@sc("glance")
def _(): return fig(0, GROUND, 1.2, "hold", pick(BLUE, G), "flat") + S(cd(30, -4, 8), C) + ln("M30 -4v-5M30 -4h4", 1.5)
@sc("limp")
def _(): return fig(0, GROUND, 1.1, "walk", pick(O, BLUE), "sad") + S(rd(10, 50, 14, 14, 3), C) + ln("M24 52l8 -4M24 62l10 0", 2, RED) + sweat(30, -60)
@sc("stomp")
def _(): return fig(0, GROUND, 1.1, "kick", pick(RED, O), "sad", kid=True) + ln("M-40 66l-10 -6M40 66l10 -6M-36 54l-12 -12", 3, RED) + ln("M-24 -40l10 4M24 -40l-10 4", 3)
@sc("label")
def _(): return "".join(box(x, GROUND, .8, "#C68B59") + S(rd(x - 14, 26, 28, 12, 2), C) + ln(f"M{x-8} 32h16", 1.5) for x in (-80, 0, 80)) + fig(140, GROUND, .7, "point", pick(G, Y), "smile", flip=True)
@sc("click")
def _(): return laptop(0, 40, 1.4) + S(rd(-30, -40, 60, 18, 6), BLUE) + S(f"M10 -24l8 22l4 -8l8 -2Z", C) + ln("M28 -34l6 -6M32 -22h8", 2)
@sc("scroll")
def _(): return fig(-20, GROUND, 1.2, "hold", pick(P, Y), "flat", pick(O, B)) + S(rd(12, -24, 22, 38, 4), "#3A4256") + S(rd(15, -20, 16, 30, 2), "#9CC8F0") + arrow(60, 10, 60, -20, RED, 2) + ln("M17 -14h12M17 -6h12M17 2h10", 1.5, C)
@sc("film")
def _(): return S(rd(40, -40, 120, 80, 0), "#8E3B5C") + "".join(fig(x, 40, .5, "up", c, "smile", kid=True) for x, c in [(70, Y), (110, G), (140, O)]) + fig(-80, GROUND, 1, "hold", pick(BLUE, G), "smile") + S(rd(-56, -26, 34, 24, 4), "#3A4256") + S(cd(-22, -14, 6), "#5A6178") + S(cd(-48, -18, 3), RED)
@sc("flick")
def _(): return fig(-20, GROUND, 1.2, "point", pick(G, BLUE), "smile") + coin(40, -60, 10, Y) + ln("M30 -40l10 -10", 1.5).replace('stroke-width="1.5"', 'stroke-width="1.5" stroke-dasharray="3 3"') + ln("M54 -70l6 -6M56 -56h8", 2)
@sc("huddle")
def _(): return f'<rect x="-174" y="-131" width="348" height="201" fill="#DDEFFF"/>' + S("M-174 70V40Q0 30 174 40V70Z", C) + "".join(penguin_(x, GROUND, s) for x, s in [(-40, 1.1), (0, 1.2), (40, 1.1), (-20, 1), (20, 1)]) + "".join(snowflake(x, y, 6) for x, y in [(-130, -80), (120, -90), (-110, -10), (130, 0)])
@sc("cuddle")
def _(): return fig(0, GROUND, 1.2, "hold", pick(P, Y), "smile", pick(O, B), kid=True) + teddy_(20, 30, .6) + heart(60, -60, .5)
@sc("rummage")
def _(): return fig(-40, GROUND, 1.1, "hold", pick(O, G), "flat") + backpack_(30, GROUND, 1.1) + "".join(ln(f"M{x} {y}l{d} -8", 2) for x, y, d in [(10, -20, -4), (30, -24, 0), (50, -20, 4)]) + key_(90, 50, .4) + txt(-10, -100, "?", 22)
@sc("sunburned")
def _(): return S("M-174 70V50H174V70Z", "#F4DCA8") + sun_(110, -90, 24) + fig(-20, GROUND, 1.2, "stand", C, "sad", skin="#F7A88A") + ln("M-50 -20l-10 -4M10 -20l10 -4", 2.5, RED)
@sc("hairy")
def _(): return spider_(0, -10, 3) + "".join(ln(f"M{x} {y}l{d} -4", 1.5) for x, y, d in [(-40, -30, -3), (-36, -14, -3), (40, -30, 3), (36, -14, 3), (-44, 0, -3), (44, 0, 3)])
@sc("toothless")
def _(): return bigface(0, -10, 1.6, "smile", pick(O, B)) + S("M-16 -2Q0 18 16 -2Z", "#E5484D") + heart(80, -70, .5)
@sc("wobbly")
def _(): return bigface(0, -10, 1.6, "open", pick(O, B)) + S(rd(-12, -2, 24, 12, 3), "#E5484D") + f'<g transform="rotate(15 2 0)">' + S(rd(-2, -4, 8, 10, 2), C) + "</g>" + ln("M14 -10q4 4 0 8M20 -12q6 6 0 12", 2)
@sc("prickly")
def _(): return S(rd(-174, 50, 348, 20, 0), "#F4DCA8") + cactus_(0, 60, 1.6) + "".join(ln(f"M{x} {y}l{d} -2", 2) for x, y, d in [(-16, -40, -8), (16, -60, 8), (-16, -80, -8), (16, -20, 8), (-30, -50, -6), (30, -70, 6)]) + fig(-120, GROUND, .8, "stand", pick(BLUE, O), "sad")
@sc("silky")
def _(): return kitten_(0, GROUND, 2.4, "#F4F4F4") + "".join(sparkle(x, y, 7, Y) for x, y in [(-60, -40), (60, -70), (80, -20)]) + fig(-120, GROUND, .8, "give", pick(P, O), "smile", pick(O, B))
@sc("scratchy")
def _(): return fig(0, GROUND, 1.2, "wave", "#C4553A", "sad") + "".join(ln(f"M{x} {y}l4 -4l4 4", 1.5, "#8E3B2A") for x, y in [(-12, 0), (0, 14), (4, -6), (-8, 30)]) + ln("M-40 -30l-10 -4M-40 -18h-12", 2.5, RED)
@sc("squishy")
def _(): return f'<g transform="translate(0 30) scale(1.3 .8)">' + S(cd(0, 0, 40), "#F4A6BD") + dot(-12, -6, 3) + dot(12, -6, 3) + ln("M-6 6q6 4 12 0", 2) + "</g>" + fig(-110, GROUND, .9, "give", pick(Y, G), "smile", kid=True)
@sc("stretchy")
def _(): return fig(0, GROUND, 1.2, "stand", pick(Y, G), "smile", kid=True) + S("M-20 30H20L24 70H6L0 44L-6 70H-24Z", BLUE) + arrow(-70, 50, -30, 50, RED, 3) + arrow(70, 50, 30, 50, RED, 3)
@sc("bouncy")
def _(): return ball(0, -60, 18, RED) + f'<path d="M-120 70Q-90 -60 -60 70Q-30 -30 0 70Q20 0 40 70" fill="none" stroke="{B}" stroke-width="2" stroke-dasharray="5 5"/>' + fig(110, GROUND, .8, "up", pick(Y, BLUE), "open", kid=True, flip=True)
@sc("rectangular")
def _(): return S(rd(-100, 10, 200, 14, 2), "#C68B59") + ln("M-90 24V70M90 24V70", 6, "#8B5A3C") + f'<rect x="-104" y="6" width="208" height="22" fill="none" stroke="{RED}" stroke-width="3" stroke-dasharray="6 5"/>'
@sc("circular")
def _(): return S(ed(0, 20, 90, 22), "#C68B59") + ln("M0 42V70", 8, "#8B5A3C") + "".join(fig(x, GROUND, .7, "sit", c, "smile", flip=f) for x, c, f in [(-110, O, False), (110, BLUE, True)])
@sc("glowing")
def _(): return f'<rect x="-174" y="-131" width="348" height="201" fill="#1E2A3A"/>' + "".join(tree(x, GROUND - 60, s).replace(G, "#2E5A44") for x, s in [(-130, .9), (-60, .7), (90, .9), (140, .7)]) + f'<circle cx="20" cy="-10" r="40" fill="#FFF3B0" opacity=".35"/><circle cx="20" cy="-10" r="14" fill="#FFF3B0"/>' + fig(-30, GROUND, .6, "point", pick(Y, O), "open", kid=True)
@sc("minty")
def _(): return fig(-20, GROUND, 1.2, "stand", pick(G, BLUE), "open") + S(rd(20, -20, 30, 12, 3), "#7BE0C0") + "".join(ln(f"M{x} -40q8 -6 16 0", 2.5, "#5EC9A8") for x in (20, 30)) + "".join(S(f"M{x} {y}q10 -14 20 0q-10 10 -20 0Z", G) for x, y in [(70, -70), (90, -50)])
@sc("smoky")
def _(): return S(ed(0, 50, 60, 12), "#3A4256") + ln("M60 50H120", 6, "#3A4256") + S(ed(0, 40, 30, 8), "#3E2416") + "".join(f'<circle cx="{x}" cy="{y}" r="{r}" fill="#9AA1B0" opacity=".7"/>' for x, y, r in [(-10, 10, 18), (14, -20, 24), (-20, -50, 28), (20, -80, 30)]) + fig(-120, GROUND, .9, "stand", pick(O, P), "open")
@sc("brightly")
def _(): return sun_(0, -40, 40) + "".join(ln(f"M{math.cos(a)*56:.0f} {-40+math.sin(a)*56:.0f}L{math.cos(a)*80:.0f} {-40+math.sin(a)*80:.0f}", 4, Y) for a in [i * .785 for i in range(8)]) + S("M-174 70V50Q0 40 174 50V70Z", "#9EC79F")
@sc("kindly")
def _(): return fig(-40, GROUND, 1.1, "point", pick(G, BLUE), "smile", "#D7DCE4") + fig(60, GROUND, .9, "stand", pick(Y, O), "smile", flip=True) + S(rd(60, -100, 60, 10, 2), "#8B5A3C") + ln("M60 -90V70", 3, "#8B5A3C") + arrow(70, -110, 110, -110, RED, 3) + suitcase_(100, GROUND, .5)
@sc("rudely")
def _(): return "".join(fig(x, GROUND, .8, "stand", c, "flat") for x, c in [(-100, BLUE), (-60, G), (0, P)]) + fig(-30, GROUND, .9, "walk", pick(RED, O), "smile") + arrow(10, -80, -20, -60, RED, 3) + txt(60, -40, "!", 24, RED) + S(rd(80, -40, 60, 110, 2), "#C68B59")
@sc("underwater")
def _(): return S(rd(-174, -60, 348, 130, 0), "#5E9ED6") + ln("M-174 -60q20 -8 40 0t40 0t40 0t40 0t40 0t40 0t40 0t40 0t40 0", 3, C) + f'<g transform="rotate(-80 0 10)">' + fig(0, 40, .9, "up", "#F3C64A", "smile") + "</g>" + bubbles_([(80, -20, 6), (90, -40, 5), (84, -56, 4)]) + goldfish_(110, 30, 1)
@sc("overhead")
def _(): return S(rd(-174, -131, 348, 201, 0), "#DDEFFF") + plane(20, -90, .8) + "".join(fig(x, GROUND, .8, "point", c, "open") for x, c in [(-60, Y), (20, BLUE)]) + cloud(-120, -60, .6)


# ---------- 追加の100語(18回目)の例文の絵 ----------
def medal_(x, y, s=1, col=Y):
    return ln(f"M{f(x-8*s)} {f(y-30*s)}L{f(x)} {f(y-10*s)}L{f(x+8*s)} {f(y-30*s)}", 3, RED) + S(cd(x, y, 10 * s), col) + star(x, y, 5 * s, C, 1.5)


def chest_(x, y, s=1, open_=True):
    o = S(rd(x - 34 * s, y - 34 * s, 68 * s, 34 * s, 3), "#8B5A3C") + ln(f"M{f(x-34*s)} {f(y-20*s)}H{f(x+34*s)}", 3, Y)
    if open_:
        o += S(f"M{f(x-34*s)} {f(y-34*s)}L{f(x-30*s)} {f(y-60*s)}H{f(x+30*s)}L{f(x+34*s)} {f(y-34*s)}Z", "#A0703C") + "".join(coin(x + a * s, y - 38 * s, 6 * s, Y) for a in (-18, -4, 10, 22)) + sparkle(x + 30 * s, y - 70 * s, 7, Y)
    return o


def pirate_hat(x, y, s=1):
    return S(f"M{f(x-26*s)} {f(y)}Q{f(x)} {f(y-30*s)} {f(x+26*s)} {f(y)}Z", B) + S(cd(x, y - 10 * s, 4 * s), C, 1)


def armor_helmet(x, y, s=1):
    return S(f"M{f(x-18*s)} {f(y+6*s)}V{f(y-10*s)}Q{f(x-18*s)} {f(y-26*s)} {f(x)} {f(y-26*s)}Q{f(x+18*s)} {f(y-26*s)} {f(x+18*s)} {f(y-10*s)}V{f(y+6*s)}Z", "#C9CED8") + ln(f"M{f(x-14*s)} {f(y-6*s)}H{f(x+14*s)}", 2) + S(f"M{f(x)} {f(y-26*s)}q{f(8*s)} {f(-14*s)} {f(16*s)} {f(-10*s)}", RED)


def bone_(x, y, s=1, rot=0):
    return f'<g transform="rotate({rot} {f(x)} {f(y)})">' + S(rd(x - 20 * s, y - 4 * s, 40 * s, 8 * s, 2), "#F4EBDD") + "".join(S(cd(x + a * s, y + b * s, 5 * s), "#F4EBDD") for a in (-20, 20) for b in (-4, 4)) + "</g>"


def blender_(x, y, s=1, fill="#F48C9B"):
    return S(rd(x - 22 * s, y - 20 * s, 44 * s, 20 * s, 4), "#5A6178") + S(f"M{f(x-18*s)} {f(y-20*s)}L{f(x-24*s)} {f(y-80*s)}H{f(x+24*s)}L{f(x+18*s)} {f(y-20*s)}Z", "#EAF6FF") + S(f"M{f(x-19*s)} {f(y-24*s)}L{f(x-22*s)} {f(y-56*s)}H{f(x+22*s)}L{f(x+19*s)} {f(y-24*s)}Z", fill) + S(rd(x - 26 * s, y - 88 * s, 52 * s, 8 * s, 3), "#5A6178")


def frame_(x, y, w, h, inner=""):
    return S(rd(x - w / 2 - 8, y - h / 2 - 8, w + 16, h + 16, 2), "#C68B59") + S(rd(x - w / 2, y - h / 2, w, h, 0), "#DDEFFF") + inner


def aircon_(x, y, s=1):
    return S(rd(x - 50 * s, y - 16 * s, 100 * s, 32 * s, 8), C) + ln(f"M{f(x-40*s)} {f(y+8*s)}H{f(x+40*s)}", 2, "#9AA1B0") + "".join(ln(f"M{f(x+a*s)} {f(y+20*s)}q{f(4*s)} {f(10*s)} 0 {f(20*s)}", 2, "#9CC8F0") for a in (-30, -10, 10, 30))


def mug_(x, y, s=1, col=BLUE):
    return S(rd(x - 16 * s, y - 34 * s, 32 * s, 34 * s, 4), col) + ln(f"M{f(x+16*s)} {f(y-26*s)}q{f(12*s)} 0 {f(12*s)} {f(10*s)}t{f(-12*s)} {f(10*s)}", 4, col)


def fries_(x, y, s=1):
    return "".join(S(rd(x + a * s, y - (36 + (a % 3) * 4) * s, 6 * s, 30 * s, 1), "#F3C64A") for a in range(-16, 16, 7)) + S(f"M{f(x-20*s)} {f(y-20*s)}H{f(x+20*s)}L{f(x+14*s)} {f(y+14*s)}H{f(x-14*s)}Z", RED)


def popsicle_(x, y, s=1, col=P, rot=0):
    return f'<g transform="rotate({rot} {f(x)} {f(y)})">' + S(rd(x - 2.5 * s, y, 5 * s, 22 * s, 2), "#E8C07D") + S(f"M{f(x-12*s)} {f(y)}V{f(y-36*s)}Q{f(x)} {f(y-48*s)} {f(x+12*s)} {f(y-36*s)}V{f(y)}Z", col) + "</g>"


def chipsbag_(x, y, s=1):
    return S(f"M{f(x-24*s)} {f(y)}L{f(x-28*s)} {f(y-60*s)}L{f(x-20*s)} {f(y-66*s)}H{f(x+20*s)}L{f(x+28*s)} {f(y-60*s)}L{f(x+24*s)} {f(y)}Z", RED) + S(cd(x, y - 34 * s, 12 * s), Y)


def jelly_(x, y, s=1, col="#F48C9B"):
    return S(f"M{f(x-26*s)} {f(y)}Q{f(x-28*s)} {f(y-40*s)} {f(x)} {f(y-44*s)}Q{f(x+28*s)} {f(y-40*s)} {f(x+26*s)} {f(y)}Z", col) + ln(f"M{f(x-14*s)} {f(y-30*s)}q4 -6 10 -6", 2, C)


def tangerine_(x, y, s=1, peeled=False):
    o = S(cd(x, y, 14 * s), "#F7A84A" if not peeled else "#F7C27A")
    if peeled:
        o += "".join(ln(f"M{f(x)} {f(y-14*s)}Q{f(x+a*s)} {f(y)} {f(x)} {f(y+14*s)}", 1.2, "#E08A2E") for a in (-10, -4, 4, 10))
    return o + S(f"M{f(x-3*s)} {f(y-14*s)}l3 -4l3 4Z", G)


def grapefruit_(x, y, s=1):
    return S(cd(x, y, 22 * s), "#F7C27A") + S(cd(x, y, 18 * s), "#F48C7A") + "".join(ln(f"M{f(x)} {f(y)}l{f(math.cos(a)*16*s)} {f(math.sin(a)*16*s)}", 1.5, "#F7C27A") for a in [i * 0.785 for i in range(8)])


def raspberry_(x, y, s=1):
    return "".join(S(cd(x + a * s, y + b * s, 3.4 * s), "#D9466A", 1.5) for a, b in [(-4, -4), (4, -4), (0, 0), (-4, 4), (4, 4), (0, 8), (0, -8)])


def beet_(x, y, s=1):
    return S(f"M{f(x-16*s)} {f(y)}Q{f(x-18*s)} {f(y+24*s)} {f(x)} {f(y+34*s)}Q{f(x+18*s)} {f(y+24*s)} {f(x+16*s)} {f(y)}Q{f(x)} {f(y-8*s)} {f(x-16*s)} {f(y)}Z", "#8B2E4A") + "".join(S(f"M{f(x)} {f(y-4*s)}Q{f(x+a*s)} {f(y-24*s)} {f(x+a*1.3*s)} {f(y-34*s)}Q{f(x+a*.3*s)} {f(y-20*s)} {f(x)} {f(y-4*s)}Z", G) for a in (-10, 0, 10))


def turnip_(x, y, s=1):
    return S(f"M{f(x-18*s)} {f(y)}Q{f(x-20*s)} {f(y+24*s)} {f(x)} {f(y+34*s)}Q{f(x+20*s)} {f(y+24*s)} {f(x+18*s)} {f(y)}Q{f(x)} {f(y-8*s)} {f(x-18*s)} {f(y)}Z", C) + S(f"M{f(x-16*s)} {f(y)}Q{f(x)} {f(y-6*s)} {f(x+16*s)} {f(y)}Q{f(x)} {f(y+8*s)} {f(x-16*s)} {f(y)}Z", "#C9A0E0", 1.5) + "".join(S(f"M{f(x)} {f(y-4*s)}Q{f(x+a*s)} {f(y-24*s)} {f(x+a*1.3*s)} {f(y-34*s)}Q{f(x+a*.3*s)} {f(y-20*s)} {f(x)} {f(y-4*s)}Z", G) for a in (-10, 0, 10))


def robin_(x, y, s=1):
    return bird(x, y, s, "#8B6A4A") + S(cd(x + 6 * s, y + 2 * s, 7 * s), "#E8743B", 1.5)


def woodpecker_(x, y, s=1):
    return S(ed(x, y, 10 * s, 18 * s), B) + S(cd(x + 4 * s, y - 20 * s, 9 * s), C) + S(f"M{f(x-2*s)} {f(y-28*s)}q8 -8 14 2Z", RED) + S(f"M{f(x+12*s)} {f(y-20*s)}l{f(14*s)} {f(2*s)}l{f(-14*s)} {f(4*s)}Z", "#5A6178") + dot(x + 6 * s, y - 22 * s, 1.5 * s) + ln(f"M{f(x-4*s)} {f(y+18*s)}l-6 10", 4, B)


def porcupine_(x, y, s=1):
    o = "".join(ln(f"M{f(x+math.cos(a)*20*s)} {f(y-16*s+math.sin(a)*14*s)}l{f(math.cos(a)*22*s)} {f(math.sin(a)*22*s)}", 2.5, "#5E4A3A") for a in [3.0 + i * .22 for i in range(15)])
    return o + S(ed(x, y - 16 * s, 26 * s, 16 * s), "#8B6A4A") + S(f"M{f(x+18*s)} {f(y-24*s)}Q{f(x+40*s)} {f(y-14*s)} {f(x+38*s)} {f(y-6*s)}L{f(x+18*s)} {f(y-4*s)}Z", "#A08A70") + dot(x + 38 * s, y - 8 * s, 2.5 * s) + dot(x + 28 * s, y - 16 * s, 1.8 * s)


def moose_(x, y, s=1):
    c = "#7A4A2E"
    o = horse(x, y, s, c) + "".join(S(f"M{f(x+a*s)} {f(y-84*s)}q{f(b*s)} {f(-16*s)} {f(b*2*s)} {f(-4*s)}l{f(-b*.4*s)} {f(-8*s)}l{f(-b*.4*s)} {f(6*s)}l{f(-b*.4*s)} {f(-8*s)}Z", "#C9A06B") for a, b in [(36, -14), (46, 14)])
    return o


def eel_(x, y, s=1):
    return ln(f"M{f(x-60*s)} {f(y)}q{f(15*s)} {f(-14*s)} {f(30*s)} 0t{f(30*s)} 0t{f(30*s)} 0t{f(30*s)} 0", 10 * s, "#5E6B4A") + dot(x + 56 * s, y - 2 * s, 1.8 * s)


def clam_(x, y, s=1):
    return S(f"M{f(x-16*s)} {f(y)}Q{f(x)} {f(y-22*s)} {f(x+16*s)} {f(y)}Z", "#D9C3A0") + "".join(ln(f"M{f(x)} {f(y)}L{f(x+a*s)} {f(y-14*s)}", 1.2, "#A08A70") for a in (-10, -4, 4, 10))


def shrimp_(x, y, s=1):
    return ln(f"M{f(x+16*s)} {f(y-6*s)}Q{f(x)} {f(y-20*s)} {f(x-14*s)} {f(y-6*s)}Q{f(x-20*s)} {f(y+6*s)} {f(x-8*s)} {f(y+8*s)}", 9 * s, "#F7A88A") + S(f"M{f(x-10*s)} {f(y+6*s)}l-8 6l8 2Z", "#F7A88A") + ln(f"M{f(x+20*s)} {f(y-8*s)}q12 -10 20 -4", 1.2)


def tadpole_(x, y, s=1, rot=0):
    return f'<g transform="rotate({rot} {f(x)} {f(y)})">' + ln(f"M{f(x)} {f(y)}q{f(-8*s)} {f(-4*s)} {f(-16*s)} 0t{f(-12*s)} 0", 3 * s, "#3A4256") + S(cd(x, y, 6 * s), "#3A4256") + "</g>"


def bamboo_(x, y, s=1, h=150):
    return S(rd(x - 6 * s, y - h * s, 12 * s, h * s, 4), "#7BC67E") + "".join(ln(f"M{f(x-6*s)} {f(y-k*s)}h{f(12*s)}", 2, "#4E9A5A") for k in range(30, int(h), 30)) + S(f"M{f(x+6*s)} {f(y-(h-30)*s)}q{f(20*s)} {f(-8*s)} {f(30*s)} {f(4*s)}q{f(-16*s)} {f(2*s)} {f(-30*s)} {f(-4*s)}Z", "#7BC67E")


def log_(x, y, s=1):
    return S(rd(x - 60 * s, y - 24 * s, 120 * s, 24 * s, 12 * s), "#8B5A3C") + S(ed(x + 58 * s, y - 12 * s, 8 * s, 12 * s), "#D9B38C") + ln(f"M{f(x+58*s)} {f(y-12*s)}m-3 0a3 4 0 1 0 6 0", 1.2, "#8B5A3C")


def stump_(x, y, s=1):
    return S(f"M{f(x-30*s)} {f(y)}L{f(x-24*s)} {f(y-30*s)}H{f(x+24*s)}L{f(x+30*s)} {f(y)}Z", "#8B5A3C") + S(ed(x, y - 30 * s, 24 * s, 7 * s), "#D9B38C") + f'<ellipse cx="{f(x)}" cy="{f(y-30*s)}" rx="{f(12*s)}" ry="{f(3.5*s)}" fill="none" stroke="#8B5A3C" stroke-width="1.5"/>'


def rose_(x, y, s=1):
    return ln(f"M{f(x)} {f(y)}V{f(y-60*s)}", 3, G) + "".join(S(f"M{f(x)} {f(y-b*s)}l{f(d*6*s)} {f(-3*s)}l{f(-d*6*s)} {f(-2*s)}Z", "#2F8F4E", 1) for b, d in [(14, 1), (26, -1), (40, 1)]) + S(cd(x, y - 66 * s, 10 * s), RED) + ln(f"M{f(x-4*s)} {f(y-68*s)}q4 -4 8 0", 1.5, "#B23A3F")


def rattle_(x, y, s=1, rot=0):
    return f'<g transform="rotate({rot} {f(x)} {f(y)})">' + S(rd(x - 3 * s, y, 6 * s, 26 * s, 3), Y) + S(cd(x, y - 10 * s, 12 * s), "#F48C9B") + dot(x - 4 * s, y - 12 * s, 2 * s, C) + dot(x + 4 * s, y - 8 * s, 2 * s, C) + "</g>"


def stroller_(x, y, s=1):
    return S(f"M{f(x-30*s)} {f(y-20*s)}H{f(x+30*s)}V{f(y-50*s)}Q{f(x+30*s)} {f(y-70*s)} {f(x)} {f(y-70*s)}H{f(x-10*s)}Z", "#5EA4C9") + S(cd(x - 20 * s, y - 6 * s, 7 * s), B) + S(cd(x + 24 * s, y - 6 * s, 7 * s), B) + ln(f"M{f(x-30*s)} {f(y-24*s)}L{f(x-50*s)} {f(y-60*s)}h{f(-10*s)}", 3, "#5A6178")


def cradle_(x, y, s=1):
    return S(f"M{f(x-50*s)} {f(y-40*s)}Q{f(x)} {f(y+10*s)} {f(x+50*s)} {f(y-40*s)}Z", "#C68B59") + ln(f"M{f(x-54*s)} {f(y-40*s)}H{f(x+54*s)}", 4, "#8B5A3C") + ln(f"M{f(x-40*s)} {f(y)}Q{f(x)} {f(y+10*s)} {f(x+40*s)} {f(y)}", 4, "#8B5A3C")


def tricycle_(x, y, s=1, col=RED):
    return S(cd(x + 24 * s, y - 18 * s, 18 * s), "none") + f'<circle cx="{f(x+24*s)}" cy="{f(y-18*s)}" r="{f(18*s)}" fill="none" stroke="{B}" stroke-width="4"/>' + f'<circle cx="{f(x-26*s)}" cy="{f(y-10*s)}" r="{f(10*s)}" fill="none" stroke="{B}" stroke-width="4"/>' + ln(f"M{f(x-26*s)} {f(y-10*s)}L{f(x+24*s)} {f(y-40*s)}V{f(y-18*s)}M{f(x+16*s)} {f(y-44*s)}h{f(14*s)}M{f(x-10*s)} {f(y-28*s)}h{f(14*s)}", 4, col)


def trampoline_(x, y, s=1):
    return S(ed(x, y - 30 * s, 70 * s, 12 * s), "#3A4256") + ln(f"M{f(x-60*s)} {f(y-26*s)}L{f(x-64*s)} {f(y)}M{f(x+60*s)} {f(y-26*s)}L{f(x+64*s)} {f(y)}M{f(x)} {f(y-20*s)}V{f(y)}", 4, "#9AA1B0") + f'<ellipse cx="{f(x)}" cy="{f(y-30*s)}" rx="{f(70*s)}" ry="{f(12*s)}" fill="none" stroke="{BLUE}" stroke-width="5"/>'


def frisbee_(x, y, s=1, col=O):
    return S(ed(x, y, 18 * s, 6 * s), col)


def grater_(x, y, s=1):
    return S(f"M{f(x-14*s)} {f(y)}L{f(x-10*s)} {f(y-50*s)}H{f(x+10*s)}L{f(x+14*s)} {f(y)}Z", "#C9CED8") + "".join(dot(x + a * s, y - b * s, 1.5 * s) for a in (-5, 0, 5) for b in (12, 22, 32, 42)) + ln(f"M{f(x-6*s)} {f(y-50*s)}v{f(-8*s)}h{f(12*s)}v{f(8*s)}", 3, "#5A6178")


def truck_box(x, y):
    return truck_(x, y, 1, BLUE)


def lightning_(x, y, s=1):
    return S(f"M{f(x)} {f(y)}L{f(x-14*s)} {f(y+40*s)}H{f(x)}L{f(x-10*s)} {f(y+80*s)}L{f(x+20*s)} {f(y+30*s)}H{f(x+6*s)}L{f(x+16*s)} {f(y)}Z", Y)


def bubble_(x, y, r, pop=False):
    if pop:
        return "".join(ln(f"M{f(x+math.cos(a)*r*.7)} {f(y+math.sin(a)*r*.7)}l{f(math.cos(a)*r*.5)} {f(math.sin(a)*r*.5)}", 2.5, "#5E9ED6") for a in [i * .785 for i in range(8)]) + "".join(drop(x + math.cos(a) * r * 1.4, y + math.sin(a) * r * 1.4, 3, "#9CC8F0") for a in (0.4, 2.0, 3.6, 5.2))
    return f'<circle cx="{f(x)}" cy="{f(y)}" r="{f(r)}" fill="#EAF6FF" fill-opacity=".7" stroke="{B}" stroke-width="2.5"/>' + ln(f"M{f(x-r*.5)} {f(y-r*.3)}q{f(r*.2)} {f(-r*.3)} {f(r*.5)} {f(-r*.3)}", 2, C)


def beachball_(x, y, r, col=RED):
    return S(cd(x, y, r), C) + S(f"M{f(x)} {f(y-r)}Q{f(x-r*.6)} {f(y)} {f(x)} {f(y+r)}Q{f(x-r)} {f(y)} {f(x)} {f(y-r)}Z", col, 2) + S(f"M{f(x)} {f(y-r)}Q{f(x+r*.6)} {f(y)} {f(x)} {f(y+r)}Q{f(x+r)} {f(y)} {f(x)} {f(y-r)}Z", BLUE, 2)


def sweater_(x, y, s=1, col=RED):
    return shirt(x, y, s, col)


def owlx(x, y, s=1):
    return owl_(x, y, s)


@sc("diver")
def _(): return S(rd(-174, -131, 348, 201, 0), "#3E7DD1") + f'<g transform="rotate(-70 -20 20)">' + fig(-20, 20, 1, "up", "#2E3650", "smile") + "</g>" + S(rd(-60, -10, 14, 30, 4), Y) + "".join(goldfish_(x, y, 1, f) for x, y, f in [(60, -40, True), (90, 0, True), (70, 30, True)]) + bubbles_([(-90, -60, 5), (-96, -80, 4)])
@sc("climber")
def _(): return S("M-174 70L-20 -60L60 0L174 70Z", "#9AA1B0") + S("M-36 -40L-20 -60L-4 -40Z", C) + fig(-20, -58, .6, "up", RED, "open") + flag_(6, -58, .45) + ln("M-20 -60Q20 0 60 60", 2, Y)
@sc("skater")
def _(): return S(rd(-174, 30, 348, 40, 0), "#DDEFFF") + fig(0, 40, 1.1, "up", pick(P, LAV), "smile", pick(O, B)) + S("M-14 0H14L30 18H-30Z", pick(P, LAV)) + ln("M-60 -60q-14 10 -10 26M60 -60q14 10 10 26", 2.5) + f'<ellipse cx="0" cy="50" rx="50" ry="8" fill="none" stroke="#9CC8F0" stroke-width="2"/>'
@sc("runner")
def _(): return S(rd(-174, 30, 348, 40, 0), "#C4553A") + ln("M-120 30V70", 4, C) + "".join(fig(x, GROUND, .7, "stand", c, "smile") for x, c in [(-60, RED), (-10, BLUE), (40, Y), (90, G)])
@sc("winner")
def _(): return S(rd(-30, 20, 60, 50, 2), Y) + S(rd(-90, 40, 60, 30, 2), "#C9CED8") + S(rd(30, 46, 60, 24, 2), "#D9A66B") + fig(0, 20, .8, "up", pick(RED, BLUE), "smile") + medal_(0, -6, .8) + txt(0, 56, "1", 20) + fig(-60, 40, .65, "stand", G, "smile") + fig(60, 46, .65, "stand", O, "smile")
@sc("coach")
def _(): return S(rd(-174, 40, 348, 30, 0), "#7BC67E") + fig(-80, GROUND, 1, "hold", "#2E3650", "open") + hat(-80, -16, .45, RED) + whistle_(-62, -12, .9) + ln("M-40 -30l12 -6M-38 -16h14", 2.5, "#5E9ED6") + "".join(fig(x, GROUND, .6, "run", c, "open", kid=True) for x, c in [(30, Y), (80, RED), (130, BLUE)])
@sc("pirate")
def _(): return S("M-174 70V40Q0 30 174 40V70Z", "#F4DCA8") + fig(-60, GROUND, 1, "up", "#C4553A", "open") + pirate_hat(-60, -26, 1) + S(ed(-66, -18, 5, 4), B) + chest_(40, GROUND, 1.2) + palm(140, GROUND, .6)
@sc("knight")
def _(): return horse(0, GROUND, 1.3, "#F4F4F4") + fig(-6, GROUND - 52, .8, "hold", "#C9CED8", "smile") + armor_helmet(-6, -55, .9) + ln("M20 -40l40 -40", 4, "#9AA1B0") + castle_(-120, GROUND, .5)
@sc("skin")
def _(): return S("M-174 70V40H174V70Z", "#F4DCA8") + sun_(110, -90, 22) + fig(-30, GROUND, 1.1, "hold", pick(RED, O), "smile") + S(rd(0, -20, 14, 26, 4), "#F3C64A") + S(rd(2, -28, 10, 8, 2), "#3D6AE0") + "".join(drop(x, y, 3, C) for x, y in [(-40, 0), (-30, -10)])
@sc("bone")
def _(): return put("dog", -20, 10, .6) + bone_(30, 40, 1.2, -20) + S(ed(-20, 56, 34, 14), "#F3C64A")
@sc("muscle")
def _(): return fig(0, GROUND, 1.2, "up", pick(RED, O), "smile") + S(cd(-20, -14, 10), "#FFE3C8") + S(cd(20, -14, 10), "#FFE3C8") + S(rd(-60, -80, 120, 8, 4), "#5A6178") + S(rd(-70, -90, 14, 28, 3), B) + S(rd(56, -90, 14, 28, 3), B)
@sc("pillowcase")
def _(): return bed_(0, GROUND, 1.3) + S(rd(-60, -10, 50, 26, 10), "#F4F4F4") + fig(80, GROUND, .9, "hold", pick(BLUE, G), "smile", flip=True) + S(rd(20, -20, 40, 26, 10), "#F8BBD0") + "".join(dot(x, y, 2, "#E5487A") for x, y in [(28, -12), (40, -4), (52, -12)])
@sc("blender")
def _(): return S(rd(-174, 40, 348, 10, 0), "#C68B59") + blender_(0, 40, 1.2) + "".join(S(cd(x, y, 7), c) for x, y, c in [(-6, -40, RED), (8, -50, Y), (-2, -58, P)]) + banana(-80, 20, 1.1) + strawberry_(70, 26, 1)
@sc("napkin")
def _(): return fig(-10, GROUND, 1.2, "hold", pick(G, BLUE), "smile", kid=True) + S(rd(14, -30, 28, 24, 2), C) + ln("M14 -18h28", 1.5, "#C9CED8") + plate(80, 40, .8)
@sc("tablecloth")
def _(): return S("M-100 0H100L110 40H-110Z", C) + "".join(S(rd(x, 0, 20, 40, 0), RED, 0) for x in range(-100, 100, 40)) + ln("M-90 40V70M90 40V70", 5, "#8B5A3C") + fig(130, GROUND, .8, "give", pick(P, O), "smile", pick(O, B), flip=True) + vase_(0, -2, .5)
@sc("picture frame")
def _(): return put("table", 0, GROUND - 40, .8) + frame_(0, -16, 70, 50, "".join(PP(x, -10, .3, "smile", c) for x, c in [(-20, O), (0, BLUE), (20, P)])) + heart(70, -70, .5)
@sc("wallpaper")
def _(): return S(rd(-174, -131, 348, 201, 0), "#FDE8EE") + "".join(S(cd(x, y, 8), c) + S(cd(x, y, 3), Y) for x in range(-150, 170, 60) for y, c in [(-100, P), (-40, LAV), (20, P)]) + sofa(0, GROUND, 1.2)
@sc("air conditioner")
def _(): return S(rd(-174, -131, 348, 201, 0), "#F4EBDD") + aircon_(0, -80, 1.2) + fig(-60, GROUND, 1, "point", pick(RED, O), "open") + sweat(-80, -40) + sun_(120, 0, 16)
@sc("socket")
def _(): return S(rd(-174, -131, 348, 201, 0), "#F4EBDD") + socket_(0, -20, 1.8) + fig(-100, GROUND, .8, "hold", pick(Y, O), "open", kid=True) + "".join(drop(x, y, 4, "#5E9ED6") for x, y in [(-70, -10), (-60, 0)]) + ln("M40 -70l40 40M80 -70l-40 40", 4, RED)
@sc("mug")
def _(): return fig(-30, GROUND, 1.2, "hold", pick(BLUE, G), "sleepy") + mug_(20, 0, 1.2, RED) + "".join(ln(f"M{x} -50q-6 -10 0 -20", 2, "#9AA1B0") for x in (14, 26))
@sc("fries")
def _(): return fries_(-20, 30, 1.6) + fig(80, GROUND, .9, "point", pick(G, Y), "open", kid=True, flip=True)
@sc("popsicle")
def _(): return sun_(110, -90, 20) + "".join(fig(x, GROUND, .8, "hold", c, "smile", kid=True) + popsicle_(x + 26, -10, 1, pc, 10) for x, c, pc in [(-90, Y, P), (0, BLUE, O)])
@sc("chips")
def _(): return chipsbag_(10, 40, 1.4) + "".join(S(ed(x, y, 8, 5), "#F3C64A") for x, y in [(-20, -40), (40, -50), (10, -60)]) + fig(-100, GROUND, 1, "up", pick(RED, O), "smile")
@sc("gum")
def _(): return fig(0, GROUND, 1.2, "stand", pick(P, Y), "smile", pick(O, B), kid=True) + S(cd(18, -34, 18), "#F8BBD0")
@sc("jelly")
def _(): return plate(0, 50, 1.8) + jelly_(0, 44, 1.5, "#4CAF7A") + ln("M-50 -20q-6 6 0 12M50 -20q6 6 0 12", 2.5)
@sc("tangerine")
def _(): return "".join(tangerine_(x, 40, 1.2) for x in (-80, -50)) + tangerine_(30, 20, 2, True) + S(f"M50 50q10 -10 20 0q10 -6 20 4", "#F7A84A") + fig(110, GROUND, .7, "hold", pick(G, BLUE), "smile", flip=True)
@sc("grapefruit")
def _(): return S(rd(-100, 40, 200, 26, 4), "#D9A66B") + grapefruit_(-20, 14, 1.4) + S(cd(40, 14, 30), "#F7C27A") + fig(120, GROUND, .8, "stand", pick(Y, O), "sad", flip=True)
@sc("raspberry")
def _(): return S(blob(-60, 0, 50, random.Random(3), .2), "#4CAF7A") + "".join(raspberry_(x, y, 1.2) for x, y in [(-80, -10), (-50, 10), (-30, -20)]) + fig(60, GROUND, 1, "hold", pick(P, Y), "smile", pick(O, B), flip=True) + basket_(20, GROUND, .6)
@sc("beet")
def _(): return "".join(beet_(x, 0, 1.6) for x in (-50, 40)) + S(rd(-100, 50, 200, 10, 2), "#8B5A3C")
@sc("turnip")
def _(): return S(rd(-174, 40, 348, 30, 0), "#8B5A3C") + turnip_(0, -20, 1.6) + fig(-70, GROUND, 1, "up", pick(O, Y), "open", kid=True) + sweat(-90, -60)
@sc("calf")
def _(): return S(f"M-174 {GROUND}V40Q0 30 174 40V{GROUND}Z", "#9EC79F") + cow(-20, GROUND, 1.1) + cow(50, GROUND, .55)
@sc("robin")
def _(): return tree(30, GROUND - 60, 1.4) + robin_(-10, -70, 1.4) + "".join(txt(x, y, "♪", 20, BLUE) for x, y in [(-50, -100), (-70, -80)])
@sc("sparrow")
def _(): return S(rd(-174, 50, 348, 20, 0), "#C9CED8") + "".join(bird(x, 40, 1, "#A07A5E") for x in (-60, 0, 60)) + "".join(dot(x, 56, 2.5, "#E8B86B") for x in (-40, -30, 20, 30, 80))
@sc("woodpecker")
def _(): return S(rd(-40, -131, 60, 201, 0), "#8B5A3C") + "".join(ln(f"M-30 {y}h40", 1.5, "#5E3B22") for y in (-100, -40, 20)) + woodpecker_(40, -40, 1.6) + ln("M24 -50l-8 -6M24 -40h-10", 2)
@sc("porcupine")
def _(): return porcupine_(-10, GROUND, 2) + tree(120, GROUND - 60, .6)
@sc("moose")
def _(): return pond(0, 60, 140, 12) + moose_(-20, GROUND - 6, 1.1) + "".join(tree(x, GROUND - 60, .6) for x in (-140, 140))
@sc("eel")
def _(): return S(rd(-174, -20, 348, 90, 0), "#5E9ED6") + eel_(-10, 20, 1.6) + "".join(ln(f"M{x} 70q-6 -20 4 -40", 3, "#4E9A5A") for x in (-150, -140, 140, 150))
@sc("clam")
def _(): return S("M-174 70V0H174V70Z", "#F4DCA8") + "".join(clam_(x, y, 1.2) for x, y in [(-40, 50), (20, 56), (60, 48)]) + fig(-120, GROUND, .8, "hold", pick(Y, O), "smile", kid=True) + bucket_(110, GROUND, .7)
@sc("shrimp")
def _(): return plate(0, 50, 1.6) + "".join(shrimp_(x, 30, 1.4) for x in (-30, 20)) + lemon(60, 40, .8) + fig(-130, GROUND, .8, "stand", pick(G, BLUE), "smile")
@sc("tadpole")
def _(): return pond(0, 30, 150, 40) + "".join(tadpole_(x, y, 1.2, r) for x, y, r in [(-60, 20, 10), (-10, 40, -20), (40, 20, 30), (80, 40, 0)]) + fig(-140, GROUND, .7, "point", pick(Y, O), "open", kid=True)
@sc("bamboo")
def _(): return "".join(bamboo_(x, GROUND, 1, h) for x, h in [(-120, 180), (-90, 160), (100, 170), (130, 150)]) + panda_(0, GROUND, 1.2) + S(rd(10, -20, 6, 40, 3), "#7BC67E")
@sc("vine")
def _(): return S(rd(-174, -131, 348, 201, 0), "#E8D7B5") + ln("M-20 70C-60 20 20 0 -20 -40S40 -90 0 -131", 4, "#4E9A5A") + "".join(S(f"M{x} {y}q12 -10 20 0q-10 8 -20 0Z", G) for x, y in [(-30, 30), (-10, -10), (-26, -50), (10, -90), (-40, 0)])
@sc("log")
def _(): return pond(0, 70, 170, 10) + log_(0, GROUND - 10, 1.2) + fig(-40, GROUND - 26, .8, "sit", pick(O, G), "smile") + fig(30, GROUND - 26, .8, "sit", pick(BLUE, P), "smile")
@sc("stump")
def _(): return stump_(0, GROUND, 1.6) + squirrel_(0, GROUND - 48, 1) + tree(-120, GROUND - 60, .7)
@sc("twig")
def _(): return S(rd(-174, -131, 348, 201, 0), "#DDEFFF") + bird(0, -20, 1.6, "#A07A5E", True) + ln("M20 -10l30 -8M36 -14l6 -8", 3, "#8B5A3C") + tree(-120, GROUND - 60, .8)
@sc("thorn")
def _(): return rose_(-20, GROUND, 1.8) + arrow(60, -10, 4, 0, RED, 3)
@sc("petal")
def _(): return blossom_tree(0, GROUND - 52, 1.1, P) + "".join(S(f"M{x} {y}q4 -6 8 0q-4 6 -8 0Z", P, 1.5) for x, y in [(-80, 10), (-50, 40), (60, 20), (90, 50), (20, 60), (-100, 60)])
@sc("root")
def _(): return S(rd(-174, 20, 348, 50, 0), "#8B5A3C") + tree(0, 20 - 60, 1.3) + ln("M0 20Q-40 40 -80 60M0 20Q20 50 60 66M0 20Q-10 50 -20 70M0 20Q50 30 100 40", 4, "#C68B59")
@sc("rattle")
def _(): return PP(-20, 10, 1.2, "smile", Y) + rattle_(40, 0, 1.4, 30) + ln("M60 -40l8 -6M66 -26h10", 2)
@sc("stroller")
def _(): return fig(-80, GROUND, 1, "hold", pick(P, G), "smile", pick(O, B)) + stroller_(10, GROUND, 1.3) + PP(16, -10, .3, "sleepy", Y)
@sc("cradle")
def _(): return cradle_(0, GROUND - 10, 1.4) + S(rd(-40, 4, 80, 10, 4), "#F8BBD0") + PP(-10, -6, .32, "sleepy", Y) + zz(50, -60, .7) + crescent(110, -90, .7)
@sc("tricycle")
def _(): return tricycle_(0, GROUND, 1.4) + fig(-6, GROUND - 26, .55, "hold", pick(Y, BLUE), "smile", kid=True)
@sc("jump rope")
def _(): return fig(0, 50, 1, "hold", pick(P, O), "smile", pick(O, B), kid=True) + ln("M-20 0Q-50 -120 0 -110Q50 -120 20 0", 2.5, RED)
@sc("trampoline")
def _(): return trampoline_(0, GROUND, 1.4) + fig(-20, -50, .6, "up", pick(Y, RED), "open", kid=True) + fig(30, -30, .6, "up", pick(BLUE, G), "smile", kid=True, flip=True)
@sc("frisbee")
def _(): return S(rd(-174, 40, 348, 30, 0), "#7BC67E") + put("dog", 40, -20, .5) + frisbee_(70, -36, 1.2) + fig(-110, GROUND, .9, "wave", pick(G, O), "smile") + ln("M-80 -40Q0 -80 60 -40", 2, B).replace('stroke-width="2"', 'stroke-width="2" stroke-dasharray="4 5"')
@sc("grate")
def _(): return plate(0, 50, 1.6) + ln("M-30 40q10 -10 20 0t20 0t20 0", 4, "#F3C64A") + grater_(20, -10, 1.2) + S(rd(10, -40, 20, 16, 3), "#F7D046") + "".join(ln(f"M{x} 0l-2 10", 2, "#F7D046") for x in (14, 22, 30))
@sc("mash")
def _(): return bowl(0, 50, 1.6, C) + S(ed(0, 26, 40, 8), "#F4E3A0") + ln("M10 20L40 -40", 4, "#9AA1B0") + ln("M0 20h20", 5, "#9AA1B0") + fig(-120, GROUND, .9, "hold", pick(P, Y), "smile", pick(O, B))
@sc("dribble")
def _(): return S(rd(-174, 40, 348, 30, 0), "#E8B86B") + fig(-20, GROUND, 1.1, "hold", pick(RED, BLUE), "smile") + ball(20, 40, 12, O) + ln("M20 0v20M14 4l-4 10M26 4l4 10", 1.5)
@sc("tackle")
def _(): return S(rd(-174, 40, 348, 30, 0), "#7BC67E") + f'<g transform="rotate(-30 0 70)">' + fig(-20, GROUND, 1, "run", RED, "open") + "</g>" + f'<g transform="rotate(20 40 70)">' + fig(40, GROUND, 1, "run", BLUE, "open", flip=True) + "</g>" + ball(80, 20, 10, "#8B5A3C") + "".join(ln(f"M{x} {y}l{d} -6", 3, RED) for x, y, d in [(0, -60, -6), (20, -64, 6)])
@sc("tidy up")
def _(): return books_shelf(-90, GROUND, 1) + fig(10, GROUND, 1, "give", pick(G, Y), "smile", kid=True) + box(90, GROUND, .8, BLUE, True) + "".join(sparkle(x, y, 7, Y) for x, y in [(60, -60), (120, -40)])
@sc("load")
def _(): return truck_(40, GROUND, 1.1, BLUE) + "".join(box(x, y, .6, "#C68B59") for x, y in [(-10, 20), (14, 20)]) + fig(-100, GROUND, 1, "hold", pick(O, G), "smile") + box(-66, -10, .5, "#C68B59")
@sc("unload")
def _(): return put("car", 40, 20, .6) + "".join(box(x, GROUND, .6, "#C68B59") for x in (-60, -30)) + suitcase_(-100, GROUND, .6) + fig(140, GROUND, .8, "hold", pick(BLUE, P), "smile", flip=True)
@sc("beep")
def _(): return microwave_(0, 40, 1.4) + S(rd(26, -20, 20, 8, 2), "#7BE0A0") + ln("M70 -30l14 -8M74 -16h18M70 -2l14 8", 3, RED) + fig(-130, GROUND, .8, "point", pick(G, O), "smile")
@sc("tick")
def _(): return wall_clock(0, -20, 1.6) + ln("M-70 -60q-8 8 0 16M70 -60q8 8 0 16", 2.5)
@sc("flash")
def _(): return f'<rect x="-174" y="-131" width="348" height="201" fill="#3A4256"/>' + cloud(-40, -100, 1.2, "#5A6178") + lightning_(-20, -80, 1.3) + put("house", 90, 40, .45)
@sc("twinkle")
def _(): return f'<rect x="-174" y="-131" width="348" height="201" fill="#2E3650"/>' + "".join(star(x, y, r, Y, 2) + ln(f"M{x-r-6} {y}h-6M{x+r+6} {y}h6M{x} {y-r-6}v-6", 1.5, Y) for x, y, r in [(-110, -90, 8), (-30, -60, 6), (40, -100, 9), (110, -50, 7)]) + S("M-174 70V40Q0 30 174 40V70Z", "#3A5A80")
@sc("leak")
def _(): return S("M-120 -60L0 -120L120 -60Z", "#C4553A") + S(rd(-100, -60, 200, 130, 0), "#F4EBDD") + "".join(drop(x, y, 5, "#5E9ED6") for x, y in [(-20, -40), (-20, -10), (30, -30)]) + bucket_(-20, GROUND, .8) + fig(80, GROUND, .8, "point", pick(G, O), "open", flip=True) + "".join(ln(f"M{x} {y}l-6 14", 2, "#5E9ED6") for x in range(-160, 170, 40) for y in (-110,))
@sc("thaw")
def _(): return sun_(100, -80, 26) + S("M-174 70V40Q-60 30 20 40V70Z", C) + S("M20 70V44Q100 40 174 50V70Z", "#9EC79F") + "".join(drop(x, y, 4, "#9CC8F0") for x, y in [(-40, 34), (0, 36), (-80, 32)]) + snowman_(-60, 44, .6).replace(C, "#EAF6FF")
@sc("steam")
def _(): return bowl(0, 40, 1.8, RED) + S(ed(0, 12, 50, 9), "#F7A84A") + "".join(f'<path d="M{x} 0q-14 -20 0 -40t0 -40" fill="none" stroke="#C9CED8" stroke-width="7" stroke-linecap="round"/>' for x in (-24, 0, 24))
@sc("sizzle")
def _(): return S(ed(0, 40, 60, 12), "#3A4256") + ln("M60 40H120", 6, "#3A4256") + S(rd(-30, 24, 60, 14, 4), "#8B4A2B") + "".join(ln(f"M{x} 10l-4 -10M{x+6} 8l4 -10", 2, "#F7A84A") for x in (-26, -6, 14)) + "".join(f'<circle cx="{x}" cy="{y}" r="2" fill="#F3C64A"/>' for x, y in [(-40, 10), (40, 6), (-10, -4), (24, -8)])
@sc("burst")
def _(): return bubble_(-60, -20, 30) + bubble_(50, -30, 30, True) + fig(-20, GROUND, .8, "point", pick(Y, O), "open", kid=True) + bubble_(-10, -80, 12)
@sc("inflate")
def _(): return fig(-50, GROUND, 1.1, "hold", pick(RED, G), "open") + beachball_(10, -20, 26) + sweat(-70, -60) + ln("M-30 -20h14", 3, "#9CC8F0")
@sc("deflate")
def _(): return f'<path d="M-30 30Q-60 -10 -10 -20Q30 -30 20 10Q10 40 -30 30Z" fill="#E5484D" stroke="{B}" stroke-width="3"/>' + ln("M-10 32q4 20 -6 38", 1.5) + ln("M30 -10l14 -6M30 0h16", 2.5, "#9AA1B0") + fig(100, GROUND, .8, "stand", pick(Y, BLUE), "sad", kid=True, flip=True)
@sc("shrink")
def _(): return washer_(-90, GROUND, .9) + fig(40, GROUND, 1.1, "hold", pick(BLUE, G), "sad") + shirt(76, -16, .35, RED) + txt(100, -60, "!", 22, RED)
@sc("dunk")
def _(): return glass_(20, 60, 2.2, C) + S(cd(20, -6, 14), "#C68B59") + "".join(dot(20 + a, -6 + b, 2, "#5E3B22") for a, b in [(-6, -4), (4, 2), (0, -8)]) + fig(-90, GROUND, 1, "hold", pick(O, Y), "smile", kid=True)
@sc("twirl")
def _(): return fig(0, GROUND, 1.1, "up", pick(P, LAV), "smile", pick(O, B), kid=True) + S("M-16 10H16L36 44H-36Z", pick(P, LAV)) + ln("M-60 30q-10 -20 6 -40M60 30q10 -20 -6 -40", 2.5) + sparkle(80, -60, 8, Y)
@sc("creep")
def _(): return S(rd(-174, 40, 348, 30, 0), "#9EC79F") + S(f"M-80 70Q-90 40 -70 36Q-50 30 -30 40L-10 34L-6 46L-30 50Q-50 60 -80 70Z", "#F0A35E") + S(cd(-10, 36, 12), "#F0A35E") + S("M-18 26l2 -10l7 7Z", "#F0A35E") + S("M-6 25l6 -9l3 9Z", "#F0A35E") + dot(-14, 34, 1.5) + dot(-6, 34, 1.5) + bird(70, 40, 1, BLUE) + ln("M-100 50l-30 -10", 5, "#F0A35E")
@sc("weave")
def _(): return fig(-50, GROUND - 2, 1, "sit", pick(G, O), "smile", pick(O, B)) + basket_(20, 60, 1.2) + ln("M10 20Q30 0 60 10", 3, "#C68B59")
@sc("lace")
def _(): return S(f"M-60 60V20Q-60 0 -30 0H0L40 30H60V60Z", RED) + S(rd(-60, 56, 124, 8, 3), B) + "".join(ln(f"M{-20+i*8} {6+i*6}l12 0", 2, C) for i in range(4)) + ln("M10 30q20 -20 30 -30M10 30q-10 -30 6 -40", 2, C) + fig(110, GROUND, .8, "point", pick(G, BLUE), "smile", flip=True)
@sc("hoot")
def _(): return f'<rect x="-174" y="-131" width="348" height="201" fill="#2E3650"/>' + S(cd(110, -90, 20), "#FFF3B0") + ln("M-174 0H60", 8, "#8B5A3C") + owl_(-30, 0, 1.4) + ln("M10 -50l14 -8M14 -36h16", 3, C)
@sc("soapy")
def _(): return S(rd(-90, 0, 180, 70, 6), "#C9CED8") + S(rd(-80, 10, 160, 50, 4), "#DDEFFF") + bubbles_([(-50, 4, 10), (-30, 0, 12), (-6, 6, 10), (20, 0, 13), (46, 4, 10), (64, 8, 8), (-60, -20, 6), (40, -24, 7)]) + S(ed(-20, 30, 20, 6), C)
@sc("grassy")
def _(): return S(f"M-174 {GROUND}V0Q0 -60 174 0V{GROUND}Z", "#7BC67E") + "".join(ln(f"M{x} {y}l-2 -8M{x+4} {y}l2 -8", 2, "#4E9A5A") for x, y in [(-140, 10), (-90, -10), (-40, -20), (40, -20), (100, -10), (140, 10), (-60, 30), (60, 30)]) + "".join(fig(x, -26, .5, "sit", c, "smile") for x, c in [(-14, O), (14, BLUE)])
@sc("cloudless")
def _(): return S(rd(-174, -131, 348, 201, 0), "#BFE0FF") + sun_(0, -60, 30) + S("M-174 70V40Q0 30 174 40V70Z", "#9EC79F")
@sc("chipped")
def _(): return cup(0, 40, 2.2, C) + S("M18 -4l10 0l-4 10Z", PAPER) + ln("M18 -4l6 10l4 -10", 2) + fig(110, GROUND, .8, "point", pick(O, G), "sad", flip=True)
@sc("scratched")
def _(): return S(rd(-100, -60, 200, 120, 10), RED) + S(cd(60, 0, 6), "#9AA1B0") + ln("M-60 -10l60 20M-50 0l50 16M-40 12l40 12", 2, C) + fig(140, GROUND, .7, "stand", pick(BLUE, G), "sad", flip=True)
@sc("patched")
def _(): return S("M-50 -70H50L60 70H16L0 -10L-16 70H-60Z", "#3D6AE0") + ln("M-50 -60H50", 3, "#2F4A86") + S(rd(-50, 14, 24, 22, 2), Y) + S(rd(26, 30, 22, 20, 2), RED) + ln("M-48 16h20v18h-20z", 1.5).replace(B, "#B5894A")
@sc("polka-dotted")
def _(): return umbrella(0, 40, 1.6, "#3D6AE0") + "".join(S(cd(x, y, 5), C, 1.5) for x, y in [(-30, 16), (-10, 8), (10, 10), (30, 18), (-18, 22), (18, 22)]) + fig(-120, GROUND, .8, "stand", pick(P, Y), "smile", pick(O, B))
@sc("plaid")
def _(): return fig(0, GROUND, 1.3, "stand", RED, "smile") + "".join(ln(f"M{x} -16V40", 2, "#8E2A2E") for x in (-10, 0, 10)) + "".join(ln(f"M-18 {y}H18", 2, "#2F4A86") for y in (0, 14, 28))
@sc("flowery")
def _(): return fig(0, GROUND, 1.2, "stand", "#FDE8EE", "smile", pick(O, B)) + S("M-18 -10H18L34 46H-34Z", "#FDE8EE") + "".join(S(cd(x, y, 5), c) + S(cd(x, y, 2), Y, 1) for x, y, c in [(-14, 0, RED), (8, 6, P), (-20, 30, LAV), (14, 34, RED), (0, 20, P), (-4, -6, LAV)])
@sc("feathery")
def _(): return chick_(0, GROUND, 3.2) + "".join(ln(f"M{x} {y}l4 -6", 1.5, "#E8A930") for x, y in [(-30, 20), (-24, 30), (-34, 36)])
@sc("scaly")
def _(): return S("M-90 70Q-90 30 -30 20Q50 10 80 40L90 70Z", "#9AA1B0") + lizard_(0, 16, 2) + "".join(f'<path d="M{x} {y}q4 4 8 0" fill="none" stroke="#2F8F4E" stroke-width="1.5"/>' for x in range(-34, 30, 10) for y in (10, 18))
@sc("hoarse")
def _(): return fig(-20, GROUND, 1.2, "hold", pick(BLUE, P), "sad") + S(rd(6, -40, 10, 30, 3), "#3A4256") + S(cd(11, -44, 7), "#5A6178") + ln("M30 -40q8 4 4 10q-6 6 4 12", 2, "#9AA1B0") + "".join(txt(x, y, "♪", 18, "#9AA1B0") for x, y in [(60, -70), (80, -50)])
@sc("breathless")
def _(): return S(rd(-174, 40, 348, 30, 0), "#C4553A") + ln("M60 40V70", 4, C) + fig(10, GROUND, 1.1, "hold", pick(RED, BLUE), "open") + sweat(-20, -60) + sweat(40, -50) + "".join(f'<path d="M{x} -20q8 -4 12 2" fill="none" stroke="#9AA1B0" stroke-width="2"/>' for x in (30, 36))
@sc("glittery")
def _(): return S(rd(-60, -60, 120, 100, 4), "#F8BBD0") + heart(0, -14, 1.2) + "".join(sparkle(x, y, r, Y) for x, y, r in [(-40, -40, 6), (40, -44, 7), (-36, 20, 5), (34, 24, 6), (0, -50, 5)]) + fig(-130, GROUND, .8, "hold", pick(Y, P), "smile", pick(O, B), kid=True)
@sc("toasty")
def _(): return fireplace_(-60, GROUND, .9) + fig(60, GROUND - 2, 1, "sit", pick(RED, O), "smile") + S(rd(30, 30, 60, 30, 6), "#F8BBD0") + mug_(86, 34, .6, Y)
@sc("heavily")
def _(): return f'<rect x="-174" y="-131" width="348" height="201" fill="#7A8BA0"/>' + "".join(ln(f"M{x} {y}l-8 22", 2.5, "#DDEFFF") for x in range(-170, 175, 18) for y in (-120, -80, -40, 0)) + fig(0, GROUND, .8, "hold", pick(Y, O), "sad") + umbrella(14, 0, 1.2, BLUE)
@sc("evenly")
def _(): return S(rd(-60, -20, 120, 70, 6), "#E8B86B") + S(rd(-52, -12, 104, 54, 4), "#F7E3A0") + knife(80, -30, .9, 60) + ln("M-50 -6H50M-50 10H50M-50 26H50", 1.5, "#E8C547")
@sc("inside out")
def _(): return fig(0, GROUND, 1.3, "stand", "#C9CED8", "open") + S(rd(-6, -10, 12, 8, 1), C) + ln("M-18 0l6 4M18 0l-6 4M0 -6v30", 1.5, "#9AA1B0") + fig(110, GROUND, .8, "point", pick(G, O), "smile", flip=True) + txt(70, -70, "!", 22, RED)
@sc("hand in hand")
def _(): return S(rd(-174, 40, 348, 30, 0), "#9EC79F") + fig(-26, GROUND, 1.1, "walk", pick(P, O), "smile", pick(O, B)) + fig(26, GROUND, 1.1, "walk", pick(BLUE, G), "smile", flip=True) + ln("M-8 -4h16", 6, "#FFE3C8") + heart(0, -100, .4)
@sc("side by side")
def _(): return bench(0, GROUND, 1.6) + fig(-20, GROUND - 26, .8, "sit", pick(Y, RED), "smile", kid=True) + fig(20, GROUND - 26, .8, "sit", pick(BLUE, G), "smile", kid=True)


# ---------- 追加の100語(19回目)の例文の絵 ----------
def cowboy_hat(x, y, s=1, col="#B5794A"):
    return S(ed(x, y, 26 * s, 6 * s), col) + S(f"M{f(x-14*s)} {f(y)}Q{f(x-14*s)} {f(y-22*s)} {f(x)} {f(y-18*s)}Q{f(x+14*s)} {f(y-22*s)} {f(x+14*s)} {f(y)}Z", col)


def axe_(x, y, s=1, rot=0):
    return f'<g transform="rotate({rot} {f(x)} {f(y)})">' + ln(f"M{f(x)} {f(y)}V{f(y+50*s)}", 5 * s, "#8B5A3C") + S(f"M{f(x)} {f(y)}H{f(x+20*s)}Q{f(x+24*s)} {f(y+10*s)} {f(x+20*s)} {f(y+20*s)}H{f(x)}Z", "#9AA1B0") + "</g>"


def roller_(x, y, s=1, rot=0):
    return f'<g transform="rotate({rot} {f(x)} {f(y)})">' + S(rd(x - 16 * s, y - 6 * s, 32 * s, 12 * s, 5), "#F3C64A") + ln(f"M{f(x)} {f(y+6*s)}V{f(y+40*s)}", 3, "#5A6178") + "</g>"


def bulb_(x, y, s=1, on=True):
    return (f'<circle cx="{f(x)}" cy="{f(y)}" r="{f(26*s)}" fill="#FFF3B0" opacity=".6"/>' if on else "") + S(cd(x, y, 12 * s), "#FFF3B0" if on else C) + S(rd(x - 6 * s, y + 10 * s, 12 * s, 8 * s, 1), "#9AA1B0")


def dryer_(x, y, s=1):
    return S(rd(x - 6 * s, y - 20 * s, 34 * s, 14 * s, 6), RED) + S(rd(x + 4 * s, y - 8 * s, 10 * s, 20 * s, 3), RED)


def chandelier_(x, y, s=1):
    return ln(f"M{f(x)} {f(y-60*s)}V{f(y-20*s)}", 2) + ln(f"M{f(x-40*s)} {f(y)}Q{f(x)} {f(y+20*s)} {f(x+40*s)} {f(y)}", 4, Y) + "".join(candle(x + a * s, y + (4 if abs(a) < 30 else -2) * s, .5 * s) for a in (-40, -14, 14, 40)) + "".join(S(ed(x + a * s, y + 22 * s, 3 * s, 6 * s), "#DDEFFF", 1.5) for a in (-26, 0, 26))


def rocking_(x, y, s=1):
    return ln(f"M{f(x-40*s)} {f(y)}Q{f(x)} {f(y+12*s)} {f(x+40*s)} {f(y-6*s)}", 5, "#8B5A3C") + ln(f"M{f(x-26*s)} {f(y+2*s)}V{f(y-30*s)}H{f(x+20*s)}V{f(y+4*s)}M{f(x+20*s)} {f(y-30*s)}L{f(x+30*s)} {f(y-90*s)}", 5, "#8B5A3C") + "".join(ln(f"M{f(x+22*s+i*2*s)} {f(y-40*s-i*10*s)}h{f(-8*s)}", 3, "#8B5A3C") for i in range(4))


def nightstand_(x, y, s=1):
    return S(rd(x - 26 * s, y - 50 * s, 52 * s, 50 * s, 2), "#C68B59") + ln(f"M{f(x-26*s)} {f(y-26*s)}H{f(x+26*s)}", 2) + S(cd(x, y - 38 * s, 2.5 * s), Y) + S(cd(x, y - 14 * s, 2.5 * s), Y)


def lbasket_(x, y, s=1):
    return S(f"M{f(x-30*s)} {f(y-40*s)}H{f(x+30*s)}L{f(x+24*s)} {f(y)}H{f(x-24*s)}Z", "#E8D7B5") + "".join(ln(f"M{f(x-28*s)} {f(y-k*s)}H{f(x+28*s)}", 1.5, "#C9B48A") for k in (10, 20, 30))


def iboard_(x, y, s=1):
    return S(f"M{f(x-60*s)} {f(y-50*s)}H{f(x+50*s)}Q{f(x+70*s)} {f(y-46*s)} {f(x+50*s)} {f(y-42*s)}H{f(x-60*s)}Z", "#9CC8F0") + ln(f"M{f(x-40*s)} {f(y-42*s)}L{f(x+20*s)} {f(y)}M{f(x+20*s)} {f(y-42*s)}L{f(x-40*s)} {f(y)}", 3, "#9AA1B0")


def cpin_(x, y, s=1, col=RED):
    return S(rd(x - 3 * s, y - 4 * s, 6 * s, 18 * s, 2), col)


def coatrack_(x, y, s=1):
    return ln(f"M{f(x)} {f(y)}V{f(y-110*s)}M{f(x-20*s)} {f(y)}L{f(x)} {f(y-14*s)}L{f(x+20*s)} {f(y)}M{f(x)} {f(y-104*s)}l{f(-14*s)} {f(-8*s)}M{f(x)} {f(y-104*s)}l{f(14*s)} {f(-8*s)}M{f(x)} {f(y-90*s)}l{f(-14*s)} {f(-6*s)}", 4, "#8B5A3C")


def mitten_(x, y, s=1, col=RED):
    return S(f"M{f(x-10*s)} {f(y)}V{f(y-20*s)}Q{f(x-10*s)} {f(y-30*s)} {f(x)} {f(y-30*s)}Q{f(x+10*s)} {f(y-30*s)} {f(x+10*s)} {f(y-20*s)}V{f(y)}Z", col) + S(ed(x - 12 * s, y - 14 * s, 4 * s, 7 * s), col) + S(rd(x - 11 * s, y - 2 * s, 22 * s, 6 * s, 2), C)


def sneaker_(x, y, s=1, col=BLUE):
    return S(f"M{f(x-30*s)} {f(y)}V{f(y-16*s)}Q{f(x-30*s)} {f(y-24*s)} {f(x-16*s)} {f(y-24*s)}L{f(x+6*s)} {f(y-12*s)}H{f(x+24*s)}Q{f(x+32*s)} {f(y-12*s)} {f(x+32*s)} {f(y)}Z", col) + S(rd(x - 32 * s, y - 2 * s, 66 * s, 6 * s, 3), C) + ln(f"M{f(x-12*s)} {f(y-20*s)}l6 4M{f(x-6*s)} {f(y-22*s)}l6 4", 1.5, C)


def sandal_(x, y, s=1, col=O):
    return S(ed(x, y, 30 * s, 8 * s), col) + ln(f"M{f(x-10*s)} {f(y-2*s)}Q{f(x)} {f(y-16*s)} {f(x+10*s)} {f(y-2*s)}", 4, "#8B5A3C")


def bowtie_(x, y, s=1, col=RED):
    return S(f"M{f(x)} {f(y)}L{f(x-12*s)} {f(y-7*s)}V{f(y+7*s)}Z", col) + S(f"M{f(x)} {f(y)}L{f(x+12*s)} {f(y-7*s)}V{f(y+7*s)}Z", col) + S(cd(x, y, 3 * s), col)


def taco_(x, y, s=1):
    return S(f"M{f(x-30*s)} {f(y)}A{f(30*s)} {f(30*s)} 0 0 1 {f(x+30*s)} {f(y)}Z", "#E8C07D") + "".join(S(cd(x + a * s, y - 24 * s - b * s, 5 * s), c, 1.5) for a, b, c in [(-16, 0, G), (-4, 4, RED), (10, 0, Y), (18, -6, G)])


def hotdog_(x, y, s=1):
    return S(rd(x - 30 * s, y - 8 * s, 60 * s, 16 * s, 8 * s), "#E8B86B") + S(rd(x - 34 * s, y - 12 * s, 68 * s, 10 * s, 5 * s), "#C4553A") + ln(f"M{f(x-24*s)} {f(y-8*s)}q6 -6 12 0t12 0t12 0t12 0", 2.5, Y)


def tofu_(x, y, s=1):
    return S(rd(x - 8 * s, y - 8 * s, 16 * s, 16 * s, 2), C)


def onigiri_(x, y, s=1):
    return S(f"M{f(x)} {f(y-30*s)}Q{f(x+30*s)} {f(y+10*s)} {f(x+20*s)} {f(y+14*s)}H{f(x-20*s)}Q{f(x-30*s)} {f(y+10*s)} {f(x)} {f(y-30*s)}Z", C) + S(rd(x - 12 * s, y - 2 * s, 24 * s, 16 * s, 2), "#2E3A2E")


def cheesecake_(x, y, s=1):
    return S(f"M{f(x-30*s)} {f(y)}V{f(y-24*s)}L{f(x+30*s)} {f(y-40*s)}V{f(y-16*s)}Z", "#F7E3A0") + S(f"M{f(x-30*s)} {f(y)}H{f(x+30*s)}V{f(y-16*s)}Z", "#F7E3A0") + S(rd(x - 30 * s, y - 4 * s, 60 * s, 6 * s, 2), "#C68B59")


def pomegranate_(x, y, s=1, half=True):
    o = S(cd(x, y, 22 * s), "#C0392B") + S(f"M{f(x-5*s)} {f(y-22*s)}l2 -8h6l2 8Z", "#C0392B")
    if half:
        o += S(cd(x, y, 17 * s), "#F4E3D0", 0) + "".join(S(cd(x + a * s, y + b * s, 3 * s), "#E5484D", 1) for a, b in [(-8, -6), (0, -10), (8, -6), (-10, 2), (-2, 0), (6, 4), (10, 0), (-6, 8), (2, 10)])
    return o


def mint_(x, y, s=1):
    return ln(f"M{f(x)} {f(y)}V{f(y-50*s)}", 2.5, "#4E9A5A") + "".join(S(f"M{f(x)} {f(y-b*s)}q{f(d*16*s)} {f(-10*s)} {f(d*22*s)} {f(2*s)}q{f(-d*12*s)} {f(6*s)} {f(-d*22*s)} {f(-2*s)}Z", "#5EC98A") for b, d in [(10, 1), (20, -1), (32, 1), (42, -1)])


def orca_(x, y, s=1, rot=0):
    o = S(f"M{f(x-50*s)} {f(y)}Q{f(x-30*s)} {f(y-24*s)} {f(x+20*s)} {f(y-20*s)}Q{f(x+50*s)} {f(y-14*s)} {f(x+54*s)} {f(y)}Q{f(x+20*s)} {f(y+14*s)} {f(x-50*s)} {f(y)}Z", B) + S(f"M{f(x)} {f(y-20*s)}L{f(x+6*s)} {f(y-44*s)}L{f(x+14*s)} {f(y-20*s)}Z", B)
    o += S(ed(x + 34 * s, y - 8 * s, 7 * s, 3 * s), C, 0) + S(f"M{f(x-10*s)} {f(y+6*s)}Q{f(x+20*s)} {f(y+12*s)} {f(x+44*s)} {f(y+4*s)}Q{f(x+20*s)} {f(y+2*s)} {f(x-10*s)} {f(y+6*s)}Z", C, 0)
    o += S(f"M{f(x-48*s)} {f(y)}l{f(-14*s)} {f(-12*s)}l{f(2*s)} {f(24*s)}Z", B)
    return f'<g transform="rotate({rot} {f(x)} {f(y)})">{o}</g>'


def chameleon_(x, y, s=1, col=G):
    return ln(f"M{f(x-26*s)} {f(y-14*s)}q{f(-16*s)} {f(4*s)} {f(-14*s)} {f(16*s)}q{f(2*s)} {f(6*s)} {f(8*s)} {f(2*s)}", 4 * s, col) + S(ed(x, y - 16 * s, 28 * s, 14 * s), col) + S(f"M{f(x+20*s)} {f(y-28*s)}L{f(x+44*s)} {f(y-18*s)}L{f(x+24*s)} {f(y-6*s)}Z", col) + S(cd(x + 30 * s, y - 20 * s, 5 * s), C) + dot(x + 31 * s, y - 20 * s, 2 * s) + ln(f"M{f(x-10*s)} {f(y-4*s)}l-4 8M{f(x+12*s)} {f(y-4*s)}l4 8", 3, col)


def goose_(x, y, s=1):
    return ln(f"M{f(x-6*s)} {f(y-10*s)}v10M{f(x+6*s)} {f(y-10*s)}v10", 3, O) + S(ed(x, y - 24 * s, 26 * s, 16 * s), C) + S(f"M{f(x-26*s)} {f(y-26*s)}l{f(-10*s)} {f(-6*s)}l{f(4*s)} {f(10*s)}Z", C) + ln(f"M{f(x+16*s)} {f(y-32*s)}Q{f(x+24*s)} {f(y-56*s)} {f(x+18*s)} {f(y-66*s)}", 7 * s + 5, B) + S(ed(x, y - 24 * s, 26 * s, 16 * s), C) + ln(f"M{f(x+16*s)} {f(y-32*s)}Q{f(x+24*s)} {f(y-56*s)} {f(x+18*s)} {f(y-66*s)}", 7 * s, C) + S(cd(x + 20 * s, y - 68 * s, 7 * s), C) + S(f"M{f(x+26*s)} {f(y-70*s)}l{f(10*s)} {f(3*s)}l{f(-10*s)} {f(3*s)}Z", O) + dot(x + 21 * s, y - 70 * s, 1.5 * s)


def turkey_(x, y, s=1):
    o = "".join(S(ed(x - 10 * s + math.cos(a) * 30 * s, y - 40 * s + math.sin(a) * 30 * s, 9 * s, 18 * s), c) for a, c in zip([3.4 + i * .35 for i in range(7)], [RED, O, Y, "#8B5A3C", Y, O, RED]))
    return o + S(ed(x, y - 28 * s, 22 * s, 20 * s), "#8B5A3C") + S(cd(x + 16 * s, y - 50 * s, 8 * s), "#C9A08A") + S(ed(x + 18 * s, y - 40 * s, 3 * s, 6 * s), RED) + dot(x + 18 * s, y - 52 * s, 1.5 * s) + S(f"M{f(x+24*s)} {f(y-50*s)}l6 2l-6 2Z", Y) + ln(f"M{f(x-4*s)} {f(y-8*s)}v8M{f(x+6*s)} {f(y-8*s)}v8", 2.5, O)


def bull_(x, y, s=1):
    return cow(x, y, s).replace(C, "#5E3B22")


def hyena_(x, y, s=1):
    c = "#C9A06B"
    return wolf_(x, y, s).replace("#9AA1B0", c).replace("#8C939F", c) + "".join(dot(x + a * s, y - b * s, 2 * s, "#5E3B22") for a, b in [(-20, 30), (-6, 34), (8, 28), (-14, 22)])


def meerkat_(x, y, s=1):
    c = "#D9B38C"
    return S(ed(x, y - 30 * s, 10 * s, 28 * s), c) + S(cd(x, y - 62 * s, 9 * s), c) + S(ed(x - 4 * s, y - 62 * s, 3 * s, 3.5 * s), "#5E3B22") + S(ed(x + 4 * s, y - 62 * s, 3 * s, 3.5 * s), "#5E3B22") + dot(x - 4 * s, y - 62 * s, 1.2 * s, C) + dot(x + 4 * s, y - 62 * s, 1.2 * s, C) + ln(f"M{f(x-6*s)} {f(y-44*s)}l-4 6M{f(x+6*s)} {f(y-44*s)}l4 6", 3, c)


def urchin_(x, y, s=1):
    return "".join(ln(f"M{f(x)} {f(y)}l{f(math.cos(a)*24*s)} {f(math.sin(a)*24*s)}", 2, "#3A2E60") for a in [i * .4 for i in range(16)] if math.sin(a) < .3) + S(f"M{f(x-16*s)} {f(y)}A{f(16*s)} {f(16*s)} 0 0 1 {f(x+16*s)} {f(y)}Z", "#4A3A70")


def boulder_(x, y, s=1):
    return S(blob(x, y - 40 * s, 50 * s, random.Random(91), .12), "#9AA1B0") + ln(f"M{f(x-20*s)} {f(y-50*s)}q10 6 20 0", 2, "#7A8190")


def hailstones(pts):
    return "".join(S(cd(x, y, r), "#EAF6FF", 1.8) for x, y, r in pts)


def domino_(x, y, s=1, rot=0):
    return f'<g transform="rotate({rot} {f(x)} {f(y)})">' + S(rd(x - 8 * s, y - 40 * s, 16 * s, 40 * s, 2), C) + ln(f"M{f(x-8*s)} {f(y-20*s)}h{f(16*s)}", 1.5) + dot(x, y - 30 * s, 2 * s) + dot(x - 3 * s, y - 12 * s, 1.6 * s) + dot(x + 3 * s, y - 8 * s, 1.6 * s) + "</g>"


def dartboard_(x, y, s=1):
    return "".join(f'<circle cx="{f(x)}" cy="{f(y)}" r="{f(r*s)}" fill="{c}" stroke="{B}" stroke-width="2.5"/>' for r, c in [(40, B), (32, "#E8D7B5"), (22, RED), (12, "#E8D7B5"), (5, G)])


def dart_(x, y, s=1, rot=0):
    return f'<g transform="rotate({rot} {f(x)} {f(y)})">' + ln(f"M{f(x)} {f(y)}h{f(30*s)}", 3, "#5A6178") + S(f"M{f(x+24*s)} {f(y)}l{f(10*s)} {f(-8*s)}v{f(16*s)}Z", RED) + "</g>"


def pinwheel_(x, y, s=1, rot=0):
    o = ln(f"M{f(x)} {f(y)}V{f(y+70*s)}", 3, "#8B5A3C")
    o += f'<g transform="rotate({rot} {f(x)} {f(y)})">' + "".join(f'<g transform="rotate({a} {f(x)} {f(y)})">' + S(f"M{f(x)} {f(y)}L{f(x)} {f(y-30*s)}Q{f(x+20*s)} {f(y-20*s)} {f(x)} {f(y)}Z", c) + "</g>" for a, c in [(0, RED), (90, Y), (180, BLUE), (270, G)]) + "</g>"
    return o + S(cd(x, y, 4 * s), C)


def snowglobe_(x, y, s=1, shake=True):
    o = S(rd(x - 30 * s, y - 14 * s, 60 * s, 14 * s, 4), "#8B5A3C") + f'<circle cx="{f(x)}" cy="{f(y-40*s)}" r="{f(32*s)}" fill="#DDEFFF" stroke="{B}" stroke-width="3"/>'
    o += mini_house(x, y - 18 * s, .7 * s, RED, "#8B5A3C")
    if shake:
        o += "".join(dot(x + a * s, y - b * s, 1.8 * s, C) for a, b in [(-14, 56), (8, 60), (16, 44), (-20, 40), (0, 50), (-6, 30), (20, 30)])
    return o


def musicbox_(x, y, s=1):
    return S(rd(x - 34 * s, y - 30 * s, 68 * s, 30 * s, 3), "#C68B59") + S(f"M{f(x-34*s)} {f(y-30*s)}L{f(x-30*s)} {f(y-60*s)}H{f(x+30*s)}L{f(x+34*s)} {f(y-30*s)}Z", "#E0B888") + fig(x, y - 30 * s, .35 * s, "up", P, "smile") + ln(f"M{f(x+34*s)} {f(y-16*s)}h{f(10*s)}v{f(-8*s)}", 3, Y)


def rduck_(x, y, s=1):
    return S(ed(x, y, 18 * s, 10 * s), Y) + S(cd(x + 10 * s, y - 14 * s, 9 * s), Y) + S(f"M{f(x+18*s)} {f(y-14*s)}l{f(8*s)} {f(2*s)}l{f(-8*s)} {f(3*s)}Z", O) + dot(x + 12 * s, y - 16 * s, 1.5 * s) + S(f"M{f(x-18*s)} {f(y-4*s)}l{f(-6*s)} {f(-8*s)}l{f(8*s)} {f(4*s)}Z", Y)


def harmonica_(x, y, s=1):
    return S(rd(x - 24 * s, y - 6 * s, 48 * s, 12 * s, 2), "#C9CED8") + "".join(S(rd(x - 20 * s + i * 8 * s, y - 2 * s, 4 * s, 4 * s, 0), "#3A4256", 1) for i in range(5))


@sc("cowboy")
def _(): return S(f"M-174 {GROUND}V40Q0 30 174 40V{GROUND}Z", "#E8C07D") + horse(0, GROUND, 1.3, "#8B5A3C") + fig(-6, GROUND - 52, .8, "hold", RED, "smile") + cowboy_hat(-6, -54, .9) + cactus_(-130, GROUND, .7)
@sc("ballerina")
def _(): return S(rd(-174, 40, 348, 30, 0), "#C68B59") + fig(0, 40, 1.1, "up", P, "smile", pick(O, B)) + S("M-14 0H14L34 16H-34Z", P)
@sc("lumberjack")
def _(): return tree(40, GROUND - 60, 1.4) + fig(-60, GROUND, 1.1, "hold", "#C0392B", "smile") + axe_(-24, -10, 1, -60) + "".join(ln(f"M{x} 60l6 -6", 2, "#D9B38C") for x in (10, 18))
@sc("painter")
def _(): return S(rd(20, -131, 154, 201, 0), "#E8D7B5") + S(rd(20, -131, 80, 201, 0), "#9CC8F0") + fig(-60, GROUND, 1.1, "point", C, "smile") + hat(-60, -26, .5, C) + roller_(-10, -40, 1, 60) + bucket_(-110, GROUND, .6)
@sc("zookeeper")
def _(): return giraffe_(60, GROUND, 1.1) + fig(-60, GROUND, 1, "up", "#6B8E23", "smile") + hat(-60, -24, .45, "#6B8E23") + S(blob(-40, -60, 12, random.Random(2), .3), G)
@sc("electrician")
def _(): return ladder_(0, GROUND, 100, .9) + fig(0, -10, .8, "up", "#3D6AE0", "smile") + helmet_(0, -78, .9, Y) + bulb_(-20, -112, .8) + ln("M-20 -131V-122", 2)
@sc("hairdresser")
def _(): return S(rd(-60, 0, 70, 10, 2), "#3A4256") + ln("M-25 10V70", 6, "#9AA1B0") + fig(-25, 10, .8, "sit", C, "smile", pick(O, B)) + fig(60, GROUND, 1, "hold", pick(P, LAV), "smile", pick(O, B), flip=True) + dryer_(4, -60, 1) + "".join(ln(f"M{x} -58l-10 2", 2, "#9AA1B0") for x in (0, -2))
@sc("dimple")
def _(): return bigface(0, -10, 1.6, "smile", pick(O, B)) + S(cd(-22, 0, 3), "#E88A9A") + S(cd(22, 0, 3), "#E88A9A") + arrow(70, 0, 30, 0, RED, 3)
@sc("mustache")
def _(): return bigface(0, -10, 1.6, "smile") + S("M-24 -2Q-12 -12 0 -4Q12 -12 24 -2Q12 6 0 0Q-12 6 -24 -2Z", "#5E3B22")
@sc("doorstep")
def _(): return S(rd(-60, -110, 120, 160, 2), "#B5794A") + S(cd(40, -30, 5), Y) + S(rd(-80, 50, 160, 20, 0), "#C9CED8") + box(0, 50, .8, "#C68B59") + ln("M-20 16H20M0 16V44", 3, "#E8C07D")
@sc("chandelier")
def _(): return S(rd(-174, -131, 348, 201, 0), "#F4EBDD") + S(rd(-174, -131, 348, 14, 0), "#E8D7B5") + chandelier_(0, -50, 1.4) + put("table", 0, GROUND - 40, .8)
@sc("rocking chair")
def _(): return rocking_(0, GROUND - 4, 1.2) + fig(-4, GROUND - 22, 1, "hold", pick(LAV, P), "smile", "#D7DCE4") + S(rd(18, -4, 20, 12, 4), RED) + ln("M24 -10l6 -10M32 -8l4 -12", 1.5, "#9AA1B0")
@sc("nightstand")
def _(): return bed_(-50, GROUND, 1) + nightstand_(80, GROUND, 1.2) + lamp_(80, 10, .7)
@sc("laundry basket")
def _(): return lbasket_(40, GROUND, 1.6) + shirt(40, -10, .4, BLUE) + sock_(60, -20, .6) + fig(-70, GROUND, 1, "give", pick(Y, O), "smile", kid=True) + shirt(-34, -20, .35, RED)
@sc("ironing board")
def _(): return iboard_(0, GROUND, 1.4) + shirt(-10, -14, .45, C) + S(f"M30 0Q30 -14 50 -14H70V0Z", "#5EA4C9") + fig(110, GROUND, .9, "hold", pick(G, O), "smile", flip=True)
@sc("clothespin")
def _(): return ln("M-150 -60H150", 2) + "".join(sock_(x, -40, .9) + cpin_(x - 4, -62, 1, c) for x, c in [(-90, RED), (-30, BLUE), (30, Y)]) + fig(110, GROUND, .9, "up", pick(P, G), "smile", pick(O, B))
@sc("coat rack")
def _(): return coatrack_(0, GROUND, 1.3) + hat(-18, -114, .45, RED) + S(f"M10 -108H30L36 -50H4Z", BLUE) + fig(-100, GROUND, .9, "point", pick(G, Y), "smile")
@sc("bathrobe")
def _(): return S(rd(80, -131, 94, 201, 0), "#DDEFFF") + bubbles_([(110, -40, 8), (130, -20, 6)]) + fig(-10, GROUND, 1.1, "stand", "#F4F4F4", "smile") + S("M-18 -6H18L24 64H-24Z", "#F4F4F4") + ln("M-14 20H14", 4, "#9CC8F0") + S(rd(-20, -60, 40, 14, 6), C)
@sc("vest")
def _(): return fig(0, GROUND, 1.3, "stand", C, "smile") + S("M-18 -14H-4L-6 40H-20Z", RED) + S("M18 -14H4L6 40H20Z", RED) + "".join(dot(2, y, 2) for y in (6, 18, 30))
@sc("overalls")
def _(): return S(f"M-174 {GROUND}V40H174V{GROUND}Z", "#9EC79F") + fig(0, GROUND, 1.2, "hold", "#F4EBDD", "smile") + S("M-14 0H14V40L20 70H4L0 50L-4 70H-20L-14 40Z", "#3D6AE0") + ln("M-12 0L-14 -16M12 0L14 -16", 3, "#3D6AE0") + hat(0, -34, .5, Y)
@sc("mittens")
def _(): return "".join(snowflake(x, y, 6) for x, y in [(-120, -80), (110, -90), (130, -30)]) + mitten_(-30, 30, 2, RED) + f'<g transform="translate(80 0) scale(-1 1)">' + mitten_(50, 30, 2, RED) + "</g>"
@sc("earmuffs")
def _(): return bigface(0, -10, 1.6, "smile", pick(O, B)) + ln("M-40 -30Q0 -90 40 -30", 5, P) + S(cd(-40, -20, 14), P) + S(cd(40, -20, 14), P) + "".join(snowflake(x, y, 6) for x, y in [(-110, -80), (110, -70)])
@sc("sneakers")
def _(): return box(80, GROUND, 1, "#F4EBDD", True) + sneaker_(-40, 50, 1.4, BLUE) + sneaker_(10, 66, 1.4, BLUE)
@sc("sandals")
def _(): return S("M-174 -10H174V20H-174Z", "#5E9ED6") + S("M-174 70V20H174V70Z", "#F4DCA8") + sandal_(-30, 50, 1.4) + sandal_(30, 56, 1.4) + sun_(110, -90, 18)
@sc("bow tie")
def _(): return fig(0, GROUND, 1.3, "stand", "#2E3650", "smile", kid=True) + S("M-6 -4L0 6L6 -4Z", C) + bowtie_(0, -2, 1.3)
@sc("taco")
def _(): return plate(0, 50, 1.6) + taco_(0, 40, 1.4) + fig(-120, GROUND, .9, "hold", pick(O, G), "open")
@sc("hot dog")
def _(): return S(rd(-174, 20, 348, 50, 0), "#7BC67E") + fig(-40, GROUND, 1.1, "hold", pick(RED, BLUE), "open") + hotdog_(6, -10, .8) + "".join(fig(x, -60, .3, "up", c, "open") for x, c in [(60, Y), (90, BLUE), (120, RED)]) + S(rd(40, -40, 100, 10, 0), "#9AA1B0")
@sc("meatball")
def _(): return plate(0, 50, 1.8) + ln("M-40 36q10 -20 20 0t20 0t20 0t20 0", 3, "#F3C64A") + "".join(S(cd(x, y, 10), "#8B4A2B") for x, y in [(-20, 26), (4, 20), (26, 28)]) + fork_(80, -20, 1, 30)
@sc("seaweed")
def _(): return plate(0, 50, 1.6) + onigiri_(-26, 30, 1.2) + onigiri_(30, 30, 1.2)
@sc("tofu")
def _(): return bowl(0, 50, 1.8, "#8B4A2B") + S(ed(0, 20, 52, 9), "#D9A66B") + "".join(tofu_(x, y, 1) for x, y in [(-20, 18), (2, 14), (22, 20)]) + ln("M-34 12h10M30 14h10", 3, G)
@sc("cheesecake")
def _(): return plate(0, 50, 1.6) + cheesecake_(0, 44, 1.4) + fork_(70, 0, 1, 30) + fig(-130, GROUND, .8, "point", pick(P, Y), "smile", pick(O, B))
@sc("pomegranate")
def _(): return S(rd(-100, 40, 200, 26, 4), "#D9A66B") + pomegranate_(-40, 14, 1.4, False) + pomegranate_(40, 14, 1.4, True)
@sc("blackberry")
def _(): return S(blob(-60, 0, 50, random.Random(13), .2), "#4CAF7A") + "".join(S(cd(x, y, 7), "#3A2E50") for x, y in [(-80, -10), (-50, 10), (-30, -20)]) + basket_(20, GROUND, .7) + fig(90, GROUND, 1, "hold", pick(Y, O), "smile", flip=True) + S(rd(-174, 50, 348, 20, 0), "#C9A06B")
@sc("mint")
def _(): return S(rd(-40, 20, 80, 50, 4), "#C4553A") + "".join(mint_(x, 20, 1.2) for x in (-20, 0, 20)) + "".join(ln(f"M{x} -60q8 -6 4 -14", 2, "#5EC98A") for x in (-30, 0, 30)) + fig(110, GROUND, .8, "stand", pick(G, BLUE), "smile", flip=True)
@sc("orca")
def _(): return S(rd(-174, 20, 348, 50, 0), "#3E7DD1") + orca_(0, -30, 1.4, -25) + "".join(drop(x, y, 4, "#9CC8F0") for x, y in [(-60, 10), (-40, 0), (40, 6), (60, 14)])
@sc("chameleon")
def _(): return ln("M-174 30Q0 20 174 40", 7, "#8B5A3C") + chameleon_(-60, 30, 1.3, G) + chameleon_(60, 34, 1.3, "#F08A3C")
@sc("goose")
def _(): return S(rd(-174, 40, 348, 30, 0), "#9EC79F") + goose_(-60, GROUND, 1.5) + fig(80, GROUND, .8, "run", pick(Y, O), "open", kid=True) + lines_fast(0, -10, 2, 30, 12)
@sc("turkey")
def _(): return S(rd(-174, 40, 348, 30, 0), "#C9A06B") + turkey_(0, GROUND, 1.6)
@sc("bull")
def _(): return S(f"M-174 {GROUND}V40Q0 30 174 40V{GROUND}Z", "#E8C07D") + bull_(0, GROUND, 1.4)
@sc("hyena")
def _(): return S(f"M-174 {GROUND}V40Q0 30 174 40V{GROUND}Z", "#E8C07D") + hyena_(-10, GROUND, 1.2)
@sc("meerkat")
def _(): return S(f"M-174 {GROUND}V40Q0 30 174 40V{GROUND}Z", "#E8C07D") + "".join(meerkat_(x, GROUND - 6, s) for x, s in [(-40, 1.3), (0, 1.4), (40, 1.2)]) + S(ed(0, 66, 70, 8), "#C9A06B")
@sc("sea urchin")
def _(): return S(rd(-174, -131, 348, 201, 0), "#5E9ED6") + S("M-174 70V40Q0 30 174 44V70Z", "#E8D7A0") + urchin_(0, 50, 2) + fig(-120, 40, .6, "point", "#2E3650", "open")
@sc("swamp")
def _(): return S(rd(-174, 0, 348, 70, 0), "#6B7F4A") + "".join(ln(f"M{x} 30q-6 -30 4 -60", 3, "#4E6B3A") for x in (-150, -140, 120, 140, 150)) + frog_(-40, 30, 1) + frog_(50, 40, .8) + S(ed(0, 40, 30, 6), "#4E9A5A")
@sc("dune")
def _(): return S(rd(-174, -131, 348, 201, 0), "#FDE6C8") + S("M-174 70Q-100 -10 0 -40Q80 -10 174 30V70Z", "#E8C07D") + fig(-10, -36, .5, "up", pick(RED, BLUE), "smile") + fig(30, -26, .5, "walk", pick(Y, G), "smile") + sun_(120, -100, 18)
@sc("boulder")
def _(): return S(rd(-174, 30, 348, 40, 0), "#9AA1B0") + boulder_(0, GROUND, 1.6) + put("car", 120, 20, .35) + txt(110, -30, "!", 22, RED)
@sc("hail")
def _(): return cloud(0, -100, 1.4, "#9AA1B0") + hailstones([(-80, -40, 5), (-40, -20, 6), (10, -50, 5), (50, -10, 6), (90, -40, 5), (-60, 20, 6), (30, 30, 5), (70, 50, 6), (-20, 50, 5)]) + umbrella(-100, 70, .5, RED)
@sc("fog")
def _(): return ln("M-174 0H174", 6, "#C4553A") + "".join(ln(f"M{x} 0V70", 4, "#C4553A") for x in range(-160, 170, 50)) + "".join(f'<rect x="-174" y="{y}" width="348" height="20" rx="10" fill="#FFFFFF" opacity=".8"/>' for y in (-60, -20, 10, 40))
@sc("tide")
def _(): return S("M-174 70V0H174V70Z", "#F4DCA8") + S("M40 -10Q100 0 174 -20V70H120Q90 20 40 -10Z", "#5E9ED6") + arrow(80, 30, 140, 30, C, 3) + "".join(S(ed(x, y, 5, 3), "#C9B48A") for x, y in [(-60, 20), (-20, 40), (20, 10)]) + shell_(-100, 40, .8)
@sc("domino")
def _(): return S(rd(-174, 50, 348, 20, 0), "#C68B59") + "".join(domino_(-120 + i * 26, 50, 1.2, min(70, max(0, 70 - i * 18))) for i in range(9))
@sc("dart")
def _(): return dartboard_(90, -30, 1.2) + dart_(30, -30, 1.4, 0) + fig(-100, GROUND, 1, "point", pick(G, BLUE), "flat") + lines_fast(-30, -30, 2, 20, 8)
@sc("pinwheel")
def _(): return pinwheel_(20, -30, 1.4, 20) + "".join(ln(f"M{x} {y}q20 -8 40 0", 3, "#9AA1B0") for x, y in [(-140, -60), (-130, -20)]) + fig(-60, GROUND, .8, "hold", pick(Y, O), "smile", kid=True)
@sc("snow globe")
def _(): return snowglobe_(20, 40, 1.4) + fig(-80, GROUND, 1, "hold", pick(P, LAV), "open", pick(O, B), kid=True) + ln("M-30 -40q-8 8 0 16M70 -40q8 8 0 16", 2.5)
@sc("music box")
def _(): return musicbox_(0, 50, 1.6) + "".join(txt(x, y, "♪", 20, BLUE) for x, y in [(60, -60), (80, -30), (-60, -50)])
@sc("rubber duck")
def _(): return bathtub_(0, GROUND, 1.5) + S(rd(-84, 2, 168, 8, 3), "#9CC8F0") + rduck_(0, -6, 1.4) + bubbles_([(-50, -6, 8), (50, -10, 7)])
@sc("harmonica")
def _(): return fig(-20, GROUND, 1.2, "hold", pick(BLUE, G), "smile", "#D7DCE4") + harmonica_(-2, -16, 1) + "".join(txt(x, y, "♪", 22, BLUE) for x, y in [(50, -60), (80, -40)])
@sc("salute")
def _(): return flag_(80, GROUND, 1.1) + fig(-40, GROUND, 1.2, "wave", "#4E6B3A", "flat") + S(rd(-58, -40, 36, 8, 3), "#4E6B3A")
@sc("high-five")
def _(): return S(rd(-174, 40, 348, 30, 0), "#7BC67E") + fig(-30, GROUND, 1.1, "wave", pick(RED, O), "smile", flip=True) + fig(30, GROUND, 1.1, "wave", pick(BLUE, G), "smile") + "".join(ln(f"M{math.cos(a)*14:.0f} {-66+math.sin(a)*14:.0f}l{math.cos(a)*8:.0f} {math.sin(a)*8:.0f}", 3, Y) for a in (-2.6, -1.6, -0.6))
@sc("hoist")
def _(): return ln("M40 70V-120", 4, "#9AA1B0") + S("M42 -118H90V-90H42Z", RED) + ln("M36 -110V40", 1.5) + fig(-30, GROUND, 1, "up", pick(G, O), "smile") + fig(-80, GROUND, .9, "up", pick(Y, BLUE), "smile")
@sc("trim")
def _(): return bigface(0, -10, 1.6, "smile", "#5E3B22") + S(rd(-40, -50, 80, 14, 4), "#5E3B22") + scissors_(46, -50, .7) + "".join(ln(f"M{x} -30l2 6", 2, "#5E3B22") for x in (-20, 0, 18))
@sc("curl")
def _(): return bed_(0, GROUND, 1.3) + S(f"M-30 10a26 20 0 1 0 52 0a26 20 0 1 0 -52 0Z", "#9AA1B0") + S(cd(22, 2, 12), "#9AA1B0") + S("M14 -6l2 -10l7 7Z", "#9AA1B0") + ln("M-28 14q-6 -14 10 -20", 5, "#9AA1B0") + zz(50, -30, .7)
@sc("dye")
def _(): return bigface(0, -10, 1.6, "smile", "#F48CB4") + sparkle(-60, -60, 8, Y) + sparkle(60, -60, 8, Y) + S(rd(70, 10, 24, 40, 4), "#F48CB4")
@sc("spray")
def _(): return "".join(ln(f"M{x} 70V20", 3, G) + S(blob(x, 10, 16, random.Random(x), .3), "#4CAF7A") for x in (40, 90)) + fig(-60, GROUND, 1, "hold", pick(P, O), "smile", pick(O, B)) + S(rd(-34, -26, 14, 24, 3), "#5EA4C9") + "".join(dot(x, y, 2, "#5E9ED6") for x, y in [(-10, -20), (0, -16), (10, -12), (4, -24), (16, -20), (20, -8)])
@sc("stick")
def _(): return envelope(0, 0, 1.6) + stamp(40, -20, .8, RED) + arrow(80, -60, 50, -30, RED, 3)
@sc("clip")
def _(): return "".join(S(rd(-50 + i * 4, -60 + i * 4, 100, 120, 2), C) for i in range(3)) + ln("M-30 -70v24h12v-20", 3, "#9AA1B0") + fig(120, GROUND, .8, "point", pick(BLUE, O), "smile", flip=True)
@sc("pin")
def _(): return S(rd(-90, -90, 180, 140, 4), "#C68B59") + S(rd(-80, -80, 160, 120, 2), "#D9A66B") + S(rd(-40, -50, 70, 50, 2), C) + PP(-6, -26, .4, "smile", Y) + S(cd(-6, -50, 5), RED) + S(rd(40, -70, 30, 30, 2), "#FFF3B0") + S(cd(55, -70, 4), BLUE)
@sc("roll over")
def _(): return S(rd(-174, 40, 348, 30, 0), "#7BC67E") + "".join(ln(f"M{a} {b}l{c} -22", 7, "#F3C64A") for a, b, c in [(-14, 30, -4), (4, 26, -2), (24, 26, 4), (40, 32, 8)]) + S(ed(14, 46, 46, 20), "#F3C64A") + S(ed(14, 42, 28, 10), "#FFF3D6") + put("dog", -46, 34, .4) + ln("M-80 -10a40 40 0 0 1 70 -10", 2, B).replace('stroke-width="2"', 'stroke-width="2" stroke-dasharray="4 4"')
@sc("lie down")
def _(): return sofa(0, GROUND, 1.5) + f'<g transform="rotate(-90 0 20)">' + fig(0, 20, .9, "stand", pick(BLUE, G), "sleepy") + "</g>" + fig(110, GROUND, .8, "point", pick(P, O), "smile", pick(O, B), flip=True)
@sc("squat")
def _(): return S(rd(-174, 50, 348, 20, 0), "#C9A06B") + fig(-20, GROUND + 20, 1, "sit", pick(G, O), "open", kid=True) + ant_(50, 52, 1.4)
@sc("trudge")
def _(): return f'<rect x="-174" y="-131" width="348" height="201" fill="#DDEFFF"/>' + S("M-174 70V20Q0 10 174 20V70Z", C) + "".join(fig(x, 40, .8, "walk", c, "sad") + hat(x, -27, .4, c) for x, c in [(-50, RED), (30, BLUE)]) + S("M-174 70V40Q0 30 174 40V70Z", C) + "".join(snowflake(x, y, 6) for x, y in [(-120, -90), (100, -100), (0, -60)])
@sc("glide")
def _(): return pond(0, 50, 160, 20) + swan_(0, 44, 1.4) + ln("M-120 50q20 -6 40 0", 2, C) + lines_fast(-110, 20, 2, 30, 10)
@sc("soar")
def _(): return S(rd(-174, -131, 348, 201, 0), "#DDEFFF") + eagle_(20, -40, 1.4) + put("mountain", -80, 40, .5) + cloud(100, 20, .6)
@sc("swoop")
def _(): return f'<rect x="-174" y="-131" width="348" height="201" fill="#2E3650"/>' + S("M-174 70V50H174V70Z", "#3A5A80") + f'<g transform="rotate(30 -30 -40)">' + owl_(-30, -40, 1) + "</g>" + mouse_(60, 50, 1) + arrow(-10, -10, 40, 30, C, 2)
@sc("pant")
def _(): return sun_(110, -90, 24) + put("dog", -10, 0, .6) + S(ed(-6, 30, 8, 12), "#F48C9B") + sweat(-50, -40) + S(ed(-10, 60, 40, 14), "#F3C64A")
@sc("growl")
def _(): return put("dog", -40, 0, .6) + S(ed(-40, 56, 36, 16), "#F3C64A") + ln("M0 -10l14 -8M4 4h18M0 18l14 8", 3, RED) + fig(110, GROUND, .9, "stand", "#3A4256", "open", flip=True)
@sc("neigh")
def _(): return S(f"M-174 {GROUND}V40Q0 30 174 40V{GROUND}Z", "#9EC79F") + horse(-20, GROUND, 1.3, "#C68B59") + ln("M60 -60l14 -8M64 -46h16M60 -32l14 8", 3, RED)
@sc("moo")
def _(): return S(f"M-174 {GROUND}V40Q0 30 174 40V{GROUND}Z", "#9EC79F") + cow(-20, GROUND, 1.3) + ln("M50 -50l14 -8M54 -36h16M50 -22l14 8", 3, RED)
@sc("quack")
def _(): return pond(0, 60, 150, 14) + "".join(duck_(x, 60, 1.1) for x in (-50, 30)) + ln("M-20 -20l12 -8M-18 -6h14M60 -20l12 -8M62 -6h14", 3, RED)
@sc("slam")
def _(): return S(rd(-40, -110, 100, 180, 2), "#B5794A") + S(cd(40, -20, 5), Y) + ln("M-50 -80l-14 -10M-54 -50h-18M-50 -20l-14 10M70 -80l14 -10M74 -50h18", 3, RED) + txt(110, -90, "!", 24, RED) + fig(-120, GROUND, .8, "stand", pick(Y, BLUE), "open", kid=True)
@sc("creak")
def _(): return f'<rect x="-174" y="-131" width="348" height="201" fill="#3A3460"/>' + "".join(S(rd(-120 + i * 40, 50 - i * 30, 60, 10, 1), "#8B5A3C") for i in range(5)) + fig(-60, 20, .7, "walk", pick(Y, O), "sad", kid=True) + ln("M-30 40l-6 8M-20 40l0 10M-10 40l6 8", 2, Y)
@sc("rustle")
def _(): return tree(0, GROUND - 60, 1.5) + "".join(ln(f"M{x} {y}q20 -8 40 0", 3, "#9AA1B0") for x, y in [(-160, -80), (-160, -40), (110, -60)]) + "".join(S(f"M{x} {y}q8 -8 16 0q-8 6 -16 0Z", G) for x, y in [(80, -20), (100, 10), (60, 30)])
@sc("sugary")
def _(): return "".join(cupcake_(x, 50, 1.1) for x in (-60, 0)) + donut_(60, 30, 1.4, P) + "".join(S(rd(x, y, 6, 6, 1), C, 1.5) for x, y in [(-20, -60), (30, -50), (10, -70)])
@sc("buttery")
def _(): return plate(0, 50, 1.6) + croissant_(-10, 30, 1.3) + S(rd(40, 10, 30, 20, 3), "#F7E37A") + knife(80, -20, .7, 40)
@sc("cheesy")
def _(): return pizza_(0, 20, 1.6) + "".join(ln(f"M{x} 10q4 30 -2 50", 4, "#F7D046") for x in (-30, 0, 30)) + fig(110, GROUND, .8, "hold", pick(O, Y), "smile", flip=True)
@sc("fruity")
def _(): return cup(0, 40, 1.4) + "".join(S(cd(x, y, 6), c) for x, y, c in [(-60, -40, RED), (-40, -60, O), (40, -60, Y), (60, -40, P)]) + ln("M-10 -20q-6 -10 0 -20M10 -20q-6 -10 0 -20", 2, "#9AA1B0") + strawberry_(80, 40, 1) + lemon(-80, 40, 1)
@sc("woolly")
def _(): return bigface(0, -10, 1.6, "smile", pick(O, B)) + S("M-40 -24Q-40 -76 0 -76Q40 -76 40 -24Z", RED) + S(rd(-42, -30, 84, 12, 6), "#F4F4F4") + S(cd(0, -80, 10), "#F4F4F4") + "".join(ln(f"M{x} -64v20", 1.5, "#B23A3F") for x in (-24, -12, 0, 12, 24)) + "".join(snowflake(x, y, 6) for x, y in [(-110, -80), (110, -70)])
@sc("crumbly")
def _(): return cookie_(0, 10, 2) + "".join(S(blob(x, y, 4, random.Random(x + 7), .3), "#E8B86B") for x, y in [(-30, 50), (-10, 56), (20, 52), (40, 58), (0, 46)])
@sc("mossy")
def _(): return S(rd(-174, 40, 348, 30, 0), "#9CC8F0") + "".join(S(blob(x, 40, r, random.Random(x), .15), "#9AA1B0") + S(f"M{x-r} {40-r*.4}Q{x} {40-r*1.2} {x+r} {40-r*.4}Q{x} {40-r*.8} {x-r} {40-r*.4}Z", "#6FA84E") for x, r in [(-80, 30), (0, 36), (90, 28)]) + fig(140, GROUND, .6, "stand", pick(Y, O), "open", kid=True)
@sc("thorny")
def _(): return S(blob(0, 20, 60, random.Random(22), .25), "#3F7A3A") + "".join(S(f"M{x} {y}l6 -10l4 10Z", "#C9A06B", 1.5) for x, y in [(-40, 0), (-10, -20), (20, -10), (40, 20), (-20, 30), (10, 40)]) + "".join(S(cd(x, y, 6), RED) for x, y in [(-30, -10), (30, 0)]) + fig(-140, GROUND, .7, "stand", pick(BLUE, G), "sad")
@sc("leafless")
def _(): return f'<rect x="-174" y="-131" width="348" height="201" fill="#E4E6F0"/>' + "".join(ln(f"M{x} 70V-20M{x} 10l-20 -30M{x} -10l20 -30M{x} -20l-10 -20", 4, "#8B5A3C") for x in (-90, 0, 90)) + S("M-174 70V50Q0 40 174 50V70Z", C) + "".join(snowflake(x, y, 5) for x, y in [(-130, -90), (60, -100)])
@sc("newborn")
def _(): return bed_(0, GROUND, 1.2) + S(rd(-30, 0, 60, 24, 10), "#F8BBD0") + PP(-20, 0, .35, "sleepy", "#FFE3C8") + fig(100, GROUND, .9, "stand", pick(P, LAV), "smile", pick(O, B), flip=True) + heart(60, -60, .5)
@sc("puzzled")
def _(): return fig(0, GROUND, 1.2, "point", pick(BLUE, G), "flat") + txt(-40, -80, "?", 30) + txt(40, -90, "?", 22) + S(cd(24, -20, 6), "#FFE3C8")
@sc("amazed")
def _(): return f'<rect x="-174" y="-131" width="348" height="201" fill="#2E3650"/>' + "".join(ln(f"M{x} {y}l{math.cos(a)*20:.0f} {math.sin(a)*20:.0f}", 3, c) for x, y, c in [(-60, -80, RED), (60, -70, Y)] for a in [i * .785 for i in range(8)]) + "".join(fig(x, GROUND, .8, "up", c, "open") for x, c in [(-60, O), (0, BLUE), (60, P)])
@sc("terrified")
def _(): return put("dog", 60, 10, .55) + kitten_(-60, GROUND, 1.4, "#9AA1B0") + ln("M-90 0l-8 -8M-90 16h-12", 2.5) + sweat(-30, -30) + txt(-60, -60, "!", 24, RED)
@sc("delighted")
def _(): return fig(-20, GROUND, 1.2, "up", pick(P, Y), "open", pick(O, B), kid=True) + box(60, GROUND, .8, BLUE, True) + "".join(sparkle(x, y, 7, Y) for x, y in [(-70, -80), (40, -60), (90, -30)]) + heart(30, -100, .5)
@sc("blindfolded")
def _(): return S("M-174 70V40H174V70Z", "#F4DCA8") + fig(-40, GROUND, 1.1, "up", pick(P, Y), "smile", pick(O, B), kid=True) + S(rd(-62, -34, 44, 8, 3), "#2E3650") + ln("M-20 -80L40 30", 4, "#8B5A3C") + S(cd(70, 50, 24), "#2F8F4E") + ln("M54 40q16 -10 32 0M54 56q16 -10 32 0", 2, "#1E5A30")
@sc("playfully")
def _(): return S(rd(-174, 40, 348, 30, 0), "#7BC67E") + put("dog", -30, 20, .45) + put("dog", 40, 26, .4) + ball(0, 50, 9, RED) + "".join(ln(f"M{x} -30l-4 -8", 2) for x in (-50, 60))
@sc("shyly")
def _(): return fig(0, GROUND, 1.2, "hold", pick(P, LAV), "smile", pick(O, B), kid=True) + S(ed(-10, -24, 5, 3), "#F48C9B") + S(ed(10, -24, 5, 3), "#F48C9B") + S(rd(30, -131, 144, 201, 0), "#B5794A")
@sc("wildly")
def _(): return "".join(fig(x, GROUND, .8, "up", c, "open") for x, c in [(-120, RED), (-70, Y), (-20, BLUE), (30, G), (80, O), (130, P)]) + "".join(ln(f"M{x} {y}l6 -10", 2.5, RED) for x, y in [(-100, -60), (0, -70), (100, -60)]) + flag_(-40, -40, .4)
@sc("joyfully")
def _(): return S(rd(-174, 40, 348, 30, 0), "#7BC67E") + "".join(fig(x, y, .8, "up", c, "open", kid=True) for x, y, c in [(-60, 30, Y), (0, 50, RED), (60, 30, BLUE)]) + "".join(sparkle(x, y, 7, Y) for x, y in [(-100, -60), (100, -50)])
@sc("thirstily")
def _(): return sun_(110, -90, 24) + put("dog", -30, 10, .55) + S(ed(-30, 56, 34, 14), "#F3C64A") + S(ed(40, 60, 26, 8), "#5EA4C9") + S(ed(40, 56, 20, 4), "#9CC8F0") + "".join(drop(x, y, 3, "#9CC8F0") for x, y in [(20, 40), (30, 34)])


# ---------- 追加の100語(20回目)の例文の絵 ----------
def wand_(x, y, s=1, rot=-30):
    return f'<g transform="rotate({rot} {f(x)} {f(y)})">' + ln(f"M{f(x)} {f(y)}V{f(y-40*s)}", 4 * s, "#5E3B22") + "</g>"


def wizard_hat(x, y, s=1, col="#3D3A8C"):
    return S(ed(x, y, 26 * s, 6 * s), col) + S(f"M{f(x-16*s)} {f(y)}L{f(x+6*s)} {f(y-46*s)}L{f(x+16*s)} {f(y)}Z", col) + star(x + 2 * s, y - 16 * s, 5 * s, Y, 2)


def wardrobe_(x, y, s=1, open_=True):
    o = S(rd(x - 50 * s, y - 130 * s, 100 * s, 130 * s, 3), "#B5794A")
    if open_:
        o += S(rd(x - 44 * s, y - 124 * s, 88 * s, 112 * s, 2), "#5E3B22") + ln(f"M{f(x-40*s)} {f(y-110*s)}H{f(x+40*s)}", 3, "#9AA1B0")
        o += "".join(S(f"M{f(x+a*s)} {f(y-108*s)}L{f(x+a*s-12*s)} {f(y-96*s)}L{f(x+a*s-14*s)} {f(y-50*s)}H{f(x+a*s+14*s)}L{f(x+a*s+12*s)} {f(y-96*s)}Z", c) for a, c in [(-24, RED), (0, BLUE), (24, "#C68B59")])
        o += S(f"M{f(x-50*s)} {f(y-130*s)}L{f(x-74*s)} {f(y-120*s)}V{f(y-8*s)}L{f(x-50*s)} {f(y)}Z", "#C68B59")
    else:
        o += ln(f"M{f(x)} {f(y-130*s)}V{f(y)}", 3) + S(cd(x - 6 * s, y - 66 * s, 3 * s), Y) + S(cd(x + 6 * s, y - 66 * s, 3 * s), Y)
    return o


def highchair_(x, y, s=1):
    return ln(f"M{f(x-20*s)} {f(y)}L{f(x-12*s)} {f(y-50*s)}M{f(x+20*s)} {f(y)}L{f(x+12*s)} {f(y-50*s)}", 5, "#C68B59") + S(rd(x - 18 * s, y - 56 * s, 36 * s, 8 * s, 2), "#C68B59") + S(rd(x - 16 * s, y - 100 * s, 6 * s, 46 * s, 2), "#C68B59") + S(rd(x + 4 * s, y - 64 * s, 40 * s, 6 * s, 2), "#F4EBDD")


def armchair_(x, y, s=1, col="#7FA7D9"):
    return S(rd(x - 50 * s, y - 100 * s, 100 * s, 70 * s, 16), col) + S(rd(x - 60 * s, y - 60 * s, 24 * s, 50 * s, 10), col) + S(rd(x + 36 * s, y - 60 * s, 24 * s, 50 * s, 10), col) + S(rd(x - 38 * s, y - 40 * s, 76 * s, 24 * s, 6), col) + ln(f"M{f(x-50*s)} {f(y-12*s)}V{f(y)}M{f(x+50*s)} {f(y-12*s)}V{f(y)}", 5, "#5E3B22")


def ladle_(x, y, s=1, rot=0):
    return f'<g transform="rotate({rot} {f(x)} {f(y)})">' + ln(f"M{f(x)} {f(y)}V{f(y-50*s)}", 4 * s, "#9AA1B0") + S(f"M{f(x-12*s)} {f(y)}A{f(12*s)} {f(10*s)} 0 0 0 {f(x+12*s)} {f(y)}Z", "#9AA1B0") + "</g>"


def pot_soup(x, y, s=1):
    return S(rd(x - 40 * s, y - 40 * s, 80 * s, 40 * s, 6), "#5A6178") + S(ed(x, y - 40 * s, 40 * s, 7 * s), "#E89A4A") + ln(f"M{f(x-40*s)} {f(y-30*s)}h-10M{f(x+40*s)} {f(y-30*s)}h10", 4)


def spatula_(x, y, s=1, rot=0):
    return f'<g transform="rotate({rot} {f(x)} {f(y)})">' + ln(f"M{f(x)} {f(y)}V{f(y+50*s)}", 4 * s, "#3A4256") + S(rd(x - 12 * s, y - 20 * s, 24 * s, 22 * s, 3), "#9AA1B0") + "</g>"


def pancake_(x, y, s=1):
    return S(ed(x, y, 30 * s, 8 * s), "#E8B25E")


def stove_(x, y, s=1):
    return S(rd(x - 70 * s, y - 50 * s, 140 * s, 50 * s, 3), "#E9ECF2") + S(ed(x, y - 52 * s, 40 * s, 4 * s), "#3A4256")


def rpin_(x, y, s=1):
    return S(rd(x - 34 * s, y - 7 * s, 68 * s, 14 * s, 7), "#D9A66B") + S(rd(x - 50 * s, y - 4 * s, 16 * s, 8 * s, 4), "#B5794A") + S(rd(x + 34 * s, y - 4 * s, 16 * s, 8 * s, 4), "#B5794A")


def grater_(x, y, s=1):
    return S(f"M{f(x-16*s)} {f(y)}L{f(x-10*s)} {f(y-60*s)}H{f(x+10*s)}L{f(x+16*s)} {f(y)}Z", "#C9CED8") + "".join(dot(x + a * s, y - b * s, 1.6 * s) for a in (-6, 0, 6) for b in (10, 22, 34, 46)) + S(rd(x - 8 * s, y - 72 * s, 16 * s, 12 * s, 4), "#3A4256")


def cheese_(x, y, s=1):
    return S(f"M{f(x-26*s)} {f(y)}L{f(x+26*s)} {f(y-20*s)}V{f(y)}Z", "#F7C948") + S(cd(x + 8 * s, y - 6 * s, 3 * s), "#E8B23A")


def colander_(x, y, s=1):
    return S(f"M{f(x-40*s)} {f(y-30*s)}H{f(x+40*s)}Q{f(x+36*s)} {f(y)} {f(x)} {f(y)}Q{f(x-36*s)} {f(y)} {f(x-40*s)} {f(y-30*s)}Z", "#E5E8EE") + "".join(dot(x + a * s, y - b * s, 2 * s) for a in (-20, -8, 4, 16) for b in (10, 20)) + ln(f"M{f(x-40*s)} {f(y-28*s)}h{f(-12*s)}M{f(x+40*s)} {f(y-28*s)}h{f(12*s)}", 4)


def thermos_(x, y, s=1, col=RED):
    return S(rd(x - 12 * s, y - 70 * s, 24 * s, 70 * s, 6), col) + S(rd(x - 10 * s, y - 84 * s, 20 * s, 16 * s, 4), "#9AA1B0")


def lunchbox_(x, y, s=1):
    o = S(rd(x - 50 * s, y - 34 * s, 100 * s, 34 * s, 6), "#7FA7D9") + ln(f"M{f(x)} {f(y-34*s)}V{f(y)}", 3)
    o += "".join(S(cd(x + a * s, y - 20 * s, 8 * s), C) for a in (-38, -24)) + S(rd(x - 20 * s, y - 28 * s, 16 * s, 12 * s, 3), Y) + S(cd(x + 16 * s, y - 18 * s, 9 * s), RED) + S(cd(x + 34 * s, y - 20 * s, 9 * s), G)
    return o + S(f"M{f(x-50*s)} {f(y-34*s)}L{f(x-40*s)} {f(y-72*s)}H{f(x+60*s)}L{f(x+50*s)} {f(y-34*s)}Z", "#3D6AE0")


def beret_(x, y, s=1, col=RED):
    return S(ed(x, y, 22 * s, 9 * s), col) + ln(f"M{f(x)} {f(y-9*s)}v-5", 3)


def easel_(x, y, s=1, pic=True):
    o = ln(f"M{f(x-30*s)} {f(y)}L{f(x)} {f(y-110*s)}L{f(x+30*s)} {f(y)}M{f(x)} {f(y-110*s)}L{f(x+4*s)} {f(y)}", 5, "#B5794A") + ln(f"M{f(x-36*s)} {f(y-40*s)}H{f(x+36*s)}", 5, "#B5794A")
    if pic:
        o += S(rd(x - 34 * s, y - 104 * s, 68 * s, 62 * s, 2), C) + S(f"M{f(x-30*s)} {f(y-46*s)}L{f(x-8*s)} {f(y-76*s)}L{f(x+8*s)} {f(y-58*s)}L{f(x+16*s)} {f(y-66*s)}L{f(x+30*s)} {f(y-46*s)}Z", G) + S(cd(x + 18 * s, y - 88 * s, 7 * s), Y)
    return o


def wig_(x, y, s=1, col=O):
    return "".join(S(cd(x + a * s, y + b * s, 9 * s), col) for a, b in [(-22, -4), (-18, -16), (-8, -24), (6, -24), (18, -16), (22, -4), (-24, 8), (24, 8)])


def clown_face(x, y, s=1):
    return S(cd(x, y, 3), RED)


def burrito_(x, y, s=1):
    return S(rd(x - 34 * s, y - 14 * s, 68 * s, 28 * s, 14), "#F2D49B") + S(ed(x + 34 * s, y, 6 * s, 13 * s), "#8B4A2B") + "".join(dot(x + 34 * s, y + b * s, 2.5 * s, c) for b, c in [(-6, G), (0, RED), (6, Y)])


def ramen_(x, y, s=1):
    o = S(f"M{f(x-50*s)} {f(y-30*s)}H{f(x+50*s)}Q{f(x+46*s)} {f(y)} {f(x)} {f(y)}Q{f(x-46*s)} {f(y)} {f(x-50*s)} {f(y-30*s)}Z", RED) + S(ed(x, y - 30 * s, 50 * s, 9 * s), "#E8B25E")
    o += S(cd(x - 20 * s, y - 32 * s, 9 * s), "#B5794A") + S(ed(x + 10 * s, y - 32 * s, 9 * s, 6 * s), C) + S(cd(x + 10 * s, y - 32 * s, 4 * s), Y) + ln(f"M{f(x+24*s)} {f(y-34*s)}h12", 4, G)
    return o + ln(f"M{f(x+10*s)} {f(y-44*s)}L{f(x+50*s)} {f(y-90*s)}M{f(x+18*s)} {f(y-44*s)}L{f(x+56*s)} {f(y-86*s)}", 3, "#C68B59")


def shake_(x, y, s=1, col=P):
    return S(f"M{f(x-16*s)} {f(y-60*s)}H{f(x+16*s)}L{f(x+10*s)} {f(y)}H{f(x-10*s)}Z", col) + S(blob(x, y - 64 * s, 14 * s, random.Random(4), .2), C) + S(cd(x, y - 80 * s, 5 * s), RED) + ln(f"M{f(x+6*s)} {f(y-70*s)}L{f(x+16*s)} {f(y-100*s)}", 3, "#3D6AE0")


def mug_(x, y, s=1, col="#7FA7D9", fill="#8B5A3C"):
    return S(rd(x - 20 * s, y - 40 * s, 40 * s, 40 * s, 5), col) + S(ed(x, y - 40 * s, 20 * s, 4 * s), fill) + ln(f"M{f(x+20*s)} {f(y-30*s)}q14 0 14 10t-14 10", 4) + "".join(ln(f"M{f(x+a*s)} {f(y-50*s)}q-4 -8 0 -16", 2, "#9AA1B0") for a in (-6, 6))


def leek_(x, y, s=1, rot=0):
    return f'<g transform="rotate({rot} {f(x)} {f(y)})">' + S(rd(x - 7 * s, y - 50 * s, 14 * s, 50 * s, 6), C) + S(f"M{f(x-7*s)} {f(y-46*s)}L{f(x-16*s)} {f(y-96*s)}L{f(x)} {f(y-60*s)}L{f(x+14*s)} {f(y-98*s)}L{f(x+7*s)} {f(y-46*s)}Z", G) + "</g>"


def shopbag_(x, y, s=1):
    return S(f"M{f(x-36*s)} {f(y-60*s)}H{f(x+36*s)}L{f(x+30*s)} {f(y)}H{f(x-30*s)}Z", "#D9B38C")


def lychee_(x, y, s=1, peeled=False):
    if peeled:
        return S(ed(x, y, 11 * s, 13 * s), "#F4F4F4")
    return S(cd(x, y, 12 * s), "#D9445A") + "".join(dot(x + a * s, y + b * s, 1.4 * s, "#A82E40") for a, b in [(-4, -4), (4, -2), (0, 5), (-6, 4), (6, 6)])


def pistachio_(x, y, s=1, rot=0):
    return f'<g transform="rotate({rot} {f(x)} {f(y)})">' + S(ed(x, y, 10 * s, 7 * s), "#E8D7B5") + S(ed(x, y, 6 * s, 4 * s), "#8DBF5A") + "</g>"


def artichoke_(x, y, s=1):
    o = ln(f"M{f(x)} {f(y)}V{f(y+18*s)}", 6, "#6B8E23") + S(ed(x, y - 24 * s, 28 * s, 30 * s), "#7FAE5A")
    for r, n in [(-44, 3), (-30, 4), (-16, 5), (-2, 4)]:
        for i in range(n):
            px = x + (i - (n - 1) / 2) * 12 * s
            o += S(f"M{f(px-7*s)} {f(y+r*s)}Q{f(px)} {f(y+r*s-14*s)} {f(px+7*s)} {f(y+r*s)}Z", "#9CC46E", 1.5)
    return o


def ivy_leaf(x, y, s=1):
    return S(f"M{f(x)} {f(y+8*s)}L{f(x-9*s)} {f(y)}L{f(x-6*s)} {f(y-6*s)}L{f(x)} {f(y-10*s)}L{f(x+6*s)} {f(y-6*s)}L{f(x+9*s)} {f(y)}Z", "#3E8E4E", 2)


def fern_(x, y, s=1, rot=0):
    o = ln(f"M{f(x)} {f(y)}Q{f(x+10*s)} {f(y-60*s)} {f(x+30*s)} {f(y-100*s)}", 3, "#3E8E4E")
    for i in range(1, 9):
        t = i / 9
        px, py = x + 30 * s * t * t + 10 * s * 2 * t * (1 - t), y - 100 * s * t
        L = 22 * s * (1 - t * .7)
        o += S(ed(px - L * .6, py + 2, L * .6, 4 * s), "#4CAF7A", 1.5) + S(ed(px + L * .6, py - 2, L * .6, 4 * s), "#4CAF7A", 1.5)
    return f'<g transform="rotate({rot} {f(x)} {f(y)})">' + o + "</g>"


def tulip_(x, y, s=1, col=RED):
    return ln(f"M{f(x)} {f(y)}V{f(y-50*s)}", 4, G) + S(ed(x - 8 * s, y - 20 * s, 5 * s, 14 * s), G, 2) + S(f"M{f(x-12*s)} {f(y-50*s)}V{f(y-70*s)}L{f(x-6*s)} {f(y-62*s)}L{f(x)} {f(y-72*s)}L{f(x+6*s)} {f(y-62*s)}L{f(x+12*s)} {f(y-70*s)}V{f(y-50*s)}Q{f(x)} {f(y-42*s)} {f(x-12*s)} {f(y-50*s)}Z", col)


def daisy_(x, y, s=1):
    o = ""
    for a in range(0, 360, 30):
        px, py = x + 11 * s * math.cos(math.radians(a)), y + 11 * s * math.sin(math.radians(a))
        o += f'<ellipse cx="{f(px)}" cy="{f(py)}" rx="{f(7*s)}" ry="{f(3.5*s)}" transform="rotate({a} {f(px)} {f(py)})" fill="#FFFFFF" stroke="{B}" stroke-width="1.5"/>'
    return o + S(cd(x, y, 6 * s), Y)


def mermaid_(x, y, s=1):
    o = fig(x, y, s, "wave", "#F4A6BD", "smile", O)
    o += S(f"M{f(x-15*s)} {f(y-38*s)}H{f(x+15*s)}Q{f(x+18*s)} {f(y-6*s)} {f(x+40*s)} {f(y+6*s)}L{f(x+60*s)} {f(y-6*s)}L{f(x+56*s)} {f(y+20*s)}L{f(x+36*s)} {f(y+18*s)}Q{f(x-14*s)} {f(y+14*s)} {f(x-15*s)} {f(y-38*s)}Z", "#3FB8A6")
    return o + "".join(ln(f"M{f(x+a*s)} {f(y+b*s)}q4 4 8 0", 1.5, "#2A8F80") for a, b in [(-6, -20), (4, -10), (14, 0)])


def lotus_(x, y, s=1):
    o = S(ed(x - 34 * s, y + 4 * s, 30 * s, 7 * s), "#4CAF7A")
    for a, h in [(-18, 26), (18, 26), (-9, 34), (9, 34), (0, 40)]:
        o += S(f"M{f(x)} {f(y)}Q{f(x+a*s-12*s)} {f(y-h*s*.6)} {f(x+a*s)} {f(y-h*s)}Q{f(x+a*s+12*s)} {f(y-h*s*.6)} {f(x)} {f(y)}Z", "#F4A6BD", 2)
    return o


def dandelion_(x, y, s=1):
    o = ln(f"M{f(x)} {f(y)}V{f(y-50*s)}", 3, G)
    for a in range(0, 360, 24):
        r = math.radians(a)
        o += ln(f"M{f(x)} {f(y-60*s)}l{f(14*s*math.cos(r))} {f(14*s*math.sin(r))}", 1.2, "#9AA1B0") + f'<circle cx="{f(x+15*s*math.cos(r))}" cy="{f(y-60*s+15*s*math.sin(r))}" r="{f(2*s)}" fill="#FFFFFF" stroke="#9AA1B0" stroke-width="1"/>'
    return o


def seed_fluff(x, y, s=1):
    return ln(f"M{f(x)} {f(y)}v{f(8*s)}", 1.2, "#9AA1B0") + "".join(ln(f"M{f(x)} {f(y)}l{f(5*s*math.cos(math.radians(a)))} {f(5*s*math.sin(math.radians(a)))}", 1, "#9AA1B0") for a in range(200, 341, 35))


def clover_(x, y, s=1, n=4):
    o = ln(f"M{f(x)} {f(y)}V{f(y+30*s)}", 3, "#3E8E4E")
    for a in ([0, 90, 180, 270] if n == 4 else [0, 120, 240]):
        r = math.radians(a - 90)
        o += S(cd(x + 9 * s * math.cos(r), y + 9 * s * math.sin(r), 9 * s), "#4CAF7A", 2)
    return o


def pinecone_(x, y, s=1):
    o = S(ed(x, y, 12 * s, 18 * s), "#8B5A3C")
    return o + "".join(ln(f"M{f(x-10*s)} {f(y+b*s)}q{f(10*s)} {f(6*s)} {f(20*s)} 0", 1.5, "#5E3B22") for b in (-10, -3, 4, 11))


def streetlight_(x, y, s=1, on=True):
    o = ln(f"M{f(x)} {f(y)}V{f(y-150*s)}Q{f(x)} {f(y-164*s)} {f(x+20*s)} {f(y-164*s)}", 5, "#3A4256") + S(f"M{f(x+12*s)} {f(y-168*s)}H{f(x+40*s)}L{f(x+34*s)} {f(y-156*s)}H{f(x+18*s)}Z", "#3A4256")
    if on:
        o = f'<path d="M{f(x+18*s)} {f(y-156*s)}L{f(x-10*s)} {f(y)}H{f(x+62*s)}L{f(x+34*s)} {f(y-156*s)}Z" fill="#FFF3B0" opacity=".55"/>' + o
    return o


def ferris_(x, y, s=1):
    R = 70 * s
    o = ln(f"M{f(x-40*s)} {f(y)}L{f(x)} {f(y-90*s)}L{f(x+40*s)} {f(y)}", 5, "#5A6178")
    o += f'<circle cx="{f(x)}" cy="{f(y-90*s)}" r="{f(R)}" fill="none" stroke="{B}" stroke-width="4"/>'
    cols = [RED, Y, BLUE, G, P, O, LAV, "#5EC98A"]
    for i in range(8):
        r = math.radians(i * 45)
        cx, cy = x + R * math.cos(r), y - 90 * s + R * math.sin(r)
        o += ln(f"M{f(x)} {f(y-90*s)}L{f(cx)} {f(cy)}", 2, "#5A6178") + S(rd(cx - 9 * s, cy, 18 * s, 14 * s, 4), cols[i], 2)
    return o + S(cd(x, y - 90 * s, 6 * s), "#5A6178")


def coaster_(s=1):
    o = ln("M-174 -20Q-120 -120 -60 -100Q-20 -90 0 20Q20 60 80 -10Q120 -60 174 -40", 5, RED)
    o += "".join(ln(f"M{x} {y}V70", 3, "#9AA1B0") for x, y in [(-140, -60), (-100, -104), (-40, -70), (60, 16), (120, -50), (160, -42)])
    car = "".join(S(rd(-24 + i * 22, -14, 20, 14, 4), [Y, BLUE][i % 2], 2) + fig(-14 + i * 22, -14, .3, "up", [O, P][i % 2], "open") for i in range(2))
    return o + f'<g transform="translate(6 0) rotate(62 0 0)">{car}</g>'


def carousel_(x, y, s=1):
    o = S(f"M{f(x-110*s)} {f(y-130*s)}L{f(x)} {f(y-170*s)}L{f(x+110*s)} {f(y-130*s)}Z", RED) + S(rd(x - 110 * s, y - 132 * s, 220 * s, 12 * s, 2), Y)
    o += S(rd(x - 110 * s, y - 10 * s, 220 * s, 10 * s, 2), "#C68B59")
    for i, a in enumerate((-70, 0, 70)):
        o += ln(f"M{f(x+a*s)} {f(y-120*s)}V{f(y-10*s)}", 3, Y) + horse(x + a * s - 10 * s, y - 20 * s - (i % 2) * 14 * s, .7 * s, [C, "#F4A6BD", "#9CC8F0"][i])
    return o


def puppet_(x, y, s=1, col=O):
    return S(f"M{f(x-16*s)} {f(y)}V{f(y-30*s)}Q{f(x-16*s)} {f(y-50*s)} {f(x)} {f(y-50*s)}Q{f(x+16*s)} {f(y-50*s)} {f(x+16*s)} {f(y-30*s)}V{f(y)}Z", col) + dot(x - 6 * s, y - 36 * s, 2.5 * s) + dot(x + 6 * s, y - 36 * s, 2.5 * s) + S(ed(x, y - 26 * s, 5 * s, 3 * s), RED) + S(cd(x - 10 * s, y - 52 * s, 6 * s), col) + S(cd(x + 10 * s, y - 52 * s, 6 * s), col)


def kscope_view(x, y, r=26):
    o = f'<circle cx="{f(x)}" cy="{f(y)}" r="{f(r)}" fill="#33305A" stroke="{B}" stroke-width="3"/>'
    for i in range(6):
        a = math.radians(i * 60)
        o += S(f"M{f(x)} {f(y)}L{f(x+r*.8*math.cos(a-.25))} {f(y+r*.8*math.sin(a-.25))}L{f(x+r*.8*math.cos(a+.25))} {f(y+r*.8*math.sin(a+.25))}Z", [Y, RED, G, P, BLUE, O][i], 1.5)
    return o


def kick_scooter(x, y, s=1, col=RED):
    return S(rd(x - 40 * s, y - 16 * s, 70 * s, 6 * s, 3), col) + ln(f"M{f(x+30*s)} {f(y-12*s)}L{f(x+40*s)} {f(y-90*s)}M{f(x+30*s)} {f(y-90*s)}h20", 5, "#3A4256") + S(cd(x - 34 * s, y - 6 * s, 7 * s), "#3A4256") + S(cd(x + 34 * s, y - 6 * s, 7 * s), "#3A4256")


def unicycle_(x, y, s=1):
    return f'<circle cx="{f(x)}" cy="{f(y-20*s)}" r="{f(20*s)}" fill="none" stroke="{B}" stroke-width="5"/>' + ln(f"M{f(x)} {f(y-20*s)}V{f(y-70*s)}", 5, "#9AA1B0") + S(rd(x - 12 * s, y - 76 * s, 24 * s, 8 * s, 4), RED)


def hab_(x, y, s=1):
    o = S(f"M{f(x-40*s)} {f(y)}Q{f(x-46*s)} {f(y-60*s)} {f(x)} {f(y-64*s)}Q{f(x+46*s)} {f(y-60*s)} {f(x+40*s)} {f(y)}Q{f(x+20*s)} {f(y+20*s)} {f(x)} {f(y+22*s)}Q{f(x-20*s)} {f(y+20*s)} {f(x-40*s)} {f(y)}Z", RED)
    o += S(f"M{f(x-10*s)} {f(y-62*s)}Q{f(x-14*s)} {f(y)} {f(x-6*s)} {f(y+22*s)}H{f(x+6*s)}Q{f(x+14*s)} {f(y)} {f(x+10*s)} {f(y-62*s)}Z", Y, 2)
    o += ln(f"M{f(x-16*s)} {f(y+20*s)}L{f(x-12*s)} {f(y+44*s)}M{f(x+16*s)} {f(y+20*s)}L{f(x+12*s)} {f(y+44*s)}", 2)
    return o + S(rd(x - 14 * s, y + 44 * s, 28 * s, 20 * s, 3), "#C68B59")


def sub_(x, y, s=1):
    return S(rd(x - 70 * s, y - 20 * s, 140 * s, 40 * s, 20), Y) + S(rd(x - 12 * s, y - 40 * s, 30 * s, 22 * s, 6), Y) + ln(f"M{f(x+4*s)} {f(y-40*s)}V{f(y-60*s)}h10", 3) + "".join(f'<circle cx="{f(x+a*s)}" cy="{f(y)}" r="{f(7*s)}" fill="#9CC8F0" stroke="{B}" stroke-width="3"/>' for a in (-40, -16, 8, 32)) + S(f"M{f(x-70*s)} {f(y)}l-16 -14v28Z", Y)


def canoe_(x, y, s=1, col=RED):
    return S(f"M{f(x-80*s)} {f(y-16*s)}Q{f(x)} {f(y+22*s)} {f(x+80*s)} {f(y-16*s)}Q{f(x)} {f(y-4*s)} {f(x-80*s)} {f(y-16*s)}Z", col)


def paddle_(x, y, s=1, rot=30):
    return f'<g transform="rotate({rot} {f(x)} {f(y)})">' + ln(f"M{f(x)} {f(y-40*s)}V{f(y+40*s)}", 3 * s, "#8B5A3C") + S(ed(x, y + 46 * s, 6 * s, 14 * s), "#C68B59") + "</g>"


def buoy_(x, y, s=1):
    o = f'<circle cx="{f(x)}" cy="{f(y)}" r="{f(22*s)}" fill="none" stroke="{B}" stroke-width="{f(16*s+6)}"/><circle cx="{f(x)}" cy="{f(y)}" r="{f(22*s)}" fill="none" stroke="#FFFFFF" stroke-width="{f(16*s)}"/>'
    return o + "".join(f'<circle cx="{f(x)}" cy="{f(y)}" r="{f(22*s)}" fill="none" stroke="{RED}" stroke-width="{f(16*s)}" stroke-dasharray="{f(17*s)} {f(17.5*s)}" transform="rotate({a} {f(x)} {f(y)})"/>' for a in (0,))


def goggles_(x, y, s=1, col="#3D6AE0"):
    return ln(f"M{f(x-30*s)} {f(y)}H{f(x+30*s)}", 4, col) + f'<ellipse cx="{f(x-12*s)}" cy="{f(y)}" rx="{f(10*s)}" ry="{f(7*s)}" fill="#9CE0F0" stroke="{B}" stroke-width="3"/><ellipse cx="{f(x+12*s)}" cy="{f(y)}" rx="{f(10*s)}" ry="{f(7*s)}" fill="#9CE0F0" stroke="{B}" stroke-width="3"/>'


def surfboard_(x, y, s=1, rot=0, col=Y):
    return f'<g transform="rotate({rot} {f(x)} {f(y)})">' + S(ed(x, y, 14 * s, 60 * s), col) + ln(f"M{f(x)} {f(y-56*s)}V{f(y+56*s)}", 2.5, RED) + "</g>"


def rod_(x, y, s=1, tip=(120, -100)):
    tx, ty = tip
    return ln(f"M{f(x)} {f(y)}L{f(tx)} {f(ty)}", 4, "#3A4256") + S(cd(x + 10 * s, y - 6 * s, 5 * s), "#9AA1B0")


def cymbal_(x, y, s=1, rot=0):
    return f'<g transform="rotate({rot} {f(x)} {f(y)})">' + S(ed(x, y, 26 * s, 6 * s), "#E8C24A") + S(ed(x, y - 4 * s, 5 * s, 3 * s), "#C9A23A") + "</g>"


def cello_(x, y, s=1):
    o = S(f"M{f(x)} {f(y-110*s)}Q{f(x-22*s)} {f(y-104*s)} {f(x-18*s)} {f(y-80*s)}Q{f(x-12*s)} {f(y-70*s)} {f(x-26*s)} {f(y-50*s)}Q{f(x-36*s)} {f(y-14*s)} {f(x)} {f(y-10*s)}Q{f(x+36*s)} {f(y-14*s)} {f(x+26*s)} {f(y-50*s)}Q{f(x+12*s)} {f(y-70*s)} {f(x+18*s)} {f(y-80*s)}Q{f(x+22*s)} {f(y-104*s)} {f(x)} {f(y-110*s)}Z", "#B5652F")
    o += ln(f"M{f(x)} {f(y-10*s)}V{f(y)}", 3) + S(rd(x - 3 * s, y - 160 * s, 6 * s, 64 * s, 2), "#3A2A20") + ln(f"M{f(x-4*s)} {f(y-60*s)}h-2M{f(x+4*s)} {f(y-60*s)}h2", 2)
    return o + "".join(ln(f"M{f(x+a*s)} {f(y-150*s)}V{f(y-24*s)}", 1, "#F4EBDD") for a in (-2, 2))


def harp_(x, y, s=1):
    o = ln(f"M{f(x-30*s)} {f(y)}L{f(x-30*s)} {f(y-120*s)}", 7, "#B5794A") + ln(f"M{f(x-30*s)} {f(y-120*s)}Q{f(x+10*s)} {f(y-140*s)} {f(x+30*s)} {f(y-90*s)}L{f(x+40*s)} {f(y)}", 7, "#D9A66B") + ln(f"M{f(x-30*s)} {f(y)}H{f(x+40*s)}", 7, "#B5794A")
    return o + "".join(ln(f"M{f(x-30*s+i*8*s)} {f(y-8*s)}V{f(y-118*s+i*2*s)}", 1.2, "#8B5A3C") for i in range(1, 9))


def sax_(x, y, s=1):
    return ln(f"M{f(x)} {f(y-80*s)}L{f(x+4*s)} {f(y-20*s)}Q{f(x+8*s)} {f(y)} {f(x+22*s)} {f(y-6*s)}", 15 * s, "#E8B23A") + S(f"M{f(x+16*s)} {f(y-12*s)}L{f(x+34*s)} {f(y-24*s)}L{f(x+38*s)} {f(y-10*s)}Z", "#E8B23A") + ln(f"M{f(x)} {f(y-80*s)}L{f(x-10*s)} {f(y-90*s)}", 3)


def tuba_(x, y, s=1):
    return f'<circle cx="{f(x)}" cy="{f(y)}" r="{f(30*s)}" fill="none" stroke="{B}" stroke-width="{f(14*s+6)}"/><circle cx="{f(x)}" cy="{f(y)}" r="{f(30*s)}" fill="none" stroke="#E8B23A" stroke-width="{f(14*s)}"/>' + S(f"M{f(x+10*s)} {f(y-32*s)}L{f(x-6*s)} {f(y-80*s)}H{f(x+54*s)}L{f(x+34*s)} {f(y-32*s)}Z", "#E8B23A") + S(ed(x + 24 * s, y - 80 * s, 30 * s, 6 * s), "#C9962A")


def gong_(x, y, s=1):
    return ln(f"M{f(x-50*s)} {f(y)}V{f(y-120*s)}H{f(x+50*s)}V{f(y)}", 6, "#8B4A2B") + ln(f"M{f(x-10*s)} {f(y-120*s)}L{f(x-6*s)} {f(y-100*s)}M{f(x+10*s)} {f(y-120*s)}L{f(x+6*s)} {f(y-100*s)}", 2) + S(cd(x, y - 64 * s, 36 * s), "#E8B23A") + S(cd(x, y - 64 * s, 10 * s), "#C9962A")


def maraca_(x, y, s=1, rot=0, col=RED):
    return f'<g transform="rotate({rot} {f(x)} {f(y)})">' + ln(f"M{f(x)} {f(y)}V{f(y+24*s)}", 4 * s, "#8B5A3C") + S(ed(x, y - 12 * s, 11 * s, 14 * s), col) + ln(f"M{f(x-9*s)} {f(y-12*s)}h{f(18*s)}", 2, Y) + "</g>"


def abacus_(x, y, s=1):
    o = S(rd(x - 60 * s, y - 60 * s, 120 * s, 60 * s, 3), "#8B5A3C") + S(rd(x - 54 * s, y - 54 * s, 108 * s, 48 * s, 1), "#F4EBDD") + ln(f"M{f(x-54*s)} {f(y-40*s)}H{f(x+54*s)}", 3, "#8B5A3C")
    for i in range(7):
        cx = x - 45 * s + i * 15 * s
        o += ln(f"M{f(cx)} {f(y-54*s)}V{f(y-6*s)}", 1.5)
        o += S(ed(cx, y - 47 * s if i % 2 else y - 33 * s, 6 * s, 3 * s), "#B5652F", 1.5)
        for k in range(4):
            yy = y - 12 * s - k * 6 * s - (8 * s if k < i % 3 else 0)
            o += S(ed(cx, yy, 6 * s, 3 * s), "#B5652F", 1.5)
    return o


def blackboard_(x, y, w=200, h=100):
    return S(rd(x - w / 2 - 6, y - 6, w + 12, h + 12, 3), "#B5794A") + S(rd(x - w / 2, y, w, h, 2), "#2F5D4A") + ln(f"M{f(x-w/2+20)} {f(y+30)}q10 -12 20 0t20 0M{f(x-w/2+20)} {f(y+60)}h30m10 0h20M{f(x+10)} {f(y+30)}l12 14l20 -24", 3, "#FFFFFF")


def pclip_(x, y, s=1, col="#9AA1B0"):
    return f'<path d="M{f(x+4*s)} {f(y+20*s)}V{f(y-10*s)}q0 -6 -5 -6t-5 6V{f(y+26*s)}q0 8 8 8t8 -8V{f(y-16*s)}" fill="none" stroke="{B}" stroke-width="{f(3*s+3)}" stroke-linecap="round"/><path d="M{f(x+4*s)} {f(y+20*s)}V{f(y-10*s)}q0 -6 -5 -6t-5 6V{f(y+26*s)}q0 8 8 8t8 -8V{f(y-16*s)}" fill="none" stroke="{col}" stroke-width="{f(3*s)}" stroke-linecap="round"/>'


def paper_(x, y, w=70, h=90, col="#FFFFFF"):
    return S(rd(x, y, w, h, 2), col) + "".join(ln(f"M{f(x+10)} {f(y+20+i*14)}h{f(w-20)}", 1.5, "#C9CED8") for i in range(int((h - 20) / 14)))


def tack_(x, y, s=1, col=RED):
    return S(cd(x, y, 6 * s), col, 2)


def confetti_(pts, seed=1):
    r = random.Random(seed)
    o = ""
    for x, y in pts:
        a = r.randint(0, 180)
        o += f'<rect x="{f(x-4)}" y="{f(y-2)}" width="8" height="4" fill="{r.choice([RED, Y, BLUE, G, P, O])}" transform="rotate({a} {f(x)} {f(y)})"/>'
    return o


def phat_(x, y, s=1, col=BLUE):
    return S(f"M{f(x-12*s)} {f(y)}L{f(x)} {f(y-30*s)}L{f(x+12*s)} {f(y)}Z", col) + S(cd(x, y - 32 * s, 4 * s), Y, 2) + "".join(dot(x + a * s, y - b * s, 2 * s, Y) for a, b in [(-4, 8), (4, 14), (-1, 20)])


def parasol_(x, y, s=1, col=P):
    return ln(f"M{f(x)} {f(y)}V{f(y+70*s)}q0 8 -8 8", 3, "#8B5A3C") + S(f"M{f(x-46*s)} {f(y+10*s)}Q{f(x)} {f(y-30*s)} {f(x+46*s)} {f(y+10*s)}Q{f(x+34*s)} {f(y+4*s)} {f(x+23*s)} {f(y+10*s)}Q{f(x+11*s)} {f(y+4*s)} {f(x)} {f(y+10*s)}Q{f(x-11*s)} {f(y+4*s)} {f(x-23*s)} {f(y+10*s)}Q{f(x-34*s)} {f(y+4*s)} {f(x-46*s)} {f(y+10*s)}Z", col)


def tube_(x, y, s=1, rot=0):
    return f'<g transform="rotate({rot} {f(x)} {f(y)})">' + S(f"M{f(x-30*s)} {f(y-10*s)}H{f(x+20*s)}L{f(x+30*s)} {f(y-4*s)}V{f(y+4*s)}L{f(x+20*s)} {f(y+10*s)}H{f(x-30*s)}Z", "#FFFFFF") + S(rd(x - 30 * s, y - 10 * s, 14 * s, 20 * s, 1), "#3D6AE0") + S(rd(x + 30 * s, y - 4 * s, 8 * s, 8 * s, 1), RED) + "</g>"


def tbrush_paste(x, y, s=1):
    return S(rd(x - 50 * s, y - 4 * s, 70 * s, 8 * s, 4), "#5EC98A") + S(rd(x + 10 * s, y - 16 * s, 22 * s, 12 * s, 2), "#E5E8EE") + S(f"M{f(x+8*s)} {f(y-16*s)}q6 -10 12 -2t12 -2q-4 8 -24 4Z", "#FFFFFF") + ln(f"M{f(x+12*s)} {f(y-18*s)}q6 -6 12 0", 2, "#5EB4E8")


def hairbrush_(x, y, s=1, rot=0):
    return f'<g transform="rotate({rot} {f(x)} {f(y)})">' + S(rd(x - 4 * s, y, 8 * s, 34 * s, 3), "#F4A6BD") + S(ed(x, y - 12 * s, 13 * s, 16 * s), "#F4A6BD") + "".join(dot(x + a * s, y + b * s, 1.4 * s) for a in (-6, 0, 6) for b in (-20, -12, -4)) + "</g>"


def lipstick_(x, y, s=1, rot=0):
    return f'<g transform="rotate({rot} {f(x)} {f(y)})">' + S(rd(x - 6 * s, y, 12 * s, 22 * s, 2), "#C9A23A") + S(f"M{f(x-5*s)} {f(y)}V{f(y-12*s)}L{f(x+5*s)} {f(y-18*s)}V{f(y)}Z", RED) + "</g>"


def pliers_(x, y, s=1, rot=0):
    return f'<g transform="rotate({rot} {f(x)} {f(y)})">' + ln(f"M{f(x)} {f(y)}L{f(x-10*s)} {f(y+40*s)}M{f(x)} {f(y)}L{f(x+10*s)} {f(y+40*s)}", 7 * s, RED) + S(f"M{f(x-4*s)} {f(y)}L{f(x-3*s)} {f(y-24*s)}H{f(x+3*s)}L{f(x+4*s)} {f(y)}Z", "#9AA1B0") + S(cd(x, y, 3 * s), "#5A6178") + "</g>"


def hose_(x, y, x2, y2):
    return ln(f"M{f(x)} {f(y)}Q{f((x+x2)/2-40)} {f(y+30)} {f(x2)} {f(y2)}", 7, "#4CAF7A") + S(rd(x2 - 4, y2 - 6, 14, 12, 2), Y)


def sprinkler_(x, y):
    o = S(rd(x - 10, y - 14, 20, 14, 3), Y) + ln(f"M{f(x)} {f(y-14)}v-6", 4, "#9AA1B0")
    for a in (-150, -120, -90, -60, -30):
        r = math.radians(a)
        o += "".join(drop(x + d * math.cos(r), y - 22 + d * math.sin(r) + (d / 60) ** 2 * 30, 3, "#9CC8F0") for d in (24, 44, 64, 84))
    return o


def mower_(x, y, s=1):
    return S(rd(x - 30 * s, y - 26 * s, 60 * s, 20 * s, 6), RED) + S(cd(x - 22 * s, y - 6 * s, 7 * s), "#3A4256") + S(cd(x + 22 * s, y - 6 * s, 7 * s), "#3A4256") + ln(f"M{f(x-26*s)} {f(y-24*s)}L{f(x-66*s)} {f(y-70*s)}", 4, "#5A6178")


def pitchfork_(x, y, s=1, rot=0):
    return f'<g transform="rotate({rot} {f(x)} {f(y)})">' + ln(f"M{f(x)} {f(y)}V{f(y+80*s)}", 4 * s, "#8B5A3C") + ln(f"M{f(x-10*s)} {f(y-24*s)}V{f(y)}H{f(x+10*s)}V{f(y-24*s)}M{f(x)} {f(y)}V{f(y-24*s)}", 3 * s, "#9AA1B0") + "</g>"


def hay_(x, y, s=1):
    return "".join(ln(f"M{f(x+a*s)} {f(y)}l{f(b*s)} {f(-14*s)}", 2, "#E8C24A") for a, b in [(-14, 4), (-8, -3), (-2, 5), (4, -4), (10, 3), (14, -2)])


def birdhouse_(x, y, s=1):
    return ln(f"M{f(x)} {f(y)}V{f(y+120*s)}", 6, "#8B5A3C") + S(rd(x - 26 * s, y - 50 * s, 52 * s, 50 * s, 2), "#E8C07D") + S(f"M{f(x-34*s)} {f(y-46*s)}L{f(x)} {f(y-76*s)}L{f(x+34*s)} {f(y-46*s)}Z", RED) + S(cd(x, y - 28 * s, 10 * s), "#3A2E28") + ln(f"M{f(x)} {f(y-12*s)}h-8", 3, "#8B5A3C")


def doghouse_(x, y, s=1):
    return S(rd(x - 50 * s, y - 60 * s, 100 * s, 60 * s, 2), "#C68B59") + S(f"M{f(x-62*s)} {f(y-54*s)}L{f(x)} {f(y-100*s)}L{f(x+62*s)} {f(y-54*s)}Z", RED) + S(f"M{f(x-22*s)} {f(y)}V{f(y-30*s)}Q{f(x)} {f(y-50*s)} {f(x+22*s)} {f(y-30*s)}V{f(y)}Z", "#3A2E28")


def saddle_(x, y, s=1):
    return S(f"M{f(x-22*s)} {f(y)}Q{f(x-24*s)} {f(y-14*s)} {f(x-14*s)} {f(y-12*s)}Q{f(x)} {f(y-6*s)} {f(x+14*s)} {f(y-12*s)}Q{f(x+22*s)} {f(y-18*s)} {f(x+22*s)} {f(y)}Z", "#7A3E1D") + ln(f"M{f(x)} {f(y)}V{f(y+22*s)}", 3, "#5E3B22") + S(rd(x - 5 * s, y + 20 * s, 10 * s, 6 * s, 2), "#9AA1B0")


def horseshoe_(x, y, s=1):
    d = f"M{f(x-20*s)} {f(y+26*s)}V{f(y)}A{f(20*s)} {f(20*s)} 0 0 1 {f(x+20*s)} {f(y)}V{f(y+26*s)}"
    return f'<path d="{d}" fill="none" stroke="{B}" stroke-width="{f(10*s+6)}" stroke-linecap="round"/><path d="{d}" fill="none" stroke="#9AA1B0" stroke-width="{f(10*s)}" stroke-linecap="round"/>' + "".join(dot(x + a * s, y + b * s, 1.6 * s) for a, b in [(-20, 8), (-20, 18), (20, 8), (20, 18), (-14, -12), (14, -12)])


def door_(x, y, s=1, col="#B5794A"):
    return S(rd(x - 40 * s, y - 150 * s, 80 * s, 150 * s, 3), col) + S(cd(x + 26 * s, y - 70 * s, 5 * s), Y)


def glass_half(x, y, s=1):
    return S(f"M{f(x-20*s)} {f(y-60*s)}H{f(x+20*s)}L{f(x+16*s)} {f(y)}H{f(x-16*s)}Z", "#EAF6FF") + S(f"M{f(x-18*s)} {f(y-30*s)}H{f(x+18*s)}L{f(x+16*s)} {f(y)}H{f(x-16*s)}Z", "#9CC8F0", 2)


def bread_slice(x, y, s=1, mold=False):
    o = S(f"M{f(x-26*s)} {f(y)}V{f(y-36*s)}Q{f(x-34*s)} {f(y-52*s)} {f(x-14*s)} {f(y-56*s)}Q{f(x)} {f(y-62*s)} {f(x+14*s)} {f(y-56*s)}Q{f(x+34*s)} {f(y-52*s)} {f(x+26*s)} {f(y-36*s)}V{f(y)}Z", "#E8C07D")
    o += S(f"M{f(x-20*s)} {f(y-4*s)}V{f(y-36*s)}Q{f(x-26*s)} {f(y-48*s)} {f(x-12*s)} {f(y-50*s)}Q{f(x)} {f(y-56*s)} {f(x+12*s)} {f(y-50*s)}Q{f(x+26*s)} {f(y-48*s)} {f(x+20*s)} {f(y-36*s)}V{f(y-4*s)}Z", "#F8E7C0", 1.5)
    if mold:
        o += "".join(S(blob(x + a * s, y + b * s, r * s, random.Random(a + 3), .3), "#6E9A5A", 1.5) for a, b, r in [(-8, -30, 8), (10, -16, 6), (8, -42, 5)])
    return o


def baguette_(x, y, s=1, rot=0):
    return f'<g transform="rotate({rot} {f(x)} {f(y)})">' + S(rd(x - 60 * s, y - 10 * s, 120 * s, 20 * s, 10), "#D9A066") + "".join(ln(f"M{f(x+a*s)} {f(y-6*s)}l{f(10*s)} {f(8*s)}", 2, "#A86E3A") for a in (-40, -15, 10, 35)) + "</g>"


def ice_patch(x, y, w=200):
    return S(ed(x, y, w / 2, 14), "#CDEBFA") + ln(f"M{f(x-40)} {f(y-4)}l14 6M{f(x+30)} {f(y)}l18 -4", 2, "#FFFFFF")


# ---- 職業・人 ----
@sc("detective")
def _(): return fig(-40, GROUND, 1.2, "hold", "#9A7B4F", "open") + hat(-40, -36, .5, "#6B5236") + magnifier_(20, -20, .9) + "".join(S(ed(x, 62, 7, 4), "#5E3B22") for x in (60, 90, 120)) + S(ed(10, -20, 6, 4), "#5E3B22")
@sc("mermaid")
def _(): return sea(-174, 174, 20) + S("M-90 40Q-90 0 -30 -6Q30 -6 50 40Z", "#9AA1B0") + mermaid_(-30, -2, 1)
@sc("wizard")
def _(): return fig(-40, GROUND, 1.2, "point", "#3D3A8C", "smile", "#D7DCE4") + S("M-56 -10H-24L-16 70H-64Z", "#3D3A8C") + wizard_hat(-40, -60, 1) + wand_(4, -50, 1, 60) + "".join(sparkle(x, y, r) for x, y, r in [(60, -80, 10), (90, -50, 7), (70, -20, 6)]) + S("M-48 -30Q-40 -10 -32 -30Z", "#D7DCE4")
# ---- 家・服 ----
@sc("wardrobe")
def _(): return S(rd(-174, -131, 348, 201, 0), "#F4EBDD") + wardrobe_(0, GROUND, 1.4)
@sc("highchair")
def _(): return highchair_(-20, GROUND, 1.3) + fig(-14, 6, .55, "sit", Y, "open", kid=True) + bowl(26, -16, .5, BLUE) + spoon_(14, -30, .6, 30) + fig(110, GROUND, 1, "point", pick(P, G), "smile", flip=True)
@sc("armchair")
def _(): return armchair_(0, GROUND, 1.3) + fig(-10, 26, 1, "hold", "#6B8E23", "smile", "#D7DCE4") + S(rd(10, -40, 30, 26, 2), RED) + ln("M25 -40V-14", 2) + glasses_(-10, -50, .6)
@sc("ladle")
def _(): return pot_soup(-30, GROUND, 1.3) + fig(80, GROUND, 1.1, "hold", pick(P, O), "smile", flip=True) + ladle_(30, -12, 1, 70) + bowl(-120, GROUND, .8, C)
@sc("spatula")
def _(): return stove_(0, GROUND, 1.4) + S(ed(-20, -2, 44, 8), "#3A4256") + ln("M24 -2h40", 5, "#3A4256") + pancake_(-30, -40, 1) + spatula_(-30, -30, 1.2, 20) + arrow(10, -70, -30, -80, O, 3)
@sc("rolling pin")
def _(): return S(rd(-174, 30, 348, 40, 0), "#C68B59") + S(ed(0, 24, 70, 10), "#F4DCA8") + rpin_(0, 6, 1.3) + S(ed(-60, 0, 10, 10), "#FFE3C8") + S(ed(60, 0, 10, 10), "#FFE3C8")
@sc("grater")
def _(): return plate(0, 60, 1.6) + grater_(-10, 50, 1.3) + cheese_(30, -50, 1.2) + "".join(ln(f"M{x} 46l4 4", 2.5, "#F7C948") for x in (-30, -20, 4, 12, 20))
@sc("colander")
def _(): return S(rd(-174, 40, 348, 30, 0), "#C9CED8") + colander_(0, 40, 1.4) + "".join(ln(f"M{x} 20q6 -10 0 -20t0 -20", 3, "#F3C64A") for x in (-20, -6, 8, 22)) + "".join(drop(x, y, 3, "#9CC8F0") for x, y in [(-20, 50), (0, 56), (20, 52)])
@sc("thermos")
def _(): return S(rd(-174, 40, 348, 30, 0), "#9EC79F") + thermos_(-40, GROUND, 1.3, RED) + cup(40, GROUND, 1, BLUE) + "".join(ln(f"M{x} 30q-4 -8 0 -16", 2, "#9AA1B0") for x in (34, 46))
@sc("lunchbox")
def _(): return S(rd(-174, 40, 348, 30, 0), "#C68B59") + lunchbox_(-20, 50, 1.3) + fig(110, GROUND, 1, "up", pick(Y, P), "open", kid=True, flip=True)
@sc("cardigan")
def _(): return fig(0, GROUND, 1.4, "stand", "#FFFFFF", "smile", pick(O, B)) + S("M-20 -20H-2L-4 22H-22Z", Y) + S("M20 -20H2L4 22H22Z", Y) + ln("M-19 -20L-30 20M19 -20L30 20", 9, Y) + "".join(dot(-6, y, 2) for y in (-10, 0, 10))
@sc("hoodie")
def _(): return S(ed(0, -46, 30, 32), "#5EA4C9") + fig(0, GROUND, 1.4, "stand", "#5EA4C9", "smile") + S(rd(-12, 0, 24, 14, 4), "#4A8DB0", 2) + ln("M-4 -22v12M4 -22v12", 2, C)
@sc("beret")
def _(): return easel_(70, GROUND, 1) + fig(-40, GROUND, 1.2, "hold", "#2E3650", "smile") + beret_(-36, -52, 1.1, RED) + brush_(-6, -10, .8, -30)
@sc("headband")
def _(): return bigface(0, -10, 1.6, "smile", pick(O, B)) + ln("M-40 -38Q0 -66 40 -38", 8, "#F4A6BD")
@sc("wig")
def _(): return fig(0, GROUND, 1.3, "wave", "#F0D84A", "smile") + wig_(0, -48, 1.3, "#3D6AE0") + clown_face(0, -34) + S(rd(-20, 30, 40, 8, 4), RED)
# ---- 食べ物 ----
@sc("syrup")
def _(): return plate(0, 56, 1.8) + "".join(pancake_(0, 46 - i * 12, 1.2) for i in range(3)) + S(f"M-30 16Q0 4 30 16Q24 30 10 24Q0 36 -10 26Q-24 30 -30 16Z", "#B5652F") + f'<g transform="rotate(-140 60 -50)">' + S("M50 -80H70V-40Q70 -30 60 -30Q50 -30 50 -40Z", "#C27A3A") + S(rd(54, -90, 12, 10, 2), RED) + "</g>" + ln("M58 -26Q40 -10 30 10", 4, "#B5652F")
@sc("burrito")
def _(): return fig(-60, GROUND, 1.2, "hold", pick(RED, G), "open") + burrito_(-10, -6, 1.1)
@sc("ramen")
def _(): return S(rd(-174, 40, 348, 30, 0), "#C68B59") + ramen_(-10, 50, 1.4)
@sc("milkshake")
def _(): return fig(-50, GROUND, 1.1, "hold", pick(Y, BLUE), "smile", pick(O, B)) + shake_(-16, -26, .8, "#F4A6BD") + S(cd(60, 40, 10), RED) + S("M60 30l4 -8", G)
@sc("cocoa")
def _(): return "".join(snowflake(x, y, 6) for x, y in [(-120, -90), (100, -100), (140, -40)]) + mug_(-10, GROUND - 10, 1.6, "#7FA7D9", "#7A4A2A") + S(cd(-20, 6, 5), "#FFFFFF", 2) + S(cd(-4, 4, 5), "#FFFFFF", 2)
@sc("leek")
def _(): return shopbag_(0, GROUND, 1.4) + leek_(-14, -10, 1, -10) + S(cd(16, -14, 14), RED) + S(cd(4, -6, 12), Y)
@sc("lychee")
def _(): return plate(0, 56, 1.8) + "".join(lychee_(x, y, 1.2) for x, y in [(-50, 40), (-24, 44), (-36, 26)]) + lychee_(30, 36, 1.4, True) + S("M54 44Q50 30 60 24Q70 34 64 48Z", "#D9445A") + S("M70 50Q72 36 82 36Q84 50 74 56Z", "#D9445A") + fig(-130, GROUND, .8, "point", pick(P, G), "smile")
@sc("pistachio")
def _(): return bowl(-40, 60, 1.4, "#7FA7D9", "".join(pistachio_(-40 + a, 28 + b, 1, r) for a, b, r in [(-14, 0, 20), (2, -4, -30), (16, 2, 10)])) + fig(80, GROUND, 1, "hold", pick(G, Y), "smile", flip=True) + pistachio_(46, 8, 1.1, 0) + "".join(S(f"M{x} 64q5 -8 10 0Z", "#E8D7B5", 2) for x in (0, 20))
@sc("cranberry")
def _(): return bowl(0, 60, 2.2, "#FFFFFF") + "".join(S(cd(x, y, 7), "#C0283C", 2) for x, y in [(-30, 20), (-16, 16), (-2, 20), (12, 16), (26, 20), (-22, 8), (-6, 6), (10, 6), (24, 8), (2, -2)])
@sc("artichoke")
def _(): return plate(0, 60, 1.4) + artichoke_(0, 30, 1.6) + tulip_(110, GROUND, 1, Y)
@sc("ivy")
def _(): return S(rd(-174, -131, 348, 201, 0), "#D9A066") + "".join(ln(f"M-174 {y}H174", 2, "#B5794A") for y in (-90, -50, -10, 30)) + ln("M-130 70Q-120 0 -60 -40Q0 -80 40 -110M-60 -40Q-20 -20 0 30", 3, "#5E3B22") + "".join(ivy_leaf(x, y, 1.3) for x, y in [(-120, 30), (-110, 0), (-90, -24), (-70, -40), (-40, -56), (-10, -74), (14, -94), (36, -104), (-40, -30), (-14, -10), (-4, 20)])
@sc("fern")
def _(): return "".join(tree(x, -60, 1.6) for x in (-130, 130)) + S(rd(-174, 40, 348, 30, 0), "#6E8B5A") + fern_(-50, 60, .9, -20) + fern_(0, 60, 1, 0) + fern_(40, 60, .8, 20)
@sc("tulip")
def _(): return S(rd(-174, 40, 348, 30, 0), "#8B5A3C") + "".join(tulip_(x, 50, 1.3, RED) for x in (-90, -45, 0, 45, 90))
@sc("daisy")
def _(): return S(rd(-174, 40, 348, 30, 0), "#9EC79F") + fig(-30, GROUND, 1.2, "hold", pick(P, Y), "smile", pick(O, B), kid=True) + ln("M6 -10L20 -60", 3, G) + daisy_(22, -66, 1.3) + "".join(daisy_(x, 54, .8) for x in (60, 100, 140))
@sc("lotus")
def _(): return pond(0, 40, 160, 34) + lotus_(0, 34, 1.6) + S(ed(80, 50, 26, 6), "#4CAF7A") + lotus_(90, 46, .8)
@sc("dandelion")
def _(): return S(rd(-174, 40, 348, 30, 0), "#9EC79F") + fig(-60, GROUND, 1.2, "hold", pick(BLUE, O), "open", kid=True) + dandelion_(-14, -2, 1) + "".join(seed_fluff(x, y, 1.4) for x, y in [(40, -100), (70, -80), (100, -110), (60, -50), (120, -70)]) + lines_fast(20, -80, 2, 26, 14)
@sc("clover")
def _(): return S(rd(-174, 20, 348, 50, 0), "#9EC79F") + "".join(clover_(x, y, .9, 3) for x, y in [(-120, 30), (-80, 40), (80, 36), (130, 30)]) + clover_(0, -30, 2.2, 4) + sparkle(50, -70, 10) + sparkle(-50, -80, 7)
@sc("pine cone")
def _(): return S(rd(-174, 40, 348, 30, 0), "#9EC79F") + squirrel_(0, GROUND, 1.8) + pinecone_(-26, 30, .9)
@sc("geyser")
def _(): return S(f"M-174 70V40Q0 30 174 40V70Z", "#C9B79C") + S("M-20 40Q-30 -60 -10 -110Q0 -130 10 -110Q30 -60 20 40Z", "#DDEFFF") + cloud(-10, -110, 1.2, "#FFFFFF") + "".join(drop(x, y, 5, "#9CC8F0") for x, y in [(-50, -70), (40, -80), (-60, -20), (50, -30)]) + "".join(fig(x, GROUND, .5, "point", c, "open") for x, c in [(-130, RED), (130, BLUE)])
@sc("streetlight")
def _(): return S(rd(-174, -131, 348, 201, 0), NIGHT) + crescent(-110, -90, 1) + "".join(star(x, y, 4, Y, 1.5) for x, y in [(60, -110), (120, -90), (-40, -110)]) + S(rd(-174, 60, 348, 10, 0), "#5A6178") + streetlight_(-30, GROUND, .8)
@sc("ferris wheel")
def _(): return cloud(-120, -100, .8, "#FFFFFF") + ferris_(0, GROUND, 1.05)
@sc("roller coaster")
def _(): return coaster_()
@sc("merry-go-round")
def _(): return carousel_(0, GROUND, .95)
@sc("puppet")
def _(): return fig(-40, GROUND, 1.2, "hold", pick(Y, BLUE), "smile", kid=True) + puppet_(-6, -20, 1.1, O) + note(40, -90, .8, B)
@sc("kaleidoscope")
def _(): return fig(-60, GROUND, 1.2, "hold", pick(G, P), "smile", kid=True) + f'<g transform="rotate(-8 -50 -38)">' + S(rd(-48, -48, 74, 20, 4), "#9C6ADE") + "".join(S(cd(-48 + a, -38 + b, 3), c, 1.5) for a, b, c in [(24, -4, Y), (40, 4, RED), (56, -4, G)]) + "</g>" + kscope_view(110, -60, 40)
@sc("scooter")
def _(): return S(rd(-174, 56, 348, 14, 0), "#C9CED8") + kick_scooter(0, GROUND, 1.2) + fig(-10, GROUND - 20, 1, "hold", pick(Y, P), "smile", kid=True) + lines_fast(-110, 10, 3)
@sc("unicycle")
def _(): return unicycle_(0, GROUND, 1.1) + fig(0, -10, .9, "up", pick(RED, O), "smile")
@sc("hot-air balloon")
def _(): return cloud(-110, -40, .9, "#FFFFFF") + cloud(120, 10, .7, "#FFFFFF") + hab_(10, -50, 1.3)
# ---- 乗り物・海 ----
@sc("submarine")
def _(): return S(rd(-174, -131, 348, 201, 0), "#2A4E8A") + sub_(0, -10, 1.3) + "".join(fish(x, y, .8, c) for x, y, c in [(-120, 40, Y), (120, -80, O)]) + bubbles_([(-100, -60, 6), (-110, -80, 4)]) + S("M-174 70V50Q-120 40 -80 54Q0 40 60 56Q120 44 174 54V70Z", "#C9B79C")
@sc("canoe")
def _(): return pond(0, 40, 174, 30) + canoe_(0, 30, 1.3) + fig(-40, 30, .7, "sit", pick(Y, BLUE), "smile") + fig(30, 30, .7, "sit", pick(P, G), "smile") + paddle_(-20, 0, 1, 30) + paddle_(50, 0, 1, 30)
@sc("lifebuoy")
def _(): return sea(-174, 174, 10) + S(rd(-174, -20, 120, 30, 0), "#9AA1B0") + fig(-110, -20, .9, "give", pick(RED, Y), "open") + ln("M-76 -66Q20 -90 60 20", 2, "#9AA1B0") + buoy_(60, 30, 1) + fig(120, 60, .6, "up", pick(BLUE, O), "open", kid=True)
@sc("goggles")
def _(): return S(rd(-174, 30, 348, 40, 0), "#5EB4E8") + fig(0, GROUND, 1.3, "up", "#3D6AE0", "smile") + goggles_(0, -38, 1.1)
@sc("surfboard")
def _(): return S("M-174 70V20H174V70Z", "#F4DCA8") + sea(-174, 174, -10) + fig(-30, GROUND, 1.2, "hold", "#3D6AE0", "smile") + surfboard_(16, -30, 1.1, 10)
@sc("fishing rod")
def _(): return pond(40, 50, 140, 22) + fig(-110, GROUND, 1.1, "hold", "#6B8E23", "smile", "#D7DCE4") + rod_(-80, -54, 1, (60, -110)) + ln("M60 -110V44", 1.2, "#5A6178")
# ---- 楽器 ----
@sc("cymbal")
def _(): return fig(0, GROUND, 1.2, "up", pick(RED, BLUE), "open") + cymbal_(-24, -40, 1, -70) + cymbal_(24, -40, 1, 70) + "".join(ln(f"M{x1} {y1}l{dx} {dy}", 3, O) for x1, y1, dx, dy in [(-12, -76, -6, -8), (12, -76, 6, -8), (0, -80, 0, -10)])
@sc("cello")
def _(): return stool_(-40, GROUND, 1) + fig(-40, GROUND - 10, 1, "sit", pick(P, LAV), "smile", pick(O, B)) + cello_(10, GROUND, .95) + ln("M-14 -40L50 -80", 3, "#8B5A3C") + note(80, -80, .8, B)
@sc("harp")
def _(): return harp_(20, GROUND, 1.1) + fig(-50, GROUND, 1.1, "hold", pick(G, P), "smile", pick(O, B)) + note(90, -100, .7, B) + note(120, -70, .7, B)
@sc("saxophone")
def _(): return fig(-30, GROUND, 1.3, "hold", "#2E3650", "smile") + sax_(4, 4, 1.1) + note(70, -90, .8, B) + note(100, -60, .8, B)
@sc("tuba")
def _(): return fig(-30, GROUND, 1.3, "hold", RED, "open") + tuba_(14, -20, 1.1) + note(90, -120, .8, B)
@sc("gong")
def _(): return gong_(-10, GROUND, 1.1) + fig(110, GROUND, 1.1, "point", pick(RED, Y), "open", flip=True) + ln("M70 -70L40 -50", 4, "#8B5A3C") + S(cd(36, -48, 7), RED) + "".join(ln(f"M{x} -60q8 10 0 20", 2.5, O) for x in (-70, -82))
@sc("maracas")
def _(): return fig(0, GROUND, 1.2, "up", pick(Y, BLUE), "smile", kid=True) + maraca_(-24, -44, 1, -20, RED) + maraca_(24, -44, 1, 20, G) + "".join(ln(f"M{x} -76l{d} -6", 2.5, O) for x, d in [(-46, -8), (46, 8)])
# ---- 学校・道具 ----
@sc("easel")
def _(): return easel_(10, GROUND, 1.3) + fig(-110, GROUND, .9, "point", pick(LAV, Y), "smile")
@sc("abacus")
def _(): return S(rd(-174, 40, 348, 30, 0), "#C68B59") + abacus_(30, 50, 1.2) + fig(-100, GROUND, 1, "hold", pick(P, Y), "smile", kid=True)
@sc("blackboard")
def _(): return blackboard_(30, -110, 230, 120) + fig(-110, GROUND, 1, "point", pick(G, BLUE), "smile")
@sc("paperclip")
def _(): return paper_(-50, -70, 90, 110) + paper_(-40, -60, 90, 110) + pclip_(-30, -64, 1.3, RED)
@sc("thumbtack")
def _(): return S(rd(-140, -120, 280, 180, 4), "#C9A06B") + S(rd(-90, -100, 180, 140, 2), "#FFFFFF") + star(0, -40, 34, Y, 3) + "".join(tack_(x, y, 1, c) for x, y, c in [(-84, -94, RED), (84, -94, BLUE), (-84, 34, G), (84, 34, Y)])
@sc("confetti")
def _(): return fig(-40, GROUND, 1.2, "stand", "#FFFFFF", "smile") + S("M-56 0H-24L-14 70H-66Z", "#FFFFFF") + fig(30, GROUND, 1.2, "stand", "#2E3650", "smile") + confetti_([(random.Random(i).randint(-170, 170), random.Random(i * 7).randint(-130, -30)) for i in range(26)])
@sc("party hat")
def _(): return "".join(fig(x, GROUND, .9, "up" if i % 2 else "stand", c, "open" if i % 2 else "smile", kid=True) + phat_(x, -24, 1, h) for i, (x, c, h) in enumerate([(-110, Y, BLUE), (-37, G, RED), (37, P, Y), (110, BLUE, G)])) + confetti_([(-150, -110), (-60, -120), (20, -116), (90, -110), (150, -120)], 4)
@sc("parasol")
def _(): return sun_(120, -100, 20) + S(rd(-174, 56, 348, 14, 0), "#E8D7B5") + fig(-20, GROUND, 1.2, "hold", pick(P, LAV), "smile", pick(O, B)) + parasol_(14, -74, 1.1, P) + lines_fast(-110, 10, 2)
@sc("stethoscope")
def _(): return fig(-50, GROUND, 1.2, "hold", "#FFFFFF", "smile") + ln("M-56 -16Q-60 10 -50 18M-44 -16Q-40 10 -50 18M-50 18Q-30 30 0 -2", 3, "#3A4256") + S(cd(2, -4, 6), "#9AA1B0") + fig(50, GROUND, 1, "stand", pick(Y, O), "smile", kid=True, flip=True)
@sc("toothpaste")
def _(): return tbrush_paste(20, 10, 1.6) + tube_(-80, -40, 1.4, 20)
@sc("hairbrush")
def _(): return fig(-20, GROUND, 1.3, "up", pick(P, G), "smile", "#8B5A3C") + S("M-44 -44Q-52 0 -40 20H-30V-44Z", "#8B5A3C") + hairbrush_(-42, -56, 1, -20)
@sc("lipstick")
def _(): return bigface(0, -10, 1.6, "smile", "#8B5A3C") + S("M-14 18Q0 10 14 18Q0 28 -14 18Z", RED) + lipstick_(36, 30, 1.2, -50)
@sc("pliers")
def _(): return fig(-50, GROUND, 1.2, "hold", "#5A6178", "smile") + pliers_(-12, -30, 1, -90) + ln("M30 -36Q60 -40 70 -10Q76 20 110 10", 3, "#C9A06B")
@sc("saw")
def _(): return S(rd(-174, 40, 348, 30, 0), "#9EC79F") + S(rd(-30, 10, 160, 20, 2), "#D9A66B") + S(rd(-40, 30, 20, 40, 0), "#8B5A3C") + S(rd(100, 30, 20, 40, 0), "#8B5A3C") + fig(-110, GROUND, 1.1, "hold", RED, "smile") + S("M-60 -16L30 -4L26 8L-60 -4Z", "#C9CED8") + "".join(ln(f"M{x} {y}l4 6", 2) for x, y in [(-50, -4), (-34, -2), (-18, 0), (-2, 2), (14, 4)]) + S(rd(-82, -22, 26, 20, 6), RED) + "".join(ln(f"M{x} 34l-2 8", 2, "#E8C07D") for x in (20, 28))
@sc("hose")
def _(): return S(rd(-174, 40, 348, 30, 0), "#7BC67E") + fig(-70, GROUND, 1.1, "hold", pick(Y, P), "smile") + hose_(-160, 66, -36, -18) + "".join(drop(x, y, 4, "#9CC8F0") for x, y in [(0, -14), (20, -4), (40, 10), (56, 26)]) + "".join(tulip_(x, 50, .7, c) for x, c in [(80, RED), (110, Y), (140, P)])
@sc("sprinkler")
def _(): return S(rd(-174, 40, 348, 30, 0), "#7BC67E") + sprinkler_(0, 56) + fig(-110, GROUND, 1, "run", pick(Y, RED), "open", kid=True) + fig(110, GROUND, 1, "up", pick(BLUE, P), "open", kid=True, flip=True)
@sc("lawnmower")
def _(): return S(rd(-174, 40, 348, 30, 0), "#9EC79F") + S(rd(-174, 40, 100, 30, 0), "#5E9E4A") + fig(-60, GROUND, 1.1, "hold", "#3D6AE0", "smile") + mower_(30, GROUND, 1.3)
@sc("pitchfork")
def _(): return haystack_(80, GROUND, 1) + fig(-60, GROUND, 1.1, "up", "#6B8E23", "smile") + hat(-60, -30, .5, Y) + pitchfork_(-38, -96, 1, 20) + hay_(-30, -118, 1.2)
@sc("birdhouse")
def _(): return tree(-120, -30, 1.4) + birdhouse_(20, -40, 1.4) + S(cd(20, -80, 9), BLUE) + dot(17, -82, 1.8) + S("M28 -80l7 2l-7 2Z", O)
@sc("doghouse")
def _(): return S(rd(-174, 40, 348, 30, 0), "#9EC79F") + doghouse_(0, GROUND, 1.3) + puppy(0, 36, 1) + zz(50, -60, 1)
@sc("saddle")
def _(): return horse(-10, GROUND, 1.6, "#8B5A3C") + saddle_(-14, -12, 1.3) + fig(-120, GROUND, 1, "give", "#C0392B", "smile")
@sc("horseshoe")
def _(): return door_(0, GROUND, 1.2, "#3D6AE0") + horseshoe_(0, -80, .9)
@sc("foal")
def _(): return S(f"M-174 70V40Q0 30 174 40V70Z", "#9EC79F") + horse(-60, GROUND, 1.5, "#8B5A3C") + horse(80, GROUND, .9, "#C68B59")
@sc("fawn")
def _(): return S(rd(-174, 0, 348, 70, 0), "#9EC79F") + deer_(0, GROUND, 1) + "".join(ln(f"M{x} 70l{d} -50", 4, "#6B8E23") for x, d in [(-60, -6), (-50, 4), (-40, -2), (30, 4), (40, -4), (50, 6), (60, -2), (-30, 6), (20, -6)])
# ---- 動作 ----
@sc("cartwheel")
def _(): return S(rd(-174, 50, 348, 20, 0), "#9EC79F") + f'<g transform="rotate(-150 0 0)">' + fig(0, 46, 1.1, "up", pick(P, Y), "smile", pick(O, B)) + "</g>" + ln("M-110 30Q-60 -110 0 -110", 2, "#9AA1B0") + arrow(-110, 20, -120, 40, O, 3)
@sc("gobble")
def _(): return bowl(30, GROUND, 1.3, RED, "".join(S(cd(30 + a, 40 + b, 5), "#8B4A2B") for a, b in [(-12, 0), (0, -4), (12, 0)])) + puppy(-60, 40, 1.8) + "".join(S(cd(x, y, 4), "#8B4A2B") for x, y in [(50, 30), (64, 20)]) + lines_fast(-10, -60, 2, 20, 10)
@sc("beckon")
def _(): return door_(-110, GROUND, .9, "#B5794A") + fig(-40, GROUND, 1.2, "wave", pick(P, Y), "smile", pick(O, B)) + fig(110, GROUND, 1, "stand", pick(BLUE, G), "open", flip=True) + arrow(80, -40, 40, -40, O, 3)
@sc("curtsy")
def _(): return fig(0, GROUND, 1.3, "hold", "#F4A6BD", "smile", Y) + S("M-18 -10H18L50 66H-50Z", "#F4A6BD") + crown_(0, -64, .8)
@sc("squeak")
def _(): return mouse_(0, GROUND, 2.2) + "".join(ln(f"M{x} {y}l{dx} {dy}", 3, O) for x, y, dx, dy in [(-50, -40, -12, -8), (-54, -26, -14, 0), (-50, -12, -12, 8)])
@sc("cluck")
def _(): return S(rd(-174, 40, 348, 30, 0), "#C9A06B") + chicken_(10, GROUND, 2.6) + "".join(ln(f"M{x} {y}l{dx} {dy}", 3, O) for x, y, dx, dy in [(-70, -90, -12, -8), (-74, -76, -14, 0), (-70, -62, -12, 8)]) + "".join(chick_(x, GROUND, .7) for x in (90, 130))
@sc("baa")
def _(): return S(rd(-174, 40, 348, 30, 0), "#9EC79F") + sheep_(20, GROUND, 1.8) + "".join(ln(f"M{x} {y}l{dx} {dy}", 3, O) for x, y, dx, dy in [(-50, -40, -12, -8), (-54, -26, -14, 0), (-50, -12, -12, 8)])
@sc("drizzle")
def _(): return bowl(0, 60, 2, "#FFFFFF", S(ed(0, 22, 58, 10), "#FFFFFF")) + f'<g transform="rotate(-130 40 -80)">' + S(rd(26, -110, 30, 40, 6), "#F2A541") + "</g>" + ln("M20 -60Q10 -20 0 12q-10 6 -20 0t-16 6", 3, "#E8A23A")
# ---- ようす ----
@sc("half-empty")
def _(): return S(rd(-174, 40, 348, 30, 0), "#C68B59") + glass_half(0, 50, 1.6)
@sc("worn-out")
def _(): return sneaker_(-20, 40, 1.8, BLUE) + S(cd(-30, 40, 7), "#FFE3C8") + "".join(ln(f"M{x} {y}l6 4", 2) for x, y in [(-60, 24), (0, 22), (10, 30)])
@sc("moldy")
def _(): return plate(0, 60, 1.6) + bread_slice(0, 54, 1.6, True)
@sc("stale")
def _(): return S(rd(-174, 40, 348, 30, 0), "#C68B59") + baguette_(-10, 26, 1.3, -6) + fig(110, GROUND, 1, "hold", pick(BLUE, P), "flat", flip=True) + "".join(ln(f"M{x} -10l6 8l6 -8", 2.5, "#5A6178") for x in (60,))
@sc("sulky")
def _(): return fig(0, GROUND, 1.4, "hold", pick(G, BLUE), "flat", kid=True) + ln("M-17 -55l9 4M17 -55l-9 4", 3)
@sc("exhausted")
def _(): return S(rd(-174, 50, 348, 20, 0), "#C9A06B") + fig(-10, GROUND, 1.2, "stand", pick(RED, BLUE), "tired") + sweat(14, -40) + sweat(-34, -36) + lines_fast(-90, 0, 3)
@sc("startled")
def _(): return kitten_(-10, GROUND - 50, 1.4) + "".join(ln(f"M{x} {y}l{dx} {dy}", 3, O) for x, y, dx, dy in [(-60, -60, -10, -10), (0, -80, 0, -14), (50, -60, 10, -10)]) + ln("M-30 50l-6 14M0 50v14M30 50l6 14", 2, "#9AA1B0")
@sc("seasick")
def _(): return sea(-174, 174, 20) + f'<g transform="rotate(-8 0 20)">' + boat(0, 24, 2.4) + fig(-20, 0, .8, "hold", "#9EC79F", "tired", skin="#D6EFC8") + "</g>"
@sc("cautiously")
def _(): return ice_patch(0, 54, 300) + fig(0, GROUND - 10, 1.2, "up", pick(P, Y), "flat", pick(O, B)) + "".join(ln(f"M{x} 30h10", 2, "#9AA1B0") for x in (-60, 50))


# ---------- 追加の100語(21回目)の例文の絵 ----------
def dog_(x, y, s=1, col="#D9A066", scruffy=False):
    """横向きの犬(頭は右)。"""
    o = "".join(S(rd(x + dx * s, y - 24 * s, 7 * s, 24 * s, 2), col) for dx in (-22, -12, 8, 16))
    o += S(rd(x - 28 * s, y - 42 * s, 54 * s, 24 * s, 11), col) + ln(f"M{f(x-28*s)} {f(y-36*s)}q{f(-12*s)} {f(-6*s)} {f(-10*s)} {f(-20*s)}", 4, B)
    o += S(cd(x + 30 * s, y - 50 * s, 15 * s), col) + S(ed(x + 44 * s, y - 46 * s, 8 * s, 6 * s), col) + dot(x + 51 * s, y - 47 * s, 2.5 * s) + dot(x + 34 * s, y - 54 * s, 2.2 * s)
    o += S(ed(x + 22 * s, y - 50 * s, 6 * s, 12 * s), "#8B5A3C")
    if scruffy:
        o += "".join(ln(f"M{f(x+a*s)} {f(y-42*s)}l{f(3*s)} {f(-7*s)}", 2, B) for a in (-20, -10, 0, 10, 20)) + "".join(ln(f"M{f(x+a*s)} {f(y-64*s)}l{f(2*s)} {f(-6*s)}", 2, B) for a in (24, 30, 36))
    return o


def window_(x, y, w=80, h=90, col="#9CC8F0"):
    return S(rd(x - w / 2, y - h, w, h, 2), col) + ln(f"M{f(x)} {f(y-h)}V{f(y)}M{f(x-w/2)} {f(y-h/2)}H{f(x+w/2)}", 3)


def shutter_(x, y, w=30, h=90, col=G):
    return S(rd(x, y - h, w, h, 2), col) + "".join(ln(f"M{f(x+4)} {f(y-h+i*10)}h{f(w-8)}", 2) for i in range(1, int(h / 10)))


def placemat_(x, y, w=110, h=60, col="#F08A3C"):
    return S(rd(x - w / 2, y - h / 2, w, h, 6), col) + "".join(ln(f"M{f(x-w/2+8)} {f(y-h/2+k)}h{f(w-16)}", 1.5, "#FFFFFF") for k in (8, h - 8))


def peeler_(x, y, s=1, rot=0):
    return f'<g transform="rotate({rot} {f(x)} {f(y)})">' + S(rd(x - 5 * s, y, 10 * s, 34 * s, 4), "#3D6AE0") + ln(f"M{f(x-8*s)} {f(y)}V{f(y-20*s)}Q{f(x)} {f(y-28*s)} {f(x+8*s)} {f(y-20*s)}V{f(y)}", 3, "#9AA1B0") + "</g>"


def cooler_(x, y, s=1):
    return S(rd(x - 44 * s, y - 50 * s, 88 * s, 50 * s, 6), "#3D9AE0") + S(rd(x - 48 * s, y - 60 * s, 96 * s, 14 * s, 5), "#FFFFFF") + ln(f"M{f(x-20*s)} {f(y-60*s)}V{f(y-70*s)}H{f(x+20*s)}V{f(y-60*s)}", 4, "#FFFFFF")


def pbasket_(x, y, s=1):
    o = S(f"M{f(x-46*s)} {f(y-40*s)}H{f(x+46*s)}L{f(x+40*s)} {f(y)}H{f(x-40*s)}Z", "#D9A066") + "".join(ln(f"M{f(x-44*s)} {f(y-k*s)}H{f(x+44*s)}", 1.5, "#A8743F") for k in (10, 20, 30))
    o += ln(f"M{f(x-30*s)} {f(y-40*s)}Q{f(x)} {f(y-80*s)} {f(x+30*s)} {f(y-40*s)}", 5, "#A8743F")
    o += "".join(S(f"M{f(x+a*s)} {f(y-40*s)}L{f(x+a*s+12*s)} {f(y-58*s)}L{f(x+a*s+24*s)} {f(y-40*s)}Z", "#F8E7C0") + ln(f"M{f(x+a*s+4*s)} {f(y-44*s)}h{f(16*s)}", 3, G) for a in (-36, -10, 14))
    return o


def beanie_(x, y, s=1, col=RED):
    return S(f"M{f(x-20*s)} {f(y)}Q{f(x-20*s)} {f(y-26*s)} {f(x)} {f(y-26*s)}Q{f(x+20*s)} {f(y-26*s)} {f(x+20*s)} {f(y)}Z", col) + S(rd(x - 21 * s, y - 6 * s, 42 * s, 8 * s, 3), col) + S(cd(x, y - 28 * s, 6 * s), C)


def locket_(x, y, s=1):
    return ln(f"M{f(x-20*s)} {f(y-40*s)}Q{f(x)} {f(y-6*s)} {f(x+20*s)} {f(y-40*s)}", 2, Y) + S(f"M{f(x)} {f(y+22*s)}L{f(x-18*s)} {f(y+4*s)}Q{f(x-20*s)} {f(y-10*s)} {f(x-8*s)} {f(y-10*s)}Q{f(x)} {f(y-10*s)} {f(x)} {f(y-2*s)}Q{f(x)} {f(y-10*s)} {f(x+8*s)} {f(y-10*s)}Q{f(x+20*s)} {f(y-10*s)} {f(x+18*s)} {f(y+4*s)}Z", "#E8C24A")


def gravy_boat(x, y, s=1, rot=0):
    return f'<g transform="rotate({rot} {f(x)} {f(y)})">' + S(f"M{f(x-26*s)} {f(y-20*s)}H{f(x+20*s)}L{f(x+36*s)} {f(y-26*s)}Q{f(x+24*s)} {f(y)} {f(x)} {f(y)}Q{f(x-26*s)} {f(y)} {f(x-26*s)} {f(y-20*s)}Z", "#FFFFFF") + ln(f"M{f(x-26*s)} {f(y-16*s)}q-12 2 -10 12", 3) + "</g>"


def gummy_(x, y, s=1, col=RED):
    return f'<g opacity=".9">' + S(cd(x - 5 * s, y - 16 * s, 3.5 * s), col, 2) + S(cd(x + 5 * s, y - 16 * s, 3.5 * s), col, 2) + S(cd(x, y - 10 * s, 7 * s), col, 2) + S(ed(x, y + 2 * s, 8 * s, 9 * s), col, 2) + "</g>"


def scone_(x, y, s=1, jam=False):
    o = S(f"M{f(x-24*s)} {f(y)}Q{f(x-28*s)} {f(y-28*s)} {f(x)} {f(y-30*s)}Q{f(x+28*s)} {f(y-28*s)} {f(x+24*s)} {f(y)}Z", "#E8B25E")
    if jam:
        o += S(f"M{f(x-18*s)} {f(y-22*s)}Q{f(x)} {f(y-34*s)} {f(x+18*s)} {f(y-22*s)}Q{f(x+8*s)} {f(y-14*s)} {f(x)} {f(y-18*s)}Q{f(x-8*s)} {f(y-14*s)} {f(x-18*s)} {f(y-22*s)}Z", "#D9304A", 2)
    return o


def kale_(x, y, s=1):
    o = ln(f"M{f(x)} {f(y)}V{f(y-50*s)}", 4, "#9CC46E")
    for a in (-1, 1):
        for k in range(4):
            o += S(blob(x + a * (14 + k * 2) * s, y - (16 + k * 12) * s, (11 - k) * s, random.Random(k * 3 + a + 9), .35), "#2F6B3E", 2)
    return o


def guava_(x, y, s=1, cut=False):
    if cut:
        return S(ed(x, y, 22 * s, 18 * s), "#9CC46E") + S(ed(x, y, 17 * s, 13 * s), "#F28DA0", 2) + "".join(dot(x + a * s, y + b * s, 1.6 * s, "#E8D7B5") for a, b in [(-6, -3), (5, -4), (0, 4), (-8, 5), (8, 4)])
    return S(ed(x, y, 22 * s, 18 * s), "#9CC46E") + ln(f"M{f(x)} {f(y-18*s)}v-6", 3, "#5E3B22")


def cashew_(x, y, s=1, rot=0):
    return f'<path d="M{f(x-10*s)} {f(y-8*s)}Q{f(x-14*s)} {f(y+12*s)} {f(x+6*s)} {f(y+12*s)}Q{f(x+14*s)} {f(y+10*s)} {f(x+12*s)} {f(y+4*s)}Q{f(x+2*s)} {f(y+6*s)} {f(x-2*s)} {f(y-6*s)}Q{f(x-6*s)} {f(y-12*s)} {f(x-10*s)} {f(y-8*s)}Z" transform="rotate({rot} {f(x)} {f(y)})" fill="#F0D9A6" stroke="{B}" stroke-width="2" stroke-linejoin="round"/>'


def coop_(x, y, s=1):
    return S(rd(x - 50 * s, y - 70 * s, 100 * s, 50 * s, 2), RED) + S(f"M{f(x-60*s)} {f(y-66*s)}L{f(x)} {f(y-100*s)}L{f(x+60*s)} {f(y-66*s)}Z", "#8B5A3C") + ln(f"M{f(x-44*s)} {f(y-20*s)}V{f(y)}M{f(x+44*s)} {f(y-20*s)}V{f(y)}", 5, "#8B5A3C") + S(rd(x - 14 * s, y - 58 * s, 28 * s, 30 * s, 2), "#3A2E28") + ln(f"M{f(x+14*s)} {f(y-28*s)}L{f(x+40*s)} {f(y)}", 4, "#C68B59")


def hedge_(x, y, w=200, h=60):
    return S(rd(x - w / 2, y - h, w, h, 14), "#3E8E4E") + "".join(S(cd(x - w / 2 + 14 + i * 26, y - h + 4, 14), "#3E8E4E") for i in range(int(w / 26)))


def shears_(x, y, s=1, rot=0):
    return f'<g transform="rotate({rot} {f(x)} {f(y)})">' + ln(f"M{f(x)} {f(y)}L{f(x+50*s)} {f(y-6*s)}M{f(x)} {f(y)}L{f(x+50*s)} {f(y+6*s)}", 4, "#9AA1B0") + ln(f"M{f(x)} {f(y)}L{f(x-30*s)} {f(y-10*s)}M{f(x)} {f(y)}L{f(x-30*s)} {f(y+10*s)}", 6, RED) + "</g>"


def reed_(x, y, s=1):
    return ln(f"M{f(x)} {f(y)}Q{f(x+4*s)} {f(y-50*s)} {f(x)} {f(y-90*s)}", 3, "#6B8E23") + S(rd(x - 4 * s, y - 92 * s, 8 * s, 24 * s, 4), "#8B5A3C") + ln(f"M{f(x)} {f(y-20*s)}q{f(-16*s)} {f(-20*s)} {f(-20*s)} {f(-50*s)}", 2.5, "#6B8E23")


def lily_(x, y, s=1, col="#FFFFFF"):
    o = ""
    for a in (-60, -20, 20, 60, 0):
        o += f'<path d="M{f(x)} {f(y)}Q{f(x-8*s)} {f(y-20*s)} {f(x)} {f(y-30*s)}Q{f(x+8*s)} {f(y-20*s)} {f(x)} {f(y)}Z" transform="rotate({a} {f(x)} {f(y)})" fill="{col}" stroke="{B}" stroke-width="2"/>'
    return o + "".join(ln(f"M{f(x)} {f(y)}l{f(a*s)} {f(-14*s)}", 1.5, O) for a in (-4, 0, 4))


def orchid_(x, y, s=1, col="#B06AD8"):
    o = ""
    for a in (0, 72, 144, 216, 288):
        r = math.radians(a - 90)
        o += S(ed(x + 9 * s * math.cos(r), y + 9 * s * math.sin(r), 7 * s, 7 * s), col, 2)
    return o + S(ed(x, y + 4 * s, 5 * s, 6 * s), "#F7C948", 2)


def swirl_(x, y, r=60, col="#5EB4E8"):
    d = f"M{f(x+r)} {f(y)}"
    for i in range(1, 40):
        t = i / 39 * 4 * math.pi
        rr = r * (1 - i / 42)
        d += f"L{f(x+rr*math.cos(t))} {f(y+rr*.4*math.sin(t))}"
    return ln(d, 3, col)


def grapevine_(x, y, s=1):
    return ln(f"M{f(x)} {f(y)}V{f(y-60*s)}", 5, "#8B5A3C") + S(blob(x, y - 74 * s, 26 * s, random.Random(int(x) + 3), .2), "#4CAF7A") + grapes_(x + 10 * s, y - 50 * s, .7 * s)


def gondola_(x, y, s=1):
    return S(f"M{f(x-60*s)} {f(y-10*s)}Q{f(x)} {f(y+12*s)} {f(x+60*s)} {f(y-10*s)}L{f(x+70*s)} {f(y-30*s)}L{f(x+56*s)} {f(y-14*s)}Q{f(x)} {f(y)} {f(x-56*s)} {f(y-14*s)}L{f(x-66*s)} {f(y-24*s)}Z", "#3A2E28")


def billboard_(x, y, s=1):
    return ln(f"M{f(x-40*s)} {f(y)}V{f(y-80*s)}M{f(x+40*s)} {f(y)}V{f(y-80*s)}", 6, "#5A6178") + S(rd(x - 80 * s, y - 150 * s, 160 * s, 74 * s, 3), "#FFFFFF") + S(rd(x - 70 * s, y - 140 * s, 60 * s, 54 * s, 3), "#F7C948") + S(cd(x - 40 * s, y - 113 * s, 16 * s), RED) + "".join(ln(f"M{f(x)} {f(y-130*s+i*14*s)}h{f(60*s)}", 4, "#9AA1B0") for i in range(3))


def pump_(x, y, s=1):
    return S(rd(x - 20 * s, y - 70 * s, 40 * s, 70 * s, 6), RED) + S(rd(x - 12 * s, y - 60 * s, 24 * s, 18 * s, 2), "#FFFFFF") + ln(f"M{f(x+20*s)} {f(y-40*s)}q20 0 20 20v10", 4) + S(rd(x + 36 * s, y - 14 * s, 8 * s, 16 * s, 2), "#3A4256")


def pogo_(x, y, s=1):
    return ln(f"M{f(x)} {f(y)}V{f(y-90*s)}", 5, "#5A6178") + ln(f"M{f(x-16*s)} {f(y-30*s)}H{f(x+16*s)}M{f(x-16*s)} {f(y-86*s)}H{f(x+16*s)}", 6, RED) + ln(f"M{f(x-4*s)} {f(y-14*s)}l8 -4l-8 -4l8 -4", 2, "#9AA1B0")


def sparkler_(x, y, s=1, rot=0):
    o = f'<g transform="rotate({rot} {f(x)} {f(y)})">' + ln(f"M{f(x)} {f(y)}V{f(y-50*s)}", 2.5, "#5A6178")
    for a in range(0, 360, 30):
        r = math.radians(a)
        o += ln(f"M{f(x+4*s*math.cos(r))} {f(y-52*s+4*s*math.sin(r))}l{f(12*s*math.cos(r))} {f(12*s*math.sin(r))}", 2, "#F7C948")
    return o + "</g>"


def blimp_(x, y, s=1):
    return S(ed(x, y, 80 * s, 28 * s), "#C9CED8") + S(f"M{f(x-70*s)} {f(y-6*s)}L{f(x-96*s)} {f(y-28*s)}V{f(y+28*s)}L{f(x-70*s)} {f(y+6*s)}Z", RED) + S(rd(x - 16 * s, y + 24 * s, 32 * s, 12 * s, 3), "#5A6178") + ln(f"M{f(x-60*s)} {f(y)}H{f(x+60*s)}", 2, "#9AA1B0")


def stadium_(x, y, s=1):
    return S(f"M{f(x-140*s)} {f(y)}V{f(y-40*s)}Q{f(x)} {f(y-70*s)} {f(x+140*s)} {f(y-40*s)}V{f(y)}Z", "#9AA1B0") + S(ed(x, y - 40 * s, 110 * s, 14 * s), "#5EA85E")


def kayak_(x, y, s=1, col=Y):
    return S(f"M{f(x-80*s)} {f(y)}Q{f(x)} {f(y-20*s)} {f(x+80*s)} {f(y)}Q{f(x)} {f(y+14*s)} {f(x-80*s)} {f(y)}Z", col)


def dpaddle_(x, y, s=1, rot=-20):
    return f'<g transform="rotate({rot} {f(x)} {f(y)})">' + ln(f"M{f(x-50*s)} {f(y)}H{f(x+50*s)}", 3, "#5A6178") + S(ed(x - 56 * s, y, 12 * s, 6 * s), RED) + S(ed(x + 56 * s, y, 12 * s, 6 * s), RED) + "</g>"


def raft_(x, y, s=1):
    return "".join(S(rd(x - 60 * s + i * 20 * s, y - 14 * s, 20 * s, 18 * s, 6), "#B5794A") for i in range(6)) + ln(f"M{f(x-56*s)} {f(y-6*s)}H{f(x+56*s)}", 2, "#E8C07D")


def flipper_(x, y, s=1, col="#F7C948"):
    return S(f"M{f(x)} {f(y-8*s)}H{f(x+16*s)}L{f(x+46*s)} {f(y-14*s)}L{f(x+48*s)} {f(y+6*s)}H{f(x)}Z", col)


def banjo_(x, y, s=1, rot=-30):
    return f'<g transform="rotate({rot} {f(x)} {f(y)})">' + S(rd(x - 3 * s, y - 80 * s, 6 * s, 64 * s, 2), "#8B5A3C") + f'<circle cx="{f(x)}" cy="{f(y)}" r="{f(20*s)}" fill="#F4EBDD" stroke="#9AA1B0" stroke-width="{f(5*s)}"/>' + ln(f"M{f(x-2*s)} {f(y+14*s)}V{f(y-80*s)}M{f(x+2*s)} {f(y+14*s)}V{f(y-80*s)}", 1, "#5A6178") + "</g>"


def bagpipes_(x, y, s=1):
    return S(ed(x, y, 22 * s, 16 * s), "#C0392B") + "".join(ln(f"M{f(x+a*s)} {f(y-10*s)}l{f(b*s)} {f(-46*s)}", 5, "#3A2E28") for a, b in [(-10, -8), (0, 4), (10, 14)]) + ln(f"M{f(x-16*s)} {f(y+6*s)}l{f(-10*s)} {f(30*s)}", 5, "#3A2E28") + "".join(ln(f"M{f(x+a*s)} {f(y+b*s)}h{f(16*s)}", 3, "#2E7D4F") for a, b in [(-20, -4), (-20, 4)])


def metronome_(x, y, s=1, ang=-20):
    return S(f"M{f(x-24*s)} {f(y)}L{f(x-10*s)} {f(y-70*s)}H{f(x+10*s)}L{f(x+24*s)} {f(y)}Z", "#8B5A3C") + f'<g transform="rotate({ang} {f(x)} {f(y-12*s)})">' + ln(f"M{f(x)} {f(y-12*s)}V{f(y-76*s)}", 3, "#9AA1B0") + S(rd(x - 5 * s, y - 56 * s, 10 * s, 8 * s, 2), Y) + "</g>"


def palette_(x, y, s=1):
    o = S(f"M{f(x-50*s)} {f(y)}Q{f(x-54*s)} {f(y-40*s)} {f(x-6*s)} {f(y-42*s)}Q{f(x+50*s)} {f(y-40*s)} {f(x+50*s)} {f(y-6*s)}Q{f(x+48*s)} {f(y+20*s)} {f(x+10*s)} {f(y+18*s)}Q{f(x+2*s)} {f(y+8*s)} {f(x-14*s)} {f(y+14*s)}Q{f(x-46*s)} {f(y+22*s)} {f(x-50*s)} {f(y)}Z", "#E8C07D") + S(ed(x - 16 * s, y - 4 * s, 7 * s, 6 * s), "#F4EBDD")
    return o + "".join(S(cd(x + a * s, y + b * s, 7 * s), c, 2) for a, b, c in [(-30, -24, RED), (-8, -28, Y), (16, -26, BLUE), (34, -12, G), (28, 6, P)])


def quill_(x, y, s=1, rot=30):
    return f'<g transform="rotate({rot} {f(x)} {f(y)})">' + S(f"M{f(x)} {f(y)}Q{f(x-14*s)} {f(y-40*s)} {f(x)} {f(y-80*s)}Q{f(x+14*s)} {f(y-40*s)} {f(x)} {f(y)}Z", "#FFFFFF") + ln(f"M{f(x)} {f(y)}V{f(y-76*s)}", 1.5, "#9AA1B0") + "</g>"


def sharpener_(x, y, s=1):
    return S(rd(x - 16 * s, y - 20 * s, 32 * s, 20 * s, 3), "#3D6AE0") + S(cd(x, y - 10 * s, 5 * s), "#3A2E28")


def calc_(x, y, s=1):
    o = S(rd(x - 30 * s, y - 80 * s, 60 * s, 80 * s, 5), "#5A6178") + S(rd(x - 24 * s, y - 74 * s, 48 * s, 18 * s, 2), "#C8E6B0") + ln(f"M{f(x+2*s)} {f(y-65*s)}h{f(16*s)}", 3, "#3A4256")
    for i in range(3):
        for j in range(4):
            o += S(rd(x - 24 * s + i * 17 * s, y - 50 * s + j * 12 * s, 13 * s, 9 * s, 2), "#E9ECF2" if not (i == 2 and j == 3) else O, 1.5)
    return o


def rband_(x, y, rx=26, ry=12, col="#D9634A"):
    return f'<ellipse cx="{f(x)}" cy="{f(y)}" rx="{f(rx)}" ry="{f(ry)}" fill="none" stroke="{col}" stroke-width="4"/>'


def parcel_(x, y, s=1):
    return S(rd(x - 34 * s, y - 40 * s, 68 * s, 40 * s, 3), "#C68B59") + ln(f"M{f(x)} {f(y-40*s)}V{f(y)}", 4, "#E8C07D") + S(rd(x + 6 * s, y - 32 * s, 20 * s, 12 * s, 1), "#FFFFFF", 2)


def firecracker_(x, y, s=1, rot=0):
    return f'<g transform="rotate({rot} {f(x)} {f(y)})">' + S(rd(x - 5 * s, y - 20 * s, 10 * s, 20 * s, 2), RED) + ln(f"M{f(x)} {f(y-20*s)}q{f(4*s)} {f(-6*s)} 0 {f(-10*s)}", 2) + "</g>"


def bang_(x, y, r=26, col=Y):
    pts = []
    for i in range(16):
        a = math.radians(i * 22.5)
        rr = r if i % 2 == 0 else r * .55
        pts.append(f"{f(x+rr*math.cos(a))} {f(y+rr*math.sin(a))}")
    return S("M" + "L".join(pts) + "Z", col, 2)


def ffan_(x, y, s=1, col=RED):
    o = S(f"M{f(x)} {f(y)}L{f(x-40*s)} {f(y-30*s)}A{f(50*s)} {f(50*s)} 0 0 1 {f(x+40*s)} {f(y-30*s)}Z", col)
    return o + "".join(ln(f"M{f(x)} {f(y)}L{f(x+50*s*math.cos(math.radians(a)))} {f(y-50*s*math.sin(math.radians(a)))}", 1.5, "#8B3A2A") for a in (55, 70, 90, 110, 125)) + S(cd(x + 26 * s, y - 34 * s, 6 * s), "#F4EBDD", 1.5)


def crutch_(x, y, s=1, rot=0):
    return f'<g transform="rotate({rot} {f(x)} {f(y)})">' + ln(f"M{f(x)} {f(y)}V{f(y-70*s)}", 5, "#9AA1B0") + S(rd(x - 10 * s, y - 76 * s, 20 * s, 7 * s, 3), "#3A4256") + S(rd(x - 6 * s, y - 40 * s, 12 * s, 5 * s, 2), "#3A4256") + "</g>"


def wheelchair_(x, y, s=1):
    return f'<circle cx="{f(x)}" cy="{f(y-26*s)}" r="{f(26*s)}" fill="none" stroke="{B}" stroke-width="5"/>' + "".join(ln(f"M{f(x)} {f(y-26*s)}l{f(24*math.cos(math.radians(a))*s)} {f(24*math.sin(math.radians(a))*s)}", 1.5, "#9AA1B0") for a in range(0, 360, 45)) + ln(f"M{f(x-20*s)} {f(y-70*s)}L{f(x-10*s)} {f(y-30*s)}H{f(x+30*s)}L{f(x+34*s)} {f(y-4*s)}", 5, "#5A6178") + S(cd(x + 36 * s, y - 5 * s, 5 * s), "#3A4256") + ln(f"M{f(x-20*s)} {f(y-70*s)}h{f(-14*s)}", 5, "#3A4256")


def perfume_(x, y, s=1):
    return S(rd(x - 18 * s, y - 34 * s, 36 * s, 34 * s, 8), "#F4A6BD") + S(rd(x - 6 * s, y - 44 * s, 12 * s, 10 * s, 2), "#E8C24A") + S(cd(x - 10 * s, y - 48 * s, 6 * s), "#E8C24A")


def bottle_small(x, y, s=1, col="#F4A6BD"):
    return S(rd(x - 8 * s, y - 20 * s, 16 * s, 20 * s, 3), col) + S(rd(x - 5 * s, y - 36 * s, 10 * s, 16 * s, 2), "#3A4256")


def tweezers_(x, y, s=1, rot=0):
    return f'<g transform="rotate({rot} {f(x)} {f(y)})">' + ln(f"M{f(x)} {f(y)}L{f(x-5*s)} {f(y+50*s)}M{f(x)} {f(y)}L{f(x+5*s)} {f(y+50*s)}", 3, "#9AA1B0") + "</g>"


def duster_(x, y, s=1, rot=0):
    return f'<g transform="rotate({rot} {f(x)} {f(y)})">' + ln(f"M{f(x)} {f(y)}V{f(y+50*s)}", 4, "#8B5A3C") + "".join(S(ed(x + a * s, y - 14 * s - abs(a) * .2 * s, 7 * s, 18 * s), c, 1.5) for a, c in [(-12, P), (12, Y), (0, LAV)]) + "</g>"


def blocks_tower(x, y, n=5, tilt=0):
    cols = [RED, BLUE, Y, G, P, O]
    return f'<g transform="rotate({tilt} {f(x)} {f(y)})">' + "".join(S(rd(x - 16, y - 24 * (i + 1), 32, 24, 2), cols[i % 6]) for i in range(n)) + "</g>"


def heavy_box(x, y, s=1):
    return S(rd(x - 30 * s, y - 40 * s, 60 * s, 40 * s, 2), "#C68B59") + ln(f"M{f(x-30*s)} {f(y-28*s)}H{f(x+30*s)}", 3, "#E8C07D")


def seeds_(pts):
    return "".join(S(ed(x, y, 2.5, 2), "#8B5A3C", 1) for x, y in pts)


def tree_bite(x, y, s=1):
    return S(rd(x - 12 * s, y - 120 * s, 24 * s, 120 * s, 3), "#B5794A") + S(f"M{f(x-12*s)} {f(y-40*s)}L{f(x-2*s)} {f(y-30*s)}L{f(x-12*s)} {f(y-20*s)}Z", "#F4DCA8", 2) + S(f"M{f(x+12*s)} {f(y-40*s)}L{f(x+2*s)} {f(y-30*s)}L{f(x+12*s)} {f(y-20*s)}Z", "#F4DCA8", 2)


def soap_hands(x, y, s=1):
    return S(ed(x, y, 26 * s, 16 * s), "#FFE3C8") + bubbles_([(x - 16 * s, y - 16 * s, 8 * s), (x, y - 20 * s, 10 * s), (x + 16 * s, y - 14 * s, 7 * s), (x - 4 * s, y - 34 * s, 5 * s), (x + 20 * s, y - 30 * s, 4 * s)])


def _(): return S(rd(-174, -131, 348, 201, 0), "#F4EBDD") + S("M-174 -131H174V-90H-174Z", "#C68B59") + S(rd(-40, -131, 80, 40, 0), "#9CC8F0") + f'<path d="M-40 -91L-90 70H90L40 -91Z" fill="#FFF3B0" opacity=".6"/>' + fig(80, GROUND, 1, "up", pick(Y, P), "smile", flip=True) + sofa(-90, GROUND, .6)
@sc("shutter")
def _(): return S(rd(-174, -131, 348, 201, 0), "#F4DCA8") + window_(0, 20, 90, 110) + shutter_(-96, 20, 40, 110) + shutter_(56, 20, 40, 110) + fig(0, 10, .55, "wave", pick(P, Y), "smile", pick(O, B)) + sun_(130, -100, 18)
@sc("placemat")
def _(): return S(rd(-174, -131, 348, 201, 0), "#C68B59") + placemat_(0, -10, 220, 130) + plate(0, 10, 1.4) + fork_(-80, -40, .9) + spoon_(80, -40, .9)
@sc("peeler")
def _(): return fig(-50, GROUND, 1.2, "hold", pick(G, P), "smile") + carrot(10, -16, 1.4, -70) + peeler_(-8, -22, 1, 60) + "".join(ln(f"M{x} {y}q6 8 0 16", 3, O) for x, y in [(30, 20), (44, 34)])
@sc("cooler")
def _(): return S("M-174 70V40H174V70Z", "#F4DCA8") + cooler_(0, GROUND, 1.5) + "".join(S(rd(x, -60, 16, 30, 4), c) for x, c in [(-30, RED), (-8, G), (14, BLUE)]) + sun_(130, -100, 18)
@sc("picnic basket")
def _(): return S(rd(-174, 30, 348, 40, 0), "#7BC67E") + S(rd(-100, 40, 200, 30, 0), "#F08A3C") + "".join(ln(f"M{x} 40V70", 2, "#FFFFFF") for x in range(-80, 100, 30)) + pbasket_(0, 56, 1.4)
@sc("tank top")
def _(): return sun_(120, -100, 22) + fig(0, GROUND, 1.4, "stand", "#5EC98A", "smile") + S("M-21 -24H-8V-6Q-14 -12 -21 -8Z", "#FFE3C8", 0) + S("M21 -24H8V-6Q14 -12 21 -8Z", "#FFE3C8", 0) + ln("M-8 -24V-10M8 -24V-10", 3, "#5EC98A") + sweat(26, -52)
@sc("leggings")
def _(): return S(rd(-120, 56, 240, 10, 3), "#9C6ADE") + fig(0, GROUND - 10, 1.3, "up", "#F4A6BD", "smile", pick(O, B)) + ln("M-9 13L-10 56M9 13L10 56", 14, "#3A2E50")
@sc("beanie")
def _(): return "".join(snowflake(x, y, 6) for x, y in [(-120, -90), (110, -80), (130, -30)]) + bigface(0, -10, 1.6, "smile") + beanie_(0, -36, 2, RED)
@sc("bandana")
def _(): return sea(-174, 174, 40) + fig(0, GROUND, 1.3, "point", "#3A4256", "open") + S("M-22 -54Q0 -76 22 -54Z", RED) + S("M20 -58l18 -4l-6 14Z", RED)
@sc("hairpin")
def _(): return bigface(0, -10, 1.6, "smile", "#8B5A3C") + ln("M-36 -40L-12 -50", 5, "#F4A6BD") + S(cd(-34, -40, 6), Y)
@sc("locket")
def _(): return bigface(0, -40, 1.1, "smile", pick(O, B)) + locket_(0, 40, 1.6)
@sc("wristband")
def _(): return fig(-20, GROUND, 1.3, "wave", "#FFFFFF", "smile") + S(rd(1, -55, 14, 10, 3), RED) + f'<g transform="rotate(-30 60 -10)">' + ln("M60 -10V40", 4, "#8B5A3C") + S(ed(60, -40, 18, 24), "#3D6AE0") + "</g>" + S(cd(110, -80, 8), "#D9E85A")
# ---- 食べ物 ----
@sc("gravy")
def _(): return plate(0, 56, 1.8) + S(blob(0, 30, 34, random.Random(5), .15), "#F8EEDC") + S("M-24 18Q0 6 24 18Q10 30 0 24Q-10 32 -24 18Z", "#8B5A3C") + gravy_boat(60, -30, 1, -30) + ln("M30 -20Q18 0 10 14", 4, "#8B5A3C")
@sc("gummy bear")
def _(): return fig(-60, GROUND, 1.2, "hold", pick(P, Y), "smile", kid=True) + "".join(gummy_(x, y, 1.2, c) for x, y, c in [(-20, -10, RED), (60, 40, G), (90, 46, Y), (120, 40, O)])
@sc("leash")
def _(): return S(rd(-174, 50, 348, 20, 0), "#C9CED8") + fig(-70, GROUND, 1.1, "hold", pick(BLUE, O), "smile") + ln("M-38 -6Q0 20 40 -4", 3, RED) + dog_(40, GROUND, 1.2)
@sc("scone")
def _(): return plate(0, 56, 1.6) + scone_(-30, 50, 1.3) + scone_(30, 50, 1.3, True) + knife(80, 10, .8, 30)
@sc("kale")
def _(): return S(rd(-174, 40, 348, 30, 0), "#8B5A3C") + kale_(-60, 50, 1.2) + kale_(60, 50, 1.2)
@sc("guava")
def _(): return plate(0, 56, 1.6) + guava_(-34, 34, 1.3) + guava_(30, 36, 1.3, True)
@sc("cashew")
def _(): return bowl(0, 60, 1.8, "#7FA7D9", "".join(cashew_(a, b, 1.3, r) for a, b, r in [(-24, 26, -20), (0, 20, 30), (22, 28, 10)])) + cashew_(-80, 0, 2.4, 0) + cashew_(80, -10, 2.4, 40)
@sc("coop")
def _(): return S(rd(-174, 40, 348, 30, 0), "#C9A06B") + coop_(-20, GROUND, 1.3) + chicken_(110, GROUND, 1.2) + chicken_(-20, -6, .7)
@sc("hedge")
def _(): return S(rd(-174, 50, 348, 20, 0), "#9EC79F") + hedge_(30, 54, 240, 70) + fig(-120, GROUND, 1, "hold", "#6B8E23", "smile") + shears_(-80, -16, 1, -20) + "".join(ln(f"M{x} 60l4 -8", 2, "#3E8E4E") for x in (-60, -50, -40))
@sc("moss")
def _(): return S(blob(0, 20, 76, random.Random(8), .1), "#9AA1B0") + S("M-70 -10Q-56 -46 0 -52Q56 -46 70 -10Q40 -26 0 -28Q-40 -26 -70 -10Z", "#4CAF7A") + "".join(dot(x, y, 3, "#3E8E4E") for x, y in [(-50, -30), (-20, -42), (10, -42), (40, -32)])
@sc("reed")
def _(): return pond(0, 50, 174, 24) + "".join(reed_(x, 52, .9 + (i % 2) * .15) for i, x in enumerate((-150, -120, -96, 100, 124, 150))) + duck_(0, 44, 1)
@sc("lily")
def _(): return S(rd(-174, 40, 348, 30, 0), "#C68B59") + vase_(0, 50, 1.4) + ln("M0 -20V-60M0 -40L-30 -80", 3, G) + lily_(0, -70, 1.4) + lily_(-34, -88, 1.1)
@sc("orchid")
def _(): return S(rd(-60, 30, 120, 40, 4), "#E8D7B5") + ln("M0 30V-60Q0 -100 50 -96", 3, G) + S(ed(-26, 20, 30, 8), "#4CAF7A") + S(ed(26, 22, 30, 8), "#4CAF7A") + "".join(orchid_(x, y, 1.2) for x, y in [(10, -96), (34, -100), (56, -88)]) + fig(-120, GROUND, .9, "point", pick(Y, P), "smile", pick(O, B))
# ---- 景色・場所 ----
@sc("whirlpool")
def _(): return S(rd(-174, -131, 348, 201, 0), "#3E7DD1") + swirl_(0, 0, 130, "#9CC8F0") + swirl_(0, 0, 100, "#FFFFFF") + S(ed(30, -12, 10, 5), G)
@sc("lagoon")
def _(): return S(rd(-174, -20, 348, 90, 0), "#F4DCA8") + S(ed(0, 20, 130, 34), "#5EC9D9") + palm(-130, 0, 1) + palm(130, -4, .9) + sun_(-40, -100, 18)
@sc("vineyard")
def _(): return S(rd(-174, 40, 348, 30, 0), "#C9A06B") + "".join(grapevine_(x, 60, 1) for x in (-130, -60, 60, 130)) + fig(0, GROUND, 1, "hold", pick(Y, O), "smile") + basket_(30, GROUND, .5)
@sc("pasture")
def _(): return S("M-174 70V0Q0 -20 174 0V70Z", "#7BC67E") + cow(-60, GROUND - 10, 1.1) + cow(70, 30, .8)
@sc("canal")
def _(): return building(-130, 70, 80, 180, "#E8C07D") + building(130, 70, 80, 180, "#F4A6BD") + S(rd(-90, 20, 180, 50, 0), "#5EA4C9") + gondola_(0, 40, .9) + fig(40, 28, .6, "hold", "#FFFFFF", "smile")
@sc("alley")
def _(): return building(-110, 70, 120, 200, "#B5794A") + building(110, 70, 120, 200, "#9AA1B0") + S("M-50 70L-30 -40H30L50 70Z", "#C9CED8") + kitten_(0, 50, .9)
@sc("egg carton")
def _(): return S(rd(-174, 40, 348, 30, 0), "#C68B59") + S("M-90 20L-104 -50H76L90 20Z", "#C9B48A") + S(rd(-90, 20, 180, 36, 4), "#D8C6A8") + "".join(egg(x, y, 1) for x in (-60, 0, 60) for y in (14, 30))
@sc("billboard")
def _(): return S(rd(-174, 50, 348, 20, 0), "#5A6178") + billboard_(0, 50, .95) + put("car", -110, 54, .3)
@sc("gas station")
def _(): return S(rd(-174, 50, 348, 20, 0), "#C9CED8") + S("M-174 -120H174V-96H-174Z", RED) + ln("M-140 -96V70M140 -96V70", 6, "#9AA1B0") + pump_(-40, 60, 1.2) + put("car", 60, 60, .35) + ln("M-10 10Q20 30 40 30", 4)
@sc("pogo stick")
def _(): return S(rd(-174, 56, 348, 14, 0), "#C9CED8") + pogo_(0, 40, 1) + fig(0, -20, .9, "hold", pick(G, O), "open", kid=True) + "".join(ln(f"M{x} 50q4 6 8 0", 2) for x in (-20, 14)) + arrow(-60, 40, -60, 0, O, 3)
@sc("sparkler")
def _(): return S(rd(-174, -131, 348, 201, 0), NIGHT) + "".join(star(x, y, 4, Y, 1.5) for x, y in [(-140, -110), (130, -100), (-30, -120)]) + fig(-60, GROUND, 1.1, "hold", pick(P, Y), "smile", kid=True) + sparkler_(-28, -10, 1, 30) + fig(60, GROUND, 1.1, "hold", pick(G, O), "open", kid=True) + sparkler_(92, -10, 1, 20)
@sc("blimp")
def _(): return stadium_(0, GROUND, 1) + blimp_(10, -80, 1) + cloud(-120, -100, .7, "#FFFFFF")
@sc("kayak")
def _(): return S(rd(-174, 10, 348, 60, 0), "#5EA4C9") + kayak_(0, 30, 1.3) + fig(0, 40, .9, "hold", RED, "smile") + dpaddle_(20, -6, 1, -30)
@sc("raft")
def _(): return S(rd(-174, 20, 348, 50, 0), "#5EA4C9") + raft_(0, 30, 1.3) + fig(-30, 20, .8, "point", pick(Y, G), "smile") + fig(30, 20, .8, "hold", pick(P, O), "smile") + ln("M60 20V-80", 4, "#8B5A3C") + S("M62 -78L110 -60L62 -40Z", "#FFFFFF")
@sc("gosling")
def _(): return S(rd(-174, 40, 348, 30, 0), "#9EC79F") + goose_(-70, GROUND, 1.2) + "".join(chick_(x, GROUND, .8) for x in (30, 70, 110))
@sc("flippers")
def _(): return S(rd(-174, -131, 348, 201, 0), "#3E7DD1") + f'<g transform="rotate(-80 0 0)">' + fig(0, 60, 1.1, "up", "#2E3650", "smile") + flipper_(-14, 60, 1) + flipper_(2, 60, 1) + "</g>" + bubbles_([(-100, -30, 6), (-120, -60, 4)]) + fish(100, 40, .8, Y)
@sc("wetsuit")
def _(): return S("M-174 70V20H174V70Z", "#F4DCA8") + sea(-174, 174, -10) + fig(-20, GROUND, 1.3, "stand", "#2E3650", "smile") + ln("M-29 14L-30 62M-11 14L-10 62", 14, "#2E3650") + surfboard_(50, -10, 1.1, 10)
# ---- 楽器・道具 ----
@sc("banjo")
def _(): return fig(-20, GROUND, 1.3, "hold", "#C0392B", "smile") + hat(-20, -40, .5, "#B5794A") + banjo_(10, -4, 1, -50) + note(80, -80, .8, B)
@sc("bagpipes")
def _(): return fig(-10, GROUND, 1.3, "hold", "#2E7D4F", "open") + S("M-28 6H8L12 34H-32Z", "#C0392B") + bagpipes_(16, -24, 1.1) + note(90, -90, .8, B) + note(120, -60, .8, B)
@sc("metronome")
def _(): return piano_(0, GROUND, 1.2) + metronome_(-40, -20, .8, -25) + ln("M-80 -60l-8 -4M-80 -50l-10 0", 2.5, O)
@sc("palette")
def _(): return easel_(80, GROUND, 1) + fig(-60, GROUND, 1.1, "hold", "#2E3650", "smile") + beret_(-58, -46, 1, RED) + palette_(-14, -6, .8)
@sc("quill")
def _(): return S(rd(-174, 30, 348, 40, 0), "#8B5A3C") + paper_(-50, -20, 100, 60) + quill_(10, 10, 1, 30) + S(rd(80, 6, 30, 26, 4), "#3A2E28")
@sc("sharpener")
def _(): return S(rd(-174, 40, 348, 30, 0), "#C68B59") + sharpener_(0, 50, 2) + pencil_(-70, 10, 1.4, 0) + "".join(ln(f"M{x} 60q6 -4 10 0", 2, "#E8B25E") for x in (40, 56, 70))
@sc("calculator")
def _(): return S(rd(-174, 40, 348, 30, 0), "#C68B59") + calc_(30, 60, 1.2) + fig(-90, GROUND, 1, "point", pick(G, Y), "smile")
@sc("rubber band")
def _(): return S(rd(-174, 40, 348, 30, 0), "#C68B59") + "".join(pencil_(-20 + i * 10, 40, 1.3, -90 + (i - 2) * 6, c) for i, c in enumerate([RED, Y, BLUE, G, O])) + rband_(0, -4, 32, 9)
@sc("parcel")
def _(): return door_(-110, GROUND, 1, "#B5794A") + fig(0, GROUND, 1.2, "give", "#3D6AE0", "smile") + hat(0, -40, .5, "#3D6AE0") + parcel_(44, 10, 1) + fig(110, GROUND, 1, "stand", pick(P, Y), "smile", flip=True)
@sc("firecracker")
def _(): return S(rd(-174, 50, 348, 20, 0), "#C9CED8") + "".join(firecracker_(x, 50, 1.2, r) for x, r in [(-60, 0), (0, 30), (60, -20)]) + "".join(bang_(x, y, r) for x, y, r in [(-60, -20, 26), (10, -40, 30), (70, -10, 22)])
@sc("folding fan")
def _(): return sun_(120, -100, 20) + fig(-30, GROUND, 1.3, "hold", pick(LAV, P), "smile", pick(O, B)) + ffan_(10, -20, .9, RED)
@sc("crutch")
def _(): return S(rd(-174, 56, 348, 14, 0), "#C9CED8") + fig(0, GROUND, 1.2, "hold", pick(BLUE, G), "smile") + crutch_(-24, GROUND, 1.1, 6) + crutch_(24, GROUND, 1.1, -6) + S(rd(4, 30, 16, 30, 4), "#FFFFFF")
@sc("wheelchair")
def _(): return wheelchair_(-20, GROUND, 1.3) + fig(-14, 30, .9, "sit", "#9C6ADE", "smile", "#D7DCE4") + fig(-90, GROUND, 1.1, "hold", pick(Y, P), "smile")
@sc("perfume")
def _(): return bigface(-60, -10, 1.4, "smile", "#8B5A3C") + perfume_(60, 40, 1.4) + "".join(dot(x, y, 2.5, "#F4A6BD") for x, y in [(20, -20), (0, -30), (10, -40), (-14, -20)])
@sc("nail polish")
def _(): return S(rd(-174, 40, 348, 30, 0), "#F4EBDD") + S(ed(-30, 30, 50, 16), "#FFE3C8") + "".join(S(ed(-60 + i * 14, 18, 5, 7), "#F4A6BD", 2) for i in range(4)) + bottle_small(60, 50, 1.6, "#F4A6BD")
@sc("tweezers")
def _(): return S(rd(-174, 40, 348, 30, 0), "#E8D7B5") + tweezers_(0, -80, 1.6, 0) + S(cd(0, 4, 6), RED) + "".join(S(cd(x, 50, 6), c) for x, c in [(-60, BLUE), (-40, Y), (40, G), (60, P)]) + fig(-130, GROUND, .8, "point", pick(O, G), "smile")
@sc("feather duster")
def _(): return shelf(40, GROUND, 1.2) + fig(-80, GROUND, 1.1, "up", pick(P, Y), "smile") + duster_(-56, -80, 1, 30) + "".join(S(cd(x, y, 3), "#C9CED8", 1) for x, y in [(-20, -90), (-10, -100), (0, -86)])
@sc("joey")
def _(): return S(f"M-174 70V40Q0 30 174 40V70Z", "#E8C07D") + kangaroo_(0, GROUND, 1.6)
# ---- 動作 ----
@sc("gnaw")
def _(): return S(rd(-174, 40, 348, 30, 0), "#9EC79F") + tree_bite(40, GROUND, 1) + beaver_(-20, GROUND, 1.3) + "".join(ln(f"M{x} 60l4 -4", 2, "#E8C07D") for x in (20, 30, 54))
@sc("nuzzle")
def _(): return S(rd(-174, 40, 348, 30, 0), "#9EC79F") + horse(-60, GROUND, 1.4, "#8B5A3C") + fig(60, GROUND, 1.1, "stand", pick(P, Y), "smile", pick(O, B), kid=True, flip=True)
@sc("pounce")
def _(): return S(rd(-174, 56, 348, 14, 0), "#C68B59") + f'<g transform="rotate(-20 -20 0)">' + kitten_(-20, 20, 1.3) + "</g>" + ball(80, 54, 14, RED) + lines_fast(-110, 0, 3)
@sc("prowl")
def _(): return S(rd(-174, 30, 348, 40, 0), "#C9A06B") + tiger_(0, GROUND, 1.4) + "".join(ln(f"M{x} 70l{d} -40", 4, "#9EAF5A") for x, d in [(-150, 4), (-130, -4), (-110, 6), (120, -4), (140, 4), (160, -6)])
@sc("scurry")
def _(): return S(rd(-174, -131, 348, 201, 0), "#F4EBDD") + S("M90 70V30Q110 10 130 30V70Z", "#3A2E28") + "".join(mouse_(x, GROUND, 1) + lines_fast(x - 40, 56, 2, 16, 6) for x in (-90, -30, 40))
@sc("topple")
def _(): return S(rd(-174, 50, 348, 20, 0), "#C68B59") + blocks_tower(-20, 50, 3, 0) + f'<g transform="rotate(40 -4 -22)">' + "".join(S(rd(-20, -46 - 24 * i, 32, 24, 2), [G, P, O][i]) for i in range(3)) + "</g>" + fig(110, GROUND, .9, "up", pick(Y, BLUE), "open", kid=True, flip=True) + "".join(ln(f"M{x} -80l8 -6", 2.5, O) for x in (50, 60))
@sc("teeter")
def _(): return S(rd(-60, 18, 130, 10, 2), "#C68B59") + ln("M-50 28V70M60 28V70", 6, "#8B5A3C") + f'<g transform="rotate(20 60 18)">' + vase_(60, 18, 1.1, P) + "</g>" + "".join(ln(f"M{x} {y}l{dx} 0", 2.5, O) for x, y, dx in [(100, -20, 10), (100, -8, 12)]) + fig(-120, GROUND, .9, "up", pick(Y, BLUE), "open", kid=True)
@sc("stagger")
def _(): return S(rd(-174, 56, 348, 14, 0), "#C9CED8") + f'<g transform="rotate(10 0 70)">' + fig(0, GROUND, 1.2, "up", pick(RED, BLUE), "open") + heavy_box(0, -40, 1.4) + "</g>" + sweat(-40, -40) + ln("M-60 30q-10 -6 -20 0M60 20q10 -6 20 0", 2.5, O)
@sc("mow")
def _(): return S(rd(-174, 40, 348, 30, 0), "#9EC79F") + S(rd(-174, 40, 120, 30, 0), "#5E9E4A") + fig(-30, GROUND, 1.1, "hold", "#3D6AE0", "smile") + mower_(60, GROUND, 1.3) + "".join(ln(f"M{x} 40l4 -8", 2, "#5E9E4A") for x in (90, 100, 110))
@sc("sow")
def _(): return S(rd(-174, 30, 348, 40, 0), "#8B5A3C") + "".join(ln(f"M-174 {y}H174", 2, "#6B4528") for y in (44, 58)) + fig(-40, 30, 1, "give", "#6B8E23", "smile") + hat(-40, -50, .5, Y) + seeds_([(0, 0), (6, 10), (-4, 16), (10, 24), (2, 32)])
@sc("herd")
def _(): return S(rd(-174, 40, 348, 30, 0), "#9EC79F") + "".join(sheep_(x, GROUND, .9) for x in (-30, 20, 70, 120)) + dog_(-120, GROUND, .9) + lines_fast(-170, 30, 2)
@sc("shred")
def _(): return fig(-40, GROUND, 1.2, "hold", pick(BLUE, O), "smile") + "".join(f'<rect x="{x}" y="{y}" width="6" height="34" fill="#FFFFFF" stroke="{B}" stroke-width="1.5" transform="rotate({r} {x} {y})"/>' for x, y, r in [(0, -20, 10), (12, -16, -6), (24, -24, 20), (40, 20, 70), (60, 40, -50), (80, 50, 30)])
@sc("snip")
def _(): return ln("M-174 -10H174", 10, RED) + S("M-10 -10l-4 30l-6 -20Z", RED) + scissors_(10, -10, 1.6, 0) + fig(-110, GROUND, 1, "hold", pick(Y, P), "smile")
@sc("lather")
def _(): return S(rd(-174, 30, 348, 40, 0), "#E9ECF2") + soap_hands(0, 0, 1.8) + S(rd(70, 30, 40, 20, 8), "#F4A6BD")
@sc("gasp")
def _(): return fig(-70, GROUND, 1.2, "up", pick(P, Y), "open", pick(O, B)) + S(rd(-10, 18, 130, 10, 2), "#C68B59") + ln("M0 28V70M110 28V70", 6, "#8B5A3C") + cake(55, 28, 1.6) + "".join(ln(f"M{x} {y}l{dx} {dy}", 3, O) for x, y, dx, dy in [(-100, -80, -8, -10), (-70, -90, 0, -12), (-40, -80, 8, -10)])
@sc("glare")
def _(): return kitten_(-70, GROUND, 1.3) + dog_(60, GROUND, 1.1) + "".join(ln(f"M{x} {y}l8 -6", 3, RED) for x, y in [(-40, -6), (-30, -10)])
@sc("wriggle")
def _(): return S(rd(-174, 20, 348, 50, 0), "#8B5A3C") + worm_(0, 40, 3.2) + "".join(ln(f"M{x} {y}q-6 6 0 12", 2.5, O) for x, y in [(-90, 0), (90, 0)])
@sc("wrestle")
def _(): return S(rd(-174, 50, 348, 20, 0), "#C68B59") + f'<g transform="rotate(-20 -20 60)">' + dog_(-60, GROUND, .9, "#D9A066") + "</g>" + f'<g transform="translate(40 0) scale(-1 1)"><g transform="rotate(-20 -20 60)">' + dog_(-60, GROUND, .9, "#8B5A3C") + "</g></g>" + "".join(ln(f"M{x} -30l4 -8", 2.5, O) for x in (-10, 0, 10))
@sc("hibernate")
def _(): return S(rd(-174, -131, 348, 201, 0), "#DDEFFF") + S("M-130 70Q-130 -60 0 -70Q130 -60 130 70Z", "#8B6A4A") + S("M-90 70Q-90 -20 0 -26Q90 -20 90 70Z", "#3A2E28") + S(ed(0, 46, 50, 26), "#8B5A3C") + S(cd(-40, 30, 18), "#8B5A3C") + S(cd(-48, 14, 6), "#8B5A3C") + ln("M-50 30q4 3 8 0", 2) + zz(30, -10, 1.2) + "".join(snowflake(x, y, 6) for x, y in [(-150, -100), (150, -80), (140, -10)])
@sc("trot")
def _(): return S(rd(-174, 40, 348, 30, 0), "#9EC79F") + horse(0, GROUND, 1.2, "#C68B59") + lines_fast(-110, 10, 3)
# ---- ようす ----
@sc("freckled")
def _(): return bigface(0, -10, 1.6, "smile", O) + "".join(dot(x, y, 2.6, "#B5652F") for x, y in [(-30, 4), (-22, 10), (-36, 12), (-26, 16), (30, 4), (22, 10), (36, 12), (26, 16)])
@sc("rosy")
def _(): return "".join(snowflake(x, y, 6) for x, y in [(-120, -90), (110, -80)]) + bigface(0, -10, 1.6, "smile", pick(O, B)) + S(cd(-30, 8, 10), "#F28DA0", 0) + S(cd(30, 8, 10), "#F28DA0", 0)
@sc("scruffy")
def _(): return door_(-90, GROUND, 1, "#B5794A") + dog_(30, GROUND, 1.4, "#B8A27A", True)
@sc("grimy")
def _(): return hand(-50, 10, 90, "#FFE3C8", -10) + hand(50, 10, 90, "#FFE3C8", 10) + "".join(S(blob(x, y, r, random.Random(x + 50), .4), "#5A4A3A", 0) for x, y, r in [(-56, 20, 12), (-36, 36, 8), (-62, -30, 6), (40, 18, 12), (60, 40, 8), (36, -34, 6)])
@sc("overripe")
def _(): return plate(0, 56, 1.6) + banana(0, 30, 1.6, 0) + "".join(S(cd(x, y, r), "#5E3B22", 0) for x, y, r in [(-20, 30, 4), (0, 34, 5), (16, 26, 3), (-8, 22, 3)]) + "".join(ln(f"M{x} -10l2 -8", 2, "#9AA1B0") for x in (-10, 10))
@sc("unripe")
def _(): return S(rd(-174, 40, 348, 30, 0), "#8B5A3C") + ln("M0 50V-80", 4, "#3E8E4E") + "".join(S(cd(x, y, 14), "#8DC46E") + S(f"M{x-6} {y-12}l6 4l6 -4", G) for x, y in [(-30, -50), (30, -30), (-20, 0)])
@sc("lukewarm")
def _(): return fig(0, 50, .9, "hold", pick(P, Y), "flat", kid=True) + bathtub_(0, GROUND, 1.5) + S(rd(-80, 4, 160, 6, 2), "#9CC8F0", 0) + "".join(ln(f"M{x} -40q-4 -6 0 -12", 1.5, "#C9CED8") for x in (-60,))
@sc("steaming")
def _(): return S(rd(-174, 40, 348, 30, 0), "#C68B59") + bowl(0, 50, 1.8, RED, S(ed(0, 18, 54, 9), "#E89A4A")) + "".join(ln(f"M{x} 0q-10 -16 0 -32t0 -32", 3, "#9AA1B0") for x in (-24, 0, 24))
@sc("gusty")
def _(): return tree(-100, 0, 1.4) + fig(30, GROUND, 1.2, "hold", pick(Y, P), "open") + "".join(ln(f"M{x} {y}q30 -10 60 0", 3, "#9AA1B0") for x, y in [(-170, -60), (-130, -20), (-160, 20)]) + "".join(S(ed(x, y, 6, 3), G, 1.5) for x, y in [(80, -80), (120, -40), (100, -100)]) + hat(110, -110, .4, RED)
@sc("overcast")
def _(): return S(rd(-174, -131, 348, 201, 0), "#C9CED8") + "".join(cloud(x, y, 1.3, "#9AA1B0") for x, y in [(-110, -90), (0, -100), (110, -86), (-50, -60), (60, -56)]) + fig(0, GROUND, 1, "stand", pick(BLUE, O), "flat")
@sc("sleek")
def _(): return S(rd(-174, 20, 348, 50, 0), "#9AA1B0") + seal_(0, GROUND, 1.6) + "".join(ln(f"M{x} -20l6 -8", 2, "#FFFFFF") for x in (-30, -14))
@sc("graceful")
def _(): return pond(0, 40, 174, 30) + swan_(0, 40, 1.5)
# ---- 副詞 ----
@sc("greedily")
def _(): return S(rd(-174, 40, 348, 30, 0), "#C68B59") + fig(-30, GROUND, 1.3, "hold", pick(G, Y), "open", kid=True) + "".join(S(cd(x, y, 8), c) for x, y, c in [(6, -10, RED), (18, -4, Y), (14, -16, BLUE), (24, -14, G), (60, 50, P)]) + bowl(80, GROUND, 1, BLUE)
@sc("reluctantly")
def _(): return S(rd(-174, 40, 348, 30, 0), "#C68B59") + fig(-30, GROUND, 1.3, "hold", pick(BLUE, P), "sad", kid=True) + carrot(10, -16, .9, -60) + plate(60, 50, 1.2) + "".join(carrot(50 + i * 12, 40, .5, 0) for i in range(2))
@sc("messily")
def _(): return highchair_(-20, GROUND, 1.3) + fig(-14, 6, .55, "sit", Y, "smile", kid=True) + "".join(S(blob(x, y, r, random.Random(x + 9), .4), "#F08A3C", 1.5) for x, y, r in [(0, -40, 6), (30, -20, 8), (60, 50, 10), (-60, 56, 8), (-24, -60, 5)]) + bowl(26, -16, .5, BLUE)
@sc("roughly")
def _(): return fig(-40, GROUND, 1.2, "hold", pick(RED, O), "open", kid=True) + kitten_(20, -10, .9) + "".join(ln(f"M{x} {y}l{dx} {dy}", 3, O) for x, y, dx, dy in [(50, -60, 10, -8), (60, -40, 12, 0)]) + fig(120, GROUND, .9, "point", pick(G, P), "flat", flip=True)
@sc("rear")
def _(): return S(rd(-174, 40, 348, 30, 0), "#9EC79F") + f'<g transform="rotate(-35 -40 70)">' + horse(0, GROUND, 1.4, "#8B5A3C") + "</g>" + "".join(ln(f"M{x} {y}l{dx} {dy}", 3, O) for x, y, dx, dy in [(80, -100, 10, -8), (90, -84, 14, 0)])
@sc("hopscotch")
def _(): return S(rd(-174, 20, 348, 50, 0), "#C9CED8") + "".join(f'<rect x="{x}" y="{y}" width="34" height="16" fill="none" stroke="#FFFFFF" stroke-width="3"/>' for x, y in [(-120, 44), (-86, 36), (-86, 52), (-52, 44), (-18, 36), (-18, 52), (16, 44)]) + fig(-36, 50, .9, "up", pick(P, Y), "smile", pick(O, B), kid=True) + fig(110, GROUND, .9, "stand", pick(G, BLUE), "smile", kid=True, flip=True) + S(cd(33, 52, 5), RED)
@sc("leapfrog")
def _(): return S(rd(-174, 50, 348, 20, 0), "#9EC79F") + fig(-10, 68, 1, "sit", pick(BLUE, G), "smile", kid=True, flip=True) + fig(-4, 4, 1, "stand", pick(RED, Y), "open", kid=True) + ln("M-110 50Q-70 -100 0 -80", 2, "#9AA1B0") + fig(110, GROUND, .8, "wave", pick(P, O), "smile", kid=True, flip=True)


# ---------- 追加の100語(22回目)の例文の絵 ----------
def wheels_(x, y, xs, r=11, s=1):
    return "".join(S(cd(x + d * s, y - r * s, r * s), "#3A4256") + S(cd(x + d * s, y - r * s, 4 * s), "#C9CED8", 2) for d in xs)


def cab_(x, y, s=1, col=RED):
    """右向きの運転席。x は運転席の左端。"""
    return S(f"M{f(x)} {f(y-56*s)}H{f(x+24*s)}L{f(x+40*s)} {f(y-32*s)}V{f(y-10*s)}H{f(x)}Z", col) + S(f"M{f(x+4*s)} {f(y-50*s)}H{f(x+22*s)}L{f(x+33*s)} {f(y-34*s)}H{f(x+4*s)}Z", "#9CC8F0", 2)


def tractor_(x, y, s=1):
    o = S(rd(x - 50 * s, y - 50 * s, 60 * s, 26 * s, 4), RED) + S(rd(x - 10 * s, y - 84 * s, 36 * s, 50 * s, 3), RED) + S(rd(x - 4 * s, y - 78 * s, 24 * s, 20 * s, 2), "#9CC8F0", 2) + ln(f"M{f(x-40*s)} {f(y-50*s)}V{f(y-72*s)}", 5, "#3A4256")
    return o + S(cd(x + 8 * s, y - 26 * s, 26 * s), "#3A4256") + S(cd(x + 8 * s, y - 26 * s, 10 * s), Y, 2) + S(cd(x - 42 * s, y - 14 * s, 14 * s), "#3A4256") + S(cd(x - 42 * s, y - 14 * s, 5 * s), Y, 2)


def bulldozer_(x, y, s=1):
    o = S(rd(x - 60 * s, y - 24 * s, 100 * s, 24 * s, 12), "#3A4256") + "".join(S(cd(x + d * s, y - 12 * s, 7 * s), "#9AA1B0", 2) for d in (-44, -20, 4, 28))
    o += S(rd(x - 50 * s, y - 56 * s, 80 * s, 32 * s, 3), "#F7C948") + S(rd(x - 20 * s, y - 84 * s, 40 * s, 30 * s, 3), "#F7C948") + S(rd(x - 14 * s, y - 78 * s, 28 * s, 18 * s, 2), "#9CC8F0", 2)
    return o + ln(f"M{f(x+30*s)} {f(y-40*s)}L{f(x+56*s)} {f(y-30*s)}", 6, "#3A4256") + S(f"M{f(x+52*s)} {f(y-60*s)}Q{f(x+66*s)} {f(y-30*s)} {f(x+56*s)} {f(y)}H{f(x+70*s)}V{f(y-60*s)}Z", "#F7C948")


def dumptruck_(x, y, s=1, tilt=0):
    o = f'<g transform="rotate({tilt} {f(x-60*s)} {f(y-30*s)})">' + S(f"M{f(x-64*s)} {f(y-30*s)}L{f(x-60*s)} {f(y-70*s)}H{f(x+16*s)}V{f(y-30*s)}Z", "#F08A3C") + "</g>"
    return o + S(rd(x - 64 * s, y - 30 * s, 84 * s, 12 * s, 2), "#5A6178") + cab_(x + 20 * s, y - 4 * s, s, "#F08A3C") + wheels_(x, y, (-44, -20, 40), 12, s)


def firetruck_(x, y, s=1):
    o = S(rd(x - 80 * s, y - 50 * s, 110 * s, 40 * s, 4), RED) + cab_(x + 30 * s, y, s, RED) + ln(f"M{f(x-84*s)} {f(y-60*s)}L{f(x+30*s)} {f(y-68*s)}", 7, "#C9CED8") + "".join(ln(f"M{f(x-80*s+i*14*s)} {f(y-61*s-i*s)}l0 {f(-7*s)}", 2, "#5A6178") for i in range(8))
    return o + ln(f"M{f(x-80*s)} {f(y-30*s)}H{f(x+30*s)}", 3, "#FFFFFF") + wheels_(x, y, (-56, 0, 50), 12, s) + S(rd(x + 34 * s, y - 64 * s, 14 * s, 6 * s, 2), "#3D6AE0")


def ambulance_(x, y, s=1):
    o = S(rd(x - 70 * s, y - 70 * s, 100 * s, 60 * s, 4), "#FFFFFF") + cab_(x + 30 * s, y, s, "#FFFFFF") + S(f"M{f(x-26*s)} {f(y-56*s)}h8v10h10v8h-10v10h-8v-10h-10v-8h10Z", RED, 2)
    return o + ln(f"M{f(x-70*s)} {f(y-24*s)}H{f(x+70*s)}", 4, RED) + S(rd(x + 30 * s, y - 64 * s, 14 * s, 8 * s, 2), RED) + wheels_(x, y, (-46, 44), 12, s)


def policecar_(x, y, s=1):
    o = S(f"M{f(x-60*s)} {f(y-12*s)}V{f(y-30*s)}L{f(x-36*s)} {f(y-34*s)}L{f(x-20*s)} {f(y-56*s)}H{f(x+24*s)}L{f(x+40*s)} {f(y-34*s)}L{f(x+60*s)} {f(y-30*s)}V{f(y-12*s)}Z", "#FFFFFF")
    o += S(f"M{f(x-60*s)} {f(y-12*s)}V{f(y-30*s)}H{f(x+60*s)}V{f(y-12*s)}Z", "#2E3650") + S(f"M{f(x-16*s)} {f(y-52*s)}H{f(x+20*s)}L{f(x+32*s)} {f(y-34*s)}H{f(x-28*s)}Z", "#9CC8F0", 2)
    return o + S(rd(x - 12 * s, y - 64 * s, 12 * s, 8 * s, 2), RED) + S(rd(x, y - 64 * s, 12 * s, 8 * s, 2), "#3D6AE0") + wheels_(x, y, (-36, 36), 11, s)


def car_(x, y, s=1, col=BLUE):
    return S(f"M{f(x-50*s)} {f(y-12*s)}V{f(y-30*s)}L{f(x-30*s)} {f(y-34*s)}L{f(x-16*s)} {f(y-52*s)}H{f(x+20*s)}L{f(x+34*s)} {f(y-34*s)}L{f(x+50*s)} {f(y-30*s)}V{f(y-12*s)}Z", col) + S(f"M{f(x-12*s)} {f(y-48*s)}H{f(x+16*s)}L{f(x+26*s)} {f(y-34*s)}H{f(x-22*s)}Z", "#9CC8F0", 2) + wheels_(x, y, (-30, 30), 10, s)


def towtruck_(x, y, s=1):
    o = S(rd(x - 30 * s, y - 30 * s, 60 * s, 18 * s, 3), "#F7C948") + cab_(x + 30 * s, y - 4 * s, s, "#F7C948") + ln(f"M{f(x-10*s)} {f(y-30*s)}L{f(x-40*s)} {f(y-70*s)}L{f(x-60*s)} {f(y-40*s)}", 5, "#5A6178")
    return o + wheels_(x, y, (-14, 50), 11, s) + S(rd(x + 34 * s, y - 64 * s, 14 * s, 6 * s, 2), O)


def garbagetruck_(x, y, s=1):
    o = S(rd(x - 80 * s, y - 66 * s, 104 * s, 56 * s, 6), "#4CAF7A") + cab_(x + 24 * s, y, s, "#4CAF7A") + S(f"M{f(x-80*s)} {f(y-66*s)}L{f(x-96*s)} {f(y-56*s)}V{f(y-16*s)}L{f(x-80*s)} {f(y-10*s)}Z", "#3E8E4E")
    return o + "".join(ln(f"M{f(x-70*s+i*20*s)} {f(y-56*s)}V{f(y-20*s)}", 2, "#3E8E4E") for i in range(5)) + wheels_(x, y, (-56, 0, 44), 12, s)


def motorcycle_(x, y, s=1, col=RED):
    o = S(cd(x - 34 * s, y - 16 * s, 16 * s), "#3A4256") + S(cd(x - 34 * s, y - 16 * s, 6 * s), "#C9CED8", 2) + S(cd(x + 34 * s, y - 16 * s, 16 * s), "#3A4256") + S(cd(x + 34 * s, y - 16 * s, 6 * s), "#C9CED8", 2)
    o += S(f"M{f(x-30*s)} {f(y-24*s)}L{f(x-16*s)} {f(y-44*s)}H{f(x+16*s)}L{f(x+30*s)} {f(y-24*s)}Z", col) + S(rd(x - 26 * s, y - 50 * s, 30 * s, 8 * s, 4), "#3A2E28")
    return o + ln(f"M{f(x+20*s)} {f(y-40*s)}L{f(x+34*s)} {f(y-16*s)}M{f(x+20*s)} {f(y-40*s)}L{f(x+16*s)} {f(y-60*s)}h{f(10*s)}", 4, "#5A6178")


def heli_(x, y, s=1, col=RED):
    o = S(ed(x, y, 40 * s, 26 * s), col) + S(f"M{f(x-36*s)} {f(y-6*s)}L{f(x-100*s)} {f(y-14*s)}V{f(y-2*s)}L{f(x-36*s)} {f(y+8*s)}Z", col) + S(f"M{f(x+6*s)} {f(y-20*s)}Q{f(x+36*s)} {f(y-18*s)} {f(x+36*s)} {f(y+4*s)}H{f(x+6*s)}Z", "#9CC8F0", 2)
    o += ln(f"M{f(x)} {f(y-26*s)}V{f(y-36*s)}M{f(x-70*s)} {f(y-36*s)}H{f(x+70*s)}", 4, "#3A4256") + ln(f"M{f(x-100*s)} {f(y-24*s)}V{f(y+8*s)}", 3, "#3A4256")
    return o + ln(f"M{f(x-24*s)} {f(y+30*s)}H{f(x+30*s)}M{f(x-14*s)} {f(y+22*s)}V{f(y+30*s)}M{f(x+20*s)} {f(y+22*s)}V{f(y+30*s)}", 3, "#3A4256")


def ferry_(x, y, s=1):
    o = S(f"M{f(x-100*s)} {f(y-20*s)}H{f(x+100*s)}L{f(x+84*s)} {f(y+12*s)}H{f(x-84*s)}Z", "#3D6AE0") + S(rd(x - 70 * s, y - 50 * s, 140 * s, 30 * s, 3), "#FFFFFF") + S(rd(x - 40 * s, y - 72 * s, 80 * s, 22 * s, 3), "#FFFFFF")
    o += "".join(S(rd(x + d * s, y - 44 * s, 14 * s, 12 * s, 2), "#9CC8F0", 2) for d in (-62, -40, -18, 4, 26, 48))
    return o + car_(x - 40 * s, y - 20 * s, .45 * s, RED) + S(rd(x + 8 * s, y - 90 * s, 16 * s, 18 * s, 2), RED)


def tugboat_(x, y, s=1):
    return S(f"M{f(x-50*s)} {f(y-16*s)}H{f(x+50*s)}L{f(x+40*s)} {f(y+10*s)}H{f(x-40*s)}Z", RED) + S(rd(x - 20 * s, y - 46 * s, 40 * s, 30 * s, 3), "#FFFFFF") + S(rd(x - 12 * s, y - 40 * s, 24 * s, 10 * s, 2), "#9CC8F0", 2) + S(rd(x - 6 * s, y - 66 * s, 12 * s, 20 * s, 2), "#3A4256") + "".join(S(cd(x + d * s, y - 8 * s, 6 * s), "#3A4256") for d in (-42, 42))


def yacht_(x, y, s=1):
    return S(f"M{f(x-60*s)} {f(y-10*s)}H{f(x+60*s)}L{f(x+44*s)} {f(y+10*s)}H{f(x-44*s)}Z", "#FFFFFF") + ln(f"M{f(x)} {f(y-10*s)}V{f(y-120*s)}", 4, "#5A6178") + S(f"M{f(x+4*s)} {f(y-118*s)}L{f(x+56*s)} {f(y-16*s)}H{f(x+4*s)}Z", "#FFFFFF") + S(f"M{f(x-4*s)} {f(y-100*s)}L{f(x-44*s)} {f(y-16*s)}H{f(x-4*s)}Z", "#9CC8F0")


def tram_(x, y, s=1, col=Y):
    o = S(rd(x - 90 * s, y - 70 * s, 180 * s, 56 * s, 10), col) + "".join(S(rd(x + d * s, y - 60 * s, 24 * s, 20 * s, 3), "#9CC8F0", 2) for d in (-80, -50, -20, 10, 40, 64))
    return o + ln(f"M{f(x)} {f(y-70*s)}L{f(x-20*s)} {f(y-96*s)}H{f(x+20*s)}", 3, "#3A4256") + wheels_(x, y, (-60, -36, 36, 60), 8, s)


def cablecar_(x, y, s=1, col=RED):
    return ln(f"M{f(x)} {f(y-60*s)}V{f(y-30*s)}", 4, "#3A4256") + S(rd(x - 30 * s, y - 30 * s, 60 * s, 46 * s, 8), col) + S(rd(x - 24 * s, y - 22 * s, 48 * s, 18 * s, 3), "#9CC8F0", 2)


def sleigh_(x, y, s=1, col=RED):
    return ln(f"M{f(x-50*s)} {f(y)}H{f(x+40*s)}Q{f(x+60*s)} {f(y)} {f(x+56*s)} {f(y-16*s)}", 4, "#E8C24A") + ln(f"M{f(x-30*s)} {f(y)}V{f(y-14*s)}M{f(x+20*s)} {f(y)}V{f(y-14*s)}", 3, "#E8C24A") + S(f"M{f(x-50*s)} {f(y-14*s)}H{f(x+34*s)}Q{f(x+44*s)} {f(y-30*s)} {f(x+30*s)} {f(y-44*s)}H{f(x-10*s)}L{f(x-20*s)} {f(y-30*s)}H{f(x-46*s)}L{f(x-56*s)} {f(y-56*s)}Z", col)


def carriage_(x, y, s=1):
    return S(f"M{f(x-40*s)} {f(y-30*s)}Q{f(x-46*s)} {f(y-90*s)} {f(x)} {f(y-94*s)}Q{f(x+46*s)} {f(y-90*s)} {f(x+40*s)} {f(y-30*s)}Z", "#F4A6BD") + S(ed(x, y - 64 * s, 14 * s, 18 * s), "#9CC8F0", 2) + crown_(x, y - 104 * s, .6 * s) + "".join(f'<circle cx="{f(x+d*s)}" cy="{f(y-18*s)}" r="{f(18*s)}" fill="#FFFFFF" stroke="{B}" stroke-width="4"/>' + ln(f"M{f(x+d*s-18*s)} {f(y-18*s)}h{f(36*s)}M{f(x+d*s)} {f(y-36*s)}v{f(36*s)}", 2, "#C9A23A") for d in (-30, 30))


def snowmobile_(x, y, s=1):
    return ln(f"M{f(x-50*s)} {f(y)}H{f(x+40*s)}Q{f(x+60*s)} {f(y)} {f(x+56*s)} {f(y-12*s)}", 4, "#3A4256") + S(f"M{f(x-50*s)} {f(y-10*s)}H{f(x+30*s)}L{f(x+50*s)} {f(y-30*s)}L{f(x+20*s)} {f(y-40*s)}H{f(x-40*s)}Z", "#3D6AE0") + S(rd(x - 50 * s, y - 16 * s, 60 * s, 10 * s, 4), "#3A4256") + ln(f"M{f(x+20*s)} {f(y-40*s)}L{f(x+14*s)} {f(y-56*s)}h{f(12*s)}", 4, "#5A6178")


def unicorn_(x, y, s=1):
    return horse(x, y, s, "#FFFFFF") + S(f"M{f(x+40*s)} {f(y-78*s)}L{f(x+46*s)} {f(y-104*s)}L{f(x+50*s)} {f(y-76*s)}Z", Y) + ln(f"M{f(x+30*s)} {f(y-74*s)}Q{f(x+16*s)} {f(y-64*s)} {f(x+14*s)} {f(y-48*s)}", 6, "#F4A6BD") + ln(f"M{f(x-34*s)} {f(y-46*s)}q{f(-14*s)} {f(6*s)} {f(-12*s)} {f(24*s)}", 6, "#B9A6F0")


def dragon_(x, y, s=1, fire=True):
    c = "#4CAF7A"
    o = S(f"M{f(x-60*s)} {f(y-20*s)}Q{f(x-110*s)} {f(y-10*s)} {f(x-120*s)} {f(y-40*s)}Q{f(x-96*s)} {f(y-24*s)} {f(x-60*s)} {f(y-36*s)}Z", c)
    o += S(ed(x - 20 * s, y - 34 * s, 46 * s, 30 * s), c) + "".join(S(rd(x + d * s, y - 14 * s, 12 * s, 14 * s, 3), c) for d in (-50, -10, 14))
    o += S(f"M{f(x-30*s)} {f(y-56*s)}L{f(x-60*s)} {f(y-110*s)}L{f(x-10*s)} {f(y-70*s)}Z", "#7FC98A")
    o += S(f"M{f(x+16*s)} {f(y-50*s)}L{f(x+30*s)} {f(y-84*s)}Q{f(x+60*s)} {f(y-96*s)} {f(x+70*s)} {f(y-80*s)}L{f(x+56*s)} {f(y-66*s)}L{f(x+34*s)} {f(y-66*s)}L{f(x+26*s)} {f(y-40*s)}Z", c)
    o += dot(x + 50 * s, y - 84 * s, 2.5 * s) + "".join(S(f"M{f(x+a*s)} {f(y-60*s+a*.0)}l{f(-6*s)} {f(-10*s)}l{f(12*s)} 0Z", Y, 1.5) for a in ())
    if fire:
        o += S(f"M{f(x+70*s)} {f(y-80*s)}Q{f(x+110*s)} {f(y-110*s)} {f(x+150*s)} {f(y-90*s)}Q{f(x+120*s)} {f(y-80*s)} {f(x+150*s)} {f(y-64*s)}Q{f(x+110*s)} {f(y-60*s)} {f(x+70*s)} {f(y-74*s)}Z", O) + S(f"M{f(x+74*s)} {f(y-78*s)}Q{f(x+100*s)} {f(y-90*s)} {f(x+124*s)} {f(y-80*s)}Q{f(x+100*s)} {f(y-72*s)} {f(x+74*s)} {f(y-76*s)}Z", Y, 0)
    return o


def wings_(x, y, s=1, col="#DDEFFF"):
    return S(ed(x - 14 * s, y, 14 * s, 9 * s), col, 2) + S(ed(x + 14 * s, y, 14 * s, 9 * s), col, 2)


def oil_lamp(x, y, s=1):
    return S(f"M{f(x-30*s)} {f(y)}Q{f(x-36*s)} {f(y-24*s)} {f(x)} {f(y-24*s)}Q{f(x+30*s)} {f(y-24*s)} {f(x+50*s)} {f(y-34*s)}L{f(x+44*s)} {f(y-20*s)}Q{f(x+30*s)} {f(y)} {f(x)} {f(y)}Z", "#E8C24A") + ln(f"M{f(x-30*s)} {f(y-14*s)}q{f(-16*s)} 0 {f(-10*s)} {f(12*s)}", 4, "#E8C24A") + S(rd(x - 14 * s, y - 34 * s, 28 * s, 10 * s, 4), "#E8C24A")


def chest_(x, y, s=1, open_=True):
    o = S(rd(x - 40 * s, y - 40 * s, 80 * s, 40 * s, 3), "#8B5A3C") + ln(f"M{f(x-40*s)} {f(y-24*s)}H{f(x+40*s)}", 4, "#E8C24A") + S(rd(x - 6 * s, y - 30 * s, 12 * s, 12 * s, 2), "#E8C24A")
    if open_:
        o = S(f"M{f(x-40*s)} {f(y-40*s)}L{f(x-46*s)} {f(y-80*s)}Q{f(x)} {f(y-96*s)} {f(x+46*s)} {f(y-80*s)}L{f(x+40*s)} {f(y-40*s)}Z", "#A86E3A") + "".join(coin(x + a * s, y - 44 * s - b * s, 9 * s, Y) for a, b in [(-24, 0), (-8, 6), (8, 2), (24, 0), (0, 14), (-16, 12)]) + o
    return o


def tmap_(x, y, w=200, h=130):
    o = S(f"M{f(x-w/2)} {f(y-h/2)}H{f(x+w/2)}V{f(y+h/2)}H{f(x-w/2)}Z", "#F2DFB0")
    o += ln(f"M{f(x-w/2+20)} {f(y+h/2-20)}q30 -40 60 -10t60 -40t40 -20", 3, RED).replace('stroke-linecap="round"', 'stroke-linecap="round" stroke-dasharray="6 6"')
    o += ln(f"M{f(x+w/2-50)} {f(y-h/2+20)}l20 20M{f(x+w/2-30)} {f(y-h/2+20)}l-20 20", 5, RED)
    return o + S(blob(x - 40, y - 20, 22, random.Random(4), .2), "#9EC79F", 2) + S(blob(x + 40, y + 30, 14, random.Random(6), .2), "#9CC8F0", 2)


def sword_(x, y, s=1, rot=0):
    return f'<g transform="rotate({rot} {f(x)} {f(y)})">' + S(f"M{f(x-5*s)} {f(y)}V{f(y-70*s)}L{f(x)} {f(y-80*s)}L{f(x+5*s)} {f(y-70*s)}V{f(y)}Z", "#D7DCE4") + S(rd(x - 16 * s, y - 2 * s, 32 * s, 6 * s, 2), "#E8C24A") + S(rd(x - 3 * s, y + 4 * s, 6 * s, 16 * s, 2), "#8B5A3C") + "</g>"


def shield_(x, y, s=1, col=BLUE):
    return S(f"M{f(x-28*s)} {f(y-36*s)}H{f(x+28*s)}V{f(y)}Q{f(x+28*s)} {f(y+26*s)} {f(x)} {f(y+40*s)}Q{f(x-28*s)} {f(y+26*s)} {f(x-28*s)} {f(y)}Z", col) + ln(f"M{f(x)} {f(y-30*s)}V{f(y+32*s)}M{f(x-22*s)} {f(y-4*s)}H{f(x+22*s)}", 5, Y)


def knight_(x, y, s=1, pose="hold"):
    return fig(x, y, s, pose, "#9AA1B0", "smile") + S(f"M{f(x-17*s)} {f(y-84*s)}Q{f(x-17*s)} {f(y-108*s)} {f(x)} {f(y-108*s)}Q{f(x+17*s)} {f(y-108*s)} {f(x+17*s)} {f(y-84*s)}V{f(y-74*s)}H{f(x+6*s)}V{f(y-86*s)}H{f(x-6*s)}V{f(y-74*s)}H{f(x-17*s)}Z", "#C9CED8") + S(f"M{f(x)} {f(y-108*s)}q{f(4*s)} {f(-14*s)} {f(16*s)} {f(-16*s)}", RED, 2)


def cannon_(x, y, s=1):
    return f'<g transform="rotate(-15 {f(x)} {f(y-24*s)})">' + S(rd(x - 30 * s, y - 36 * s, 80 * s, 24 * s, 10), "#3A4256") + S(ed(x + 50 * s, y - 24 * s, 5 * s, 12 * s), "#5A6178") + "</g>" + S(cd(x - 6 * s, y - 14 * s, 14 * s), "#8B5A3C") + S(cd(x - 6 * s, y - 14 * s, 4 * s), "#3A4256")


def catapult_(x, y, s=1):
    return S(rd(x - 50 * s, y - 20 * s, 100 * s, 12 * s, 2), "#8B5A3C") + wheels_(x, y, (-34, 34), 10, s) + ln(f"M{f(x-10*s)} {f(y-20*s)}L{f(x)} {f(y-56*s)}L{f(x+10*s)} {f(y-20*s)}", 5, "#8B5A3C") + ln(f"M{f(x+30*s)} {f(y-30*s)}L{f(x-30*s)} {f(y-90*s)}", 6, "#A86E3A") + S(ed(x - 36 * s, y - 96 * s, 12 * s, 6 * s), "#A86E3A")


def throne_(x, y, s=1):
    return S(rd(x - 30 * s, y - 130 * s, 60 * s, 100 * s, 10), RED) + S(f"M{f(x-30*s)} {f(y-130*s)}L{f(x-20*s)} {f(y-146*s)}L{f(x-10*s)} {f(y-132*s)}L{f(x)} {f(y-148*s)}L{f(x+10*s)} {f(y-132*s)}L{f(x+20*s)} {f(y-146*s)}L{f(x+30*s)} {f(y-130*s)}Z", "#E8C24A") + S(rd(x - 40 * s, y - 40 * s, 80 * s, 16 * s, 4), "#E8C24A") + ln(f"M{f(x-34*s)} {f(y-24*s)}V{f(y)}M{f(x+34*s)} {f(y-24*s)}V{f(y)}", 6, "#E8C24A")


def tiara_(x, y, s=1):
    return S(f"M{f(x-20*s)} {f(y)}Q{f(x)} {f(y-6*s)} {f(x+20*s)} {f(y)}L{f(x+14*s)} {f(y-8*s)}L{f(x+6*s)} {f(y-6*s)}L{f(x)} {f(y-18*s)}L{f(x-6*s)} {f(y-6*s)}L{f(x-14*s)} {f(y-8*s)}Z", "#D7DCE4") + S(cd(x, y - 10 * s, 3 * s), "#F4A6BD", 1.5)


def jester_hat(x, y, s=1):
    return S(f"M{f(x-18*s)} {f(y)}Q{f(x-30*s)} {f(y-16*s)} {f(x-36*s)} {f(y-6*s)}Q{f(x-20*s)} {f(y-30*s)} {f(x)} {f(y-24*s)}Q{f(x+20*s)} {f(y-30*s)} {f(x+36*s)} {f(y-6*s)}Q{f(x+30*s)} {f(y-16*s)} {f(x+18*s)} {f(y)}Z", RED) + S(f"M{f(x)} {f(y-24*s)}Q{f(x+20*s)} {f(y-30*s)} {f(x+36*s)} {f(y-6*s)}Q{f(x+30*s)} {f(y-16*s)} {f(x+18*s)} {f(y)}H{f(x)}Z", Y) + S(cd(x - 36 * s, y - 6 * s, 4 * s), Y) + S(cd(x + 36 * s, y - 6 * s, 4 * s), RED)


def cauldron_(x, y, s=1):
    return ln(f"M{f(x-40*s)} {f(y)}L{f(x-30*s)} {f(y-20*s)}M{f(x+40*s)} {f(y)}L{f(x+30*s)} {f(y-20*s)}", 5, "#3A2E28") + S(f"M{f(x-50*s)} {f(y-70*s)}H{f(x+50*s)}Q{f(x+56*s)} {f(y-10*s)} {f(x)} {f(y-10*s)}Q{f(x-56*s)} {f(y-10*s)} {f(x-50*s)} {f(y-70*s)}Z", "#3A2E28") + S(ed(x, y - 70 * s, 50 * s, 9 * s), "#7FD98A") + bubbles_([(x - 20 * s, y - 84 * s, 7 * s), (x + 10 * s, y - 94 * s, 9 * s), (x + 26 * s, y - 80 * s, 5 * s)]) + S(f"M{f(x-30*s)} {f(y)}Q{f(x-20*s)} {f(y+10*s)} {f(x-10*s)} {f(y)}Q{f(x)} {f(y+14*s)} {f(x+10*s)} {f(y)}Q{f(x+20*s)} {f(y+10*s)} {f(x+30*s)} {f(y)}Z", O, 1.5)


def witch_hat(x, y, s=1, col="#2E2A3C"):
    return S(ed(x, y, 30 * s, 6 * s), col) + S(f"M{f(x-16*s)} {f(y-2*s)}L{f(x+10*s)} {f(y-56*s)}L{f(x+16*s)} {f(y-2*s)}Z", col) + S(rd(x - 15 * s, y - 10 * s, 30 * s, 6 * s, 1), "#9C6ADE", 1.5)


def broom_(x, y, s=1, rot=0):
    return f'<g transform="rotate({rot} {f(x)} {f(y)})">' + ln(f"M{f(x-70*s)} {f(y)}H{f(x+40*s)}", 5, "#8B5A3C") + S(f"M{f(x+40*s)} {f(y-6*s)}L{f(x+80*s)} {f(y-16*s)}V{f(y+16*s)}L{f(x+40*s)} {f(y+6*s)}Z", "#E8C24A") + "</g>"


def cball_(x, y, s=1):
    return f'<circle cx="{f(x)}" cy="{f(y)}" r="{f(26*s)}" fill="#C9E4FF" stroke="{B}" stroke-width="3"/>' + f'<circle cx="{f(x-8*s)}" cy="{f(y-8*s)}" r="{f(7*s)}" fill="#FFFFFF" opacity=".8"/>' + S(f"M{f(x-24*s)} {f(y+30*s)}L{f(x-16*s)} {f(y+18*s)}H{f(x+16*s)}L{f(x+24*s)} {f(y+30*s)}Z", "#8B5A3C")


def skeleton_(x, y, s=1):
    w = "#FFFFFF"
    o = ln(f"M{f(x)} {f(y-150*s)}V{f(y-30*s)}", 5, w) + S(cd(x, y - 164 * s, 16 * s), w) + dot(x - 6 * s, y - 166 * s, 4 * s) + dot(x + 6 * s, y - 166 * s, 4 * s)
    o += "".join(ln(f"M{f(x-18*s)} {f(y-130*s+i*12*s)}Q{f(x)} {f(y-124*s+i*12*s)} {f(x+18*s)} {f(y-130*s+i*12*s)}", 3, w) for i in range(4))
    o += ln(f"M{f(x-20*s)} {f(y-140*s)}L{f(x-30*s)} {f(y-90*s)}L{f(x-28*s)} {f(y-60*s)}M{f(x+20*s)} {f(y-140*s)}L{f(x+30*s)} {f(y-90*s)}L{f(x+28*s)} {f(y-60*s)}", 4, w)
    o += S(ed(x, y - 32 * s, 18 * s, 8 * s), w, 2) + ln(f"M{f(x-10*s)} {f(y-28*s)}L{f(x-12*s)} {f(y)}M{f(x+10*s)} {f(y-28*s)}L{f(x+12*s)} {f(y)}", 4, w)
    return o


def mummy_(x, y, s=1):
    o = fig(x, y, s, "hold", "#F4EBDD", "flat", "#F4EBDD", skin="#F4EBDD")
    return o + "".join(ln(f"M{f(x-16*s)} {f(y-a*s)}l{f(32*s)} {f(-4*s)}", 1.5, "#C9B48A") for a in (8, 20, 32, 44, 56, 76, 88, 98))


def gravestone_(x, y, s=1):
    return S(f"M{f(x-30*s)} {f(y)}V{f(y-60*s)}Q{f(x-30*s)} {f(y-90*s)} {f(x)} {f(y-90*s)}Q{f(x+30*s)} {f(y-90*s)} {f(x+30*s)} {f(y-60*s)}V{f(y)}Z", "#9AA1B0") + ln(f"M{f(x)} {f(y-74*s)}V{f(y-40*s)}M{f(x-12*s)} {f(y-62*s)}H{f(x+12*s)}", 4, "#6B7282")


def sundial_(x, y, s=1):
    return S(rd(x - 12 * s, y - 50 * s, 24 * s, 50 * s, 2), "#C9CED8") + S(ed(x, y - 52 * s, 50 * s, 12 * s), "#D7DCE4") + S(f"M{f(x)} {f(y-52*s)}L{f(x)} {f(y-82*s)}L{f(x+24*s)} {f(y-52*s)}Z", "#9AA1B0") + f'<path d="M{f(x)} {f(y-52*s)}L{f(x-40*s)} {f(y-46*s)}L{f(x-36*s)} {f(y-56*s)}Z" fill="#5A6178" opacity=".6"/>' + "".join(ln(f"M{f(x+42*s*math.cos(math.radians(a)))} {f(y-52*s+10*s*math.sin(math.radians(a)))}l0 {f(-3*s)}", 2) for a in range(0, 360, 30))


def gazebo_(x, y, s=1):
    return S(f"M{f(x-80*s)} {f(y-100*s)}L{f(x)} {f(y-140*s)}L{f(x+80*s)} {f(y-100*s)}Z", RED) + "".join(ln(f"M{f(x+d*s)} {f(y-100*s)}V{f(y)}", 6, "#FFFFFF") for d in (-70, -24, 24, 70)) + S(rd(x - 80 * s, y - 10 * s, 160 * s, 10 * s, 2), "#C68B59") + ln(f"M{f(x-70*s)} {f(y-40*s)}H{f(x+70*s)}", 3, "#FFFFFF")


def tepee_(x, y, s=1):
    return S(f"M{f(x-50*s)} {f(y)}L{f(x)} {f(y-100*s)}L{f(x+50*s)} {f(y)}Z", "#E8C07D") + ln(f"M{f(x-10*s)} {f(y-100*s)}L{f(x+6*s)} {f(y-120*s)}M{f(x+10*s)} {f(y-100*s)}L{f(x-6*s)} {f(y-120*s)}", 3, "#8B5A3C") + S(f"M{f(x-14*s)} {f(y)}L{f(x)} {f(y-40*s)}L{f(x+14*s)} {f(y)}Z", "#8B5A3C") + "".join(ln(f"M{f(x-50*s+k*4*s)} {f(y-k*8*s)}H{f(x+50*s-k*4*s)}", 3, c) for k, c in [(3, RED), (6, "#3D6AE0")])


def shed_(x, y, s=1, open_=True):
    o = S(rd(x - 50 * s, y - 70 * s, 100 * s, 70 * s, 2), "#6B8E5A") + S(f"M{f(x-58*s)} {f(y-66*s)}L{f(x)} {f(y-96*s)}L{f(x+58*s)} {f(y-66*s)}Z", "#8B5A3C")
    if open_:
        o += S(rd(x - 30 * s, y - 56 * s, 60 * s, 56 * s, 1), "#3A2E28") + ln(f"M{f(x-20*s)} {f(y)}L{f(x-14*s)} {f(y-48*s)}", 4, "#C68B59") + S(f"M{f(x-20*s)} {f(y-50*s)}h{f(14*s)}v{f(6*s)}h{f(-14*s)}Z", "#9AA1B0") + ln(f"M{f(x+14*s)} {f(y)}L{f(x+10*s)} {f(y-40*s)}", 4, "#C68B59") + S(f"M{f(x+6*s)} {f(y-40*s)}l{f(8*s)} {f(-10*s)}l{f(8*s)} {f(10*s)}Z", "#9AA1B0")
    return o


def silo_(x, y, s=1):
    return S(rd(x - 24 * s, y - 130 * s, 48 * s, 130 * s, 2), "#C9CED8") + S(f"M{f(x-24*s)} {f(y-130*s)}Q{f(x)} {f(y-160*s)} {f(x+24*s)} {f(y-130*s)}Z", "#9AA1B0") + "".join(ln(f"M{f(x-24*s)} {f(y-k*s)}H{f(x+24*s)}", 2, "#9AA1B0") for k in (30, 60, 90))


def well_(x, y, s=1):
    return S(rd(x - 40 * s, y - 40 * s, 80 * s, 40 * s, 4), "#9AA1B0") + "".join(ln(f"M{f(x-40*s)} {f(y-k*s)}H{f(x+40*s)}", 2, "#6B7282") for k in (14, 28)) + ln(f"M{f(x-34*s)} {f(y-40*s)}V{f(y-100*s)}M{f(x+34*s)} {f(y-40*s)}V{f(y-100*s)}", 5, "#8B5A3C") + S(f"M{f(x-50*s)} {f(y-96*s)}L{f(x)} {f(y-126*s)}L{f(x+50*s)} {f(y-96*s)}Z", RED) + ln(f"M{f(x)} {f(y-96*s)}V{f(y-60*s)}", 1.5)


def dam_(x, y):
    return S(f"M{x-174} {y-110}H{x+20}V{y-20}H{x-174}Z", "#5EA4C9") + S(f"M{x+10} {y-120}L{x+40} {y-120}L{x+60} {y}H{x+10}Z", "#C9CED8") + S(f"M{x+60} {y-20}H{x+174}V{y}H{x+60}Z", "#5EA4C9") + "".join(ln(f"M{x+44+k} {y-60+k*3}q8 20 0 40", 3, "#FFFFFF") for k in (0, 6))


def gavel_(x, y, s=1, rot=-30):
    return f'<g transform="rotate({rot} {f(x)} {f(y)})">' + ln(f"M{f(x)} {f(y)}V{f(y+40*s)}", 5, "#8B5A3C") + S(rd(x - 16 * s, y - 10 * s, 32 * s, 14 * s, 3), "#8B5A3C") + "</g>"


def pills_(x, y, s=1):
    return S(rd(x - 12 * s, y - 30 * s, 24 * s, 30 * s, 3), "#F4F4F4") + S(rd(x - 13 * s, y - 38 * s, 26 * s, 10 * s, 2), O)


def coaster_d(x, y, s=1):
    return S(ed(x, y, 30 * s, 8 * s), "#D9A066")


def visor_(x, y, s=1, col="#FFFFFF"):
    return ln(f"M{f(x-18*s)} {f(y)}Q{f(x)} {f(y-10*s)} {f(x+18*s)} {f(y)}", 5, col) + S(f"M{f(x+4*s)} {f(y-2*s)}Q{f(x+30*s)} {f(y-6*s)} {f(x+34*s)} {f(y+4*s)}Q{f(x+20*s)} {f(y+6*s)} {f(x+4*s)} {f(y+4*s)}Z", col)


def brooch_(x, y, s=1):
    return "".join(S(cd(x + 7 * s * math.cos(math.radians(a)), y + 7 * s * math.sin(math.radians(a)), 6 * s), "#F4A6BD", 1.5) for a in range(0, 360, 72)) + S(cd(x, y, 5 * s), Y, 1.5)


def toffee_(x, y, s=1, col="#C27A3A"):
    return S(rd(x - 12 * s, y - 8 * s, 24 * s, 16 * s, 4), col) + S(f"M{f(x-12*s)} {f(y)}L{f(x-24*s)} {f(y-8*s)}V{f(y+8*s)}Z", "#F4E3B0", 1.5) + S(f"M{f(x+12*s)} {f(y)}L{f(x+24*s)} {f(y-8*s)}V{f(y+8*s)}Z", "#F4E3B0", 1.5)


def pfruit_(x, y, s=1, cut=False):
    if cut:
        return S(cd(x, y, 22 * s), "#7A3E6A") + S(cd(x, y, 17 * s), "#F7C948", 2) + "".join(dot(x + a * s, y + b * s, 2 * s) for a, b in [(-6, -4), (5, -6), (0, 4), (-8, 6), (8, 4), (2, -10)])
    return S(cd(x, y, 22 * s), "#7A3E6A")


def signpost_(x, y, s=1):
    return ln(f"M{f(x)} {f(y)}V{f(y-110*s)}", 6, "#8B5A3C") + S(f"M{f(x-10*s)} {f(y-104*s)}H{f(x+50*s)}L{f(x+62*s)} {f(y-94*s)}L{f(x+50*s)} {f(y-84*s)}H{f(x-10*s)}Z", "#E8C07D") + S(f"M{f(x+10*s)} {f(y-74*s)}H{f(x-50*s)}L{f(x-62*s)} {f(y-64*s)}L{f(x-50*s)} {f(y-54*s)}H{f(x+10*s)}Z", "#E8C07D")


def buoy2_(x, y, s=1):
    return S(f"M{f(x-20*s)} {f(y)}L{f(x-10*s)} {f(y-50*s)}H{f(x+10*s)}L{f(x+20*s)} {f(y)}Z", RED) + ln(f"M{f(x-16*s)} {f(y-20*s)}H{f(x+16*s)}", 5, "#FFFFFF") + ln(f"M{f(x)} {f(y-50*s)}V{f(y-66*s)}", 3, "#3A4256") + S(cd(x, y - 70 * s, 5 * s), Y)


def bnet_(x, y, s=1, rot=0):
    return f'<g transform="rotate({rot} {f(x)} {f(y)})">' + ln(f"M{f(x)} {f(y)}V{f(y+70*s)}", 4, "#8B5A3C") + f'<ellipse cx="{f(x)}" cy="{f(y-20*s)}" rx="{f(20*s)}" ry="{f(22*s)}" fill="#FFFFFF" fill-opacity=".6" stroke="{B}" stroke-width="3"/>' + "".join(ln(f"M{f(x-18*s)} {f(y-20*s+k*s)}H{f(x+18*s)}", 1, "#9AA1B0") for k in (-12, -4, 4, 12)) + "</g>"


def hook_(x, y, s=1):
    return S(rd(x - 6 * s, y - 6 * s, 12 * s, 12 * s, 2), "#9AA1B0") + ln(f"M{f(x)} {f(y)}V{f(y+16*s)}q0 10 10 10t6 -10", 4, "#9AA1B0")


def wpaper_(x, y, s=1):
    return S(rd(x - 50 * s, y - 40 * s, 100 * s, 40 * s, 2), "#F4A6BD") + "".join(dot(x + a * s, y - b * s, 3 * s, "#FFFFFF") for a in (-36, -12, 12, 36) for b in (12, 28)) + ln(f"M{f(x)} {f(y-40*s)}V{f(y)}M{f(x-50*s)} {f(y-20*s)}H{f(x+50*s)}", 4, Y) + S(f"M{f(x)} {f(y-40*s)}l-12 -10v20Z", Y, 1.5) + S(f"M{f(x)} {f(y-40*s)}l12 -10v20Z", Y, 1.5)


def rbin_(x, y, s=1):
    o = S(f"M{f(x-30*s)} {f(y-70*s)}H{f(x+30*s)}L{f(x+24*s)} {f(y)}H{f(x-24*s)}Z", "#3D6AE0") + S(rd(x - 34 * s, y - 78 * s, 68 * s, 10 * s, 3), "#2F55B5")
    return o + "".join(ln(f"M{f(x+12*math.cos(math.radians(a))*s)} {f(y-36*s+12*math.sin(math.radians(a))*s)}A{f(12*s)} {f(12*s)} 0 0 1 {f(x+12*math.cos(math.radians(a+90))*s)} {f(y-36*s+12*math.sin(math.radians(a+90))*s)}", 3, "#FFFFFF") for a in (0, 120, 240))


def screw_(x, y, s=1):
    return S(rd(x - 6 * s, y, 12 * s, 40 * s, 2), "#C9CED8") + "".join(ln(f"M{f(x-6*s)} {f(y+k*s)}l{f(12*s)} {f(4*s)}", 1.5, "#6B7282") for k in (6, 14, 22, 30)) + S(ed(x, y, 12 * s, 5 * s), "#C9CED8") + ln(f"M{f(x-6*s)} {f(y)}h{f(12*s)}", 2)


def rope_knot(x, y, s=1):
    return ln(f"M{f(x-150*s)} {f(y)}H{f(x-20*s)}M{f(x+20*s)} {f(y)}H{f(x+150*s)}", 8, "#C9A06B") + f'<circle cx="{f(x)}" cy="{f(y)}" r="{f(18*s)}" fill="#C9A06B" stroke="{B}" stroke-width="3"/>' + ln(f"M{f(x-12*s)} {f(y-10*s)}Q{f(x)} {f(y+6*s)} {f(x+12*s)} {f(y-10*s)}M{f(x-12*s)} {f(y+10*s)}Q{f(x)} {f(y-6*s)} {f(x+12*s)} {f(y+10*s)}", 2, "#8B6A3A")


def bowl_soup(x, y, s=1):
    return bowl(x, y, s, "#FFFFFF", S(ed(x, y - 30 * s, 28 * s, 5 * s), "#F2E3B0"))


def ice_slush(w=348):
    return S(f"M-174 70V40Q-120 34 -60 42Q0 30 60 40Q120 34 174 40V70Z", "#DDEFFF") + "".join(S(blob(x, y, 6, random.Random(x + 2), .4), "#C9CED8", 1.5) for x, y in [(-120, 50), (-60, 56), (10, 52), (80, 58), (140, 50)])


# ---- 乗り物 ----
@sc("tractor")
def _(): return S(rd(-174, 40, 348, 30, 0), "#8B5A3C") + "".join(ln(f"M-174 {y}H174", 2, "#6B4528") for y in (48, 60)) + tractor_(0, 56, 1.3) + S(cd(10, -30, 8), "#FFE3C8") + dot(7, -31, 1.4) + dot(13, -31, 1.4) + S(rd(1, -42, 18, 6, 2), Y)
@sc("bulldozer")
def _(): return S(rd(-174, 50, 348, 20, 0), "#C9A06B") + bulldozer_(-20, GROUND, 1.2) + S(f"M70 70Q100 20 140 70Z", "#B5794A")
@sc("dump truck")
def _(): return S(rd(-174, 56, 348, 14, 0), "#C9A06B") + dumptruck_(20, GROUND, 1.2, -30) + S("M-170 70Q-140 0 -90 70Z", "#E8C07D") + "".join(dot(x, y, 2.5, "#C9A06B") for x, y in [(-110, 10), (-100, 30), (-120, 40)])
@sc("fire truck")
def _(): return S(rd(-174, 56, 348, 14, 0), "#C9CED8") + firetruck_(10, GROUND, 1.2)
@sc("ambulance")
def _(): return S(rd(-174, 56, 348, 14, 0), "#C9CED8") + building(-120, 56, 90, 150, "#F4EBDD") + S("M-128 -70h16v12h12v16h-12v12h-16v-12h-12v-16h12Z", RED, 2) + ambulance_(50, GROUND, 1.1)
@sc("police car")
def _(): return S(rd(-174, 56, 348, 14, 0), "#C9CED8") + building(-110, 56, 110, 160, "#E8C07D") + policecar_(50, GROUND, 1.3)
@sc("tow truck")
def _(): return S(rd(-174, 56, 348, 14, 0), "#C9CED8") + towtruck_(50, GROUND, 1.2) + f'<g transform="rotate(-18 -130 66)">' + car_(-90, 66, .8, "#3D6AE0") + "</g>" + ln("M-22 22L-56 26", 3, "#3A4256")
@sc("garbage truck")
def _(): return S(rd(-174, 56, 348, 14, 0), "#C9CED8") + garbagetruck_(30, GROUND, 1.2) + S(rd(-160, 20, 30, 40, 3), "#5A6178") + S(rd(-164, 14, 38, 8, 2), "#3A4256")
@sc("motorcycle")
def _(): return S(rd(-174, 56, 348, 14, 0), "#C9CED8") + motorcycle_(0, GROUND, 1.4) + fig(-10, 6, .8, "hold", "#2E3650", "smile") + helmet_(-10, -58, .7, RED) + lines_fast(-130, 20, 3)
@sc("helicopter")
def _(): return "".join(building(x, 70, w, h, c) for x, w, h, c in [(-130, 70, 110, "#C9CED8"), (-50, 60, 70, "#E8C07D"), (40, 70, 130, "#9CC8F0"), (130, 60, 90, "#F4A6BD")]) + heli_(20, -80, 1)
@sc("ferry")
def _(): return sea(-174, 174, 30) + ferry_(0, 30, 1.1)
@sc("tugboat")
def _(): return sea(-174, 174, 30) + ship(60, 30, 1.1) + ln("M-60 14L-16 10", 3, "#9AA1B0") + tugboat_(-100, 34, .9)
@sc("yacht")
def _(): return sea(-174, 174, 40) + yacht_(0, 40, 1.1) + sun_(120, -100, 18)
@sc("tram")
def _(): return ln("M-174 -100H174", 2, "#3A4256") + S(rd(-174, 56, 348, 14, 0), "#C9CED8") + ln("M-174 66H174", 3, "#9AA1B0") + tram_(0, 66, 1.2)
@sc("cable car")
def _(): return S("M-174 70L-60 -40L40 40L140 -100L174 -60V70Z", "#9EC79F") + ln("M-174 -20L174 -120", 2, "#3A4256") + cablecar_(0, 10, 1.1)
@sc("sleigh")
def _(): return S(rd(-174, 40, 348, 30, 0), "#FFFFFF") + horse(80, GROUND, 1, "#8B5A3C") + ln("M60 30L30 30", 3, "#8B5A3C") + sleigh_(-30, 60, 1) + fig(-30, 30, .7, "wave", pick(BLUE, RED), "smile", kid=True) + "".join(snowflake(x, y, 6) for x, y in [(-140, -100), (-60, -80), (40, -110), (140, -90)])
@sc("carriage")
def _(): return S(rd(-174, 50, 348, 20, 0), "#C9CED8") + horse(110, GROUND, .9, "#FFFFFF") + ln("M90 30L50 30", 3, "#E8C24A") + carriage_(-20, GROUND, 1)
@sc("snowmobile")
def _(): return S(rd(-174, 40, 348, 30, 0), "#FFFFFF") + snowmobile_(0, 60, 1.4) + fig(-10, 20, .8, "hold", RED, "smile") + helmet_(-10, -46, .7, "#3D6AE0") + "".join(S(blob(x, 50, 8, random.Random(x), .3), "#FFFFFF", 1.5) for x in (-120, -100, -90))
# ---- ファンタジー ----
@sc("unicorn")
def _(): return S(f"M-174 70V40Q0 30 174 40V70Z", "#9EC79F") + unicorn_(-10, GROUND, 1.4) + "".join(sparkle(x, y, r) for x, y, r in [(90, -100, 10), (120, -70, 7), (-110, -90, 8)])
@sc("dragon")
def _(): return S(rd(-174, 50, 348, 20, 0), "#9AA1B0") + dragon_(-40, GROUND, 1)
@sc("fairy")
def _(): return S(rd(-174, 40, 348, 30, 0), "#9EC79F") + ln("M0 50V-20", 4, G) + "".join(S(ed(a, -28, 14, 7), "#F4A6BD") for a in (-12, 12)) + S(cd(0, -32, 7), Y) + wings_(0, -76, 1.2) + fig(0, -42, .45, "up", "#B9E6C8", "smile", O, kid=True) + "".join(sparkle(x, y, r) for x, y, r in [(-50, -90, 7), (50, -100, 8), (60, -60, 5)])
@sc("elf")
def _(): return fig(0, GROUND, 1.3, "wave", "#4CAF7A", "smile", "#8B5A3C", kid=True) + S("M-26 -46l-14 -10l8 16Z", "#FFE3C8") + S("M26 -46l14 -10l-8 16Z", "#FFE3C8") + S("M-26 -64L10 -110L26 -64Z", RED) + S(cd(10, -112, 5), "#FFFFFF")
@sc("genie")
def _(): return S(rd(-174, 50, 348, 20, 0), "#C68B59") + oil_lamp(-70, 50, 1.4) + ln("M-16 0Q20 -20 10 -60", 18, "#8FC4F0") + fig(20, -40, .9, "up", "#8FC4F0", "smile") + "".join(sparkle(x, y, r) for x, y, r in [(80, -110, 8), (100, -60, 6)])
@sc("treasure chest")
def _(): return S("M-174 70V40H174V70Z", "#F4DCA8") + chest_(0, GROUND - 6, 1.4) + "".join(sparkle(x, y, r) for x, y, r in [(-60, -80, 8), (60, -90, 9), (0, -110, 6)])
@sc("treasure map")
def _(): return S(rd(-174, -131, 348, 201, 0), "#C68B59") + tmap_(0, -20, 240, 160)
@sc("sword")
def _(): return castle_(110, GROUND, .9) + knight_(-30, GROUND, 1.2) + sword_(6, -6, 1, 10)
@sc("shield")
def _(): return knight_(0, GROUND, 1.2, "hold") + shield_(36, -20, 1)
@sc("cannon")
def _(): return sea(-174, 174, 50) + S("M-174 40H174L150 70H-150Z", "#8B5A3C") + ln("M100 40V-120", 5, "#5E3B22") + S("M104 -118L150 -104L104 -90Z", "#2E2A3C") + cannon_(-20, 40, 1.4) + S(cd(-110, 30, 8), "#3A4256") + S(cd(-96, 30, 8), "#3A4256")
@sc("catapult")
def _(): return S(rd(-174, 50, 348, 20, 0), "#9EC79F") + catapult_(-60, GROUND, 1.2) + S(cd(60, -90, 14), "#9AA1B0") + castle_(130, GROUND, .7)
@sc("drawbridge")
def _(): return S(rd(-174, 40, 348, 30, 0), "#5EA4C9") + castle_(40, 40, 1.4) + f'<g transform="rotate(-30 40 40)">' + S(rd(40, 34, 70, 10, 1), "#8B5A3C") + "</g>" + ln("M30 -10L96 6", 2, "#5A6178")
@sc("moat")
def _(): return S(rd(-174, 40, 348, 30, 0), "#9EC79F") + S(ed(0, 50, 160, 18), "#5EA4C9") + castle_(0, 40, 1.2) + duck_(120, 52, .6)
@sc("throne")
def _(): return S(rd(-174, -131, 348, 201, 0), "#F4EBDD") + S(rd(-40, 40, 80, 30, 0), RED) + throne_(0, GROUND, 1) + fig(0, 34, 1, "sit", "#9C3AD8", "smile", "#8B5A3C") + crown_(0, -54, .7)
@sc("tiara")
def _(): return bigface(0, -10, 1.6, "smile", Y) + tiara_(0, -40, 1.6)
@sc("jester")
def _(): return throne_(-110, GROUND, .8) + fig(-110, 40, .8, "sit", "#9C3AD8", "open", "#8B5A3C") + crown_(-110, -40, .6) + fig(50, GROUND, 1.2, "up", RED, "smile") + jester_hat(50, -44, 1)
@sc("cauldron")
def _(): return S(rd(-174, -131, 348, 201, 0), NIGHT) + crescent(110, -100, 1) + cauldron_(-20, GROUND, 1.1) + fig(80, GROUND, 1.1, "hold", "#2E2A3C", "smile", "#9AA1B0", flip=True) + witch_hat(80, -42, .9) + ln("M50 -10L10 -50", 4, "#8B5A3C")
@sc("broomstick")
def _(): return S(rd(-174, -131, 348, 201, 0), NIGHT) + crescent(-110, -90, 1.1) + "".join(star(x, y, 4, Y, 1.5) for x, y in [(80, -110), (130, -70), (-40, -110)]) + broom_(0, 0, 1, -10) + fig(0, -4, .9, "hold", "#2E2A3C", "smile", "#9AA1B0") + witch_hat(0, -82, .8)
@sc("crystal ball")
def _(): return S(rd(-174, 40, 348, 30, 0), "#6B3A8C") + cball_(30, -10, 1.5) + fig(-70, GROUND, 1.1, "hold", "#9C6ADE", "open", "#3A2E28") + S("M-90 -46Q-70 -70 -50 -46Z", "#E8C24A") + "".join(sparkle(x, y, 6) for x, y in [(70, -60), (-10, -50)])
@sc("cape")
def _(): return S(f"M-16 -20L-90 50L-60 30L-40 60L-10 30Z", RED) + fig(0, GROUND, 1.3, "up", "#3D6AE0", "smile") + lines_fast(-150, 0, 3)
@sc("skeleton")
def _(): return S(rd(-174, -131, 348, 201, 0), "#DDEFFF") + S(rd(-60, 40, 120, 30, 0), "#9AA1B0") + skeleton_(0, 40, .9) + fig(110, GROUND, 1, "point", pick(G, O), "open", kid=True, flip=True)
@sc("mummy")
def _(): return S(rd(-174, 50, 348, 20, 0), "#E8C07D") + mummy_(0, GROUND, 1.3) + S("M100 70L140 -20L170 70Z", "#E8C07D") + S("M-170 70L-130 0L-100 70Z", "#E8C07D")
@sc("witch")
def _(): return S(rd(-174, -131, 348, 201, 0), NIGHT) + crescent(110, -100, 1) + fig(0, GROUND, 1.3, "hold", "#2E2A3C", "smile", "#9AA1B0") + witch_hat(0, -45, 1.1) + kitten_(90, GROUND, .8, "#3A2E28")
@sc("gravestone")
def _(): return S(rd(-174, 40, 348, 30, 0), "#9EC79F") + gravestone_(0, 50, 1.2) + "".join(tulip_(x, 50, .7, c) for x, c in [(-50, RED), (-36, Y), (44, P)])
# ---- 建物・場所 ----
@sc("sundial")
def _(): return S(rd(-174, 40, 348, 30, 0), "#9EC79F") + sundial_(0, 60, 1.4) + sun_(-120, -100, 20)
@sc("weathervane")
def _(): return S(rd(-174, 40, 348, 30, 0), "#9EC79F") + S(rd(-70, 0, 140, 60, 2), "#F4EBDD") + S("M-90 0L0 -56L90 0Z", RED) + S(rd(-14, 24, 28, 36, 2), "#8B5A3C") + ln("M0 -56V-90M-16 -74H16", 3, "#3A4256") + rooster_(0, -88, .5) + cloud(-110, -100, .8, "#FFFFFF")
@sc("gazebo")
def _(): return S(rd(-174, 40, 348, 30, 0), "#9EC79F") + gazebo_(0, 60, 1.1) + fig(-30, 50, .7, "sit", pick(P, Y), "smile") + fig(30, 50, .7, "sit", pick(BLUE, G), "smile", flip=True)
@sc("tepee")
def _(): return S(rd(-174, 40, 348, 30, 0), "#C9A06B") + tepee_(0, 56, 1.3) + tree(-130, -20, 1.2)
@sc("shed")
def _(): return S(rd(-174, 40, 348, 30, 0), "#9EC79F") + shed_(0, 60, 1.3) + mower_(110, GROUND, .8)
@sc("silo")
def _(): return S(rd(-174, 40, 348, 30, 0), "#9EC79F") + barn_(-50, 60, 1.2) + silo_(70, 60, 1)
@sc("well")
def _(): return S(rd(-174, 40, 348, 30, 0), "#9EC79F") + well_(-20, 60, 1.2) + bucket_(-20, -30, .5) + fig(80, GROUND, 1.1, "hold", pick(P, Y), "smile", pick(O, B), flip=True) + ln("M50 -20L-6 -56", 2)
@sc("dam")
def _(): return dam_(0, 70)
@sc("judge")
def _(): return S(rd(-174, -131, 348, 201, 0), "#E8D7B5") + fig(0, 20, 1.2, "hold", "#2E2A3C", "smile", "#D7DCE4") + S(rd(-100, 0, 200, 70, 3), "#8B5A3C") + gavel_(50, -30, 1, -40) + S(rd(36, -6, 30, 8, 2), "#5E3B22")
@sc("pharmacist")
def _(): return S(rd(-174, -131, 348, 201, 0), "#EAF6FF") + "".join(S(rd(x, -100, 24, 30, 3), c) for x, c in [(-150, "#FFFFFF"), (-120, O), (-90, "#9CC8F0"), (100, "#F4A6BD"), (130, "#FFFFFF")]) + fig(-40, GROUND, 1.2, "give", "#FFFFFF", "smile") + pills_(4, -6, 1) + fig(80, GROUND, 1, "stand", pick(Y, P), "smile", flip=True)
# ---- もの ----
@sc("coaster")
def _(): return S(rd(-174, -131, 348, 201, 0), "#C68B59") + coaster_d(0, 40, 2.2) + glass_(0, 40, 1.4, "#F2A541")
@sc("tights")
def _(): return fig(0, GROUND, 1.4, "stand", "#3D6AE0", "smile", pick(O, B), kid=True) + S("M-14 -8H14L20 20H-20Z", "#3D6AE0") + ln("M-9 23L-11 66M9 23L11 66", 13, RED)
@sc("visor")
def _(): return S(rd(-174, 40, 348, 30, 0), "#7BC67E") + fig(-20, GROUND, 1.3, "hold", "#FFFFFF", "smile", pick(O, B)) + visor_(-20, -46, 1.1, "#F4A6BD") + ln("M19 -1L60 60", 4, "#9AA1B0") + S(cd(100, 60, 5), "#FFFFFF")
@sc("brooch")
def _(): return fig(0, GROUND, 1.4, "stand", "#9C3A4A", "smile", pick(O, B)) + brooch_(-8, -6, 1.2)
@sc("toffee")
def _(): return plate(0, 56, 1.6) + "".join(toffee_(x, y, 1.2, c) for x, y, c in [(-36, 36, "#C27A3A"), (14, 40, "#C27A3A"), (-6, 22, "#8B4A2B")]) + fig(110, GROUND, 1, "hold", pick(P, Y), "smile", kid=True, flip=True)
@sc("passion fruit")
def _(): return S(rd(-174, 40, 348, 30, 0), "#C68B59") + pfruit_(-40, 26, 1.3) + pfruit_(30, 30, 1.2, True) + pfruit_(70, 32, 1.1, True) + knife(-110, 20, .8, 60)
@sc("gravel")
def _(): return S(rd(-174, 20, 348, 50, 0), "#9EC79F") + S("M-60 70L-20 20H20L60 70Z", "#C9CED8") + "".join(S(cd(x, y, r), c, 1) for x, y, r, c in [(-30, 60, 4, "#9AA1B0"), (-10, 50, 3, "#6B7282"), (10, 62, 4, "#9AA1B0"), (24, 40, 3, "#6B7282"), (-14, 32, 3, "#9AA1B0"), (6, 28, 2, "#6B7282"), (34, 58, 3, "#6B7282")])
@sc("roundabout")
def _(): return S(rd(-174, -131, 348, 201, 0), "#9EC79F") + S(cd(0, -30, 90), "#5A6178") + S(cd(0, -30, 40), "#7BC67E") + S(rd(-174, -50, 84, 40, 0), "#5A6178", 0) + S(rd(90, -50, 84, 40, 0), "#5A6178", 0) + car_(0, -108, .5, RED) + f'<g transform="rotate(90 70 -30)">' + car_(70, -20, .5, "#3D6AE0") + "</g>" + arrow(-50, 30, -70, 0, "#FFFFFF", 3)
@sc("signpost")
def _(): return S(rd(-174, 40, 348, 30, 0), "#9EC79F") + signpost_(0, 60, 1.2) + ln("M-174 66Q-60 50 0 60T174 56", 10, "#E8C07D")
@sc("buoy")
def _(): return S(rd(-174, -10, 348, 80, 0), "#3E7DD1") + buoy2_(0, 20, 1.3) + "".join(ln(f"M{x} 20q10 -8 20 0", 2, "#FFFFFF") for x in (-60, 40))
@sc("net")
def _(): return S(rd(-174, 40, 348, 30, 0), "#9EC79F") + fig(-40, GROUND, 1.2, "up", pick(Y, O), "open", kid=True) + bnet_(-20, -60, 1.1, 30) + butterfly_(-36, -70, .6, P)
@sc("hook")
def _(): return S(rd(-174, -131, 348, 201, 0), "#F4EBDD") + "".join(hook_(x, -60, 1.4) for x in (-60, 0, 60)) + S("M-12 -34H12L22 40H-22Z", RED)
@sc("whiteboard")
def _(): return S(rd(-100, -120, 220, 140, 4), "#FFFFFF") + ln("M-80 -40l30 -40l30 40Z", 3, "#3D6AE0") + ln("M10 -60a20 20 0 1 0 0.1 0", 3, RED) + fig(-130, GROUND, 1, "point", pick(P, G), "smile", pick(O, B))
@sc("wrapping paper")
def _(): return S(rd(-174, 40, 348, 30, 0), "#C68B59") + wpaper_(0, 50, 1.4) + fig(-120, GROUND, 1, "give", pick(BLUE, G), "smile")
@sc("recycling bin")
def _(): return rbin_(30, GROUND, 1.3) + fig(-80, GROUND, 1.1, "give", pick(Y, O), "smile", kid=True) + bottle_small(-40, -20, 1.4, "#7BC67E")
@sc("screw")
def _(): return S(rd(-174, 20, 348, 50, 0), "#D9A066") + screw_(0, -6, 1.6) + screwdriver_(0, -40, 1.2, 0)
@sc("knot")
def _(): return rope_knot(0, -10, 1.4)
# ---- 動作 ----
@sc("fidget")
def _(): return stool_(0, GROUND, 1.2) + fig(-6, GROUND - 14, 1.1, "sit", pick(G, BLUE), "flat", kid=True) + "".join(ln(f"M{x} {y}q-4 4 0 8", 2.5, O) for x, y in [(-40, -60), (40, -60), (-44, 0)])
@sc("flinch")
def _(): return f'<g transform="rotate(-10 0 70)">' + fig(0, GROUND, 1.2, "up", pick(P, Y), "open", pick(O, B)) + "</g>" + bang_(100, -60, 34, Y) + "".join(ln(f"M{x} {y}l{dx} {dy}", 3, O) for x, y, dx, dy in [(50, -90, -10, -6), (50, -60, -14, 0), (50, -30, -10, 6)])
@sc("smirk")
def _(): return bigface(0, -10, 1.6, "flat", pick(O, B)) + ln("M-6 22Q8 24 18 14", 3)
@sc("gape")
def _(): return S(rd(-174, 40, 348, 30, 0), "#E8C07D") + S(rd(-40, 0, 214, 70, 0), "#5EA4C9") + whale_(70, 40, 1.4) + fig(-110, GROUND, 1, "stand", pick(Y, P), "open", kid=True) + fig(-150, GROUND, .9, "stand", pick(G, RED), "open", kid=True)
@sc("chant")
def _(): return "".join(fig(x, GROUND, .9, "up", c, "open") for x, c in [(-120, RED), (-60, RED), (0, RED), (60, RED), (120, RED)]) + "".join(ln(f"M{x} -80l-6 -10M{x + 10} -80l6 -10", 2.5, O) for x in (-125, -65, -5, 55, 115))
@sc("boo")
def _(): return S(rd(-174, 40, 348, 30, 0), "#7BC67E") + fig(60, GROUND, 1.1, "stand", "#2E2A3C", "sad") + S(rd(66, -10, 10, 14, 1), Y) + "".join(fig(x, GROUND, .8, "up", c, "open") for x, c in [(-140, BLUE), (-100, G), (-60, O)])
@sc("forage")
def _(): return S(rd(-174, 40, 348, 30, 0), "#9EC79F") + bush_(60, GROUND, 1.4) + "".join(S(cd(x, y, 5), "#C0283C") for x, y in [(40, 20), (60, 6), (80, 24), (54, 36)]) + bear_(-40, GROUND, 1.2)
@sc("molt")
def _(): return S(rd(-174, 40, 348, 30, 0), "#C9A06B") + snake_(-20, 40, 1.2) + ln("M-150 56q20 -14 40 0t40 0", 10, "#F4EBDD")
@sc("tuck in")
def _(): return S(rd(-174, -131, 348, 201, 0), NIGHT) + crescent(-120, -90, .9) + bed_(-20, GROUND, 1.2) + fig(110, GROUND, 1.1, "give", pick(P, LAV), "smile", pick(O, B), flip=True) + S(cd(-70, 6, 14), "#FFE3C8")
@sc("towel off")
def _(): return S(rd(-174, 30, 348, 40, 0), "#5EB4E8") + S(rd(-174, 56, 348, 14, 0), "#F4DCA8") + fig(0, GROUND, 1.3, "up", "#3D6AE0", "smile") + ln("M-26 -34Q0 -70 26 -34", 14, "#F4A6BD") + "".join(drop(x, y, 4, "#9CC8F0") for x, y in [(-40, 0), (40, 10)])
# ---- ようす ----
@sc("ashamed")
def _(): return S(rd(-174, -131, 348, 201, 0), "#F4EBDD") + fig(-40, GROUND, 1.2, "stand", pick(BLUE, G), "sad", kid=True) + "".join(S(blob(x, y, r, random.Random(x + 4), .4), c, 1.5) for x, y, r, c in [(40, 60, 12, RED), (80, 56, 10, Y), (120, 62, 14, BLUE), (60, 30, 8, G)]) + sweat(-14, -60)
@sc("bland")
def _(): return bowl_soup(0, 60, 1.6) + fig(100, GROUND, 1, "hold", pick(P, Y), "flat", flip=True) + spoon_(60, -10, .8, 30)
@sc("cramped")
def _(): return S(rd(-174, 40, 348, 30, 0), "#9EC79F") + tent_(0, 60, 2.2, O) + "".join(S(cd(x, y, 12), "#FFE3C8") for x, y in [(-30, 30), (0, 20), (30, 30), (-14, 44), (14, 44)])
@sc("roomy")
def _(): return S(rd(-174, 56, 348, 14, 0), "#C9CED8") + car_(0, GROUND, 2.2, "#3D6AE0")
@sc("dewy")
def _(): return S(rd(-174, 0, 348, 70, 0), "#7BC67E") + "".join(ln(f"M{x} 70l{d} -60", 4, "#3E8E4E") + drop(x + d, 6, 5, "#CDEBFA") for x, d in [(-120, 6), (-80, -6), (-40, 8), (0, -4), (40, 6), (80, -8), (120, 4)]) + sun_(-120, -100, 18)
@sc("tanned")
def _(): return S("M-174 70V30H174V70Z", "#F4DCA8") + sun_(120, -100, 22) + fig(0, GROUND, 1.3, "wave", "#F4EBDD", "smile", skin="#C8875A")
@sc("sturdy")
def _(): return S(rd(-174, 56, 348, 14, 0), "#C9CED8") + S(rd(-80, -10, 160, 18, 2), "#8B5A3C") + ln("M-70 8V56M70 8V56", 14, "#8B5A3C") + fig(0, -10, .9, "up", pick(Y, P), "smile", kid=True)
@sc("antique")
def _(): return S(rd(-174, -131, 348, 201, 0), "#F4EBDD") + S(rd(-40, -120, 80, 190, 10), "#8B5A3C") + S(cd(0, -70, 30), "#F4EBDD") + ln("M0 -70V-90M0 -70H16", 3) + S(rd(-14, -20, 28, 70, 4), "#A86E3A") + S(cd(0, 30, 10), "#E8C24A")
@sc("slushy")
def _(): return ice_slush() + building(-110, 40, 90, 140, "#C9CED8") + fig(60, GROUND, 1.1, "walk", pick(RED, BLUE), "flat") + "".join(drop(x, 40, 4, "#C9CED8") for x in (40, 84))
@sc("peppery")
def _(): return bowl_soup(-20, 60, 1.6) + S(rd(60, -20, 26, 46, 6), "#3A4256") + S(rd(62, -34, 22, 14, 6), "#9AA1B0") + "".join(dot(x, y, 2.2) for x, y in [(66, -44), (60, -54), (70, -60), (-30, 24), (-10, 28), (0, 22)])
@sc("goofy")
def _(): return bigface(0, -10, 1.6, "open", pick(O, B)) + S(ed(4, 16, 7, 9), "#E5484D", 2)
@sc("nosy")
def _(): return S(rd(-174, -20, 348, 90, 0), "#C68B59") + "".join(ln(f"M{x} -20V70", 2, "#8B5A3C") for x in range(-160, 174, 30)) + bigface(-60, -50, .9, "open", "#D7DCE4") + fig(80, GROUND, 1, "hold", pick(Y, G), "smile")
@sc("guilty")
def _(): return S(rd(-174, -131, 348, 201, 0), "#F4EBDD") + dog_(-20, GROUND, 1.4) + "".join(S(blob(x, y, r, random.Random(x + 1), .5), "#FFFFFF", 1.5) for x, y, r in [(60, 56, 10), (90, 60, 8), (110, 50, 6)]) + S(rd(90, 20, 50, 40, 4), "#F4A6BD")
@sc("sluggish")
def _(): return S(rd(-174, -131, 348, 201, 0), "#F4EBDD") + fig(0, GROUND, 1.3, "walk", pick(BLUE, G), "tired") + zz(40, -60, 1) + wall_clock(-120, -60, .8, -60, 0)
# ---- 副詞 ----
@sc("clumsily")
def _(): return S(rd(-174, 56, 348, 14, 0), "#C9CED8") + fig(-40, GROUND, 1.2, "up", pick(RED, Y), "open") + plate(40, 40, 1.2) + "".join(ln(f"M{x} {y}l{dx} {dy}", 2.5, O) for x, y, dx, dy in [(70, 30, 10, -6), (70, 44, 12, 0)]) + lines_fast(20, 0, 2, 20, 8)
@sc("generously")
def _(): return fig(-50, GROUND, 1.2, "give", pick(P, Y), "smile", pick(O, B), kid=True) + "".join(S(cd(x, y, 8), "#D9A066") + dot(x - 2, y - 2, 1.5, "#5E3B22") for x, y in [(-10, -10), (6, -14), (-2, -24)]) + "".join(fig(x, GROUND, .9, "hold", c, "smile", kid=True, flip=True) for x, c in [(60, BLUE), (120, G)])
@sc("anxiously")
def _(): return S(rd(-174, -131, 348, 201, 0), "#F4EBDD") + fig(-40, GROUND, 1.2, "hold", pick(BLUE, G), "sad") + fig(40, GROUND, 1.2, "hold", pick(P, Y), "sad", pick(O, B), flip=True) + wall_clock(0, -100, .6, 60, 0)


def rickshaw_(x, y, s=1):
    return ln(f"M{f(x+10*s)} {f(y-40*s)}L{f(x+90*s)} {f(y-46*s)}", 4, "#8B5A3C") + S(f"M{f(x-40*s)} {f(y-40*s)}H{f(x+14*s)}V{f(y-60*s)}Q{f(x-10*s)} {f(y-110*s)} {f(x-46*s)} {f(y-96*s)}Z", RED) + f'<circle cx="{f(x-10*s)}" cy="{f(y-30*s)}" r="{f(30*s)}" fill="none" stroke="{B}" stroke-width="5"/>' + "".join(ln(f"M{f(x-10*s)} {f(y-30*s)}l{f(28*s*math.cos(math.radians(a)))} {f(28*s*math.sin(math.radians(a)))}", 1.5, "#9AA1B0") for a in range(0, 360, 45))


@sc("tightrope")
def _(): return S(rd(-174, -131, 348, 201, 0), "#F4EBDD") + ln("M-150 70V-50M150 70V-50", 6, "#8B5A3C") + ln("M-150 -46H150", 3, "#3A4256") + fig(0, -46, .9, "up", RED, "smile") + ln("M-70 -110L70 -100", 4, "#9AA1B0")
@sc("trapeze")
def _(): return S(rd(-174, -131, 348, 201, 0), "#F4EBDD") + S("M-174 -131H174V-110H-174Z", RED) + f'<g transform="rotate(15 0 -131)">' + ln("M-30 -131V-40M30 -131V-40", 2, "#3A4256") + ln("M-34 -40H34", 6, "#E8C24A") + fig(0, 40, .9, "up", P, "smile", O) + "</g>" + S(rd(-174, 50, 348, 20, 0), "#9AA1B0")
@sc("armor")
def _(): return castle_(110, GROUND, .9) + knight_(-30, GROUND, 1.3, "stand") + "".join(ln(f"M{x} {y}l6 -6", 2.5, "#FFFFFF") for x, y in [(-44, -10), (-22, 10)]) + sparkle(10, -20, 8)
@sc("rickshaw")
def _(): return S(rd(-174, 50, 348, 20, 0), "#C9CED8") + rickshaw_(-50, GROUND, 1) + fig(-62, 20, .8, "sit", pick(P, Y), "smile", pick(O, B)) + fig(60, GROUND, 1.1, "walk", "#3D6AE0", "smile") + hat(60, -32, .5, "#E8C07D")


# ---------- 追加の100語(23回目)の例文の絵 ----------
def beast_(x, y, s=1, col="#B5794A", leg=24, rx=34, ry=16, hr=14, ears="round", tail=True, lc=None):
    """横向き(頭は右)の四つ足の動物。(x, y) は足もと中央。"""
    by = y - leg * s - ry * s * .5
    hx, hy = x + rx * s + hr * s * .3, by - ry * s * .7
    lc = lc or col
    o = ""
    if tail:
        o += ln(f"M{f(x-rx*s+2*s)} {f(by-4*s)}q{f(-14*s)} {f(2*s)} {f(-14*s)} {f(16*s)}", 5 * s, col)
    o += "".join(S(rd(x + dx * s, y - (leg + 6) * s, 8 * s, (leg + 6) * s, 2), lc) for dx in (-rx * .7, -rx * .35, rx * .25, rx * .55))
    o += S(ed(x, by, rx * s, ry * s), col)
    if ears == "round":
        o += S(cd(hx - hr * .6 * s, hy - hr * .8 * s, hr * .4 * s), col)
    elif ears == "point":
        o += S(f"M{f(hx-hr*.7*s)} {f(hy-hr*.5*s)}l{f(2*s)} {f(-hr*1.1*s)}l{f(hr*.7*s)} {f(hr*.7*s)}Z", col)
    o += S(cd(hx, hy, hr * s), col) + dot(hx + hr * .35 * s, hy - hr * .2 * s, 2 * s)
    return o


def bird2_(x, y, s=1, col="#9AA1B0", beak=O, leg=0, neck=0, bl=10, wing=None, lc="#E8A23A"):
    """横向きの鳥(頭は右)。(x, y) は足もと。"""
    by = y - leg * s - 12 * s
    o = ""
    if leg:
        o += ln(f"M{f(x-4*s)} {f(y)}V{f(by+8*s)}M{f(x+4*s)} {f(y)}V{f(by+8*s)}", 2.5, lc)
    o += S(f"M{f(x-30*s)} {f(by-6*s)}L{f(x-16*s)} {f(by-2*s)}L{f(x-30*s)} {f(by+6*s)}Z", col) + S(ed(x, by, 20 * s, 13 * s), col)
    hx, hy = x + 16 * s + neck * .3 * s, by - 14 * s - neck * s
    if neck:
        o += ln(f"M{f(x+12*s)} {f(by-6*s)}Q{f(hx-6*s)} {f(by-neck*.5*s)} {f(hx)} {f(hy)}", 7 * s, col)
    o += S(cd(hx, hy, 8 * s), col) + S(f"M{f(hx+6*s)} {f(hy-3*s)}l{f(bl*s)} {f(3*s)}l{f(-bl*s)} {f(3*s)}Z", beak, 1.5) + dot(hx + 2 * s, hy - 2 * s, 1.6 * s)
    if wing:
        o += S(f"M{f(x-12*s)} {f(by-2*s)}q{f(12*s)} {f(10*s)} {f(22*s)} 0Z", wing, 2)
    return o


def fish2_(x, y, s=1, col="#9AA1B0", rx=26, ry=12, tail=12, fin=True):
    o = S(f"M{f(x-rx*s)} {f(y)}L{f(x-rx*s-tail*s)} {f(y-tail*s*.8)}V{f(y+tail*s*.8)}Z", col)
    if fin:
        o += S(f"M{f(x-6*s)} {f(y-ry*s+2*s)}l{f(6*s)} {f(-8*s)}l{f(6*s)} {f(8*s)}Z", col, 2)
    return o + S(ed(x, y, rx * s, ry * s), col) + dot(x + rx * .6 * s, y - ry * .25 * s, 2 * s)


def lizard2_(x, y, s=1, col="#6FBF73", spots=None, spikes=False):
    o = ln(f"M{f(x-30*s)} {f(y-6*s)}Q{f(x-60*s)} {f(y-4*s)} {f(x-70*s)} {f(y+6*s)}", 6 * s, col)
    o += "".join(ln(f"M{f(x+dx*s)} {f(y-6*s)}l{f(sg*6*s)} {f(8*s)}", 4 * s, col) for dx, sg in [(-20, -1), (-16, 1), (14, -1), (18, 1)])
    o += S(ed(x, y - 8 * s, 32 * s, 9 * s), col) + S(ed(x + 34 * s, y - 10 * s, 11 * s, 7 * s), col) + dot(x + 38 * s, y - 12 * s, 1.8 * s)
    if spots:
        o += "".join(dot(x + a * s, y - 9 * s + b * s, 2.6 * s, spots) for a, b in [(-20, -2), (-6, 2), (8, -3), (20, 1)])
    if spikes:
        o += "".join(S(f"M{f(x+a*s)} {f(y-16*s)}l{f(3*s)} {f(-7*s)}l{f(3*s)} {f(7*s)}Z", col, 1.5) for a in (-20, -12, -4, 4, 12, 20))
    return o


def bug2_(x, y, s=1, col="#3A2E28", wings=None, ant=True, legs=3):
    o = "".join(ln(f"M{f(x+a*s)} {f(y)}l{f(-4*s)} {f(8*s)}M{f(x+a*s)} {f(y)}l{f(4*s)} {f(-8*s)}", 2, B) for a in [(-8 + 8 * i) for i in range(legs)])
    o += S(ed(x - 6 * s, y, 14 * s, 6 * s), col) + S(cd(x + 10 * s, y - 2 * s, 5 * s), col)
    if ant:
        o += ln(f"M{f(x+13*s)} {f(y-5*s)}q{f(4*s)} {f(-8*s)} {f(10*s)} {f(-10*s)}", 1.5)
    if wings:
        o += f'<ellipse cx="{f(x-8*s)}" cy="{f(y-8*s)}" rx="{f(14*s)}" ry="{f(5*s)}" fill="{wings}" fill-opacity=".7" stroke="{B}" stroke-width="1.5"/>'
    return o


def branch_(x0, x1, y, col="#8B5A3C"):
    return ln(f"M{x0} {y}Q{(x0+x1)/2} {y+10} {x1} {y-4}", 8, col)


def cage2_(x, y, s=1):
    return "".join(ln(f"M{f(x+a*s)} {f(y)}V{f(y-60*s)}", 2, "#C9A23A") for a in range(-30, 31, 10)) + f'<path d="M{f(x-30*s)} {f(y-60*s)}Q{f(x)} {f(y-96*s)} {f(x+30*s)} {f(y-60*s)}" fill="none" stroke="{B}" stroke-width="3"/>' + ln(f"M{f(x-32*s)} {f(y)}H{f(x+32*s)}", 5, "#C9A23A") + ln(f"M{f(x-26*s)} {f(y-30*s)}H{f(x+26*s)}", 2, "#8B5A3C")


def deadtree_(x, y, s=1):
    return ln(f"M{f(x)} {f(y)}V{f(y-100*s)}M{f(x)} {f(y-60*s)}L{f(x+40*s)} {f(y-90*s)}M{f(x)} {f(y-80*s)}L{f(x-30*s)} {f(y-110*s)}", 7, "#7A6A5A")


def waterfall_(x0, x1):
    return S(f"M{x0} -131H{x1}V70H{x0}Z", "#9CC8F0") + "".join(ln(f"M{x} -131V70", 2, "#FFFFFF") for x in range(int(x0) + 10, int(x1), 18))


def rock2_(x, y, w=80, h=40, col="#9AA1B0"):
    return S(f"M{f(x-w/2)} {f(y)}Q{f(x-w/2)} {f(y-h)} {f(x)} {f(y-h)}Q{f(x+w/2)} {f(y-h)} {f(x+w/2)} {f(y)}Z", col)


def seabed(col="#2A5E9E"):
    return S(rd(-174, -131, 348, 201, 0), col) + S("M-174 70V50Q-100 40 0 52Q100 40 174 50V70Z", "#E8C07D")


def cobra_(x, y, s=1):
    c = "#C9A23A"
    return ln(f"M{f(x-70*s)} {f(y-6*s)}Q{f(x-30*s)} {f(y+8*s)} {f(x)} {f(y-6*s)}Q{f(x+10*s)} {f(y-30*s)} {f(x)} {f(y-60*s)}", 12 * s, c) + S(f"M{f(x)} {f(y-50*s)}Q{f(x-24*s)} {f(y-70*s)} {f(x-6*s)} {f(y-94*s)}H{f(x+6*s)}Q{f(x+24*s)} {f(y-70*s)} {f(x)} {f(y-50*s)}Z", c) + S(ed(x, y - 96 * s, 9 * s, 7 * s), c) + dot(x - 4 * s, y - 98 * s, 1.6 * s) + dot(x + 4 * s, y - 98 * s, 1.6 * s) + ln(f"M{f(x)} {f(y-89*s)}v6l-3 3M{f(x)} {f(y-83*s)}l3 3", 1.5, RED)


def scorpion_(x, y, s=1):
    c = "#8B5A3C"
    o = "".join(ln(f"M{f(x+a*s)} {f(y-6*s)}l{f(-4*s)} {f(8*s)}M{f(x+a*s)} {f(y-6*s)}l{f(4*s)} {f(8*s)}", 2, B) for a in (-10, -2, 6, 14))
    o += S(ed(x, y - 8 * s, 22 * s, 8 * s), c) + ln(f"M{f(x-20*s)} {f(y-8*s)}Q{f(x-50*s)} {f(y-20*s)} {f(x-40*s)} {f(y-50*s)}Q{f(x-30*s)} {f(y-60*s)} {f(x-18*s)} {f(y-48*s)}", 7 * s, c)
    o += S(f"M{f(x-18*s)} {f(y-48*s)}l{f(8*s)} {f(4*s)}l{f(-6*s)} {f(4*s)}Z", RED, 1.5)
    return o + ln(f"M{f(x+20*s)} {f(y-10*s)}L{f(x+34*s)} {f(y-20*s)}M{f(x+20*s)} {f(y-6*s)}L{f(x+34*s)} {f(y+2*s)}", 4, c) + S(ed(x + 38 * s, y - 22 * s, 6 * s, 4 * s), c) + S(ed(x + 38 * s, y + 4 * s, 6 * s, 4 * s), c)


def centipede_(x, y, s=1):
    o = ""
    for i in range(10):
        cx = x - 50 * s + i * 11 * s
        cy = y - 8 * s - 6 * s * math.sin(i * .7)
        o += ln(f"M{f(cx)} {f(cy)}l{f(-3*s)} {f(10*s)}M{f(cx)} {f(cy)}l{f(3*s)} {f(-10*s)}", 1.5, B)
    for i in range(10):
        cx = x - 50 * s + i * 11 * s
        cy = y - 8 * s - 6 * s * math.sin(i * .7)
        o += S(cd(cx, cy, 6 * s), "#C0392B", 1.5)
    return o + ln(f"M{f(x+52*s)} {f(y-12*s)}l8 -8M{f(x+52*s)} {f(y-6*s)}l10 -2", 1.5)


def mantis_(x, y, s=1):
    c = "#6FBF73"
    o = ln(f"M{f(x-10*s)} {f(y-10*s)}l{f(-8*s)} {f(10*s)}M{f(x)} {f(y-10*s)}l{f(6*s)} {f(10*s)}", 2.5, "#4E9A5A")
    o += S(ed(x - 20 * s, y - 12 * s, 22 * s, 6 * s), c) + ln(f"M{f(x)} {f(y-14*s)}L{f(x+16*s)} {f(y-50*s)}", 5 * s, c) + S(f"M{f(x+10*s)} {f(y-56*s)}l{f(12*s)} {f(-4*s)}l{f(-4*s)} {f(10*s)}Z", c)
    return o + ln(f"M{f(x+14*s)} {f(y-44*s)}l{f(14*s)} {f(-14*s)}l{f(-4*s)} {f(16*s)}M{f(x+10*s)} {f(y-38*s)}l{f(18*s)} {f(-8*s)}l{f(-2*s)} {f(14*s)}", 3, "#4E9A5A") + ln(f"M{f(x+18*s)} {f(y-58*s)}l{f(6*s)} {f(-14*s)}M{f(x+20*s)} {f(y-56*s)}l{f(12*s)} {f(-10*s)}", 1.2)


def cicada_(x, y, s=1):
    return f'<path d="M{f(x)} {f(y)}L{f(x-30*s)} {f(y-6*s)}L{f(x-28*s)} {f(y+8*s)}Z" fill="#DDEFFF" fill-opacity=".8" stroke="{B}" stroke-width="1.5"/>' + S(ed(x - 4 * s, y + 2 * s, 14 * s, 7 * s), "#5A4A3A") + S(cd(x + 10 * s, y + 2 * s, 6 * s), "#5A4A3A") + dot(x + 13 * s, y - 1 * s, 2 * s, RED)


def slug_(x, y, s=1):
    return S(f"M{f(x-40*s)} {f(y)}Q{f(x-30*s)} {f(y-14*s)} {f(x)} {f(y-14*s)}Q{f(x+24*s)} {f(y-16*s)} {f(x+30*s)} {f(y-8*s)}Q{f(x+34*s)} {f(y)} {f(x+20*s)} {f(y)}Z", "#C9A06B") + ln(f"M{f(x+22*s)} {f(y-14*s)}l{f(4*s)} {f(-12*s)}M{f(x+28*s)} {f(y-12*s)}l{f(8*s)} {f(-10*s)}", 2, "#8B6A3A") + dot(x + 26 * s, y - 26 * s, 2 * s) + dot(x + 36 * s, y - 22 * s, 2 * s)


def wasp_(x, y, s=1):
    o = f'<ellipse cx="{f(x-2*s)}" cy="{f(y-10*s)}" rx="{f(10*s)}" ry="{f(5*s)}" fill="#DDEFFF" fill-opacity=".8" stroke="{B}" stroke-width="1.5" transform="rotate(-20 {f(x)} {f(y-10*s)})"/>'
    o += S(ed(x - 10 * s, y, 12 * s, 5 * s), Y, 2) + "".join(ln(f"M{f(x-14*s+i*6*s)} {f(y-5*s)}v{f(10*s)}", 2.5, B) for i in range(3)) + S(cd(x + 6 * s, y, 5 * s), Y, 2) + ln(f"M{f(x-22*s)} {f(y)}h-4", 2)
    return o


def bumble_(x, y, s=1):
    o = f'<ellipse cx="{f(x-2*s)}" cy="{f(y-14*s)}" rx="{f(10*s)}" ry="{f(6*s)}" fill="#DDEFFF" fill-opacity=".8" stroke="{B}" stroke-width="1.5"/>'
    return o + S(ed(x, y, 14 * s, 11 * s), Y) + ln(f"M{f(x-4*s)} {f(y-10*s)}v{f(20*s)}M{f(x+6*s)} {f(y-10*s)}v{f(20*s)}", 4 * s, B) + S(cd(x + 15 * s, y, 6 * s), B)


def wood_(x, y, w=120, h=40):
    return S(rd(x - w / 2, y - h, w, h, 4), "#D9A066") + "".join(ln(f"M{f(x-w/2+8)} {f(y-h+k)}q20 -4 40 0t40 0", 1.5, "#A8743F") for k in (12, 26))


def armadillo_(x, y, s=1):
    return "".join(S(rd(x + dx * s, y - 10 * s, 7 * s, 10 * s, 2), "#8C7A6A") for dx in (-22, -10, 6, 16)) + S(f"M{f(x-34*s)} {f(y-8*s)}Q{f(x-30*s)} {f(y-50*s)} {f(x)} {f(y-50*s)}Q{f(x+30*s)} {f(y-50*s)} {f(x+34*s)} {f(y-8*s)}Z", "#B5A28E") + "".join(ln(f"M{f(x+a*s)} {f(y-8*s)}Q{f(x+a*s*1.1)} {f(y-30*s)} {f(x+a*.9*s)} {f(y-48*s)}", 2, "#8C7A6A") for a in (-20, -8, 4, 16)) + S(f"M{f(x+30*s)} {f(y-24*s)}L{f(x+52*s)} {f(y-14*s)}L{f(x+30*s)} {f(y-8*s)}Z", "#B5A28E") + dot(x + 38 * s, y - 18 * s, 1.6 * s) + S(f"M{f(x+30*s)} {f(y-26*s)}l{f(2*s)} {f(-10*s)}l{f(5*s)} {f(9*s)}Z", "#B5A28E", 1.5)


def platypus_(x, y, s=1):
    c = "#8B5A3C"
    return S(f"M{f(x-40*s)} {f(y-14*s)}L{f(x-64*s)} {f(y-20*s)}V{f(y-4*s)}L{f(x-40*s)} {f(y-6*s)}Z", c) + S(ed(x, y - 14 * s, 40 * s, 14 * s), c) + S(f"M{f(x+34*s)} {f(y-20*s)}Q{f(x+66*s)} {f(y-24*s)} {f(x+66*s)} {f(y-12*s)}Q{f(x+66*s)} {f(y-4*s)} {f(x+34*s)} {f(y-8*s)}Z", "#3A4256") + dot(x + 28 * s, y - 20 * s, 2 * s) + "".join(S(ed(x + a * s, y, 7 * s, 3 * s), c, 1.5) for a in (-24, 20))


def bison_(x, y, s=1):
    c = "#6B4A2E"
    o = beast_(x, y, s, c, leg=22, rx=40, ry=22, hr=16, ears="none")
    return o + S(f"M{f(x+6*s)} {f(y-62*s)}Q{f(x+30*s)} {f(y-86*s)} {f(x+56*s)} {f(y-60*s)}L{f(x+60*s)} {f(y-36*s)}L{f(x+16*s)} {f(y-34*s)}Z", "#4A3220") + ln(f"M{f(x+42*s)} {f(y-66*s)}q{f(-2*s)} {f(-12*s)} {f(8*s)} {f(-12*s)}", 3, "#E8D7B5") + dot(x + 58 * s, y - 56 * s, 2 * s)


def yak_(x, y, s=1):
    c = "#3A2E28"
    o = beast_(x, y, s, c, leg=18, rx=40, ry=20, hr=14, ears="none")
    o += "".join(ln(f"M{f(x+a*s)} {f(y-34*s)}l{f(-2*s)} {f(18*s)}", 4, c) for a in range(-36, 40, 8))
    return o + ln(f"M{f(x+40*s)} {f(y-62*s)}q{f(-10*s)} {f(-8*s)} {f(-4*s)} {f(-20*s)}M{f(x+54*s)} {f(y-62*s)}q{f(10*s)} {f(-8*s)} {f(4*s)} {f(-20*s)}", 4, "#E8D7B5")


def alpaca_(x, y, s=1):
    c = "#F4EBDD"
    o = llama_(x, y, s)
    return o + "".join(S(cd(x + a * s, y - b * s, 8 * s), c, 2) for a, b in [(20, 50), (22, 62), (20, 74), (24, 86)]) + "".join(S(cd(x + a * s, y - 48 * s, 9 * s), c, 2) for a in (-24, -10, 4))


def lynx_(x, y, s=1):
    c = "#D9B38C"
    o = beast_(x, y, s, c, leg=22, rx=30, ry=14, hr=14, ears="point", tail=False)
    return o + "".join(dot(x + a * s, y - b * s, 2 * s, "#8B5A3C") for a, b in [(-14, 40), (0, 44), (12, 38), (-4, 34)]) + ln(f"M{f(x-30*s)} {f(y-44*s)}l{f(-8*s)} {f(4*s)}", 5, c)


def leopard_(x, y, s=1):
    c = "#F2C14E"
    o = beast_(x, y, s, c, leg=22, rx=38, ry=14, hr=14)
    return o + "".join(f'<circle cx="{f(x+a*s)}" cy="{f(y-b*s)}" r="{f(3*s)}" fill="none" stroke="{B}" stroke-width="2"/>' for a, b in [(-24, 44), (-10, 50), (4, 44), (18, 50), (-16, 36), (10, 38)])


def gazelle_(x, y, s=1):
    c = "#D9A066"
    o = beast_(x, y, s, c, leg=34, rx=30, ry=12, hr=10, ears="point")
    return o + ln(f"M{f(x+30*s)} {f(y-56*s)}q{f(-6*s)} {f(-16*s)} {f(-14*s)} {f(-22*s)}M{f(x+36*s)} {f(y-56*s)}q{f(-4*s)} {f(-16*s)} {f(-10*s)} {f(-24*s)}", 3, B) + S(ed(x, y - 44 * s, 22 * s, 4 * s), "#F4EBDD", 1.5)


def warthog_(x, y, s=1):
    c = "#8C7A6A"
    o = beast_(x, y, s, c, leg=16, rx=34, ry=16, hr=15, ears="point")
    return o + ln(f"M{f(x+50*s)} {f(y-46*s)}q{f(8*s)} {f(-4*s)} {f(6*s)} {f(-14*s)}M{f(x+44*s)} {f(y-44*s)}q{f(6*s)} {f(-4*s)} {f(4*s)} {f(-12*s)}", 3, "#F4EBDD") + "".join(ln(f"M{f(x+a*s)} {f(y-50*s)}l{f(-2*s)} {f(-8*s)}", 2, B) for a in (-16, -8, 0, 8, 16))


def baboon_(x, y, s=1):
    c = "#9A8C6A"
    return S(ed(x, y - 26 * s, 22 * s, 26 * s), c) + S(cd(x, y - 62 * s, 16 * s), c) + S(ed(x + 6 * s, y - 58 * s, 10 * s, 7 * s), "#E5484D") + dot(x - 2 * s, y - 66 * s, 2 * s) + dot(x + 8 * s, y - 66 * s, 2 * s) + ln(f"M{f(x-20*s)} {f(y-10*s)}q{f(-20*s)} {f(-10*s)} {f(-12*s)} {f(-36*s)}", 5, c)


def lemur_(x, y, s=1):
    c = "#9AA1B0"
    o = ""
    for i in range(7):
        o += ln(f"M{f(x-16*s-i*6*s)} {f(y-20*s-i*12*s)}l{f(-6*s)} {f(-12*s)}", 8 * s, B if i % 2 else "#FFFFFF")
    return o + S(ed(x, y - 24 * s, 16 * s, 22 * s), c) + S(cd(x, y - 54 * s, 13 * s), c) + S(ed(x + 6 * s, y - 50 * s, 6 * s, 4 * s), "#FFFFFF", 1.5) + f'<circle cx="{f(x-4*s)}" cy="{f(y-56*s)}" r="{f(4*s)}" fill="#F7C948" stroke="{B}" stroke-width="1.5"/><circle cx="{f(x+6*s)}" cy="{f(y-56*s)}" r="{f(4*s)}" fill="#F7C948" stroke="{B}" stroke-width="1.5"/>' + dot(x - 4 * s, y - 56 * s, 1.6 * s) + dot(x + 6 * s, y - 56 * s, 1.6 * s)


def ape_(x, y, s=1, col="#C0602A", face="#E9C29A", hang=True):
    """木からぶら下がるサル(x, y は枝をつかむ手)。"""
    o = ln(f"M{f(x)} {f(y)}L{f(x+6*s)} {f(y+40*s)}", 7 * s, col) + S(ed(x + 10 * s, y + 60 * s, 18 * s, 24 * s), col) + S(cd(x + 26 * s, y + 34 * s, 13 * s), col) + S(ed(x + 30 * s, y + 38 * s, 8 * s, 7 * s), face) + dot(x + 26 * s, y + 30 * s, 1.8 * s) + dot(x + 34 * s, y + 30 * s, 1.8 * s)
    return o + ln(f"M{f(x+20*s)} {f(y+56*s)}L{f(x+46*s)} {f(y+76*s)}M{f(x)} {f(y+76*s)}L{f(x-6*s)} {f(y+100*s)}M{f(x+18*s)} {f(y+80*s)}L{f(x+22*s)} {f(y+102*s)}", 6 * s, col)


def anteater_(x, y, s=1):
    c = "#8C7A6A"
    o = S(f"M{f(x-30*s)} {f(y-30*s)}Q{f(x-80*s)} {f(y-70*s)} {f(x-60*s)} {f(y-20*s)}Z", "#6B5E50") + beast_(x, y, s, c, leg=18, rx=32, ry=15, hr=10, ears="none", tail=False)
    return o + S(f"M{f(x+38*s)} {f(y-50*s)}L{f(x+76*s)} {f(y-40*s)}L{f(x+38*s)} {f(y-38*s)}Z", c) + ln(f"M{f(x-10*s)} {f(y-30*s)}L{f(x+30*s)} {f(y-50*s)}", 4, "#3A2E28")


def wombat_(x, y, s=1):
    c = "#8B6A4A"
    return beast_(x, y, s, c, leg=8, rx=34, ry=20, hr=18, ears="round", tail=False) + S(ed(x + 52 * s, y - 36 * s, 7 * s, 5 * s), "#3A2E28")


def opossum_(x, y, s=1):
    """しっぽで枝からぶら下がるオポッサム(x, y はしっぽの先)。"""
    c = "#C9CED8"
    return ln(f"M{f(x)} {f(y)}q{f(-10*s)} {f(6*s)} {f(-2*s)} {f(20*s)}", 4 * s, "#F4A6BD") + S(ed(x, y + 42 * s, 14 * s, 24 * s), c) + S(f"M{f(x-10*s)} {f(y+60*s)}L{f(x)} {f(y+92*s)}L{f(x+10*s)} {f(y+60*s)}Z", "#F4EBDD") + dot(x - 4 * s, y + 70 * s, 1.8 * s) + dot(x + 4 * s, y + 70 * s, 1.8 * s) + S(cd(x - 10 * s, y + 62 * s, 5 * s), B, 1) + S(cd(x + 10 * s, y + 62 * s, 5 * s), B, 1)


def badger_(x, y, s=1):
    o = beast_(x, y, s, "#9AA1B0", leg=12, rx=36, ry=16, hr=14, ears="round", lc=B)
    hx, hy = x + 36 * s + 14 * .3 * s, y - 12 * s - 16 * .5 * s - 16 * .7 * s
    return o + S(f"M{f(hx-10*s)} {f(hy-12*s)}L{f(hx+12*s)} {f(hy+4*s)}L{f(hx+10*s)} {f(hy+10*s)}L{f(hx-12*s)} {f(hy-6*s)}Z", B, 0) + S(f"M{f(hx-12*s)} {f(hy-4*s)}L{f(hx+14*s)} {f(hy+6*s)}", "#FFFFFF", 0) + ln(f"M{f(hx-12*s)} {f(hy-8*s)}L{f(hx+12*s)} {f(hy+2*s)}", 4, "#FFFFFF")


def weasel_(x, y, s=1, col="#B5794A", mask=False):
    o = ln(f"M{f(x-50*s)} {f(y-14*s)}Q{f(x-70*s)} {f(y-12*s)} {f(x-74*s)} {f(y-2*s)}", 5 * s, col) + "".join(S(rd(x + dx * s, y - 12 * s, 6 * s, 12 * s, 2), col) for dx in (-40, -30, 26, 34))
    o += S(rd(x - 50 * s, y - 26 * s, 96 * s, 18 * s, 9 * s), col) + S(cd(x + 50 * s, y - 22 * s, 11 * s), col) + S(cd(x + 46 * s, y - 32 * s, 4 * s), col) + dot(x + 54 * s, y - 24 * s, 1.8 * s) + S(ed(x, y - 12 * s, 30 * s, 3 * s), "#F4EBDD", 0)
    if mask:
        o += S(ed(x + 52 * s, y - 24 * s, 7 * s, 4 * s), "#6B4A2E", 0) + dot(x + 54 * s, y - 24 * s, 1.8 * s)
    return o


def vulture_(x, y, s=1):
    return bird2_(x, y, s, "#3A2E28", "#E8C07D", 0, 10, 6) + S(cd(x + 19 * s, y - 36 * s, 7 * s), "#F28DA0") + S(f"M{f(x+24*s)} {f(y-38*s)}l{f(6*s)} {f(4*s)}l{f(-6*s)} {f(2*s)}Z", "#E8C07D", 1.5) + dot(x + 21 * s, y - 38 * s, 1.6 * s) + S(ed(x + 10 * s, y - 26 * s, 10 * s, 4 * s), "#F4EBDD", 1.5)


def emu_(x, y, s=1):
    return bird2_(x, y, s, "#6B5236", "#3A4256", 50, 34, 6, lc="#5A4A3A")


def albatross_(x, y, s=1):
    return S(f"M{f(x)} {f(y)}L{f(x-90*s)} {f(y-10*s)}L{f(x-10*s)} {f(y+6*s)}Z", "#FFFFFF") + S(f"M{f(x)} {f(y)}L{f(x+90*s)} {f(y-14*s)}L{f(x+10*s)} {f(y+6*s)}Z", "#FFFFFF") + ln(f"M{f(x-90*s)} {f(y-10*s)}l{f(20*s)} {f(4*s)}M{f(x+90*s)} {f(y-14*s)}l{f(-20*s)} {f(4*s)}", 3, B) + S(ed(x, y + 2 * s, 18 * s, 7 * s), "#FFFFFF") + S(cd(x + 18 * s, y, 6 * s), "#FFFFFF") + S(f"M{f(x+22*s)} {f(y-2*s)}l{f(10*s)} {f(3*s)}l{f(-10*s)} {f(2*s)}Z", "#F2C14E", 1.5)


def stingray_(x, y, s=1):
    return ln(f"M{f(x-30*s)} {f(y)}Q{f(x-70*s)} {f(y+10*s)} {f(x-100*s)} {f(y)}", 3, "#6B5E50") + S(f"M{f(x-30*s)} {f(y)}Q{f(x)} {f(y-40*s)} {f(x+40*s)} {f(y-2*s)}Q{f(x)} {f(y+40*s)} {f(x-30*s)} {f(y)}Z", "#8C7A6A") + dot(x + 18 * s, y - 6 * s, 2 * s) + dot(x + 18 * s, y + 6 * s, 2 * s)


def swordfish_(x, y, s=1):
    return fish2_(x, y, s, "#3D6AE0", 40, 14, 16) + S(f"M{f(x+36*s)} {f(y-3*s)}L{f(x+90*s)} {f(y)}L{f(x+36*s)} {f(y+3*s)}Z", "#3D6AE0", 2) + S(f"M{f(x-10*s)} {f(y-12*s)}L{f(x+4*s)} {f(y-36*s)}L{f(x+14*s)} {f(y-12*s)}Z", "#3D6AE0")


def piranha_(x, y, s=1):
    return fish2_(x, y, s, "#9AA1B0", 24, 18, 12) + S(f"M{f(x+12*s)} {f(y+4*s)}Q{f(x+18*s)} {f(y+16*s)} {f(x+4*s)} {f(y+18*s)}Q{f(x-8*s)} {f(y+14*s)} {f(x-10*s)} {f(y+6*s)}Z", "#E5484D") + "".join(S(f"M{f(x+a*s)} {f(y+6*s)}l{f(2*s)} {f(5*s)}l{f(2*s)} {f(-5*s)}Z", "#FFFFFF", 1) for a in (16, 20))


def catfish_(x, y, s=1):
    return fish2_(x, y, s, "#7A6A5A", 34, 12, 12) + ln(f"M{f(x+32*s)} {f(y+2*s)}q{f(14*s)} {f(4*s)} {f(22*s)} {f(14*s)}M{f(x+32*s)} {f(y-2*s)}q{f(16*s)} {f(-2*s)} {f(26*s)} {f(4*s)}", 2, B)


def scallop_(x, y, s=1):
    o = S(f"M{f(x)} {f(y)}L{f(x-30*s)} {f(y-30*s)}Q{f(x)} {f(y-50*s)} {f(x+30*s)} {f(y-30*s)}Z", "#F4A6BD")
    return o + "".join(ln(f"M{f(x)} {f(y)}L{f(x+a*s)} {f(y-40*s+abs(a)*.3*s)}", 1.5, "#C07090") for a in (-20, -10, 0, 10, 20)) + S(rd(x - 8 * s, y - 2 * s, 16 * s, 6 * s, 2), "#F4A6BD", 1.5)


def mussel_(x, y, s=1, rot=0):
    return f'<path d="M{f(x)} {f(y)}Q{f(x-8*s)} {f(y-20*s)} {f(x)} {f(y-28*s)}Q{f(x+10*s)} {f(y-14*s)} {f(x)} {f(y)}Z" transform="rotate({rot} {f(x)} {f(y)})" fill="#2E3650" stroke="{B}" stroke-width="2"/>'


def barnacle_(x, y, s=1):
    return S(f"M{f(x-8*s)} {f(y)}L{f(x-4*s)} {f(y-10*s)}H{f(x+4*s)}L{f(x+8*s)} {f(y)}Z", "#E9ECF2", 1.5) + ln(f"M{f(x-3*s)} {f(y-10*s)}l{f(3*s)} {f(3*s)}l{f(3*s)} {f(-3*s)}", 1.2)


def coral_(x, y, s=1, col="#F28D7A"):
    return "".join(ln(d, 7 * s, col) for d in (f"M{f(x)} {f(y)}V{f(y-50*s)}", f"M{f(x)} {f(y-20*s)}Q{f(x-20*s)} {f(y-24*s)} {f(x-24*s)} {f(y-50*s)}", f"M{f(x)} {f(y-30*s)}Q{f(x+20*s)} {f(y-30*s)} {f(x+22*s)} {f(y-60*s)}", f"M{f(x-12*s)} {f(y-26*s)}L{f(x-30*s)} {f(y-34*s)}"))


def anemone_(x, y, s=1):
    return S(rd(x - 20 * s, y - 16 * s, 40 * s, 16 * s, 4), "#C0392B") + "".join(ln(f"M{f(x+a*s)} {f(y-14*s)}q{f(-4*s)} {f(-16*s)} {f(a*.4*s)} {f(-30*s)}", 5 * s, "#F28DA0") for a in (-16, -8, 0, 8, 16))


def clownfish_(x, y, s=1):
    return fish2_(x, y, s, "#F08A3C", 14, 8, 7, False) + ln(f"M{f(x)} {f(y-8*s)}v{f(16*s)}M{f(x+8*s)} {f(y-6*s)}v{f(12*s)}", 3, "#FFFFFF")


def jetski_(x, y, s=1):
    return S(f"M{f(x-50*s)} {f(y)}H{f(x+40*s)}Q{f(x+60*s)} {f(y-6*s)} {f(x+50*s)} {f(y-20*s)}H{f(x-40*s)}Z", RED) + S(rd(x - 30 * s, y - 30 * s, 40 * s, 10 * s, 4), "#3A4256") + ln(f"M{f(x+20*s)} {f(y-20*s)}L{f(x+26*s)} {f(y-46*s)}h{f(10*s)}", 4, "#5A6178")


def chariot_(x, y, s=1):
    return S(f"M{f(x-30*s)} {f(y-30*s)}V{f(y-70*s)}H{f(x+10*s)}Q{f(x+30*s)} {f(y-50*s)} {f(x+20*s)} {f(y-30*s)}Z", "#E8C24A") + f'<circle cx="{f(x-10*s)}" cy="{f(y-24*s)}" r="{f(24*s)}" fill="none" stroke="{B}" stroke-width="5"/>' + "".join(ln(f"M{f(x-10*s)} {f(y-24*s)}l{f(22*s*math.cos(math.radians(a)))} {f(22*s*math.sin(math.radians(a)))}", 2, "#8B5A3C") for a in range(0, 360, 60)) + ln(f"M{f(x+20*s)} {f(y-40*s)}L{f(x+80*s)} {f(y-44*s)}", 4, "#8B5A3C")


def glider_(x, y, s=1):
    return S(f"M{f(x-100*s)} {f(y-4*s)}L{f(x+100*s)} {f(y-4*s)}L{f(x+100*s)} {f(y+2*s)}L{f(x-100*s)} {f(y+2*s)}Z", "#FFFFFF") + S(f"M{f(x-50*s)} {f(y)}Q{f(x)} {f(y-14*s)} {f(x+40*s)} {f(y)}Q{f(x)} {f(y+10*s)} {f(x-50*s)} {f(y)}Z", "#FFFFFF") + S(f"M{f(x-50*s)} {f(y)}L{f(x-60*s)} {f(y-24*s)}H{f(x-48*s)}Z", "#E5484D") + S(f"M{f(x+10*s)} {f(y-6*s)}Q{f(x+24*s)} {f(y-8*s)} {f(x+30*s)} {f(y-2*s)}H{f(x+10*s)}Z", "#9CC8F0", 2)


def speedboat_(x, y, s=1):
    return S(f"M{f(x-60*s)} {f(y-20*s)}H{f(x+50*s)}L{f(x+70*s)} {f(y-8*s)}L{f(x+56*s)} {f(y+4*s)}H{f(x-56*s)}Z", "#FFFFFF") + ln(f"M{f(x-60*s)} {f(y-6*s)}H{f(x+60*s)}", 4, RED) + S(f"M{f(x)} {f(y-20*s)}L{f(x+16*s)} {f(y-36*s)}H{f(x+30*s)}L{f(x+26*s)} {f(y-20*s)}Z", "#9CC8F0", 2)


def tophat_(x, y, s=1, col=B):
    return S(ed(x, y, 22 * s, 5 * s), col) + S(rd(x - 14 * s, y - 30 * s, 28 * s, 30 * s, 2), col) + ln(f"M{f(x-14*s)} {f(y-8*s)}h{f(28*s)}", 4, RED)


def stilts_(x, y, s=1):
    return ln(f"M{f(x-10*s)} {f(y)}V{f(y-110*s)}M{f(x+10*s)} {f(y)}V{f(y-110*s)}", 5, "#8B5A3C") + ln(f"M{f(x-18*s)} {f(y-40*s)}H{f(x-8*s)}M{f(x+8*s)} {f(y-40*s)}H{f(x+18*s)}", 5, "#8B5A3C")


def ogre_(x, y, s=1):
    return fig(x, y, s, "hold", "#8B6A4A", "open", "#3A2E28", skin="#8DBF6A") + S(f"M{f(x-12*s)} {f(y-96*s)}l{f(-4*s)} {f(-8*s)}l{f(8*s)} {f(4*s)}Z", "#F4EBDD", 1.5) + S(f"M{f(x+12*s)} {f(y-96*s)}l{f(4*s)} {f(-8*s)}l{f(-8*s)} {f(4*s)}Z", "#F4EBDD", 1.5)


def troll_(x, y, s=1):
    return fig(x, y, s, "hold", "#6B8E5A", "flat", "#8B5A3C", skin="#A8B88A") + S(ed(x + 3 * s, y - 80 * s, 6 * s, 8 * s), "#A8B88A")


def bridge2_(x, y, w=260, h=60):
    return S(f"M{f(x-w/2)} {f(y-h)}H{f(x+w/2)}V{f(y-h+18)}H{f(x+w/2-30)}Q{f(x)} {f(y-h+60)} {f(x-w/2+30)} {f(y-h+18)}H{f(x-w/2)}Z", "#9AA1B0") + "".join(ln(f"M{f(x-w/2+i*26)} {f(y-h)}v18", 1.5, "#6B7282") for i in range(1, int(w / 26)))


def scepter_(x, y, s=1, rot=0):
    return f'<g transform="rotate({rot} {f(x)} {f(y)})">' + ln(f"M{f(x)} {f(y)}V{f(y+70*s)}", 5, "#E8C24A") + S(cd(x, y - 6 * s, 9 * s), "#E5484D") + star(x, y - 22 * s, 6 * s, Y, 2) + "</g>"


def goblet_(x, y, s=1):
    return S(f"M{f(x-16*s)} {f(y-60*s)}H{f(x+16*s)}Q{f(x+16*s)} {f(y-34*s)} {f(x)} {f(y-32*s)}Q{f(x-16*s)} {f(y-34*s)} {f(x-16*s)} {f(y-60*s)}Z", "#E8C24A") + ln(f"M{f(x)} {f(y-32*s)}V{f(y-6*s)}", 4, "#E8C24A") + S(ed(x, y - 4 * s, 12 * s, 4 * s), "#E8C24A")


def flask_(x, y, s=1, col="#7FD98A"):
    return S(f"M{f(x-6*s)} {f(y-50*s)}V{f(y-34*s)}L{f(x-24*s)} {f(y-4*s)}Q{f(x-26*s)} {f(y)} {f(x-20*s)} {f(y)}H{f(x+20*s)}Q{f(x+26*s)} {f(y)} {f(x+24*s)} {f(y-4*s)}L{f(x+6*s)} {f(y-34*s)}V{f(y-50*s)}Z", "#EAF6FF") + S(f"M{f(x-16*s)} {f(y-16*s)}H{f(x+16*s)}L{f(x+24*s)} {f(y-4*s)}Q{f(x+26*s)} {f(y)} {f(x+20*s)} {f(y)}H{f(x-20*s)}Q{f(x-26*s)} {f(y)} {f(x-24*s)} {f(y-4*s)}Z", col, 2) + S(rd(x - 8 * s, y - 58 * s, 16 * s, 8 * s, 2), "#8B5A3C")


def haunted_(x, y, s=1):
    o = S(rd(x - 60 * s, y - 100 * s, 120 * s, 100 * s, 2), "#6B6380") + S(f"M{f(x-74*s)} {f(y-96*s)}L{f(x)} {f(y-150*s)}L{f(x+74*s)} {f(y-96*s)}Z", "#3A3450")
    o += "".join(S(rd(x + a * s, y - b * s, 22 * s, 22 * s, 2), "#F7C948") + ln(f"M{f(x+a*s+11*s)} {f(y-b*s)}v{f(22*s)}", 2) for a, b in [(-46, 80), (24, 80)]) + S(f"M{f(x-14*s)} {f(y)}V{f(y-36*s)}Q{f(x)} {f(y-48*s)} {f(x+14*s)} {f(y-36*s)}V{f(y)}Z", "#3A2E28")
    return o + ln(f"M{f(x-40*s)} {f(y-100*s)}l{f(10*s)} {f(16*s)}l{f(-6*s)} {f(10*s)}", 2, B)


def arm_bump(x, y):
    return S(f"M{x-90} {y-12}H{x+40}Q{x+60} {y-12} {x+60} {y}Q{x+60} {y+12} {x+40} {y+12}H{x-90}Z", "#FFE3C8") + S(cd(x + 10, y - 4, 7), "#F28DA0", 1.5)


# ---- 動物の体 ----
@sc("hump")
def _(): return S(f"M-174 70V40Q0 30 174 40V70Z", "#E8C07D") + camel_(-10, GROUND, 1.5) + point_at(-110, -110, -40, -64)
@sc("mane")
def _(): return S(f"M-174 70V40Q0 30 174 40V70Z", "#E8C07D") + lion_(0, GROUND, 1.5) + point_at(110, -110, 40, -70)
@sc("tusk")
def _(): return S(rd(-174, 30, 348, 40, 0), "#DDEFFF") + walrus_(0, GROUND, 1.6) + point_at(70, -50, -26, 34)
@sc("hoof")
def _(): return S(rd(-174, 40, 348, 30, 0), "#9EC79F") + horse(-30, GROUND, 1.4, "#8B5A3C") + S(rd(-6, 58, 12, 10, 2), "#3A2E28") + point_at(100, 0, 12, 58)
@sc("claw")
def _(): return S("M-174 70V30H174V70Z", "#F4DCA8") + crab_(0, GROUND, 2.4) + point_at(-130, -100, -60, -40)
@sc("paw")
def _(): return S(rd(-174, -131, 348, 201, 0), "#F4EBDD") + kitten_(-20, GROUND, 2.6) + S(ed(36, 50, 10, 8), "#F4A6BD") + point_at(120, -30, 52, 40)
@sc("beak")
def _(): return tree(-120, -10, 1.4) + branch_(-110, 40, -10) + bird2_(0, -10, 2, "#3D6AE0", "#F2A541", 0, 0, 14) + ln("M58 -50q8 8 0 16", 4, "#F28DA0") + point_at(120, -110, 64, -60)
@sc("fin")
def _(): return S(rd(-174, -40, 348, 110, 0), "#3E7DD1") + S("M-20 -40L20 -110L40 -40Z", "#8C939F") + ln("M-80 -40q20 -8 40 0M60 -40q20 -8 40 0", 3, "#FFFFFF") + point_at(-110, -110, 0, -80)
@sc("antler")
def _(): return S(rd(-174, 40, 348, 30, 0), "#9EC79F") + deer_(20, GROUND, 1.5) + ln("M-30 -62L-46 -96M-38 -80L-56 -84M-20 -62L-6 -96M-12 -80L6 -82", 5, "#8B5A3C") + point_at(100, -100, 0, -90)
@sc("horn")
def _(): return S(f"M-174 70V40Q0 30 174 40V70Z", "#E8C07D") + rhino_(-20, GROUND, 1.5) + point_at(120, -100, 70, -50)
@sc("whisker")
def _(): return S(cd(0, -10, 70), "#F0A35E") + S("M-60 -50L-50 -110L-20 -70Z", "#F0A35E") + S("M60 -50L50 -110L20 -70Z", "#F0A35E") + S(cd(0, -10, 70), "#F0A35E") + dot(-24, -24, 6) + dot(24, -24, 6) + S("M-8 0H8L0 10Z", "#F4A6BD", 2) + "".join(ln(f"M{sx * 30} {y}L{sx * 130} {y + d}", 3, "#FFFFFF") + ln(f"M{sx * 30} {y}L{sx * 130} {y + d}", 1.2, B) for sx in (-1, 1) for y, d in [(4, -14), (12, 0), (20, 16)])
@sc("tail")
def _(): return S(rd(-174, 40, 348, 30, 0), "#9EC79F") + dog_(10, GROUND, 1.8) + "".join(ln(f"M{x} {y}q-8 -4 -10 -14", 3, O) for x, y in [(-70, -40), (-60, -60)])
@sc("trunk")
def _(): return S(rd(-174, 40, 348, 30, 0), "#C9A06B") + elephant_(-30, GROUND, 1.5) + "".join(drop(x, y, 5, "#9CC8F0") for x, y in [(60, -90), (80, -100), (100, -84), (90, -70)])
@sc("fang")
def _(): return S(rd(-174, 40, 348, 30, 0), "#C9A06B") + cobra_(0, GROUND, 1.5) + S("M-6 -66l2 8l2 -8Z", "#FFFFFF", 1.5) + S("M2 -66l2 8l2 -8Z", "#FFFFFF", 1.5) + point_at(100, -110, 10, -62)
@sc("pouch")
def _(): return S(f"M-174 70V40Q0 30 174 40V70Z", "#E8C07D") + kangaroo_(0, GROUND, 1.6) + point_at(110, -40, 8, 20)
@sc("tentacle")
def _(): return seabed() + octopus_(0, 10, 1.7) + point_at(-130, -110, -56, 40)
@sc("snout")
def _(): return S(rd(-174, 40, 348, 30, 0), "#8B5A3C") + pig(-20, GROUND, 2) + "".join(S(blob(x, 64, 6, random.Random(x), .4), "#6B4528", 1.5) for x in (70, 90)) + point_at(120, -80, 76, -30)
# ---- すみか・むれ ----
@sc("nest")
def _(): return tree(-130, 0, 1.4) + branch_(-120, 100, 20) + S(ed(20, 14, 50, 16), "#B5794A") + "".join(ln(f"M{x} 10l14 8", 2, "#8B5A3C") for x in range(-24, 60, 12)) + "".join(egg(x, 4, .9) for x in (0, 20, 40))
@sc("web")
def _(): return S(rd(-174, -131, 348, 201, 0), "#33305A") + ln("M-120 -131V70M120 -131V70", 6, "#8B5A3C") + web_(0, -30, 110) + spider_(30, -50, 1.6)
@sc("flock")
def _(): return "".join(ln(f"M{x} {y}q8 -8 16 0q8 -8 16 0", 3) for x, y in [(-120, -100), (-90, -80), (-60, -60), (-30, -40), (-90, -40), (-60, -20), (-120, -60)]) + arrow(40, -60, 120, -60, O, 4) + S(rd(-174, 50, 348, 20, 0), "#9EC79F")
@sc("swarm")
def _(): return tree(0, 20, 2) + "".join(bee_(x, y, .6) for x, y in [(-100, -90), (-80, -110), (-120, -60), (90, -100), (110, -70), (70, -120), (130, -40), (-130, -20), (100, -20)])
@sc("hive")
def _(): return S(rd(-174, 40, 348, 30, 0), "#9EC79F") + "".join(S(rd(-40, 50 - 30 * (i + 1), 80, 28, 2), "#F2C14E") for i in range(3)) + S(rd(-48, -52, 96, 14, 2), "#E8B23A") + S(rd(-10, 40, 20, 6, 1), "#3A2E28") + "".join(bee_(x, y, .5) for x, y in [(30, 30), (60, 10), (80, -30)]) + ln("M-40 70V50M40 70V50", 4, "#8B5A3C")
# ---- けもの ----
@sc("skunk")
def _(): return S(rd(-174, 40, 348, 30, 0), "#9EC79F") + S("M-30 30Q-90 0 -60 -70Q-30 -90 -20 -40Z", "#2E2A3C") + ln("M-34 16Q-66 -10 -56 -60", 6, "#FFFFFF") + beast_(10, GROUND, 1.3, "#2E2A3C", 14, 34, 16, 13, "round", False) + ln("M-30 24Q10 6 50 14", 6, "#FFFFFF")
@sc("armadillo")
def _(): return S(rd(-174, 40, 348, 30, 0), "#C9A06B") + armadillo_(-50, GROUND, 1.6) + S(cd(90, 46, 24), "#B5A28E") + "".join(ln(f"M{90 + a} 24Q{90 + a * 1.3} 46 {90 + a} 68", 2, "#8C7A6A") for a in (-10, 0, 10)) + arrow(20, 30, 54, 30, O, 3)
@sc("platypus")
def _(): return pond(0, 50, 174, 24) + platypus_(0, 52, 1.6)
@sc("bison")
def _(): return S(rd(-174, 30, 348, 40, 0), "#FFFFFF") + bison_(-20, GROUND, 1.5) + "".join(snowflake(x, y, 6) for x, y in [(-130, -100), (110, -110), (140, -50)])
@sc("yak")
def _(): return S("M-174 70V20L-80 -40L0 10L90 -60L174 10V70Z", "#DDEFFF") + S(rd(-174, 40, 348, 30, 0), "#9EC79F") + yak_(-20, GROUND, 1.5)
@sc("alpaca")
def _(): return S(rd(-174, 40, 348, 30, 0), "#9EC79F") + alpaca_(-10, GROUND, 1.4)
@sc("lynx")
def _(): return S(rd(-174, 40, 348, 30, 0), "#FFFFFF") + tree(-130, -10, 1.3) + lynx_(0, GROUND, 1.6)
@sc("leopard")
def _(): return tree(0, 40, 2.6) + leopard_(0, -40, 1.1) + S(rd(-174, 56, 348, 14, 0), "#C9A06B")
@sc("gazelle")
def _(): return S(f"M-174 70V40Q0 30 174 40V70Z", "#E8C07D") + gazelle_(0, GROUND, 1.5) + lines_fast(-140, 0, 3)
@sc("warthog")
def _(): return S(f"M-174 70V40Q0 30 174 40V70Z", "#E8C07D") + warthog_(-10, GROUND, 1.6)
@sc("baboon")
def _(): return S(rd(-174, 40, 348, 30, 0), "#C9A06B") + rock2_(0, 50, 160, 50) + baboon_(0, 10, 1.4)
@sc("lemur")
def _(): return tree(60, 40, 2) + branch_(-120, 80, 20) + lemur_(30, 20, 1.5)
@sc("orangutan")
def _(): return ln("M-174 -110Q0 -90 174 -120", 9, "#8B5A3C") + S(blob(-140, -120, 30, random.Random(3), .2), "#4CAF7A") + S(blob(150, -126, 30, random.Random(5), .2), "#4CAF7A") + ape_(-20, -102, 1.4)
@sc("chimpanzee")
def _(): return S(rd(-174, 40, 348, 30, 0), "#9EC79F") + monkey_(0, GROUND, 1.8).replace("#A86B42", "#3A2E28").replace("#8B5A3C", "#3A2E28") + banana(30, -50, 1.2, -30)
@sc("anteater")
def _(): return S(rd(-174, 40, 348, 30, 0), "#C9A06B") + anteater_(-20, GROUND, 1.4) + "".join(ant_(x, 60, .6) for x in (110, 130, 150))
@sc("wombat")
def _(): return S(rd(-174, 30, 348, 40, 0), "#8B6A4A") + S(ed(80, 50, 40, 14), "#3A2E28") + wombat_(-20, GROUND, 1.5) + "".join(S(cd(x, y, 4), "#8B6A4A", 1.5) for x, y in [(110, 20), (124, 10), (136, 24)])
@sc("opossum")
def _(): return ln("M-174 -100Q0 -80 174 -110", 9, "#8B5A3C") + opossum_(0, -90, 1.5)
@sc("badger")
def _(): return S(rd(-174, 40, 348, 30, 0), "#9EC79F") + S(ed(120, 60, 40, 16), "#3A2E28") + badger_(-30, GROUND, 1.6)
@sc("weasel")
def _(): return S(rd(-174, 40, 348, 30, 0), "#FFFFFF") + weasel_(0, GROUND, 1.6)
@sc("ferret")
def _(): return S(rd(-174, -131, 348, 201, 0), "#F4EBDD") + S(rd(-160, 10, 200, 50, 25), "#7FA7D9") + S(ed(40, 35, 10, 25), "#5A7FB8") + weasel_(80, 50, 1.2, "#F4EBDD", True)
# ---- とり ----
@sc("vulture")
def _(): return S(f"M-174 70V40Q0 30 174 40V70Z", "#E8C07D") + deadtree_(0, GROUND, 1.2) + vulture_(40, -48, 1.6)
@sc("heron")
def _(): return pond(0, 50, 174, 26) + bird2_(0, 56, 2, "#C9CED8", "#F2C14E", 30, 26, 16, lc="#5A6178") + "".join(reed_(x, 60, .8) for x in (-140, -120, 130))
@sc("kingfisher")
def _(): return pond(0, 50, 174, 26) + branch_(-140, 40, -40) + bird2_(-20, -40, 2, "#3D9AE0", "#3A2E28", 0, 0, 16, wing="#2F7FC0") + S(ed(-20, -48, 14, 8), "#F08A3C", 0) + fish(50, -60, .6, "#C9CED8")
@sc("canary")
def _(): return S(rd(-174, -131, 348, 201, 0), "#F4EBDD") + cage2_(0, 50, 1.6) + bird2_(0, 0, 1.2, Y, "#F08A3C", 0, 0, 8) + note(70, -80, .8, B) + note(100, -60, .8, B)
@sc("cockatoo")
def _(): return branch_(-140, 140, 40) + bird2_(0, 40, 2.4, "#FFFFFF", "#3A4256", 0, 0, 10) + "".join(S(f"M{36 + a} -30l{-6 + a * .2} -26l8 22Z", Y, 1.5) for a in (-6, 0, 6))
@sc("emu")
def _(): return S(f"M-174 70V40Q0 30 174 40V70Z", "#E8C07D") + emu_(0, GROUND, 1.4)
@sc("albatross")
def _(): return sea(-174, 174, 40) + albatross_(0, -40, 1.6) + cloud(-120, -100, .7, "#FFFFFF")
# ---- うみ ----
@sc("stingray")
def _(): return seabed() + stingray_(20, 20, 1.6)
@sc("swordfish")
def _(): return S(rd(-174, -131, 348, 201, 0), "#3E7DD1") + swordfish_(-30, -10, 1.6)
@sc("piranha")
def _(): return S(rd(-174, -131, 348, 201, 0), "#5E8A6A") + piranha_(-20, -10, 2.6)
@sc("catfish")
def _(): return seabed("#5E8A6A") + catfish_(-20, 10, 2)
@sc("salmon")
def _(): return waterfall_(-174, 0) + S(rd(0, 30, 174, 40, 0), "#5EA4C9") + f'<g transform="rotate(-40 20 -20)">' + fish2_(20, -20, 1.6, "#F28D7A", 30, 11, 12) + "</g>" + "".join(drop(x, y, 4, "#9CC8F0") for x, y in [(60, 0), (70, 20), (40, 24)])
@sc("tuna")
def _(): return S(rd(-174, -131, 348, 201, 0), "#2A5E9E") + fish2_(0, -10, 2.4, "#3A4E8A", 44, 18, 18) + ln("M-90 -10H80", 2, "#C9CED8") + lines_fast(-160, -20, 3)
@sc("sardine")
def _(): return S(rd(-174, -131, 348, 201, 0), "#3E7DD1") + "".join(fish2_(x, y, .9, "#C9CED8", 22, 6, 7, False) for x, y in [(-100, -80), (-60, -90), (-20, -70), (20, -80), (-80, -40), (-40, -50), (0, -30), (40, -40), (-60, -10), (-20, 0), (20, 10), (60, -10)])
@sc("mussel")
def _(): return S(rd(-174, 20, 348, 50, 0), "#3E7DD1") + rock2_(0, 70, 240, 120) + "".join(mussel_(x, y, 1.6, r) for x, y, r in [(-60, 20, -20), (-30, 10, 10), (0, 20, -10), (30, 6, 20), (60, 24, 0)])
@sc("scallop")
def _(): return S("M-174 70V30H174V70Z", "#F4DCA8") + sea(-174, 174, 0) + scallop_(0, 64, 1.6) + fig(-110, GROUND, 1, "point", pick(Y, P), "smile", pick(O, B), kid=True)
@sc("barnacle")
def _(): return S(rd(-174, 0, 348, 70, 0), "#3E7DD1") + S("M-140 -20H140L110 50H-110Z", "#C68B59") + "".join(barnacle_(x, y, 1.4) for x, y in [(-80, 40), (-60, 44), (-40, 38), (-20, 46), (20, 40), (50, 44), (80, 38)])
@sc("coral")
def _(): return seabed() + coral_(-40, 60, 1.6) + coral_(60, 60, 1.2, "#B06AD8") + fish(10, -40, .8, Y) + fish(-100, -80, .7, O)
@sc("anemone")
def _(): return seabed() + anemone_(0, 56, 2.4) + clownfish_(10, -40, 1.6)
# ---- はちゅう類 ----
@sc("iguana")
def _(): return sun_(120, -100, 20) + rock2_(0, 60, 260, 50, "#C9A06B") + lizard2_(0, 12, 2.2, "#6FBF73", None, True)
@sc("gecko")
def _(): return S(rd(-174, -131, 348, 201, 0), "#33305A") + window_(0, 50, 200, 170) + f'<g transform="rotate(-70 0 -30)">' + lizard2_(0, -30, 1.4, "#C9B88A", "#8B6A3A") + "</g>"
@sc("salamander")
def _(): return S(rd(-174, 30, 348, 40, 0), "#6B5236") + log_(0, 0, 1.6) + lizard2_(-10, 66, 1.6, "#F08A3C", "#3A2E28")
@sc("cobra")
def _(): return S(f"M-174 70V40Q0 30 174 40V70Z", "#E8C07D") + cobra_(10, GROUND, 1.5)
# ---- むし ----
@sc("scorpion")
def _(): return S(f"M-174 70V40Q0 30 174 40V70Z", "#E8C07D") + scorpion_(0, 60, 2.2)
@sc("centipede")
def _(): return S(rd(-174, 30, 348, 40, 0), "#8B6A4A") + centipede_(0, 60, 1.8)
@sc("termite")
def _(): return wood_(0, 60, 260, 80) + "".join(S(ed(x, y, 8, 6), "#C9A06B", 1.5) for x, y in [(-60, 20), (10, 30), (70, 14)]) + "".join(bug2_(x, y, .9, "#F4EBDD", None, True) for x, y in [(-90, -30), (-30, -26), (40, -34), (100, -28)])
@sc("cricket")
def _(): return S(rd(-174, 40, 348, 30, 0), "#7BC67E") + grasshopper_(0, 40, 3).replace("#7BC67E", "#5A4A3A").replace("#4E9A5A", "#3A2E28") + "".join(note(x, y, .7, B) for x, y in [(90, -70), (120, -40)])
@sc("cicada")
def _(): return ln("M0 70V-131", 40, "#8B5A3C") + f'<g transform="rotate(-90 20 -30)">' + cicada_(20, -30, 2.4) + "</g>" + "".join(ln(f"M{x} {y}l{dx} {dy}", 3, O) for x, y, dx, dy in [(60, -90, 12, -8), (70, -70, 14, 0), (60, -50, 12, 8)])
@sc("flea")
def _(): return S(rd(-174, 40, 348, 30, 0), "#F4EBDD") + dog_(-40, GROUND, 1.5) + "".join(ln(f"M{x} {y}l4 -6", 2, O) for x, y in [(-80, -30), (-70, -40)]) + magnifier_(80, -50, 1.4, bug2_(80, -50, 1.1, "#6B4528", None, False))
@sc("wasp")
def _(): return S(rd(-174, 40, 348, 30, 0), "#C68B59") + glass_(-40, 50, 1.6, "#F2A541") + wasp_(40, -40, 2.2)
@sc("bumblebee")
def _(): return S(rd(-174, 40, 348, 30, 0), "#9EC79F") + ln("M0 50V-20", 4, G) + "".join(S(ed(18 * math.cos(math.radians(a)), -40 + 18 * math.sin(math.radians(a)), 14, 9), "#B06AD8", 2) for a in range(0, 360, 60)) + S(cd(0, -40, 10), Y) + bumble_(4, -62, 1.8)
@sc("slug")
def _(): return S(blob(0, 20, 110, random.Random(6), .1), "#4CAF7A") + ln("M-110 20H110", 2, "#3E8E4E") + slug_(0, 10, 2.2)
@sc("mantis")
def _(): return S(rd(-174, 40, 348, 30, 0), "#9EC79F") + ln("M-100 50L60 -60", 5, "#6B8E23") + mantis_(-10, 20, 2.2)
# ---- 動作 ----
@sc("sting")
def _(): return arm_bump(0, 20) + bee_(40, -40, 1.4) + "".join(ln(f"M{x} {y}l{dx} {dy}", 2.5, RED) for x, y, dx, dy in [(-4, 0, -6, -8), (24, 0, 6, -8)])
@sc("squawk")
def _(): return branch_(-150, 150, 60) + parrot_(0, 0, 2.2) + "".join(ln(f"M{x} {y}l{dx} {dy}", 4, O) for x, y, dx, dy in [(-50, -70, -16, -10), (-56, -50, -18, 0), (-50, -30, -16, 10)])
@sc("coil")
def _(): return S(rd(-174, 40, 348, 30, 0), "#9EC79F") + ln("M-150 -40H150", 14, "#8B5A3C") + "".join(f'<ellipse cx="{x}" cy="-40" rx="10" ry="16" fill="none" stroke="#3E8E4E" stroke-width="10"/>' for x in (-40, -14, 12)) + S(ed(36, -58, 14, 9), "#6FBF73") + dot(40, -60, 2) + ln("M50 -56l8 0", 1.5, RED)
@sc("migrate")
def _(): return S("M-174 70V40Q0 30 174 40V70Z", "#9EC79F") + "".join(ln(f"M{x} {y}q8 -8 16 0q8 -8 16 0", 3) for x, y in [(40, -60), (10, -40), (-20, -20), (10, -80), (-20, -100)]) + arrow(70, -10, 140, 20, O, 4) + sun_(130, -100, 16) + "".join(snowflake(x, y, 6) for x, y in [(-150, -110), (-120, -80)])
@sc("preen")
def _(): return pond(0, 50, 174, 30) + swan_(0, 46, 1.6) + "".join(ln(f"M{x} {y}l6 -6", 2, "#9AA1B0") for x, y in [(-20, -20), (-10, -30)])
@sc("burrow")
def _(): return S(rd(-174, -20, 348, 90, 0), "#8B6A4A") + S(rd(-174, -60, 348, 40, 0), "#9EC79F") + ln("M-170 -10Q-80 40 20 30", 26, "#5E4530") + mole_(40, 40, 1.4)
# ---- ようす ----
@sc("venomous")
def _(): return S(rd(-174, 40, 348, 30, 0), "#9EC79F") + cobra_(-30, GROUND, 1.3) + "".join(drop(x, y, 5, "#7FD98A") for x, y in [(-20, -60), (-14, -40)]) + S(rd(60, -40, 80, 70, 6), "#F7C948") + S("M100 -30L80 0H120Z", RED, 2)
@sc("nocturnal")
def _(): return S(rd(-174, -131, 348, 201, 0), NIGHT) + crescent(-120, -90, 1) + "".join(star(x, y, 4, Y, 1.5) for x, y in [(80, -110), (130, -80), (-40, -110)]) + branch_(-100, 140, 30) + owl_(20, 30, 1.6)
@sc("harmless")
def _(): return S(ed(0, 30, 80, 30), "#FFE3C8") + spider_(0, 10, 2) + fig(-130, GROUND, .9, "stand", pick(G, Y), "smile", kid=True)
@sc("endangered")
def _(): return S(rd(-174, 40, 348, 30, 0), "#9EC79F") + "".join(ln(f"M{x} 60V-90", 6, "#6B8E23") for x in (-150, -120, 130, 150)) + panda_(0, GROUND, 1.8)
@sc("extinct")
def _(): return S(f"M-174 70V40Q0 30 174 40V70Z", "#E8C07D") + dino_(-30, GROUND, 1.6, "#9AA1B0")
@sc("cuddly")
def _(): return fig(0, GROUND, 1.3, "hold", pick(P, Y), "smile", pick(O, B), kid=True) + put("dog", 30, -10, .5) + "".join(S(f"M{x} {y}c-6 -8 -18 0 0 12c18 -12 6 -20 0 -12Z", RED, 2) for x, y in [(70, -90), (100, -70)])
# ---- その他 ----
@sc("jet ski")
def _(): return S(rd(-174, 20, 348, 50, 0), "#3E7DD1") + jetski_(0, 40, 1.5) + fig(-10, 10, .8, "hold", "#F08A3C", "smile") + "".join(drop(x, y, 4, "#FFFFFF") for x, y in [(-100, 20), (-90, 0), (-110, 6)])
@sc("chariot")
def _(): return S(f"M-174 70V40Q0 30 174 40V70Z", "#E8C07D") + horse(90, GROUND, 1.1, "#FFFFFF") + horse(110, GROUND, 1.1, "#C9CED8") + chariot_(-50, GROUND, 1.2) + fig(-56, 0, .8, "hold", RED, "smile")
@sc("glider")
def _(): return cloud(-110, -90, .9, "#FFFFFF") + cloud(110, 20, .7, "#FFFFFF") + glider_(0, -40, 1.3) + S("M-174 70V40Q-60 10 40 40T174 30V70Z", "#9EC79F")
@sc("speedboat")
def _(): return S(rd(-174, 10, 348, 60, 0), "#5EA4C9") + speedboat_(30, 30, 1.4) + ln("M-160 30q30 -10 60 0t60 0", 3, "#FFFFFF") + lines_fast(-140, 0, 3)
@sc("ringmaster")
def _(): return S("M-174 -131L0 -60L174 -131Z", RED) + S("M-174 -131L-100 -131L0 -60Z", "#FFFFFF") + S(rd(-174, 40, 348, 30, 0), "#C9A06B") + fig(0, GROUND, 1.3, "wave", RED, "smile") + tophat_(0, -42, 1)
@sc("stilts")
def _(): return S(rd(-174, 56, 348, 14, 0), "#C9CED8") + stilts_(0, GROUND, 1) + fig(0, -40, .8, "hold", pick(G, Y), "smile", kid=True)
@sc("ogre")
def _(): return S(rd(-174, -131, 348, 201, 0), "#6B6358") + S("M-174 70V-40Q-60 -120 40 -60Q120 -20 174 -60V70Z", "#3A342E") + ogre_(0, GROUND, 1.5)
@sc("troll")
def _(): return S(rd(-174, 30, 348, 40, 0), "#5EA4C9") + bridge2_(0, 10, 348, 60) + troll_(0, 66, .8)
@sc("scepter")
def _(): return fig(-20, GROUND, 1.3, "hold", "#9C3AD8", "smile", Y) + S("M-38 0H-2L10 70H-50Z", "#9C3AD8") + crown_(-20, -44, .7) + scepter_(20, -60, 1, 10)
@sc("goblet")
def _(): return S(rd(-174, -131, 348, 201, 0), "#E8D7B5") + fig(-40, GROUND, 1.3, "hold", RED, "smile", "#8B5A3C") + crown_(-40, -44, .7) + goblet_(4, 8, 1)
@sc("potion")
def _(): return S(rd(-174, -131, 348, 201, 0), NIGHT) + S(rd(-174, 40, 348, 30, 0), "#8B5A3C") + flask_(-20, 50, 1.8) + bubbles_([(-30, -60, 6), (-20, -80, 8), (-10, -100, 5)]) + witch_hat(100, 0, 1.2)
@sc("costume")
def _(): return fig(0, GROUND, 1.4, "wave", "#3A2E28", "smile", "#3A2E28", kid=True) + S("M-22 -70l4 -24l12 16Z", "#3A2E28") + S("M22 -70l-4 -24l-12 16Z", "#3A2E28") + ln("M-14 14q-30 -10 -40 30", 6, "#3A2E28") + "".join(ln(f"M{sx * 12} {y}l{sx * 16} {d}", 1.5, "#FFFFFF") for sx in (-1, 1) for y, d in [(-42, -2), (-38, 2)])
@sc("haunted house")
def _(): return S(rd(-174, -131, 348, 201, 0), NIGHT) + crescent(110, -100, 1) + S(rd(-174, 50, 348, 20, 0), "#3A342E") + haunted_(-20, 56, 1) + ghost_(100, 0, 1.4) + bat_(-120, -90, .8)


# ---------- 追加の100語(24回目)の例文の絵 ----------
def table2_(x, y, w=140, h=60, col="#C68B59"):
    return S(rd(x - w / 2, y - h, w, 12, 3), col) + ln(f"M{f(x-w/2+12)} {f(y-h+12)}V{f(y)}M{f(x+w/2-12)} {f(y-h+12)}V{f(y)}", 6, "#8B5A3C")


def apple2_(x, y, s=1):
    return S(cd(x, y, 12 * s), RED) + ln(f"M{f(x)} {f(y-12*s)}l{f(2*s)} {f(-6*s)}", 2.5, "#5E3B22") + S(ed(x + 6 * s, y - 15 * s, 5 * s, 3 * s), G, 1.5)


def book2_(x, y, s=1, col=BLUE, thick=6):
    return S(rd(x - 24 * s, y - thick * s, 48 * s, thick * s, 2), "#F4EBDD") + S(rd(x - 26 * s, y - thick * s - 4 * s, 52 * s, 5 * s, 2), col) + S(rd(x - 26 * s, y, 52 * s, 4 * s, 2), col)


def cat2_(x, y, s=1, col="#F0A35E"):
    return kitten_(x, y, s, col)


def box2_(x, y, w=70, h=50, col="#C68B59"):
    return S(rd(x - w / 2, y - h, w, h, 2), col) + ln(f"M{f(x-w/2)} {f(y-h+12)}H{f(x+w/2)}", 2, "#A86E3A")


def pool_(x, y, w=260):
    return S(rd(x - w / 2, y - 40, w, 40, 4), "#5EB4E8") + ln(f"M{f(x-w/2+10)} {f(y-30)}q14 -6 28 0t28 0t28 0t28 0", 2, "#FFFFFF")


def tunnel_(x, y, s=1):
    return S(f"M{f(x-80*s)} {f(y)}V{f(y-60*s)}Q{f(x)} {f(y-150*s)} {f(x+80*s)} {f(y-60*s)}V{f(y)}Z", "#9AA1B0") + S(f"M{f(x-44*s)} {f(y)}V{f(y-50*s)}Q{f(x)} {f(y-100*s)} {f(x+44*s)} {f(y-50*s)}V{f(y)}Z", "#3A342E")


def train2_(x, y, s=1, col="#3D6AE0", n=2):
    o = ""
    for i in range(n):
        cx = x - i * 74 * s
        o += S(rd(cx - 34 * s, y - 46 * s, 68 * s, 36 * s, 8), col) + "".join(S(rd(cx + d * s, y - 40 * s, 14 * s, 12 * s, 2), "#9CC8F0", 1.5) for d in (-24, -4, 16)) + wheels_(cx, y, (-18, 18), 8, s)
    return o


def crosswalk_(y=40):
    return S(f"M-174 {y-20}H174V{y+30}H-174Z", "#5A6178") + "".join(S(rd(x, y - 16, 24, 42, 1), "#FFFFFF", 0) for x in range(-150, 160, 44))


def bench2_(x, y, s=1):
    return S(rd(x - 40 * s, y - 24 * s, 80 * s, 8 * s, 2), "#C68B59") + ln(f"M{f(x-32*s)} {f(y-16*s)}V{f(y)}M{f(x+32*s)} {f(y-16*s)}V{f(y)}", 5, "#8B5A3C") + S(rd(x - 40 * s, y - 44 * s, 80 * s, 8 * s, 2), "#C68B59")


def rainbow_(x, y, r=120):
    cols = ["#E5484D", "#F08A3C", "#F7C948", "#4CAF7A", "#3D9AE0", "#3D3A8C", "#9C6ADE"]
    return "".join(f'<path d="M{f(x-r+i*9)} {f(y)}A{f(r-i*9)} {f(r-i*9)} 0 0 1 {f(x+r-i*9)} {f(y)}" fill="none" stroke="{c}" stroke-width="9"/>' for i, c in enumerate(cols))


def cal12_(x, y, s=1):
    o = S(rd(x - 90 * s, y - 120 * s, 180 * s, 140 * s, 4), "#FFFFFF") + S(rd(x - 90 * s, y - 120 * s, 180 * s, 18 * s, 4), RED)
    cols = [P, "#F4A6BD", "#7BC67E", G, "#5EB4E8", "#3D9AE0", Y, O, "#F08A3C", "#C68B59", "#9AA1B0", "#DDEFFF"]
    for i in range(12):
        cx, cy = x - 78 * s + (i % 4) * 42 * s, y - 94 * s + (i // 4) * 36 * s
        o += S(rd(cx, cy, 36 * s, 30 * s, 2), cols[i], 1.5)
    return o + ln(f"M{f(x-50*s)} {f(y-128*s)}v14M{f(x+50*s)} {f(y-128*s)}v14", 4, "#3A4256")


def clock2_(x, y, r=40, h=-90, m=-90):
    o = f'<circle cx="{f(x)}" cy="{f(y)}" r="{f(r)}" fill="#FFFFFF" stroke="{B}" stroke-width="4"/>'
    o += "".join(dot(x + (r - 7) * math.cos(math.radians(a)), y + (r - 7) * math.sin(math.radians(a)), 2) for a in range(0, 360, 30))
    return o + ln(f"M{f(x)} {f(y)}l{f(r*.5*math.cos(math.radians(h)))} {f(r*.5*math.sin(math.radians(h)))}", 5) + ln(f"M{f(x)} {f(y)}l{f(r*.8*math.cos(math.radians(m)))} {f(r*.8*math.sin(math.radians(m)))}", 3) + dot(x, y, 3)


def podium_(x, y, s=1):
    return S(rd(x - 30 * s, y - 70 * s, 60 * s, 70 * s, 2), "#E8C24A") + S(rd(x - 90 * s, y - 50 * s, 60 * s, 50 * s, 2), "#C9CED8") + S(rd(x + 30 * s, y - 34 * s, 60 * s, 34 * s, 2), "#D9A066")


def medal_(x, y, col):
    return ln(f"M{x-6} {y-16}L{x} {y}L{x+6} {y-16}", 3, "#3D6AE0") + S(cd(x, y + 6, 8), col, 2)


def ball2_(x, y, r=12, kind="soccer"):
    if kind == "soccer":
        return f'<circle cx="{f(x)}" cy="{f(y)}" r="{f(r)}" fill="#FFFFFF" stroke="{B}" stroke-width="2.5"/>' + S(f"M{f(x)} {f(y-r*.4)}l{f(r*.38)} {f(r*.28)}l{f(-r*.15)} {f(r*.45)}h{f(-r*.46)}l{f(-r*.15)} {f(-r*.45)}Z", B, 0)
    if kind == "basket":
        return S(cd(x, y, r), "#F08A3C", 2.5) + ln(f"M{f(x-r)} {f(y)}H{f(x+r)}M{f(x)} {f(y-r)}V{f(y+r)}", 1.5) + ln(f"M{f(x-r*.7)} {f(y-r*.7)}Q{f(x-r*.2)} {f(y)} {f(x-r*.7)} {f(y+r*.7)}M{f(x+r*.7)} {f(y-r*.7)}Q{f(x+r*.2)} {f(y)} {f(x+r*.7)} {f(y+r*.7)}", 1.5)
    if kind == "tennis":
        return S(cd(x, y, r), "#D9E85A", 2) + ln(f"M{f(x-r*.8)} {f(y-r*.5)}Q{f(x)} {f(y)} {f(x-r*.8)} {f(y+r*.5)}M{f(x+r*.8)} {f(y-r*.5)}Q{f(x)} {f(y)} {f(x+r*.8)} {f(y+r*.5)}", 1.5, "#FFFFFF")
    if kind == "volley":
        return f'<circle cx="{f(x)}" cy="{f(y)}" r="{f(r)}" fill="#FFFFFF" stroke="{B}" stroke-width="2.5"/>' + ln(f"M{f(x)} {f(y)}L{f(x)} {f(y-r)}M{f(x)} {f(y)}L{f(x-r*.85)} {f(y+r*.5)}M{f(x)} {f(y)}L{f(x+r*.85)} {f(y+r*.5)}", 1.5, "#3D6AE0")
    return f'<circle cx="{f(x)}" cy="{f(y)}" r="{f(r)}" fill="#FFFFFF" stroke="{B}" stroke-width="2.5"/>' + ln(f"M{f(x-r*.6)} {f(y-r*.7)}Q{f(x-r*.2)} {f(y)} {f(x-r*.6)} {f(y+r*.7)}M{f(x+r*.6)} {f(y-r*.7)}Q{f(x+r*.2)} {f(y)} {f(x+r*.6)} {f(y+r*.7)}", 1.5, RED)


def bat2_(x, y, s=1, rot=0):
    return f'<g transform="rotate({rot} {f(x)} {f(y)})">' + S(f"M{f(x-3*s)} {f(y)}L{f(x-6*s)} {f(y-60*s)}Q{f(x)} {f(y-66*s)} {f(x+6*s)} {f(y-60*s)}L{f(x+3*s)} {f(y)}Z", "#D9A066") + "</g>"


def racket_(x, y, s=1, rot=0):
    return f'<g transform="rotate({rot} {f(x)} {f(y)})">' + ln(f"M{f(x)} {f(y)}V{f(y+30*s)}", 4, "#3A4256") + f'<ellipse cx="{f(x)}" cy="{f(y-16*s)}" rx="{f(13*s)}" ry="{f(17*s)}" fill="#FFFFFF" fill-opacity=".5" stroke="{RED}" stroke-width="4"/>' + "</g>"


def hoop_(x, y, s=1):
    return ln(f"M{f(x)} {f(y)}V{f(y-150*s)}", 6, "#5A6178") + S(rd(x - 40 * s, y - 180 * s, 50 * s, 40 * s, 2), "#FFFFFF") + ln(f"M{f(x-40*s)} {f(y-140*s)}h-26", 4, RED) + ln(f"M{f(x-66*s)} {f(y-140*s)}l6 20h14l6 -20", 1.5, "#9AA1B0")


def goalnet_(x, y, s=1):
    return ln(f"M{f(x)} {f(y)}V{f(y-70*s)}H{f(x+60*s)}V{f(y)}", 5, "#FFFFFF") + ln(f"M{f(x)} {f(y)}V{f(y-70*s)}H{f(x+60*s)}V{f(y)}", 1.5, B) + "".join(ln(f"M{f(x+i*10*s)} {f(y-70*s)}V{f(y)}", 1, "#C9CED8") for i in range(1, 6))


def board2_(x, y, w=200, h=90, col="#2F5D4A"):
    return S(rd(x - w / 2 - 5, y - 5, w + 10, h + 10, 3), "#B5794A") + S(rd(x - w / 2, y, w, h, 2), col)


def desk2_(x, y, s=1):
    return S(rd(x - 30 * s, y - 40 * s, 60 * s, 8 * s, 2), "#C68B59") + ln(f"M{f(x-24*s)} {f(y-32*s)}V{f(y)}M{f(x+24*s)} {f(y-32*s)}V{f(y)}", 4, "#8B5A3C")


def flask2_(x, y, s=1, col="#7FD98A"):
    return S(f"M{f(x-5*s)} {f(y-36*s)}V{f(y-24*s)}L{f(x-18*s)} {f(y)}H{f(x+18*s)}L{f(x+5*s)} {f(y-24*s)}V{f(y-36*s)}Z", "#EAF6FF") + S(f"M{f(x-12*s)} {f(y-12*s)}L{f(x-18*s)} {f(y)}H{f(x+18*s)}L{f(x+12*s)} {f(y-12*s)}Z", col, 1.5)


def pyramid_(x, y, s=1):
    return S(f"M{f(x-60*s)} {f(y)}L{f(x)} {f(y-70*s)}L{f(x+60*s)} {f(y)}Z", "#E8C07D") + ln(f"M{f(x)} {f(y-70*s)}L{f(x+16*s)} {f(y)}", 2, "#C9A06B")


def bubble2_(x, y, w=60, h=40, tail=-1):
    return S(f"M{f(x-w/2)} {f(y-h/2)}H{f(x+w/2)}V{f(y+h/2)}H{f(x+tail*6)}l{f(tail*10)} 12l{f(-tail*2)} -12H{f(x-w/2)}Z", "#FFFFFF")


def laptop_(x, y, s=1, screen=""):
    return S(rd(x - 40 * s, y - 60 * s, 80 * s, 54 * s, 4), "#3A4256") + S(rd(x - 34 * s, y - 54 * s, 68 * s, 42 * s, 2), "#DDEFFF", 2) + S(f"M{f(x-50*s)} {f(y-6*s)}H{f(x+50*s)}L{f(x+44*s)} {f(y+2*s)}H{f(x-44*s)}Z", "#9AA1B0") + screen


def envelope2_(x, y, s=1):
    return S(rd(x - 16 * s, y - 10 * s, 32 * s, 20 * s, 2), "#FFFFFF", 2) + ln(f"M{f(x-16*s)} {f(y-10*s)}L{f(x)} {f(y+2*s)}L{f(x+16*s)} {f(y-10*s)}", 2)


def globe2_(x, y, r=16):
    return S(cd(x, y, r), "#5EB4E8", 2) + S(blob(x - 4, y - 2, r * .5, random.Random(2), .3), "#7BC67E", 1.5) + S(blob(x + 7, y + 6, r * .3, random.Random(5), .3), "#7BC67E", 1.5)


def tvset_(x, y, s=1, screen=""):
    return S(rd(x - 50 * s, y - 70 * s, 100 * s, 64 * s, 6), "#3A4256") + S(rd(x - 44 * s, y - 64 * s, 88 * s, 52 * s, 3), "#9CC8F0", 2) + screen + ln(f"M{f(x-20*s)} {f(y-6*s)}L{f(x-26*s)} {f(y+4*s)}M{f(x+20*s)} {f(y-6*s)}L{f(x+26*s)} {f(y+4*s)}", 3)


def dress_(x, y, s=1, col=RED):
    return S(f"M{f(x-10*s)} {f(y-60*s)}H{f(x+10*s)}L{f(x+14*s)} {f(y-36*s)}L{f(x+30*s)} {f(y)}H{f(x-30*s)}L{f(x-14*s)} {f(y-36*s)}Z", col)


def sweater_big(x, y, s=1, col="#4CAF7A"):
    return S(f"M{f(x-30*s)} {f(y-70*s)}H{f(x+30*s)}L{f(x+56*s)} {f(y-30*s)}L{f(x+44*s)} {f(y-20*s)}L{f(x+30*s)} {f(y-40*s)}V{f(y)}H{f(x-30*s)}V{f(y-40*s)}L{f(x-44*s)} {f(y-20*s)}L{f(x-56*s)} {f(y-30*s)}Z", col) + "".join(ln(f"M{f(x-26*s)} {f(y-k*s)}h{f(52*s)}", 2, "#3E8E4E") for k in (6, 54)) + S(f"M{f(x-10*s)} {f(y-70*s)}Q{f(x)} {f(y-60*s)} {f(x+10*s)} {f(y-70*s)}Z", "#3E8E4E", 2)


def bday_card(x, y, s=1):
    return S(rd(x - 40 * s, y - 56 * s, 80 * s, 56 * s, 3), "#F4A6BD") + cake(x, y - 14 * s, .6 * s) + "".join(S(cd(x + a * s, y - b * s, 3 * s), c, 1) for a, b, c in [(-30, 48, Y), (30, 46, BLUE), (-28, 10, G), (30, 12, RED)])


def tub2_(x, y, s=1):
    return S(f"M{f(x-70*s)} {f(y-50*s)}H{f(x+70*s)}V{f(y-30*s)}Q{f(x+70*s)} {f(y-6*s)} {f(x+50*s)} {f(y-6*s)}H{f(x-50*s)}Q{f(x-70*s)} {f(y-6*s)} {f(x-70*s)} {f(y-30*s)}Z", "#FFFFFF") + ln(f"M{f(x-50*s)} {f(y-6*s)}v6M{f(x+50*s)} {f(y-6*s)}v6", 4)


def stairs_(x, y, n=5, w=40, h=22, dirn=1):
    d = f"M{f(x)} {f(y)}"
    for i in range(n):
        d += f"v{f(-h)}h{f(dirn*w)}"
    d += f"V{f(y)}Z"
    return S(d, "#C68B59")


def elevator_(x, y, s=1):
    return S(rd(x - 50 * s, y - 150 * s, 100 * s, 150 * s, 2), "#C9CED8") + S(rd(x - 40 * s, y - 120 * s, 80 * s, 120 * s, 1), "#9AA1B0") + ln(f"M{f(x)} {f(y-120*s)}V{f(y)}", 3, "#6B7282") + S(rd(x - 16 * s, y - 146 * s, 32 * s, 20 * s, 3), "#3A4256")


def stopsign_(x, y, s=1):
    oct_ = "M" + "L".join(f"{f(x+30*s*math.cos(math.radians(22.5+45*i)))} {f(y-90*s+30*s*math.sin(math.radians(22.5+45*i)))}" for i in range(8)) + "Z"
    return ln(f"M{f(x)} {f(y)}V{f(y-60*s)}", 5, "#9AA1B0") + S(oct_, RED) + S(rd(x - 18 * s, y - 94 * s, 36 * s, 8 * s, 2), "#FFFFFF", 0)


def turnsign_(x, y, s=1):
    return ln(f"M{f(x)} {f(y)}V{f(y-60*s)}", 5, "#9AA1B0") + S(f"M{f(x)} {f(y-110*s)}L{f(x+30*s)} {f(y-80*s)}L{f(x)} {f(y-50*s)}L{f(x-30*s)} {f(y-80*s)}Z", "#3D6AE0") + arrow(x + 10 * s, y - 72 * s, x - 14 * s, y - 72 * s, "#FFFFFF", 3)


def konbini_(x, y, s=1):
    return S(rd(x - 90 * s, y - 100 * s, 180 * s, 100 * s, 2), "#FFFFFF") + S(rd(x - 90 * s, y - 100 * s, 180 * s, 14 * s, 0), G, 2) + S(rd(x - 90 * s, y - 86 * s, 180 * s, 8 * s, 0), O, 2) + S(rd(x - 80 * s, y - 66 * s, 100 * s, 66 * s, 1), "#CDEBFA", 2) + S(rd(x + 30 * s, y - 66 * s, 46 * s, 66 * s, 1), "#CDEBFA", 2) + "".join(S(rd(x - 74 * s + i * 18 * s, y - 34 * s, 12 * s, 20 * s, 2), c, 1.5) for i, c in enumerate([RED, Y, BLUE, G, P]))


def lantern2_(x, y, s=1, col=RED):
    return ln(f"M{f(x)} {f(y-24*s)}v-8", 1.5) + S(ed(x, y, 12 * s, 18 * s), col) + ln(f"M{f(x-10*s)} {f(y-6*s)}h{f(20*s)}M{f(x-10*s)} {f(y+6*s)}h{f(20*s)}", 1.2, "#8B3A2A")


def camera2_(x, y, s=1):
    return S(rd(x - 24 * s, y - 16 * s, 48 * s, 32 * s, 5), "#3A4256") + S(cd(x, y, 10 * s), "#9CC8F0", 3) + S(rd(x - 16 * s, y - 22 * s, 12 * s, 7 * s, 2), "#3A4256")


def lifecycle_(x, y):
    o = egg(x - 110, y, .8) + caterpillar_(x - 40, y + 10, .7) + S(ed(x + 30, y, 10, 20), "#9EAF5A") + butterfly_(x + 110, y, 1, O)
    return o + "".join(arrow(a, y, a + 20, y, "#9AA1B0", 2) for a in (x - 90, x - 16, x + 50))


def window2_(x, y, w=100, h=110, open_=True):
    o = S(rd(x - w / 2, y - h, w, h, 2), "#9CC8F0") + ln(f"M{f(x)} {f(y-h)}V{f(y)}", 3)
    return o + (S(f"M{f(x-w/2)} {f(y-h)}L{f(x-w/2-30)} {f(y-h+10)}V{f(y-10)}L{f(x-w/2)} {f(y)}Z", "#DDEFFF") if open_ else "")


def onigiri2_(x, y, s=1):
    return S(f"M{f(x)} {f(y-40*s)}Q{f(x+34*s)} {f(y)} {f(x+26*s)} {f(y+4*s)}H{f(x-26*s)}Q{f(x-34*s)} {f(y)} {f(x)} {f(y-40*s)}Z", "#FFFFFF") + S(rd(x - 12 * s, y - 14 * s, 24 * s, 18 * s, 2), "#2E3A2E")


def vase2_(x, y, s=1, broken=False):
    if broken:
        return "".join(S(f"M{f(x+a*s)} {f(y)}l{f(8*s)} {f(-12*s)}l{f(10*s)} {f(10*s)}Z", "#7FA7D9", 1.5) for a in (-30, -6, 16))
    return S(f"M{f(x-10*s)} {f(y-60*s)}H{f(x+10*s)}L{f(x+6*s)} {f(y-50*s)}Q{f(x+24*s)} {f(y-30*s)} {f(x+12*s)} {f(y)}H{f(x-12*s)}Q{f(x-24*s)} {f(y-30*s)} {f(x-6*s)} {f(y-50*s)}Z", "#7FA7D9")


# ---- 前置詞 ----
@sc("on")
def _(): return table2_(0, GROUND, 180, 70) + book2_(0, -2, 1.6, RED) + point_at(90, -90, 20, -24)
@sc("in")
def _(): return box2_(0, GROUND, 120, 70) + S(f"M-60 0L-80 -30H40L60 0Z", "#D9A066") + cat2_(-10, 6, 1.6)
@sc("under")
def _(): return table2_(0, GROUND, 220, 90) + dog_(-10, GROUND, 1.1)
@sc("behind")
def _(): return S(rd(-174, 40, 348, 30, 0), "#9EC79F") + fig(36, GROUND, 1, "stand", pick(BLUE, Y), "smile", kid=True) + tree(10, 10, 1.6) + fig(-120, GROUND, .9, "point", pick(P, G), "open", kid=True)
@sc("between")
def _(): return S(rd(-174, 56, 348, 14, 0), "#C9CED8") + box2_(-70, 60, 80, 70) + box2_(70, 60, 80, 70) + ball2_(0, 44, 16, "beach")
@sc("near")
def _(): return S(rd(-174, 30, 348, 40, 0), "#9EC79F") + pond(-50, 54, 80, 16) + bench2_(70, 62, 1.1) + tree(130, 0, 1.1)
@sc("above")
def _(): return S(rd(-174, -131, 348, 201, 0), "#CDEBFA") + "".join(cloud(x, 30, 1.4, "#FFFFFF") for x in (-110, 0, 110)) + glider_(0, -70, .9).replace("#E5484D", "#3D6AE0")
@sc("below")
def _(): return S(rd(-174, -20, 348, 90, 0), "#3E7DD1") + boat(0, -20, 2) + fish(-50, 30, .9, Y) + fish(40, 44, .9, O) + fish(0, 10, .8, "#F28DA0")
@sc("across")
def _(): return crosswalk_(40) + fig(-20, 66, 1, "walk", pick(Y, RED), "smile", kid=True) + arrow(20, 0, 110, 0, O, 4)
@sc("along")
def _(): return S(rd(-174, -131, 348, 201, 0), "#9EC79F") + S("M-174 20Q-60 -10 0 20T174 10V60Q60 30 0 60T-174 50Z", "#5EA4C9") + fig(-60, 0, .8, "walk", pick(P, Y), "smile") + fig(-20, 0, .7, "walk", pick(BLUE, G), "smile", kid=True) + arrow(20, -50, 100, -50, O, 3)
@sc("around")
def _(): return S(ed(0, 40, 90, 24), "#C68B59") + "".join(fig(x, y, .8, "sit", c, "smile", kid=True, flip=fl) for x, y, c, fl in [(-120, 70, RED, False), (110, 70, BLUE, True)]) + "".join(S(cd(x, y, 16), "#FFE3C8") for x, y in [(-40, -20), (40, -20)]) + "".join(fig(x, 20, .7, "stand", c, "smile", kid=True) for x, c in [(-40, Y), (40, G)]) + S(ed(0, 40, 90, 24), "#C68B59") + plate(0, 44, .8)
@sc("into")
def _(): return pool_(40, 70, 220) + S(rd(-174, 30, 70, 40, 0), "#C9CED8") + f'<g transform="rotate(50 -60 0)">' + fig(-60, 20, .9, "up", "#3D6AE0", "smile", kid=True) + "</g>" + "".join(drop(x, y, 4, "#9CC8F0") for x, y in [(30, 20), (50, 14), (40, 28)])
@sc("through")
def _(): return S(rd(-174, -131, 348, 201, 0), "#9EC79F") + S("M-174 70V-20L-40 -100L60 -60L174 -110V70Z", "#7BC67E") + tunnel_(40, 70, 1) + ln("M-174 66H174", 3, "#5A6178") + train2_(-30, 66, 1, "#3D6AE0", 2)
# ---- かず ----
@sc("zero")
def _(): return S(rd(-174, 40, 348, 30, 0), "#7BC67E") + S(rd(-90, -120, 180, 80, 4), "#2E3650") + f'<ellipse cx="-40" cy="-80" rx="18" ry="26" fill="none" stroke="{Y}" stroke-width="7"/><ellipse cx="40" cy="-80" rx="18" ry="26" fill="none" stroke="{Y}" stroke-width="7"/>' + ln("M-8 -80h16", 5, Y) + fig(-80, GROUND, .8, "stand", RED, "flat", kid=True) + fig(80, GROUND, .8, "stand", BLUE, "flat", kid=True)
@sc("one")
def _(): return fig(-60, GROUND, 1.2, "give", pick(P, Y), "smile", kid=True) + apple2_(-8, -6, 1.6)
@sc("two")
def _(): return S(rd(-174, 40, 348, 30, 0), "#C68B59") + fig(0, GROUND, 1.2, "stand", pick(BLUE, G), "smile", pick(O, B)) + cat2_(-90, GROUND, 1.4) + cat2_(90, GROUND, 1.4, "#9AA1B0")
@sc("three")
def _(): return ln("M-150 70V-90M150 70V-90", 6, "#8B5A3C") + ln("M-150 -70Q0 -50 150 -70", 2, "#3A4256") + "".join(bird(x, -70, 1.1, c) for x, c in [(-60, BLUE), (0, Y), (60, RED)])
@sc("four")
def _(): return S(rd(-174, 56, 348, 14, 0), "#C9CED8") + "".join(ln(f"M{x} -8L{x + d} 66", 8, "#8B5A3C") for x, d in [(-80, -6), (-40, -2), (40, 2), (80, 6)]) + S(rd(-100, -20, 200, 14, 3), "#C68B59")
@sc("five")
def _(): return hand(0, 10, 120, "#FFE3C8", 0)
@sc("six")
def _(): return S(rd(-174, 40, 348, 30, 0), "#C68B59") + S(rd(-90, 10, 180, 36, 4), "#D8C6A8") + "".join(egg(x, y, 1) for x in (-60, 0, 60) for y in (2, 18))
@sc("seven")
def _(): return rainbow_(0, 60, 150) + cloud(-130, 50, .9, "#FFFFFF") + cloud(130, 50, .9, "#FFFFFF")
@sc("eight")
def _(): return web_(0, -30, 110) + spider_(0, -30, 3)
@sc("nine")
def _(): return S(rd(-174, -131, 348, 201, 0), "#7BC67E") + S("M0 -40L60 20L0 60L-60 20Z", "#E8C07D") + "".join(fig(x, y, .45, "stand", "#3D6AE0", "smile") for x, y in [(0, -14), (0, 66), (-60, 26), (60, 26), (-30, 10), (30, 10), (-110, -50), (0, -90), (110, -50)])
@sc("ten")
def _(): return hand(-50, 20, 110, "#FFE3C8", -10) + hand(50, 20, 110, "#FFE3C8", 10)
@sc("eleven")
def _(): return S(rd(-174, -131, 348, 201, 0), "#7BC67E") + ln("M0 -131V70", 2, "#FFFFFF") + "".join(fig(x, y, .45, "stand", RED, "smile") for x, y in [(-150, 0), (-110, -60), (-110, 60), (-90, 0), (-60, -90), (-60, -30), (-60, 30), (-30, 66), (-30, -60), (-20, 0), (-150, -80)])
@sc("twelve")
def _(): return cal12_(0, 50, 1.2)
@sc("twenty")
def _(): return S(rd(-174, -131, 348, 201, 0), "#F4EBDD") + board2_(0, -126, 220, 50) + "".join(S(cd(-120 + (i % 5) * 60, -40 + (i // 5) * 28, 11), "#FFE3C8", 2) + S(f"M{-131 + (i % 5) * 60} {-42 + (i // 5) * 28}Q{-120 + (i % 5) * 60} {-58 + (i // 5) * 28} {-109 + (i % 5) * 60} {-42 + (i // 5) * 28}Z", B, 0) for i in range(20))
@sc("hundred")
def _(): return S(rd(-174, 40, 348, 30, 0), "#C68B59") + S(rd(-80, -10, 160, 50, 4), "#F4EBDD") + "".join(ln(f"M-80 {y}H80", 1.2, "#C9CED8") for y in range(-4, 40, 4)) + S(rd(-84, -16, 168, 8, 3), RED) + S(rd(-84, 40, 168, 6, 3), RED) + fig(130, GROUND, .9, "point", pick(G, Y), "open", kid=True, flip=True)
@sc("thousand")
def _(): return S(rd(-174, -131, 348, 201, 0), "#C68B59") + "".join(S(rd(-150 + (i % 15) * 20, -110 + (i // 15) * 20, 18, 18, 3), [P, Y, BLUE, G, O, "#9CC8F0"][(i * 7) % 6], 1) for i in range(150))
# ---- 順番・時間 ----
@sc("first")
def _(): return podium_(0, GROUND, 1.2) + fig(0, -14, .7, "up", RED, "open", kid=True) + medal_(0, -60, "#E8C24A") + fig(-72, 10, .7, "stand", BLUE, "smile", kid=True) + fig(72, 30, .7, "stand", G, "smile", kid=True)
@sc("second")
def _(): return podium_(0, GROUND, 1.2) + fig(0, -14, .7, "stand", RED, "smile", kid=True) + fig(-72, 10, .7, "up", BLUE, "open", kid=True) + medal_(-72, -36, "#C9CED8") + fig(72, 30, .7, "stand", G, "smile", kid=True)
@sc("third")
def _(): return podium_(0, GROUND, 1.2) + fig(0, -14, .7, "stand", RED, "smile", kid=True) + fig(-72, 10, .7, "stand", BLUE, "smile", kid=True) + fig(72, 30, .7, "up", G, "open", kid=True) + medal_(72, -16, "#D9A066")
@sc("last")
def _(): return S(rd(-174, 50, 348, 20, 0), "#C9A06B") + ln("M150 70V-60", 3, "#FFFFFF") + "".join(fig(x, GROUND, .7, "run", c, "smile", kid=True) for x, c in [(110, RED), (60, BLUE), (10, Y)]) + fig(-120, GROUND, .7, "run", G, "tired", kid=True) + sweat(-104, -6)
@sc("next")
def _(): return S(rd(40, -60, 134, 100, 2), "#C68B59") + fig(120, 40, .9, "stand", "#3D6AE0", "smile", flip=True) + fig(10, GROUND, .9, "stand", pick(P, Y), "open", kid=True) + "".join(fig(x, GROUND, .9, "stand", c, "smile", kid=True) for x, c in [(-50, G), (-110, BLUE)]) + arrow(10, -80, 10, -40, O, 3)
@sc("half")
def _(): return S(rd(-174, 40, 348, 30, 0), "#C68B59") + S(f"M-20 -40A40 40 0 0 0 -20 40Z", RED) + S(f"M-20 -36A36 36 0 0 0 -20 36Z", "#F8EEDC", 1.5) + S(f"M20 -40A40 40 0 0 1 20 40Z", RED) + S(f"M20 -36A36 36 0 0 1 20 36Z", "#F8EEDC", 1.5) + knife(80, -30, 1, 40)
@sc("o'clock")
def _(): return clock2_(0, -20, 70, -90, -90)
@sc("noon")
def _(): return sun_(0, -100, 24) + clock2_(-100, -50, 34, -90, -90) + table2_(40, GROUND, 160, 60) + bowl(20, 4, .7, BLUE) + plate(70, 6, .6)
@sc("afternoon")
def _(): return S(rd(-174, 40, 348, 30, 0), "#9EC79F") + sun_(110, -80, 22) + fig(-60, GROUND, .9, "run", pick(RED, Y), "smile", kid=True) + fig(10, GROUND, .9, "wave", pick(BLUE, G), "smile", kid=True) + ball2_(50, 56, 12)
@sc("evening")
def _(): return S(rd(-174, -131, 348, 201, 0), "#F7A35C") + S(cd(0, 30, 40), "#F7D06C") + S(rd(-174, 30, 348, 40, 0), "#6B4A6A") + "".join(building(x, 40, w, h, "#4A3A5A") for x, w, h in [(-130, 50, 90), (-70, 40, 60), (110, 60, 110)])
@sc("hello")
def _(): return fig(-50, GROUND, 1.2, "wave", pick(P, Y), "open", pick(O, B), kid=True) + fig(60, GROUND, 1.2, "wave", pick(BLUE, G), "smile", kid=True, flip=True)
@sc("sorry")
def _(): return f'<g transform="rotate(20 -40 70)">' + fig(-40, GROUND, 1.1, "stand", pick(BLUE, G), "sad", kid=True) + "</g>" + fig(80, GROUND, 1, "stand", pick(P, Y), "sad", pick(O, B), kid=True, flip=True) + "".join(S(rd(x, 56, 16, 10, 2), c) for x, c in [(10, RED), (34, BLUE), (24, Y)])
@sc("welcome")
def _(): return door_(-110, GROUND, 1, "#B5794A") + fig(-30, GROUND, 1.2, "wave", pick(P, Y), "smile", pick(O, B)) + fig(80, GROUND, 1, "stand", pick(BLUE, G), "smile", kid=True, flip=True) + fig(120, GROUND, 1.1, "stand", pick(RED, O), "smile", flip=True)
# ---- スポーツ ----
@sc("baseball")
def _(): return S(rd(-174, -131, 348, 201, 0), "#7BC67E") + S(rd(-174, 40, 348, 30, 0), "#C9A06B") + fig(-40, GROUND, 1.2, "hold", pick(BLUE, RED), "smile") + helmet_(-40, -42, .7, "#3D6AE0") + bat2_(-6, -10, 1.2, 60) + ball2_(90, -40, 9, "base")
@sc("basketball")
def _(): return S(rd(-174, 40, 348, 30, 0), "#D9A066") + hoop_(120, GROUND, .9) + fig(-20, GROUND, 1.2, "up", "#F08A3C", "smile") + ball2_(4, -70, 14, "basket")
@sc("soccer")
def _(): return S(rd(-174, -131, 348, 201, 0), "#7BC67E") + goalnet_(80, GROUND, 1.2) + fig(-50, GROUND, 1.2, "kick", RED, "open", kid=True) + ball2_(10, 54, 14)
@sc("tennis")
def _(): return S(rd(-174, -131, 348, 201, 0), "#5EA85E") + ln("M-174 40H174", 3, "#FFFFFF") + ln("M0 70V-10", 3, "#FFFFFF") + S(rd(-4, -10, 8, 80, 0), "#FFFFFF", 0) + fig(-80, GROUND, 1.1, "hold", "#FFFFFF", "smile", pick(O, B)) + racket_(-40, -40, 1, 30) + ball2_(40, -70, 8, "tennis")
@sc("volleyball")
def _(): return S("M-174 70V30H174V70Z", "#F4DCA8") + sea(-174, 174, 0) + ln("M0 70V-60M-60 -50H60", 3, "#3A4256") + "".join(ln(f"M-60 {y}H60", 1, "#9AA1B0") for y in (-40, -30, -20)) + fig(-90, GROUND, 1, "up", RED, "smile", kid=True) + fig(90, GROUND, 1, "up", BLUE, "smile", kid=True) + ball2_(-80, -90, 12, "volley")
@sc("sport")
def _(): return pool_(0, 70, 348) + S(rd(-174, -131, 348, 171, 0), "#DDEFFF") + f'<g transform="rotate(-80 0 10)">' + fig(0, 40, 1, "up", "#3D6AE0", "smile") + "</g>" + "".join(drop(x, y, 4, "#9CC8F0") for x, y in [(60, 20), (70, 30)])
@sc("team")
def _(): return S(rd(-174, 40, 348, 30, 0), "#7BC67E") + "".join(fig(x, GROUND, .8, "up", RED, "open", kid=True) for x in (-120, -60, 0, 60, 120)) + S(rd(-14, -60, 28, 30, 3), "#E8C24A") + S(rd(-20, -34, 40, 8, 2), "#E8C24A")
@sc("member")
def _(): return S(rd(-174, 40, 348, 30, 0), "#7BC67E") + "".join(fig(x, GROUND, .8, "stand", RED, "smile", kid=True) for x in (-120, -60, 60, 120)) + fig(0, GROUND, .8, "wave", RED, "open", kid=True) + point_at(40, -110, 6, -60)
@sc("club")
def _(): return S(rd(-174, -131, 348, 201, 0), "#F4EBDD") + easel_(-80, GROUND, .8) + fig(-20, GROUND, .9, "hold", pick(P, Y), "smile", pick(O, B), kid=True) + easel_(80, GROUND, .8) + fig(140, GROUND, .9, "hold", pick(BLUE, G), "smile", kid=True)
# ---- 学校 ----
@sc("math")
def _(): return board2_(0, -120, 260, 100) + ln("M-100 -90h24M-88 -102v24M-40 -98h20M-40 -84h20M10 -94h30M10 -84h30", 4, "#FFFFFF") + "".join(apple2_(x, -60, .8) for x in (60, 80, 100)) + fig(-130, GROUND, 1, "point", pick(G, Y), "smile")
@sc("science")
def _(): return S(rd(-174, 40, 348, 30, 0), "#9AA1B0") + flask2_(-40, 46, 2, "#7FD98A") + flask2_(30, 46, 1.4, "#F28DA0") + bubbles_([(-40, -40, 6), (-30, -60, 4)]) + magnifier_(110, -30, .8)
@sc("history")
def _(): return S(rd(-174, 40, 348, 30, 0), "#E8C07D") + pyramid_(-60, 50, 1.4) + castle_(80, 50, .8)
@sc("English")
def _(): return board2_(0, -120, 240, 80) + ln("M-90 -60l12 -30l12 30M-84 -72h12M-50 -90v30h14q10 0 10 -8t-10 -7h-14M-10 -90h14q10 0 10 8t-10 7", 3, "#FFFFFF") + ln("M30 -60q-16 0 -16 -15t16 -15", 3, "#FFFFFF") + fig(-120, GROUND, 1, "point", pick(P, G), "smile", pick(O, B))
@sc("art")
def _(): return easel_(0, GROUND, 1.2) + palette_(-110, 0, .6)
@sc("language")
def _(): return fig(0, GROUND, 1.2, "wave", pick(P, Y), "smile", pick(O, B)) + bubble2_(-110, -90, 60, 40, 1) + bubble2_(0, -110, 60, 40, -1) + bubble2_(110, -90, 60, 40, -1) + ln("M-122 -94q6 -8 12 0t12 0M-12 -114q6 -8 12 0t12 0M98 -94q6 -8 12 0t12 0", 2.5)
@sc("class")
def _(): return S(rd(-174, -131, 348, 201, 0), "#F4EBDD") + "".join(fig(x, GROUND, .8, "wave", c, "smile", kid=True) for x, c in [(-120, RED), (-60, Y), (0, G), (60, BLUE), (120, P)]) + "".join(flag_(x, -60, .5, c) for x, c in [(-150, RED), (150, BLUE)])
@sc("classmate")
def _(): return S(rd(-174, -131, 348, 201, 0), "#F4EBDD") + board2_(0, -126, 200, 40) + desk2_(-50, GROUND, 1.2) + desk2_(50, GROUND, 1.2) + fig(-50, GROUND - 10, .8, "sit", pick(P, Y), "smile", pick(O, B), kid=True) + fig(50, GROUND - 10, .8, "sit", pick(BLUE, G), "smile", kid=True, flip=True)
@sc("dictionary")
def _(): return S(rd(-174, 40, 348, 30, 0), "#C68B59") + S(rd(-70, -10, 140, 50, 4), "#3D6AE0") + S(rd(-60, -4, 120, 40, 2), "#F4EBDD", 1.5) + ln("M-60 4H60M-60 14H60M-60 24H60", 1, "#C9CED8") + S(rd(-70, -10, 18, 50, 3), "#2F55B5") + magnifier_(80, -60, .7)
@sc("page")
def _(): return S(rd(-174, 40, 348, 30, 0), "#C68B59") + S("M-120 40L0 30L120 40V20L0 10L-120 20Z", "#F4EBDD") + S("M0 10Q40 -60 100 -40L110 20L0 30Z", "#FFFFFF") + arrow(20, -70, 80, -70, O, 3)
@sc("uniform")
def _(): return S(rd(-174, -131, 348, 201, 0), "#F4EBDD") + "".join(fig(x, GROUND, 1, "stand", "#2E3650", "smile", kid=True) + bowtie_(x, -28, .6) for x in (-90, 0, 90))
@sc("group")
def _(): return S(rd(-174, -131, 348, 201, 0), "#F4EBDD") + S(ed(0, 40, 100, 26), "#C68B59") + "".join(fig(x, GROUND, .8, "hold", c, "smile", kid=True) for x, c in [(-110, RED), (110, BLUE)]) + "".join(fig(x, 30, .7, "hold", c, "smile", kid=True) for x, c in [(-40, Y), (40, G)]) + S(ed(0, 40, 100, 26), "#C68B59") + S(rd(-30, 24, 60, 24, 2), "#FFFFFF")
@sc("people")
def _(): return S(rd(-174, 56, 348, 14, 0), "#C9CED8") + S(rd(110, -60, 8, 120, 0), "#5A6178") + S(rd(90, -80, 50, 30, 4), "#3D6AE0") + "".join(fig(x, GROUND, .8, "stand", c, "smile", flip=True) for x, c in [(70, RED), (30, Y), (-10, G), (-50, BLUE), (-90, P), (-130, O)])
@sc("parent")
def _(): return S(rd(-174, 50, 348, 20, 0), "#C9CED8") + fig(-70, GROUND, 1.2, "give", "#3D6AE0", "smile") + fig(0, GROUND, .8, "up", Y, "smile", kid=True) + fig(70, GROUND, 1.2, "give", "#F4A6BD", "smile", "#8B5A3C", flip=True)
@sc("police")
def _(): return S(rd(-174, 56, 348, 14, 0), "#C9CED8") + fig(-40, GROUND, 1.3, "give", "#2E3650", "smile") + S(f"M-60 -46H-20L-24 -58H-56Z", "#2E3650") + S(cd(-40, -54, 3), Y) + fig(40, GROUND, .8, "stand", pick(P, Y), "sad", pick(O, B), kid=True, flip=True)
@sc("news")
def _(): return S(rd(-174, -131, 348, 201, 0), "#F4EBDD") + tvset_(60, 10, 1.2, fig(60, -16, .4, "hold", "#2E3650", "open")) + sofa(-80, GROUND, .8) + fig(-80, 40, .9, "sit", "#6B8E23", "smile")
@sc("television")
def _(): return S(rd(-174, -131, 348, 201, 0), "#F4EBDD") + tvset_(0, -10, 1.3, cloud(0, -60, .6, "#FFFFFF") + sun_(30, -70, 8)) + "".join(fig(x, GROUND, .8, "sit", c, "smile", kid=True, flip=fl) for x, c, fl in [(-90, RED, False), (90, BLUE, True)])
@sc("email")
def _(): return S(rd(-174, 40, 348, 30, 0), "#C68B59") + laptop_(-40, 46, 1.4, envelope2_(-40, -10, 1.2)) + envelope2_(80, -70, 1.4) + lines_fast(40, -70, 2, 20, 8)
@sc("internet")
def _(): return S(rd(-174, 40, 348, 30, 0), "#C68B59") + laptop_(0, 46, 1.6, globe2_(0, -10, 20)) + fig(-130, GROUND, .9, "point", pick(G, Y), "smile")
# ---- 身の回り ----
@sc("cap")
def _(): return bigface(0, 0, 1.6, "smile") + S("M-40 -26Q-40 -66 0 -66Q40 -66 40 -26Z", "#3D6AE0") + S("M30 -30Q70 -34 76 -22H30Z", "#3D6AE0")
@sc("dress")
def _(): return fig(0, GROUND, 1.4, "stand", RED, "smile", pick(O, B)) + dress_(0, 46, 1.6, RED)
@sc("sweater")
def _(): return "".join(snowflake(x, y, 6) for x, y in [(-130, -90), (120, -100), (140, -40)]) + sweater_big(0, 50, 1.6)
@sc("size")
def _(): return fig(-20, 40, 1.2, "stand", pick(P, Y), "open", kid=True) + sneaker_(-40, 66, 2, BLUE) + sneaker_(10, 66, 2, BLUE)
@sc("card")
def _(): return S(rd(-174, 40, 348, 30, 0), "#C68B59") + bday_card(0, 50, 1.6) + pencil_(100, 40, 1, -30, RED)
@sc("glass")
def _(): return fig(-40, GROUND, 1.2, "hold", pick(BLUE, G), "smile", kid=True) + glass_(0, 6, 1.4, "#FFFFFF")
@sc("bath")
def _(): return S(rd(-174, -131, 348, 201, 0), "#DDEFFF") + S(cd(0, -34, 18), "#FFE3C8") + S("M-18 -38Q-18 -56 0 -56Q18 -56 18 -38Q8 -48 -18 -38Z", B) + dot(-6, -32, 2) + dot(6, -32, 2) + tub2_(0, GROUND, 1.6) + bubbles_([(-60, -14, 8), (40, -18, 10), (60, -34, 6)])
@sc("bedroom")
def _(): return S(rd(-174, -131, 348, 201, 0), "#F4EBDD") + bed_(-40, GROUND, 1.2) + lamp_(110, 40, .8) + window2_(60, -20, 70, 70, False) + crescent(60, -60, .6)
@sc("living room")
def _(): return S(rd(-174, -131, 348, 201, 0), "#F4EBDD") + S(ed(0, 66, 140, 6), "#C9A06B") + sofa(-60, GROUND, 1.1) + S(rd(70, 40, 60, 30, 2), "#8B5A3C") + tvset_(100, 40, .8)
@sc("building")
def _(): return S(rd(-174, 56, 348, 14, 0), "#C9CED8") + building(0, 60, 110, 190, "#9CC8F0") + building(-110, 60, 60, 80, "#E8C07D") + building(110, 60, 60, 100, "#F4A6BD")
@sc("town")
def _(): return S(rd(-174, 30, 348, 40, 0), "#9EC79F") + "".join(mini_house(x, y, 26, c, r) for x, y, c, r in [(-120, 10, "#F4EBDD", RED), (-50, 0, "#E8C07D", BLUE), (30, 10, "#F4EBDD", G), (110, 0, "#F4A6BD", "#8B5A3C")]) + tree(-80, 0, .6) + tree(70, 0, .6)
@sc("convenience store")
def _(): return S(rd(-174, 56, 348, 14, 0), "#C9CED8") + konbini_(0, 60, 1.3)
@sc("amusement park")
def _(): return ferris_(-60, GROUND, .8) + ln("M40 70Q70 -60 110 -20T174 -40", 4, RED) + "".join(ln(f"M{x} 70V{y}", 2, "#9AA1B0") for x, y in [(60, -10), (100, -20), (140, -30)]) + "".join(balloon_(x, y, .5) for x, y in [(20, -100), (150, -100)])
@sc("cafeteria")
def _(): return S(rd(-174, -131, 348, 201, 0), "#F4EBDD") + S(rd(-174, 20, 348, 14, 2), "#C68B59") + "".join(fig(x, 30, .8, "hold", c, "smile", kid=True) + S(rd(x - 10, 6, 40, 10, 2), "#9AA1B0") for x, c in [(-120, RED), (-40, Y), (40, G), (120, BLUE)])
@sc("festival")
def _(): return S(rd(-174, -131, 348, 201, 0), NIGHT) + ln("M-174 -100Q0 -70 174 -100", 2, "#3A4256") + "".join(lantern2_(x, -84 + 30 * (1 - (x / 174) ** 2) - 18, 1, c) for x, c in [(-130, RED), (-70, O), (0, RED), (70, O), (130, RED)]) + fig(-40, GROUND, 1, "hold", "#5EB4E8", "smile", pick(O, B), kid=True) + fig(40, GROUND, 1, "wave", "#F4A6BD", "smile", kid=True)
@sc("hobby")
def _(): return S(rd(-174, 40, 348, 30, 0), "#9EC79F") + fig(-30, GROUND, 1.2, "hold", pick(BLUE, G), "smile") + camera2_(6, -6, 1) + tulip_(110, 50, 1, RED)
@sc("health")
def _(): return S(rd(-174, 40, 348, 30, 0), "#C68B59") + fig(-60, GROUND, 1.2, "up", pick(G, Y), "smile") + carrot(40, 30, 1, -40) + tomato(80, 40, 1.4) + lemon(120, 44, .9)
@sc("life")
def _(): return S(rd(-174, 40, 348, 30, 0), "#9EC79F") + lifecycle_(0, -10)
@sc("air")
def _(): return S(rd(-174, -131, 348, 201, 0), "#F4EBDD") + window2_(-50, 30, 120, 140, True) + tree(-50, -40, .6) + fig(80, GROUND, 1.1, "up", pick(P, Y), "smile", pick(O, B)) + "".join(ln(f"M{x} {y}q20 -8 40 0", 2.5, "#9CC8F0") for x, y in [(0, -40), (10, -10), (-10, 20)])
@sc("leg")
def _(): return S(f"M-174 70V40Q0 30 174 40V70Z", "#E8C07D") + giraffe_(0, GROUND, 1.2) + point_at(110, 20, 30, 40)
@sc("orange")
def _(): return fig(-50, GROUND, 1.2, "hold", pick(Y, G), "smile", pick(O, B)) + S(cd(0, -10, 20), "#F08A3C") + ln("M18 4Q30 30 44 50", 6, "#F08A3C") + S(cd(80, 50, 18), "#F08A3C") + dot(80, 34, 2, G)
@sc("rice ball")
def _(): return plate(0, 56, 1.6) + onigiri2_(-30, 40, 1.2) + onigiri2_(30, 40, 1.2)
@sc("sign")
def _(): return S(rd(-174, 56, 348, 14, 0), "#C9CED8") + stopsign_(0, GROUND, 1.3) + car_(-110, GROUND, .8, BLUE)
@sc("far")
def _(): return S(rd(-174, -131, 348, 201, 0), "#CDEBFA") + S("M60 20L110 -40L150 20Z", "#9AA1B0") + S("M98 -26L110 -40L122 -26Z", "#FFFFFF") + S(rd(-174, 20, 348, 50, 0), "#9EC79F") + fig(-100, GROUND, 1.2, "point", pick(P, Y), "smile", pick(O, B))
@sc("happen")
def _(): return S(rd(-174, -131, 348, 201, 0), "#F4EBDD") + vase2_(0, GROUND, 1.2, True) + fig(-90, GROUND, 1.2, "up", pick(P, LAV), "open", pick(O, B)) + fig(90, GROUND, .9, "stand", pick(BLUE, G), "sad", kid=True, flip=True)
@sc("hurt")
def _(): return S(rd(-174, 50, 348, 20, 0), "#C9CED8") + fig(0, GROUND - 14, 1.2, "sit", pick(BLUE, RED), "sad", kid=True) + S(rd(20, 40, 16, 12, 3), "#F4EBDD") + "".join(ln(f"M{x} {y}l{dx} {dy}", 2.5, RED) for x, y, dx, dy in [(50, 30, 8, -6), (52, 44, 10, 0)])
@sc("pass")
def _(): return S(rd(-174, -131, 348, 201, 0), "#7BC67E") + fig(-90, GROUND, 1.1, "kick", RED, "smile", kid=True) + fig(100, GROUND, 1.1, "up", BLUE, "open", kid=True, flip=True) + ball2_(0, 30, 12) + arrow(-50, 50, 60, 50, O, 3)
@sc("left")
def _(): return S(rd(-174, -131, 348, 201, 0), "#9EC79F") + S("M-30 70V-30H-174V-80H30V70Z", "#9AA1B0") + turnsign_(80, GROUND, 1) + ln("M0 50V-50Q0 -56 -10 -56H-120", 5, "#FFFFFF") + S("M-120 -66L-140 -56L-120 -46Z", "#FFFFFF", 0)
@sc("up")
def _(): return elevator_(0, GROUND, 1) + arrow(80, 0, 80, -80, O, 4) + S(f"M-8 -130L0 -142L8 -130Z", Y, 1.5)
@sc("down")
def _(): return S(rd(-174, -131, 348, 201, 0), "#F4EBDD") + stairs_(-150, 70, 5, 50, 30, 1) + fig(-20, -30, .8, "walk", pick(P, Y), "smile", pick(O, B), kid=True) + arrow(60, -60, 110, 0, O, 3)


# ---------- 追加の100語(25回目・アカデミック)の例文の絵 ----------
def z5_wall(col="#F4EBDD"):
    return S(rd(-174, -131, 348, 201, 0), col)


def z5_sky(col="#22305A"):
    return S(rd(-174, -131, 348, 260, 0), col)


def z5_coat(x, s=1, mood="smile", hair=None, flip=False, kid=False, pose="hold"):
    """白衣の人。"""
    return fig(x, GROUND, s, pose, "#FFFFFF", mood, hair, flip=flip, kid=kid)


def z5_panel(x, y, w, h, col="#FFFFFF"):
    return S(rd(x - w / 2, y, w, h, 4), col)


def z5_bars(x, y, vals, bw=18, gap=8, cols=None, k=1):
    """y を底にした棒グラフ。"""
    cols = cols or [BLUE, O, G, P, Y, RED]
    o, n = "", len(vals)
    x0 = x - (n * bw + (n - 1) * gap) / 2
    for i, v in enumerate(vals):
        o += S(rd(x0 + i * (bw + gap), y - v * k, bw, v * k, 2), cols[i % len(cols)], 2)
    return o


def z5_lines(x, y, w, n, gap=10, col="#9AA1B0", wd=2.5):
    return ln("".join(f"M{f(x)} {f(y+i*gap)}h{f(w*(0.6 if i == n-1 else 1))}" for i in range(n)), wd, col)


def z5_sheet(x, y, w, h, n=None, col="#FFFFFF"):
    n = n if n is not None else int((h - 16) // 10)
    return S(rd(x, y, w, h, 3), col) + z5_lines(x + 8, y + 10, w - 16, n)


def z5_cap(x, y, s=1, col="#2E3650", rot=0):
    o = S(f"M{f(x-26*s)} {f(y)}L{f(x)} {f(y-10*s)}L{f(x+26*s)} {f(y)}L{f(x)} {f(y+10*s)}Z", col) + S(rd(x - 12 * s, y + 4 * s, 24 * s, 9 * s, 2), col)
    o += ln(f"M{f(x)} {f(y)}L{f(x+20*s)} {f(y+6*s)}V{f(y+18*s)}", 2, Y)
    return f'<g transform="rotate({rot} {f(x)} {f(y)})">{o}</g>'


def z5_earth(x, y, r):
    o = S(cd(x, y, r), "#5EB4E8")
    o += S(f"M{f(x-r*.6)} {f(y-r*.4)}q{f(r*.3)} {f(-r*.3)} {f(r*.6)} {f(-r*.1)}t{f(r*.1)} {f(r*.5)}t{f(-r*.5)} {f(r*.3)}Z", G, 2)
    o += S(f"M{f(x+r*.2)} {f(y+r*.2)}q{f(r*.4)} {f(-r*.1)} {f(r*.5)} {f(r*.3)}t{f(-r*.4)} {f(r*.3)}Z", G, 2)
    return o


def z5_germ(x, y, s=1, col="#7FD98A"):
    o = S(rd(x - 14 * s, y - 7 * s, 28 * s, 14 * s, 7 * s), col)
    o += ln(f"M{f(x-14*s)} {f(y)}l{f(-7*s)} {f(-4*s)}M{f(x+14*s)} {f(y)}l{f(7*s)} {f(4*s)}M{f(x)} {f(y-7*s)}l{f(2*s)} {f(-6*s)}", 2)
    return o + dot(x - 5 * s, y, 2 * s) + dot(x + 5 * s, y, 2 * s)


def z5_cellc(x, y, r, col="#F9C5D1"):
    return S(cd(x, y, r), col, 2) + S(cd(x + r * .1, y - r * .05, r * .35), "#B04A6A", 2)


def z5_atom(x, y, r, col):
    return S(cd(x, y, r), col) + S(ed(x - r * .3, y - r * .35, r * .25, r * .15), "#FFFFFF", 0)


def z5_sat(x, y, s=1, rot=-20):
    o = S(rd(x - 14 * s, y - 12 * s, 28 * s, 24 * s, 3), "#C9CED8")
    for d in (-1, 1):
        px = x + d * 18 * s if d > 0 else x - 58 * s
        o += S(rd(px, y - 9 * s, 40 * s, 18 * s, 1), "#3D6AE0", 2) + ln(f"M{f(px+13*s)} {f(y-9*s)}v{f(18*s)}M{f(px+27*s)} {f(y-9*s)}v{f(18*s)}", 1.5, "#9CC8F0")
    o += ln(f"M{f(x)} {f(y-12*s)}v{f(-10*s)}", 2.5) + S(cd(x, y - 24 * s, 4 * s), Y, 2)
    return f'<g transform="rotate({rot} {f(x)} {f(y)})">{o}</g>'


def z5_volcano(x, y, s=1, col="#8C6A4F"):
    return S(f"M{f(x-110*s)} {f(y)}L{f(x-26*s)} {f(y-120*s)}H{f(x+26*s)}L{f(x+110*s)} {f(y)}Z", col)


def z5_lava(x, y, s=1):
    return (S(f"M{f(x-26*s)} {f(y-120*s)}H{f(x+26*s)}L{f(x+16*s)} {f(y-96*s)}Q{f(x+30*s)} {f(y-60*s)} {f(x+50*s)} {f(y-30*s)}L{f(x+36*s)} {f(y-28*s)}Q{f(x+14*s)} {f(y-70*s)} {f(x+4*s)} {f(y-90*s)}Q{f(x-14*s)} {f(y-60*s)} {f(x-40*s)} {f(y-20*s)}L{f(x-52*s)} {f(y-24*s)}Q{f(x-30*s)} {f(y-70*s)} {f(x-18*s)} {f(y-100*s)}Z", O))


def z5_cliff(x0, x1, top, cols):
    o, h = "", (GROUND - top) / len(cols)
    for i, c in enumerate(cols):
        o += S(rd(x0, top + i * h, x1 - x0, h, 0), c, 2)
    return o


def z5_spanel(x, y, s=1):
    o = S(f"M{f(x-40*s)} {f(y)}L{f(x-28*s)} {f(y-30*s)}H{f(x+40*s)}L{f(x+28*s)} {f(y)}Z", "#3D6AE0")
    return o + ln(f"M{f(x-34*s)} {f(y-15*s)}H{f(x+34*s)}M{f(x-6*s)} {f(y-30*s)}L{f(x-12*s)} {f(y)}M{f(x+17*s)} {f(y-30*s)}L{f(x+11*s)} {f(y)}", 1.5, "#9CC8F0")


def z5_turbine(x, y, s=1, rot=0):
    o = S(f"M{f(x-3*s)} {f(y)}L{f(x-1.5*s)} {f(y-110*s)}H{f(x+1.5*s)}L{f(x+3*s)} {f(y)}Z", "#FFFFFF")
    bl = "".join(S(f"M{f(x)} {f(y-110*s)}l{f(-4*s)} {f(-6*s)}l{f(2*s)} {f(-48*s)}l{f(6*s)} {f(2*s)}Z", "#FFFFFF", 2).replace("<path", f'<path transform="rotate({rot+a} {f(x)} {f(y-110*s)})"') for a in (0, 120, 240))
    return o + bl + S(cd(x, y - 110 * s, 5 * s), "#C9CED8", 2)


def z5_scale(x, y, s=1):
    o = S(rd(x - 40 * s, y - 16 * s, 80 * s, 16 * s, 4), "#C9CED8") + S(rd(x - 50 * s, y - 22 * s, 100 * s, 8 * s, 3), "#FFFFFF")
    return o + S(rd(x - 16 * s, y - 12 * s, 32 * s, 9 * s, 2), "#7FD98A", 1.5)


def z5_cube(x, y, s=1, col="#CDEBFA"):
    return S(f"M{f(x-20*s)} {f(y)}V{f(y-34*s)}L{f(x-6*s)} {f(y-44*s)}H{f(x+28*s)}V{f(y-10*s)}L{f(x+14*s)} {f(y)}Z", col) + ln(f"M{f(x-20*s)} {f(y-34*s)}H{f(x+14*s)}L{f(x+28*s)} {f(y-44*s)}M{f(x+14*s)} {f(y-34*s)}V{f(y)}", 2)


def z5_crack(x, y, s=1):
    return ln(f"M{f(x)} {f(y)}l{f(8*s)} {f(10*s)}l{f(-6*s)} {f(8*s)}l{f(10*s)} {f(12*s)}", 2.5)


def z5_coins(x, y, n, r=10):
    return "".join(S(ed(x, y - i * 5, r * 1.3, r * .5), Y, 2) for i in range(n))


def z5_bill(x, y, s=1, rot=0):
    o = S(rd(x - 20 * s, y - 10 * s, 40 * s, 20 * s, 2), "#8FD19E", 2) + S(cd(x, y, 5 * s), "#5FAF72", 1.5)
    return f'<g transform="rotate({rot} {f(x)} {f(y)})">{o}</g>'


def z5_house(x, y, s=1, wall="#FFFFFF", roof=RED):
    return S(rd(x - 22 * s, y - 34 * s, 44 * s, 34 * s, 2), wall) + S(f"M{f(x-28*s)} {f(y-32*s)}L{f(x)} {f(y-56*s)}L{f(x+28*s)} {f(y-32*s)}Z", roof) + S(rd(x - 6 * s, y - 18 * s, 12 * s, 18 * s, 1), "#8B5A3C", 2)


def z5_leaf(x, y, s=1, rot=0, col=G):
    o = S(f"M{f(x-20*s)} {f(y)}Q{f(x)} {f(y-16*s)} {f(x+20*s)} {f(y)}Q{f(x)} {f(y+16*s)} {f(x-20*s)} {f(y)}Z", col, 2) + ln(f"M{f(x-18*s)} {f(y)}H{f(x+16*s)}", 1.5)
    return f'<g transform="rotate({rot} {f(x)} {f(y)})">{o}</g>'


def z5_flower(x, y, s=1, col=P):
    o = ln(f"M{f(x)} {f(y)}V{f(y-40*s)}", 3, G)
    o += "".join(S(cd(x + 9 * s * math.cos(a), y - 40 * s + 9 * s * math.sin(a), 7 * s), col, 2) for a in [i * 1.2566 for i in range(5)])
    return o + S(cd(x, y - 40 * s, 6 * s), Y, 2)


def z5_wavy(x, y, w, col="#5EB4E8", wd=3):
    return ln(f"M{f(x)} {f(y)}q{f(w/8)} -6 {f(w/4)} 0t{f(w/4)} 0t{f(w/4)} 0t{f(w/4)} 0", wd, col)


def z5_water(top, col="#5EB4E8"):
    return S(rd(-174, top, 348, 131 - top, 0), col, 0) + ln(f"M-174 {top}H174", 3)


def z5_vib(x, y, h, n=3, col=B):
    return "".join(ln(f"M{f(x+d)} {f(y)}q4 {f(h/4)} 0 {f(h/2)}t0 {f(h/2)}", 2, col) for d in [i * 8 - (n - 1) * 4 for i in range(n)])


@sc("experiment")
def _(): return z5_wall("#EAF4F4") + table2_(0, GROUND, 200, 50) + flask2_(-50, 20, 1.6, "#7FD98A") + flask2_(10, 20, 1.3, "#F28DA0") + S(rd(40, -6, 12, 26, 3), "#9CC8F0", 2) + S(rd(58, -6, 12, 26, 3), "#F7C948", 2) + bubbles_([(-50, -40, 6), (-42, -58, 4), (10, -30, 5)]) + z5_coat(-120, .9, "open", kid=True) + z5_coat(120, .9, "smile", pick(O, B), kid=True, flip=True)
@sc("laboratory")
def _(): return z5_wall("#E8F1FA") + S(rd(-160, -110, 140, 8, 2), "#C68B59") + S(rd(-160, -60, 140, 8, 2), "#C68B59") + "".join(flask2_(x, -110, .9, c) for x, c in [(-140, "#7FD98A"), (-110, "#F28DA0"), (-80, "#9CC8F0"), (-50, Y)]) + "".join(flask2_(x, -60, .9, c) for x, c in [(-145, "#9CC8F0"), (-115, Y), (-85, "#7FD98A")]) + table2_(70, GROUND, 180, 44) + microscope_(110, 26, .8) + flask2_(40, 26, 1.2, "#B9A6F0") + z5_coat(-40, 1.1, "smile", pick(O, B))
@sc("research")
def _(): return z5_water(30, "#9CC8F0") + whale_(70, 52, 1.1) + S("M-160 34H-40L-56 58H-146Z", "#C68B59") + fig(-100, 34, .8, "hold", pick(BLUE, G), "smile") + S(rd(-80, -22, 22, 28, 2), "#FFFFFF", 2) + z5_lines(-76, -15, 14, 3, 6) + binoculars_(-118, -34, .8)
@sc("theory")
def _(): return z5_wall() + board2_(30, -118, 240, 120) + ln("M-50 -60q40 -60 80 0t80 0", 3, "#FFFFFF") + S(cd(-40, -86, 10), Y, 2) + ln("M-16 -86h24M70 -100l20 -10M70 -72l20 10", 3, "#FFFFFF") + S(cd(110, -86, 12), "#9CC8F0", 2) + arrow(10, -86, 40, -86, "#FFFFFF", 3) + fig(-130, GROUND, 1.1, "point", "#FFFFFF", "open", "#8B5A3C")
@sc("evidence")
def _(): return "".join(S(ed(x, y, 7, 11), "#5A4A3E", 0) for x, y in [(-140, 56), (-110, 48), (-80, 58), (-50, 50), (-20, 60)]) + magnifier_(30, 8, 1.4, S(ed(30, 8, 9, 14), "#5A4A3E", 0)) + S(f"M100 {GROUND}l14 -26l14 26Z", Y) + S(cd(114, 52, 3), B, 0) + fig(130, GROUND, 1, "point", "#8B6E4E", "open", flip=True)
@sc("data")
def _(): return desk2_(0, GROUND, 3) + S(rd(-110, -110, 220, 130, 8), "#3A4256") + S(rd(-100, -100, 200, 110, 4), "#EAF4FF", 2) + "".join(S(rd(-90 + c * 36, -90 + r * 18, 32, 14, 2), "#FFFFFF", 1.5) for r in range(5) for c in range(3)) + z5_bars(60, 0, [30, 50, 40, 70], 10, 4) + S(rd(-14, 20, 28, 12, 0), "#3A4256")
@sc("chart")
def _(): return z5_wall() + S(rd(-60, -116, 220, 150, 4), "#FFFFFF") + ln("M-40 20V-100M-40 20H140", 3) + z5_bars(50, 20, [30, 54, 46, 80, 100], 22, 10) + ln("M-20 -20L20 -44L60 -36L100 -70L140 -94", 3, RED) + ln("M50 34V70", 5, "#8B5A3C") + fig(-120, GROUND, 1.1, "point", pick(BLUE, G), "smile", "#8B5A3C")
@sc("survey")
def _(): return S(rd(-30, -100, 90, 120, 6), "#C68B59") + S(rd(-22, -88, 74, 102, 2), "#FFFFFF", 2) + S(rd(0, -106, 30, 12, 3), "#9AA1B0") + "".join(S(rd(-14, -78 + i * 22, 12, 12, 2), "#FFFFFF", 2) + ln(f"M4 {-72+i*22}h40", 3, "#9AA1B0") for i in range(4)) + "".join(ln(f"M-12 {-72+i*22}l4 4l8 -9", 3, G) for i in (0, 2)) + fig(-120, GROUND, 1, "give", pick(P, Y), "smile", pick(O, B)) + fig(130, GROUND, 1, "hold", pick(BLUE, G), "smile", flip=True) + pencil_(90, -20, .9)
@sc("sample")
def _(): return table2_(10, GROUND, 220, 40) + microscope_(-20, 30, 1.2) + z5_coat(-120, 1, "smile", pick(O, B), pose="point") + S(cd(100, -60, 44), "#FFFFFF") + S(cd(100, -60, 38), "#EAF8EE", 2) + "".join(S(cd(100 + dx, -60 + dy, 8), c, 2) for dx, dy, c in [(-14, -12, "#7FD98A"), (10, -16, "#F28DA0"), (14, 10, "#7FD98A"), (-10, 14, "#B9A6F0")]) + ln("M30 -10L64 -34", 2.5, "#9AA1B0")
@sc("statistics")
def _(): return z5_wall() + board2_(0, -126, 260, 110) + ln("M-110 -30V-110M-110 -30H110", 3, "#FFFFFF") + ln("M-100 -34Q-40 -34 -20 -80Q0 -120 20 -80Q40 -34 100 -34", 4, Y) + "".join(S(rd(x, -30 - h, 12, h, 1), "#9CC8F0", 1.5) for x, h in [(-80, 10), (-56, 26), (-32, 52), (-8, 70), (16, 52), (40, 26), (64, 10)]) + desk2_(-80, GROUND, 1.2) + desk2_(80, GROUND, 1.2) + fig(-80, GROUND - 10, .8, "sit", pick(P, Y), "smile", kid=True) + fig(80, GROUND - 10, .8, "sit", pick(BLUE, G), "smile", kid=True, flip=True)
@sc("conclusion")
def _(): return "".join(S(rd(-160, y, 70, 30, 6), c) for y, c in [(-110, "#9CC8F0"), (-60, "#F7C948"), (-10, "#F4A6BD")]) + "".join(ln(f"M-88 {y+15}Q-40 {y+15} -20 -40", 3, "#9AA1B0") for y in (-110, -60, -10)) + arrow(-30, -40, 20, -40, O, 6) + S(cd(60, -40, 34), G) + ln("M44 -40l12 12l22 -26", 7, "#FFFFFF") + fig(140, GROUND, 1, "point", pick(P, Y), "open", pick(O, B), flip=True)
@sc("lecture")
def _(): return z5_wall("#EDE6F7") + S(rd(-100, -122, 200, 80, 4), "#FFFFFF") + z5_bars(-30, -52, [20, 36, 50], 14, 8) + ln("M20 -100h50M20 -86h40M20 -72h50", 3, "#9AA1B0") + clock2_(140, -96, 22, 180, -90) + fig(-130, 10, .7, "point", "#2E3650", "open", "#9AA1B0") + "".join(S(rd(-174, y, 348, 12, 0), "#C68B59", 2) + "".join(S(cd(x, y - 10, 13), "#FFE3C8", 2) + S(f"M{x-13} {y-12}Q{x} {y-30} {x+13} {y-12}Z", c, 2) for x, c in zip(range(-140 + (i % 2) * 20, 170, 56), [B, "#8B5A3C", O, B, "#8B5A3C", B])) for i, y in enumerate((36, 70)))
@sc("professor")
def _(): return z5_wall("#EDE6F7") + S(rd(-20, -122, 170, 90, 4), "#FFFFFF") + z5_atom(40, -80, 12, RED) + z5_atom(70, -96, 8, "#FFFFFF") + z5_atom(76, -66, 8, "#FFFFFF") + ln("M50 -86l14 -6M52 -74l14 4", 3) + S(rd(-110, -10, 70, 80, 3), "#C68B59") + fig(-75, 0, 1, "point", "#6B4E3A", "open", "#C9CED8") + glasses_(-75, -88, .7) + "".join(S(cd(x, 60, 14), "#FFE3C8", 2) + S(f"M{x-14} 58Q{x} 38 {x+14} 58Z", c, 2) for x, c in [(10, B), (60, "#8B5A3C"), (110, O), (160, B)])
@sc("campus")
def _(): return S(rd(-174, 56, 348, 14, 0), "#C9CED8") + S(rd(-110, -50, 220, 106, 2), "#F4EBDD") + S("M-120 -48L0 -96L120 -48Z", "#C68B59") + "".join(S(rd(x, -40, 14, 96, 2), "#FFFFFF", 2) for x in (-96, -60, -24, 12, 48, 84)) + S(rd(-18, -150, 36, 60, 2), "#F4EBDD") + S(cd(0, -128, 11), "#FFFFFF", 2) + ln("M0 -128v-7M0 -128h5", 2) + tree(-150, 10, .9) + tree(150, 10, .9) + fig(-70, GROUND, .6, "walk", pick(P, Y), "smile") + fig(60, GROUND, .6, "walk", pick(BLUE, G), "smile", flip=True)
@sc("scholarship")
def _(): return fig(-60, GROUND, 1.2, "hold", pick(P, Y), "open", pick(O, B)) + S(rd(-34, -50, 70, 50, 3), "#FFFFFF") + z5_lines(-26, -40, 54, 3, 10) + S(cd(20, -10, 9), RED, 2) + ln("M16 -2l-4 12M24 -2l4 12", 3, RED) + fig(90, GROUND, 1.1, "give", "#2E3650", "smile", "#C9CED8", flip=True) + z5_coins(140, GROUND - 6, 4) + z5_cap(-60, -112, .9)
@sc("semester")
def _(): return S(rd(-174, 56, 348, 14, 0), "#C9CED8") + S(rd(30, -70, 140, 126, 2), "#F4EBDD") + S("M20 -68L100 -110L180 -68Z", RED) + "".join(S(rd(x, -50, 22, 20, 2), "#9CC8F0", 2) for x in (46, 86, 126)) + S(rd(86, 10, 24, 46, 2), "#8B5A3C") + S(rd(-90, -40, 16, 96, 3), "#8B5A3C") + S(blob(-82, -70, 52, random.Random(3), .1), "#F9C5D1") + "".join(S(cd(x, y, 4), "#FFFFFF", 1) for x, y in [(-110, -84), (-70, -96), (-60, -60), (-100, -52)]) + fig(-30, GROUND, .8, "walk", pick(BLUE, G), "smile", kid=True) + S(rd(-46, -14, 14, 24, 3), RED, 2)
@sc("graduation")
def _(): return z5_cap(-110, -110, .8, rot=-20) + z5_cap(-20, -124, .8, rot=15) + z5_cap(80, -112, .8, rot=-8) + z5_cap(140, -80, .7, rot=25) + "".join(fig(x, GROUND, 1, "up", "#2E3650", "open", c, kid=False) for x, c in [(-110, B), (-35, "#8B5A3C"), (40, O), (115, B)]) + "".join(sparkle(x, y, 6) for x, y in [(-150, -60), (30, -80), (160, -130)])
@sc("deadline")
def _(): return z5_wall() + S(rd(20, -120, 120, 110, 4), "#FFFFFF") + S(rd(20, -120, 120, 18, 4), RED) + "".join(S(rd(30 + (i % 5) * 21, -94 + (i // 5) * 22, 16, 16, 2), "#EAF0FF", 1.5) for i in range(15)) + ln(f"M{30+4*21+8} {-94+22+8}m-14 0a14 12 0 1 0 28 0a14 12 0 1 0 -28 0", 4, RED) + desk2_(-70, GROUND, 2.4) + laptop_(-70, -26, .8) + fig(-130, GROUND, 1, "hold", pick(BLUE, G), "sad") + sweat(-116, -74) + clock2_(150, 20, 20, 60, -90)
@sc("essay")
def _(): return desk2_(20, GROUND, 3.2) + z5_sheet(-30, -46, 90, 18, 0) + S(rd(-30, -66, 100, 40, 2), "#FFFFFF") + z5_lines(-22, -58, 84, 3, 9) + S(rd(30, -110, 110, 64, 2), "#FFFFFF") + z5_lines(38, -100, 94, 6, 9) + fig(-120, GROUND, 1, "point", pick(P, Y), "smile", pick(O, B)) + ln("M-90 -54L-40 -40", 5, Y)
@sc("analyze")
def _(): return desk2_(30, GROUND, 3.4) + S(rd(-30, -110, 160, 100, 6), "#3A4256") + S(rd(-22, -102, 144, 84, 3), "#EAF4FF", 2) + z5_bars(20, -26, [20, 40, 30, 56], 10, 6) + ln("M70 -40L90 -60L110 -50L120 -80", 3, RED) + magnifier_(40, -56, 1, "") + ln("M50 -10V-6", 3) + fig(-120, GROUND, 1.1, "point", pick(P, Y), "open", "#8B5A3C")
@sc("observe")
def _(): return sun_(140, -110, 16) + ln("M20 -50H174", 8, "#8B5A3C") + bird(70, -66, 1.3, RED) + bird(120, -66, 1.2, BLUE) + bird(160, -68, 1.1, Y) + fig(-80, GROUND, 1.2, "hold", pick(G, BLUE), "smile", kid=True) + binoculars_(-62, -38, 1.3) + ln("M-44 -42L50 -66", 2, "#9AA1B0").replace('stroke-linecap', 'stroke-dasharray="6 6" stroke-linecap')
@sc("predict")
def _(): return fig(-110, GROUND, 1.1, "stand", pick(P, Y), "flat", pick(O, B)) + S(cd(-80, -60, 6), "#FFFFFF", 2) + S(cd(-60, -74, 9), "#FFFFFF", 2) + S(rd(-30, -120, 200, 110, 20), "#FFFFFF") + S(rd(-10, -104, 70, 70, 4), "#FFFFFF", 2) + S(rd(-10, -104, 70, 14, 4), RED, 2) + sun_(26, -56, 12) + arrow(70, -68, 96, -68, O, 4) + cloud(130, -70, .7) + "".join(drop(x, -46, 5, "#5EB4E8") for x in (118, 132, 146))
@sc("estimate")
def _(): return table2_(40, GROUND, 160, 40) + S(rd(10, -76, 60, 76, 10), "#EAF4FF") + S(rd(14, -88, 52, 12, 3), RED) + "".join(S(ed(18 + (i % 5) * 11, -6 - (i // 5) * 9, 5, 4), ["#8B5A3C", RED, "#F2D16B"][i % 3], 1.5) for i in range(35)) + fig(-110, GROUND, 1.1, "stand", pick(BLUE, G), "flat", kid=True) + S(cd(-84, -62, 5), "#FFFFFF", 2) + S(rd(-90, -120, 60, 44, 14), "#FFFFFF") + ln("M-70 -108q0 -8 10 -8t10 8q0 6 -10 10v4M-60 -86v2", 3)
@sc("investigate")
def _(): return car_(-40, 60, 1.1, RED) + car_(50, 60, 1, BLUE) + ln("M0 10l6 -10l4 8l8 -6", 3, O) + ln("M-174 30H174", 6, Y) + "".join(ln(f"M{x} 30l12 0", 6, B) for x in range(-170, 174, 40)) + fig(130, GROUND, 1.1, "hold", "#2E3650", "flat", flip=True) + S(f"M110 -46H150L146 -58H114Z", "#2E3650") + S(rd(96, -10, 22, 28, 2), "#FFFFFF", 2) + magnifier_(-130, -60, .9)
@sc("examine")
def _(): return z5_wall("#EAF4F4") + fig(-60, GROUND, 1.1, "stand", pick(P, Y), "open", pick(O, B), kid=True) + S(ed(-60, -36, 6, 5), "#B04A6A", 0) + fig(70, GROUND, 1.2, "point", "#FFFFFF", "smile", flip=True) + ln("M60 -26q10 30 0 50", 3, "#3A4256") + flashlight_(16, -40, .7, 180)
@sc("summarize")
def _(): return z5_sheet(-160, -120, 110, 180, 15) + arrow(-40, -30, 30, -30, O, 8) + S(rd(50, -70, 110, 70, 3), "#FFF6D6") + z5_lines(60, -58, 90, 3, 14, "#5A6178", 3.5) + sparkle(150, -84, 9)
@sc("classify")
def _(): return S(ed(-90, 40, 70, 26), "#BFE3F7") + S(ed(90, 40, 70, 26), "#D7F0C8") + fish(-110, 38, 1, BLUE) + fish(-70, 44, .9, O) + bird(80, 30, 1.2, RED) + bird(110, 44, 1.1, Y) + fig(0, GROUND - 20, 1, "up", pick(P, Y), "smile", pick(O, B), kid=True) + bird(-30, -100, 1.2, BLUE) + fish(30, -96, .9, G) + arrow(40, -86, 80, -20, "#9AA1B0", 3) + arrow(-40, -86, -80, -10, "#9AA1B0", 3)
@sc("fossil")
def _(): return rock2_(-10, GROUND, 230, 120, "#C9B79C") + ln("M-110 -10q30 -16 60 0M30 0q40 -14 70 4", 2, "#A89574") + S(cd(-10, 10, 32), "#E8DCC4", 2) + ln("M-10 10m0 -26a26 26 0 1 1 -24 16a18 18 0 1 1 16 -12a10 10 0 1 1 6 6", 3, "#8C7656") + fig(140, GROUND, .9, "hold", pick(BLUE, G), "open", kid=True, flip=True) + magnifier_(100, -30, .8)
@sc("species")
def _(): return ln("M-174 -40Q0 -60 174 -30", 9, "#8B5A3C") + ln("M-174 30Q0 10 174 40", 9, "#8B5A3C") + bird(-120, -60, 1.4, RED) + bird(-50, -66, 1.3, BLUE) + bird(20, -62, 1.4, Y) + bird(100, -54, 1.2, G) + parrot_(150, -10, .6) + bird(-130, 6, 1.2, "#F4A6BD") + bird(-60, 2, 1.4, O) + owl_(40, -6, .9) + bird(110, 14, 1.3, "#B9A6F0")
@sc("mammal")
def _(): return z5_water(-20, "#7FB8E8") + whale_(-10, 40, 1.8) + whale_(110, 60, .8) + ln("M60 40q20 -6 30 4", 3, "#FFFFFF") + "".join(S(cd(x, y, 4), "#FFFFFF", 1.5) for x, y in [(-120, -40), (60, -50), (150, -10)])
@sc("ecosystem")
def _(): return tree(-140, 20, 1.2) + tree(-80, 0, 1.4) + tree(130, 10, 1.3) + pond(30, 60, 70, 12) + fish(20, 60, .7, O) + frog_(70, 48, .7) + mushroom_(-110, GROUND, .9) + bee_(-20, -60, 1) + bird(80, -90, 1.2, RED, True) + deer_(-20, GROUND - 4, .7) + sun_(20, -110, 14) + bug2_(150, 60, .8)
@sc("habitat")
def _(): return S(ed(0, 46, 160, 36), "#7FB8E8") + "".join(S(ed(x, y, 26, 8), "#5FAF72", 2) for x, y in [(-90, 40), (0, 54), (90, 36)]) + frog_(-90, 30, 1) + frog_(0, 44, .9) + frog_(90, 26, 1.1) + "".join(ln(f"M{x} {GROUND}v-{h}", 4, "#6B8E3A") + S(ed(x, GROUND - h, 4, 10), "#8B5A3C", 2) for x, h in [(-160, 90), (-148, 70), (150, 80), (162, 100)]) + z5_flower(-40, 20, .6, P)
@sc("predator")
def _(): return S(rd(-174, 50, 348, 20, 0), "#E8C07D") + "".join(ln(f"M{x} 50l-4 -14M{x+6} 50l2 -16", 3, "#C9A15A") for x in (-160, -40, 60, 150)) + lion_(-50, GROUND, 1.3) + ln("M-150 -10h-20M-150 10h-16M-150 30h-20", 4, "#9AA1B0") + zebra_(120, GROUND, .9)
@sc("prey")
def _(): return z5_sky() + S(cd(120, -100, 20), "#FFF3B0") + owl_(-10, -60, 1.6) + mouse_(-10, 6, 2.2) + ln("M-26 -20l8 14M6 -20l-8 14", 4, "#C68B59") + ln("M-120 -90q30 10 60 20M-130 -60q40 10 70 14", 3, "#9AA1B0") + S(rd(-174, 50, 348, 30, 0), "#3A4256")
@sc("camouflage")
def _(): return ln("M-174 20Q-40 -40 174 -60", 10, "#6B4E3A") + "".join(z5_leaf(x, y, 1.6, r) for x, y, r in [(-140, 0, -30), (-90, -30, 20), (-30, -40, -20), (90, -60, -15), (140, -80, 30), (-60, 10, 40)]) + magnifier_(40, -50, 1.8, z5_leaf(40, -50, 1.2, 20) + bug2_(40, -50, 1.1, "#4CAF7A", None, True, 3)) + fig(-130, GROUND, .9, "point", pick(P, Y), "open", kid=True)
@sc("population")
def _(): return building(-120, 10, 60, 120, "#C9CED8") + building(-50, 10, 60, 150, "#B9A6F0") + building(20, 10, 60, 110, "#9CC8F0") + building(90, 10, 60, 140, "#F4A6BD") + S(rd(-174, 10, 348, 60, 0), "#E8E2D6", 2) + "".join(fig(x, GROUND - (i % 2) * 18, .45, "stand", [RED, BLUE, Y, G, P, O][i % 6], "smile", flip=i % 3 == 0) for i, x in enumerate(range(-160, 170, 22))) + arrow(150, -20, 150, -120, G, 8)
@sc("survive")
def _(): return S(rd(-174, 40, 348, 30, 0), "#F2D59A") + S("M-174 40Q-90 10 -10 40", "#E8C07D") + sun_(120, -100, 26) + cactus_(-30, 50, 1.6) + z5_flower(-30, -70, .4, P) + "".join(z5_crack(x, 48, .8) for x in (-140, 60, 140)) + cactus_(80, 50, .8) + "".join(ln(f"M{x} -40q6 -8 0 -16t0 -16", 2.5, O) for x in (60, 100))
@sc("evolve")
def _(): return dino_(-100, GROUND, .9) + arrow(-30, 0, 30, 0, O, 8) + bird(110, -10, 3, BLUE) + ln("M90 -30q-10 -10 -20 -6", 2, "#9AA1B0")
@sc("adapt")
def _(): return S(rd(-174, 40, 348, 30, 0), "#EAF4FF") + iceberg_(120, 10, .8) + polarbear_(-20, 60, 1.2) + "".join(snowflake(x, y, 7) for x, y in [(-140, -100), (-80, -60), (60, -110), (140, -70), (-150, -20)]) + ln("M-160 -40h40M-150 -30h30", 3, "#9CC8F0")
@sc("photosynthesis")
def _(): return sun_(-130, -100, 24) + "".join(ln(f"M{-100+i*10} {-80+i*12}L{-30+i*10} {-46+i*12}", 3, Y) for i in range(3)) + ln("M20 70V-20", 6, "#6B8E3A") + z5_leaf(-10, -40, 2.4, -30) + z5_leaf(50, -60, 2.2, 30) + z5_leaf(-6, 10, 1.6, -20) + bubbles_([(110, -100, 6), (126, -80, 4), (100, -70, 5)]) + arrow(80, -70, 100, -96, "#9CC8F0", 3) + ln("M20 70l-20 20M20 70l14 24M20 70v30", 3, "#8B5A3C") + drop(60, 100, 8, "#5EB4E8")
@sc("pollinate")
def _(): return z5_flower(-110, GROUND, 1.6, P) + z5_flower(110, GROUND, 1.6, "#B9A6F0") + z5_flower(0, GROUND, 1.1, Y) + bee_(10, -100, 2.2) + ln("M-100 -70Q-60 -130 -10 -104", 2, "#9AA1B0").replace('stroke-linecap', 'stroke-dasharray="5 6" stroke-linecap') + ln("M30 -96Q80 -110 104 -70", 2, "#9AA1B0").replace('stroke-linecap', 'stroke-dasharray="5 6" stroke-linecap') + "".join(dot(x, y, 2.5, "#E8A93A") for x, y in [(-70, -110), (-40, -116), (60, -104), (86, -90), (8, -80), (16, -84)])
@sc("bacteria")
def _(): return S(rd(-60, -120, 30, 20, 3), "#C9CED8") + S(rd(-40, -110, 60, 12, 4), "#C9CED8") + "".join(drop(x, y, 6, "#9CC8F0") for x, y in [(10, -80), (18, -60), (6, -50)]) + soap_hands(10, -10, 2.2) + S(ed(10, 60, 110, 14), "#EAF4FF") + z5_germ(-110, 40, 1.2) + z5_germ(110, 30, 1, "#B9A6F0") + z5_germ(130, -40, .9, "#F7C948") + z5_germ(-130, -40, .9) + "".join(ln(f"M{x} {y}l{d*14} 6", 3, "#9AA1B0") for x, y, d in [(-80, 34, 1), (90, 24, -1)])
@sc("cell")
def _(): return fig(-120, GROUND, 1.1, "stand", pick(BLUE, G), "smile") + S(cd(-104, -40, 8), "#FFFFFF", 2) + ln("M-96 -46L10 -120M-96 -34L10 60", 2, "#9AA1B0") + S(cd(80, -30, 92), "#FFFFFF") + "".join(z5_cellc(80 + dx, -30 + dy, 20) for dx, dy in [(-40, -40), (0, -56), (40, -40), (-50, 4), (-4, -6), (44, 4), (-30, 46), (20, 44)])
@sc("molecule")
def _(): return S(cd(-40, -30, 56), RED) + S(ed(-58, -54, 14, 9), "#FFFFFF", 0) + S(cd(40, -90, 32), "#FFFFFF") + S(cd(50, 30, 32), "#FFFFFF") + ln("M-8 -60L20 -76M4 -6L24 10", 8) + drop(-140, 30, 26, "#5EB4E8")
@sc("oxygen")
def _(): return tree(-90, 0, 2) + bubbles_([(-20, -90, 8), (10, -70, 6), (40, -96, 7), (70, -76, 5), (20, -110, 5)]) + arrow(-30, -60, 70, -50, "#9CC8F0", 4) + fig(120, GROUND, 1.1, "up", pick(P, Y), "smile", pick(O, B), flip=True)
@sc("climate")
def _(): return z5_water(30, "#5EB4E8") + S(ed(0, 34, 120, 24), "#F2D59A") + palm(-40, 34, 1.3) + palm(40, 30, 1) + sun_(120, -100, 28) + cloud(-120, -100, .7) + bird(-60, -80, 1, None, True) + fig(70, 40, .5, "wave", RED, "smile")
@sc("temperature")
def _(): return sun_(-130, -100, 30) + thermo_(0, 40, 2, .95) + fig(110, GROUND, 1.1, "stand", pick(O, Y), "tired") + sweat(124, -64) + sweat(96, -70) + "".join(ln(f"M{x} 30q6 -8 0 -16t0 -16", 2.5, O) for x in (-140, -100, 60))
@sc("atmosphere")
def _(): return z5_sky("#1E2440") + "".join(dot(x, y, 2, "#FFFFFF") for x, y in [(-150, -110), (-90, -60), (140, -120), (150, 40), (-140, 50), (100, -40), (-60, 100)]) + S(cd(0, 0, 96), "#BFE3F7", 0).replace('<path', '<path opacity=".55"') + S(cd(0, 0, 84), "#D9F0FC", 0).replace('<path', '<path opacity=".6"') + z5_earth(0, 0, 70)
@sc("drought")
def _(): return S(rd(-174, 30, 348, 40, 0), "#D9B88A") + "".join(z5_crack(x, 34, 1.3) for x in (-150, -90, -20, 50, 120)) + sun_(110, -100, 30) + ln("M-60 30V-10", 4, "#A89574") + S("M-60 -10q-26 -6 -30 14q20 0 30 -14Z", "#C9B160") + S("M-60 -10q22 -14 32 6q-20 6 -32 -6Z", "#C9B160") + fig(-130, GROUND, 1, "stand", pick(BLUE, G), "sad") + "".join(ln(f"M{x} -20q6 -8 0 -16t0 -16", 2.5, O) for x in (20, 60))
@sc("flood")
def _(): return z5_house(-100, 40, 2, "#FFFFFF", RED) + z5_house(80, 40, 2, "#F4EBDD", BLUE) + S(rd(-174, -10, 348, 141, 0), "#5EB4E8").replace('<path', '<path opacity=".85"') + z5_wavy(-170, -10, 340, "#FFFFFF") + z5_wavy(-160, 20, 300, "#BFE3F7") + cloud(0, -110, .9, "#9AA1B0") + "".join(drop(x, -80, 5, "#5EB4E8") for x in (-20, 0, 20))
@sc("erosion")
def _(): return z5_cliff(-174, 20, -90, ["#C9A06A", "#B8895A", "#A8784C"]) + S("M20 -90L40 -40L10 0L30 70H20Z", "#A8784C") + z5_water(20, "#5EB4E8") + S("M60 20q30 -50 70 -30q-20 4 -30 30Z", "#FFFFFF") + S("M120 20q20 -40 54 -30v30Z", "#BFE3F7") + rock2_(60, 70, 30, 16) + rock2_(100, 70, 20, 10) + arrow(140, -40, 50, -20, "#9AA1B0", 3)
@sc("earthquake")
def _(): return f'<g transform="rotate(-6 0 60)">{z5_house(0, 50, 2.4, "#FFFFFF", RED)}</g>' + "".join(ln(f"M{x} {y}q-6 10 0 20", 3, "#9AA1B0") for x, y in [(-90, -40), (-100, 0), (90, -50), (100, -10)]) + ln("M-174 70l40 -8l20 10l30 -6l30 8l40 -10l30 8l30 -6l50 6", 4) + z5_crack(-40, 70, 1.2) + z5_crack(60, 70, 1.2) + rock2_(-140, 70, 20, 10)
@sc("lava")
def _(): return z5_volcano(0, GROUND, 1.2) + z5_lava(0, GROUND, 1.2) + S(rd(-174, 60, 348, 10, 0), O, 0) + "".join(S(ed(x, -150, 16, 12), "#9AA1B0") for x in (-20, 14)) + "".join(sparkle(x, y, 5, O) for x, y in [(-50, -40), (40, -20), (70, 30)])
@sc("erupt")
def _(): return z5_sky() + z5_volcano(0, GROUND, 1.1, "#5A4A3E") + S("M-30 -62Q-60 -120 -20 -110Q0 -150 20 -110Q60 -120 30 -62Z", O) + S("M-16 -62Q-24 -100 0 -96Q24 -100 16 -62Z", Y) + "".join(S(cd(x, y, r), "#5A4A3E", 2) for x, y, r in [(-90, -120, 8), (80, -110, 10), (-60, -100, 6), (110, -80, 6)]) + "".join(S(ed(x, -125, 22, 16), "#6B6F7E") for x in (-30, 20))
@sc("continent")
def _(): return z5_water(-131, "#7FB8E8") + S("M-40 -110Q20 -120 50 -100Q70 -80 60 -60Q90 -50 80 -20Q60 20 30 60Q10 80 0 50Q-10 10 -30 -10Q-70 -20 -70 -60Q-60 -100 -40 -110Z", "#E8C07D") + S("M80 20q20 -10 22 16q-6 20 -18 14Z", "#E8C07D", 2) + S("M-174 -110Q-120 -120 -100 -80Q-110 -40 -150 -40Q-174 -50 -174 -60Z", "#C9D9A8", 2) + S("M120 -120Q174 -126 174 -80Q150 -70 130 -90Z", "#C9D9A8", 2)
@sc("orbit")
def _(): return z5_sky() + "".join(dot(x, y, 2, "#FFFFFF") for x, y in [(-150, -110), (150, -100), (-140, 80), (140, 90)]) + ln("M-150 0a150 70 0 1 0 300 0a150 70 0 1 0 -300 0", 2.5, "#FFFFFF").replace('stroke-linecap', 'stroke-dasharray="8 8" stroke-linecap') + z5_earth(0, 0, 44) + S(cd(130, -36, 16), "#E8E4D8") + dot(124, -40, 3, "#C9C2B0") + arrow(80, -66, 40, -72, Y, 3)
@sc("gravity")
def _(): return tree(-60, 0, 2.2) + S(cd(40, -40, 14), RED) + ln("M40 -54l3 -8", 2.5, "#5E3B22") + arrow(40, -20, 40, 30, O, 6) + "".join(ln(f"M{x} -70v-16", 2, "#9AA1B0") for x in (30, 50)) + fig(100, GROUND, 1, "sit", pick(BLUE, G), "open", flip=True)
@sc("satellite")
def _(): return z5_sky() + "".join(dot(x, y, 2, "#FFFFFF") for x, y in [(-150, -110), (150, -120), (100, 60), (-30, -110)]) + z5_earth(-60, 60, 110) + z5_sat(80, -60, 1.6) + ln("M-160 -60Q0 -140 150 -20", 2, "#9AA1B0").replace('stroke-linecap', 'stroke-dasharray="6 8" stroke-linecap')
@sc("vibrate")
def _(): return guitar_(0, -10, 2.3, -25) + "".join(ln(f"M{x} {y}q-6 10 0 20", 3) for x, y in [(-120, -40), (-134, -20), (60, -60), (74, -40)]) + note(110, -90, 30, P) + note(-120, -100, 26, BLUE) + note(140, -30, 22, G)
@sc("reflect")
def _(): return mirror_(80, -20, 2.4) + flashlight_(-120, 30, 1.2, -30) + ln("M-80 4L60 -40L-60 -110", 5, Y) + arrow(-30, -84, -60, -110, Y, 4) + sparkle(60, -40, 10)
@sc("absorb")
def _(): return S(ed(0, 60, 130, 14), "#9CC8F0") + S(rd(-50, -10, 100, 56, 8), "#F7C948") + "".join(S(cd(x, y, r), "#E8B830", 0) for x, y, r in [(-30, 10, 5), (0, 20, 6), (24, 4, 4), (30, 30, 5), (-20, 34, 4)]) + arrow(-90, 50, -70, 20, "#5EB4E8", 4) + arrow(90, 50, 70, 20, "#5EB4E8", 4) + hand(0, -50, 30, "#FFE3C8", 180)
@sc("evaporate")
def _(): return sun_(-120, -100, 28) + S(ed(30, 60, 110, 12), "#9CC8F0") + "".join(ln(f"M{x} 40q10 -14 0 -28t0 -28t0 -28", 3, "#9CC8F0") for x in (-20, 20, 60, 100)) + "".join(drop(x, y, 5, "#5EB4E8") for x, y in [(0, -80), (40, -100), (80, -76)]) + "".join(arrow(x, -40, x, -110, "#BFE3F7", 2) for x in (130,))
@sc("dissolve")
def _(): return S("M-60 -60H60L50 60H-50Z", "#DFF2FD") + S("M-54 -30H54L50 60H-50Z", "#BFE3F7", 2) + S(rd(-30, 30, 20, 20, 2), "#FFFFFF", 2) + S(rd(4, 40, 14, 14, 2), "#FFFFFF", 2).replace('<path', '<path opacity=".6"') + "".join(dot(x, y, 2, "#FFFFFF") for x, y in [(-10, 10), (20, 0), (30, 20), (-30, -6), (0, -14)]) + ln("M40 -100L10 40", 5, "#9AA1B0") + ln("M-20 -14q20 10 40 0", 2, "#FFFFFF") + S(rd(90, 20, 22, 22, 2), "#FFFFFF") + S(rd(116, 26, 16, 16, 2), "#FFFFFF") + arrow(84, 0, 64, -10, "#9AA1B0", 3)
@sc("mineral")
def _(): return table2_(0, GROUND, 300, 40) + rock2_(-90, 30, 70, 40, "#B8B0A6") + "".join(S(f"M{x} 30l-8 -40l8 -12l8 12Z", c) for x, c in [(-100, "#F4F1FA"), (-84, "#E8E4F4"), (-70, "#F4F1FA")]) + S("M-10 30l10 -30l20 6l10 24Z", "#C9A96E") + S("M60 30l6 -26l18 -6l14 20l-6 12Z", "#9AA1B0") + S(cd(130, 20, 10), "#E5484D") + magnifier_(40, -80, 1.2)
@sc("crystal")
def _(): return S(rd(-174, -131, 348, 201, 0), "#3A3442") + S("M-174 -131Q0 -60 174 -131Z", "#2A2630") + S(ed(-10, 60, 60, 12), "#5A5260", 0) + "".join(S(f"M{x} 60l{-w} -{h*.7}l{w} -{h*.3}l{w} {h*.3}Z", c) for x, w, h, c in [(-40, 10, 70, "#B9A6F0"), (-10, 14, 110, "#9B7FE0"), (20, 11, 80, "#B9A6F0"), (40, 8, 50, "#D4C6F7")]) + sparkle(-6, -60, 8, "#FFFFFF") + flashlight_(120, -30, 1, 200) + fig(150, GROUND, 1, "hold", pick(O, Y), "open", pick(O, B), flip=True)
@sc("layer")
def _(): return z5_cliff(-174, 80, -110, ["#E8C98A", "#C97F55", "#E5D3B0", "#9C6B4A", "#D9B07A", "#7A5A44"]) + fig(130, GROUND, 1, "point", pick(BLUE, G), "smile", flip=True)
@sc("surface")
def _(): return z5_water(-10, "#7FB8E8") + S(rd(-174, -10, 348, 141, 0), "#5E98D0").replace('<path', '<path opacity=".5"') + z5_leaf(-80, -12, 1.6, 10, "#E5A33E") + z5_leaf(20, -12, 1.4, -15, G) + z5_leaf(110, -12, 1.5, 20, RED) + fish(-40, 60, 1.2, O) + fish(80, 80, 1, Y) + ln("M-174 -10H174", 5, "#FFFFFF")
@sc("cycle")
def _(): return z5_water(40, "#5EB4E8") + S("M40 40L110 -40L174 30V40Z", "#8FAF6A") + sun_(-130, -100, 18) + cloud(30, -100, 1) + "".join(drop(x, -60, 6, "#5EB4E8") for x in (10, 30, 50)) + arrow(-110, 30, -90, -80, O, 4) + arrow(-60, -110, -20, -110, "#9AA1B0", 4) + arrow(130, -30, 120, 20, "#5EB4E8", 4) + arrow(90, 50, 10, 56, "#2F55B5", 4)
@sc("electricity")
def _(): return z5_house(-60, GROUND, 2.6, "#FFFFFF", "#9AA1B0") + z5_spanel(-90, -80, .7) + z5_spanel(-40, -76, .7) + ln("M-20 -60H90V-80", 3, "#3A4256") + S(cd(90, -100, 22), Y) + S(rd(82, -80, 16, 12, 2), "#9AA1B0", 2) + "".join(ln(f"M{90+30*math.cos(a)} {-100+30*math.sin(a)}l{10*math.cos(a)} {10*math.sin(a)}", 3, O) for a in (-2.6, -1.57, -.5, 0)) + sun_(-150, -120, 14) + S("M20 -10l-12 24h12l-8 20l22 -28h-12l8 -16Z", Y)
@sc("fuel")
def _(): return car_(-60, 60, 1.6, RED) + S(cd(80, -60, 46), "#FFFFFF") + ln("M50 -48a32 32 0 0 1 60 0", 4) + ln("M54 -44l-6 -3M106 -44l6 -3", 3, RED) + ln("M80 -48L54 -56", 4, RED) + dot(80, -48, 5) + S(rd(70, -36, 20, 14, 2), "#3A4256", 2) + ln("M74 -30h12", 2, "#FFFFFF") + fig(150, GROUND, .9, "stand", pick(BLUE, G), "sad", flip=True)
@sc("pollution")
def _(): return S(rd(-174, -131, 348, 201, 0), "#C9C6BC") + SCENE["factory"]() + "".join(S(blob(x, y, r, random.Random(x), .15), "#5A5560") for x, y, r in [(40, -130, 26), (80, -150, 30), (130, -140, 24)]) + fig(-130, GROUND, .9, "stand", pick(BLUE, G), "sad") + ln("M-150 -46q20 8 40 0", 3, "#FFFFFF")
@sc("renewable")
def _(): return S(rd(-174, 40, 348, 30, 0), "#9BD08A") + z5_turbine(-110, 40, .9, 10) + z5_turbine(-30, 40, 1.1, 50) + z5_turbine(50, 40, .8, 80) + z5_spanel(130, 60, 1) + sun_(130, -100, 20) + "".join(ln(f"M{x} {y}h30", 3, "#BFE3F7") for x, y in [(-170, -90), (-160, -70)])
@sc("toxic")
def _(): return mushroom_(-20, GROUND, 4) + S(f"M80 -110l40 70h-80Z", Y) + ln("M80 -90v26M80 -54v2", 6) + fig(140, GROUND, 1, "point", pick(BLUE, G), "open", kid=True, flip=True)
@sc("agriculture")
def _(): return S(rd(-174, -20, 348, 90, 0), "#9C6B4A") + "".join(ln(f"M-174 {y}H174", 4, "#7A5238") for y in (0, 20, 40, 60)) + "".join(S(f"M{x} {y}q-10 -14 0 -22q10 8 0 22Z", G, 2) for y in (-2, 18, 38, 58) for x in range(-160, 170, 40)) + tractor_(90, -20, 1) + fig(-120, -20, .8, "hold", "#3D6AE0", "smile") + hat(-120, -96, .8, Y) + sun_(130, -110, 14)
@sc("reservoir")
def _(): return S(rd(-174, -60, 260, 130, 0), "#5EB4E8") + z5_wavy(-170, -40, 240, "#FFFFFF") + z5_wavy(-150, 0, 200, "#BFE3F7") + S("M86 -70L120 -70L140 70H80Z", "#C9CED8") + ln("M90 -40H126M94 0H130M96 40H134", 2, "#9AA1B0") + S("M140 40q20 10 34 30H140Z", "#9CC8F0") + S("M-174 -80Q-100 -120 -40 -70H-174Z", "#8FAF6A") + cloud(-40, -110, .8, "#9AA1B0") + "".join(drop(x, -82, 4, "#5EB4E8") for x in (-60, -40, -20))
@sc("fertile")
def _(): return S(rd(-174, 20, 348, 111, 0), "#5A3A28") + "".join(dot(x, y, 2, "#7A5238") for x, y in [(-150, 50), (-80, 90), (10, 110), (90, 60), (150, 100), (-20, 60)]) + ln("M-60 90q20 -10 40 0t40 0", 6, "#F4A6BD") + "".join(S(f"M{x} 20q-30 -60 0 -90q30 30 0 90Z", G) + S(f"M{x} 20q30 -50 50 -50q-10 40 -50 50Z", "#5FAF72") for x in (-120, 0, 120)) + "".join(S(f"M{x-8} 30L{x} 70L{x+8} 30Z", O) for x in (-60, 60))
@sc("rural")
def _(): return S("M-174 -10Q-80 -80 0 -20Q80 -90 174 -20V70H-174Z", "#9BD08A") + S("M-174 30H174V70H-174Z", "#C9E3A0") + z5_house(-90, 0, 1.6, "#FFFFFF", RED) + S(rd(10, -30, 50, 40, 2), RED) + S("M6 -28L35 -56L64 -28Z", "#8B5A3C") + cow(100, 50, .7) + tree(150, -40, .8) + sun_(140, -110, 14) + ln("M-174 50H-60M-120 40v20M-90 40v20", 4, "#C68B59")
@sc("urban")
def _(): return building(-140, 20, 50, 140, "#C9CED8") + building(-80, 20, 60, 170, "#9CC8F0") + building(-15, 20, 50, 120, "#B9A6F0") + building(50, 20, 60, 180, "#F4A6BD") + building(120, 20, 60, 150, "#C9CED8") + S(rd(-174, 20, 348, 50, 0), "#5A6178", 2) + "".join(S(rd(x, 42, 18, 4, 0), "#FFFFFF", 0) for x in range(-170, 174, 40)) + car_(-60, 60, .5, RED) + car_(70, 60, .5, Y) + "".join(fig(x, GROUND + 10, .35, "walk", c, "smile") for x, c in [(-150, BLUE), (-120, RED), (10, G), (140, O)])
@sc("coastal")
def _(): return z5_water(20, "#5EB4E8") + S("M-174 20V-20Q-80 -30 20 0L60 20Z", "#F2D59A") + z5_house(-140, -10, 1.1, "#FFFFFF", BLUE) + z5_house(-90, -14, 1.2, "#FFF1DC", RED) + z5_house(-40, -6, 1, "#FFFFFF", O) + lighthouse_(130, 10, .8) + S("M30 50H90L80 62H40Z", RED) + ln("M60 50V20", 3) + S("M60 22L60 46L80 46Z", "#FFFFFF", 2) + bird(0, -90, 1, None, True)
@sc("tropical")
def _(): return sun_(140, -110, 20) + palm(-130, GROUND, 1.6) + "".join(z5_leaf(x, y, 2.2, r, c) for x, y, r, c in [(-40, 40, -60, G), (40, 50, 50, "#3E9B67"), (110, 40, -30, G), (-90, 30, 40, "#3E9B67")]) + ln("M-174 -100Q-60 -60 30 -110", 4, "#6B8E3A") + parrot_(20, -40, 1.4) + z5_flower(150, GROUND, .8, RED)
@sc("arctic")
def _(): return S(rd(-174, 30, 348, 40, 0), "#FFFFFF") + iceberg_(-110, 10, .8) + "".join(ln(f"M{x} {y}q40 -10 80 0t60 -6", 4, "#9CC8F0") for x, y in [(-170, -90), (-150, -50), (-170, -10)]) + fig(90, GROUND, 1.2, "stand", "#E5484D", "sad", flip=True) + "".join(snowflake(x, y, 6) for x, y in [(-40, -110), (20, -70), (150, -40), (0, -20)])
@sc("dense")
def _(): return "".join(tree(x, y, s) for x, y, s in [(-160, -10, 1.3), (-110, -30, 1.5), (-60, -14, 1.2), (-10, -34, 1.6), (40, -14, 1.3), (90, -30, 1.5), (140, -12, 1.3), (-140, 20, 1.1), (-30, 24, 1.1), (110, 24, 1.1), (160, 18, 1)]) + S(f"M-20 {GROUND}L0 30L20 {GROUND}Z", "#D9B88A", 2) + fig(-4, GROUND, .45, "walk", RED, "smile") + fig(12, GROUND, .45, "walk", BLUE, "smile")
@sc("rare")
def _(): return ln("M-60 -50H174", 9, "#8B5A3C") + S("M40 -58q-10 -40 20 -50q30 10 20 50Z", "#B9A6F0") + S("M40 -90q-40 -30 -60 0q30 4 60 0Z", "#F4A6BD") + S("M80 -90q50 -40 70 -4q-40 10 -70 4Z", "#5EB4E8") + S(cd(60, -110, 14), Y) + dot(64, -112, 3) + S("M72 -110l10 4l-10 4Z", O, 2) + S("M50 -122q-6 -20 8 -26q2 14 -8 26Z", RED, 2) + "".join(sparkle(x, y, 7) for x, y in [(0, -120), (130, -120), (110, -30)]) + fig(-120, GROUND, 1, "hold", pick(G, BLUE), "open") + S(rd(-102, -30, 26, 20, 3), "#3A4256") + S(cd(-89, -20, 6), "#9CC8F0", 2)
@sc("abundant")
def _(): return z5_water(-40, "#5EB4E8") + "".join(fish(x, y, s, c) for x, y, s, c in [(-140, -10, 1, O), (-90, 10, .9, Y), (-40, -20, 1.1, RED), (10, 0, .9, O), (60, -16, 1, Y), (110, 6, 1.1, RED), (150, -24, .8, O), (-120, 40, 1, RED), (-60, 50, .9, O), (0, 40, 1.1, Y), (50, 60, .9, RED), (110, 50, 1, O), (-150, 80, .9, Y), (80, 90, .9, Y), (-20, 90, 1, O)]) + S("M-174 -40Q-100 -70 -40 -50Q40 -80 174 -50V-40H-174Z", "#9BD08A", 2)
@sc("solid")
def _(): return S(ed(0, 56, 110, 14), "#FFFFFF") + z5_cube(-40, 56, 1.8) + z5_cube(40, 56, 1.4) + hand(-110, -50, 34, "#FFE3C8", 110) + "".join(ln(f"M{x} {y}l{dx} {dy}", 3) for x, y, dx, dy in [(-80, -40, 10, -8), (-76, -24, 14, 0), (-80, -8, 10, 8)])
@sc("liquid")
def _(): return S("M-120 -110H-40L-30 -60Q-36 -40 -70 -40H-110Z", "#9CC8F0") + ln("M-40 -100q20 0 16 24", 5) + S("M-34 -70Q20 -60 20 0L28 0Q30 -70 -34 -60Z", "#5EB4E8", 2) + S("M-20 0H70L60 70H-10Z", "#EAF4FF") + S("M-16 20H66L60 70H-10Z", "#5EB4E8", 2) + z5_wavy(-14, 20, 80, "#FFFFFF", 2) + "".join(drop(x, y, 5, "#5EB4E8") for x, y in [(10, 8), (40, 6)])
@sc("vertical")
def _(): return S(rd(-60, -131, 120, 201, 0), "#A8A29A") + "".join(S(ed(x, y, 6, 4), c, 2) for x, y, c in [(-30, -90, RED), (20, -60, Y), (-20, -20, G), (30, 20, BLUE), (-10, 50, O)]) + ln("M0 -131V-60", 2, "#E5A33E") + fig(10, -10, .9, "up", "#E5484D", "flat") + S("M-174 70H-60V-131", "#EAF4FF", 0) + ln("M-100 -110V60M-110 -100l10 -12l10 12", 3, "#9AA1B0") + ln("M-110 60H-90", 3, "#9AA1B0")
@sc("accurate")
def _(): return table2_(0, GROUND, 220, 40) + z5_scale(-40, 30, 2) + S(cd(-40, -14, 18), RED) + ln("M-40 -32l3 -8", 2.5, "#5E3B22") + S(cd(100, -60, 40), "#FFFFFF") + S(cd(100, -60, 28), RED, 2) + S(cd(100, -60, 16), "#FFFFFF", 2) + S(cd(100, -60, 6), RED, 2) + ln("M60 -100L98 -62", 4, "#8B5A3C") + S("M96 -60l-4 -14l14 4Z", Y, 2)
@sc("industry")
def _(): return z5_wall("#E8ECF2") + S(rd(-174, 30, 348, 20, 0), "#5A6178") + "".join(ln(f"M{x} 50v20", 4, "#3A4256") for x in range(-160, 174, 60)) + car_(-110, 30, .8, RED) + car_(-10, 30, .8, BLUE) + car_(90, 30, .8, "#FFFFFF") + robot_(40, -30, .7) + ln("M-60 -131V-60l20 20M140 -131V-70l-20 30", 6, O) + S(cd(-60, -60, 7), "#3A4256", 2) + S(cd(140, -70, 7), "#3A4256", 2)
@sc("economy")
def _(): return z5_house(-120, 30, 1.6, "#FFF1DC", RED) + building(0, 30, 60, 110, "#9CC8F0") + S(rd(70, -40, 80, 70, 2), "#C9CED8") + S(rd(140, -90, 14, 60, 0), "#9AA1B0") + ln("M-90 50Q0 80 110 50", 3, "#9AA1B0") + coin(-30, 62, 9, Y) + coin(60, 62, 9, Y) + arrow(-150, -40, 40, -120, G, 8) + ln("M-174 70H174", 3)
@sc("export")
def _(): return z5_water(30, "#5EB4E8") + S(rd(-174, 10, 120, 20, 0), "#9AA1B0") + ship(40, 30, 1.2) + "".join(car_(x, -8, .3, c) for x, c in [(0, RED), (24, Y), (48, BLUE), (72, "#FFFFFF")]) + arrow(110, 70, 170, 70, "#FFFFFF", 5) + building(-130, 10, 40, 60, "#C9CED8")
@sc("transport")
def _(): return S(rd(-174, 30, 348, 40, 0), "#5A6178") + "".join(S(rd(x, 48, 24, 4, 0), "#FFFFFF", 0) for x in range(-170, 174, 50)) + truck_(-60, 62, 1.2) + truck_(110, 62, .9, G) + "".join(box(x, -16, .6, "#D6A266") for x in (-90, -60)) + ln("M-174 -40Q-60 -60 174 -30", 3, "#9BD08A") + "".join(ln(f"M{x} 40h-20", 3, "#9AA1B0") for x in (-140, 30))
@sc("manufacture")
def _(): return z5_wall("#E8ECF2") + S(rd(-174, 20, 348, 16, 6), "#3A4256") + "".join(S(cd(x, 28, 6), "#9AA1B0", 2) for x in range(-160, 174, 40)) + "".join(teddy_(x, 20, .45) for x in (-130, -10, 110)) + "".join(S(rd(x - 16, -12, 32, 32, 4), c) for x, c in [(-70, RED), (50, Y)]) + ln("M-10 -131V-90l-14 20", 6, O) + S(cd(-10, -90, 7), "#3A4256", 2) + S(rd(130, -60, 44, 60, 2), "#C9CED8") + arrow(150, -10, 150, 10, G, 3)
@sc("profit")
def _(): return table2_(0, GROUND, 240, 50) + register_(-50, 20, 1.2) + S("M40 20q-40 0 -30 -40q10 -26 30 -30q20 4 30 30q10 40 -30 40Z", "#C9A06A") + ln("M30 -48l10 -6l10 6", 4, "#8B5A3C") + coin(40, -6, 12, Y) + z5_coins(100, 16, 5) + z5_bill(-120, -60, 1.2, -15) + z5_bill(130, -80, 1, 20) + fig(-140, GROUND, 1, "up", pick(G, BLUE), "open") + arrow(0, -60, 0, -120, G, 5)
@sc("income")
def _(): return fig(-80, GROUND, 1.2, "hold", "#3D6AE0", "open") + S(rd(-60, -50, 70, 42, 3), "#FFFFFF") + S("M-60 -50l35 22l35 -22", "#FFFFFF", 2) + z5_bill(-26, -76, 1, -10) + z5_bill(10, -88, 1, 12) + z5_bars(90, 40, [30, 50, 90], 22, 8, [G, G, G]) + arrow(150, 0, 150, -100, G, 6)
@sc("employee")
def _(): return building(0, -20, 200, 110, "#C9CED8") + S(rd(-174, -20, 348, 90, 0), "#F4EBDD", 0) + "".join(fig(x, GROUND, .7, "stand", c, "smile", h) + S(rd(x - 4, -20, 8, 10, 1), "#FFFFFF", 1.5) for x, c, h in [(-140, "#2E3650", B), (-90, "#2E3650", "#8B5A3C"), (-40, "#3D6AE0", B), (10, "#2E3650", O), (60, "#3D6AE0", B), (110, "#2E3650", "#8B5A3C"), (155, "#3D6AE0", B)])
@sc("budget")
def _(): return wallet_(-90, 20, 3.2) + coin(-40, 60, 10, Y) + coin(-16, 62, 8, Y) + suitcase_(90, GROUND, 1.2) + f'<g transform="rotate(-10 60 -70)">' + S(rd(30, -86, 60, 32, 3), Y) + ln("M70 -86v32", 2) + S(cd(48, -70, 6), O, 2) + "</g>" + S(rd(-160, -120, 100, 70, 3), "#FFFFFF") + z5_lines(-150, -108, 80, 4, 12) + ln("M-150 -64h60", 3, RED) + fig(160, GROUND, .8, "stand", pick(BLUE, G), "flat", flip=True)
@sc("increase")
def _(): return S(rd(-140, -120, 280, 190, 4), "#FFFFFF") + ln("M-120 50V-110M-120 50H130", 3) + z5_bars(10, 50, [20, 40, 70, 110, 150], 30, 14, [BLUE, BLUE, BLUE, BLUE, G]) + arrow(-100, 10, 110, -110, O, 7)
@sc("decrease")
def _(): return S(rd(-174, -131, 140, 100, 0), "#FFFFFF", 2) + z5_bars(-104, -40, [70, 50, 32, 14], 16, 6, [BLUE, BLUE, BLUE, RED]) + arrow(-160, -110, -70, -46, RED, 3) + z5_water(-20, "#7FB8E8") + fish(0, 20, 1.3, O) + fish(110, 50, 1, Y) + "".join(ln(f"M{x} {y}l10 10M{x+10} {y}l-10 10", 3, "#FFFFFF") for x, y in [(40, -4), (140, 0), (70, 80), (-120, 40)])
@sc("expand")
def _(): return S(rd(-174, 20, 348, 50, 0), "#9BD08A") + building(0, 30, 50, 130, "#9CC8F0") + building(-50, 30, 44, 90, "#C9CED8") + building(50, 30, 44, 100, "#B9A6F0") + building(-100, 30, 36, 60, "#F4A6BD").replace('<path', '<path opacity=".75"') + building(100, 30, 36, 64, "#F4A6BD").replace('<path', '<path opacity=".75"') + arrow(-120, 0, -170, 0, O, 5) + arrow(120, 0, 170, 0, O, 5) + arrow(0, 50, 0, 80, O, 3)

# ---- 26回目 ----
def k_jacket(x, y, s=1, col="#3D6AE0"):
    """上着(前あき・えり)。x,y はすそ中央。"""
    return (S(f"M{f(x-30*s)} {f(y)}V{f(y-58*s)}Q{f(x-30*s)} {f(y-70*s)} {f(x-14*s)} {f(y-72*s)}L{f(x)} {f(y-56*s)}L{f(x+14*s)} {f(y-72*s)}Q{f(x+30*s)} {f(y-70*s)} {f(x+30*s)} {f(y-58*s)}V{f(y)}Z", col)
            + ln(f"M{f(x)} {f(y-56*s)}V{f(y)}", 2.5) + "".join(S(cd(x + 5 * s, y - yy * s, 2.5 * s), Y, 1.5) for yy in (40, 24)))


def k_printer(x, y, s=1):
    return (S(rd(x - 50 * s, y - 40 * s, 100 * s, 40 * s, 6), "#C9CED8") + S(rd(x - 36 * s, y - 62 * s, 72 * s, 24 * s, 3), "#FFFFFF")
            + S(rd(x - 40 * s, y - 14 * s, 80 * s, 8 * s, 2), "#5A6178") + S(cd(x + 38 * s, y - 28 * s, 4 * s), G, 1.5))


def k_shopwin(x, y, w=150, h=90):
    """ショーウインドー(わく)。y は下。"""
    return S(rd(x - w / 2 - 6, y - h - 6, w + 12, h + 12, 3), "#8B5A3C") + S(rd(x - w / 2, y - h, w, h, 2), "#EAF4FF", 2)


def k_painting(x, y, w, h, kind=0):
    """額に入った絵。x,y は左上。"""
    inner = [S(f"M{f(x+4)} {f(y+h-4)}L{f(x+w*.4)} {f(y+h*.35)}L{f(x+w*.65)} {f(y+h*.7)}L{f(x+w*.8)} {f(y+h*.5)}L{f(x+w-4)} {f(y+h-4)}Z", G, 2) + S(cd(x + w * .75, y + h * .25, w * .1), Y, 2),
             S(cd(x + w / 2, y + h / 2, min(w, h) * .3), P, 2) + S(rd(x + w * .2, y + h * .6, w * .6, h * .25, 2), BLUE, 2),
             S(rd(x + 6, y + 6, w - 12, h - 12, 0), LAV, 2) + S(cd(x + w / 2, y + h / 2, min(w, h) * .2), O, 2)][kind % 3]
    return S(rd(x - 5, y - 5, w + 10, h + 10, 2), "#C68B59") + S(rd(x, y, w, h, 0), "#FFF6D6", 2) + inner


def k_mask(x, y, s=1, col="#9CD3C4"):
    """顔のマスク(頭の中心 x,y)。"""
    return S(rd(x - 11 * s, y + 2 * s, 22 * s, 11 * s, 4), col, 2)


def k_head(x, s=1, kid=False, pose="stand"):
    """fig の頭の中心 y(GROUND に立つとき)。"""
    hr = (20 if kid else 16) * s
    return GROUND - 64 * s - hr - 4 * s + (14 * s if pose == "sit" else 0)


def k_battery(x, y, s=1, n=4, col=G):
    o = S(rd(x - 30 * s, y - 16 * s, 60 * s, 32 * s, 5), "#FFFFFF") + S(rd(x + 30 * s, y - 7 * s, 6 * s, 14 * s, 2), "#FFFFFF", 2)
    return o + "".join(S(rd(x - 25 * s + i * 13.5 * s, y - 11 * s, 10 * s, 22 * s, 2), col, 0) for i in range(n))


def k_bill(x, y, s=1, rot=0):
    return z5_bill(x, y, s, rot)


def k_switch(x, y, on=True):
    return S(rd(x - 14, y - 22, 28, 44, 4), "#FFFFFF") + S(rd(x - 6, y - (14 if on else 0), 12, 14, 3), "#C9CED8", 2)


def k_bulb(x, y, s=1, on=True):
    o = S(f"M{f(x-8*s)} {f(y+10*s)}Q{f(x-22*s)} {f(y-6*s)} {f(x-14*s)} {f(y-22*s)}Q{f(x)} {f(y-36*s)} {f(x+14*s)} {f(y-22*s)}Q{f(x+22*s)} {f(y-6*s)} {f(x+8*s)} {f(y+10*s)}Z", Y if on else "#E4E6F0")
    o += S(rd(x - 8 * s, y + 10 * s, 16 * s, 10 * s, 2), "#9AA1B0", 2)
    if on:
        o += "".join(ln(f"M{f(x+28*s*math.cos(a))} {f(y-12*s+28*s*math.sin(a))}l{f(8*s*math.cos(a))} {f(8*s*math.sin(a))}", 3, O) for a in (-2.6, -1.57, -.5, 3.6, -.0))
    return o


def k_flagpole(x, y, col, h=110, col2=None):
    o = ln(f"M{f(x)} {f(y)}V{f(y-h)}", 3, "#8B5A3C") + S(rd(x, y - h, 46, 30, 0), col)
    if col2:
        o += S(rd(x + 15, y - h, 16, 30, 0), col2, 0) + ln(f"M{f(x+15)} {f(y-h)}v30M{f(x+31)} {f(y-h)}v30", 1.5)
    return o


def k_fountain(x, y, s=1):
    return (S(ed(x, y, 60 * s, 14 * s), "#9CC8F0") + S(rd(x - 6 * s, y - 50 * s, 12 * s, 46 * s, 2), "#C9CED8")
            + S(ed(x, y - 50 * s, 26 * s, 7 * s), "#C9CED8") + "".join(ln(f"M{f(x)} {f(y-56*s)}q{f(d*20*s)} {f(-30*s)} {f(d*36*s)} {f(16*s)}", 3, "#5EB4E8") for d in (-1, 1)))


def k_plate_food(x, y, s=1):
    return plate(x, y, s, S(cd(x - 10 * s, y - 2 * s, 10 * s), "#FFFFFF") + S(cd(x - 10 * s, y - 2 * s, 4 * s), Y, 1.5) + S(rd(x + 2 * s, y - 8 * s, 22 * s, 10 * s, 4), "#E0A458"))


def k_germ(x, y, s=1, col="#7FD98A"):
    return z5_germ(x, y, s, col)


def k_cross(x, y, r, col=RED, w=6):
    return ln(f"M{f(x-r)} {f(y-r)}L{f(x+r)} {f(y+r)}M{f(x+r)} {f(y-r)}L{f(x-r)} {f(y+r)}", w, col)


def k_check(x, y, r, col=G, w=6):
    return ln(f"M{f(x-r)} {f(y)}L{f(x-r*.3)} {f(y+r*.7)}L{f(x+r)} {f(y-r*.8)}", w, col)


def k_icon_person(x, y, s=1, col=BLUE):
    return S(cd(x, y - 8 * s, 6 * s), col, 1.5) + S(f"M{f(x-10*s)} {f(y+8*s)}Q{f(x)} {f(y-6*s)} {f(x+10*s)} {f(y+8*s)}Z", col, 1.5)


def k_bigphone(x, y, s=1, screen=""):
    """大きなスマホ(中心 x,y)。"""
    return S(rd(x - 34 * s, y - 62 * s, 68 * s, 124 * s, 10), "#2E3650") + S(rd(x - 28 * s, y - 52 * s, 56 * s, 102 * s, 4), "#FFFFFF", 2) + screen


@sc("jacket")
def _(): return fig(-40, GROUND, 1.2, "hold", "#E5484D", "smile", flip=False) + k_jacket(70, 50, 1.1, "#3D6AE0") + "".join(snowflake(x, y, 7) for x, y in [(-150, -100), (140, -110), (-110, -40), (150, -30), (20, -110)]) + window_(-130, 20, 60, 80, "#DDEFFF")
@sc("printer")
def _(): return table2_(0, GROUND, 200, 40) + k_printer(-10, 30, 1.3) + S(rd(-40, 0, 60, 4, 0), "#FFFFFF", 0) + fig(120, GROUND, 1.1, "point", pick(G, O), "sad", flip=True) + bubble(130, -90, "?", 26) + S(rd(-160, 0, 50, 30, 2), "#FFFFFF") + ln("M-150 15h30", 2, "#C9CED8")
@sc("boss")
def _(): return desk2_(-40, GROUND, 2.4) + laptop_(-60, -26, .5) + fig(-120, GROUND, 1.2, "give", "#2E3650", "smile", "#8B5A3C") + z5_sheet(-30, -40, 30, 38) + fig(90, GROUND, 1, "hold", pick(BLUE, G), "open", flip=True)
@sc("bruise")
def _(): return fig(0, GROUND, 1.5, "stand", pick(O, BLUE), "sad") + S(ed(-10, 30, 8, 6), "#8E6BB8", 1.5) + S(ed(-10, 30, 4, 3), "#5E4A8C", 0) + sweat(30, -60) + fig(110, GROUND, .9, "point", pick(G, BLUE), "open", flip=True) + S(rd(-160, 20, 50, 34, 4), "#FFFFFF") + ln("M-135 26v22M-146 37h22", 5, RED)
@sc("subway")
def _(): return S(rd(-174, -131, 348, 60, 0), "#A8A29A") + S("M-174 -71Q0 -150 174 -71V70H-174Z", "#5A6178") + S("M-150 70V0Q0 -100 150 0V70Z", "#2E3650", 0) + train2_(0, 50, 1, "#3D6AE0", 3) + ln("M-174 66H174", 4, "#9AA1B0")
@sc("lawn")
def _(): return S(rd(-174, 20, 348, 50, 0), "#7FD98A") + "".join(ln(f"M{x} 70l-3 -10M{x+6} 70l2 -9", 2, G) for x in range(-170, 174, 18)) + fig(-80, GROUND, .8, "run", RED, "open", kid=True) + fig(40, GROUND, .8, "kick", BLUE, "smile", kid=True) + ball(80, 56, 10, Y) + z5_house(120, 20, 1.2, "#FFFFFF", BLUE) + tree(-150, 10, 1.1)
@sc("hall")
def _(): return z5_wall("#E8E0F4") + S("M-174 -131H174V-40H-174Z", "#C95B6A", 0) + "".join(S(f"M{x} -131Q{x+20} -90 {x+40} -131", "#A83E52", 2) for x in range(-174, 174, 40)) + S(rd(-120, -40, 240, 20, 2), "#C68B59") + fig(-40, -40, .6, "hold", "#2E3650") + fig(40, -40, .6, "wave", P) + "".join(S(cd(x, 40, 12), c) for x, c in [(-150, B), (-110, "#8B5A3C"), (-70, B), (-30, O), (10, B), (50, "#8B5A3C"), (90, B), (130, O), (160, B)])
@sc("wire")
def _(): return ln("M-174 -40Q0 0 174 -40", 4, "#3A4256") + ln("M-174 -10Q0 30 174 -10", 4, "#3A4256") + S(rd(-160, -110, 14, 180, 2), "#8B5A3C") + S(rd(146, -110, 14, 180, 2), "#8B5A3C") + bird(-20, -36, 1.2, BLUE) + bird(40, -32, 1, Y) + cloud(80, -100, 1, "#FFFFFF")
@sc("reservation")
def _(): return table2_(30, GROUND, 180, 60) + S(rd(10, -14, 40, 22, 2), "#FFFFFF") + ln("M18 -6h24", 2, "#9AA1B0") + "".join(plate(x, 6, .4) for x in (-30, 90)) + fig(-130, GROUND, 1.1, "hold", pick(G, BLUE), "smile") + phone(-100, -40, .7) + bubble(-60, -100, "2", 26) + k_check(120, -80, 14)
@sc("area")
def _(): return "".join(building(x, 40, w, h, c) for x, w, h, c in [(-140, 60, 80, P), (-80, 50, 100, LAV), (-20, 60, 70, Y), (40, 50, 110, "#9CC8F0"), (100, 60, 80, O), (150, 40, 90, "#7FD98A")]) + "".join(S(rd(x - 25, 10, 50, 10, 2), c) for x, c in [(-140, RED), (-20, BLUE), (100, G)]) + S(rd(-174, 40, 348, 30, 0), "#C9CED8") + fig(-60, GROUND, .6, "walk", RED) + fig(70, GROUND, .6, "walk", BLUE, flip=True)
@sc("cash")
def _(): return register_(60, 40, 1.6) + table2_(40, GROUND, 220, 30) + hand(-60, -20, 36, "#FFE3C8", 70) + k_bill(-20, -40, 1.2, -10) + k_bill(-6, -54, 1.2, 8) + coin(20, 0, 10, Y) + coin(-10, 6, 9, Y) + fig(150, GROUND, .9, "stand", pick(G, O), "smile", flip=True)
@sc("crime")
def _(): return fig(-90, GROUND, 1, "run", "#3A4256", "flat") + S(rd(-106, -26, 32, 8, 2), B) + S(rd(-60, -20, 40, 30, 4), "#8B5A3C") + fig(90, GROUND, 1, "point", "#2E3650", "open", flip=True) + S(rd(76, -42, 28, 10, 3), "#2E3650") + ln("M76 -34h28", 3, Y) + "".join(ln(f"M{x} {y}h-22", 3, "#9AA1B0") for x, y in [(-130, -40), (-136, -20), (-130, 0)])
@sc("enemy")
def _(): return kitten_(-70, 50, 2.6, "#F0A35E") + mouse_(90, 50, 1.6) + ln("M-10 -40l10 -10l10 10l10 -10l10 10", 4, RED) + "".join(ln(f"M{x} -70l6 -12", 3, RED) for x in (-30, 40))
@sc("human")
def _(): return fig(-50, GROUND, 1.3, "hold", pick(BLUE, G), "smile") + dog_(50, GROUND, 1.6) + heart(0, -90, 1.4, RED)
@sc("mistake")
def _(): return S(rd(-90, -120, 180, 180, 3), "#FFFFFF") + "".join(ln(f"M-70 {y}h100", 2.5, "#9AA1B0") + (k_check(55, y, 9, RED, 4) if y != -40 else k_cross(55, y, 9, RED, 4)) for y in (-90, -65, -40, -15, 10, 35)) + pencil_(110, 20, 1.4, 30) + fig(-140, GROUND, .8, "stand", pick(O, G), "sad", kid=True) + sweat(-120, -40)
@sc("reason")
def _(): return door_(-100, GROUND, 1) + fig(-30, GROUND, 1, "stand", pick(O, G), "sad", kid=True) + sweat(-12, -50) + fig(90, GROUND, 1.2, "point", "#2E3650", "flat", flip=True) + bubble(110, -100, "?", 28) + wall_clock(0, -100, .8)
@sc("truth")
def _(): return fig(-70, GROUND, 1.1, "stand", pick(G, O), "sad", kid=True) + hand(-56, -14, 18, "#FFE3C8") + vase2_(-120, GROUND, 1, True) + fig(70, GROUND, 1.3, "stand", P, "smile", flip=True) + heart(0, -80, 1.3, RED)
@sc("arrival")
def _(): return S(rd(-174, 30, 348, 40, 0), "#C9CED8") + train2_(-60, 30, 1, "#3D6AE0", 2) + arrow(-170, -100, -60, -100, O, 6) + fig(90, GROUND, .8, "wave", RED) + fig(140, GROUND, .8, "stand", BLUE) + wall_clock(110, -100, .6)
@sc("center")
def _(): return S(rd(-174, 20, 348, 50, 0), "#9BD08A") + ln("M-174 45H174M0 20V70", 14, "#E8D6B0") + k_fountain(0, 40, 1.3) + tree(-140, 0, 1) + tree(140, 0, 1) + bench2_(-80, 56, .8) + bench2_(80, 56, .8)
@sc("comedy")
def _(): return tvset_(0, -10, 1.6, S(cd(-20, -70, 10), Y, 2) + ln("M-26 -66q6 6 12 0", 2) + S(cd(25, -66, 10), P, 2) + ln("M19 -62q6 6 12 0", 2)) + sofa(0, 60, 1) + fig(-50, 46, .7, "up", pick(O, G), "open", kid=True) + fig(50, 46, .7, "up", BLUE, "open", kid=True)
@sc("custom")
def _(): return f'<g transform="rotate(22 -80 {GROUND})">' + fig(-80, GROUND, 1.2, "stand", "#2E3650", "smile") + '</g>' + f'<g transform="rotate(-22 80 {GROUND})">' + fig(80, GROUND, 1.2, "stand", P, "smile", flip=True) + '</g>' + S("M-174 -60H-130V70H-174Z", "#F4EBDD") + ln("M-174 -20H-130M-174 20H-130M-152 -60V70", 2, "#C9A06A")
@sc("display")
def _(): return z5_wall("#FFF1DC") + k_shopwin(0, 40, 220, 120) + "".join(cake(x, 30, .7) for x in (-70, 0, 70)) + S(rd(-110, 30, 220, 10, 0), "#C9CED8") + fig(140, GROUND, .8, "point", pick(G, BLUE), "open", kid=True, flip=True)
@sc("exhibition")
def _(): return z5_wall("#F4F4F4") + k_painting(-150, -110, 80, 60, 0) + k_painting(-40, -120, 80, 80, 1) + k_painting(80, -100, 70, 50, 2) + fig(-100, GROUND, .9, "stand", pick(G, O)) + fig(20, GROUND, .9, "point", BLUE) + fig(120, GROUND, .8, "stand", P, kid=True) + ln("M-174 30H174", 2, "#C9CED8")
@sc("grade")
def _(): return S(rd(-80, -120, 160, 180, 3), "#FFFFFF") + z5_lines(-60, -60, 120, 6, 16) + S(cd(40, -92, 24), "#FFFFFF", 0) + ln("M24 -92a16 16 0 1 0 32 0a16 16 0 1 0 -32 0", 5, RED) + "".join(sparkle(x, y, 8) for x, y in [(-110, -100), (110, -40), (100, -110)]) + fig(-130, GROUND, .9, "up", pick(O, G), "open", kid=True)
@sc("image")
def _(): return S(rd(-110, -120, 220, 140, 6), "#3A4256") + S(rd(-100, -110, 200, 120, 2), "#9CC8F0", 2) + S("M-100 10L-40 -50L0 -10L40 -70L100 10Z", G, 2) + sun_(60, -80, 12) + S(rd(-14, 20, 28, 26, 0), "#5A6178") + S(rd(-50, 46, 100, 10, 3), "#5A6178")
@sc("lawyer")
def _(): return S(rd(40, -10, 130, 80, 2), "#8B5A3C") + fig(110, -10, .9, "stand", B, "flat", "#9AA1B0") + gavel_(140, -40, .8, -40) + fig(-80, GROUND, 1.2, "point", "#2E3650", "open") + S(rd(-140, 20, 40, 30, 3), "#8B5A3C") + ln("M-128 20v-6h16v6", 3)
@sc("nation")
def _(): return "".join(k_flagpole(x, GROUND, c, 120, c2) for x, c, c2 in [(-160, RED, None), (-100, "#FFFFFF", None), (-40, BLUE, "#FFFFFF"), (20, G, Y), (80, Y, None), (130, "#FFFFFF", RED)]) + S(cd(-77, -36, 8), RED, 1.5)
@sc("parade")
def _(): return "".join(fig(x, GROUND, .8, "walk", c, "smile") for x, c in [(-130, RED), (-60, BLUE), (10, RED), (80, BLUE)]) + ln("M-130 -60V-120", 3, "#8B5A3C") + S("M-130 -120h40v26h-40Z", Y) + S(cd(10, 20, 14), "#FFFFFF") + ln("M0 10l20 20", 2) + "".join(S(rd(x, y, 6, 6, 1), c, 0) for x, y, c in [(-90, -100, P), (-20, -120, Y), (40, -90, G), (120, -110, P), (150, -60, Y), (60, -120, BLUE)]) + fig(150, GROUND, .7, "wave", G, kid=True)
@sc("poetry")
def _(): return S("M-120 -60Q-60 -80 0 -60V50Q-60 30 -120 50Z", "#FFFFFF") + S("M0 -60Q60 -80 120 -60V50Q60 30 0 50Z", "#FFFFFF") + "".join(ln(f"M{x} {y}h{w}", 2.5, "#9AA1B0") for x, y, w in [(-100, -40, 60), (-100, -20, 80), (-100, 0, 50), (-100, 20, 70), (20, -40, 70), (20, -20, 50), (20, 0, 80), (20, 20, 40)]) + ln("M130 -120Q100 -60 90 0", 3) + S("M130 -120Q170 -100 120 -50Q110 -90 130 -120Z", "#F4EBDD") + note(-140, -90, 26, P) + sparkle(150, 20, 8)
@sc("priest")
def _(): return S("M-60 70V-60L0 -110L60 -60V70Z", "#F4EBDD") + S(rd(-12, -150, 24, 50, 0), "#F4EBDD", 0) + ln("M0 -131v-14M-6 -138h12", 3) + S("M-20 70V20Q0 0 20 20V70Z", "#8B5A3C") + S(cd(0, -50, 14), "#9CC8F0") + fig(-110, GROUND, 1.2, "hold", B, "smile", "#9AA1B0") + S(rd(-116, -38, 12, 8, 1), "#FFFFFF", 1.5)
@sc("reminder")
def _(): return fridge_(-20, GROUND, 1.6) + S(rd(-30, -150, 50, 44, 2), Y) + z5_lines(-24, -138, 36, 3, 9) + S(rd(10, -70, 40, 36, 2), P) + ln("M20 -60h20M20 -50h14", 2) + fig(110, GROUND, 1, "point", pick(G, O), "open", flip=True) + bubble(130, -100, "!", 26)
@sc("shelter")
def _(): return S(cd(0, -60, 90), G) + S(rd(-12, -10, 24, 80, 3), "#8B5A3C") + fig(-40, GROUND, .9, "stand", RED, "smile") + fig(40, GROUND, .9, "stand", BLUE, "smile", flip=True) + "".join(drop(x, y, 6, "#5EB4E8") for x, y in [(-150, -100), (-130, -40), (-160, 10), (140, -90), (160, -30), (130, 20), (-110, -120), (110, -120)]) + cloud(-130, -120, .8, "#C9CED8") + cloud(130, -125, .8, "#C9CED8")
@sc("spirit")
def _(): return "".join(fig(x, GROUND, .9, "up", c, "open") for x, c in [(-120, RED), (-40, RED), (40, RED), (120, RED)]) + S("M-16 -120h32v20q0 16 -16 16q-16 0 -16 -16Z", Y) + ln("M0 -84v14M-10 -70h20", 4, "#C9A06A") + "".join(sparkle(x, y, 8) for x, y in [(-150, -100), (150, -100), (-70, -120), (70, -120)])
@sc("surgeon")
def _(): return z5_wall("#E6F5EC") + S(rd(20, -10, 110, 40, 4), "#FFFFFF") + S(ed(75, -10, 40, 8), "#C9CED8", 2) + ln("M75 -10V-50h20v10", 5, "#9AA1B0") + drop(95, -30, 5, "#5EB4E8") + drop(95, -16, 4, "#5EB4E8") + fig(-20, GROUND, 1.3, "hold", "#5EB4A0", "flat") + k_mask(-20, k_head(-20, 1.3), 1.3) + S("M-38 -46q18 -16 36 0v-8q-18 -14 -36 0Z", "#5EB4A0", 2)
@sc("thief")
def _(): return f'<g transform="scale(-1 1)">' + fig(-30, GROUND, 1.2, "run", "#3A4256", "flat") + '</g>' + S(rd(14, k_head(0, 1.2) - 4, 32, 9, 2), B) + S("M-30 -40h50l-6 50h-38Z", "#C95B6A") + ln("M-20 -40q15 -20 30 0", 3) + "".join(ln(f"M{x} {y}h40", 3, "#9AA1B0") for x, y in [(80, -30), (90, -10), (80, 10)]) + S(rd(-160, -90, 60, 80, 2), "#9CC8F0") + ln("M-160 -90l60 80", 3)
@sc("trick")
def _(): return fig(-60, GROUND, 1.2, "give", "#2E3650", "smile") + tophat_(-60, k_head(-60, 1.2) - 14, 1.1) + "".join(f'<g transform="rotate({r} {x} {y})">' + S(rd(x - 12, y - 18, 24, 36, 3), "#FFFFFF") + heart(x, y + 4, .5, RED) + '</g>' for x, y, r in [(10, -70, -20), (40, -90, 0), (70, -70, 20)]) + fig(130, GROUND, .8, "up", pick(O, G), "open", kid=True, flip=True)
@sc("vocabulary")
def _(): return book2_(-90, 40, 2.4, BLUE, 8) + fig(-90, 20, .7, "sit", pick(O, G), "smile", kid=True) + "".join(S(rd(x - 18, y - 14, 36, 28, 6), c) + z5_lines(x - 10, y - 4, 20, 2, 8, "#FFFFFF", 2.5) for x, y, c in [(0, -60, Y), (60, -90, P), (120, -60, "#7FD98A"), (80, -20, LAV), (140, -110, "#9CC8F0"), (30, -110, O)]) + arrow(-40, -40, -10, -60, G, 3)
@sc("coworker")
def _(): return table2_(0, GROUND, 260, 50) + "".join(fig(x, GROUND, .85, "sit", c, "smile", h) for x, c, h in [(-100, "#2E3650", B), (-30, "#3D6AE0", "#8B5A3C"), (40, "#2E3650", O), (110, "#E5484D", B)]) + "".join(bowl(x + 28, 18, .45, "#FFFFFF") for x in (-100, -30, 40, 110)) + building(-150, -40, 40, 90, "#C9CED8")
@sc("researcher")
def _(): return z5_coat(-60, 1.2, "open") + magnifier_(10, -30, 1.1) + S(rd(50, 30, 50, 40, 3), "#C68B59") + ln("M75 30V-30", 3, G) + "".join(z5_leaf(75, y, 1.6, r) for y, r in [(-10, -40), (-30, 40), (-50, -30)]) + z5_flower(75, -50, 1, P) + S(rd(120, -40, 40, 50, 2), "#FFFFFF") + z5_lines(126, -30, 28, 3, 10)
@sc("banner")
def _(): return "".join(fig(x, GROUND, .9, "up", c, "open") for x, c in [(-130, BLUE), (-50, BLUE), (30, BLUE), (110, BLUE)]) + S("M-150 -100Q0 -80 140 -100V-50Q0 -30 -150 -50Z", Y) + "".join(S(cd(x, -72, 9), BLUE, 2) for x in (-110, -60, -10, 40, 90)) + ln("M-150 -100V-40M140 -100V-40", 3, "#8B5A3C")
@sc("collar")
def _(): return shirt(0, 10, 2.6, "#FFFFFF") + "".join(S(cd(x, y, r), "#8B6A4F", 0) for x, y, r in [(-24, -56, 4), (-16, -50, 3), (20, -54, 4), (28, -58, 3)]) + S("M-40 -66L-20 -40L0 -66M0 -66L20 -40L40 -66", "none") + fig(130, GROUND, .9, "point", pick(G, O), "open", flip=True) + sparkle(-60, -80, 7, RED)
@sc("fabric")
def _(): return "".join(S(rd(x - 20, -110, 40, 180, 4), c) + ln(f"M{x-20} -80h40M{x-20} -40h40M{x-20} 0h40", 2, "#FFFFFF") for x, c in [(-150, P), (-100, "#9CC8F0"), (-50, Y), (0, "#7FD98A")]) + table2_(100, GROUND, 140, 50) + S("M50 8Q100 -6 150 8V20H50Z", "#C95B6A") + fig(110, GROUND, 1, "hold", pick(G, BLUE), "smile", flip=True) + scissors_(130, -10, .6, 20)
@sc("menu")
def _(): return table2_(0, GROUND, 200, 50) + fig(-40, GROUND, 1.1, "sit", pick(O, G), "open") + S(rd(-60, -60, 50, 64, 3), "#8B2E3C") + S(rd(-54, -54, 38, 52, 2), "#FFF6D6", 2) + z5_lines(-48, -46, 26, 4, 10) + fig(110, GROUND, 1, "stand", "#FFFFFF", "smile", flip=True) + S(rd(98, -40, 24, 40, 2), "#2E3650", 2) + cup(40, 8, .7, BLUE)
@sc("sunscreen")
def _(): return S(rd(-174, -40, 348, 40, 0), "#5EB4E8") + z5_wavy(-174, -40, 348, "#FFFFFF", 3) + S(rd(-174, 0, 348, 70, 0), "#F2D59A") + sun_(140, -100, 20) + fig(-30, GROUND, 1.2, "hold", "#E5484D", "smile") + S(rd(14, -40, 20, 40, 6), Y) + S(rd(18, -50, 12, 12, 2), O) + "".join(S(ed(x, y, 6, 4), "#FFFFFF", 1.5) for x, y in [(-30, -40), (-44, -20)]) + ln("M-130 0V70", 4, "#8B5A3C") + umbrella(-130, 0, 1.4, P)
@sc("windowsill")
def _(): return z5_wall("#FFF1DC") + window2_(0, 10, 200, 150, False) + S(rd(-120, 10, 240, 16, 2), "#C68B59") + kitten_(10, 10, 2.4, "#9AA1B0") + zz(70, -40, 16) + z5_flower(-80, 10, 1.2, RED) + S(rd(-94, -6, 28, 18, 3), "#E0A458")
@sc("commuter")
def _(): return S(rd(-174, -131, 348, 201, 0), "#EAF4FF") + "".join(window_(x, -40, 70, 70, "#9CC8F0") for x in (-110, 0, 110)) + "".join(fig(x, GROUND, .9, "stand", c, m, h) for x, c, m, h in [(-150, "#2E3650", "flat", B), (-100, "#3D6AE0", "tired", "#8B5A3C"), (-50, "#2E3650", "flat", B), (0, "#E5484D", "tired", O), (50, "#2E3650", "flat", B), (100, "#3D6AE0", "flat", "#8B5A3C"), (150, "#2E3650", "tired", B)]) + ln("M-174 -110H174", 4, "#9AA1B0") + "".join(ln(f"M{x} -110v20", 3, "#9AA1B0") + S(cd(x, -84, 6), "#FFFFFF", 2) for x in (-120, -40, 40, 120))
@sc("note")
def _(): return table2_(0, GROUND, 240, 50) + S(rd(-30, -4, 70, 14, 1), "#FFF6D6") + f'<g transform="rotate(-8 0 -20)">' + S(rd(-40, -60, 80, 56, 2), "#FFF6D6") + z5_lines(-30, -48, 56, 3, 12) + heart(24, -20, .6, RED) + '</g>' + pencil_(80, -10, 1, -60) + cup(-90, 8, .8, BLUE)
@sc("brunch")
def _(): return table2_(0, GROUND, 260, 50) + plate(-60, 8, 1.1, S(cd(-70, 2, 12), "#FFFFFF") + S(cd(-70, 2, 5), Y, 1.5) + S(rd(-56, -4, 30, 10, 4), "#E0A458")) + "".join(S(ed(40, y, 32, 8), "#E0A458") for y in (8, 0, -8)) + S(rd(28, -20, 24, 8, 2), Y) + cup(110, 8, .8, "#FFFFFF") + sun_(-140, -100, 18) + window_(0, -60, 90, 70, "#DDEFFF")
@sc("moonlight")
def _(): return S(rd(-174, -131, 348, 261, 0), "#22305A") + S(cd(80, -90, 26), "#FFF6D6") + S(rd(-174, 0, 348, 70, 0), "#33507A") + "".join(ln(f"M{80-w} {y}h{2*w}", 3, "#FFF6D6") for y, w in [(14, 24), (30, 18), (46, 12), (60, 8)]) + S("M-174 0L-120 -60L-60 0Z", "#2E3650") + S("M-90 0L-20 -80L40 0Z", "#2E3650") + "".join(sparkle(x, y, 5) for x, y in [(-140, -110), (-40, -120), (20, -100), (150, -120), (140, -50)])
@sc("boredom")
def _(): return sofa(0, 50, 1.1) + fig(0, 40, 1.1, "sit", pick(O, G), "flat") + S(ed(0, k_head(0, 1.1, pose="sit") + 8, 6, 8), B, 0) + wall_clock(-110, -100, .7) + ln("M90 -90h40M100 -70h30", 3, "#9AA1B0") + "".join(dot(x, -110, 4) for x in (100, 115, 130)) + tvset_(130, 40, .6)
@sc("follower")
def _(): return k_bigphone(-80, -30, 1.1, S(cd(-80, -60, 18), P, 2) + z5_lines(-100, -30, 40, 2, 10)) + "".join(k_icon_person(x, y, 1.1, c) for x, y, c in [(20, -100, BLUE), (60, -110, O), (100, -100, G), (140, -110, P), (30, -60, Y), (70, -70, BLUE), (110, -60, O), (150, -70, G), (40, -20, P), (80, -30, G), (120, -20, BLUE), (160, -30, O)]) + arrow(-30, -30, 0, -40, G, 3)
@sc("takeoff")
def _(): return S(rd(-174, 40, 348, 30, 0), "#5A6178") + "".join(S(rd(x, 52, 30, 5, 0), "#FFFFFF", 0) for x in range(-170, 174, 60)) + f'<g transform="rotate(-20 0 -20)">' + plane(0, -20, 1.5) + '</g>' + "".join(ln(f"M{x} {y}l-30 10", 3, "#9AA1B0") for x, y in [(-80, 10), (-90, 30), (-70, 40)]) + cloud(120, -110, .9, "#FFFFFF") + S(rd(120, -10, 30, 50, 2), "#C9CED8")
@sc("maze")
def _(): return S(rd(-150, -120, 300, 190, 4), "#9BD08A") + ln("M-150 -80H60M100 -120V-40H-110V20H80V-10M-110 60H150M140 -80V30M-60 -40V-10M20 20V60", 9, "#3E7D55") + fig(-80, 40, .5, "walk", RED, "open", kid=True) + fig(110, -50, .5, "stand", BLUE, "sad", kid=True) + bubble(130, -100, "?", 18)
@sc("appear")
def _(): return rainbow_(0, 70, 140) + cloud(-130, -100, .9, "#C9CED8") + "".join(drop(x, y, 5, "#5EB4E8") for x, y in [(-150, -60), (-120, -40)]) + sun_(130, -100, 18) + fig(-30, GROUND, .8, "point", pick(O, G), "open", kid=True) + umbrella(-60, -20, .7, P)
@sc("cause")
def _(): return cloud(-80, -110, 1.3, "#7A8396") + cloud(60, -115, 1.2, "#7A8396") + lightning_(0, -80) + "".join(ln(f"M{x} {y}l-14 26", 3, "#5EB4E8") for x, y in [(-140, -80), (-100, -60), (100, -70), (140, -90)]) + f'<g transform="rotate(70 -40 {GROUND})">' + tree(-40, 0, 1.2) + '</g>' + z5_house(110, GROUND, 1.4, "#FFFFFF", "#9AA1B0") + z5_crack(100, 40, 1)
@sc("delay")
def _(): return S(rd(-174, 30, 348, 40, 0), "#C9CED8") + plane(-60, 10, 1.4) + "".join(snowflake(x, y, 8) for x, y in [(-140, -110), (-60, -80), (20, -110), (100, -80), (150, -120), (-110, -40)]) + wall_clock(110, -30, .7) + fig(150, GROUND, .8, "stand", pick(O, G), "sad", flip=True) + S("M-100 -30h80", "none")
@sc("expect")
def _(): return cloud(-60, -100, 1.2, "#C9CED8") + cloud(60, -90, 1, "#C9CED8") + fig(-50, GROUND, 1.2, "point", pick(G, BLUE), "flat") + S(cd(80, -10, 40), "#FFFFFF") + S(cd(50, 30, 8), "#FFFFFF") + S(cd(36, 46, 5), "#FFFFFF") + umbrella(80, -10, .8, BLUE) + "".join(drop(x, y, 4, "#5EB4E8") for x, y in [(60, 10), (100, 8)])
@sc("manage")
def _(): return S(rd(-20, -20, 194, 90, 0), "#B9A6F0") + "".join(S(rd(x, y, 20, 12, 3), c) for x, y, c in [(0, 40, RED), (40, 10, Y), (20, 20, BLUE), (60, -4, G)]) + fig(60, -20, 1, "up", pick(O, G), "open") + "".join(sparkle(x, y, 8) for x, y in [(20, -110), (110, -110)]) + flag_(140, -20, .8, RED) + sweat(84, -96) + fig(-110, GROUND, .9, "point", pick(BLUE, G), "open")
@sc("prevent")
def _(): return z5_wall("#E6F5EC") + S(rd(-60, 10, 120, 30, 4), "#FFFFFF") + ln("M0 10V-30h20v10", 5, "#9AA1B0") + "".join(drop(x, y, 4, "#5EB4E8") for x, y in [(20, -10), (16, 4)]) + hand(-20, -14, 36, "#FFE3C8", 30) + hand(20, -14, 36, "#FFE3C8", -30) + "".join(S(cd(x, y, 5), "#FFFFFF", 1.5) for x, y in [(-6, -30), (6, -24), (0, -40)]) + "".join(k_germ(x, y, 1) + k_cross(x, y, 16, RED, 4) for x, y in [(-120, -60), (120, -70)])
@sc("reduce")
def _(): return "".join(S(rd(x - 24, 70 - h, 48, h, 3), "#9AA1B0") + ln(f"M{x-24} {70-h+10}h48", 2, "#5A6178") for x, h in [(-110, 140), (-30, 100), (50, 60), (130, 30)]) + arrow(-130, -100, 140, 0, G, 6) + fig(160, GROUND, .6, "up", pick(O, G), "smile", kid=True)
@sc("ruin")
def _(): return cloud(-60, -110, 1.3, "#7A8396") + cloud(80, -110, 1.2, "#7A8396") + "".join(drop(x, y, 6, "#5EB4E8") for x, y in [(-150, -60), (-110, -40), (-70, -70), (-30, -50), (10, -70), (50, -40), (90, -70), (130, -50), (150, -10)]) + S("M-120 60L-40 40L80 50L10 70Z", "#E5484D") + S(rd(-30, 30, 40, 26, 3), "#C68B59") + cake(40, 50, .5) + fig(130, GROUND, .9, "stand", pick(O, G), "sad", flip=True) + fig(-140, GROUND, .8, "stand", pick(BLUE, G), "sad", kid=True)
@sc("supply")
def _(): return z5_house(-140, 30, 1, "#FFFFFF", RED) + cow(-120, 60, .8) + truck_(0, 60, 1.1, "#FFFFFF") + "".join(S(rd(x, 8, 12, 20, 3), "#FFFFFF") + ln(f"M{x} 14h12", 2, BLUE) for x in (-22, -6, 10)) + arrow(50, 20, 100, 20, O, 4) + building(140, 40, 50, 90, "#9CC8F0")
@sc("amuse")
def _(): return fig(0, GROUND, 1.3, "wave", "#F7C948", "smile") + S(cd(0, k_head(0, 1.3) + 4, 5), RED) + S("M-16 -92L0 -126L16 -92Z", P) + "".join(fig(x, GROUND, .7, "up", c, "open", kid=True) for x, c in [(-130, BLUE), (-80, G), (90, O), (140, P)]) + "".join(note(x, y, 22, c) for x, y, c in [(-50, -110, BLUE), (60, -100, RED)])
@sc("confirm")
def _(): return f'<g transform="rotate(-8 0 -40)">' + ticket(0, -40, 2.2) + '</g>' + S(cd(70, -70, 26), G) + k_check(70, -72, 12, "#FFFFFF", 6) + fig(-120, GROUND, 1, "point", pick(O, BLUE), "smile") + fig(120, GROUND, .9, "stand", "#2E3650", "smile", flip=True)
@sc("recover")
def _(): return bed_(-90, 50, 1.2, LAV) + fig(-100, 30, .8, "sit", pick(O, G), "sad") + thermo_(-40, -60, .8) + arrow(-20, -10, 40, -10, G, 6) + fig(110, GROUND, 1.2, "up", pick(O, G), "open") + sun_(150, -110, 14)
@sc("turn off")
def _(): return z5_wall("#33305A") + k_bulb(-40, -70, 1.6, False) + ln("M-40 -131V-110", 3) + k_switch(80, -40, False) + hand(80, -6, 26, "#FFE3C8", 0) + door_(150, GROUND, .8) + crescent(-130, -100, .7)
@sc("check out")
def _(): return z5_wall("#FFF1DC") + fig(110, GROUND, 1.1, "stand", "#2E3650", "smile", flip=True) + S(rd(-20, -10, 190, 80, 3), "#8B5A3C") + bell_(50, -10, .6) + fig(-60, GROUND, 1.1, "wave", pick(G, O), "smile") + suitcase_(-120, GROUND, 1) + arrow(-110, -70, -170, -70, O, 5) + wall_clock(-40, -110, .5)
@sc("sign up")
def _(): return S(rd(-140, -110, 120, 150, 3), "#FFFFFF") + z5_lines(-120, -90, 80, 5, 18) + "".join(S(rd(-124, y - 6, 10, 10, 1), "#FFFFFF", 2) for y in (-90, -54)) + k_check(-119, -91, 6, G, 3) + pencil_(-10, -40, 1.4, -30) + S(rd(20, 20, 154, 50, 4), "#5EB4E8") + z5_wavy(24, 20, 146, "#FFFFFF", 2) + fig(100, 40, .7, "up", "#E5484D", "open", kid=True)
@sc("take part")
def _(): return "".join(fig(x, GROUND, .75, "run", c, "open") + S(rd(x - 7, 26, 14, 12, 1), "#FFFFFF", 1.5) for x, c in [(-140, RED), (-80, BLUE), (-20, G), (40, O), (100, P)]) + ln("M150 70V-80", 4, "#8B5A3C") + S("M150 -80h24v30h-24Z", "#FFFFFF") + ln("M-174 40H174", 2, "#FFFFFF")
@sc("take over")
def _(): return stove_(0, GROUND, 1) + pot_(0, -20, .9) + fig(-100, GROUND, 1.1, "give", P, "smile", hair="#8B5A3C") + fig(90, GROUND, .9, "hold", O, "open", kid=True, flip=True) + spatula_(60, -40, .8) + arrow(-60, -110, 40, -110, G, 4)
@sc("move on")
def _(): return S("M-150 -100Q-80 -120 -10 -100V60Q-80 40 -150 60Z", "#FFFFFF") + z5_lines(-130, -80, 100, 6, 20) + S("M-10 -100Q40 -140 90 -90L60 60Q20 30 -10 60Z", "#F4EBDD") + arrow(100, -40, 170, -40, G, 6) + S("M-10 -100Q60 -120 130 -100V60Q60 40 -10 60Z", "#FFFFFF").replace('<path', '<path opacity="0"')
@sc("bring up")
def _(): return fig(-60, GROUND, 1.2, "hold", "#9B7BC7", "smile", "#C9CED8") + fig(40, GROUND, .7, "stand", pick(O, G), "smile", kid=True, flip=True) + heart(-10, -100, 1, RED) + z5_house(130, GROUND, 1.2, "#FFF1DC", RED) + "".join(ln(f"M{x} 70v-{h}", 3, G) for x, h in [(-150, 20), (-140, 30)])
@sc("shut down")
def _(): return building(0, GROUND, 220, 120, "#C9CED8") + S(rd(-110, -110, 30, 60, 0), "#9AA1B0") + S(rd(-30, 10, 60, 60, 0), "#5A6178") + "".join(ln(f"M{x} 10V70", 3, "#3A4256") for x in (-20, -10, 0, 10, 20)) + S("M-50 -10L50 50", "none") + S(rd(-10, 30, 20, 16, 3), Y) + ln("M-6 30v-8q6 -8 12 0v8", 3) + k_cross(130, -100, 18, RED, 6) + S(cd(-95, -120, 8), "#C9CED8", 0)
@sc("amazing")
def _(): return S("M-174 70L-60 -60L20 20L100 -40L174 70Z", "#9BD08A") + S("M-80 -40L-60 -60L-40 -40Z", "#FFFFFF", 2) + fig(-60, -60, .6, "up", RED, "open") + S(rd(-174, -131, 348, 60, 0), "none", 0) + sun_(120, -100, 22) + cloud(20, -100, .8, "#FFFFFF") + "".join(sparkle(x, y, 7) for x, y in [(-120, -100), (-10, -80)])
@sc("able")
def _(): return fig(30, GROUND, .7, "walk", "#FFD84D", "open", kid=True) + fig(-90, GROUND, 1.1, "give", P, "smile") + fig(120, GROUND, 1.1, "give", BLUE, "open", flip=True) + "".join(S(ed(x, 66, 6, 3), "#C9A06A", 0) for x in (-30, -10, 10)) + sparkle(30, -60, 8)
@sc("direct")
def _(): return S(rd(-174, -131, 348, 261, 0), "#EAF4FF") + building(-130, 40, 40, 100, "#C9CED8") + building(-150, 40, 30, 60, "#9CC8F0") + building(140, 40, 30, 130, "#C9CED8") + ln("M-110 -40L120 -40", 3, O).replace('stroke-width', 'stroke-dasharray="8 6" stroke-width') + plane(10, -50, .9) + S(rd(-174, 40, 348, 30, 0), "#9BD08A")
@sc("general")
def _(): return "".join(fig(x, GROUND, .8, "hold", c, "smile", h, kid=k) + S(f"M{x+20} 14q-12 -6 -22 -2v18q10 -4 22 2Z", "#FFFFFF", 2) + S(f"M{x+20} 14q12 -6 22 -2v18q-10 -4 -22 2Z", bc, 2) for x, c, h, k, bc in [(-140, RED, B, False, BLUE), (-80, G, "#C9CED8", False, RED), (-20, BLUE, O, True, Y), (40, P, "#8B5A3C", False, G), (100, O, B, True, BLUE), (150, "#2E3650", "#8B5A3C", False, P)])
@sc("mean")
def _(): return fig(-50, GROUND, 1.2, "hold", "#3A4256", "flat", kid=True) + S(rd(-20, -40, 30, 30, 4), RED) + S(cd(-5, -48, 8), Y) + fig(80, GROUND, .8, "stand", pick(O, G), "sad", kid=True, flip=True) + tear_face(66, -30) + hand(-10, -80, 16, "#FFE3C8", 20)
@sc("powerful")
def _(): return S("M-140 -60V20h40V-40h40v60h40V-60Q-60 -100 -140 -60Z", RED) + S(rd(-140, 0, 40, 20, 0), "#C9CED8") + S(rd(-60, 0, 40, 20, 0), "#C9CED8") + "".join(ln(f"M{x} {y}l{-20} 0", 3, "#9AA1B0") for x, y in [(30, -40), (40, -10), (30, 20)]) + "".join(S(rd(x, y, w, 8, 2), "#9AA1B0") for x, y, w in [(50, -50, 30), (70, -10, 40), (60, 20, 26), (110, -30, 30)]) + screw_(130, 30, 1) + key_(100, 10, .7)
@sc("social")
def _(): return S(rd(-174, 40, 348, 30, 0), "#C9A06A") + S("M60 70Q120 -60 174 70Z", "#B08A63") + S(ed(140, 60, 14, 10), "#5A3E2B") + S("M-130 -10Q-60 -50 10 -10Q-60 10 -130 -10Z", "#7FD98A") + ln("M-130 -10Q-60 -20 10 -10", 2, "#3E7D55") + "".join(ant_(x, 10, 2.6) + ln(f"M{x} 0v-10", 3) for x in (-110, -60, -10)) + "".join(ant_(x, 60, 2) for x in (30, -30, -90))
@sc("ugly")
def _(): return pond(0, 40, 140, 26) + f'<g transform="translate(0 0)">' + duck_(-20, 20, 1.6).replace(G, "#9AA1B0").replace("#8B5A3C", "#9AA1B0") + '</g>'  + tear_face(-60, -14) + "".join(duck_(x, 20, 1).replace(G, Y) for x in (90, 130))
@sc("anxious")
def _(): return desk2_(0, GROUND, 2.4) + S(rd(-50, -30, 100, 60, 2), "#FFFFFF") + z5_lines(-40, -20, 80, 3, 12) + fig(0, GROUND, 1.1, "hold", pick(O, G), "flat", kid=True) + sweat(30, -60) + sweat(-30, -70) + wall_clock(120, -100, .7) + ln("M-140 -110q20 20 0 40q-20 20 0 40", 3, "#9AA1B0")
@sc("comic")
def _(): return S(rd(-60, -110, 150, 120, 2), "#FFFFFF") + kitten_(10, -20, 2.4, O) + S(cd(50, -58, 6), "#FFFFFF", 2) + dot(51, -58, 2) + ln("M40 -40q8 6 16 0", 2) + ln("M-10 -80l-8 -20M10 -84l4 -20", 3) + fig(-130, GROUND, 1, "hold", pick(BLUE, G), "open") + pencil_(-80, -20, 1, 40) + "".join(sparkle(x, y, 6) for x, y in [(110, -100), (130, -40)])
@sc("entire")
def _(): return table2_(0, GROUND, 220, 50) + S(rd(-80, -6, 100, 12, 2), "#D9B38C") + S(cd(-30, -10, 40), "#E0A458") + S(cd(-30, -10, 34), "#F4EBDD", 0) + "".join(S(cd(x, y, 3), "#E4572E", 0) for x, y in [(-40, -16), (-20, -6)]) + fig(90, GROUND, 1.3, "hold", pick(G, BLUE), "smile", flip=True) + S(ed(90, 0, 26, 20), "#FFD84D", 2) + "".join(ln(f"M{x} -50q6 -8 12 0", 3) for x in (60,))
@sc("gifted")
def _(): return piano_(30, 40, 1.6) + fig(-60, GROUND, 1, "sit", "#E5484D", "smile", kid=True) + "".join(note(x, y, 24, c) for x, y, c in [(0, -110, BLUE), (60, -120, RED), (120, -100, G)]) + "".join(sparkle(x, y, 9) for x, y in [(-120, -100), (150, -40), (-30, -60)])
@sc("independent")
def _(): return kitten_(-110, 50, 2, "#9AA1B0") + kitten_(80, 50, 1.2, "#9AA1B0") + "".join(S(ed(x, 64, 4, 2), "#9AA1B0", 0) for x in (20, 0, -20)) + arrow(110, 20, 170, 20, G, 4) + heart(-90, -40, .9, P)
@sc("musical")
def _(): return fig(-120, GROUND, 1, "hold", RED) + guitar_(-110, 10, .8) + fig(-40, GROUND, 1, "hold", BLUE, hair="#8B5A3C") + violin_(-30, -30, .7) + fig(40, GROUND, .7, "hold", Y, kid=True) + S(cd(50, 20, 14), "#FFFFFF") + ln("M40 6l20 28", 2) + fig(120, GROUND, .8, "hold", G, kid=True, flip=True) + S(rd(90, -10, 30, 8, 2), "#C9A06A") + "".join(note(x, y, 20, c) for x, y, c in [(-80, -110, BLUE), (0, -120, RED), (80, -110, G)])
@sc("painful")
def _(): return fig(0, GROUND, 1.5, "stand", pick(G, BLUE), "sad") + S(cd(18, k_head(0, 1.5) + 8, 10), "#F4A6BD", 0) + hand(34, k_head(0, 1.5) + 14, 18, "#FFE3C8", -30) + ln("M50 -80l14 -10M54 -64l18 -2M50 -48l14 8", 3, RED) + S("M-110 -100q20 -12 40 0q6 30 -4 50q-6 -16 -16 -16q-10 0 -16 16q-10 -20 -4 -50Z", "#FFFFFF") + ln("M-96 -92l8 8", 3, "#C9A06A")
@sc("reasonable")
def _(): return S("M-90 -40H40L50 50H-100Z", "#C95B6A") + ln("M-60 -40q0 -40 35 -40q35 0 35 40", 5, "#8B2E3C") + S(f"M60 -60l40 -14l20 10l-14 38l-40 14Z", "#FFFFFF") + S(cd(72, -54, 4), "#FFFFFF", 2) + ln("M70 -50l-20 -10", 2) + coin(110, 30, 12, Y) + coin(136, 40, 10, Y) + fig(-150, GROUND, .8, "point", pick(G, BLUE), "smile")
@sc("spacious")
def _(): return z5_wall("#FFF6D6") + ln("M-174 30H174", 2, "#C9A06A") + window_(-100, -10, 90, 90, "#DDEFFF") + window_(40, -10, 90, 90, "#DDEFFF") + sofa(-80, 60, .6) + lamp_(130, 70, .7) + S(ed(10, 60, 50, 8), "#E8D6B0") + arrow(-60, 0, -150, 0, O, 3) + arrow(80, 0, 170, 0, O, 3)
@sc("thrilled")
def _(): return S(rd(-174, 30, 348, 40, 0), "#FFFFFF") + "".join(snowflake(x, y, 8) for x, y in [(-150, -110), (-90, -60), (-30, -120), (40, -80), (100, -120), (150, -60), (0, -30)]) + fig(-70, 40, .9, "up", RED, "open", kid=True) + fig(60, 40, .9, "up", BLUE, "open", kid=True) + snowman_(140, 60, .6)
@sc("unusual")
def _(): return "".join(z5_flower(x, GROUND, .9, c) for x, c in [(-150, P), (-110, Y), (-70, P), (70, Y), (110, P), (150, Y)]) + ln("M0 70V-40", 4, G) + "".join(S(ed(0 + 30 * math.cos(a), -60 + 30 * math.sin(a), 16, 10), c) for a, c in [(0, BLUE), (1.26, LAV), (2.5, "#5EB4E8"), (3.77, LAV), (5.03, BLUE)]) + S(cd(0, -60, 14), "#7FD98A") + "".join(dot(x, y, 3) for x, y in [(-4, -64), (4, -58)]) + sparkle(50, -110, 8)
@sc("accidentally")
def _(): return table2_(-40, GROUND, 160, 50) + hand(-30, -20, 24, "#FFE3C8", 70) + f'<g transform="rotate(40 50 0)">' + cup(50, 0, .9, BLUE, False) + '</g>' + "".join(S(f"M{x} 66l8 -10l6 10Z", BLUE) for x in (60, 90, 110)) + drop(80, 50, 6, "#8B5A3C") + fig(150, GROUND, .8, "stand", pick(O, G), "open", flip=True) + ln("M70 -40l10 -10M90 -30l14 -4", 3)
@sc("fully")
def _(): return k_battery(-30, -30, 3.2, 4, G) + phone(120, 20, 1.4) + ln("M100 40q-40 30 -80 20", 4, B) + "".join(sparkle(x, y, 8) for x, y in [(-140, -100), (90, -100)])
@sc("perfectly")
def _(): return cake(0, 40, 2.2) + "".join(ln(f"M{x} -80v-16", 4, c) + S(f"M{x} -100q-5 -8 0 -14q5 6 0 14Z", O, 2) for x, c in [(-30, P), (0, BLUE), (30, P)]) + "".join(sparkle(x, y, 10) for x, y in [(-110, -90), (110, -100), (-130, 0), (130, 0)]) + table2_(0, GROUND, 240, 30)
@sc("unexpectedly")
def _(): return door_(-110, GROUND, 1) + fig(-30, GROUND, 1.2, "wave", "#2E3650", "smile", "#C9CED8") + suitcase_(10, GROUND, .8) + fig(110, GROUND, 1, "up", pick(O, G), "open", kid=True, flip=True) + bubble(130, -90, "!", 26)
@sc("skirt")
def _(): return fig(0, GROUND, 1.4, "stand", P, "smile", "#8B5A3C") + S("M-18 16H18L40 64H-40Z", "#3D6AE0") + mirror_(110, 40, 1) + sparkle(-60, -60, 8)
@sc("charger")
def _(): return socket_(-130, -30, 1.2) + ln("M-130 -30Q-40 60 60 10", 5, "#2E3650") + phone(80, 0, 1.6) + k_battery(80, -90, .9, 2, Y) + "".join(ln(f"M{x} {y}l8 -12l-6 0l8 -12", 3, Y) for x, y in [(130, -10)])
@sc("salary")
def _(): return fig(-90, GROUND, 1.2, "give", "#2E3650", "smile", "#C9CED8") + S(rd(-30, -50, 60, 40, 3), "#FFFFFF") + S("M-30 -50l30 20l30 -20", "#FFFFFF", 2) + k_bill(-10, -66, 1, -10) + k_bill(12, -70, 1, 12) + fig(90, GROUND, 1.1, "hold", pick(BLUE, G), "open", flip=True) + cal12_(120, -50, .6)
@sc("scar")
def _(): return S("M-150 -20Q-60 -50 40 -30Q120 -20 160 -40V40Q100 30 40 40Q-60 50 -150 30Z", "#FFE3C8") + ln("M-40 -4l60 6", 6, "#E39A9A") + "".join(ln(f"M{x} {y}l0 14", 3, "#C97B7B") for x, y in [(-30, -12), (-10, -10), (10, -8)]) + fig(140, GROUND, .8, "point", pick(G, O), "open", flip=True)

# ---- 27回目 ----
def k_tv_bars(x, y, n, col=G):
    """音量のバー。"""
    return "".join(S(rd(x + i * 16, y - 10 - i * 8, 10, 10 + i * 8, 2), col if i < n else "#E4E6F0", 2) for i in range(6))


def k_pan(x, y, s=1):
    return S(ed(x, y, 34 * s, 9 * s), "#3A4256") + ln(f"M{f(x+32*s)} {f(y-2*s)}l{f(34*s)} {f(-8*s)}", 6 * s, "#8B5A3C")


def k_grill(x, y, s=1):
    o = ln(f"M{f(x-30*s)} {f(y)}l{f(-10*s)} {f(40*s)}M{f(x+30*s)} {f(y)}l{f(10*s)} {f(40*s)}", 4, "#3A4256")
    o += S(f"M{f(x-46*s)} {f(y-24*s)}H{f(x+46*s)}Q{f(x+44*s)} {f(y+4*s)} {f(x)} {f(y+6*s)}Q{f(x-44*s)} {f(y+4*s)} {f(x-46*s)} {f(y-24*s)}Z", "#3A4256")
    return o + ln(f"M{f(x-44*s)} {f(y-24*s)}H{f(x+44*s)}", 3, "#9AA1B0")


def k_globe(x, y, r):
    return S(cd(x, y, r), "#5EB4E8") + S(f"M{f(x-r*.6)} {f(y-r*.5)}q{f(r*.4)} {f(-r*.2)} {f(r*.5)} {f(r*.3)}q{f(-r*.1)} {f(r*.4)} {f(-r*.4)} {f(r*.3)}Z", G, 2) + S(f"M{f(x+r*.2)} {f(y+r*.1)}q{f(r*.4)} {f(-r*.1)} {f(r*.5)} {f(r*.3)}q{f(-r*.2)} {f(r*.4)} {f(-r*.5)} {f(r*.2)}Z", G, 2)


def k_burger(x, y, s=1):
    return S(f"M{f(x-26*s)} {f(y-14*s)}Q{f(x)} {f(y-40*s)} {f(x+26*s)} {f(y-14*s)}Z", "#E0A458") + S(rd(x - 28 * s, y - 14 * s, 56 * s, 7 * s, 3), G) + S(rd(x - 26 * s, y - 7 * s, 52 * s, 8 * s, 3), "#8B5A3C") + S(rd(x - 26 * s, y + 1 * s, 52 * s, 8 * s, 4), "#E0A458")


def k_trashbag(x, y, s=1):
    return S(f"M{f(x-20*s)} {f(y)}Q{f(x-28*s)} {f(y-30*s)} {f(x-8*s)} {f(y-40*s)}L{f(x)} {f(y-48*s)}L{f(x+8*s)} {f(y-40*s)}Q{f(x+28*s)} {f(y-30*s)} {f(x+20*s)} {f(y)}Z", "#3A4256")


def k_picnic_basket(x, y, s=1):
    return S(rd(x - 24 * s, y - 22 * s, 48 * s, 22 * s, 4), "#C9853A") + ln(f"M{f(x-16*s)} {f(y-22*s)}q{f(16*s)} {f(-26*s)} {f(32*s)} 0", 3, "#8B5A3C")


def k_fence(x0, x1, y):
    return "".join(S(rd(x, y - 40, 12, 40, 2), "#FFFFFF") for x in range(x0, x1, 22)) + ln(f"M{x0} {y-28}H{x1}M{x0} {y-12}H{x1}", 4, "#FFFFFF")


def k_megaphone(x, y, s=1):
    return S(f"M{f(x)} {f(y-8*s)}L{f(x+40*s)} {f(y-24*s)}V{f(y+24*s)}L{f(x)} {f(y+8*s)}Z", RED) + S(rd(x - 12 * s, y - 8 * s, 14 * s, 16 * s, 3), "#3A4256")


def k_run_icon(x, y, col="#FFFFFF"):
    return S(cd(x + 4, y - 12, 5), col, 0) + ln(f"M{x+2} {y-6}l-4 12l-8 6M{x-2} {y+6}l8 6M{x+1} {y-2}l8 2M{x+1} {y-2}l-8 -2", 3, col)


@sc("sidewalk")
def _(): return S(rd(-174, 20, 348, 50, 0), "#5A6178") + S(rd(-174, 4, 348, 22, 0), "#C9CED8") + "".join(ln(f"M{x} 4v22", 2, "#9AA1B0") for x in range(-160, 174, 40)) + "".join(S(rd(x, 46, 30, 5, 0), "#FFFFFF", 0) for x in range(-170, 174, 70)) + car_(60, 70, 1, RED) + fig(-60, 18, .9, "walk", pick(O, G), "smile", kid=True) + fig(-120, 18, 1, "walk", BLUE)
@sc("flowerpot")
def _(): return table2_(0, GROUND, 200, 40) + S("M-40 -40H40L30 30H-30Z", "#D9774A") + S(rd(-46, -48, 92, 12, 3), "#C8663E") + S(ed(0, -44, 38, 5), "#8B6A4F", 2) + hand(70, -100, 28, "#FFE3C8", 200) + "".join(S(ed(x, y, 3, 4), "#8B6A4F", 1.5) for x, y in [(50, -70), (40, -58)]) + ln("M0 -48v-14", 3, G) + z5_leaf(0, -62, 1, 30)
@sc("entrance")
def _(): return S("M-150 70V-70H150V70H80V-10H-80V70Z", "#7FD98A") + S(rd(-160, -110, 320, 44, 6), "#3E9B67") + giraffe_(-130, 60, .5) + "".join(S(cd(x, -88, 12), c) for x, c in [(-90, Y), (0, O), (90, P)]) + fig(-30, GROUND, .9, "wave", RED) + fig(30, GROUND, .9, "wave", BLUE, flip=True)
@sc("tool")
def _(): return S(rd(-160, -110, 320, 130, 4), "#C68B59") + "".join(tack_(x, -100, .8, "#9AA1B0") for x in (-110, -40, 40, 110)) + f'<g transform="rotate(-30 -100 -40)">' + ln("M-100 -70V-10", 8, "#8B5A3C") + S(rd(-120, -84, 40, 18, 3), "#9AA1B0") + '</g>' + scissors_(-20, -50, .9, 10) + pliers_(50, -50, .7) + screwdriver_(110, -50, .8) + fig(-140, GROUND, .8, "point", pick(G, BLUE), "smile")
@sc("tour")
def _(): return castle_(40, 40, 1.4) + fig(-80, GROUND, 1, "point", G, "open") + flag_(-60, -40, .6, Y) + "".join(fig(x, GROUND, .7, "stand", c) for x, c in [(-150, RED), (-130, BLUE), (130, O), (150, P)])
@sc("article")
def _(): return S(rd(-120, -110, 200, 150, 2), "#FFFFFF") + S(rd(-110, -100, 180, 18, 0), "#3A4256") + S(rd(-110, -74, 80, 60, 2), "#22305A") + S(cd(-70, -44, 14), "#F4EBDD", 2) + S(cd(-50, -60, 4), Y, 0) + sparkle(-90, -62, 4) + z5_lines(-20, -70, 80, 4, 12) + z5_lines(-110, 0, 180, 3, 10) + fig(130, GROUND, 1, "hold", pick(O, G), "open", flip=True)
@sc("chance")
def _(): return S(rd(80, -60, 94, 120, 0), "#FFFFFF", 0) + ln("M90 70V-50H174", 6, "#FFFFFF") + S("M90 -50H174V70H90Z", "none") + "".join(ln(f"M{x} -50L{x} 70", 1.5, "#C9CED8") for x in range(100, 174, 14)) + fig(-60, GROUND, 1.2, "kick", RED, "open") + ball(20, 50, 14, "#FFFFFF") + arrow(40, 40, 100, 0, Y, 4) + fig(150, GROUND, .9, "stand", G, "open", flip=True)
@sc("culture")
def _(): return S("M-160 -60H-40L-50 -40H-150Z", RED) + ln("M-150 -40V70M-50 -40V70M-160 -20H-40", 8, RED) + fig(20, GROUND, 1.1, "stand", "#3D6AE0", "smile") + S("M6 -20H34L42 66H-2Z", "#C95B6A") + S(rd(2, 10, 36, 8, 1), Y) + "".join(S(cd(x, -90, 14), c) + ln(f"M{x} -76v20", 2) for x, c in [(100, RED), (140, "#FFFFFF")]) + S(ed(110, 50, 30, 10), "#8B5A3C")
@sc("environment")
def _(): return k_globe(0, -30, 70) + "".join(tree(x, GROUND - 30, .7) for x in (-140, 140)) + hand(-90, 20, 40, "#FFE3C8", 40) + hand(90, 20, 40, "#FFE3C8", -40) + heart(0, -110, .9, G)
@sc("humor")
def _(): return fig(-50, GROUND, 1.2, "give", "#9B7BC7", "smile", "#C9CED8") + S(rd(-80, -16, 30, 8, 2), "#FFFFFF", 0) + fig(70, GROUND, 1, "up", pick(O, G), "open", kid=True, flip=True) + "".join(ln(f"M{x} {y}l10 -6", 3, O) for x, y in [(100, -60), (106, -44), (40, -70)]) + bubble(-60, -110, "♪", 24)
@sc("moment")
def _(): return fig(100, GROUND, 1.1, "point", "#2E3650", "smile", flip=True) + S(rd(-30, 0, 200, 70, 3), "#C68B59") + phone(60, -30, .7) + fig(-110, GROUND, 1, "stand", pick(O, G), "smile") + S(cd(-30, -90, 24), "#FFFFFF") + ln("M-30 -90V-106M-30 -90l10 4", 3) + sparkle(-60, -110, 6)
@sc("result")
def _(): return S(rd(-30, -120, 130, 160, 3), "#FFFFFF") + z5_lines(-14, -90, 90, 5, 18) + ln("M50 -110a16 16 0 1 0 32 0a16 16 0 1 0 -32 0", 5, RED) + k_check(66, -110, 0, RED, 0) + fig(-110, GROUND, 1.1, "up", P, "open", kid=True) + "".join(sparkle(x, y, 8) for x, y in [(-150, -100), (140, 0), (130, -100)])
@sc("value")
def _(): return S(rd(-90, 0, 180, 30, 4), "#C9A06A") + S(rd(-80, -6, 160, 10, 3), "#8B2E3C") + coin(0, -40, 36, Y) + S(cd(0, -40, 22), "#E8B93C", 2) + "".join(sparkle(x, y, 9) for x, y in [(-60, -90), (60, -100), (70, -20)]) + magnifier_(110, -90, .9) + fig(-140, GROUND, .9, "stand", pick(G, BLUE), "open")
@sc("arrow")
def _(): return z5_wall("#EAF0FF") + S(rd(-120, -110, 200, 60, 6), G) + arrow(-100, -80, 60, -80, "#FFFFFF", 10) + door_(130, GROUND, .9) + fig(-60, GROUND, 1, "walk", pick(O, P)) + fig(20, GROUND, .8, "walk", BLUE, kid=True)
@sc("century")
def _(): return castle_(-50, 50, 1.6, "#C9CED8") + "".join(ln(f"M{x} {y}l10 6", 2, "#9AA1B0") for x, y in [(-110, -10), (-40, 0), (0, -30)]) + "".join(S(f"M{x} 60q10 -16 20 0Z", "#7FD98A") for x in (-140, -20, 20)) + cal12_(100, -10, .6) + arrow(80, 30, 150, 30, O, 4)
@sc("comment")
def _(): return k_bigphone(-30, -30, 1.2, S(rd(-60, -76, 60, 40, 2), "#9CC8F0", 2) + S(cd(-40, -56, 8), Y, 2) + S(rd(-60, -26, 60, 30, 6), "#EAF0FF", 2) + heart(-40, -6, .5, RED)) + fig(110, GROUND, 1, "hold", pick(O, G), "smile", flip=True) + bubble(110, -100, "♥", 22)
@sc("decision")
def _(): return fig(0, GROUND, 1.2, "stand", pick(G, BLUE), "flat") + S(f"M-20 -76L-70 -110", "none") + ln("M-20 -70Q-60 -100 -110 -100M20 -70Q60 -100 110 -100", 4, "#9AA1B0") + S(rd(-150, -120, 50, 40, 4), Y) + S(rd(100, -120, 50, 40, 4), "#9CC8F0") + bubble(0, -106, "?", 22) + sweat(24, -40)
@sc("distance")
def _(): return z5_house(-130, 30, 1, "#FFFFFF", RED) + z5_house(130, 30, 1, "#FFFFFF", BLUE) + ln("M-110 50H110", 4, "#C9A06A") + ln("M-100 -50H100", 3, O) + ln("M-100 -60v20M100 -60v20", 3, O) + arrow(-30, -50, -100, -50, O, 3) + arrow(30, -50, 100, -50, O, 3)
@sc("expert")
def _(): return z5_coat(-60, 1.2, "smile") + binoculars_(-40, -40, .8) + "".join(bird(x, y, 1, c) for x, y, c in [(60, -90, BLUE), (110, -70, Y), (90, -30, P)]) + book2_(80, 60, 1.6, G) + tree(140, 0, 1)
@sc("grammar")
def _(): return board2_(-10, -110, 260, 120) + "".join(S(rd(x, -80, w, 24, 4), c) for x, w, c in [(-120, 50, Y), (-62, 60, "#9CC8F0"), (6, 50, P), (64, 50, "#7FD98A")]) + arrow(-90, -40, -40, -40, "#FFFFFF", 3) + arrow(-20, -40, 30, -40, "#FFFFFF", 3) + fig(150, GROUND, .9, "point", "#2E3650", "smile", flip=True)
@sc("improvement")
def _(): return S(rd(-160, -90, 120, 130, 2), "#FFFFFF") + ln("M-150 -70q20 -16 40 0t40 4t20 -10M-150 -40q14 10 30 -6t40 10", 3, "#9AA1B0") + S(rd(30, -90, 120, 130, 2), "#FFFFFF") + z5_lines(42, -70, 96, 5, 16, B) + S(cd(130, -86, 12), RED, 0) + ln("M124 -86l4 5l8 -9", 3, "#FFFFFF") + arrow(-30, -20, 20, -20, G, 6) + sparkle(150, 30, 8)
@sc("leader")
def _(): return "".join(fig(x, GROUND, .8, "stand", BLUE, "smile") for x in (-140, -90, 60, 110, 160)) + fig(-20, GROUND, 1.2, "point", RED, "open") + flag_(20, -20, .8, Y) + sparkle(-20, -110, 8)
@sc("navy")
def _(): return z5_water(30, "#3D6AE0") + ship(0, 30, 1.6) + "".join(ln(f"M{x} -10V-50", 3) for x in (-30,)) + S("M-30 -50h30v18h-30Z", "#FFFFFF") + fig(110, GROUND, .8, "stand", "#FFFFFF", "smile") + S(ed(110, k_head(110, .8) - 12, 14, 4), "#FFFFFF", 2) + seagull_(-120, -90, .8)
@sc("partner")
def _(): return fig(-50, GROUND, 1.2, "wave", RED, "smile") + fig(50, GROUND, 1.2, "wave", BLUE, "smile", flip=True) + ln("M-30 -30Q0 -50 30 -30", 4, "#FFE3C8") + "".join(note(x, y, 22, c) for x, y, c in [(-120, -100, P), (120, -110, BLUE)]) + heart(0, -110, .8, P)
@sc("poison")
def _(): return mushroom_(-60, GROUND, 2.2) + "".join(S(cd(x, y, 7), "#FFFFFF", 0) for x, y in [(-80, -40), (-50, -60), (-30, -36)]) + S("M50 70V-30L80 -60L110 -30V70Z", LAV) + S(rd(70, -80, 20, 20, 3), "#8B2E3C") + S(cd(80, 10, 16), "#FFFFFF") + dot(74, 6, 3) + dot(86, 6, 3) + ln("M72 18h16", 2) + k_cross(140, -90, 14, RED, 5)
@sc("property")
def _(): return S(rd(-174, 20, 348, 50, 0), "#9BD08A") + ln("M-174 30H-20M20 30H174", 4, "#8B5A3C") + "".join(ln(f"M{x} 10V40", 5, "#8B5A3C") for x in range(-160, 174, 30) if abs(x) > 20) + z5_house(80, 10, 1.4, "#FFF1DC", RED) + S(rd(-110, -40, 70, 44, 3), "#FFFFFF") + ln("M-75 4V40", 4, "#8B5A3C") + k_cross(-75, -18, 12, RED, 5) + tree(-150, -20, .9)
@sc("resident")
def _(): return S(rd(-174, 20, 348, 50, 0), "#9BD08A") + tree(-140, 0, 1) + "".join(fig(x, GROUND, .8, p, c, "smile", h, kid=k) for x, p, c, h, k in [(-80, "hold", BLUE, B, False), (-20, "hold", P, "#8B5A3C", False), (40, "hold", G, "#C9CED8", False), (100, "hold", O, B, True)]) + broom_(-60, -20, .7) + k_trashbag(70, 60) + z5_house(150, 20, .9, "#FFF1DC", RED)
@sc("signal")
def _(): return fig(-90, GROUND, 1.2, "up", "#2E3650", "open") + whistle_(-60, -60, .8) + flag_(-60, -20, .5, RED) + "".join(fig(x, GROUND, .8, "run", c, "open") for x, c in [(30, RED), (90, BLUE), (150, G)]) + ln("M0 66H174", 3, "#FFFFFF")
@sc("spot")
def _(): return S(rd(-174, 20, 348, 50, 0), "#9BD08A") + tree(40, -10, 1.6) + S("M-30 66L60 50L130 60L40 76Z", RED) + k_picnic_basket(60, 58) + fig(-110, GROUND, 1, "point", pick(O, BLUE), "open") + S(cd(140, -100, 16), Y, 0) + sun_(140, -100, 16)
@sc("surgery")
def _(): return z5_wall("#E6F5EC") + S(rd(-110, 10, 220, 30, 4), "#FFFFFF") + ln("M-90 40V70M90 40V70", 5, "#9AA1B0") + dog_(-20, 10, 1.2, "#D9A066") + S(rd(10, -4, 30, 10, 3), "#FFFFFF", 2) + fig(110, GROUND, 1.1, "hold", "#5EB4A0", "flat", flip=True) + k_mask(110, k_head(110, 1.1), 1.1) + lamp_(-20, -60, .8)
@sc("thought")
def _(): return window2_(-110, 20, 90, 110, False) + fig(30, GROUND, 1.2, "sit", P, "flat", "#8B5A3C") + hand(50, k_head(30, 1.2, pose="sit") + 18, 16, "#FFE3C8", -10) + S(cd(110, -90, 40), "#FFFFFF") + S(cd(76, -48, 9), "#FFFFFF") + S(cd(64, -32, 5), "#FFFFFF") + cloud(110, -90, .6, "#C9CED8") + S(cd(130, -100, 6), Y, 1.5)
@sc("tune")
def _(): return fig(-40, GROUND, 1.3, "walk", pick(G, O), "smile") + S(cd(-20, k_head(-40, 1.3) + 8, 4), B, 0) + "".join(note(x, y, s, c) for x, y, s, c in [(30, -80, 26, BLUE), (80, -100, 30, RED), (130, -80, 26, G), (100, -40, 22, Y)]) + bird(150, -110, .8, BLUE)
@sc("volume")
def _(): return tvset_(-60, 20, 1.4) + k_tv_bars(50, 10, 2, G) + hand(140, -30, 26, "#FFE3C8", -20) + ln("M30 -60l-10 -6M30 -40h-12", 3, O) + fig(-150, GROUND, .7, "stand", pick(O, G), "sad", kid=True)
@sc("designer")
def _(): return S(rd(-140, -110, 130, 160, 2), "#FFFFFF") + dress_(-75, 30, 1.6, P) + ln("M-110 -90q35 -20 70 0", 2, "#9AA1B0") + pencil_(-10, -40, 1.2, -40) + fig(80, GROUND, 1.2, "hold", B, "smile", "#8B5A3C", flip=True) + "".join(S(rd(130 + i * 10, -110, 8, 50, 2), c) for i, c in enumerate([RED, Y, "#5EB4E8"]))
@sc("secretary")
def _(): return desk2_(0, GROUND, 2.6) + fig(10, GROUND, 1.1, "hold", "#2E3650", "smile", "#8B5A3C") + S(rd(-80, -30, 50, 30, 3), "#3A4256") + ln("M-40 -10q30 -40 54 -10", 4, "#3A4256") + S(rd(30, -40, 40, 30, 2), "#FFFFFF") + ln("M-90 -60l-10 -8M-86 -44h-14M-90 -30l-10 6", 3, O) + laptop_(110, -26, .5)
@sc("barrel")
def _(): return S("M-60 70Q-76 0 -60 -70H60Q76 0 60 70Z", "#B5794A") + ln("M-66 -40H66M-70 0H70M-66 40H66", 6, "#5A6178") + S(ed(0, -70, 60, 12), "#5EB4E8") + "".join(drop(x, y, 6, "#5EB4E8") for x, y in [(-30, -110), (20, -120), (60, -100)]) + ln("M100 -131V-90q0 20 -40 20", 5, "#9AA1B0") + cloud(-120, -110, .9, "#C9CED8")
@sc("container")
def _(): return table2_(0, GROUND, 240, 40) + S(rd(-60, -20, 100, 50, 8), "#EAF4FF") + S(rd(-66, -30, 112, 14, 6), BLUE) + S(rd(-50, 0, 30, 20, 3), "#E0A458", 0) + S(cd(10, 10, 10), "#E4572E", 0) + plate(100, 26, .7) + fig(-150, GROUND, .8, "point", pick(G, O), "smile")
@sc("firework")
def _(): return S(rd(-174, -131, 348, 261, 0), "#22305A") + "".join("".join(ln(f"M{x+r*.3*math.cos(a)} {y+r*.3*math.sin(a)}L{x+r*math.cos(a)} {y+r*math.sin(a)}", 4, c) for a in [i * math.pi / 6 for i in range(12)]) for x, y, r, c in [(-90, -70, 50, RED), (60, -90, 40, Y), (120, -20, 30, P), (-10, -10, 26, "#7FD98A")]) + "".join(fig(x, GROUND, .6, "point", c, "open", kid=True) for x, c in [(-120, BLUE), (-70, O), (90, G)])
@sc("microphone")
def _(): return S(rd(-174, -131, 348, 201, 0), "#3A2F5A") + "".join(S(f"M{x} -131L{x-50} 70H{x+50}Z", "#FFF6D6").replace('<path', '<path opacity=".35"') for x in (0,)) + fig(0, GROUND, 1.3, "hold", RED, "open") + ln("M24 -20l12 -20", 5, "#3A4256") + S(cd(38, -46, 9), "#9AA1B0") + "".join(note(x, y, 22, c) for x, y, c in [(-90, -90, Y), (90, -100, P), (120, -40, Y)])
@sc("swimsuit")
def _(): return z5_water(30, "#5EB4E8") + S(rd(-174, 10, 120, 60, 0), "#F2D59A") + fig(-110, 10, 1.1, "wave", "#E5484D", "smile", kid=True) + S("M-124 -14H-96L-92 6H-128Z", "#3D6AE0") + ball(80, 30, 16, Y) + sun_(130, -100, 18)
@sc("windshield")
def _(): return S("M-160 60V0Q-150 -40 -120 -50L-80 -110H80L120 -50Q150 -40 160 0V60Z", RED) + S("M-110 -46L-70 -100H70L110 -46Z", "#9CC8F0", 3) + z5_leaf(-10, -76, 2, 30, O) + ln("M-60 -46l50 -30M60 -46l-40 -30", 3, "#3A4256") + S(rd(-140, 10, 40, 20, 4), Y) + S(rd(100, 10, 40, 20, 4), Y) + wheels_(0, 70, (-110, 110), 18)
@sc("barbecue")
def _(): return S(rd(-174, 20, 348, 50, 0), "#9BD08A") + k_fence(-174, 174, 20) + k_grill(0, -6, 1.3) + "".join(S(rd(x, -42, 26, 10, 4), "#8B3A2E") for x in (-40, -6, 28)) + "".join(ln(f"M{x} -60q-6 -14 0 -26", 3, "#C9CED8") for x in (-20, 10, 40)) + fig(-120, GROUND, 1, "hold", G, "smile") + fig(120, GROUND, .9, "wave", P, "open", flip=True)
@sc("postcard")
def _(): return f'<g transform="rotate(-6 0 -40)">' + S(rd(-140, -110, 280, 170, 4), "#FFFFFF") + S(rd(-130, -100, 140, 150, 2), "#9CC8F0", 2) + building(-60, 50, 24, 120, "#5A6178") + S("M-72 -70L-60 -100L-48 -70Z", "#5A6178") + z5_lines(30, -40, 90, 4, 16) + stamp(110, -80, .9, RED) + '</g>'
@sc("snack")
def _(): return table2_(0, GROUND, 220, 40) + apple2_(-30, 20, 1.6) + cookie_(40, 10, .8) + fig(-130, GROUND, 1, "sit", pick(O, G), "open", kid=True) + wall_clock(110, -100, .6) + cup(80, 18, .7, BLUE)
@sc("sunlight")
def _(): return sun_(-110, -90, 28) + "".join(ln(f"M{-80+i*20} {-60+i*14}L{-10+i*30} {20+i*6}", 4, Y) for i in range(4)) + S("M20 70V40h80v30Z", "#D9774A") + ln("M60 40V-30", 4, G) + "".join(z5_leaf(60, y, 1.8, r) for y, r in [(10, -40), (-10, 40), (-30, -30)]) + z5_flower(60, -30, 1.2, Y) + window_(140, -20, 60, 90, "#DDEFFF")
@sc("curiosity")
def _(): return box2_(40, GROUND, 120, 80, "#C68B59") + S("M-20 -10L40 -40L100 -10", "none") + S(rd(-20, -20, 120, 14, 2), "#D9A066") + kitten_(-60, 50, 2.2, "#F0A35E") + S(cd(-20, -8, 4), "#FFFFFF", 0) + bubble(-90, -80, "?", 24) + sparkle(110, -60, 8)
@sc("podcast")
def _(): return S(rd(-174, -20, 348, 90, 0), "#EAF4FF") + "".join(window_(x, 10, 60, 60, "#9CC8F0") for x in (-110, 0, 110)) + fig(-30, GROUND, 1.2, "hold", pick(G, O), "smile") + S("M-48 -26q18 -24 36 0", "none") + ln("M-48 -10q0 -30 18 -30q18 0 18 30", 4, "#2E3650") + S(rd(-54, -14, 10, 14, 3), "#2E3650") + S(rd(-14, -14, 10, 14, 3), "#2E3650") + phone(0, 10, .6) + "".join(note(x, y, 20, c) for x, y, c in [(60, -90, BLUE), (110, -110, P)])
@sc("landing")
def _(): return S(rd(-174, 40, 348, 30, 0), "#5A6178") + "".join(S(rd(x, 52, 30, 5, 0), "#FFFFFF", 0) for x in range(-170, 174, 60)) + f'<g transform="rotate(10 0 0)">' + plane(20, 10, 1.4) + '</g>' + "".join(ln(f"M{x} {y}l-40 -8", 3, "#9AA1B0") for x, y in [(-60, -10), (-70, 6)]) + building(140, 40, 30, 60, "#C9CED8") + k_check(-130, -100, 14)
@sc("sweatshirt")
def _(): return fig(0, GROUND, 1.5, "stand", "#9AA1B0", "smile") + S(rd(-26, 0, 52, 18, 6), "#868D9C", 2) + hanger_(110, -80, 1)
@sc("apply")
def _(): return S("M-120 70V-30H0V70Z", "#F4EBDD") + S(rd(-130, -50, 140, 24, 3), "#E0A458") + loaf(-60, 20, 1) + S(rd(-110, -10, 30, 30, 2), "#9CC8F0") + fig(80, GROUND, 1.1, "give", pick(G, BLUE), "smile", flip=True) + S(rd(20, -30, 40, 50, 2), "#FFFFFF") + z5_lines(26, -20, 28, 3, 10) + pencil_(140, -60, .8, 20)
@sc("cheat")
def _(): return desk2_(-60, GROUND, 2) + desk2_(80, GROUND, 2) + S(rd(-90, -24, 60, 6, 1), "#FFFFFF") + S(rd(50, -24, 60, 6, 1), "#FFFFFF") + fig(-60, GROUND, .9, "hold", pick(O, G), "flat", kid=True) + fig(80, GROUND, .9, "hold", BLUE, "smile", kid=True, flip=True) + ln("M-48 -30Q10 -60 60 -30", 3, RED) + k_cross(0, -100, 16, RED, 6)
@sc("depend")
def _(): return sun_(-110, -90, 22) + cloud(110, -90, 1, "#9AA1B0") + "".join(drop(x, y, 5, "#5EB4E8") for x, y in [(90, -50), (120, -40)]) + fig(0, GROUND, 1.1, "stand", pick(G, O), "flat") + ln("M-20 -40Q-60 -70 -80 -80M20 -40Q60 -70 80 -70", 3, "#9AA1B0") + tent_(-110, GROUND, .6) + S(rd(90, 30, 50, 40, 2), "#C68B59")
@sc("express")
def _(): return fig(-40, GROUND, 1.3, "up", P, "open") + "".join(note(x, y, s, c) for x, y, s, c in [(30, -100, 28, RED), (80, -70, 24, BLUE), (60, -120, 20, G)]) + heart(110, -110, 1, RED) + heart(130, -60, .7, P) + S(rd(-130, 30, 40, 40, 2), "#3A4256")
@sc("match")
def _(): return fig(0, GROUND, 1.3, "hold", "#FFFFFF", "smile", "#8B5A3C") + S("M30 10h40l-6 40h-28Z", RED) + ln("M36 10q14 -24 28 0", 3, RED) + S(rd(-22, 60, 18, 10, 4), RED) + S(rd(4, 60, 18, 10, 4), RED) + sparkle(-80, -60, 9) + sparkle(110, -30, 7) + k_check(-110, -100, 14)
@sc("produce")
def _(): return S(rd(-174, -10, 348, 80, 0), "#C9E7A0") + "".join(ln(f"M{x} 70V20", 3, G) + S(f"M{x} 20q-6 -16 0 -30q6 14 0 30Z", Y) for x in range(-160, 174, 24)) + tractor_(80, 10, .8) + "".join(S(rd(x, -30, 30, 24, 3), "#FFFFFF") for x in (-140, -100))
@sc("regret")
def _(): return table2_(-40, GROUND, 160, 50) + plate(-40, 10, 1) + "".join(S(f"M{x} 6l10 -8l6 8Z", P) for x in (-70, -50)) + fig(80, GROUND, 1.2, "stand", pick(O, G), "sad", flip=True) + S(ed(80, 20, 24, 18), "#FFD84D", 2) + sweat(100, -50) + bubble(110, -110, "…", 22)
@sc("rush")
def _(): return S(rd(-174, 30, 348, 40, 0), "#C9CED8") + train2_(90, 30, .8, "#3D6AE0", 1) + "".join(fig(x, GROUND, .8, "run", c, "open") + ln(f"M{x-30} {y}h-24", 3, "#9AA1B0") for x, y, c in [(-120, -20, RED), (-60, 0, BLUE), (0, -30, G)]) + wall_clock(-130, -100, .6)
@sc("support")
def _(): return fig(0, GROUND, .9, "up", "#E5484D", "open", kid=True) + star(0, -110, 16, Y) + "".join(fig(x, GROUND, 1, "up", c, "smile", h) for x, c, h in [(-130, BLUE, B), (-70, P, "#8B5A3C"), (70, G, "#C9CED8"), (130, O, B)]) + "".join(heart(x, -90, .6, RED) for x in (-100, 100))
@sc("announce")
def _(): return board2_(0, -110, 200, 80) + fig(-110, GROUND, 1.2, "point", "#2E3650", "open", "#8B5A3C") + k_megaphone(-80, -40, .8) + "".join(fig(x, GROUND, .7, "up", c, "open", kid=True) for x, c in [(30, RED), (90, BLUE), (150, G)])
@sc("cure")
def _(): return fig(-40, GROUND, 1.2, "hold", pick(G, O), "smile") + S(rd(-14, -40, 24, 36, 6), "#FFFFFF") + S(rd(-16, -46, 28, 10, 3), RED) + S(rd(-10, -26, 16, 8, 1), "#9CC8F0", 1.5) + arrow(30, -50, 90, -50, G, 4) + S(cd(130, -50, 24), "#FFFFFF") + k_check(130, -52, 12) + sparkle(-110, -100, 8)
@sc("register")
def _(): return fig(110, GROUND, 1.1, "point", "#2E3650", "smile", flip=True) + S(rd(-20, 10, 190, 60, 3), "#8B5A3C") + S(rd(10, -4, 50, 16, 2), "#FFFFFF") + fig(-90, GROUND, 1.1, "hold", pick(G, O), "smile") + pencil_(-40, -30, .8, 40) + suitcase_(-150, GROUND, .8)
@sc("put on")
def _(): return door_(130, GROUND, .9) + fig(-20, GROUND, 1.2, "sit", pick(G, BLUE), "smile", kid=True) + boots_(40, GROUND, 1, Y) + boots_(-40, GROUND, 1, Y) + umbrella(-120, 0, 1, RED) + ln("M-120 0V60", 3) + "".join(drop(x, y, 5, "#5EB4E8") for x, y in [(80, -110), (150, -120)])
@sc("fill in")
def _(): return S(rd(-90, -120, 180, 180, 3), "#FFFFFF") + "".join(ln(f"M-70 {y}h40", 2.5, B) + S(rd(-20, y - 10, 90, 16, 2), "#EAF0FF", 2) for y in (-90, -60, -30, 0)) + ln("M-14 -92h50M-14 -62h30", 2, BLUE) + pencil_(80, -50, 1.4, -40) + k_check(60, 34, 10)
@sc("throw away")
def _(): return trashcan_(80, GROUND, 1.2) + fig(-60, GROUND, 1.2, "give", pick(O, G), "smile") + f'<g transform="rotate(30 20 -50)">' + S(rd(10, -70, 18, 40, 5), "#9CC8F0") + '</g>' + ln("M0 -70q40 -40 70 0", 3, "#9AA1B0").replace('stroke-width', 'stroke-dasharray="6 6" stroke-width') + k_cross(130, -110, 12, RED, 5)
@sc("turn down")
def _(): return S(rd(-140, -60, 100, 120, 6), "#3A4256") + S(cd(-90, -20, 30), "#5A6178", 2) + S(cd(-90, 36, 14), "#5A6178", 2) + S(cd(10, 10, 20), "#C9CED8") + ln("M10 10l-10 -14", 4) + arrow(40, -10, 40, 40, BLUE, 4) + fig(110, GROUND, 1.1, "point", pick(G, O), "smile", flip=True) + "".join(note(x, y, 16, c) for x, y, c in [(-30, -100, P), (-60, -120, BLUE)])
@sc("take place")
def _(): return cal12_(-100, -10, .6) + "".join(lantern2_(x, -80, .8) for x in (40, 90, 140)) + ln("M10 -110Q90 -70 174 -110", 2) + fig(70, GROUND, .9, "wave", P) + fig(130, GROUND, .8, "up", BLUE, kid=True)
@sc("pay back")
def _(): return fig(-80, GROUND, 1.1, "give", pick(G, O), "smile") + k_bill(-20, -40, 1.2, -6) + coin(-10, -16, 9, Y) + fig(90, GROUND, 1.1, "hold", BLUE, "smile", flip=True) + arrow(-40, -90, 50, -90, G, 4) + arrow(50, -110, -40, -110, "#C9CED8", 3)
@sc("call back")
def _(): return fig(-100, GROUND, 1, "hold", pick(G, O), "smile") + phone(-76, -40, .7) + fig(100, GROUND, 1, "hold", BLUE, "smile", flip=True) + phone(76, -40, .7, True) + ln("M-60 -60Q0 -120 60 -60", 3, "#9AA1B0").replace('stroke-width', 'stroke-dasharray="6 6" stroke-width') + arrow(40, -76, 60, -60, "#9AA1B0", 3) + wall_clock(0, -20, .5)
@sc("sort out")
def _(): return "".join(box2_(x, GROUND, 70, 50, c) for x, c in [(-110, "#C68B59"), (0, "#C68B59"), (110, "#C68B59")]) + "".join(shirt(x, -10, .7, c) for x, c in [(-110, RED), (0, BLUE), (110, G)]) + fig(-40, GROUND, .9, "hold", P, "smile") + shirt(-10, -60, .6, Y)
@sc("normal")
def _(): return thermo_(-60, -40, 1.4) + S(cd(-60, 30, 12), G, 0) + bed_(70, 50, 1) + fig(70, 30, .7, "sit", pick(O, G), "smile", kid=True) + k_check(140, -90, 14) + sun_(-140, -100, 14)
@sc("active")
def _(): return fig(-40, GROUND, 1.2, "run", "#E5484D", "open", "#C9CED8") + S(rd(-54, -20, 28, 6, 2), "#FFFFFF", 0) + "".join(ln(f"M{x} {y}h-30", 3, "#9AA1B0") for x, y in [(-90, -20), (-96, 0), (-90, 20)]) + bike(90, 50, .9) + ball(140, 60, 10, Y) + sun_(130, -100, 16)
@sc("double")
def _(): return S("M-20 70L-40 0H40L20 70Z", "#E0A458") + "".join(ln(f"M{x} 0l10 70", 2, "#C9853A") for x in (-30, -10, 10)) + S(cd(0, -24, 34), P) + S(cd(0, -80, 30), "#FFFFFF") + S(cd(-8, -116, 8), RED) + fig(-130, GROUND, 1, "up", pick(O, G), "open", kid=True) + fig(120, GROUND, .9, "stand", pick(BLUE, G), "smile", flip=True)
@sc("glad")
def _(): return fig(-50, GROUND, 1.2, "wave", RED, "open") + fig(50, GROUND, 1.2, "wave", BLUE, "open", flip=True) + heart(0, -100, 1.2, P) + "".join(sparkle(x, y, 7) for x, y in [(-120, -90), (120, -90)])
@sc("medium")
def _(): return "".join(cup(x, 60, s, c, False) for x, s, c in [(-90, 1.2, "#FFFFFF"), (0, 1.8, "#FFFFFF"), (100, 2.4, "#FFFFFF")]) + S(cd(0, -70, 22), "none", 0) + ln("M-22 -70a22 22 0 1 0 44 0a22 22 0 1 0 -44 0", 5, RED) + hand(0, -14, 24, "#FFE3C8", 0)
@sc("previous")
def _(): return z5_house(-90, GROUND, 1.6, "#9CC8F0", RED) + fig(-150, GROUND, .8, "hold", "#C9CED8", "smile", "#C9CED8") + S(rd(-140, -10, 14, 30, 2), BLUE) + arrow(-20, -80, 40, -80, "#9AA1B0", 4) + fig(90, GROUND, 1.1, "wave", pick(G, O), "smile", flip=True) + suitcase_(140, GROUND, .8)
@sc("specific")
def _(): return "".join(S(rd(x, -60, 24, 80, 4), c) for x, c in [(-150, RED), (-120, O), (-90, Y), (-60, G), (-30, "#5EB4E8"), (0, BLUE), (30, LAV), (60, P)]) + ln("M-18 -80a30 30 0 1 0 0.1 0", 0) + S(cd(-48, -80, 14), "none", 0) + arrow(-48, -120, -48, -70, B, 4) + fig(130, GROUND, 1, "point", pick(G, O), "open", flip=True)
@sc("unique")
def _(): return "".join(snowflake(x, y, r) for x, y, r in [(-110, -60, 30), (0, -80, 34), (110, -50, 28)]) + "".join(ln(f"M{x-12} {y-12}l24 24M{x+12} {y-12}l-24 24", 3, "#9CC8F0") for x, y in [(0, -80)]) + magnifier_(30, 20, 1) + fig(-130, GROUND, .8, "point", pick(O, G), "open", kid=True)
@sc("athletic")
def _(): return fig(-60, GROUND, 1.2, "run", "#E5484D", "open") + S(rd(-74, -20, 28, 10, 2), "#FFFFFF", 0) + hoop_(140, GROUND, .8) + ball(100, -40, 14, O) + "".join(ln(f"M{x} {y}h-30", 3, "#9AA1B0") for x, y in [(-110, -10), (-116, 10)])
@sc("complicated")
def _(): return S(rd(-130, -110, 260, 170, 6), "#C9CED8") + "".join(S(cd(x, y, r), c) + ln(f"M{x} {y}l{r*.6} {-r*.6}", 3) for x, y, r, c in [(-90, -60, 22, Y), (-30, -70, 16, "#FFFFFF"), (40, -60, 26, "#9CC8F0"), (100, -70, 16, "#FFFFFF")]) + "".join(S(rd(x, 0, 16, 16, 3), c) for x, c in [(-100, RED), (-70, G), (-40, BLUE), (-10, Y), (20, RED), (50, G), (80, BLUE)]) + ln("M-110 30Q-40 60 20 30T110 40M-60 -20q20 30 60 0", 3, O) + fig(150, GROUND, .8, "stand", pick(G, BLUE), "flat", flip=True) + bubble(150, -110, "?", 20)
@sc("evil")
def _(): return S(rd(-174, -131, 348, 261, 0), "#3A2F5A") + castle_(80, 40, 1.4, "#5A6178") + crescent(-130, -100, .7) + fig(-50, GROUND, 1.2, "point", "#2E2348", "flat", B) + S("M-74 -30L-50 -100L-26 -30Z", "#2E2348") + S(ed(-50, -30, 32, 6), "#2E2348") + "".join(sparkle(x, y, 5, "#B9A6F0") for x, y in [(-10, -50), (10, -70)])
@sc("global")
def _(): return k_globe(0, -30, 80) + cloud(-40, -60, .5, "#9AA1B0") + "".join(thermo_(x, y, .5) for x, y in [(110, -90)]) + arrow(-130, 50, -90, 10, RED, 4) + arrow(130, 50, 90, 10, RED, 4) + sun_(-130, -100, 16)
@sc("informal")
def _(): return z5_wall("#FFF1DC") + sofa(-60, 60, 1) + fig(-100, 50, .8, "sit", G, "open") + fig(-30, 50, .8, "sit", O, "smile") + table2_(80, GROUND, 120, 40) + pizza_(80, 20, .5) + cup(120, 26, .6, BLUE) + fig(150, GROUND, .8, "wave", P, "smile", flip=True)
@sc("mysterious")
def _(): return S("M-174 -40L0 -131L174 -40Z", "#8B6A4F") + S(rd(-174, -40, 348, 110, 0), "#C9A06A") + chest_(0, 50, 1.4, False) + "".join(sparkle(x, y, 7, "#B9A6F0") for x, y in [(-40, -30), (50, -10), (0, -60)]) + bubble(-110, -40, "?", 24) + fig(110, GROUND, .9, "point", pick(G, O), "open", kid=True, flip=True)
@sc("peaceful")
def _(): return S(rd(-174, 10, 348, 60, 0), "#9BD08A") + "".join(z5_house(x, 20, .9, "#FFF1DC", c) for x, c in [(-110, RED), (-40, BLUE)]) + tree(60, -10, 1) + pond(120, 50, 40, 10) + bird(40, -90, .9, BLUE, True) + sun_(130, -100, 18) + cloud(-60, -100, .8, "#FFFFFF")
@sc("reliable")
def _(): return car_(-20, 50, 2, "#7FA7D9") + S(rd(-60, -10, 30, 10, 2), "#9AA1B0") + fig(120, GROUND, 1, "hold", pick(G, O), "smile", "#C9CED8", flip=True) + k_check(120, -100, 14) + "".join(sparkle(x, y, 7) for x, y in [(-110, -60), (60, -70)])
@sc("spectacular")
def _(): return S(rd(-174, -131, 348, 261, 0), "#22305A") + "".join("".join(ln(f"M{x+r*.3*math.cos(a)} {y+r*.3*math.sin(a)}L{x+r*math.cos(a)} {y+r*math.sin(a)}", 4, c) for a in [i * math.pi / 8 for i in range(16)]) for x, y, r, c in [(-110, -80, 50, P), (0, -100, 56, Y), (110, -80, 48, "#7FD98A"), (-50, -10, 30, RED), (70, -10, 34, "#9CC8F0")]) + "".join(fig(x, GROUND, .6, "up", c, "open") for x, c in [(-100, O), (0, G), (100, BLUE)])
@sc("thrilling")
def _(): return ln("M-174 60Q-120 -120 -40 -40T80 -60T174 -100", 8, RED) + "".join(ln(f"M{x} {y}V70", 3, "#9AA1B0") for x, y in [(-140, 0), (-90, -40), (-20, -40), (40, -40), (110, -66)]) + f'<g transform="rotate(30 -100 -60)">' + S(rd(-130, -80, 60, 26, 6), Y) + '</g>' + fig(-105, -60, .5, "up", BLUE, "open") + "".join(ln(f"M{x} {y}l-16 8", 3, "#9AA1B0") for x, y in [(-60, -90), (-54, -76)])
@sc("useless")
def _(): return "".join(drop(x, y, 6, "#5EB4E8") for x, y in [(-150, -100), (-110, -60), (-60, -110), (100, -100), (150, -60), (130, -120)]) + fig(10, GROUND, 1.2, "hold", pick(O, G), "sad") + S("M30 -50Q60 -100 100 -70Q80 -80 70 -60Q60 -90 40 -60Z", RED) + ln("M60 -80L36 -20", 3) + ln("M60 -60l20 -40M70 -66l26 -10", 2) + sweat(-10, -60) + tear_face(-20, -30)
@sc("apparently")
def _(): return tvset_(-60, 30, 1.4, cloud(-60, -20, .5, "#FFFFFF") + "".join(snowflake(x, y, 5) for x, y in [(-80, 0), (-40, 0)])) + fig(80, GROUND, 1.1, "point", pick(G, O), "open", flip=True) + bubble(90, -100, "!", 22) + crescent(140, -40, .5)
@sc("generally")
def _(): return cal12_(-110, -10, .6) + "".join(k_check(-150 + i * 18, 30, 5, G, 3) for i in range(5)) + wall_clock(60, -80, .9, -90, 0) + fig(60, GROUND, 1, "up", pick(G, O), "smile") + bed_(140, 50, .6)
@sc("personally")
def _(): return fig(0, GROUND, 1.3, "point", pick(G, O), "smile") + S(rd(-20, -10, 10, 10, 2), "none", 0) + hand(-20, -10, 20, "#FFE3C8", 60) + sun_(110, -90, 24) + "".join(heart(x, y, .7, RED) for x, y in [(70, -110), (150, -40)]) + S(rd(-160, 30, 60, 40, 2), "#5EB4E8") + ball(-130, 20, 12, Y)
@sc("urgently")
def _(): return fig(-80, GROUND, 1, "stand", pick(O, G), "sad") + S(rd(-110, -30, 20, 6, 2), "#FFFFFF", 0) + fig(40, GROUND, 1, "point", BLUE, "open") + phone(70, -50, .8, True) + ambulance_(120, 70, .6) + "".join(ln(f"M{x} {y}l8 -10", 4, RED) for x, y in [(130, -110), (150, -100)])
@sc("jeans")
def _(): return fig(0, GROUND, 1.5, "stand", "#FFFFFF", "smile") + S("M-14 18H14L18 70H4L0 34L-4 70H-18Z", "#3D6AE0") + ln("M0 20V34M-10 26h6", 2, "#22305A") + hanger_(110, -60, .9)
@sc("headphones")
def _(): return fig(0, GROUND, 1.4, "hold", P, "smile", "#8B5A3C") + ln(f"M-26 {k_head(0, 1.4)-4}Q0 {k_head(0, 1.4)-44} 26 {k_head(0, 1.4)-4}", 6, "#2E3650") + S(rd(-34, k_head(0, 1.4) - 10, 14, 22, 4), "#2E3650") + S(rd(20, k_head(0, 1.4) - 10, 14, 22, 4), "#2E3650") + "".join(note(x, y, 22, c) for x, y, c in [(-90, -90, BLUE), (90, -100, RED), (110, -40, G)])
@sc("interview")
def _(): return table2_(0, GROUND, 160, 50) + fig(-110, GROUND, 1.1, "sit", "#2E3650", "smile") + fig(100, GROUND, 1.1, "sit", "#5A6178", "smile", "#8B5A3C", flip=True) + S(rd(30, -4, 40, 10, 2), "#FFFFFF") + S(rd(-60, 10, 30, 16, 2), "#8B5A3C") + sweat(-90, -60)
@sc("blister")
def _(): return S("M-150 40Q-160 0 -120 -10L60 -20Q140 -20 150 30Q150 60 100 60H-130Q-150 60 -150 40Z", "#FFE3C8") + "".join(S(ed(x, -12, 10, 8), "#FFE3C8") for x in (90, 114, 134)) + S(cd(-60, 10, 16), "#FFF6D6", 2) + S(cd(-60, 10, 7), "#F4A6BD", 0) + sneaker_(-40, -80, 1) + ln("M-60 -40v20", 3, RED)
@sc("highway")
def _(): return S("M-174 -10H174V70H-174Z", "#5A6178") + "".join(S(rd(x, 26, 30, 5, 0), "#FFFFFF", 0) for x in range(-170, 174, 60)) + car_(-110, 20, .7, RED) + car_(-10, 20, .7, Y) + truck_(110, 20, .6, BLUE) + car_(40, 64, .7, G) + car_(140, 64, .7, "#FFFFFF") + ln("M-174 -10H174", 4, "#C9CED8") + tree(-140, -40, .7) + tree(150, -40, .7)
@sc("van")
def _(): return S(rd(-174, 40, 348, 30, 0), "#9BD08A") + S("M-120 50V-50Q-120 -70 -100 -70H70L110 -20V50Z", "#FFFFFF") + S(rd(-100, -54, 50, 30, 3), "#9CC8F0", 2) + S(rd(-40, -54, 50, 30, 3), "#9CC8F0", 2) + S("M30 -54H66L90 -24H30Z", "#9CC8F0", 2) + ln("M-120 0H110", 3, RED) + wheels_(-10, 60, (-70, 70), 16) + tent_(140, 40, .5) + S(rd(-110, -86, 110, 16, 4), O)
@sc("exit")
def _(): return z5_wall("#EAF0FF") + door_(60, GROUND, 1) + S(rd(10, -112, 100, 36, 4), G) + k_run_icon(40, -90) + arrow(70, -94, 100, -94, "#FFFFFF", 3) + fig(-90, GROUND, 1.1, "point", pick(O, P), "open")
@sc("pipe")
def _(): return z5_wall("#F4EBDD") + ln("M-174 -60H40Q60 -60 60 -40V10", 20, "#9AA1B0") + ln("M-174 -60H40Q60 -60 60 -40V10", 12, "#C9CED8") + S(rd(36, 10, 48, 14, 3), "#9AA1B0") + "".join(drop(60, y, 6, "#5EB4E8") for y in (34, 52)) + S(ed(60, 66, 40, 6), "#5EB4E8") + ln("M-120 -76v32M-40 -76v32", 4, "#5A6178") + fig(-110, GROUND, .9, "point", pick(G, O), "open")

# ---- 28回目 ----
def k_passport(x, y, s=1, col="#22305A"):
    return S(rd(x - 26 * s, y - 36 * s, 52 * s, 72 * s, 4), col) + ln(f"M{f(x-12*s)} {f(y-6*s)}a{f(12*s)} {f(12*s)} 0 1 0 {f(24*s)} 0a{f(12*s)} {f(12*s)} 0 1 0 {f(-24*s)} 0", 2, "#E8C15A") + ln(f"M{f(x-12*s)} {f(y-6*s)}h{f(24*s)}M{f(x)} {f(y-18*s)}v{f(24*s)}", 2, "#E8C15A")


def k_warn(x, y, s=1):
    return S(f"M{f(x)} {f(y-46*s)}L{f(x+42*s)} {f(y+26*s)}H{f(x-42*s)}Z", Y) + ln(f"M{f(x)} {f(y-22*s)}v{f(28*s)}", 6 * s, B) + dot(x, y + 16 * s, 4 * s)


def k_tablet(x, y, s=1, inner=""):
    return S(rd(x - 50 * s, y - 36 * s, 100 * s, 72 * s, 8), "#3A4256") + S(rd(x - 42 * s, y - 28 * s, 84 * s, 56 * s, 3), "#FFFFFF", 2) + inner


def k_ring(x, y, s=1):
    return ln(f"M{f(x-16*s)} {f(y)}a{f(16*s)} {f(16*s)} 0 1 0 {f(32*s)} 0a{f(16*s)} {f(16*s)} 0 1 0 {f(-32*s)} 0", 6 * s, Y) + S(f"M{f(x-10*s)} {f(y-16*s)}L{f(x)} {f(y-30*s)}L{f(x+10*s)} {f(y-16*s)}L{f(x)} {f(y-10*s)}Z", "#9CE0F5")


def k_fly(x, y, s=1):
    return S(ed(x - 6 * s, y - 8 * s, 7 * s, 4 * s), "#DDEFFF", 1.5) + S(ed(x + 6 * s, y - 8 * s, 7 * s, 4 * s), "#DDEFFF", 1.5) + S(ed(x, y, 7 * s, 5 * s), "#3A4256", 1.5)


def k_dove(x, y, s=1):
    return S(f"M{f(x-30*s)} {f(y)}Q{f(x-10*s)} {f(y-20*s)} {f(x+20*s)} {f(y-8*s)}L{f(x+36*s)} {f(y-14*s)}L{f(x+28*s)} {f(y-2*s)}Q{f(x)} {f(y+16*s)} {f(x-30*s)} {f(y)}Z", "#FFFFFF") + S(f"M{f(x-6*s)} {f(y-6*s)}Q{f(x-20*s)} {f(y-40*s)} {f(x+6*s)} {f(y-44*s)}Q{f(x+4*s)} {f(y-20*s)} {f(x+8*s)} {f(y-8*s)}Z", "#FFFFFF") + dot(x + 24 * s, y - 10 * s, 2) + ln(f"M{f(x+34*s)} {f(y-10*s)}q10 6 18 0", 3, G)


def k_stairs_grand(x, y, s=1):
    o = "".join(S(rd(x - (90 - i * 10) * s, y - (i + 1) * 16 * s, (180 - i * 20) * s, 16 * s, 0), "#C8264B" if i % 2 == 0 else "#B01F40", 2) for i in range(7))
    return o + ln(f"M{f(x-96*s)} {f(y)}L{f(x-40*s)} {f(y-112*s)}M{f(x+96*s)} {f(y)}L{f(x+40*s)} {f(y-112*s)}", 6, Y)


def k_bolt_nut(x, y, s=1):
    return S(f"M{f(x-16*s)} {f(y-10*s)}l{f(8*s)} {f(-12*s)}h{f(16*s)}l{f(8*s)} {f(12*s)}l{f(-8*s)} {f(12*s)}h{f(-16*s)}Z", "#9AA1B0") + S(rd(x - 6 * s, y + 2 * s, 12 * s, 40 * s, 1), "#C9CED8") + "".join(ln(f"M{f(x-6*s)} {f(y+8*s+i*7*s)}l{f(12*s)} {f(-4*s)}", 1.5, "#5A6178") for i in range(5))


def k_spoon_small(x, y, s=1, rot=0):
    return f'<g transform="rotate({rot} {x} {y})">' + S(ed(x, y, 10 * s, 7 * s), "#C9CED8") + S(ed(x, y, 6 * s, 3 * s), "#FFFFFF", 0) + ln(f"M{f(x+10*s)} {f(y)}h{f(40*s)}", 4 * s, "#C9CED8") + '</g>'


def k_can(x, y, s=1, col=RED):
    return S(rd(x - 14 * s, y - 36 * s, 28 * s, 36 * s, 3), col) + S(rd(x - 14 * s, y - 26 * s, 28 * s, 14 * s, 0), "#FFFFFF", 2)


def k_wipers(x, y, s=1, ang=-30):
    return f'<g transform="rotate({ang} {x} {y})">' + ln(f"M{f(x)} {f(y)}V{f(y-80*s)}", 5, "#2E3650") + '</g>'


def k_bed(x, y, s=1, sheet="#FFFFFF"):
    return S(rd(x - 100 * s, y - 50 * s, 16 * s, 50 * s, 3), "#8B5A3C") + S(rd(x - 90 * s, y - 30 * s, 190 * s, 22 * s, 4), "#8B5A3C") + S(rd(x - 86 * s, y - 42 * s, 180 * s, 14 * s, 4), sheet) + S(ed(x - 66 * s, y - 46 * s, 18 * s, 8 * s), "#FFFFFF") + ln(f"M{f(x-90*s)} {f(y-8*s)}V{f(y)}M{f(x+96*s)} {f(y-8*s)}V{f(y)}", 5, "#8B5A3C")


@sc("visa")
def _(): return z5_wall("#EAF0FF") + S(rd(-160, -10, 200, 80, 0), "#C68B59") + k_passport(-60, -40, 1.3) + S(rd(-20, -96, 90, 66, 4), "#FFFFFF") + ln("M4 -64a22 22 0 1 0 44 0a22 22 0 1 0 -44 0", 4, "#D9534F") + plane(26, -64, .35) + fig(-130, GROUND, 1, "give", pick(O, G), "smile") + fig(120, GROUND, 1.1, "hold", "#2E3650", "flat", flip=True) + globe2_(140, -100, 14)
@sc("attention")
def _(): return fig(-110, GROUND, 1.2, "up", "#2E3650", "open") + k_megaphone(-90, -40, .8) + "".join(fig(x, GROUND, .85, "stand", c, "open", flip=True) for x, c in [(40, RED), (90, BLUE), (140, G)]) + "".join(S(cd(x, k_head(x, .85) - 40, 6), Y, 0) for x in (40, 90, 140)) + bubble(-30, -110, "!", 24)
@sc("character")
def _(): return book2_(0, GROUND, 3.6, "#9CC8F0") + S(rd(-100, -80, 200, 130, 2), "#FFFFFF") + fox_(0, 30, 1.6) + "".join(tree(x, 40, .6) for x in (-70, 70)) + "".join(sparkle(x, y, 7) for x, y in [(-50, -60), (50, -60)])
@sc("danger")
def _(): return S(rd(-174, 20, 348, 50, 0), "#9BD08A") + S("M-174 -10L-40 70H-174Z", "#5A6178") + k_warn(40, -30, 1.4) + ln("M40 -4V70", 6, "#9AA1B0") + fig(140, GROUND, .9, "stand", pick(O, BLUE), "open", flip=True) + "".join(S(rd(x, 50, 18, 10, 2), "#8B6A4F") for x in (-140, -110, -90))
@sc("event")
def _(): return S(rd(-174, 20, 348, 50, 0), "#9BD08A") + building(-110, 30, 120, 120, "#F4EBDD") + ln("M-174 -90Q-90 -60 0 -90T174 -90", 2, "#9AA1B0") + "".join(S(f"M{x} {-90 + (8 if (x//40)%2 else 0)}l10 18l10 -18Z", c) for x, c in zip(range(-170, 170, 40), [RED, Y, BLUE, G, P, O, RED, Y, BLUE])) + "".join(fig(x, GROUND, .8, p, c, "smile", kid=True) for x, p, c in [(20, "run", RED), (70, "wave", BLUE), (120, "up", G), (160, "run", P)]) + ball(-30, 54, 12, "#FFFFFF")
@sc("insect")
def _(): return z5_leaf(0, 30, 6, -10) + beetle_(0, -10, 2.2) + magnifier_(-110, -60, 1.1) + fig(130, GROUND, .9, "point", pick(G, O), "open", kid=True, flip=True)
@sc("mood")
def _(): return fig(0, GROUND, 1.3, "walk", "#F48C9B", "smile", "#8B5A3C") + sun_(-120, -90, 24) + "".join(note(x, y, 22, c) for x, y, c in [(60, -100, BLUE), (100, -80, P)]) + "".join(z5_flower(x, 60, .8, c) for x, c in [(-140, RED), (-90, Y), (120, P), (160, O)])
@sc("rule")
def _(): return table2_(0, GROUND, 260, 40) + S(rd(-110, -10, 200, 30, 2), "#2F7A4A") + "".join(S(rd(x, -6, 18, 22, 0), "#FFFFFF" if (x // 20) % 2 else "#2F7A4A", 1) for x in range(-110, 90, 20)) + S(rd(80, -110, 80, 100, 2), "#FFFFFF") + "".join(S(cd(94, y, 4), B, 0) + ln(f"M104 {y}h44", 3, "#9AA1B0") for y in (-90, -70, -50, -30)) + fig(-150, GROUND, .9, "point", pick(O, BLUE), "open") + dice_(30, 4, .6)
@sc("victory")
def _(): return "".join(fig(x, GROUND, 1, "up", RED, "open") for x in (-120, -50, 20)) + trophy_(-50, k_head(-50, 1) - 50, .7) + confetti_([(-150, -100), (-90, -120), (0, -110), (60, -90), (-20, -60), (-160, -40)]) + fig(130, GROUND, .9, "stand", BLUE, "sad", flip=True)
@sc("average")
def _(): return z5_panel(-150, -110, 300, 170) + z5_bars(-120, 50, [70, 100, 60, 90, 140], 26, 18, ["#9CC8F0"] * 4 + [O]) + ln("M-130 -38H140", 3, RED).replace("/>", ' stroke-dasharray="8 6"/>') + fig(150, GROUND, .8, "point", O, "smile", flip=True, kid=True)
@sc("ceremony")
def _(): return S(rd(-174, 20, 348, 50, 0), "#9BD08A") + S("M-60 70V-40Q0 -110 60 -40V70", "none") + ln("M-60 70V-40Q0 -110 60 -40V70", 8, "#FFFFFF") + "".join(z5_flower(x, y, .7, c) for x, y, c in [(-60, -40, P), (-30, -80, RED), (30, -80, P), (60, -40, RED), (0, -96, Y)]) + fig(-24, GROUND, 1.1, "stand", "#2E3650", "smile") + veil_(24, k_head(24, 1.1), 1.1) + gown_(24, GROUND, 1.1) + "".join(fig(x, GROUND, .7, "stand", c, "smile") for x, c in [(-150, BLUE), (-110, G), (120, O), (160, P)])
@sc("community")
def _(): return S(rd(-174, 20, 348, 50, 0), "#9BD08A") + "".join(z5_house(x, 20, .7, "#FFF1DC", c) for x, c in [(-140, RED), (140, BLUE)]) + ln("M-174 -100Q0 -70 174 -100", 2, "#9AA1B0") + "".join(lantern2_(x, -86 + abs(x) * .17 - 30, .5, c) for x, c in [(-100, RED), (-40, Y), (40, RED), (100, Y)]) + "".join(fig(x, GROUND, s, p, c, "smile", kid=k) for x, s, p, c, k in [(-80, 1, "wave", G, False), (-30, .7, "up", P, True), (20, 1, "hold", O, False), (70, .7, "run", BLUE, True)])
@sc("degree")
def _(): return sun_(-100, -80, 34) + thermo_(40, -10, 1.4, .85) + txt(110, -40, "30°", 40, RED) + fig(-120, GROUND, .9, "stand", Y, "tired") + sweat(-100, -10)
@sc("document")
def _(): return table2_(0, GROUND, 260, 40) + paper_(-50, -80, 110, 120) + z5_lines(-40, -66, 80, 5, 14) + ln("M-30 22h60", 2, B) + pencil_(50, 0, 1, -40) + fig(-150, GROUND, .9, "point", "#2E3650", "smile") + fig(140, GROUND, 1, "hold", pick(O, G), "flat", flip=True)
@sc("explanation")
def _(): return board2_(-20, -110, 220, 110) + ln("M-110 -70h40M-50 -70l20 0", 3, "#FFFFFF") + arrow(-110, -40, -10, -40, Y, 4) + ln("M12 -50a18 18 0 1 0 36 0a18 18 0 1 0 -36 0", 3, "#FFFFFF") + fig(130, GROUND, 1.1, "point", "#2E3650", "smile", flip=True) + "".join(fig(x, GROUND, .7, "sit", c, "smile", kid=True) for x, c in [(-120, RED), (-50, G)]) + k_bulb(-90, -10, .6, True)
@sc("graph")
def _(): return z5_panel(-150, -110, 300, 170) + ln("M-130 -100V40H140", 3) + ln("M-120 20L-80 -10L-40 0L0 -50L40 -30L80 -80L120 -70", 5, RED) + "".join(S(cd(x, y, 5), RED) for x, y in [(-120, 20), (-80, -10), (-40, 0), (0, -50), (40, -30), (80, -80), (120, -70)]) + thermo_(-150, 40, .4, .6)
@sc("injury")
def _(): return fig(-20, GROUND, 1.2, "stand", pick(BLUE, G), "sad") + S(rd(-14, 30, 16, 30, 3), "#FFFFFF") + ln("M-14 38h16M-14 46h16", 1.5, "#C9CED8") + crutch_(30, GROUND, 1, 0) + fig(110, GROUND, 1, "point", "#FFFFFF", "smile", flip=True) + ln("M110 14v16M102 22h16", 4, RED)
@sc("length")
def _(): return table2_(0, GROUND, 280, 50) + tape_m(-140, 12, 1, 280) + arrow(-60, -20, -140, -20, O, 3) + arrow(60, -20, 140, -20, O, 3) + fig(-60, GROUND, 1, "hold", pick(O, G), "smile")
@sc("nightmare")
def _(): return S(rd(-174, -131, 348, 261, 0), "#22305A") + k_bed(-30, GROUND, 1, "#9CC8F0") + fig(-80, 30, .9, "sit", "#9CC8F0", "open", kid=True) + sweat(-50, -40) + S(cd(80, -80, 46), "#3A2F5A") + S(cd(50, -40, 9), "#3A2F5A") + S(cd(34, -20, 5), "#3A2F5A") + ghost_(80, -60, .9) + crescent(-140, -100, .8)
@sc("patience")
def _(): return z5_water(30, "#5EB4E8") + S(rd(-174, 0, 140, 70, 0), "#9BD08A") + fig(-100, 0, 1, "sit", pick(O, G), "flat") + rod_(-80, -30, 1, (60, -60)) + ln("M60 -60V40", 1.5, "#9AA1B0") + wall_clock(120, -100, .6) + zz(-60, -70, .8)
@sc("pole")
def _(): return S(rd(-174, 20, 348, 50, 0), "#9BD08A") + ln("M0 70V-120", 8, "#C9CED8") + S(cd(0, -122, 6), Y) + S("M4 -118H90V-70H4Z", RED) + S(cd(46, -94, 12), "#FFFFFF", 0) + fig(-90, GROUND, 1, "point", pick(G, BLUE), "smile") + fig(110, GROUND, .8, "stand", P, "smile", kid=True)
@sc("protest")
def _(): return building(-130, 30, 80, 150, "#C9CED8") + building(130, 30, 80, 150, "#C9CED8") + "".join(fig(x, GROUND, .9, "up", c, "open") + S(rd(x - 24, -110, 48, 34, 3), "#FFFFFF") + k_cross(x, -93, 9, RED, 4) for x, c in [(-60, RED), (0, BLUE), (60, G)]) + "".join(fig(x, GROUND, .8, "walk", c, "open") for x, c in [(-110, O), (110, P)])
@sc("route")
def _(): return S(rd(-174, -131, 348, 261, 0), "#EAF4E4") + ln("M-174 -60H174M-80 -131V130M60 -131V130M-174 30H174", 14, "#FFFFFF") + ln("M-140 30H-80V-60H60V-110", 6, RED).replace("/>", ' stroke-dasharray="10 8"/>') + S(cd(-140, 30, 10), BLUE) + building(60, -100, 60, 30, "#5A6178") + train2_(110, -120, .4) + k_icon_person(-140, 20, .7, "#FFFFFF")
@sc("signature")
def _(): return paper_(-90, -110, 180, 140) + z5_lines(-74, -94, 140, 5, 14) + ln("M-30 0h100", 2) + ln("M-20 -8c10 -20 20 10 30 -8s16 10 24 -6s10 6 20 -2", 3, "#22305A") + hand(-60, 0, 26, "#FFE3C8", -20) + pencil_(110, 20, 1, -50) + k_check(-150, -40, 0, G, 0)
@sc("staff")
def _(): return z5_wall("#F4EBDD") + chandelier_(0, -110, .7) + "".join(fig(x, GROUND, 1, "wave" if i % 2 else "stand", "#2E3650", "smile") + bowtie_(x, k_head(x, 1) + 26, .5, RED) for i, x in enumerate((-120, -40, 40, 120))) + suitcase_(160, 60, .5, O)
@sc("symbol")
def _(): return S(rd(-174, -131, 348, 261, 0), "#DDEFFF") + cloud(-120, 40, 1, "#FFFFFF") + cloud(130, 30, .9, "#FFFFFF") + k_dove(-20, 0, 2.6) + ln("M70 -26q20 -10 40 4", 4, G) + "".join(z5_leaf(80 + i * 12, -28 + i, .8, 30 * (-1) ** i) for i in range(3)) + sparkle(-120, -100, 8) + sparkle(120, -90, 6)
@sc("threat")
def _(): return z5_water(0, "#7F9AA6") + "".join(S(rd(x, y, 24, 14, 3), c) for x, y, c in [(-120, 20, "#5A6178"), (-60, 40, "#C9CED8"), (60, 30, "#5A6178")]) + k_trashbag(110, 70, .7) + building(-110, 0, 60, 90, "#5A6178") + "".join(cloud(x, -100, .8, "#7F7F7F") for x in (-140, -80)) + turtle_(20, 0, 1.8) + sweat(60, -40)
@sc("tutor")
def _(): return table2_(0, GROUND, 260, 40) + book2_(-10, 30, 1.8, BLUE) + txt(-10, -6, "2+3", 18) + fig(-110, GROUND, 1.2, "point", "#7B5EA7", "smile", "#8B5A3C") + fig(110, GROUND, .9, "sit", pick(O, G), "open", kid=True, flip=True) + bubble(110, -60, "?", 20)
@sc("volunteer")
def _(): return z5_water(-20, "#5EB4E8") + S("M-174 -20Q0 -40 174 -20V70H-174Z", "#F2D59A") + "".join(fig(x, GROUND, 1, "hold", c, "smile") + S(rd(x - 10, k_head(x, 1) + 22, 20, 22, 2), Y, 2) for x, c in [(-110, G), (0, G), (110, G)]) + k_trashbag(-70, 60, .6) + "".join(S(rd(x, 54, 14, 6, 2), "#9AA1B0") for x in (40, 70, 150)) + k_can(150, 64, .5, BLUE)
@sc("editor")
def _(): return desk2_(0, GROUND, 2.6) + fig(-30, GROUND, 1.1, "hold", "#2E3650", "flat", "#C9CED8") + glasses_(-30, k_head(-30, 1.1), 1.1) + S(rd(10, -40, 90, 60, 2), "#F48C9B") + S(rd(18, -34, 74, 24, 0), "#FFFFFF", 0) + z5_lines(20, -2, 70, 2, 8) + pencil_(80, -10, .7, 30, RED) + ln("M60 -30l20 6", 3, RED)
@sc("soldier")
def _(): return z5_wall("#EAF0FF") + S(rd(-150, 10, 300, 14, 2), "#C68B59") + ln("M-130 24l10 20M130 24l-10 20", 6, "#8B5A3C") + ln("M-8 -20V10M8 -20V10", 7, "#2E3650") + S(rd(-16, -64, 32, 46, 3), RED) + S(rd(-16, -30, 32, 6, 0), "#FFFFFF") + S(cd(0, -76, 13), "#FFE3C8") + dot(-4, -78, 2) + dot(4, -78, 2) + S(rd(-13, -120, 26, 36, 5), "#2E3650") + ln("M22 -60V-110", 3, "#8B5A3C") + teddy_(-90, 10, .7) + blocks_tower(90, 10, 3) + fig(150, GROUND, .6, "point", O, "smile", kid=True, flip=True)
@sc("bolt")
def _(): return S(rd(-174, -20, 348, 40, 0), "#9AA1B0") + k_bolt_nut(0, -60, 1.4) + wrench_(60, -50, 1.4, -20) + hand(110, -30, 30, "#FFE3C8", -20) + "".join(S(cd(x, 0, 6), "#5A6178") for x in (-120, -60, 60, 120))
@sc("cottage")
def _(): return pond(40, 50, 140, 20) + S(rd(-174, 50, 348, 20, 0), "#9BD08A") + cabin_(-80, 50, 1) + "".join(tree(x, 40, .8) for x in (-160, 150)) + ln("M-50 -60q-10 -20 6 -30", 3, "#C9CED8") + duck_(60, 48, .6) + sun_(120, -100, 18)
@sc("flask")
def _(): return table2_(0, GROUND, 260, 40) + flask_(0, 30, 1.4, "#7FD98A") + S(rd(30, -60, 24, 50, 3), "#9CC8F0", 2) + ln("M42 -60q-20 -20 -34 0", 3, "#9CC8F0") + z5_coat(100, 1.1, "smile", flip=True) + goggles_(100, k_head(100, 1.1) - 4, .6) + bubbles_([(0, -40, 5), (8, -56, 4), (-8, -60, 3)])
@sc("pantry")
def _(): return z5_wall("#F4EBDD") + S(rd(-120, -120, 240, 190, 2), "#C68B59") + S(rd(-110, -110, 220, 180, 0), "#FFF1DC", 2) + ln("M-110 -50H110M-110 10H110", 5, "#C68B59") + "".join(k_can(x, -52, .8, c) for x, c in [(-80, RED), (-50, G), (-20, Y), (10, RED), (40, BLUE)]) + flour_bag(70, 8, .5) + "".join(S(rd(x, -20, 22, 30, 4), "#FFFFFF") for x in (-90, -60)) + fig(150, GROUND, .8, "point", pick(G, O), "smile", flip=True, kid=True)
@sc("teaspoon")
def _(): return table2_(0, GROUND, 260, 40) + cup(-30, 30, 1.6, BLUE, steam=True) + k_spoon_small(-10, -40, 1.4, -30) + "".join(S(rd(x, y, 5, 5, 1), "#FFFFFF", 1) for x, y in [(-14, -46), (-8, -50), (-4, -44)]) + S(rd(80, 0, 50, 30, 4), "#FFFFFF") + S(ed(105, 0, 25, 6), "#FFFFFF")
@sc("wiper")
def _(): return S(rd(-174, -131, 348, 261, 0), "#5A6178") + S("M-160 70L-130 -90H130L160 70Z", "#9CC8F0", 4) + "".join(ln(f"M{x} {y}l-4 12", 2, "#FFFFFF") for x, y in [(-100, -70), (-60, -30), (-20, -80), (40, -50), (90, -70), (110, -20), (0, 0)]) + k_wipers(-60, 66, 1.4, 40) + k_wipers(60, 66, 1.4, 20) + S(rd(-174, 60, 348, 20, 0), "#2E3650") + ln("M-130 -10q20 -30 40 -40", 3, "#DDEFFF")
@sc("siren")
def _(): return ambulance_(-20, 60, 1.4) + S(rd(-40, -30, 24, 14, 3), RED) + "".join(ln(f"M{-48 - i * 10} {-40 - i * 6}q-6 -10 0 -20M{-8 + i * 10} {-40 - i * 6}q6 -10 0 -20", 3, RED) for i in range(3)) + fig(130, GROUND, .9, "stand", pick(O, G), "open", flip=True) + hand(110, k_head(130, .9), 12, "#FFE3C8", 0)
@sc("mail")
def _(): return S(rd(-174, 20, 348, 50, 0), "#9BD08A") + mailbox_(-60, GROUND, 1.4) + "".join(envelope2_(x, y, .8) for x, y in [(30, -40), (60, -60)]) + fig(110, GROUND, 1, "hold", "#3D6AE0", "smile", flip=True) + S(rd(130, 0, 40, 30, 4), "#8B5A3C") + sun_(-140, -100, 16)
@sc("supper")
def _(): return z5_wall("#F4EBDD") + wall_clock(0, -100, .7, h=90, m=90) + table2_(0, GROUND, 260, 40) + "".join(plate(x, 22, .7, "stew") for x in (-60, 60)) + candle(0, 18, .6) + fig(-140, GROUND, 1, "sit", pick(O, G), "smile") + fig(140, GROUND, 1, "sit", BLUE, "smile", flip=True)
@sc("grandson")
def _(): return S(rd(-174, 20, 348, 50, 0), "#9BD08A") + fig(-50, GROUND, 1.2, "give", "#8B7B6A", "smile", "#E8E8E8") + fig(60, GROUND, .7, "up", pick(O, BLUE), "open", kid=True, flip=True) + ball(20, -40, 14, RED) + tree(150, 0, 1) + sparkle(20, -80, 6)
@sc("confusion")
def _(): return z5_wall("#EAF0FF") + S(rd(-80, -120, 160, 40, 3), "#2E3650") + "".join(S(rd(x, -112, 30, 24, 2), Y, 0) for x in (-70, -30, 10, 50)) + "".join(fig(x, GROUND, .9, p, c, m, flip=fl) for x, p, c, m, fl in [(-140, "walk", RED, "open", False), (-80, "run", BLUE, "sad", True), (-20, "stand", G, "flat", False), (40, "walk", O, "open", True), (100, "run", P, "sad", False), (150, "stand", "#7FA7D9", "open", True)]) + "".join(bubble(x, -66, "?", 16) for x in (-20, 150)) + arrow(-120, -50, -60, -70, "#9AA1B0", 3) + arrow(80, -50, 20, -70, "#9AA1B0", 3)
@sc("blog")
def _(): return laptop_(40, 60, 1.6) + S(rd(-6, -16, 90, 60, 2), "#FFFFFF", 2) + pot_soup(20, 20, .5) + z5_lines(46, -4, 34, 4, 10) + fig(-120, GROUND, 1.1, "point", pick(O, G), "smile", "#8B5A3C")
@sc("weekday")
def _(): return k_shopwin(-40, -20, 180, 100) + S(rd(-130, -110, 180, 30, 3), G) + "".join(S(rd(-110 + i * 30, 50, 24, 20, 3), G if i < 5 else "#C9CED8") for i in range(7)) + door_(110, GROUND, .9) + fig(160, GROUND, .8, "walk", pick(O, BLUE), "smile", flip=True)
@sc("dryer")
def _(): return z5_wall("#EAF4FF") + S(rd(-90, -80, 140, 150, 8), "#FFFFFF") + S(rd(-90, -80, 140, 26, 8), "#E4E6F0") + S(cd(30, -67, 6), G) + S(cd(-20, 10, 46), "#C9CED8") + S(cd(-20, 10, 36), "#DDEFFF", 2) + "".join(S(f"M{-20 + dx - 14} {10 + dy}q14 -12 28 0q-14 12 -28 0Z", c, 2) for dx, dy, c in [(-10, -12, RED), (10, 0, Y), (-6, 16, BLUE)]) + ln("M-40 -10q20 -20 40 0", 2, "#FFFFFF") + lbasket_(110, GROUND, 1) + "".join(ln(f"M{x} -100q6 -10 0 -20", 3, "#C9CED8") for x in (-40, 0))
@sc("arrange")
def _(): return table2_(0, GROUND, 240, 40) + vase2_(0, 20, 1.4) + "".join(ln(f"M0 -20L{x} {y}", 3, G) + z5_flower(x, y, .8, c) for x, y, c in [(-40, -70, RED), (0, -90, Y), (40, -70, P), (-20, -50, O), (24, -50, "#FFFFFF")]) + fig(-140, GROUND, 1, "give", P, "smile", "#8B5A3C") + rose_(-100, -20, .6)
@sc("compete")
def _(): return S(rd(-174, 20, 348, 50, 0), "#D9774A") + ln("M-174 36H174M-174 54H174", 3, "#FFFFFF") + "".join(fig(x, GROUND, .8, "run", c, "open") for x, c in [(-150, RED), (-110, BLUE), (-70, G), (-30, Y), (10, P), (50, O), (90, "#7FA7D9"), (130, "#3A4256")]) + ln("M164 -60V70", 3, "#FFFFFF") + S("M164 -60h10v8h-10Z", B)
@sc("destroy")
def _(): return z5_water(30, "#4A6A8A") + S(rd(-174, 10, 60, 60, 0), "#8C6A4F") + S(rd(114, 10, 60, 60, 0), "#8C6A4F") + S("M-114 10H-30L-20 30L-40 40L-114 30Z", "#C9CED8") + S("M114 10H40L30 34L50 42L114 30Z", "#C9CED8") + "".join(S(rd(x, y, 18, 10, 2), "#C9CED8") for x, y in [(-10, 50), (10, 58)]) + cloud(-40, -90, 1.2, "#5A6178") + lightning_(0, -60, .9) + "".join(ln(f"M{x} -60l-10 20", 2, "#9CC8F0") for x in (-120, -80, 60, 100, 140))
@sc("fail")
def _(): return S(rd(-174, 20, 348, 50, 0), "#9AA1B0") + car_(-50, 70, 1.2, O) + S(rd(-110, -40, 34, 20, 3), "#FFFFFF") + fig(110, GROUND, 1, "hold", "#2E3650", "flat", flip=True) + paper_(60, -50, 34, 44) + k_cross(77, -28, 10, RED, 4) + fig(-150, GROUND, .8, "stand", pick(O, G), "sad") + tear_face(-150, -10)
@sc("mention")
def _(): return fig(-90, GROUND, 1.1, "point", P, "open", "#8B5A3C") + fig(0, GROUND, 1.1, "stand", BLUE, "smile", flip=True) + bubble2_(-80, -110, 70, 40) + k_icon_person(-80, -92, .6, G) + fig(130, GROUND, 1, "stand", G, "open", flip=True) + bubble(130, -60, "!", 20)
@sc("prove")
def _(): return fig(-80, GROUND, 1.1, "point", pick(O, G), "open") + S(rd(-10, -100, 120, 90, 2), "#FFFFFF") + camera2_(50, -54, .8) + magnifier_(120, 20, .8) + fig(150, GROUND, .8, "stand", BLUE, "flat", flip=True) + bubble(-90, -110, "?", 22)
@sc("release")
def _(): return S(rd(-174, 20, 348, 50, 0), "#9BD08A") + cage2_(-60, GROUND, .8) + "".join(bird(x, y, s, BLUE, fly=True) for x, y, s in [(40, -60, 1), (100, -100, .8)]) + fig(-130, GROUND, 1, "up", pick(O, G), "smile") + fig(10, GROUND, .7, "wave", RED, "open", kid=True) + sun_(140, -100, 16)
@sc("scare")
def _(): return bang_(-90, -60, 40, Y) + "".join(ln(f"M{-50} {-60 + d}l20 {d / 2}", 3, O) for d in (-20, 0, 20)) + kitten_(60, 50, 1.6, "#9AA1B0") + "".join(ln(f"M{x} {y}l{dx} {dy}", 3, "#9AA1B0") for x, y, dx, dy in [(40, 0, -6, -14), (60, -6, 0, -16), (80, 0, 6, -14)]) + sweat(100, 0) + bubble(100, -80, "!", 26)
@sc("suppose")
def _(): return fig(-80, GROUND, 1.2, "point", "#7FA7D9", "smile") + fig(70, GROUND, 1, "stand", pick(O, G), "tired", kid=True, flip=True) + ln("M56 4q14 10 28 0", 2) + "".join(ln(f"M{x} {y}q4 -6 8 0", 2, O) for x, y in [(90, 0), (96, 12)]) + S(cd(110, -80, 30), "#FFFFFF") + S(cd(84, -46, 6), "#FFFFFF") + bowl(110, -74, .6)
@sc("annoy")
def _(): return fig(0, GROUND, 1.3, "stand", pick(G, BLUE), "flat") + k_fly(60, -100, 1.6) + ln("M30 -110q-20 20 0 34q20 14 -6 30", 2, "#9AA1B0").replace("/>", ' stroke-dasharray="3 5"/>') + "".join(ln(f"M{x} {y}l8 -8", 3, RED) for x, y in [(-40, -100), (-30, -110)]) + hand(-60, -50, 20, "#FFE3C8", -40)
@sc("delete")
def _(): return k_bigphone(-20, -20, 1.3, "".join(S(rd(-56 + (i % 2) * 36, -90 + (i // 2) * 36, 30, 30, 2), c, 2) for i, c in enumerate(["#9CC8F0", "#C9CED8", Y, "#C9CED8"]))) + trashcan_(90, 50, .8, "#5A6178") + arrow(10, -40, 80, 0, RED, 4) + hand(-80, 40, 24, "#FFE3C8", 30)
@sc("retire")
def _(): return z5_wall("#F4EBDD") + rocking_(0, GROUND, 1.2) + fig(0, GROUND, 1.1, "sit", "#8B7B6A", "smile", "#E8E8E8") + glasses_(0, k_head(0, 1.1, pose="sit"), 1.1) + bouquet_(-110, 0, 1) + S(rd(70, -110, 90, 50, 3), "#FFFFFF") + heart(115, -85, .6, RED) + cup(110, 40, .6)
@sc("take off")
def _(): return z5_wall("#F4EBDD") + S(rd(-174, 40, 348, 30, 0), "#C68B59") + door_(-120, GROUND, .9) + fig(0, GROUND, 1.1, "hold", pick(O, G), "smile") + sneaker_(40, 30, .7, BLUE) + "".join(sneaker_(x, 64, .6, c) for x, c in [(90, RED), (130, BLUE), (160, Y)])
@sc("hand in")
def _(): return desk2_(60, GROUND, 2.2) + fig(120, GROUND, 1.1, "stand", "#2E3650", "smile", flip=True) + fig(-80, GROUND, 1, "give", pick(O, G), "smile", kid=True) + paper_(-34, -30, 40, 50) + z5_lines(-30, -20, 30, 3, 10) + "".join(paper_(x, 6, 50, 14) for x in (30,)) + cal12_(150, -50, .4)
@sc("try on")
def _(): return z5_wall("#FFF1DC") + mirror_(80, 20, 1.4) + fig(-20, GROUND, 1.1, "hold", P, "smile", "#8B5A3C") + cowboy_hat(-20, k_head(-20, 1.1) - 16, .7, "#C9853A") + "".join(hanger_(x, -100, .6) for x in (-140, -100)) + "".join(hat(x, -40 + i * 40, .5, c) for i, (x, c) in enumerate([(-130, RED), (-130, BLUE)]))
@sc("turn up")
def _(): return table2_(0, GROUND, 240, 40) + S(rd(-80, -30, 140, 60, 8), O) + S(cd(-40, 0, 22), "#3A4256") + S(cd(30, -6, 10), "#FFFFFF") + hand(40, -20, 20, "#FFE3C8", -20) + arrow(54, -10, 54, -40, G, 3) + "".join(note(x, y, s, c) for x, y, s, c in [(-80, -80, 22, BLUE), (-30, -100, 28, RED), (40, -110, 34, P), (110, -80, 40, G)])
@sc("turn into")
def _(): return z5_leaf(-100, 40, 3, -20) + caterpillar_(-100, 20, 1) + arrow(-40, 0, 20, 0, O, 6) + butterfly_(90, -20, 1.8, P) + "".join(sparkle(x, y, 7) for x, y in [(60, -80), (140, 20)])
@sc("run into")
def _(): return k_shopwin(0, -30, 220, 100) + "".join(S(cd(x, -20, 10), c) for x, c in [(-60, RED), (-30, Y), (20, G), (60, O)]) + fig(-60, GROUND, 1, "hold", pick(O, G), "open") + shopbag_(-30, 30, .6) + fig(60, GROUND, 1.1, "wave", "#7B5EA7", "smile", "#C9CED8", flip=True) + glasses_(60, k_head(60, 1.1), 1.1) + bubble(-60, -100, "!", 20)
@sc("catch up")
def _(): return S(rd(-174, 20, 348, 50, 0), "#9BD08A") + fig(80, GROUND, 1, "walk", BLUE, "smile") + fig(-80, GROUND, 1, "run", pick(O, RED), "open") + lines_fast(-150, -40) + bubble(-80, -100, "!", 22) + tree(150, 0, 1)
@sc("take out")
def _(): return S(rd(-174, 20, 348, 50, 0), "#C9CED8") + door_(-130, GROUND, .9) + fig(-40, GROUND, 1.1, "hold", pick(G, O), "smile") + k_trashbag(10, 40, .8) + trashcan_(110, GROUND, 1, G) + arrow(30, -10, 90, -20, "#9AA1B0", 3)
@sc("usual")
def _(): return z5_wall("#F4EBDD") + S(rd(-174, 0, 348, 70, 0), "#8B5A3C") + cup(-40, -10, 1.2, "#FFFFFF") + fig(90, GROUND, 1, "stand", pick(O, G), "smile", flip=True) + fig(-120, GROUND, 1, "give", "#2E3650", "smile") + cal12_(150, -60, .4) + "".join(S(cd(140 + i * 8, -96, 2), RED, 0) for i in range(3))
@sc("alive")
def _(): return S(rd(-174, 20, 348, 50, 0), "#F2D59A") + bucket_(0, GROUND, 1.6) + fish(0, -40, 1.4, O) + "".join(drop(x, y, 6, "#5EB4E8") for x, y in [(-40, -80), (30, -90), (50, -60)]) + fig(-130, GROUND, 1, "point", pick(G, BLUE), "open") + bubbles_([(20, -60, 5), (30, -76, 4)])
@sc("equal")
def _(): return table2_(0, GROUND, 260, 40) + S(cd(0, 0, 70), "#F4A6BD") + S(cd(0, 0, 60), "#FFF1DC", 2) + "".join(ln(f"M0 0L{60 * math.cos(a):.1f} {60 * math.sin(a):.1f}", 3) for a in [i * math.pi / 3 for i in range(6)]) + "".join(S(cd(40 * math.cos(a + .5), 40 * math.sin(a + .5), 5), RED) for a in [i * math.pi / 3 for i in range(6)]) + knife(110, -40, 1, 40)
@sc("grand")
def _(): return z5_wall("#F4EBDD") + chandelier_(0, -116, .9) + k_stairs_grand(0, GROUND, 1) + "".join(ln(f"M{x} 70V-80", 14, "#FFFFFF") for x in (-150, 150)) + fig(-120, GROUND, .8, "point", pick(G, BLUE), "open")
@sc("minor")
def _(): return fig(-40, GROUND, 1.2, "hold", pick(O, G), "smile") + hand(50, -20, 40, "#FFE3C8", 0) + S(rd(36, -30, 30, 12, 3), "#F5D7A6") + ln("M44 -30v12M58 -30v12", 1, "#C9A06A") + fig(130, GROUND, .9, "stand", BLUE, "smile", flip=True) + k_check(140, -90, 10, G, 4)
@sc("proper")
def _(): return S("M-174 70L-60 -40L20 20L100 -60L174 0V70Z", "#7FB069") + boots_(-40, GROUND, 1.4, "#8B5A3C") + k_check(-40, -40, 14, G, 5) + sandal_(80, 60, 1, O) + k_cross(80, 10, 12, RED, 5) + signpost_(140, GROUND, .8)
@sc("steady")
def _(): return z5_wall("#EAF0FF") + ladder_(0, GROUND, 170, 1) + fig(-6, -20, .7, "up", O, "smile") + fig(-80, GROUND, 1.1, "hold", BLUE, "smile") + hand(-20, 0, 20, "#FFE3C8", 0) + bulb_(10, -120, .7, True)
@sc("unknown")
def _(): return z5_water(10, "#3D9BD8") + S("M-40 20Q0 -60 80 -20Q120 0 130 20Z", "#9BD08A") + "".join(palm(x, 0, .6) for x in (20, 70)) + bubble(50, -100, "?", 24) + boat(-110, 30, .9) + fig(-110, 0, .6, "point", RED, "open") + binoculars_(-150, -60, .6)
@sc("attractive")
def _(): return S(rd(-174, 0, 348, 70, 0), "#9BD08A") + fountain_(0, GROUND, 1) + "".join(z5_flower(x, 50, .8, c) for x, c in [(-150, RED), (-120, Y), (-90, P), (90, O), (120, RED), (150, P)]) + "".join(bush_(x, 30, .8) for x in (-120, 120)) + butterfly_(-80, -60, .8, Y) + sparkle(100, -90, 8)
@sc("confident")
def _(): return podium_(0, GROUND, 1.4) + fig(0, -10, 1.1, "up", RED, "smile", "#8B5A3C") + "".join(fig(x, GROUND, .7, "stand", c, "smile") for x, c in [(-140, BLUE), (-100, G), (110, O), (150, P)]) + "".join(sparkle(x, y, 8) for x, y in [(-60, -100), (60, -110)])
@sc("exotic")
def _(): return S(rd(-174, -131, 348, 261, 0), "#DFF3E4") + "".join(z5_leaf(x, y, 3, r) for x, y, r in [(-150, -110, 40), (150, -100, -40), (-160, 40, -20)]) + branch_(-120, 120, -30) + parrot_(-60, -40, 1.2) + toucan_(50, -40, 1.1) + peacock_(120, 60, .8) + flamingo_(-110, 60, .7)
@sc("greedy")
def _(): return dog_(-70, 60, 1.5, "#D9A066") + "".join(bone_(x, y, .8, r) for x, y, r in [(10, 60, 10), (40, 58, -20), (24, 46, 30), (50, 44, 0)]) + puppy(130, 60, 1.1) + bubble(130, -40, "?", 20)
@sc("injured")
def _(): return S(rd(-174, 20, 348, 50, 0), "#9BD08A") + bird(0, 34, 1.8, BLUE) + S(rd(-12, 14, 30, 10, 3), "#FFFFFF") + "".join(bird(x, y, .8, BLUE, fly=True) for x, y in [(80, -100), (130, -80)]) + fig(-120, GROUND, 1, "stand", pick(O, G), "sad", kid=True)
@sc("native")
def _(): return S(rd(-174, -131, 348, 261, 0), "#FBE7C6") + S(rd(-174, 30, 348, 40, 0), "#D9A066") + S("M60 -110L90 -120L140 -110L160 -80L150 -40L120 -30L90 -50L60 -60L50 -90Z", "#E0A458") + S(cd(120, -40, 6), RED) + kangaroo_(-40, GROUND, 1.4) + sun_(-140, -100, 18) + "".join(S(f"M{x} 70q6 -20 12 0", "#8B7B4A") for x in (40, 70, 150))
@sc("physical")
def _(): return pool_(0, 20, 348) + fig(-20, 10, 1, "run", RED, "open") + "".join(drop(x, y, 6, "#5EB4E8") for x, y in [(-70, -30), (30, -40), (50, -10)]) + ln("M-174 0H174", 3, Y).replace("/>", ' stroke-dasharray="12 8"/>') + sun_(130, -100, 18)
@sc("ridiculous")
def _(): return fig(-30, GROUND, 1.2, "stand", G, "smile") + S("M-60 -50L-30 -131L0 -50Z", "#F48C9B") + "".join(S(cd(x, y, 6), Y, 0) for x, y in [(-36, -100), (-24, -76), (-42, -66)]) + ln("M-30 -131q20 -10 30 6", 3, O) + fig(110, GROUND, 1, "point", pick(O, BLUE), "open", flip=True) + "".join(ln(f"M{x} {y}l10 -6", 3, O) for x, y in [(140, -60), (146, -44)])
@sc("stingy")
def _(): return fig(-60, GROUND, 1.1, "hold", pick(O, G), "flat", kid=True) + "".join(lollipop_(x, 0, .6, r) for x, r in [(-44, -20), (-30, 0), (-16, 20)]) + S(rd(-50, 10, 40, 24, 4), P) + fig(80, GROUND, 1, "give", BLUE, "sad", kid=True, flip=True) + bubble(80, -80, "?", 20)
@sc("timid")
def _(): return S(rd(-174, 20, 348, 50, 0), "#9BD08A") + rock2_(20, 70, 140, 90) + rabbit(70, 30, .9) + "".join(ln(f"M{x} -20l4 -10", 2, "#9AA1B0") for x in (60, 80)) + fig(-130, GROUND, 1, "wave", pick(O, G), "smile", kid=True) + sweat(90, 0)
@sc("valuable")
def _(): return S(rd(-60, 0, 120, 50, 8), "#22305A") + S(rd(-50, 0, 100, 20, 6), "#3A4E8C") + k_ring(0, -10, 1.6) + "".join(sparkle(x, y, 9) for x, y in [(-50, -60), (50, -70), (60, -10)]) + magnifier_(-120, -50, .9) + fig(130, GROUND, .9, "stand", pick(G, BLUE), "open", flip=True)
@sc("basically")
def _(): return board2_(-10, -110, 200, 100) + S(cd(-60, -60, 16), Y) + arrow(-40, -60, 0, -60, "#FFFFFF", 3) + S(cd(30, -60, 16), Y) + k_check(80, -60, 10, "#7FD98A", 4) + fig(140, GROUND, 1, "point", "#2E3650", "smile", flip=True) + fig(-120, GROUND, .8, "stand", pick(O, G), "smile", kid=True)
@sc("greatly")
def _(): return S(rd(-174, 40, 348, 30, 0), "#9BD08A") + "".join(z5_house(x, 40, .5, "#FFF1DC", RED) for x in (-150, -110)) + arrow(-80, 0, -30, 0, O, 6) + "".join(building(x, 40, w, h, c) for x, w, h, c in [(0, 40, 120, "#9CC8F0"), (50, 40, 160, "#5A6178"), (100, 40, 100, "#7FA7D9"), (150, 40, 140, "#C9CED8")]) + sparkle(-10, -110, 8)
@sc("possibly")
def _(): return cal12_(-80, 40, .7) + S(rd(-70, -30, 30, 26, 2), Y) + cloud(60, -60, 1.3, "#C9CED8") + "".join(snowflake(x, y, 8) for x, y in [(30, -10), (80, 0)]) + bubble(110, -110, "?", 24) + fig(150, GROUND, .8, "stand", pick(O, G), "flat", flip=True)
@sc("widely")
def _(): return k_globe(0, -20, 80) + "".join(bubble2_(x, y, 46, 30) for x, y in [(-130, -110), (90, -120), (-150, 0), (120, -10)]) + "".join(fig(x, GROUND, .7, "wave", c, "smile") for x, c in [(-140, RED), (-90, BLUE), (90, G), (140, O)])
@sc("blouse")
def _(): return z5_wall("#FFF1DC") + fig(-10, GROUND, 1.4, "stand", "#FFFFFF", "smile", "#8B5A3C") + S(rd(-30, -20, 40, 6, 2), "#FFFFFF", 0) + "".join(S(cd(-10, y, 2.5), "#C9CED8", 0) for y in (-36, -20, -4)) + S("M-26 -56l16 10l16 -10", "none", 2) + hanger_(110, -100, .8) + mirror_(130, 20, 1)
@sc("tablet")
def _(): return table2_(0, GROUND, 240, 40) + k_tablet(0, -10, 1.3, S(cd(-14, -14, 14), Y, 2) + S(f"M10 10l16 -24l16 24Z", G, 2) + ln("M-40 14q20 -10 40 0", 3, BLUE)) + fig(-130, GROUND, 1, "point", pick(O, P), "smile", kid=True) + pencil_(90, -40, .7, -30, "#3A4256")
@sc("schedule")
def _(): return S(rd(-140, -116, 280, 170, 4), "#FFFFFF") + "".join(S(rd(-130 + i * 39, -106, 36, 20, 2), "#3A4256") for i in range(7)) + "".join(S(rd(-130 + i * 39, -80 + j * 30, 36, 26, 2), c) for i in range(7) for j, c in [(0, [RED, Y, BLUE, G, P, O, "#9CC8F0"][i]), (1, [G, P, O, RED, BLUE, Y, P][i]), (2, [Y, BLUE, RED, O, G, P, RED][i]), (3, [BLUE, G, P, Y, RED, O, G][i])]) + fig(150, GROUND, .8, "stand", pick(O, G), "tired", flip=True) + sweat(160, -10)
@sc("rash")
def _(): return z5_wall("#FFF1DC") + S(rd(-140, -20, 280, 60, 30), "#FFE3C8") + hand(150, 10, 34, "#FFE3C8", -90) + "".join(dot(x, y, 4, "#E5484D") for x, y in [(-30, 0), (-10, 10), (0, -6), (20, 4), (10, 20), (-20, 22), (34, 14)]) + magnifier_(10, -70, .9) + bubble(-100, -90, "!", 20)
@sc("neighborhood")
def _(): return S(rd(-174, 20, 348, 50, 0), "#C9CED8") + "".join(z5_house(x, 20, .7, w, r) for x, w, r in [(-140, "#FFF1DC", RED), (-80, "#EAF4FF", BLUE), (100, "#FFF1DC", G), (160, "#EAF4FF", RED)]) + S(rd(-40, 0, 100, 30, 0), "#9BD08A") + tree(-10, 0, .7) + bench(30, 20, .6) + fig(10, GROUND, .7, "walk", pick(O, P), "smile", kid=True)
@sc("beef")
def _(): return table2_(0, GROUND, 260, 40) + pot_(0, 20, 1.4, "#8B3A2E") + "".join(S(rd(x, -26, 18, 14, 3), "#8B3A2E") for x in (-30, 0)) + carrot(30, -30, .5) + "".join(ln(f"M{x} -50q-6 -14 0 -26", 3, "#C9CED8") for x in (-20, 10, 40)) + cow(120, 40, .6)
@sc("lobby")
def _(): return z5_wall("#F4EBDD") + chandelier_(0, -110, .8) + S(rd(-174, 50, 348, 20, 0), "#C9A06A") + fig(115, GROUND, .9, "stand", "#2E3650", "smile") + S(rd(60, 20, 110, 50, 3), "#8B5A3C") + armchair_(-130, GROUND, .8) + fig(-60, GROUND, 1, "wave", pick(O, G), "smile") + fig(10, GROUND, 1, "wave", BLUE, "smile", flip=True) + suitcase_(-20, 66, .4, RED)
@sc("motor")
def _(): return z5_water(30, "#5EB4E8") + speedboat_(-20, 30, 1.2) + S(rd(52, -14, 26, 34, 4), "#3A4256") + ln("M65 20V46", 4, "#3A4256") + "".join(ln(f"M{90 + i * 12} {-10 - i * 4}q6 -6 0 -12", 2, "#9AA1B0") for i in range(3)) + seagull_(-120, -100, .8)
@sc("sheet")
def _(): return z5_wall("#EAF0FF") + k_bed(0, GROUND, 1.2, "#9CC8F0") + S("M110 -6Q20 -50 -80 -24L-84 -10Q20 -30 110 6Z", "#FFFFFF") + fig(140, GROUND, 1, "hold", pick(O, G), "smile", flip=True) + "".join(sparkle(x, y, 6) for x, y in [(-40, -100), (40, -110)])
@sc("award")
def _(): return easel_(-80, GROUND, 1.2) + S(rd(-110, -90, 60, 50, 2), "#FFFFFF") + sun_(-80, -66, 8) + fig(40, GROUND, 1.1, "up", pick(G, BLUE), "smile") + trophy_(70, -50, .6) + "".join(fig(x, GROUND, .6, "wave", c, "smile") for x, c in [(130, RED), (160, O)]) + confetti_([(0, -120), (100, -110), (140, -60)])
@sc("choice")
def _(): return table2_(0, GROUND, 280, 40) + cake(-90, 20, .7) + pudding_(0, 20, .9) + popsicle_(90, 0, .9, P, 0) + "".join(S(cd(x, -60, 14), "#FFFFFF") for x in (-90, 0, 90)) + txt(-90, -54, "1", 18) + txt(0, -54, "2", 18) + txt(90, -54, "3", 18) + fig(150, GROUND, .7, "point", pick(O, G), "open", kid=True, flip=True)
@sc("detail")
def _(): return frame_(-30, -40, 200, 140, S(rd(-120, -100, 180, 120, 0), "#9CC8F0") + z5_house(-60, 10, .7, "#FFF1DC", RED) + tree(10, 10, .6)) + magnifier_(30, 0, 1.4, S(cd(30, -10, 22), "#FFF1DC") + bird(30, -10, .6, BLUE)) + fig(140, GROUND, 1, "point", pick(O, G), "open", flip=True)

# ---- 29回目 ----
def k_mountain(x, y, w, h, col="#7FB069", snow=True):
    o = S(f"M{f(x-w/2)} {f(y)}L{f(x)} {f(y-h)}L{f(x+w/2)} {f(y)}Z", col)
    if snow:
        o += S(f"M{f(x-w*.12)} {f(y-h*.76)}L{f(x)} {f(y-h)}L{f(x+w*.12)} {f(y-h*.76)}L{f(x+w*.05)} {f(y-h*.7)}L{f(x)} {f(y-h*.78)}L{f(x-w*.05)} {f(y-h*.7)}Z", "#FFFFFF", 2)
    return o


def k_crane(x, y, s=1):
    o = S(rd(x - 8 * s, y - 180 * s, 16 * s, 180 * s, 0), Y)
    o += "".join(ln(f"M{f(x-8*s)} {f(y-i*20*s)}l{f(16*s)} {f(-20*s)}", 2, "#C9A23A") for i in range(9))
    o += S(rd(x - 60 * s, y - 192 * s, 200 * s, 12 * s, 0), Y) + S(rd(x - 70 * s, y - 196 * s, 26 * s, 22 * s, 2), "#5A6178")
    o += ln(f"M{f(x+110*s)} {f(y-180*s)}V{f(y-100*s)}", 2, B) + S(rd(x + 80 * s, y - 100 * s, 70 * s, 10 * s, 1), "#C9CED8")
    return o


def k_landline(x, y, s=1, ring=False):
    o = S(f"M{f(x-30*s)} {f(y)}L{f(x-24*s)} {f(y-30*s)}H{f(x+24*s)}L{f(x+30*s)} {f(y)}Z", RED)
    o += S(rd(x - 34 * s, y - 44 * s, 68 * s, 14 * s, 7), RED) + S(cd(x, y - 14 * s, 9 * s), "#FFFFFF", 2)
    if ring:
        o += ln(f"M{f(x-44*s)} {f(y-50*s)}l-8 -8M{f(x+44*s)} {f(y-50*s)}l8 -8M{f(x)} {f(y-56*s)}v-10", 3, O)
    return o


def k_heater(x, y, s=1):
    o = S(rd(x - 40 * s, y - 70 * s, 80 * s, 66 * s, 8), "#FFFFFF")
    o += "".join(ln(f"M{f(x-26*s+i*13*s)} {f(y-60*s)}v{f(44*s)}", 5, O) for i in range(5))
    return o + ln(f"M{f(x-30*s)} {f(y-4*s)}v4M{f(x+30*s)} {f(y-4*s)}v4", 5, "#9AA1B0")


def k_puzzle(x, y, s=1, miss=True):
    o = ""
    cols = [RED, Y, BLUE, G, P, O]
    for i in range(3):
        for j in range(2):
            if miss and i == 2 and j == 0:
                o += S(rd(x + i * 34 * s, y + j * 34 * s, 34 * s, 34 * s, 0), "#FFFFFF", 2).replace('/>', ' stroke-dasharray="4 4"/>')
            else:
                o += S(rd(x + i * 34 * s, y + j * 34 * s, 34 * s, 34 * s, 0), cols[i * 2 + j], 2)
    return o


def k_film(x, y, s=1):
    return S(rd(x - 30 * s, y - 40 * s, 60 * s, 80 * s, 2), "#3A4256") + S(rd(x - 22 * s, y - 32 * s, 44 * s, 40 * s, 1), "#9CC8F0", 2) + S(cd(x - 6 * s, y - 16 * s, 8 * s), Y, 0) + z5_lines(x - 20 * s, y + 18 * s, 40 * s, 2, 8, "#FFFFFF")


def k_dpad_game(x, y, s=1):
    return S(rd(x - 40 * s, y - 22 * s, 80 * s, 44 * s, 18), "#3A4256") + ln(f"M{f(x-26*s)} {f(y)}h{f(16*s)}M{f(x-18*s)} {f(y-8*s)}v{f(16*s)}", 4, "#FFFFFF") + S(cd(x + 18 * s, y - 4 * s, 4 * s), RED, 0) + S(cd(x + 26 * s, y + 4 * s, 4 * s), Y, 0)


def k_ticket_sign(x, y, s=1):
    return S(rd(x - 50 * s, y - 30 * s, 100 * s, 40 * s, 4), RED) + S(rd(x - 40 * s, y - 22 * s, 80 * s, 24 * s, 3), "#FFFFFF", 0) + k_cross(x, y - 10 * s, 8 * s, RED, 4)


def k_donkey(x, y, s=1):
    return beast_(x, y, s, "#9AA1B0", 26, 34, 18, 13, "long", True)


@sc("exam")
def _(): return z5_wall("#EAF0FF") + cal12_(110, -20, .7) + S(rd(70, -90, 22, 20, 3), RED) + "".join(desk2_(x, GROUND, 1.2) + fig(x, GROUND, .8, "sit", c, "flat", kid=True) for x, c in [(-120, RED), (-30, BLUE)]) + wall_clock(40, -100, .5) + pencil_(-100, -20, .5, -60)
@sc("journey")
def _(): return S(rd(-174, -131, 348, 261, 0), "#FFE7B0") + S("M-174 40Q-80 10 0 40T174 30V70H-174Z", "#E8C07A") + sun_(130, -100, 22) + camel_(-40, 50, 1.2) + fig(-40, 10, .7, "sit", "#FFFFFF", "smile") + "".join(dot(x, 56, 3, "#C9A06A") for x in (40, 70, 100, 130)) + pyramid_(130, 40, .6)
@sc("nature")
def _(): return S(rd(-174, 20, 348, 50, 0), "#9BD08A") + k_mountain(-80, 20, 200, 130, "#7FB069") + k_mountain(60, 20, 180, 100, "#5E9B52", False) + "".join(tree(x, 30, .7) for x in (-150, 140)) + fig(20, GROUND, .9, "walk", pick(O, RED), "smile") + butterfly_(-30, -10, .5, Y) + bird(100, -110, .7, BLUE, fly=True)
@sc("skill")
def _(): return fig(0, GROUND, 1.3, "up", "#9B7BC7", "open") + "".join(ball(x, y, 12, c) for x, y, c in [(-40, -110, RED), (0, -125, Y), (40, -110, BLUE)]) + "".join(ln(f"M{x} {y}q6 -10 0 -20", 2, "#9AA1B0") for x, y in [(-60, -80), (60, -80)]) + "".join(fig(x, GROUND, .6, "up", c, "smile", kid=True) for x, c in [(-140, O), (140, G)])
@sc("view")
def _(): return S(rd(-174, -131, 348, 261, 0), "#DDEFFF") + k_mountain(-130, 70, 120, 120, "#7FB069", False) + "".join(k_mountain(x, 70, w, h, "#9CC8B0", False) for x, w, h in [(40, 160, 90), (140, 140, 70)]) + pond(60, 60, 90, 10) + fig(-130, -50, .7, "point", RED, "open") + sun_(110, -100, 18) + cloud(10, -90, .8, "#FFFFFF")
@sc("bill")
def _(): return table2_(0, GROUND, 240, 40) + plate(-60, 24, .6) + cup(60, 20, .5) + fig(-140, GROUND, 1, "up", pick(O, G), "smile") + fig(120, GROUND, 1.1, "give", "#2E3650", "smile", flip=True) + paper_(56, -40, 36, 50) + z5_lines(60, -32, 28, 4, 9) + txt(74, 2, "$", 14)
@sc("challenge")
def _(): return S(rd(-60, -131, 200, 201, 0), "#C9A06A") + "".join(S(cd(x, y, 7), c) for x, y, c in [(-20, 40, RED), (20, 10, Y), (-10, -20, BLUE), (40, -50, G), (0, -80, P), (50, -110, O), (90, 20, RED), (100, -60, Y)]) + fig(30, -10, .9, "up", "#3D6AE0", "open") + ln("M40 -131V-60", 2, "#5A6178") + sweat(56, -60) + fig(-130, GROUND, .9, "point", pick(G, O), "open")
@sc("competition")
def _(): return S(rd(-174, -131, 348, 201, 0), "#3A2F5A") + podium_(-20, GROUND, 1.2) + fig(-20, -6, 1, "up", P, "open", "#8B5A3C") + trophy_(-20, k_head(-20, 1) - 70, .6) + "".join(fig(x, GROUND, .7, "stand", c, "smile") for x, c in [(-140, BLUE), (100, G), (150, O)]) + "".join(note(x, y, 18, c) for x, y, c in [(-100, -100, Y), (70, -110, Y)])
@sc("department")
def _(): return z5_wall("#FFF1DC") + S(rd(-160, -110, 140, 30, 3), "#3A4256") + "".join(S(rd(-150 + i * 30, -104, 20, 18, 2), c, 0) for i, c in enumerate([RED, Y, BLUE, G])) + shelf(-90, 50, 1.2) + teddy_(-120, -2, .5) + ball(-70, -4, 12, RED) + robot_(60, 40, .8) + blocks_tower(120, 60, 3) + fig(-10, GROUND, .8, "point", pick(O, G), "open", kid=True)
@sc("drama")
def _(): return z5_wall("#F4EBDD") + tvset_(-20, 40, 1.4, fig(-40, 4, .4, "stand", P, "sad") + fig(0, 4, .4, "stand", BLUE, "sad", flip=True) + "".join(drop(x, -10, 3, "#5EB4E8") for x in (-30, 10))) + sofa(80, GROUND, .8) + fig(80, GROUND, .8, "sit", pick(O, G), "sad") + tear_face(80, -20)
@sc("favor")
def _(): return fig(-60, GROUND, 1.2, "give", pick(O, G), "smile") + fig(70, GROUND, 1.2, "stand", BLUE, "smile", flip=True) + heavy_box(-110, 60, .7) + bubble(-60, -110, "?", 22) + hand(-20, -60, 18, "#FFE3C8", 0)
@sc("ground")
def _(): return S(rd(-174, 10, 348, 60, 0), "#8B6A4F") + "".join(S(ed(x, y, w, 5), "#7FB8E0") for x, y, w in [(-100, 30, 40), (20, 50, 50), (110, 24, 30)]) + cloud(-60, -100, 1, "#C9CED8") + "".join(ln(f"M{x} -70l-6 14", 2, "#5EB4E8") for x in (-90, -60, -30)) + sun_(120, -100, 16) + fig(130, 10, .8, "stand", Y, "smile") + boots_(130, 14, .6, Y)
@sc("instruction")
def _(): return table2_(0, GROUND, 260, 40) + paper_(-110, -60, 90, 80) + "".join(S(cd(-96, y, 6), O) + ln(f"M-84 {y}h56", 3, "#9AA1B0") for y in (-44, -24, -4)) + box2_(40, 20, 80, 40, "#C68B59") + screwdriver_(100, 0, .7) + fig(150, GROUND, .8, "point", pick(G, BLUE), "smile", flip=True)
@sc("loss")
def _(): return S(rd(-174, 20, 348, 50, 0), "#7FB069") + "".join(fig(x, GROUND, .9, "stand", BLUE, "sad") for x in (-140, -90, -40)) + tear_face(-90, -20) + S(rd(30, -110, 140, 60, 3), "#2E3650") + txt(100, -66, "0 - 3", 30, "#FFFFFF") + ball(80, 54, 12, "#FFFFFF")
@sc("novel")
def _(): return armchair_(-10, GROUND, 1.2) + fig(-10, GROUND, 1, "sit", pick(G, BLUE), "smile") + book2_(-6, 0, 1.6, "#8B3A2E", 14) + lamp_(110, 0, .9) + "".join(book2_(140, y, 1, c, 6) for y, c in [(60, RED), (50, Y)])
@sc("pattern")
def _(): return z5_wall("#FFF1DC") + hanger_(0, -110, 1) + S("M-60 -90L-20 -100H20L60 -90L90 -40L60 -30V70H-60V-30L-90 -40Z", "#FFFFFF") + "".join(S(rd(-60, y, 120, 8, 0), BLUE, 0) for y in range(-82, 70, 20)) + ln("M-60 -90L-20 -100H20L60 -90L90 -40L60 -30V70H-60V-30L-90 -40Z", 3) + ln("M-20 -100L0 -80L20 -100", 3)
@sc("portrait")
def _(): return z5_wall("#8B2E3C") + S(rd(-80, -120, 160, 180, 4), "#E8B93C") + S(rd(-66, -106, 132, 152, 2), "#3A2F5A") + fig(0, 50, 1.2, "stand", RED, "flat") + crown_(0, k_head(0, 1.2) - 24, .7) + candle(-130, 40, .8) + candle(130, 40, .8)
@sc("purpose")
def _(): return z5_wall("#EAF0FF") + S(rd(-20, -10, 200, 80, 0), "#C68B59") + fig(90, GROUND, 1.1, "stand", "#2E3650", "open", flip=True) + bubble(90, -100, "?", 22) + fig(-100, GROUND, 1, "hold", pick(O, G), "smile") + suitcase_(-60, 66, .6, RED) + k_passport(-120, 0, .4)
@sc("routine")
def _(): return z5_wall("#EAF4FF") + mirror_(0, -20, 1) + fig(0, GROUND, 1.1, "hold", pick(O, P), "smile") + toothbrush_(24, k_head(0, 1.1) + 6, .6, -60) + "".join(S(cd(x, -100, 18), c) + txt(x, -94, t, 14) for x, c, t in [(-140, Y, "1"), (-100, "#9CC8F0", "2"), (110, "#7FD98A", "3"), (150, P, "4")])
@sc("silence")
def _(): return z5_wall("#F4EBDD") + books_shelf(-120, 60, 1) + fig(20, GROUND, 1.1, "stand", "#7B5EA7", "flat", "#8B5A3C") + ln(f"M26 {k_head(20, 1.1) + 6}v-20", 4, "#FFE3C8") + table2_(110, GROUND, 120, 40) + fig(110, GROUND, .8, "sit", pick(O, G), "smile", kid=True) + book2_(110, 30, 1, BLUE)
@sc("stage")
def _(): return S(rd(-174, -131, 348, 261, 0), "#2E2A3C") + S("M-174 -131H-120Q-110 -20 -140 40H-174Z", "#B01F40") + S("M174 -131H120Q110 -20 140 40H174Z", "#B01F40") + S(rd(-130, 20, 260, 30, 2), "#8B5A3C") + fig(0, 20, 1.1, "hold", Y, "open") + ln("M20 -16l10 -20", 4, "#3A4256") + "".join(S(f"M{x} -131L{x - 30} 20H{x + 30}Z", "#FFF6D6").replace("<path", '<path opacity=".25"') for x in (0,)) + "".join(S(cd(x, 70, 14), "#1A1726") for x in (-120, -80, -40, 40, 80, 120))
@sc("symptom")
def _(): return k_bed(0, GROUND, 1.1, "#9CC8F0") + fig(-60, 10, .9, "sit", "#9CC8F0", "tired") + S(rd(-74, k_head(-60, .9, pose="sit") - 12, 28, 8, 3), "#FFFFFF") + thermo_(-10, -50, .6, .9) + sweat(-40, -40) + txt(40, -70, "39°", 24, RED) + bowl(110, 40, .5)
@sc("title")
def _(): return book2_(-40, GROUND, 3.6, "#22305A", 16) + S(rd(-100, -60, 120, 26, 3), Y) + "".join(sparkle(x, y, 6) for x, y in [(-80, -100), (10, -90)]) + fig(110, GROUND, 1, "point", pick(G, O), "open", flip=True) + bubble(110, -100, "?", 22)
@sc("union")
def _(): return building(-130, 30, 80, 110, "#C9CED8") + "".join(fig(x, GROUND, .9, "up", "#3D6AE0", "open") + ln(f"M{x} -10L{x + 6} -70", 3, "#8B5A3C") for x in (-60, 0, 60)) + S("M6 -100h70v30h-70Z", RED) + S("M-54 -100h-40v30h40Z", RED) + "".join(fig(x, GROUND, .8, "stand", "#3D6AE0", "smile") for x in (120, 160)) + "".join(z5_cap(x, k_head(x, .9) - 14, .6, Y) for x in (-60, 0, 60))
@sc("wedding")
def _(): return S(rd(-174, 20, 348, 50, 0), "#9BD08A") + cake(0, 40, 1.1) + fig(-80, GROUND, 1.1, "stand", "#2E3650", "smile") + bowtie_(-80, k_head(-80, 1.1) + 26, .5, "#FFFFFF") + fig(80, GROUND, 1.1, "stand", "#FFFFFF", "smile", "#8B5A3C", flip=True) + veil_(80, k_head(80, 1.1), 1.1) + "".join(heart(x, y, .5, P) for x, y in [(-40, -100), (40, -110), (0, -90)]) + envelope2_(-150, -100, .8)
@sc("explorer")
def _(): return S(rd(-174, -131, 348, 261, 0), "#DDEFFF") + S("M-174 20Q0 0 174 20V70H-174Z", "#FFFFFF") + k_flagpole(60, 20, RED, 120) + fig(-30, GROUND, 1.2, "up", O, "open") + beanie_(-30, k_head(-30, 1.2) - 10, .8, RED) + polarbear_(-130, 60, .6) + "".join(snowflake(x, y, 7) for x, y in [(-120, -90), (120, -100), (20, -110)])
@sc("technician")
def _(): return z5_wall("#EAF0FF") + S(rd(-40, -40, 120, 70, 4), "#3A4256") + "".join(S(cd(x, -20, 4), c, 0) for x, c in [(-20, G), (0, G), (20, Y)]) + ln("M-30 -40l-20 -40M70 -40l20 -40", 3, "#3A4256") + ln("M80 30Q120 60 174 50", 3, "#5A6178") + fig(-110, GROUND, 1.1, "hold", BLUE, "smile") + z5_cap(-110, k_head(-110, 1.1) - 14, .7, BLUE) + wrench_(-70, -10, .8, 30) + toolbox_(10, GROUND, .7)
@sc("bonfire")
def _(): return S(rd(-174, -131, 348, 261, 0), "#22305A") + "".join(S(cd(x, y, 2), "#FFFFFF", 0) for x, y in [(-150, -110), (-60, -120), (40, -100), (140, -120), (100, -80)]) + S(rd(-174, 30, 348, 40, 0), "#2F5D4A") + campfire_(0, 50, 1.8) + "".join(fig(x, GROUND, .8, "sit", c, "open") for x, c in [(-120, RED), (-70, BLUE), (80, G), (130, O)]) + "".join(note(x, y, 18, Y) for x, y in [(-100, -60), (110, -70)])
@sc("crane")
def _(): return S(rd(-174, 50, 348, 20, 0), "#C9A06A") + k_crane(-60, 60, .9) + building(110, 50, 80, 80, "#C9CED8") + "".join(ln(f"M{x} -30V50", 4, "#9AA1B0") for x in (80, 140)) + fig(-140, GROUND, .8, "point", O, "open") + z5_cap(-140, k_head(-140, .8) - 12, .6, Y)
@sc("freezer")
def _(): return z5_wall("#EAF4FF") + S(rd(-80, -120, 160, 190, 8), "#FFFFFF") + S(rd(-70, -110, 140, 90, 4), "#DDEFFF", 2) + "".join(snowflake(x, -96, 6) for x in (-50, 50)) + popsicle_(-20, -40, .8, P, 0) + S(rd(10, -70, 40, 40, 4), "#F4A6BD") + "".join(S(rd(x, -16, 50, 6, 2), "#C9CED8") for x in (-60, 10)) + fig(130, GROUND, .9, "point", pick(O, G), "open", kid=True, flip=True)
@sc("poster")
def _(): return z5_wall("#F4EBDD") + S(rd(-80, -120, 120, 170, 2), "#22305A") + S(cd(-20, -70, 26), Y) + fig(-20, 30, .7, "point", RED, "open") + S(rd(-70, -116, 100, 18, 0), RED, 0) + "".join(tack_(x, -118, .6, c) for x, c in [(-76, RED), (36, BLUE)]) + fig(110, GROUND, 1, "point", pick(G, BLUE), "open", flip=True)
@sc("tile")
def _(): return "".join(S(rd(-174 + i * 30, -131 + j * 30, 30, 30, 0), "#5EB4E8" if (i + j) % 2 else "#9CD3F5", 2) for i in range(12) for j in range(7)) + tub2_(-30, GROUND, 1.2) + bubbles_([(-40, -20, 8), (-20, -30, 6), (0, -24, 7)]) + showerhead_(100, -100, .8)
@sc("wrapper")
def _(): return trashcan_(70, GROUND, 1.2, G) + fig(-70, GROUND, 1.1, "hold", pick(O, P), "smile", kid=True) + S(f"M-30 -10l10 -10l20 0l10 10l-10 10l-20 0Z", "#F48C9B") + ln("M-30 -10l-12 -8M-30 -10l-12 8M10 -10l12 -8M10 -10l12 8", 3, "#F48C9B") + arrow(10, -30, 50, -40, "#9AA1B0", 3) + lollipop_(-120, -40, .6)
@sc("prescription")
def _(): return z5_wall("#E6F5EC") + desk2_(0, GROUND, 2.4) + fig(-100, GROUND, 1.1, "give", "#FFFFFF", "smile") + ln("M-100 0v20M-110 10h20", 3, RED) + paper_(-50, -50, 40, 52) + txt(-38, -30, "Rx", 14, BLUE) + z5_lines(-46, -20, 30, 3, 8) + fig(100, GROUND, 1, "stand", pick(O, G), "tired", flip=True) + pills_(10, 0, .6)
@sc("telephone")
def _(): return z5_wall("#F4EBDD") + desk2_(0, GROUND, 2.6) + k_landline(-20, -10, 1.4, True) + ln("M10 -40q40 0 60 30", 3, RED) + book2_(80, -12, 1, BLUE) + fig(-140, GROUND, .9, "walk", pick(O, G), "open")
@sc("feast")
def _(): return z5_wall("#8B2E3C") + fig(140, GROUND, 1.1, "up", RED, "open") + crown_(140, k_head(140, 1.1) - 24, .6) + S(rd(-160, 0, 260, 30, 3), "#8B5A3C") + ln("M-150 30V70M90 30V70", 6, "#8B5A3C") + S(ed(-80, -6, 44, 14), "#E0A458") + S(ed(-80, -14, 30, 12), "#C97A3A") + grapes_(0, -14, .7) + pineapple_(50, -20, .5) + cake(80, -6, .4) + goblet_(-130, -4, .5)
@sc("granddaughter")
def _(): return z5_wall("#FFF1DC") + sofa(0, GROUND, 1.2) + fig(-40, GROUND, 1.1, "sit", "#9B7BC7", "smile", "#E8E8E8") + glasses_(-40, k_head(-40, 1.1, pose="sit"), 1.1) + fig(40, GROUND, .7, "sit", P, "open", "#8B5A3C", kid=True) + book2_(10, 52, 1, RED)
@sc("embarrassment")
def _(): return fig(0, GROUND, 1.4, "stand", pick(G, BLUE), "flat") + "".join(ln(f"M{x} {k_head(0, 1.4) + 8}l6 -4", 3, RED) for x in (-20, -14, 12, 18)) + S(cd(-16, k_head(0, 1.4) + 10, 8), "#F48C9B", 0).replace("<path", '<path opacity=".6"') + S(cd(16, k_head(0, 1.4) + 10, 8), "#F48C9B", 0).replace("<path", '<path opacity=".6"') + sweat(30, -90) + "".join(fig(x, GROUND, .7, "point", c, "open") for x, c in [(-130, O), (130, P)])
@sc("upload")
def _(): return laptop_(-20, 50, 1.8) + S(rd(-80, -50, 120, 70, 3), "#FFFFFF", 2) + arrow(-20, 0, -20, -40, BLUE, 6) + S(rd(-70, 6, 100, 10, 4), "#E4E6F0") + S(rd(-70, 6, 84, 10, 4), G, 0) + cloud(90, -90, 1.1, "#FFFFFF") + arrow(30, -40, 70, -80, "#9CC8F0", 4)
@sc("north")
def _(): return S(rd(-174, -131, 348, 261, 0), "#DDEFFF") + compass_(-90, 10, 1.4) + arrow(-90, -40, -90, -110, RED, 6) + "".join(bird(x, y, .7, "#3A4256", fly=True) for x, y in [(40, -20), (80, -60), (120, -100), (60, -90)]) + z5_flower(150, 60, .8, P) + tree(30, 60, .6)
@sc("heater")
def _(): return z5_wall("#EAF0FF") + k_heater(0, GROUND, 1.4) + "".join(ln(f"M{x} -60q-8 -12 0 -24t0 -24", 3, O) for x in (-20, 0, 20)) + fig(-110, GROUND, 1, "hold", "#7FA7D9", "tired") + "".join(snowflake(x, y, 6) for x, y in [(-150, -90), (-90, -110)]) + hand(100, 0, 20, "#FFE3C8", -90)
@sc("attend")
def _(): return z5_wall("#EAF0FF") + board2_(-40, -110, 160, 80) + z5_bars(-20, -46, [20, 40, 30], 14, 10) + S(rd(-150, 20, 300, 20, 3), "#C68B59") + "".join(fig(x, GROUND, .8, "sit", c, "smile") for x, c in [(-130, RED), (-80, BLUE), (-30, G), (20, O), (70, P), (120, "#7FA7D9")]) + fig(120, GROUND, .9, "point", "#2E3650", "smile", flip=True)
@sc("confuse")
def _(): return S(rd(-140, -110, 200, 150, 3), "#EAF4E4") + ln("M-130 -90Q-60 -40 -100 0T-20 -60T40 0M-130 20Q-50 -100 50 -90M-60 30Q0 -20 40 30", 4, "#C9A06A") + "".join(S(cd(x, y, 6), RED) for x, y in [(-100, -60), (10, -20)]) + fig(120, GROUND, 1.1, "hold", pick(O, G), "flat", flip=True) + "".join(bubble(x, y, "?", 18) for x, y in [(110, -110), (150, -80)])
@sc("develop")
def _(): return S(rd(-174, 40, 348, 30, 0), "#9BD08A") + "".join(z5_house(x, 40, .45, "#FFF1DC", RED) for x in (-150, -120)) + tree(-90, 40, .4) + arrow(-70, 0, -30, 0, O, 6) + "".join(building(x, 40, w, h, c) for x, w, h, c in [(0, 36, 100, "#9CC8F0"), (40, 40, 150, "#5A6178"), (85, 40, 120, "#7FA7D9"), (130, 36, 160, "#C9CED8"), (165, 26, 90, "#9CC8F0")])
@sc("gain")
def _(): return z5_scale(0, GROUND, 1.2) + cat2_(0, 10, 1.8, "#F0A35E") + arrow(90, 20, 90, -50, RED, 5) + "".join(snowflake(x, y, 7) for x, y in [(-130, -100), (-100, -60), (120, -100)])
@sc("obey")
def _(): return S(rd(-174, 20, 348, 50, 0), "#9BD08A") + fig(-60, GROUND, 1.2, "point", pick(O, BLUE), "smile") + dog_(60, 60, 1.3, "#D9A066") + bubble(-60, -110, "!", 20) + k_check(110, -60, 12, G, 5)
@sc("provide")
def _(): return z5_wall("#FFF1DC") + S(rd(-174, 10, 348, 20, 3), "#C68B59") + "".join(plate(x, 4, .6) for x in (-120, -20)) + loaf(-120, -8, .6) + egg(-20, -6, .6) + cup(70, 0, .6) + fig(140, GROUND, 1, "give", "#2E3650", "smile", flip=True) + bowtie_(140, k_head(140, 1) + 26, .5, RED) + fig(-70, GROUND, .8, "hold", pick(G, P), "smile")
@sc("rely")
def _(): return S(rd(-174, 20, 348, 50, 0), "#9BD08A") + fig(-40, GROUND, 1.2, "stand", BLUE, "smile") + fig(50, GROUND, 1, "stand", pick(O, G), "tired", flip=True) + hand(10, -10, 22, "#FFE3C8", -40) + heart(0, -110, .6, RED)
@sc("select")
def _(): return k_bigphone(-20, -20, 1.3, "".join(S(cd(-48 + (i % 3) * 28, -76 + (i // 3) * 30, 11), c, 2) for i, c in enumerate([RED, Y, BLUE, G, P, O]))) + hand(10, -20, 22, "#FFE3C8", -20) + fig(120, GROUND, 1, "point", pick(O, G), "smile", flip=True)
@sc("surprise")
def _(): return z5_wall("#FFF1DC") + door_(-120, GROUND, .9) + fig(-60, GROUND, 1.1, "stand", P, "open", "#8B5A3C") + cake(40, 20, .9) + "".join(fig(x, GROUND, .7, "up", c, "smile", kid=True) for x, c in [(100, O), (150, G)]) + confetti_([(0, -100), (80, -110), (140, -80), (-20, -60)]) + bubble(-60, -110, "!", 22)
@sc("applaud")
def _(): return S(rd(-174, -131, 348, 120, 0), "#3A2F5A") + S(rd(-100, -40, 200, 20, 2), "#8B5A3C") + fig(0, -40, .7, "up", Y, "smile") + "".join(fig(x, GROUND, .8, "up", c, "open") + "".join(ln(f"M{x + d} {k_head(x, .8) - 30}l{d // 3} -8", 2, O) for d in (-16, 16)) for x, c in [(-140, RED), (-70, BLUE), (0, G), (70, O), (140, P)])
@sc("download")
def _(): return k_bigphone(-40, -20, 1.3, k_dpad_game(-40, -60, .7) + S(rd(-66, -24, 54, 8, 4), "#E4E6F0") + S(rd(-66, -24, 40, 8, 4), G, 0)) + arrow(70, -110, 70, -30, BLUE, 6) + cloud(70, -110, .8, "#FFFFFF") + fig(140, GROUND, .8, "point", pick(O, G), "smile", kid=True, flip=True)
@sc("scan")
def _(): return S(rd(-174, 10, 348, 60, 0), "#C9CED8") + register_(60, 10, .9) + carton(-40, 0, 1) + ln("M-60 -10L-20 -40", 3, RED) + S(rd(-30, -50, 20, 20, 3), "#3A4256") + fig(130, GROUND, 1, "hold", "#3D6AE0", "smile", flip=True) + fig(-140, GROUND, .9, "stand", pick(O, P), "smile")
@sc("get up")
def _(): return z5_wall("#FFF1DC") + window_(-110, -20, 80, 90, "#FFE7B0") + sun_(-110, -40, 16) + k_bed(40, GROUND, 1) + fig(40, 20, .9, "up", "#9CC8F0", "sleepy") + alarm_(140, 50, .6, True)
@sc("look up")
def _(): return table2_(0, GROUND, 260, 40) + book2_(-30, 30, 2.4, "#22305A", 10) + S(rd(-80, -20, 100, 40, 2), "#FFFFFF", 2) + z5_lines(-74, -12, 40, 3, 8) + z5_lines(-24, -12, 40, 3, 8) + magnifier_(10, -50, .9) + fig(130, GROUND, 1, "hold", pick(O, G), "flat", flip=True)
@sc("watch out")
def _(): return S(rd(-174, 20, 348, 50, 0), "#5A6178") + crosswalk_(40) + car_(110, 70, 1, RED) + fig(-20, GROUND, .8, "walk", pick(O, BLUE), "open", kid=True) + fig(-120, GROUND, 1.1, "point", G, "open") + bubble(-120, -100, "!", 24)
@sc("come across")
def _(): return box2_(0, GROUND, 140, 70, "#C68B59") + S(rd(-80, -20, 160, 14, 2), "#D9A066") + "".join(book2_(x, 0, .8, c) for x, c in [(-40, RED), (40, BLUE)]) + S(rd(-30, -80, 60, 50, 2), "#FFFFFF").replace("<path", '<path transform="rotate(-10 0 -50)"') + S(rd(-24, -74, 48, 32, 1), "#C9A06A", 0) + fig(120, GROUND, 1, "hold", pick(O, G), "open", flip=True) + sparkle(40, -100, 8)
@sc("warm up")
def _(): return S(rd(-174, 20, 348, 50, 0), "#7FB069") + "".join(fig(x, GROUND, .9, p, RED, "smile") for x, p in [(-120, "up"), (-40, "kick"), (40, "up"), (120, "wave")]) + ball(160, 54, 12, "#FFFFFF")
@sc("sell out")
def _(): return k_shopwin(-20, -10, 180, 100) + k_ticket_sign(-20, -60, 1.2) + "".join(fig(x, GROUND, .8, "stand", c, "sad") for x, c in [(60, BLUE), (110, G), (150, O)]) + wall_clock(-120, -100, .5) + ticket(-120, 30, .7)
@sc("cross out")
def _(): return paper_(-100, -110, 170, 150) + "".join(S(cd(-80, y, 8), "#FFFFFF", 2) + z5_lines(-64, y - 2, 80, 1, 0) for y in (-80, -50, -20, 10)) + ln("M-90 -50H40", 5, RED) + pencil_(70, -40, 1, -50, RED) + fig(130, GROUND, .9, "hold", pick(O, G), "smile", kid=True, flip=True)
@sc("use up")
def _(): return table2_(0, GROUND, 240, 40) + carton(-30, 30, 1.4) + glass_(40, 30, .9, "#FFFFFF") + "".join(drop(x, y, 4, "#FFFFFF") for x, y in [(-30, -50), (-24, -40)]) + fig(-140, GROUND, 1, "hold", pick(O, G), "sad", kid=True) + bubble(-140, -80, "!", 18)
@sc("public")
def _(): return S(rd(-174, 20, 348, 50, 0), "#9BD08A") + "".join(tree(x, 20, .7) for x in (-150, 150)) + bench2_(-50, GROUND, 1) + fountain_(60, GROUND, .8) + fig(-90, GROUND, .8, "walk", O, "smile") + fig(130, GROUND, .7, "run", BLUE, "smile", kid=True) + signpost_(-140, GROUND, .6)
@sc("aware")
def _(): return S(rd(-174, 20, 348, 50, 0), "#C9CED8") + fig(-40, GROUND, 1.1, "walk", pick(O, G), "smile") + k_bigphone(-20, -30, .4) + S(rd(30, 40, 80, 20, 10), "#3A2E28") + S(ed(70, 44, 36, 4), "#1A1726") + k_warn(130, -50, .7) + ln("M130 -24V70", 3, "#9AA1B0")
@sc("exact")
def _(): return clock2_(0, -40, 70, -90, -90) + "".join(ln(f"M{70 * math.cos(a):.1f} {-40 + 70 * math.sin(a):.1f}L{60 * math.cos(a):.1f} {-40 + 60 * math.sin(a):.1f}", 3) for a in [i * math.pi / 6 for i in range(12)]) + fig(-130, GROUND, 1, "point", pick(G, BLUE), "open") + bubble(130, -100, "?", 22)
@sc("helpful")
def _(): return S(rd(-174, 20, 348, 50, 0), "#C9CED8") + z5_house(130, 20, .8, "#FFF1DC", RED) + fig(-60, GROUND, 1.1, "hold", "#8B7B6A", "smile", "#E8E8E8") + fig(40, GROUND, 1.1, "hold", pick(G, O), "smile", flip=True) + box2_(-10, -10, 70, 40, "#C68B59") + shopbag_(-110, 60, .6)
@sc("missing")
def _(): return table2_(0, GROUND, 260, 40) + k_puzzle(-80, -50, 1.4) + bubble(30, -100, "?", 22) + fig(140, GROUND, .9, "stand", pick(O, G), "flat", kid=True, flip=True) + magnifier_(80, -10, .7)
@sc("pure")
def _(): return S(rd(-60, 0, 120, 50, 8), "#22305A") + ln("M-26 -20a26 26 0 1 0 52 0a26 26 0 1 0 -52 0", 10, "#F2C230") + "".join(sparkle(x, y, 9) for x, y in [(-50, -60), (50, -70), (60, -10)]) + "".join(S(rd(x, 40, 40, 20, 2), "#F2C230") for x in (-150, -110)) + fig(130, GROUND, .9, "stand", pick(G, BLUE), "open", flip=True)
@sc("stupid")
def _(): return fig(0, GROUND, 1.2, "stand", pick(O, G), "flat") + hand(-24, k_head(0, 1.2) + 4, 18, "#FFE3C8", 20) + S(rd(50, -40, 30, 50, 4), "#F4A6BD") + ln("M60 -10h10", 2) + S(ed(90, 62, 40, 6), "#FFFFFF") + "".join(S(f"M{x} 60l10 -8l6 8Z", "#FFFFFF") for x in (70, 96)) + "".join(drop(x, 50, 4, "#FFFFFF") for x in (80, 110)) + sweat(26, -50) + bubble(-70, -100, "!", 20)
@sc("upper")
def _(): return z5_wall("#F4EBDD") + "".join(S(rd(-100, y, 200, 10, 2), "#C68B59") for y in (-80, -10, 50)) + "".join(cup(x, -82, .5, c, steam=False) for x, c in [(-60, RED), (-20, BLUE), (20, Y), (60, G)]) + "".join(bowl(x, -12, .5) for x in (-40, 40)) + arrow(140, -20, 140, -80, O, 4) + fig(140, GROUND, .8, "point", pick(G, BLUE), "smile", kid=True, flip=True)
@sc("automatic")
def _(): return k_shopwin(0, -40, 260, 80) + S(rd(-80, -40, 160, 110, 0), "#9CC8F0", 3) + S(rd(-80, -40, 50, 110, 0), "#DDEFFF", 3) + S(rd(30, -40, 50, 110, 0), "#DDEFFF", 3) + arrow(-40, 10, -70, 10, "#FFFFFF", 4) + arrow(40, 10, 70, 10, "#FFFFFF", 4) + fig(0, GROUND, 1, "walk", pick(O, G), "smile") + S(rd(-16, -60, 32, 12, 3), "#3A4256")
@sc("convenient")
def _(): return fig(-60, GROUND, 1.2, "hold", P, "smile", "#8B5A3C") + S(rd(-10, -20, 70, 60, 6), "#7FB8A0") + "".join(S(rd(x, -8, 14, 24, 3), c) for x, c in [(-4, Y), (14, RED), (34, BLUE)]) + ln("M0 -20q24 -30 50 0", 4, "#5E9B80") + "".join(k_check(x, -100, 10, G, 4) for x in (80, 120))
@sc("experienced")
def _(): return S(rd(-174, -131, 348, 261, 0), "#DDEFFF") + plane(80, -70, 1.4) + fig(-80, GROUND, 1.3, "stand", "#2E3650", "smile", "#C9CED8") + z5_cap(-80, k_head(-80, 1.3) - 16, .9, "#2E3650") + "".join(S(rd(-100 + i * 10, -14, 6, 4, 1), Y, 0) for i in range(4)) + cloud(-130, -100, .7, "#FFFFFF")
@sc("handy")
def _(): return S(rd(-174, 20, 348, 50, 0), "#9BD08A") + tent_(-100, GROUND, .9) + S(rd(-10, -30, 80, 22, 8), RED) + ln("M30 -26v14M23 -19h14", 3, "#FFFFFF") + knife(70, -40, .7, -30) + ln("M-4 -40l-30 -20", 4, "#C9CED8") + fig(130, GROUND, 1, "hold", pick(G, O), "smile", flip=True)
@sc("intelligent")
def _(): return z5_water(10, "#3D9BD8") + dolphin_(-40, -20, 1.6, -20) + ball(40, -110, 16, RED) + "".join(S(cd(x, y, 10), c) for x, y, c in [(80, -40, Y), (110, -60, P)]) + k_bulb(-80, -100, .6, True)
@sc("natural")
def _(): return table2_(0, GROUND, 240, 40) + glass_(-20, 30, 1.4, "#F2A13A") + "".join(peach_(x, 24, .6) for x in (60,)) + apple2_(100, 24, .7) + tree(-130, 40, .8) + z5_leaf(-20, -70, 1.2, 20)
@sc("playful")
def _(): return S(rd(-174, 20, 348, 50, 0), "#9BD08A") + puppy(0, 60, 1.6) + ln("M-60 0a60 30 0 1 0 120 0", 3, "#9AA1B0").replace("/>", ' stroke-dasharray="6 6"/>') + arrow(50, 10, 30, 20, "#9AA1B0", 3) + ball(-120, 56, 12, RED) + "".join(sparkle(x, y, 6) for x, y in [(-60, -50), (60, -60)])
@sc("risky")
def _(): return S("M-40 70V-131H174V70Z", "#9AA1B0") + "".join(ln(f"M{x} {y}l20 10", 3, "#7A8090") for x, y in [(0, -100), (40, -40), (80, 10), (120, -80)]) + fig(40, -20, .9, "up", O, "open") + sweat(64, -60) + k_warn(-110, -40, .9) + ln("M-110 -14V70", 4, "#9AA1B0")
@sc("stubborn")
def _(): return S(rd(-174, 20, 348, 50, 0), "#E8C07A") + donkey_(40, GROUND, 1.2) + ln("M-60 -20L10 -10", 3, "#8B5A3C") + fig(-90, GROUND, 1.1, "hold", pick(O, G), "tired") + sweat(-70, -60) + "".join(ln(f"M{x} 60l-14 0", 3, "#C9A06A") for x in (-130, -150))
@sc("traditional")
def _(): return z5_wall("#FFF1DC") + fig(0, GROUND, 1.3, "stand", RED, "smile", "#2A2321") + S("M-24 -30H24L40 70H-40Z", "#C8264B") + S(rd(-26, -6, 52, 12, 2), Y) + "".join(S(cd(x, y, 4), Y, 0) for x, y in [(-20, 30), (16, 46), (0, 20)]) + ffan_(70, -30, .8, Y) + lantern2_(-120, -90, .7, RED) + lantern2_(130, -90, .7, RED)
@sc("vivid")
def _(): return easel_(0, GROUND, 1.6) + S(rd(-70, -110, 140, 100, 2), "#FFFFFF") + "".join(S(cd(x, y, r), c, 0) for x, y, r, c in [(-40, -70, 24, RED), (0, -80, 20, Y), (40, -60, 22, BLUE), (-10, -40, 18, G), (30, -30, 14, P)]) + palette_(-130, 30, .8) + brush_(130, 0, .8, 30, RED)
@sc("constantly")
def _(): return cradle_(0, GROUND, 1.2) + S(cd(0, -10, 20), "#FFE3C8") + tear_face(0, -10) + "".join(ln(f"M{x} {y}l{dx} {dy}", 3, "#5EB4E8") for x, y, dx, dy in [(-30, -30, -10, -6), (30, -30, 10, -6)]) + wall_clock(110, -100, .6) + arrow(140, -60, 150, -30, O, 3) + fig(-130, GROUND, 1, "stand", P, "tired") + "".join(ln(f"M{x} -60q10 -6 0 -14", 2, B) for x in (-40, 40))
@sc("highly")
def _(): return book2_(-50, GROUND, 3, "#3D6AE0", 14) + "".join(star(x, -90, 12, Y) for x in (-100, -70, -40, -10, 20)) + fig(110, GROUND, 1.1, "point", pick(O, G), "smile", flip=True) + k_check(110, -110, 0, G, 0) + "".join(fig(x, GROUND, .6, "up", c, "smile") for x, c in [(160, P)])
@sc("properly")
def _(): return z5_wall("#EAF4FF") + faucet_(0, -60, 1) + S(rd(-80, 0, 160, 30, 10), "#FFFFFF") + soap_hands(0, -20, 1.2) + bubbles_([(-40, -40, 6), (30, -50, 5), (50, -30, 4)]) + wall_clock(130, -100, .5) + txt(130, -50, "20", 18, BLUE)
@sc("suit")
def _(): return S(rd(-174, 20, 348, 50, 0), "#C9CED8") + building(120, 20, 80, 140, "#9CC8F0") + fig(-20, GROUND, 1.3, "walk", "#2E3650", "smile") + S(f"M-26 {k_head(-20, 1.3) + 24}l6 14l6 -14Z", "#FFFFFF", 0) + ln(f"M-20 {k_head(-20, 1.3) + 28}v18", 4, RED) + S(rd(10, 0, 40, 30, 3), "#5A4636") + ln("M22 0q8 -10 16 0", 3, "#5A4636")
@sc("album")
def _(): return sofa(0, GROUND, 1.2) + fig(-50, GROUND, 1.1, "sit", "#9B7BC7", "smile", "#E8E8E8") + fig(50, GROUND, .7, "sit", O, "open", kid=True) + S(rd(-40, -30, 80, 50, 3), "#8B5A3C") + "".join(S(rd(x, y, 30, 18, 1), c, 2) for x, y, c in [(-34, -24, "#9CC8F0"), (4, -24, "#F4A6BD"), (-34, -2, "#7FD98A"), (4, -2, Y)])
@sc("project")
def _(): return table2_(0, GROUND, 280, 40) + z5_volcano(-20, 20, 1.2) + z5_lava(-20, -50, .8) + S(rd(70, -80, 90, 80, 2), "#FFFFFF") + z5_lines(78, -70, 70, 5, 12) + "".join(fig(x, GROUND, .7, "point", c, "smile", kid=True) for x, c in [(-150, RED), (-110, BLUE)])
@sc("luggage")
def _(): return z5_wall("#EAF0FF") + suitcase_(-20, GROUND, 1.4, RED) + backpack_(50, 60, .8, BLUE) + S(rd(80, 30, 40, 30, 4), "#8B5A3C") + k_cross(110, -80, 16, RED, 6) + fig(-130, GROUND, 1, "point", "#2E3650", "open") + fig(150, GROUND, .8, "walk", pick(O, G), "smile")
@sc("downtown")
def _(): return S(rd(-174, -131, 348, 261, 0), "#22305A") + "".join(building(x, 40, w, h, c) for x, w, h, c in [(-140, 60, 150, "#3A4E8C"), (-70, 50, 110, "#4A5A9C"), (0, 70, 170, "#3A4E8C"), (70, 50, 120, "#4A5A9C"), (140, 60, 140, "#3A4E8C")]) + "".join(S(rd(x, y, 8, 8, 1), Y, 0) for x, y in [(-150, -60), (-130, -30), (-80, -20), (-10, -90), (10, -50), (60, -30), (130, -60), (150, -20)]) + S(rd(-174, 40, 348, 30, 0), "#3A4256") + car_(-60, 70, .7, RED) + taxi_(80, 70, .7)
@sc("pork")
def _(): return table2_(0, GROUND, 240, 40) + plate(-20, 24, 1) + S(rd(-50, 4, 60, 20, 8), "#F4A6BD") + ln("M-44 10h48", 2, "#FFFFFF") + pig(110, 50, .7) + fig(-140, GROUND, 1, "stand", pick(O, G), "flat") + hand(-110, -20, 18, "#FFE3C8", 0)
@sc("brick")
def _(): return S(rd(-140, -80, 280, 150, 0), "#C8563E") + "".join(ln(f"M-140 {y}H140", 2, "#F4EBDD") for y in range(-60, 70, 20)) + "".join(ln(f"M{x + (20 if (y // 20) % 2 else 0)} {y}v20", 2, "#F4EBDD") for y in range(-80, 70, 20) for x in range(-120, 140, 40)) + S("M-160 -80L0 -131L160 -80Z", "#5A6178") + window_(-70, 10, 60, 60, "#9CC8F0") + door_(60, GROUND, .8)
@sc("engine")
def _(): return S(rd(-174, 50, 348, 20, 0), "#9AA1B0") + ln("M-174 56H174", 3, "#5A6178") + "".join(S(rd(x, -6, 60, 44, 4), "#9CC8F0") + "".join(S(rd(x + 8 + i * 18, 2, 12, 14, 2), "#FFFFFF", 2) for i in range(3)) + wheels_(0, 54, (x + 12, x + 48), 9) for x in (-174, -110)) + S(rd(-44, -40, 50, 80, 4), RED) + S(rd(-36, -30, 34, 22, 2), "#FFE7B0", 2) + S(rd(6, -10, 90, 50, 6), "#2E3650") + S(rd(66, -40, 16, 30, 2), "#3A4256") + S("M96 40V-4L118 40Z", "#9AA1B0") + wheels_(0, 54, (-20, 30, 70), 12) + cloud(90, -70, .7, "#E4E6F0") + cloud(130, -100, .9, "#E4E6F0")
@sc("bulb")
def _(): return S(rd(-174, -131, 348, 261, 0), "#2E2A3C") + ln("M0 -131V-80", 3, "#9AA1B0") + bulb_(0, -50, 1.4, False) + "".join(ln(f"M{x} {y}l6 -6", 2, "#9AA1B0") for x, y in [(-30, -50), (24, -60)]) + fig(-100, GROUND, 1, "stand", pick(O, G), "flat") + k_switch(110, -20, True)
@sc("background")
def _(): return S(rd(-174, -131, 348, 261, 0), "#DDEFFF") + "".join(k_mountain(x, 40, w, h, "#9CB8D0", True) for x, w, h in [(-100, 200, 150), (80, 220, 170)]) + S(rd(-174, 40, 348, 30, 0), "#9BD08A") + fig(-20, GROUND, 1.2, "wave", RED, "smile") + fig(50, GROUND, 1.1, "wave", BLUE, "smile", flip=True) + camera2_(150, 0, .6)
@sc("circle")
def _(): return paper_(-120, -110, 200, 160) + ln("M-60 -30a40 40 0 1 0 80 0a40 40 0 1 0 -80 0", 4, RED) + pencil_(30, 0, 1, -40) + fig(130, GROUND, .9, "hold", pick(O, G), "smile", kid=True, flip=True)
@sc("diet")
def _(): return table2_(0, GROUND, 260, 40) + plate(0, 24, 1.3) + carrot(-30, 0, .6) + tomato(0, 0, .5) + S(cd(30, 4, 12), "#7FD98A") + fish(-60, 20, .5, O) + apple2_(80, 24, .7) + fig(-140, GROUND, 1, "point", pick(G, BLUE), "smile") + heart(130, -80, .6, RED)
@sc("experience")
def _(): return S(rd(-174, -131, 348, 261, 0), "#22305A") + "".join(S(cd(x, y, 2), "#FFFFFF", 0) for x, y in [(-140, -110), (-50, -100), (60, -120), (140, -90)]) + S(rd(-174, 30, 348, 40, 0), "#2F5D4A") + tent_(-90, GROUND, 1) + campfire_(40, 60, 1) + marsh_(80, -10, .8, True) + fig(110, GROUND, .9, "hold", O, "smile") + crescent(130, -100, .7)
@sc("knowledge")
def _(): return "".join(book2_(-60, GROUND - i * 16, 2.2, c, 14) for i, c in enumerate([RED, BLUE, G, Y])) + k_bulb(-60, -70, 1, True) + fig(80, GROUND, 1.1, "hold", pick(O, P), "smile") + book2_(104, 24, 1, BLUE) + "".join(sparkle(x, y, 7) for x, y in [(-110, -100), (-10, -110)])
@sc("opinion")
def _(): return fig(-80, GROUND, 1.1, "point", pick(O, G), "smile") + fig(80, GROUND, 1.1, "stand", BLUE, "open", flip=True) + S(cd(90, -96, 30), "#FFFFFF") + S(cd(66, -56, 7), "#FFFFFF") + "".join(S(cd(x, -96, 6), c, 0) for x, c in [(74, G), (90, Y), (106, RED)]) + bubble(-80, -100, "?", 22)
@sc("space")
def _(): return S(rd(-174, -131, 348, 261, 0), "#141833") + "".join(S(cd(x, y, 2), "#FFFFFF", 0) for x, y in [(-150, -100), (-80, -60), (-20, -120), (40, -90), (120, -110), (150, 20), (-130, 40), (90, 50)]) + z5_earth(-110, 40, 50) + rocket_(90, -40, 1, 30) + fig(10, -20, .8, "wave", "#FFFFFF", "smile")
@sc("accident")
def _(): return S(rd(-174, 20, 348, 50, 0), "#5A6178") + car_(-50, 70, 1.1, BLUE) + car_(40, 70, 1, RED) + bang_(-2, 20, 20, Y) + "".join(ln(f"M{x} 0l-6 -14", 3, "#9AA1B0") for x in (-20, 0, 20)) + policecar_(140, 70, .5) + k_warn(-140, 20, .5)


# ---------- シンプルな絵柄(ことばラボ) ----------
SIMPLE = True
PAPER = "#FBF7EE"
Y, O, P, G, C = "#F7C948", "#F08A3C", "#F4A6BD", "#4CAF7A", "#FFFFFF"
B = "#1E2433"
RED, BLUE, LAV = "#E5484D", "#3D6AE0", "#B9A6F0"
TINTS = ["#EAF0FF", "#FFF1DC", "#FDE8EE", "#E6F5EC", "#F0EBFF", "#FFF6D6"]


def _simple_bg(word, w, h, ground):
    tint = TINTS[sum(map(ord, word)) % len(TINTS)]
    o = f'<rect width="{w}" height="{h}" fill="{PAPER}"/><circle cx="{w/2}" cy="{h/2}" r="{h*.46:.0f}" fill="{tint}"/>'
    if ground:
        o += f'<path d="M0 {h*.79:.0f}H{w}" stroke="{B}" stroke-width="3"/><rect y="{h*.79+1.5:.0f}" width="{w}" height="{h}" fill="{tint}"/>'
    return o


def word_art(word, seed=None, w=400, h=300):
    """単語の絵(シンプル)。"""
    global OFF, BG
    OFF, BG = B, PAPER
    fn = DRAW.get(word)
    pic = fn() if fn else letter_badge(word)
    return (f'<svg viewBox="0 0 {w} {h}" width="{w}" height="{h}" xmlns="http://www.w3.org/2000/svg" role="img" aria-hidden="true">'
            f'{_simple_bg(word, w, h, False)}<g transform="translate({w/2} {h/2}) scale(1.08)">{pic}</g></svg>')


def scene_art(word, w=400, h=300):
    """例文の絵(シンプル)。地面の線の上に場面を描く。"""
    global OFF, BG
    OFF, BG = B, PAPER
    fn = SCENE.get(word)
    pic = fn() if fn else (put(word, 0, 0, .9) if word in DRAW else letter_badge(word))
    return (f'<svg viewBox="0 0 {w} {h}" width="{w}" height="{h}" xmlns="http://www.w3.org/2000/svg" role="img" aria-hidden="true">'
            f'{_simple_bg("x" + word, w, h, True)}<g transform="translate({w/2} {h/2}) scale(1.15)">{pic}</g></svg>')
