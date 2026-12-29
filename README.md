# ことばラボ Kotoba Lab

https://lang.u-aim.com/ の中身です。大人の学び直しのための外国語サイト(11言語: 英・韓・中・西・仏・独・伊・ヒンディー・アラビア・露・葡)。

- 記事は `content/posts/` の Markdown から `python3 build.py` で生成します(Myon ミュオンと同じ仕組み)。
- 例文はブラウザの読み上げ機能(Web Speech API)で音声つきになります。
- 記事を足す手順は [AUTOPOST.md](AUTOPOST.md) を参照。
- 単語の四択クイズ(/apps/words-<言語>/)の単語は `data/words/<言語>.tsv`(ことば<TAB>発音記号<TAB>意味<TAB>品詞 n/v/a/d<TAB>例文<TAB>例文の訳<TAB>例文の中での形)。ko・zh・es など同じ形でファイルを足すとアプリが増えます。
- フラッシュカード(/apps/flash-)と聞き取りパズル(/apps/listen-)も同じ単語・同じ絵を使います。
- 単語と例文のイラストは `word_illus.py`(このサイトに合わせたシンプルな絵)。単語を足したら `DRAW`(単語の絵)と `SCENE`(例文の絵。全身の人は `fig()`)に関数を足す。
- 英語以外の単語ファイルは `python3 tools/make_words.py <言語> data/words/src/<言語>.txt` で作ります(素材: 絵のキー|ことば|発音|例文|例文の中での形。意味・品詞・訳は en.tsv から)。例文の絵は全言語で共通(`img/words/ex/`)。
- 訳や読みの直しは `data/words/gloss.json`({言語:{id:{m:意味, p:読み, t:例文の訳}}})に入れる。`make_words.py` が作り直しても残ります。

## アプリの中身
- JS は `assets/app/`。`core.js`(共通・復習の予定・記録の名前の一覧)、`sync.js`(引き継ぎリンク)、`quiz` `flash` `listen` `letters` `phrases` `dict` `note` `path`(言語ページの道すじ)`home`(トップの「おかえりなさい」)。
- 単語データは build.py が `apps/data/<言語>.js` に書き出し、3つのアプリで共有。辞書用は `apps/data/x/`(検索用 index.json・外国語から引く forms.json・50語ずつの対訳)。
- 四択クイズの見た目は `assets/quiz.css`(words-<言語> のページだけで読む)。出題は画面いっぱいの重ね画面(`.qx`)で、4つの選択肢がいつも1画面に入るように、画面の高さから絵の大きさを決めている。端末の「戻る」は、上に重なった画面から1枚ずつ閉じる。
- クイズの設定は `kset`(音量だけは前からの `kq-vol`)、途中でやめた回の控えは `krun-<言語>`(12時間、記録が変わったら捨てる)。どちらも引き継ぎリンクには入れない。
- **記録(localStorage)の名前と形は変えない。** 変えるときは、古い記録と古い引き継ぎリンクが読めることを確かめる。
- 文字と音の表: `data/letters/<言語>.txt`(書き方は同じ場所の README.md)。
- ひとことフレーズ: `data/phrases/`(同上)。
- 辞書のかな検索: `data/words/yomi.tsv`。単語を足したら `tools/make_yomi.py` で作り直す(なくてもサイトは作れる)。
- `data/words/infl.txt`: 辞書(ことばくらべ)を、vado や went のような活用した形からも引けるようにする表。例文に出てくる形は自動で足される
- `data/words/kihon.txt`: be動詞・代名詞・前置詞など、絵にしにくい「骨組みのことば」。辞書のテーマと、フレーズのページの最後の表に出る(単語帳8,500語には入らない)
- 単語の品詞は n / v / a / d / x(x はあいさつなどの「表現」)
- ロシア語のローマ字は、つづりどおりに1字ずつ直し、強く読む母音に記号をつける(молоко → molokó。発音に合わせて a に変えない。〜ого / 〜его は -ovo / -yevo)
- 言語ページの「道すじ」は build.py の `path_block()`。記事は slug の言葉(alphabet / pronunciation / tones / greetings / numbers / self-intro など。`post_kind()`)で自動で段階に入る。
