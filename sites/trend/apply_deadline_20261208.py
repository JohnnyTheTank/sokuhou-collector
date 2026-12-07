#!/usr/bin/env python3
"""2026-12-08 morning: pages whose dates passed (Amazon Black Friday and the Kindle 99-yen plan ended 12/7, the Yakebitaiyama early
ticket 12/6, the last Square Enix title 12/7) and the Nozomi article (D54: every date from 12/25 to 1/5 is now on sale).
Only the passing of dates already written on each page is used; no new outside fact.  Safe to run twice."""
import glob
import json
import os

import apply_deadline_20261202 as b

b.TODAY = "2026-12-08"
BASIS = "2026年12月8日現在"
TITLES = {}


def retitle(slug, title):
    path, d = b.load(slug)
    if d["h1"] != title:
        TITLES[d["h1"]] = title
    return {"title": title, "h1": title}


def drop_todo(slug):
    path, d = b.load(slug)
    before = json.dumps(d, ensure_ascii=False)
    if d.pop("todo", None) is not None:
        b.save(path, d, before)


def amazon():
    s = "trend-amazon-blackfriday-nittei"
    f = retitle(s, "Amazonブラックフライデー2026は12月7日で終了！注文した物の返品期限とポイントを見る")
    lead = "Amazonのブラックフライデー2026は、12月7日（月）23時59分で本セールが終わりました。"
    f.update({"top_lead": lead, "answer": lead + "先行セールは11月27日から29日まででした。",
              "description": lead + "注文した物は、届いたらすぐ中身と返品の期限を見ておきましょう。当日までの日程も表で残しています。",
              "data_basis": BASIS})
    b.edit(s, [
        ("期限は12月7日23時59分まで。買う物が決まっている場合は、本セールの価格を確認しましょう。",
         "本セールは12月7日23時59分で終了しました。注文した物は、届いたら中身と返品の期限を見ておきましょう。"),
        ("この表で確認できるのは、2つのセールの期間が重ならないということです。楽天は終了したので、いま比べる相手はAmazonの本セールです。",
         "この表で分かるのは、2つのセールの期間が重ならなかったということです。どちらも終了しました。"),
        ("今日からできること", "終わったあとにやること"),
        ("<ol><li>カレンダーに、本セールの終了（12月7日23時59分）を入れます。ポイントアップキャンペーンの対象期間も12月7日までです。</li><li>欲しい物を「今注文する物」と「価格をもう少し見る物」に仕分けします。急ぎの物から判断しましょう。</li><li>Apple製品はポイントアップの対象外なので、ポイント込みで比べる候補から外します。</li><li>表示されているセール価格が、ふだんの価格と比べて安いのかを見比べます。比べ方は、11月11日公開の「ブラックフライデー前にやること」の記事で紹介しています。</li><li>購入の前に、Amazonの公式ページで日程をもう一度確認します。</li></ol>",
         "<ol><li>注文履歴を開いて、まだ届いていない物の予定日を調べます。</li><li>届いた物は早めに開けて、色やサイズ、付属品をそろっているか調べます。</li><li>合わなかった物は、注文履歴の画面で返品の期限を見てから手続きします。</li><li>ポイントアップに申し込んだ人は、ポイントの画面で付与の予定を調べます。</li><li>クリスマス用の品は、12月24日までに届くかを今日のうちに調べます。</li></ol>"),
    ], f)
    drop_todo(s)


def kindle():
    s = "trend-kindle-yomihodai-campaign"
    f = retitle(s, "Kindle読み放題の3か月99円は12/7で終了。いま始める前に見る条件と解約の手順")
    lead = "Kindle読み放題の3か月99円は、12月7日（月）で申し込みが終わりました。"
    text = lead + "いまから始める人は、自分の画面に出る料金と期間を見てから決めましょう。"
    f.update({"top_lead": lead, "answer": text, "description": text + "99円で申し込んだ人の更新日の目安と、解約の手順も載せています。",
              "data_basis": BASIS})
    b.edit(s, [
        ("最初の数か月が割安になる特別プランは、12月7日（月）23時59分までの申し込みが対象です。",
         "3か月99円の特別プランは、12月7日（月）23時59分で申し込みが終わりました。"),
        ("やることは2つ。自分のアカウントでログインして画面に出るプランと料金を読み、申し込むなら次の請求日をその場でカレンダーに入れましょう。3か月99円の申し込みは12月7日（月）が最終日です。",
         "いまから始める人は、ログインして画面に出るプランと料金を読むのが先です。99円で申し込み済みの人は、次の請求日をカレンダーに入れておきましょう。"),
        ("締切はいつ？何がお得になる？", "3か月99円はどんなプランだった？"),
        ("今回はブラックフライデーに合わせた特別プランです。11月29日（日）から数えると、締切の12月7日まではあと8日。",
         "ブラックフライデーに合わせた期間限定のプランで、締切は12月7日（月）でした。"),
        ("特別プランは対象者限定です。案内が出ていないアカウントでは、締切前でも同じ条件で申し込めません。",
         "特別プランは対象者限定でした。いま画面に出る条件も、アカウントによって違います。"),
        ("<h3>12月7日は「申し込みの締切」</h3>", "<h3>12月7日は「申し込みの締切」だった</h3>"),
        ("割安で読める期間がこの日で終わる、という意味ではありません。期間は申し込んだプランによって変わります。",
         "割安で読める期間がこの日で終わった、という意味ではありません。申し込み済みの人の期間は、選んだプランによって変わります。"),
        ("<li><strong>迷っている方は、今日（12月7日）のうちに結論を出す。</strong> 締切の時刻に慌てずに済みます。</li>",
         "<li><strong>99円で申し込んだ方は、会員情報の画面で請求日を見る。</strong> 続けないなら、その日より前に解約します。</li>"),
    ], f)
    drop_todo(s)


def ski():
    s = "trend-ski-lift-ticket-2026"
    f = retitle(s, "スキー場のリフト券は今季も値上げ傾向！早割が終わった今の買い方")
    lead = "今季のリフト券は値上げ傾向。焼額山の早割1日券も12月6日で販売が終わりました。"
    text = "今季のリフト券は、白馬の八方尾根で大人1日券が9,800円。早割は焼額山の1日券も12月6日で終わりました。焼額山は12月11日からのネット前売りが次の選択肢です。"
    f.update({"top_lead": lead, "answer": text, "description": text, "data_basis": BASIS})
    b.edit(s, [
        ("11月30日締切の早割は終わりましたが、焼額山の早割1日券は12月6日まで買えます。",
         "11月30日締切の早割に続いて、焼額山の早割1日券も12月6日で販売が終わりました。"),
        ("早割1日券（6,500円）は12月6日まで。", "早割1日券（6,500円）の販売は12月6日で終了しました。"),
        ("八方尾根は11月22日に今季のオープンを迎えています。表の早割のうち、いま期限が残っているのは焼額山の1日券です。",
         "八方尾根は11月22日に今季のオープンを迎えています。表の早割は、焼額山の1日券を含めてすべて終了しました。"),
        ("滑る日が少ないなら、早割1日券を必要な枚数だけ買うほうが安く済みます。",
         "早割1日券を12月6日までに買った人は、滑る日が少なければその券のほうが安く済みます。買っていない人は、ネット前売りの値段で比べましょう。"),
        ("焼額山の早割1日券の期限は12月6日です。", "焼額山の早割1日券の期限は12月6日でした。"),
        ("<li><strong>焼額山へ行くなら、早割1日券を12月6日までに買う。</strong> 使えるのは12月7日からです。</li>",
         "<li><strong>焼額山へ行くなら、12月11日からのネット前売りを見る。</strong> 窓口の1日券より1,000円安い案内です。</li>"),
    ], f)
    path, d = b.load(s)
    before = json.dumps(d, ensure_ascii=False)
    for sec in d["sections"]:
        for row in sec.get("table", {}).get("rows", []):
            if row[0] == "焼額山 早割リフト1日券" and row[2] == "2026年12月6日":
                row[2] = "2026年12月6日で終了"
    b.save(path, d, before)


def square():
    s = "trend-square-enix-blackfriday-part2"
    f = retitle(s, "スクエニのセールPart2は終了。パラノマサイトの分も12月7日で締切")
    lead = "スクエニのセールPart2は、最後まで残ったSwitch版のパラノマサイトも12月7日で終わりました。"
    text = "スクエニの「BLACK FRIDAY SALE Part 2」は11月30日まで、Switch版の「パラノマサイト」だけは12月7日まででした。どちらも終了しています。"
    f.update({"top_lead": lead, "answer": text, "description": text + "いま買う場合の見方もまとめています。", "data_basis": BASIS})
    b.edit(s, [
        ("Switch版の「パラノマサイト FILE 23 本所七不思議」は12月7日23時59分頃までと発表されています。いまの価格は、各ストアのページで確かめましょう。",
         "Switch版の「パラノマサイト FILE 23 本所七不思議」は12月7日23時59分頃まででした。いまの価格は、各ストアのページで確かめましょう。"),
        ("Switch版の「パラノマサイト」は12月7日23時59分頃までです", "Switch版の「パラノマサイト」も12月7日23時59分頃で終了しました"),
        ("表のうち、これから間に合うと発表されているのは12月7日の行です。", "表の締切は、12月7日の行も含めてすべて過ぎました。"),
        ("<li>欲しいタイトルが12月7日までの対象かを確認する</li>", "<li>欲しいタイトルのいまの価格を各ストアで調べる</li>"),
    ], f)
    path, d = b.load(s)
    before = json.dumps(d, ensure_ascii=False)
    for sec in d["sections"]:
        for row in sec.get("table", {}).get("rows", []):
            if row[1] == "2026年12月7日23時59分頃":
                row[1] = "2026年12月7日23時59分頃（終了）"
    b.save(path, d, before)


def toy():
    s = "trend-christmas-toy-2026"
    b.edit(s, [
        ("Amazonのブラックフライデー本セールは12月7日の夜まで開かれます。",
         "12月13日（日）ごろまでに注文を済ませると、24日まで11日の余裕が残ります。"),
        ("12月24日（木）に渡すなら、12月7日（月）までに注文すると17日の余裕が残ります。",
         "12月24日（木）に渡すなら、12月13日（日）までに注文すると11日の余裕が残ります。"),
        ("<li><strong>12月7日までに注文する候補を決める。</strong> 届く日の表示を読んでから確定させます。</li>",
         "<li><strong>12月13日までに注文を済ませる。</strong> 届く日の表示を読んでから確定させます。</li>"),
    ], {"description": "クリスマスのおもちゃ選びは、対象年齢の表示で候補を絞り、早めに注文するのが失敗しにくい進め方です。12月13日までの注文を目安に、年齢別の選び方をまとめました。",
        "todo": {"deadline": "2026-12-13", "badge": "注文の目安は13日", "title": "おもちゃは12月13日までに注文する",
                 "text": "24日まで11日の余裕が残ります。子どもの年齢と欲しい物を書き出し、届く日を見て注文を。"},
        "data_basis": BASIS})


def nozomi():
    s = "trend-nozomi-zensekishitei"
    f = retitle(s, "12月25日〜1月5日ののぞみは自由席なし！指定席は全日が発売ずみ、取れないときの探し方")
    text = "12月25日から1月5日の「のぞみ」は自由席がありません。指定席は12月5日で全日分が発売ずみなので、まだの人は今日のうちに空席を探しましょう。"
    f.update({"top_lead": text, "answer": text, "description": text + "満席のときの探し方と、自由席の券しかない場合の扱いもまとめました。",
              "data_basis": BASIS})
    b.edit(s, [
        ("指定席の発売は、乗る日の1か月前の同じ日の10時", "指定席は12月5日に全日分の発売が始まっている（発売は乗る日の1か月前の10時）"),
        ("指定席はいつから買える？", "指定席はいつから？もう全部出ている"),
        ("たとえば12月28日に帰省して1月3日に戻るなら、行きの指定席は11月28日に発売ずみで、帰りの発売は12月3日です。往復の指定席を同じ朝にそろえることはできないので、帰りの分は5日後にもう一度取りにいくことになります。行きが取れて気が緩むと忘れがちなところです。",
         "たとえば12月28日に帰省して1月3日に戻る場合、行きは11月28日、帰りは12月3日に発売が始まりました。12月8日の時点では、どちらもすぐ申し込めます。行きだけ取って帰りを忘れている人は、今日そろえてしまいましょう。"),
        ("<li>それぞれの発売日を、上の表でカレンダーに入れる</li>", "<li>行きと帰りの指定席が両方取れているかを見る</li>"),
        ("<li>発売ずみの日に乗る方は、今日のうちに空席を調べる</li>", "<li>まだの分は、今日のうちに空席を調べて申し込む</li>"),
        ("年末の移動は、席が取れた時点でひと安心。発売日の朝10時を逃さないように、アラームも仕掛けておきましょう。",
         "年末の移動は、席が取れた時点でひと安心。希望の列車が満席でも、出発の日が近づくと予定を変える人もいるので、何度か見直してみましょう。"),
    ], f)
    path, d = b.load(s)
    before = json.dumps(d, ensure_ascii=False)
    sold = {"12月31日（木）・1月1日（金）": "12月1日（火）発売ずみ", "1月3日（日）": "12月3日（木）発売ずみ", "1月5日（火）": "12月5日（土）発売ずみ"}
    for sec in d["sections"]:
        for row in sec.get("table", {}).get("rows", []):
            if row[0] in sold:
                row[1] = sold[row[0]]
    b.save(path, d, before)


def related_texts():
    """Other pages show these articles' headings as link words: keep them the same."""
    for path in glob.glob(os.path.join(b.CONTENT, "*.json")):
        with open(path, encoding="utf-8") as fh:
            d = json.load(fh)
        before = json.dumps(d, ensure_ascii=False)
        for x in d.get("related", []):
            if x.get("text") in TITLES:
                x["text"] = TITLES[x["text"]]
        if json.dumps(d, ensure_ascii=False) != before:
            with open(path, "w", encoding="utf-8", newline="") as fh:
                fh.write(json.dumps(d, ensure_ascii=False, indent=1) + "\n")


if __name__ == "__main__":
    for fn in (amazon, kindle, ski, square, toy, nozomi, related_texts):
        fn()
