#!/usr/bin/env python3
"""2026-12-07: Nenga Square 42%OFF ended 12/6 23:59 -> 38%OFF (to 12/9 23:59; official top page and price table read 12/7).
Aisatsu-dot-com 30%OFF ended 12/6 24:00 (no successor known) -> normal price.
Safe to run twice."""
import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import apply_deadline_20261202 as b

b.TODAY = "2026-12-07"
HERE = b.HERE
SLUG = "trend-nengajo-hayawari"
NEW_ROW = ("表の中で総額が最も低いのは、7日の昼まで使えるしまうまプリントの6,660円（投函代行なら6,330円）です。"
           "昼を過ぎると使えなくなるので、ここで決めるなら午前のうちに済ませましょう。"
           "9日まで使える年賀状スクエアは6,961円で301円高いものの、宛名印刷が会員なら無料です。")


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
        ("いま使える割引で締切が早いのは、年賀状スクエアの42％OFF（12月6日の23時59分まで）です。44％OFFは12月1日、43％OFFは12月3日の23時59分で終了しました。Rakpoの54％OFFは12月1日の午前2時で終了しました。挨拶状ドットコムの30％OFFは12月6日（日）24:00、しまうまプリントの10％OFFは12月7日（月）12:59まで使えます（2026年12月1日確認）。",
         "いま使える割引で締切が早いのは、しまうまプリントの10％OFF（12月7日（月）12:59まで。12月1日確認）です。年賀状スクエアは、42％OFFが12月6日で終わり、12月7日から38％OFF（12月9日の23時59分まで）に切り替わりました。挨拶状ドットコムの30％OFFは12月6日で終了し、その後の割引は確認できていません。Rakpoの54％OFFも12月1日の午前2時で終了しました。"),
        ("年賀状スクエアは2026年12月4日、しまうまプリントと挨拶状ドットコムは12月1日の朝、",
         "年賀状スクエアは2026年12月7日、しまうまプリントは12月1日の朝、"),
        ("Rakpoの54％OFFは12月1日の午前2時で締め切られ、その後の割引は確認できていません。",
         "Rakpoの54％OFFは12月1日の午前2時で締め切られ、挨拶状ドットコムの30％OFFも12月6日で終わりました。どちらも、その後の割引は確認できていません。"),
        ("印刷料金42％OFF", "印刷料金38％OFF（12月7日から。42％OFFは12月6日で終了）"),
        ("12月6日（日）23:59", "12月9日（水）23:59"),
        ("印刷料金30％OFF", "印刷料金30％OFF（終了。その後の割引は未確認）"),
        ("12月6日（日）24:00", "12月6日（日）24:00に終了"),
        ("11月30日から12月4日に確認した早割の価格で、各社の締切を過ぎるとこの金額にはなりません。",
         "11月30日から12月7日に確認した価格で、各社の締切を過ぎるとこの金額にはなりません。挨拶状ドットコムは早割が終わったため、通常価格です。"),
        ("年賀状スクエア（12月6日まで）", "年賀状スクエア（12月9日まで）"),
        ("4,126円", "4,411円"),
        ("6,676円", "6,961円"),
        ("挨拶状ドットコム（12月6日まで）", "挨拶状ドットコム（早割終了・通常価格）"),
        ("5,159円", "7,370円"),
        ("8,798円", "11,009円"),
        ("和風や写真入りのデザインは30枚で5,185円", "和風や写真入りのデザインは30枚で5,542円"),
        ("総額は8,468円です", "総額は10,679円です"),
        ("42％OFFや30％OFFという数字", "38％OFFや10％OFFという数字"),
        ("年賀状スクエアは12月6日の23時59分、挨拶状ドットコムは6日、しまうまプリントは7日の12:59、郵便局のプリントサービスは9日までです",
         "しまうまプリントは7日の12:59、年賀状スクエアは9日の23時59分、郵便局のプリントサービスは9日までです（挨拶状ドットコムは6日で終了）"),
        ("年賀状スクエアが2026年12月4日、しまうまプリントと挨拶状ドットコムが12月1日、",
         "年賀状スクエアが2026年12月7日、しまうまプリントが12月1日、"),
        ("企業の料金ページ（2026年12月4日・12月1日・11月17日確認）", "企業の料金ページ（2026年12月7日・12月1日・11月17日確認）"),
    ], {
        "data_basis": "2026年12月7日現在",
        "title": "年賀状印刷の早割はまだ間に合う！12月9日まで使える割引も",
        "h1": "年賀状印刷の早割はまだ間に合う！12月9日まで使える割引も",
        "top_lead": "年賀状の早割は、しまうまプリント10％OFFが12月7日12:59まで、年賀状スクエア38％OFFと郵便局の10％OFFが12月9日まで。",
        "description": "年賀状印刷の早割は、年賀状スクエア38％OFFが12月9日、しまうまプリント10％OFFが12月7日昼まで。終了した会社と、30枚の総額も表で比べられます。",
        "answer": "年賀状印刷の早割は、まだ間に合います。しまうまプリントの10％OFFは12月7日の昼まで、年賀状スクエアの38％OFFと郵便局の10％OFFは12月9日までです。挨拶状ドットコムの30％OFFは12月6日で終了しました。",
        "todo": {"deadline": "2026-12-09", "badge": "スクエアは9日まで",
                 "title": "年賀状の早割、締切の早い順に確かめる",
                 "text": "しまうまプリントの10％OFFは12月7日の昼まで。年賀状スクエアの38％OFFと郵便局の10％OFFは12月9日までです。"},
    })
    # sanity: nothing of the ended offers is left as current
    path, d = b.load(SLUG)
    s = b.json.dumps(d, ensure_ascii=False)
    for bad in ("42％OFF（12月6日", "6,676", "8,798", "4,126"):
        assert bad not in s, bad


def sim():
    p = os.path.join(HERE, "nengajo_sim", "nengajo-sim.js")
    s = open(p, encoding="utf-8").read()
    if "SQUARE_SALE38" in s:
        print("skip sim js"); return
    s = s.replace("  var SQUARE_SALE42 = [",
        "  var SQUARE_SALE38 = [3738, 4067, 4411, 4775, 5045, 5659, 6007, 6230, 6472, 6804, 7294, 7712, 8213, 8498, 8784, 9068, 9292, 9518, 9750, 10172];   // お買い得定番、12/9 23:59 まで(公式の料金表で2026-12-07に確認)\n  var SQUARE_SALE42 = [", 1)
    s = s.replace('square: { until: at("2026-12-07T00:00:00"), label: "12月6日(日)23:59", rate: "42%OFF" }',
                  'square: { until: at("2026-12-10T00:00:00"), label: "12月9日(水)23:59", rate: "38%OFF" }')
    s = s.replace('var sq42 = now >= at("2026-12-04T00:00:00");', 'var sq38 = now >= at("2026-12-07T00:00:00");\n    var sq42 = now >= at("2026-12-04T00:00:00");')
    s = s.replace("sqPrint = (sq42 ? SQUARE_SALE42 : sq43 ? SQUARE_SALE43 : SQUARE_SALE44)[i]", "sqPrint = (sq38 ? SQUARE_SALE38 : sq42 ? SQUARE_SALE42 : sq43 ? SQUARE_SALE43 : SQUARE_SALE44)[i]")
    s = s.replace('sqRow.saleLabel = sq42 ? CURRENT.square.label : sq43 ? "12月3日(木)23:59" : "12月1日(火)23:59"; sqRow.saleRate = sq42 ? CURRENT.square.rate : sq43 ? "43%OFF" : "44%OFF";',
                  'sqRow.saleLabel = sq38 ? CURRENT.square.label : sq42 ? "12月6日(日)23:59" : sq43 ? "12月3日(木)23:59" : "12月1日(火)23:59"; sqRow.saleRate = sq38 ? CURRENT.square.rate : sq42 ? "42%OFF" : sq43 ? "43%OFF" : "44%OFF";')
    assert "sq38 ? CURRENT" in s and '"12月9日(水)23:59", rate: "38%OFF"' in s and "sq38 ? SQUARE_SALE38" in s
    open(p, "w", encoding="utf-8", newline="").write(s)
    h = os.path.join(HERE, "nengajo_sim", "nengajo-sim.html")
    t = open(h, encoding="utf-8").read()
    t2 = t.replace("確認日 年賀状スクエアは2026年12月4日", "確認日 年賀状スクエアは2026年12月7日")
    open(h, "w", encoding="utf-8", newline="").write(t2)
    print("changed sim")


if __name__ == "__main__":
    article()
    sim()
