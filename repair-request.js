// 修理の申し込みフォーム（/repair/request/）。受付のしくみ（data-api）に送る。
// お名前・連絡先は解析に送らない。数えるのは送れた回数（generate_lead）と機種・都道府県だけ。
(function(){
  var f = document.getElementById("rq");
  if (!f) return;
  var api = f.getAttribute("data-api"), msg = document.getElementById("rq-msg");
  f.addEventListener("submit", function(e){
    e.preventDefault();
    if (!api) { msg.textContent = "受付の準備中です。"; return; }
    var bad = f.querySelector(":invalid");
    if (bad) { msg.textContent = "入っていない必須の項目があります。"; bad.focus(); return; }
    var p = new URLSearchParams(new FormData(f)); p.set("kind", "repair"); p.set("page", location.pathname);
    var btn = f.querySelector("button"); btn.disabled = true; msg.textContent = "送っています…";
    fetch(api, { method: "POST", body: p }).then(function(r){ return r.json(); }).then(function(r){
      if (r && r.ok) {
        f.innerHTML = '<div class="note"><b>受け付けました（受付番号 ' + String(r.id).replace(/[^\w]/g, "") + '）。</b><p>控えのメールをお送りしました。事業者からお返事が届いたら、メールでお知らせします。届かないときは、迷惑メールのフォルダもご確認ください。</p></div>';
        if (window.gtag) gtag("event", "generate_lead", { machine: p.get("machine"), pref: p.get("pref"), from: "repair_request" });
      } else { btn.disabled = false; msg.textContent = (r && r.error) || "送れませんでした。時間をおいてもう一度お試しください。"; }
    }).catch(function(){ btn.disabled = false; msg.textContent = "送れませんでした。時間をおいてもう一度お試しください。"; });
  });
})();
