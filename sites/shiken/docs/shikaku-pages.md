# 資格ごとの専用ページ(/shikaku/<slug>/)の足し方

1資格につき1ファイル `sites/shiken/renewal/template/shikaku/<slug>.json` を足すと、ページ、一覧(/shikaku/)、トップの欄、サイトマップ、ページ同士のリンクが作られます。ほかのファイルは直しません。

本文は、文章リレー(Drive `sokuhou/文章リレー/手順.md`)を最後まで通ったものだけを載せます。

## ファイルの形

| 項目 | 中身 |
|---|---|
| slug | ファイル名と同じ半角の英小文字とハイフン |
| name | 資格名(パンくずに出る) |
| field | 次のどれか: 不動産・建築 / 食・調理 / 教育・語学 / 乗り物・操縦 / 医療・福祉 / ビジネス・法律 / IT・デジタル / 暮らし・趣味 |
| type | 国家資格 / 免許 / 民間資格 など |
| published, checked | YYYY-MM-DD(公開日、事実を確かめた日) |
| title, h1, description | ページごとに固有。狙う検索語を自然に含める |
| answer | 冒頭の答え(文字だけ) |
| facts | `[["試験","年1回"], ...]` 早わかりの表 |
| sections | `{"schedule":{"h2":"見出し(省略可)","html":"<p>…</p>"}, ...}`。キーは schedule, eligibility, cost, difficulty, study, venue, work, related, action の9つ全部 |
| faq | `[["質問","答え"], ...]` 3問以上(文字だけ) |
| ads.study | 必須。`dist/affiliate.js` の GROUPS のキー(kantei / chourishi / nihongo / drone など) |
| ads.travel | 会場が少ない試験だけ。`{"lead":"このページ向けの1文"}`。勉強ではなく venue の節の後に楽天トラベルが出る |
| ads.job | 求人が合う資格だけ。`{"lead":"このページ向けの1文"}`。work の節の後に出る。求人の広告コードは登録待ちで、登録されるまで何も表示されない |
| exams | 日程表にある試験の id(あれば) |
| articles | 関係する特集の slug(あれば) |
| relatedPages | ほかの専用ページの slug。片方に書けば両方からリンクされる |

広告のコードは JSON に書きません。`affiliate.js` にある発行済みのものが出ます。

## 文章リレーの原稿から JSON への入れ方

原稿の見出し `## title` `## h1` `## description` `## answer` は同じ名前の項目へ、`## facts` の「項目|内容」の行は facts へ、`## schedule` から `## action` は sections へ入れます(各見出しの1行目が h2、残りが html)。表と箇条書きは HTML の table と ul / ol にします。`## faq` は faq へ、`## travel_lead` `## job_lead` は ads.travel.lead と ads.job.lead へ入れます(「なし」は項目ごと書かない)。

最初の4ページ(2026-12-09)の設定:

| slug | name | field | type | ads.study | travel | job |
|---|---|---|---|---|---|---|
| fudosan-kanteishi | 不動産鑑定士 | 不動産・建築 | 国家資格 | kantei | あり | あり |
| chorishi-menkyo | 調理師免許 | 食・調理 | 免許 | chourishi | なし | あり |
| toroku-nihongo-kyoin | 登録日本語教員 | 教育・語学 | 国家資格 | nihongo | あり | なし |
| drone-kokka-shikaku | ドローン国家資格 | 乗り物・操縦 | 国家資格 | drone | あり | あり |

## 決まり

- 本文は2500字以上。他社の調査の割合(%)は書かない。出典の名前とリンクは画面に出さない。
- 画面の html に、外部へのリンクを書かない(テストが落ちる)。サイト内のリンクは書いてよい。
- 検査: `python tests/run_tests.py --site shiken`。公開後は postcheck と公開結果。
