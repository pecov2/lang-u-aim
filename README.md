# ことばラボ Kotoba Lab

https://lang.u-aim.com/ の中身です。大人の学び直しのための外国語サイト(英語・韓国語・中国語・スペイン語・フランス語・ドイツ語・イタリア語)。

- 記事は `content/posts/` の Markdown から `python3 build.py` で生成します(Myon ミュオンと同じ仕組み)。
- 例文はブラウザの読み上げ機能(Web Speech API)で音声つきになります。
- 記事を足す手順は [AUTOPOST.md](AUTOPOST.md) を参照。
- 単語の四択クイズ(/apps/words-<言語>/)の単語は `data/words/<言語>.tsv`(ことば<TAB>発音記号<TAB>意味<TAB>品詞 n/v/a/d<TAB>例文<TAB>例文の訳<TAB>例文の中での形)。ko・zh・es など同じ形でファイルを足すとアプリが増えます。
- 単語イラストのフラッシュカード(/apps/flash-<言語>/)は四択クイズと同じ単語・同じ絵を使います(`build.py` の `FLASH_JS`)。記録はブラウザの `kf-<言語>` に保存(クイズの習得済みとは別)。
- 単語と例文のイラストは `word_illus.py`(このサイトに合わせたシンプルな絵)。単語を足したら `DRAW`(単語の絵)と `SCENE`(例文の絵。全身の人は `fig()`)に関数を足す。
- 英語以外の単語ファイルは `python3 tools/make_words.py <言語> data/words/src/<言語>.txt` で作ります(素材: 絵のキー|ことば|発音|例文|例文の中での形。意味・品詞・訳は en.tsv から)。例文の絵は全言語で共通(`img/words/ex/`)。
