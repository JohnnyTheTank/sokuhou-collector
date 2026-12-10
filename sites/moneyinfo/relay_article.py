"""文章リレー(2026-12-09 オーナー指示)の記事: Gemini 執筆 → Muse 確認 → Codex 最終確認。原稿 consult/*.md は 04_Codex最終.md が指す部分をそのまま写したもの
(本文のあとに「説明文:」の行)。画像はこの工程に無いので、記事・一覧・トップは文字だけで出す。"""
from html import escape

from year_end_article import SOURCE, parse

CHECKED = "2026-12-09"
META = (
    {
        "slug": "case-household-check-50s", "file": "household-check-50s.md", "theme": "家計の診断", "household": "50代の世帯", "tag": "50代・家計診断",
        "amount": "60歳までの10年で6,720,000円", "condition": "教育費が4年後に終わり、収入とほかの支出が変わらないと仮定したモデルケースの場合",
        "related": (("kakei-shindan.html", "家計診断で毎月の残りと不足額を調べる"), ("case-retirement-30million.html", "老後の3000万円は足りるかを読む"),
                    ("case-hobby-cost-compare.html", "趣味の年間支出の比べ方を読む")),
    },
    {
        "slug": "case-retirement-30million", "file": "retirement-30million.md", "theme": "老後のお金", "household": "独身・ご夫婦", "tag": "老後資金の計算",
        "amount": "月の不足10万円なら25年", "condition": "3,000万円を、運用の利益と物価の変化を含めず取り崩す場合",
        "related": (("kakei-shindan.html", "家計診断で毎月の残りと不足額を調べる"), ("case-household-check-50s.html", "50代の家計診断を読む"),
                    ("tools.html#annual", "年ごとの積立計画を作る")),
    },
    {
        "slug": "case-hobby-cost-compare", "file": "hobby-cost-compare.md", "theme": "日常の家計", "household": "会社員", "tag": "趣味の支出の比べ方",
        "amount": "年150,000円の予算でゴルフは年8回まで", "condition": "道具代・使う年数・1回の費用を仮定した場合",
        "related": (("kakei-shindan.html", "家計診断で毎月の残りと不足額を調べる"), ("case-household-check-50s.html", "50代の家計診断を読む"),
                    ("basics-household.html", "年に数回の支出を家計に入れる")),
    },
)


def read(meta):
    """(body markdown, description): the closing 「説明文:」 line is the search description, not a paragraph."""
    text = (SOURCE.parent / meta["file"]).read_text(encoding="utf-8")
    body, mark, description = text.partition("\n説明文:")
    if not mark or not description.strip():
        raise ValueError(f"{meta['file']}: no 説明文 line")
    return body, description.strip()


def build(meta):
    text, description = read(meta)
    d = parse(text)
    toc = "".join(f'<li><a href="#part-{i}">{escape(s["h"])}</a></li>' for i, s in enumerate(d["sections"], 1))
    body = "".join(f'<section class="guide-section consult-section" id="part-{i}"><h2>{escape(s["h"])}</h2>{"".join(s["html"])}</section>'
                   for i, s in enumerate(d["sections"], 1))
    return {
        **{k: meta[k] for k in ("slug", "theme", "household", "tag", "amount", "condition", "related")},
        "checked": CHECKED, "image": None, "hero": None, "hero_alt": "", "alt": "", "title": d["title"], "lead": d["lead"], "description": description,
        "points": tuple(d["points"]), "sections": (), "consult": True, "kind": "計算・比較型", "toc_html": toc,
        "body_html": body + f'<p class="consult-footnote">{escape(d["foot"])}</p>',
    }


RELAY = tuple(build(m) for m in META)
