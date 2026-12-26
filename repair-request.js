// 修理の申し込みフォーム（/repair/request/）。受付のしくみ（data-api）に送る。
// 送る前に、条件に合う修理事業者をおすすめとして出し（2026-12-26 から、提携の了解がない公開窓口の事業者も含む）（最初からチェック）、選んだ事業者にまとめて問い合わせる（Nori 2026-12-25「スーモみたいに」）。
// おすすめを聞くときは機種・都道府県・市区町村だけを送る。お名前・連絡先は解析に送らない。
(function(){
  var f = document.getElementById("rq");
  if (!f) return;
  var api = f.getAttribute("data-api"), msg = document.getElementById("rq-msg");
  var btn = f.querySelector('button[type="submit"]'), box = document.getElementById("rq-pick");
  var shown = false, key = "";
  function esc(t){ return String(t == null ? "" : t).replace(/[&<>"']/g, function(c){ return {"&":"&amp;","<":"&lt;",">":"&gt;",'"':"&quot;","'":"&#39;"}[c]; }); }
  function val(n){ var e = f.elements[n]; return e ? String(e.value || "").trim() : ""; }
  function picks(){ return [].slice.call(box.querySelectorAll('input[name="pick"]:checked')).map(function(x){ return x.value; }); }
  function label(){
    if (!shown) { btn.textContent = "おすすめの事業者を見る"; return; }
    var n = picks().length;
    btn.textContent = n ? "選んだ" + n + "社にまとめて問い合わせる（無料）" : "お名前を伏せて相談する（無料）";
  }
  function render(list){
    shown = true;
    if (!list.length) {
      box.innerHTML = '<div class="note"><b>いま、この条件ですぐにご案内できる修理事業者はありません。</b><p>このまま送ると、運営者が条件に合いそうな修理事業者をさがして、お名前を伏せて相談します。</p></div>';
    } else {
      box.innerHTML = '<div class="rq-pick-head"><b>この事業者にも一緒に問い合わせませんか？</b><p class="muted">条件に合う事業者です。並びは順位ではありません。チェックを外すと送りません。どの事業者にも、お名前・ご連絡先は頼む先を決めるまで伝えません。</p></div>' +
        list.map(function(x){
          return '<label class="rq-co"><input type="checkbox" name="pick" value="' + esc(x.id) + '" checked><span><b>' + esc(x.name) + '</b>' +
            '<small>対応エリア：' + esc(x.area) + '</small><small>対応機種：' + esc(x.kinds) + '</small>' + (x.note ? '<small>' + esc(x.note) + '</small>' : '') + '</span></label>';
        }).join("");
      box.querySelectorAll('input[name="pick"]').forEach(function(c){ c.addEventListener("change", label); });
    }
    box.hidden = false; label(); msg.textContent = "";
    box.scrollIntoView({ behavior: "smooth", block: "start" });
    if (window.gtag) gtag("event", "repair_suggest", { n: list.length, machine: val("machine"), pref: val("pref") });
  }
  // 機械・場所を変えたら、おすすめを出し直す
  ["machine", "pref", "city"].forEach(function(n){ var e = f.elements[n]; if (e) e.addEventListener("change", function(){ if (shown && key !== val("machine") + "|" + val("pref") + "|" + val("city")) { shown = false; box.hidden = true; box.innerHTML = ""; label(); } }); });
  label();
  f.addEventListener("submit", function(e){
    e.preventDefault();
    if (!api) { msg.textContent = "受付の準備中です。"; return; }
    var bad = f.querySelector(":invalid");
    if (bad) { msg.textContent = "入っていない必須の項目があります。"; bad.focus(); return; }
    btn.disabled = true;
    if (!shown) {
      msg.textContent = "条件に合う事業者をさがしています…";
      key = val("machine") + "|" + val("pref") + "|" + val("city");
      var s = new URLSearchParams({ kind: "suggest", machine: val("machine"), pref: val("pref"), city: val("city") });
      fetch(api, { method: "POST", body: s }).then(function(r){ return r.json(); }).then(function(r){
        btn.disabled = false; render(r && r.ok ? r.list || [] : []);
      }).catch(function(){ btn.disabled = false; render([]); });
      return;
    }
    var p = new URLSearchParams(new FormData(f)); p.delete("pick"); p.set("picks", picks().join(","));
    p.set("kind", "repair"); p.set("page", location.pathname);
    msg.textContent = "送っています…";
    fetch(api, { method: "POST", body: p }).then(function(r){ return r.json(); }).then(function(r){
      if (r && r.ok) {
        var sent = (r.sent || []).map(esc).join("、");
        f.innerHTML = '<div class="note"><b>受け付けました（受付番号 ' + String(r.id).replace(/[^\w]/g, "") + '）。</b>' +
          (sent ? '<p>' + sent + ' に、お名前を伏せて問い合わせました。</p>' : '<p>運営者が条件に合いそうな事業者をさがして、お名前を伏せて相談します。</p>') +
          '<p>控えのメールをお送りしました。お返事が届いたら、メールでお知らせします。届かないときは、迷惑メールのフォルダもご確認ください。</p></div>';
        f.scrollIntoView({ block: "start" });
        if (window.gtag) gtag("event", "generate_lead", { machine: p.get("machine"), pref: p.get("pref"), n: (r.sent || []).length, from: "repair_request" });
      } else { btn.disabled = false; msg.textContent = (r && r.error) || "送れませんでした。時間をおいてもう一度お試しください。"; }
    }).catch(function(){ btn.disabled = false; msg.textContent = "送れませんでした。時間をおいてもう一度お試しください。"; });
  });
})();
