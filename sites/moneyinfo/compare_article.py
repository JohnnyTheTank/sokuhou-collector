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
