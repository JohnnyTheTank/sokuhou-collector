# 公開前チェック(2026-12-11)

## 基本情報
- 公開日: 2026-12-11
- 作業者: Claude Code(shiken-daily-growth)
- 対象ページ: 新設 /fukushima-koko-nyushi-2027/ /kagoshima-koko-nyushi-2027/ /touroku-hanbaisha-heigan-2027/ 。記事下の「関連するページ」欄(全記事)。受験票2ページの発送の言い方。リンク追加 /tohoku-koko-nyushi-2027/ /kyushu-koko-nyushi-2027/ /touroku-hanbaisha-nittei/

## 読んだルール
- ng_rules.json version 2026-12-10.2、Notion 運用ルール台帳(1回照会)、副業/CLAUDE.md、sites/shiken/CLAUDE.md。指摘パターン集の個別ファイルと STYLE_GUIDE_JA はこの回は読み直していない(naturaljp と check_text で機械確認)。

## 検査
- check_text.py: ハードNG 0件。書き直し1回(1回目はカード・いちばん・確かめますで7件)で通過。
- ソフト対象は、新ページのものを全件は目視していない。
- naturaljp: 新ページ3本の指摘は0件。
- テスト: tests/run_tests.py --site shiken 1174件 OK。
- Codex 校閲(読み取り専用)1回: 10件のうち本文の指摘を反映。

## 数字の照合
- はい(2026-12-11)。
  - 福島県と鹿児島県: 日付は日程の正本と一致。時間割・配点・手数料・条件は、実施要綱(PDF)を調査担当が読んだ内容で、Codex が同じ控えと照合。
  - 登録販売者: 地域別の試験日・申込期間・手数料の幅は、既存ページ /touroku-hanbaisha-nittei/ の数字。併願と登録先は、県の案内を調査担当が確認。
- 日数の計算は当サイトの計算。

## 判定
- 判定: テストと NG語0件を確認できたので公開する。
