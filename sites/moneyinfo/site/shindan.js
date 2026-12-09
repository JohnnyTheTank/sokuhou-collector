// 家計診断: 入力はこの画面の中で計算するだけで、保存も送信もしない。
export function diagnose({ income, fixed, variable, yearly = 0, savings, goal = 0 }) {
  const spending = fixed + variable + Math.ceil(yearly / 12);
  const left = income - spending;
  const months = spending > 0 ? Math.floor(savings / spending) : null;
  const gap = Math.max(0, goal - Math.max(0, left));
  const next = [];
  if (left < 0) next.push('household');
  if (months !== null && months < 6) next.push('reserve');
  if (goal >= 200000) next.push('passive');
  if (goal * 12 >= 1000000 && savings >= 10000000) next.push('assets');
  if (gap > 0) next.push('side', 'tax');
  if (!next.length) next.push('annual', 'side');
  return { spending, left, months, gap, yearlyGap: gap * 12, next };
}

export const NEXT = {
  household: ['basics-household.html', '毎月の支出を固定費と変動費に分けて見直す'],
  reserve: ['tools.html#savings', '生活費の予備を、毎月いくら積むか計算する'],
  side: ['case-hobby-side-income.html', '月に数万円を足す副業の方法を、働く時間で比べる'],
  passive: ['case-passive-income-500k.html', '配当や家賃の収入を目標にするときの元本を調べる'],
  assets: ['case-income-plus-1million.html', '貯蓄がある場合に年100万円を増やす組み立てを読む'],
  tax: ['case-side-job-tax-return.html', '副業の確定申告がいくらから必要かを調べる'],
  annual: ['tools.html#annual', '年ごとの積立計画表を作る'],
};

function start(form, output) {
  const yen = value => `${new Intl.NumberFormat('ja-JP').format(value)}円`;
  const element = (tag, content) => {
    const node = document.createElement(tag);
    node.textContent = content;
    return node;
  };
  const read = name => {
    const raw = form.elements[name].value;
    return raw === '' ? 0 : Math.max(0, Math.floor(Number(raw)) || 0);
  };
  form.addEventListener('submit', event => {
    event.preventDefault();
    const values = {};
    for (const name of ['income', 'fixed', 'variable', 'yearly', 'savings', 'goal']) values[name] = read(name);
    const r = diagnose(values);
    const list = document.createElement('dl');
    const row = (label, value) => list.append(element('dt', label), element('dd', value));
    row('毎月の支出（年払いを月割りにした額を含む）', yen(r.spending));
    row('毎月の残り', r.left < 0 ? `${yen(-r.left)}の不足` : yen(r.left));
    row('貯蓄で支出をまかなえる月数', r.months === null ? '支出を入力すると表示します' : `約${r.months}か月`);
    if (values.goal) row('増やしたい額との差', r.gap ? `月${yen(r.gap)}（年${yen(r.yearlyGap)}）` : '今の残りで届きます');
    const links = document.createElement('ul');
    for (const key of r.next) {
      const [href, label] = NEXT[key];
      const item = document.createElement('li');
      const a = element('a', label);
      a.href = href;
      item.append(a);
      links.append(item);
    }
    output.replaceChildren(element('h2', '診断の結果'), list, element('h3', '次にすること'), links);
  });
}

if (typeof document !== 'undefined') {
  const form = document.querySelector('#shindan-form');
  if (form) start(form, document.querySelector('#shindan-result'));
}
