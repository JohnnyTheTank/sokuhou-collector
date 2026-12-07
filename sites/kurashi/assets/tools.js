// Day counts and the print button. The build already wrote the right numbers for the day it ran; this corrects them to the reader's own day (Japan time).
(function () {
  "use strict";
  var f = new Intl.DateTimeFormat("en-CA", { timeZone: "Asia/Tokyo", year: "numeric", month: "2-digit", day: "2-digit" });
  var p = f.format(new Date()).split("-");
  var y = +p[0], m = +p[1], d = +p[2];
  var base = Date.UTC(y, m - 1, d);
  function diff(iso) {
    var a = iso.split("-");
    return Math.round((Date.UTC(+a[0], +a[1] - 1, +a[2]) - base) / 86400000);
  }
  var nodes = document.querySelectorAll(".nd");
  for (var i = 0; i < nodes.length; i++) {
    var el = nodes[i], k = el.getAttribute("data-k"), t = null;
    if (k === "md") t = m + "月" + d + "日";
    else if (k === "ymd") t = y + "年" + m + "月" + d + "日";
    else {
      var n = diff(el.getAttribute("data-d"));
      if (k === "rel") t = n > 0 ? n + "日後" : n === 0 ? "今日" : (el.getAttribute("data-p") || "過ぎた");
      else if (n >= 0) t = String(k === "weeks" ? Math.floor(n / 7) : n);
    }
    if (t !== null) el.textContent = t;
  }
  var btn = document.querySelectorAll("[data-print]");
  for (var j = 0; j < btn.length; j++) {
    btn[j].hidden = false;
    btn[j].addEventListener("click", function () { window.print(); });
  }
})();
/* the last day of a procedure counted from a starting day.  value "days,first": first = 1 when the starting day is day 1 (family register), 0 when it is not counted */
(function () {
  var kind = document.getElementById("calc-kind"), day = document.getElementById("calc-date"), out = document.getElementById("calc-out");
  if (!kind || !day || !out) return;
  var W = "日月火水木金土";
  function add(x, n) { var y = new Date(x.getTime()); y.setUTCDate(y.getUTCDate() + n); return y; }
  function jp(x) { return x.getUTCFullYear() + "年" + (x.getUTCMonth() + 1) + "月" + x.getUTCDate() + "日(" + W.charAt(x.getUTCDay()) + ")"; }
  function show() {
    var m = /^(\d{4})-(\d{2})-(\d{2})$/.exec(day.value);
    if (!m) { out.textContent = "日付を入れると、最終日と曜日がここに出ます。"; return; }
    var start = new Date(Date.UTC(+m[1], +m[2] - 1, +m[3])), p = kind.value.split(","), n = +p[0], first = p[1] === "1";
    var last = add(start, first ? n - 1 : n);
    var text = "最終日は" + jp(last) + "です。";
    if (!first) text += "初日を数える扱いでも間に合うのは" + jp(add(start, n - 1)) + "です。";
    if (last.getUTCDay() === 0 || last.getUTCDay() === 6) text += "最終日は土日に当たるので、窓口の案内を確認してください。";
    out.textContent = text;
  }
  kind.addEventListener("change", show);
  day.addEventListener("input", show);
  day.addEventListener("change", show);
  show();
})();
