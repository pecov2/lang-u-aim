#!/usr/bin/env python3
"""英語の100語(data/words/en.tsv)をもとに、ほかの言語の単語ファイルを作る。

使い方: python3 tools/make_words.py <言語> <素材ファイル>
素材ファイル: 1行 = 絵(英語のキー)|ことば|発音|例文|例文の中での形
意味・品詞・例文の訳は en.tsv のものを使い、下の OVERRIDE で言語ごとに上書きする。
"""
import os, sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
ALL = {"head": {"t": "頭が痛いです。"}, "rain": {"m": "雨が降る", "p": "v"}}
OVERRIDE = {
    "es": {"chewy": {"m": "もちもちした(弾力のある)"}, "dim": {"m": "薄暗い(あまり明るくない)"}, "pie": {"m": "パイ・タルト"}, "pancake": {"m": "パンケーキ(トルティータ)"}, "careless": {"t": "あなたはとても不注意ですね。"}, "sore": {"m": "筋肉痛だ"}, "fluffy": {"t": "なんてふわふわの子犬！"}, "downstairs": {"t": "トイレは下の階にあります。"}, "drop": {"m": "落とす(Se me cayó 〜)"}, "move": {"m": "引っ越す"}, "afraid": {"m": "怖い(tener miedo)"}, "careful": {"m": "気をつける(tener cuidado)", "p": "v"}, "lonely": {"m": "寂しい・ひとりぼっちの"}, "already": {"t": "もう食べました。"}, "lunch": {"t": "いっしょにお昼を食べに行きましょう。"}, "wear": {"m": "身につける・着る"}, "smell": {"m": "においがする"}, "taste": {"m": "味がする"}, "pull": {"m": "引く"}, "meet": {"m": "はじめまして(会えてうれしい)", "p": "a"}, "quiet": {"t": "図書館はとても静かです。"}, "dark": {"t": "もう暗いです。"}, "carry": {"m": "運ぶ・持つ"}, "watch": {"m": "見る・眺める"}, "time": {"m": "時刻・〜時"}, "hot": {"m": "暑い", "t": "今日はとても暑い日です。"}, "old": {"m": "古い(歴史がある)"},
           "hungry": {"m": "お腹がすく"}, "know": {"m": "知っている(人・場所を)"}},
    "fr": {"blame": {"m": "責める・非難する", "t": "私を責めないで！"}, "pancake": {"m": "クレープ・パンケーキ"}, "nearly": {"m": "もう少しで〜するところだった", "p": "v"}, "careless": {"t": "彼は授業中ちょっと不注意です。"}, "sore": {"m": "筋肉痛の"}, "fluffy": {"t": "この子犬はやわらかくてふわふわです。"}, "downstairs": {"t": "下で待ってるね。"}, "shoulder": {"t": "肩が痛いです。"}, "windy": {"t": "風の強い日です。"}, "move": {"m": "引っ越す"}, "bored": {"m": "退屈する", "p": "v"}, "careful": {"m": "気をつける(faire attention)", "p": "v"}, "lunch": {"t": "いっしょにお昼を食べようか？"}, "taste": {"m": "おいしい味がする"}, "again": {"t": "もう一度お願いします。"}, "still": {"m": "まだ"}, "quiet": {"t": "図書館はとても静かです。"}, "warm": {"m": "暖かい・穏やかな"}, "ride": {"m": "(自転車などで)走る"}, "full": {"m": "満腹の"}, "live": {"m": "住む"}, "time": {"m": "時刻・〜時"}, "hungry": {"m": "お腹がすく"}, "know": {"m": "知っている(人・場所を)"}, "eye": {"m": "目(複数形は les yeux)"}},
    "de": {"furry": {"m": "毛がふさふさだ(dickes Fell)"}, "whisk": {"m": "(クリームを)角が立つまで泡立てる"}, "smelly": {"m": "くさい(においがする)", "p": "v"}, "pie": {"m": "ケーキ・パイ"}, "octopus": {"m": "タコ・イカ"}, "cereal": {"m": "シリアル(ミューズリー)"}, "careless": {"t": "私の不注意でした。"}, "prefer": {"m": "〜のほうが好き(lieber)"}, "sore": {"m": "筋肉痛だ"}, "downstairs": {"t": "台所は下の階にあります。"}, "repeat": {"t": "もう一度言ってもらえますか？"}, "agree": {"t": "賛成です。"}, "move": {"m": "引っ越す"}, "bored": {"m": "退屈な(Mir ist langweilig)"}, "afraid": {"m": "怖い(Angst haben)"}, "lunch": {"t": "いっしょにお昼ごはんを食べに行こう！"}, "break": {"m": "割る・壊す"}, "leave": {"m": "(場所を)出る"}, "lucky": {"m": "運がいい"}, "grow": {"m": "栽培する・育てる"}, "wash": {"m": "(食器を)洗う"}, "drive": {"m": "車で行く・運転する"}, "watch": {"m": "テレビを見る"}, "here": {"m": "ここ・ここへ"}, "there": {"m": "そこ・そこへ"}, "live": {"m": "住む"}, "time": {"m": "時計・〜時"}, "walk": {"m": "歩いて行く"}, "take": {"m": "持っていく"}, "know": {"m": "知っている(人・場所を)"},
           "teacher": {"m": "先生・教師"}},
    "it": {"unlock": {"m": "開ける(鍵で)"}, "blunt": {"m": "切れ味の悪い"}, "foggy": {"t": "霧の深い朝です。"}, "dizzy": {"m": "めまいがする", "p": "v"}, "back": {"m": "戻る", "p": "v"}, "windy": {"t": "今日は風の強い日です。"}, "move": {"m": "引っ越す"}, "bored": {"m": "退屈する", "p": "v"}, "lonely": {"m": "寂しい・ひとりぼっちの"}, "lunch": {"t": "いっしょにお昼を食べに行こう！"}, "mother": {"t": "母は看護師をしています。"}, "taste": {"m": "味", "p": "n", "t": "このスープはいい味がします。"}, "smell": {"m": "いい香りがする"}, "leave": {"m": "出かける・出る"}, "quiet": {"t": "図書館はとても静かです。"}, "warm": {"m": "暖かい・穏やかな"}, "ride": {"m": "自転車で行く"}, "visit": {"m": "訪ねる(会いに行く)"}, "meet": {"m": "会う・知り合う"}, "time": {"m": "時刻・〜時"}, "hungry": {"m": "お腹がすく"}, "money": {"m": "お金"}, "know": {"m": "知っている(人・場所を)"},
           "teacher": {"t": "私たちの英語の先生はカナダ人です。"}},
    "ko": {"ocean": {"t": "太平洋は世界でいちばん大きな大洋です。"}, "remind": {"t": "彼に電話するのを忘れていたら教えて。"}, "creamy": {"m": "なめらかな・まろやかな", "t": "このスープは濃厚でなめらかです。"}, "unlock": {"m": "開ける(鍵を)", "t": "ドアを開けてくれる？"}, "serve": {"t": "お客さんに料理をお出ししました。"}, "patient": {"m": "がまんする", "p": "v", "t": "少しだけがまんしてください。"}, "sew": {"t": "祖母が破れたかばんを縫ってくれました。"}, "dentist": {"m": "歯医者(歯科)"}, "even": {"m": "〜も・〜でさえ", "t": "子どもたちでもできます。"}, "aunt": {"m": "おば(母の姉妹)"}, "cost": {"t": "これを直すのにいくらかかりますか？"}, "crowded": {"t": "地下鉄はとても混んでいました。"}, "relax": {"t": "お風呂に入ってゆっくり休みます。"}, "carefully": {"m": "よく・ちゃんと"}, "shy": {"m": "恥ずかしがる", "p": "v"}, "move": {"m": "引っ越す"}, "cup": {"m": "コップ・カップ", "t": "コップにお茶を注いでください。"}, "true": {"m": "本当(のこと)", "p": "n"}, "only": {"m": "〜しか(ない)"}, "want": {"m": "ほしい"}, "breakfast": {"t": "7時に朝食をとります。"}, "bed": {"t": "11時にベッドに入ります。"}, "sister": {"m": "(女性から見た)姉"}, "hold": {"m": "持っている"}, "pay": {"m": "支払う", "t": "カードで支払えますか？"}, "also": {"m": "〜も"}, "free": {"m": "無料"}, "rich": {"m": "お金持ち", "p": "n"}, "week": {"m": "1週間"}, "rain": {"m": "雨", "p": "n"}, "open": {"m": "(本などを)開く"}, "cold": {"m": "冷たい"}, "new": {"m": "新しい〜"}, "train": {"m": "電車"},
           "time": {"t": "すみません、今の時間を教えてもらえますか？"}, "speak": {"t": "英語で話せますか？"},
           "teacher": {"t": "私たちの英語の先生はカナダ人です。"}},
    "zh": {"ocean": {"t": "海は地球の大部分をおおっています。"}, "warn": {"t": "彼に道の氷に気をつけるよう注意しました。"}, "battery": {"t": "スマホの電池がもうすぐ切れます。"}, "boots": {"m": "長靴"}, "apart": {"m": "離れている", "t": "私たちは遠く離れた2つの町に住んでいます。"}, "instead": {"m": "代わりに(〜に変える)"}, "aunt": {"m": "おば・おばさん"}, "cousin": {"m": "いとこ(年上の男性)"}, "jealous": {"t": "うちの犬はその猫にやきもちを焼いています。"}, "downstairs": {"t": "台所は下の階にあります。"}, "shine": {"m": "照る・照らす", "t": "日の光が大地を照らしています。"}, "hurry": {"m": "急いで・早く", "p": "d"}, "juice": {"m": "ジュース・果汁"}, "move": {"m": "引っ越す"}, "cup": {"m": "コップ・カップ", "t": "コップを1つください。"}, "same": {"t": "私たちのかばんは同じです。"}, "question": {"m": "質問・問題"}, "bed": {"t": "11時にベッドに入って寝ます。"}, "smell": {"m": "においをかぐ"}, "taste": {"m": "味わう・味見する", "t": "このスープはいい味がします。"}, "before": {"m": "前", "t": "食事の前には手を洗いましょう。"}, "bring": {"m": "持ってくる"}, "pull": {"t": "ドアを引いてください。"}, "dark": {"m": "暗い・黒い"}, "delicious": {"t": "この料理はおいしい！"}, "soon": {"t": "またすぐに会おうね！"}, "drive": {"m": "車を運転する"}, "live": {"m": "住む"}, "cold": {"m": "冷たい・涼しい"}, "train": {"m": "電車"}, "day": {"m": "1日"}, "sleep": {"m": "眠る"},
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
        if key in seen:
            sys.exit(f"{src} {i}行目: {key} が2回出てきます")
        seen.add(key)   # 同じ綴りの単語(例: alto=高い/背が高い)は、英語のキーで区別する
        d = dict(en[key]); d.update(ALL.get(key, {})); d.update(OVERRIDE.get(lang, {}).get(key, {}))
        out.append("\t".join([word, pron, d["m"], d["p"], ex, d["t"], form, key]) + "\n")
    if len(out) - 1 != len(en):
        sys.exit(f"{len(out)-1}語しかありません({len(en)}語必要)")
    open(os.path.join(ROOT, "data", "words", f"{lang}.tsv"), "w", encoding="utf-8").writelines(out)
    print(f"data/words/{lang}.tsv: {len(out)-1}語")


if __name__ == "__main__":
    main(sys.argv[1], sys.argv[2])
