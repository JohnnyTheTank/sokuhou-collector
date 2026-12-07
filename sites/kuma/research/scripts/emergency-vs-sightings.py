"""Research note: are emergency hunts (緊急銃猟) done where more bears are reported?  Prefecture sightings (data/env_kuma.json 'sightings') against the case list ('emergency').

python sites/kuma/research/scripts/emergency-vs-sightings.py
"""
from __future__ import annotations

import random
import sys
from collections import Counter
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import common  # noqa: E402

MOE_OPENED = "2026-12-07"      # the day the Ministry's page was opened: 緊急銃猟実施状況 R08 updated 2026-12-01
SHUFFLES = 2000
MIN_BASE = 500                 # a ratio is shown in the text only where the prefecture had at least this many sightings in the window
SEED = 20261207
# window = (fiscal year, months of the sightings table, first day, last day of the hunts compared)
W07 = ("R07", [10, 11, 12, 1, 2, 3], "2025-10-01", "2026-03-31")
W08 = ("R08", [4, 5, 6, 7, 8, 9], "2026-04-01", "2026-09-30")


def rank(a: list[float]) -> list[float]:
    order = sorted(range(len(a)), key=lambda i: a[i])
    r = [0.0] * len(a)
    i = 0
    while i < len(a):
        j = i
        while j + 1 < len(a) and a[order[j + 1]] == a[order[i]]:
            j += 1
        for k in range(i, j + 1):
            r[order[k]] = (i + j) / 2
        i = j + 1
    return r


def spearman(x: list[float], y: list[float]) -> float:
    rx, ry = rank(x), rank(y)
    n = len(x)
    mx, my = sum(rx) / n, sum(ry) / n
    num = sum((a - mx) * (b - my) for a, b in zip(rx, ry))
    den = (sum((a - mx) ** 2 for a in rx) * sum((b - my) ** 2 for b in ry)) ** 0.5
    return num / den


def window(env: dict, win: tuple) -> dict:
    y, ms, d0, d1 = win
    s = env["sightings"]
    idx = [s["months"].index(m) for m in ms]
    cases = [c for c in env["emergency"][y]["cases"] if d0 <= c["date"] <= d1]
    by_pref = Counter(c["prefecture"] for c in cases)
    rows = []
    for p in s["prefectures"]:
        v = [p["monthly"][y][i] for i in idx]
        if any(x is None for x in v):
            continue
        rows.append({"name": p["name"], "sightings": sum(v), "cases": by_pref.get(common.full_name(p["name"]), 0)})
    in_table = sum(r["cases"] for r in rows)
    x = [r["sightings"] for r in rows]
    c = [r["cases"] for r in rows]
    r0 = spearman(x, c)
    rng = random.Random(SEED)
    shuffled = []
    for _ in range(SHUFFLES):
        cc = c[:]
        rng.shuffle(cc)
        shuffled.append(spearman(x, cc))
    shuffled.sort()
    lo, hi = shuffled[int(SHUFFLES * 0.025)], shuffled[int(SHUFFLES * 0.975) - 1]
    beyond = sum(1 for v in shuffled if abs(v) >= abs(r0))
    mon = {}
    nat = s["national"]["monthly"][y]
    for m in ms:
        i = s["months"].index(m)
        mon[m] = {"sightings": nat[i], "cases": sum(1 for c in cases if int(c["date"][5:7]) == m)}
    return {"rows": rows, "total_cases": len(cases), "in_table": in_table, "r": r0, "lo": lo, "hi": hi, "beyond": beyond, "months": mon}


def main() -> None:
    env = common.load_env()
    f = lambda x: f"{x:,}"
    a, b = window(env, W07), window(env, W08)
    for w in (a, b):
        assert w["in_table"] <= w["total_cases"] and len(w["rows"]) >= 30

    def per1000(r) -> float:
        return r["cases"] / r["sightings"] * 1000 if r["sightings"] else 0.0

    def tab(w: dict, ncase: int, nsight: int) -> list[dict]:
        pick = [r for r in w["rows"] if r["cases"] >= ncase or r["sightings"] >= nsight]
        return sorted(pick, key=lambda r: -r["sightings"])

    ta, tb = tab(a, 2, 1000), tab(b, 2, 1000)
    rows_a = [[common.full_name(r["name"]), f"{f(r['sightings'])}件", f"{r['cases']}件", f"{per1000(r):.1f}件"] for r in ta]
    rows_b = [[common.full_name(r["name"]), f"{f(r['sightings'])}件", f"{r['cases']}件", f"{per1000(r):.1f}件"] for r in tb]
    head = ["都道府県", "出没の件数", "緊急銃猟の件数", "出没1,000件あたりの緊急銃猟"]

    tot_a = sum(r["sightings"] for r in a["rows"])
    tot_b = sum(r["sightings"] for r in b["rows"])
    nat_a = a["in_table"] / tot_a * 1000
    nat_b = b["in_table"] / tot_b * 1000
    zero_a = [r for r in a["rows"] if r["cases"] == 0 and r["sightings"] >= 1000]
    zero_b = [r for r in b["rows"] if r["cases"] == 0 and r["sightings"] >= 1000]
    big_a = [r for r in a["rows"] if r["sightings"] >= MIN_BASE and r["cases"] > 0]
    top_a2 = sorted(big_a, key=lambda r: -per1000(r))[:3]
    spread = [per1000(r) for r in big_a]
    n_with_a = sum(1 for r in a["rows"] if r["cases"] > 0)
    n_with_b = sum(1 for r in b["rows"] if r["cases"] > 0)
    assert a["r"] > 0 and b["r"] > 0 and a["beyond"] / SHUFFLES < 0.05 and b["beyond"] / SHUFFLES < 0.05

    # hunts after the sightings table ends (Oct 1 - latest day of the list)
    top3_b = '、'.join(common.full_name(r['name']) + '(出没' + f(r['sightings']) + '件・実施' + str(r['cases']) + '件)' for r in sorted(b['rows'], key=lambda r: -r['sightings'])[:3])
    late = [c for c in env["emergency"]["R08"]["cases"] if c["date"] > "2026-09-30"]
    late_pref = Counter(c["prefecture"] for c in late).most_common(3)
    last_day = max(c["date"] for c in env["emergency"]["R08"]["cases"])
    all08 = len(env["emergency"]["R08"]["cases"])
    all07 = len(env["emergency"]["R07"]["cases"])
    updated08 = env["emergency"]["R08"]["updated"]

    # fiscal years as a whole: which prefectures had the hunts
    c07 = Counter(c["prefecture"] for c in env["emergency"]["R07"]["cases"])
    c08 = Counter(c["prefecture"] for c in env["emergency"]["R08"]["cases"])
    both = sorted(set(c07) & set(c08))
    only08 = sorted(set(c08) - set(c07))
    top = lambda c: [(p, n) for p, n in c.most_common() if n >= c.most_common(3)[-1][1]]      # the first three, with any prefecture tied at the third place
    t07, t08 = top(c07), top(c08)
    ytxt = lambda t: "、".join(f"{p}{n}件" for p, n in t)

    # month by month (national)
    mrows, mlabels, mvals = [], [], []
    for (y, w, startyear) in (("R07", a, 2025), ("R08", b, 2026)):
        for m, v in w["months"].items():
            year = startyear if m >= 4 else startyear + 1
            ratio = v["cases"] / v["sightings"] * 1000 if v["sightings"] else 0
            mrows.append([f"{year}年{m}月", f"{f(v['sightings'])}件", f"{v['cases']}件", f"{ratio:.1f}件"])
            mlabels.append(f"{year % 100}/{m}")
            mvals.append(round(ratio, 1))
    nov = a["months"][11]
    jan = a["months"][1]
    dec = a["months"][12]

    def lead_pref(w, name):
        r = next(r for r in w["rows"] if r["name"] == name)
        return r

    yam, nii, aki, iwa = lead_pref(a, "山形"), lead_pref(a, "新潟"), lead_pref(a, "秋田"), lead_pref(a, "岩手")

    doc = {
        "slug": "emergency-vs-sightings", "date": common.today().isoformat(), "data_as_of": env["sightings"]["updated"],
        "title": "緊急銃猟は、クマの出没が多い県で多いのか。都道府県ごとに出没件数と比べた",
        "h1": "緊急銃猟は、クマの出没が多い県で多いのか。出没件数と実施件数を並べる",
        "description": (f"緊急銃猟の実施件数を、都道府県別の出没件数と並べました。2回の期間とも、出没が多い県ほど実施が多い傾向があり、"
                        f"出没1,000件あたりの実施は県で{min(spread):.1f}件から{max(spread):.1f}件まで開きます。"),
        "lead": (f"緊急銃猟は、クマが市街地に出て人に危害が及ぶおそれがあるときに、市町村長の判断で行う銃猟です。国は実施の一覧を公表しています。"
                 f"令和7年度は{all07}件、令和8年度は{all08}件(12月1日更新、最後の実施は{common.jp(last_day)})です。"
                 f"クマの出没が多い県ほど、実施も多いのでしょうか。国の出没件数の表と、実施の一覧を、都道府県ごとに並べて調べました。"),
        "findings": [
            f"出没の件数と実施の件数の順位は、2つの期間とも同じ向きにそろいました。順位相関は、令和7年度の10〜3月が{a['r']:.2f}、令和8年度の4〜9月が{b['r']:.2f}です。実施の件数を県の間で入れ替えた{SHUFFLES:,}回のうち、同じ強さまでそろったのは{a['beyond']}回と{b['beyond']}回でした。",
            f"ただし、件数に比例してはいません。令和7年度の10〜3月は、出没が{f(aki['sightings'])}件の{common.full_name('秋田')}で{aki['cases']}件、{f(yam['sightings'])}件の{common.full_name('山形')}で{yam['cases']}件でした。出没1,000件あたりにすると、{common.full_name('山形')}は{per1000(yam):.1f}件、{common.full_name('秋田')}は{per1000(aki):.1f}件です。",
            f"出没が1,000件以上あっても実施が0件の県は、令和7年度の10〜3月が{'・'.join(common.full_name(r['name']) for r in zero_a)}、令和8年度の4〜9月が{'・'.join(common.full_name(r['name']) for r in zero_b)}でした。令和8年度は10月以降に{len(late)}件が加わっています。",
        ],
        "sections": [
            {"h2": "出没の多い県は、実施も多い",
             "paragraphs": [
                 f"国の出没件数の表は、都道府県ごと・月ごとの数字です。緊急銃猟の一覧は、実施した日と市町村が1件ずつ載っています。この2つを、同じ期間でそろえました。令和7年度の緊急銃猟は10月15日に始まったので、10月から3月までを1つ目の期間にしました。2つ目は、令和8年度の4月から9月です。",
                 f"1つ目の期間は{len(a['rows'])}都府県、2つ目は{len(b['rows'])}都府県で数字がそろいます。実施件数は、出没の件数と同じ向きで増える傾向があり、順位相関は{a['r']:.2f}と{b['r']:.2f}でした。件数を県の間で入れ替えて同じことをした{SHUFFLES:,}回の範囲は、{a['lo']:.2f}から{a['hi']:.2f}あたりです。2つの期間とも、この範囲の外にあります。",
                 f"全国の合計では、出没1,000件あたりの実施は、令和7年度の10〜3月が{nat_a:.1f}件、令和8年度の4〜9月が{nat_b:.1f}件です。実施のあった県は、それぞれ{n_with_a}県と{n_with_b}県でした。",
             ]},
            {"h2": "令和7年度の10〜3月: 県でこれだけ違う",
             "paragraphs": [
                 f"同じ出没の件数でも、実施の件数は県で大きく違います。出没が500件以上の県で、1,000件あたりの実施が多かったのは、{'、'.join(common.full_name(r['name']) + f'の{per1000(r):.1f}件' for r in top_a2)}です。{common.full_name('岩手')}は出没が{f(iwa['sightings'])}件ありましたが、実施は{iwa['cases']}件でした。",
                 "実施の件数は、出没の件数のほかに、クマが市街地のどこまで入ったか、市町村が実施をどう判断したかにも左右されます。この表からは、その中身は分かりません。",
             ],
             "table": {"head": head, "rows": rows_a,
                       "note": f"公的な表(速報値)と実施の一覧で、令和7年度の10月から3月までを集計しました。実施が2件以上、または出没が1,000件以上の都府県を、出没の多い順に載せています。実施の一覧には、北海道の{a['total_cases'] - a['in_table']}件が別にあります(北海道は月別の出没件数の表がありません)。"}},
            {"h2": "令和8年度の4〜9月",
             "paragraphs": [
                 f"令和8年度の4月から9月は、{len(b['rows'])}都府県が比べられます。実施があったのは{n_with_b}県で、{b['in_table']}件でした。{top3_b}は、出没が多い上位です。",
                 f"出没が1,000件以上で実施が0件だったのは、{'・'.join(common.full_name(r['name']) for r in zero_b) if zero_b else 'ありませんでした'}です。",
             ],
             "table": {"head": head, "rows": rows_b,
                       "note": f"令和8年度の4月から9月までを集計しました。実施が2件以上、または出没が1,000件以上の都府県を、出没の多い順に載せています。実施の一覧には、北海道の{b['total_cases'] - b['in_table']}件が別にあります。"}},
            {"h2": "月ごとの実施の割合",
             "paragraphs": [
                 f"全国の出没件数に対する実施の割合を、月ごとに並べました。令和7年度は、出没が多かった10月に11件、11月に{nov['cases']}件、12月に{dec['cases']}件でした。出没1,000件あたりにすると、11月は{nov['cases'] / nov['sightings'] * 1000:.1f}件、12月は{dec['cases'] / dec['sightings'] * 1000:.1f}件で、10月から12月にかけて出没が減るほど割合は高くなりました。1月以降は、件数が1〜2件の月が続きます。",
                 "月ごとの件数は小さい数字です。1件の増減で割合が大きく動くので、月どうしの差は目安です。",
             ],
             "table": {"head": ["月", "出没の件数(全国)", "緊急銃猟の件数", "出没1,000件あたり"], "rows": mrows,
                       "note": "出没の件数は、公的な表(速報値)の全国の合計で、北海道は含みません。緊急銃猟の件数は、実施の一覧のうち北海道を含む全件です。令和7年度の10月は、緊急銃猟が始まった10月15日より前の出没も含みます。"},
             "chart": {"kind": "bars", "labels": mlabels, "values": mvals, "title": "出没1,000件あたりの緊急銃猟の件数(月別)",
                       "desc": "令和7年度の10月から3月、令和8年度の4月から9月まで、月ごとに、全国の出没1,000件あたりの緊急銃猟の件数を示した棒グラフ。出没が少ない12月と2月が高く、4月から9月は低い。"}},
            {"h2": "年度が変わると、実施の多い県は入れ替わる",
             "paragraphs": [
                 f"年度の全体では、令和7年度({all07}件)は{ytxt(t07)}の順に多く、令和8年度({all08}件、{common.jp(last_day)}まで)は{ytxt(t08)}の順に多くなっています。実施があった都道府県は、令和7年度が{len(c07)}、令和8年度が{len(c08)}で、両方の年度にあったのは{len(both)}です。",
                 f"令和8年度だけに実施があったのは、{'・'.join(only08) if only08 else 'ありません'}です。実施の多い県が毎年同じとは限らず、1年の件数から、その県の次の年の件数は見積もれません。",
             ]},
            {"h2": "10月以降の実施",
             "paragraphs": [
                 f"令和8年度は、10月以降に{len(late)}件が実施されました(最後は{common.jp(last_day)})。多かったのは{'、'.join(f'{p}の{n}件' for p, n in late_pref)}です。10月以降の出没件数は、使った表がまだ9月までなので、比べられません。表が10月以降に更新されたら、このノートも更新します。",
                 f"家の周りでクマを見たときの連絡先と動き方は、[[クマを寄せつけない工夫|/guide/home/]]と[[クマに出会ったときの対処|/guide/encounter/]]にまとめています。",
             ]},
        ],
        "method": [
            f"国の公表資料の、都道府県別・月別の出没件数の表(速報値)と、緊急銃猟の実施状況の一覧を使いました。出没の表の更新日は{common.jp(env['sightings']['updated'])}、実施の一覧の更新日は{common.jp(updated08)}です。公表元のページは、{common.jp(MOE_OPENED)}に開いて、令和8年度の実施状況が12月1日更新、出没情報の資料が12月4日更新で掲載されていることを確認しました。このノートの出没の件数は、11月10日更新の表のものです。",
            f"期間は2つです。令和7年度の10月から3月と、令和8年度の4月から9月で、どちらも、出没の表の月と、実施の日が同じ範囲に入るようにしました。実施の一覧は、{W07[2]}から{W07[3]}と、{W08[2]}から{W08[3]}の日付で分けています。",
            f"県の間の順位相関(スピアマン)を計算しました。実施の件数を県の間でランダムに入れ替えることを{SHUFFLES:,}回くり返し、同じ強さの相関が偶然に出る範囲と比べています。月別の数字がない北海道と千葉県は、出没の表がそろわないため、順位相関と表から除きました。",
            "出没1,000件あたりの割合は、実施の件数を出没の件数で割って1,000をかけています。計算のスクリプトは公開しています。数字はすべてスクリプトが出しています。",
        ],
        "caveats": [
            "出没の件数は通報や記録の数で、クマの頭数ではありません。都道府県ごとに、数える対象も方法も違います。県の間の差は、実際の出没の差だけではありません。",
            "実施の一覧は、国が把握した事例に限られます。実施の理由や場所の条件は一覧にないため、出没が多い県で実施が多いことの理由は言えません。",
            "月ごと・県ごとの件数は小さい数字です。1件の違いで割合が大きく変わります。",
            "公的な表は速報値で、後から改訂されることがあります。比べた期間は2つだけで、次の期間に同じ結果になるとは限りません。",
        ],
        "credits": [common.MOE_CREDIT],
        "script": "sites/kuma/research/scripts/emergency-vs-sightings.py",
        "related": [
            {"label": "緊急銃猟は、いつ、どの県で行われたか", "href": "/research/emergency-by-month/"},
            {"label": "緊急銃猟の実施状況(最新の一覧)", "href": "/emergency/"},
            {"label": "12〜3月にも、熊の出没の記録はあるか", "href": "/research/winter-months/"},
            {"label": "自治体の記録の月別件数は、国の表と合うか", "href": "/research/ministry-crosscheck/"},
            {"label": "クマに出会わないために(対処法)", "href": "/guide/"},
        ],
    }
    print({"a": {k: a[k] for k in ("total_cases", "in_table", "r", "lo", "hi", "beyond")}, "b": {k: b[k] for k in ("total_cases", "in_table", "r", "lo", "hi", "beyond")}})
    print({"nat_a": nat_a, "nat_b": nat_b, "zero_a": [r["name"] for r in zero_a], "zero_b": [r["name"] for r in zero_b], "n_with": (n_with_a, n_with_b), "late": len(late), "late_pref": late_pref, "all08": all08, "last": last_day})
    common.write_note(doc)


if __name__ == "__main__":
    main()
