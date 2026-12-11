"""計算・比較型の記事(表が本体)。原稿は consult/*.md(Codex 執筆)。year_end_article の読み方(表・太字の箇条書き・確認日の行)を使う。"""
from html import escape

from year_end_article import SOURCE, parse

META = (
    {
        "slug": "case-saving-accounts-comparison", "file": "saving-accounts-comparison.md", "hero": "hero-saving-accounts-comparison",
        "hero_alt": "食卓でお金の使い道ごとに封筒を分ける会社員", "theme": "貯蓄・預金", "household": "会社員", "tag": "計算・比較型", "checked": "2026-12-08",
        "amount": "月3万円を10年で元本360万円", "condition": "税・費用を含めない積立の合計の場合",
        "related": (("tools.html#annual", "年ごとの積立計画を作る"), ("basics-savings.html", "口座を分ける前に確認すること"),
                    ("case-deposit-types.html", "普通預金と定期預金の比べ方を読む")),
    },
    {
        "slug": "case-hobby-side-income", "file": "hobby-side-income.md", "hero": "hero-hobby-side-income",
        "hero_alt": "キャンプ用品のそばで副業の時間を考える女性", "theme": "副業・収入", "household": "会社員", "tag": "計算・比較型", "checked": "2026-12-09",
        "amount": "月5万円は時給1,200円で月約42時間", "condition": "税引き前で、時給を仮定した場合",
        "related": (("kakei-shindan.html", "家計診断で毎月の残りと不足額を調べる"), ("case-side-job-tax-return.html", "副業の確定申告がいくらから必要か読む"),
                    ("case-income-plus-1million.html", "年100万円を増やす組み立てを読む")),
    },
    {
        "slug": "case-income-plus-1million", "file": "income-plus-1million.md", "hero": "hero-income-plus-1million",
        "hero_alt": "白い封筒を分けて家計を確認する40代の夫婦", "theme": "貯蓄・資産", "household": "ご夫婦", "tag": "計算・比較型", "checked": "2026-12-09",
        "amount": "3,000万円で税引後100万円は年約4.2%", "condition": "全額を課税口座で運用した仮定の場合",
        "related": (("kakei-shindan.html", "家計診断で毎月の残りと不足額を調べる"), ("case-passive-income-500k.html", "月50万円の収入に必要な元本を読む"),
                    ("case-hobby-side-income.html", "副業を働く時間で比べる記事を読む")),
    },
    {
        "slug": "case-passive-income-500k", "file": "passive-income-500k.md", "hero": "hero-passive-income-500k",
        "hero_alt": "自宅の机でお金の入門書を読む男性", "theme": "貯蓄・資産", "household": "会社員", "tag": "計算・比較型", "checked": "2026-12-09",
        "amount": "手取り月50万円に約2億5,100万円", "condition": "年3%の利回りを仮定し、課税された場合",
        "related": (("kakei-shindan.html", "家計診断で毎月の残りと不足額を調べる"), ("case-income-plus-1million.html", "年100万円を増やす組み立てを読む"),
                    ("case-saving-accounts-comparison.html", "財形・預金・NISA・iDeCoの違いを読む")),
    },
    {
        "slug": "case-side-job-tax-return", "file": "side-job-tax-return.md", "hero": "hero-side-job-tax-return",
        "hero_alt": "副業の書類とノートを整理する女性会社員", "theme": "副業・収入", "household": "会社員", "tag": "計算・比較型", "checked": "2026-12-09",
        "amount": "所得が年20万円を超えたら確定申告", "condition": "年末調整を受けた会社員で、給与が1か所の場合",
        "related": (("case-side-job-employer-notice.html", "副業が勤務先に伝わる経路を読む"), ("case-hobby-side-income.html", "副業を働く時間で比べる記事を読む"), ("kakei-shindan.html", "家計診断で毎月の残りと不足額を調べる"),
                    ("case-year-end-expenses.html", "個人事業主の年末の備品の入れ方を読む")),
    },
)


def build(meta):
    d = parse((SOURCE.parent / meta["file"]).read_text(encoding="utf-8"))
    toc = "".join(f'<li><a href="#part-{i}">{escape(s["h"])}</a></li>' for i, s in enumerate(d["sections"], 1))
    body = "".join(f'<section class="guide-section consult-section" id="part-{i}"><h2>{escape(s["h"])}</h2>{"".join(s["html"])}</section>'
                   for i, s in enumerate(d["sections"], 1))
    return {
        **{k: meta[k] for k in ("slug", "hero", "hero_alt", "theme", "household", "tag", "checked", "amount", "condition", "related")},
        "image": meta["hero"] + "-card", "title": d["title"], "lead": d["lead"], "alt": meta["hero_alt"], "points": tuple(d["points"]),
        "sections": (), "consult": True, "kind": "計算・比較型", "toc_html": toc,
        "body_html": body + f'<p class="consult-footnote">{escape(d["foot"])}</p>',
    }


COMPARE = tuple(build(m) for m in META)
