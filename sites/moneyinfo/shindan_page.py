"""家計診断のページ。入力はブラウザーの中だけで計算し(site/shindan.js)、結果から悩み別の記事へ案内する。広告は「結果の読み方」の終わりの家計簿の1か所だけ。"""
from case_articles import link_box, rakuten_search

SLUG = "kakei-shindan"
TITLE = "家計診断シミュレーション｜毎月の残りと増やしたい金額を計算"
DESCRIPTION = ("手取り収入と支出、貯蓄を入れると、毎月の残り、貯蓄で暮らせる月数、増やしたい金額との差を計算します。"
               "登録は不要で、入力内容は送信も保存もしません。")
FIELDS = (
    ("income", "毎月の手取り収入", True, "賞与は含めず、毎月入る額を入れます。"),
    ("fixed", "毎月の固定費", True, "家賃や住宅の返済、通信費、保険料、定期払いの合計です。"),
    ("variable", "毎月の変動費", True, "食費、日用品、交際費、趣味など、月によって変わる支出です。"),
    ("yearly", "年に数回の支出（年の合計）", False, "税金、車検、帰省、家電の買い替えなどです。"),
    ("savings", "今ある貯蓄", True, "すぐに引き出せる預金の合計です。"),
    ("goal", "毎月あといくら増やしたいか", False, "趣味や旅行など、使いみちが決まっていれば入れます。"),
)
WORRIES = (
    ("case-hobby-side-income.html", "趣味の費用に月5万円ほしい", "副業の方法を、必要な時間と手元に残る額で比べます。"),
    ("case-income-plus-1million.html", "貯蓄を使いながら年100万円増やしたい", "利回り、値下がり、固定費、副収入の順に組み立てます。"),
    ("case-passive-income-500k.html", "働かずに入る収入を目標にしたい", "月50万円に必要な元本と方法ごとの負担を調べます。"),
    ("case-side-job-tax-return.html", "副業を始めたら税金が気になる", "確定申告と住民税の申告が必要になる条件を整理します。"),
)


def main_html():
    rows = "".join(
        f'<div class="form-row"><label for="{name}">{label}' + ("" if required else '<span class="optional">任意</span>') + "</label>"
        f'<div class="input-unit"><input id="{name}" name="{name}" type="number" min="0" max="1000000000000" step="1" inputmode="numeric"'
        + (" required" if required else "") + f'><span>円</span></div><small>{hint}</small></div>'
        for name, label, required, hint in FIELDS)
    worries = "".join(f'<a class="hub-entry" href="{url}"><span class="entry-tag">悩みから読む</span><h3>{title}</h3><p>{lead}</p>'
                      '<span class="entry-more">読む <span aria-hidden="true">›</span></span></a>' for url, title, lead in WORRIES)
    return (
        '<main id="main" class="wrap tool-content"><nav class="breadcrumbs" aria-label="パンくず"><a href="index.html">トップ</a>'
        '<span aria-hidden="true">›</span><a href="tools-category.html">便利ツール</a><span aria-hidden="true">›</span><span>家計診断</span></nav>'
        '<header class="page-intro"><h1>家計診断シミュレーション</h1><p>手取り収入、支出、貯蓄を入れると、毎月いくら残るか、貯蓄で何か月暮らせるか、'
        '増やしたい金額にいくら届かないかが表示されます。入力内容はこの画面の中で計算し、送信も保存もしません。</p></header>'
        '<noscript><p class="no-script">計算にはJavaScriptが必要です。下の記事はそのまま読めます。</p></noscript>'
        '<div class="tool-layout"><form class="tool-form" id="shindan-form"><h2>今の家計を入力する</h2>' + rows +
        '<button class="button" type="submit">家計を診断する</button>'
        '<p class="form-note">年に数回の支出は12で割り、1円未満を切り上げて毎月の支出に足します。税や社会保険料は手取りから引かれている前提です。</p></form>'
        '<div class="result-box" id="shindan-result" aria-live="polite"><h2>診断の結果</h2><p>金額を入力して「家計を診断する」を押してください。</p></div></div>'
        '<section class="article-section"><h2>結果の読み方</h2><p>毎月の残りが赤字なら、収入を増やす前に固定費と年払いの支出を調べます。'
        '貯蓄で暮らせる月数が短いうちは、価格が下がることのある商品にお金を回さず、引き出せる預金を厚くします。</p>'
        '<p>増やしたい金額との差が出たら、節約で埋める分と、働いて増やす分に分けます。差が月に数万円なら副業の時間を、'
        '数十万円なら必要な元本を先に計算すると、手を付ける順番が決まります。</p>'
        + link_box('入力する金額がすぐに分からない場合は、1か月分を書き出してから、もう一度計算してください。紙の家計簿なら、固定費と変動費の欄が分かれたものを選ぶと入力に移せます。',
                   (rakuten_search("家計簿"),)) + '</section>'
        f'<section class="hub-section"><h2>悩み別に読む</h2><div class="hub-entries shindan-worries">{worries}</div></section></main>')
