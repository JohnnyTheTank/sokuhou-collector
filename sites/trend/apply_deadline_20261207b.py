#!/usr/bin/env python3
"""2026-12-07 13:00: Shimauma 10%OFF ended 12/7 12:59 -> 8%OFF (12/7 13:00 - 12/14 12:59; official notice and price table read 12/7).
30 sheets, print finish: 3,840 yen (official table). Safe to run twice."""
import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import apply_deadline_20261202 as b

b.TODAY = "2026-12-07"
HERE = b.HERE
SLUG = "trend-nengajo-hayawari"
NEW_ROW = ("表の中で総額が最も低いのは、12月14日の昼まで使えるしまうまプリントの6,720円（投函代行なら6,390円）です。"
           "9日まで使える年賀状スクエアは6,961円で241円高いものの、宛名印刷が会員なら無料です。")


def rewrite_lowest():
    path, d = b.load(SLUG)
    before = b.json.dumps(d, ensure_ascii=False)
    n = 0
    for sec in d["sections"]:
        ps = sec.get("paras")
        if ps:
            for i, p in enumerate(ps):
                if p.startswith("表の中で総額が最も低いのは"):
                    ps[i] = NEW_ROW
                    n += 1
    assert n == 1 or NEW_ROW in before, n
    b.save(path, d, before)


def article():
    rewrite_lowest()
    b.edit(SLUG, [
        ("いま使える割引で締切が早いのは、しまうまプリントの10％OFF（12月7日（月）12:59まで。12月1日確認）です。年賀状スクエアは、42％OFFが12月6日で終わり、12月7日から38％OFF（12月9日の23時59分まで）に切り替わりました。",
         "いま使える割引で締切が早いのは、年賀状スクエアの38％OFF（12月9日の23時59分まで）です。年賀状スクエアは、42％OFFが12月6日で終わり、12月7日から38％OFFに切り替わりました。しまうまプリントは、10％OFFが12月7日の昼で終わり、13時から8％OFF（12月14日（月）12:59まで）に変わりました。"),
        ("年賀状スクエアは2026年12月7日、しまうまプリントは12月1日の朝、", "年賀状スクエアとしまうまプリントは2026年12月7日、"),
        ("プリント料金10％OFF", "プリント料金8％OFF（10％OFFは12月7日の昼で終了）"),
        ("12月7日（月）12:59", "12月14日（月）12:59"),
        ("しまうまプリント（12月7日昼まで）", "しまうまプリント（12月14日昼まで）"),
        ("3,780円", "3,840円"),
        ("6,660円", "6,720円"),
        ("総額6,330円です", "総額6,390円です"),
        ("しまうまプリントは7日の12:59、年賀状スクエアは9日の23時59分、郵便局のプリントサービスは9日までです（挨拶状ドットコムは6日で終了）",
         "年賀状スクエアは9日の23時59分、郵便局のプリントサービスは9日まで、しまうまプリントは14日の12:59です（挨拶状ドットコムは6日で終了）"),
        ("しまうまプリントが12月1日、", "しまうまプリントが12月7日、"),
    ], {
        "top_lead": "年賀状の早割は、年賀状スクエア38％OFFと郵便局の10％OFFが12月9日まで、しまうまプリント8％OFFが12月14日12:59まで。",
        "description": "年賀状印刷の早割は、年賀状スクエア38％OFFが12月9日、しまうまプリント8％OFFが12月14日昼まで。終了した会社と、30枚の総額も表で比べられます。",
        "answer": "年賀状印刷の早割は、まだ間に合います。年賀状スクエアの38％OFFと郵便局の10％OFFは12月9日まで、しまうまプリントの8％OFFは12月14日の昼までです。しまうまプリントの10％OFFは12月7日の昼で、挨拶状ドットコムの30％OFFは12月6日で終わりました。",
        "todo": {"deadline": "2026-12-09", "badge": "スクエアは9日まで",
                 "title": "年賀状の早割、締切の早い順に確かめる",
                 "text": "年賀状スクエアの38％OFFと郵便局の10％OFFは12月9日まで。しまうまプリントの8％OFFは12月14日の昼までです。"},
    })
    path, d = b.load(SLUG)
    s = b.json.dumps(d, ensure_ascii=False)
    for bad in ("6,660", "6,330", "3,780", "10％OFF（12月7日", "7日の12:59"):
        assert bad not in s, bad


def sim():
    p = os.path.join(HERE, "nengajo_sim", "nengajo-sim.js")
    s = open(p, encoding="utf-8").read()
    if "sm8" in s:
        print("skip sim js"); return
    s = s.replace('shimauma: { until: at("2026-12-07T13:00:00"), label: "12月7日(月)12:59", rate: "10%OFF" },',
                  'shimauma: { until: at("2026-12-14T13:00:00"), label: "12月14日(月)12:59", rate: "8%OFF" },')
    s = s.replace('    else if (smNow) unit = Math.floor(unit * 90 / 100);',
                  '    var sm8 = now >= at("2026-12-07T13:00:00");   // 10%OFF は 12/7 12:59 まで、8%OFF は 12/7 13:00〜12/14 12:59(公式の価格表 2026-12-07。30枚 128円/枚)\n    else if (smNow) unit = Math.floor(unit * (sm8 ? 92 : 90) / 100);')
    s = s.replace('if (smNow) { smRow.saleLabel = CURRENT.shimauma.label; smRow.saleRate = CURRENT.shimauma.rate; }',
                  'if (smNow) { smRow.saleLabel = sm8 ? CURRENT.shimauma.label : "12月7日(月)12:59"; smRow.saleRate = sm8 ? CURRENT.shimauma.rate : "10%OFF"; }')
    assert "sm8 ? 92" in s and "sm8 ? CURRENT" in s and '"12月14日(月)12:59"' in s
    open(p, "w", encoding="utf-8", newline="").write(s)
    h = os.path.join(HERE, "nengajo_sim", "nengajo-sim.html")
    t = open(h, encoding="utf-8").read()
    t2 = t.replace("確認日 年賀状スクエアは2026年12月7日、しまうまプリント・挨拶状ドットコムは2026年12月1日",
                   "確認日 年賀状スクエアとしまうまプリントは2026年12月7日、挨拶状ドットコムは2026年12月1日")
    assert t2 != t or "しまうまプリントは2026年12月7日" in t or "とし" in t
    open(h, "w", encoding="utf-8", newline="").write(t2)
    print("changed sim")


if __name__ == "__main__":
    article()
    sim()
