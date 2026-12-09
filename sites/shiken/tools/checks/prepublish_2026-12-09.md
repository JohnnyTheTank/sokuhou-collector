# 公開前チェック(2026-12-09)

## 基本情報
- 公開日: 2026-12-09
- 作業者: Claude Code(shiken-daily-growth)

## 追加: 毎日の成長(新記事3本)

- 公開日: 2026-12-09 / 作業者: Claude Code(shiken-daily-growth)
- 対象ページ: 新設 /kokkoritsu-goukaku-happyo-2027/ /toeic-12gatsu-kekka-2026/ /koko-nyushi-mochimono-2027/ 。題の直し /kaigo-jukenhyo-2027/ /kangoshi-ganshu/ 。リンクの追加 /nyugaku-tetsuzuki/ /kokkoritsu/ /toeic-moshikomi-2027/ /minkan/ /koko-ippan-kensa-bi-2027/ /koko-tsuikensa-2027/
- 読んだルール: ng_rules.json version 2026-12-08.3、STYLE_GUIDE_JA、全文章見直し_指示_2026-11-08(冒頭)、Notion 運用ルール台帳(1回照会)。指摘パターン集の個別ファイルはこの回は読み直していない。
- 書く前に読んだか: STYLE_GUIDE_JA は記事の執筆の途中で読んだ。
- check_text.py: ハードNG 0件(NG語ごとの件数はすべて0)。書き直し2回(1回目6件、2回目1件)で通過。ソフト対象の「人」は対象を分けるために残す。新ページのソフト対象を全件の目視はしていない。
- Codex 校閲(読み取り専用)2回: 国公立・TOEIC の10件と持ち物の8件を確かめ、反映した。
- 数字の照合: はい(2026-12-09)。
  - 国公立: 公立大学協会の2027年度実施要領(2026-06-18 一部変更)の本文。国立の期間は公開中の /nyugaku-tetsuzuki/ の値。個別の大学は日程の正本。日数は計算。
  - TOEIC: IIBC の年間テスト日程とテスト結果のページ。画面表示の日は認定証の2日前の計算で、本文に「早い場合の目安」と書いた。
  - 持ち物: 北海道・茨城・埼玉・千葉・神奈川・静岡・愛知の2027年度の資料(調査担当の読み取り)。茨城の時計、神奈川の定規とコンパス、愛知の定規と時計(Q&A)は書き手も原文を読んだ。
- 判定: テストと NG語0件を確認できたら公開する。

## 追加: 資格の専用ページの型(本文なし)

- 公開日: 2026-12-09 / 作業者: Claude Code(shiken-shikaku)
- 対象ページ: 今回の公開でページは増えず、本文も変わらない。/shikaku/ は、資格のファイル(shikaku/*.json)を置いたときに初めて作られる。
- 読んだルール: ng_rules.json version 2026-12-08.3、STYLE_GUIDE_JA、AFFILIATE_RULES、文章リレーの手順(2026-12-09)。
- check_text.py: ビルド後の全ページでハードNG 0件。型に入る定型文は、テスト用の2ページを組み立てて確かめる(tests/test_shiken_shikaku.py)。
- naturaljp: 新しいページがないので、増える指摘はない。
- 広告: A8 は発行のままのコードを台帳(data/ad_code_hashes.json)に足した。楽天トラベルは発行済みの台帳のコード。ページが無いあいだは画面に出ない。
- 数字の照合: はい(この公開で新しく画面に出る数字はない)。
- 判定: テストが通ったら公開する。
