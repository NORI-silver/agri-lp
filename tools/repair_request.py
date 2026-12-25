"""修理の申し込みフォーム（/repair/request/）と、メールのリンクを開くページ（/go/）。

Nori 2026-12-01「ペットと同じように、申し込みをうちのメールベースで送りつけようかなと思って。事業者が受ける場合のみ個人情報を共有する」
受付のしくみ（Apps Script）は非公開の agri-db の ops/repair-inbox/Code.gs。手順は agri-db の docs/repair-inbox.md。

API が空のあいだは「準備中」：フォームは送れず、noindex・サイトマップに入れず、ほかのページからリンクしない。
専用のGmailでデプロイしたら、API にウェブアプリのURL（https://script.google.com/macros/s/…/exec）を入れて build.py。
"""
import html
import os

API = ""  # 受付のしくみのURL。空なら準備中
LIVE = bool(API)
PATH = "repair/request/"

# Code.gs の MACHINES・POWERS・BOUGHT・VISITS・WHENS と同じ言葉にする（ちがうと受付で外れる）
MACHINES = ["草刈機・刈払機", "耕うん機・管理機", "トラクター", "コンバイン", "田植機", "乗用草刈機・ハンマーナイフモア", "チェーンソー", "発電機・ポンプ", "その他"]
POWERS = ["エンジン（ガソリン・混合）", "ディーゼル", "電動（コード）", "バッテリー", "わからない"]
BOUGHT = ["購入店に頼める", "購入店がわからない・閉店した", "他店で買った", "ネットで買った", "もらった・中古"]
VISITS = ["持ち込みできる", "出張で見てほしい", "引き取ってほしい", "どれでもよい"]
WHENS = ["なるべく早く", "2週間以内", "1か月以内", "時期は問わない"]
PREFS = "北海道 青森県 岩手県 宮城県 秋田県 山形県 福島県 茨城県 栃木県 群馬県 埼玉県 千葉県 東京都 神奈川県 新潟県 富山県 石川県 福井県 山梨県 長野県 岐阜県 静岡県 愛知県 三重県 滋賀県 京都府 大阪府 兵庫県 奈良県 和歌山県 鳥取県 島根県 岡山県 広島県 山口県 徳島県 香川県 愛媛県 高知県 福岡県 佐賀県 長崎県 熊本県 大分県 宮崎県 鹿児島県 沖縄県".split()

PAGE = dict(
    title="修理の相談を申し込む（無料）｜機械修理さがし",
    desc="草刈機・刈払機・農業機械の修理を、条件に合いそうな修理事業者に相談できます。お名前とご連絡先は、あなたが頼む事業者を決めるまで、どの事業者にもお伝えしません。",
    h1="修理の相談を申し込む",
    lead="機械と困りごとを送ると、条件に合いそうな修理事業者に、お名前・ご連絡先を伏せて相談します。お返事を見て、頼む先を選べます。",
)


def opts(items, ph="えらんでください"):
    return f'<option value="">{ph}</option>' + "".join(f"<option>{html.escape(x)}</option>" for x in items)


def radios(name, items):
    return '<div class="rq-choices">' + "".join(
        f'<label><input type="radio" name="{name}" value="{html.escape(x)}" required> {html.escape(x)}</label>' for x in items) + "</div>"


FLOW = '''<ol class="flow"><li><b>機械と困りごとを入れる</b><span>条件に合う事業者が出るので、問い合わせる先を選べます。お名前・ご連絡先は、まだ届きません。</span></li><li><b>事業者がお返事</b><span>受けられるか・持ち込みや出張・費用の目安がメールで届きます。</span></li><li><b>頼む先を選ぶ</b><span>「この事業者に頼む」を押したときだけ、その事業者にご連絡先を伝えます。</span></li></ol>'''

NOT_YET = '<div class="note"><b>受付の準備中です。</b><p>いまはこのフォームから送れません。お急ぎの場合は、<a href="/guide/maker/">メーカーの公式案内</a>から相談先を探してください。</p></div>'


def form_html():
    dis = "" if LIVE else " disabled"
    return f'''{"" if LIVE else NOT_YET}
<form id="rq" class="rq" data-api="{html.escape(API)}" novalidate>
<fieldset{dis}>
<legend>機械のこと（事業者に伝わります）</legend>
<label for="rq-machine">機械の種類 <em>必須</em></label><select id="rq-machine" name="machine" required>{opts(MACHINES)}</select>
<div class="rq-two"><div><label for="rq-maker">メーカー</label><input id="rq-maker" name="maker" maxlength="40" placeholder="例：ゼノア・クボタ（わからなければ空で）"></div>
<div><label for="rq-model">型式・型番</label><input id="rq-model" name="model" maxlength="60" placeholder="例：BC2602（本体のシールに書いてあります）"></div></div>
<label for="rq-power">動力</label><select id="rq-power" name="power">{opts(POWERS)}</select>
<label for="rq-symptom">困っていること <em>必須</em></label><textarea id="rq-symptom" name="symptom" maxlength="800" required placeholder="例：去年の秋から使っておらず、エンジンがかからない。ひもは引ける"></textarea>
<p class="muted">確かめるために分解したり、何度もかけ直したりしなくてかまいません。気づいていることだけで大丈夫です。電話番号・メールアドレスはここに書かないでください（事業者にそのまま届きます）。</p>
<label>買ったところ</label>{radios("bought", BOUGHT).replace(" required", "")}
<label>持ち込み・出張 <em>必須</em></label>{radios("visit", VISITS)}
<div class="rq-two"><div><label for="rq-pref">機械のある都道府県 <em>必須</em></label><select id="rq-pref" name="pref" required>{opts(PREFS)}</select></div>
<div><label for="rq-city">市区町村 <em>必須</em></label><input id="rq-city" name="city" maxlength="30" required placeholder="例：佐倉市"></div></div>
<label for="rq-when">いつまでに</label><select id="rq-when" name="when">{opts(WHENS)}</select>
</fieldset>
<fieldset{dis}>
<legend>ご連絡先（頼む事業者を決めるまで、どの事業者にも伝えません）</legend>
<label for="rq-name">お名前 <em>必須</em></label><input id="rq-name" name="name" maxlength="60" required autocomplete="name">
<label for="rq-email">メールアドレス <em>必須</em></label><input id="rq-email" name="email" type="email" maxlength="120" required autocomplete="email" placeholder="お返事のお知らせが届きます">
<label for="rq-tel">電話番号</label><input id="rq-tel" name="tel" type="tel" maxlength="20" autocomplete="tel">
<label>事業者からの連絡は</label><div class="rq-choices"><label><input type="radio" name="via" value="mail" checked> メールで</label><label><input type="radio" name="via" value="tel"> 電話で</label></div>
<label for="rq-addr">番地・建物（出張・引き取りのとき）</label><input id="rq-addr" name="addr" maxlength="120" autocomplete="address-line1" placeholder="例：上志津1-2-3">
<input class="rq-hp" name="website" tabindex="-1" autocomplete="off" aria-hidden="true">
<label class="rq-agree"><input type="checkbox" name="agree" value="1" required> 下の「ご連絡先の取り扱い」を読み、同意します</label>
<div id="rq-pick" class="rq-pick" hidden></div>
<button class="button" type="submit">おすすめの事業者を見る</button>
<p id="rq-msg" class="rq-msg" role="status" aria-live="polite"></p>
</fieldset>
</form>'''


PRIVACY = '''<ul class="check"><li>事業者に最初に伝えるのは、機械・困りごと・市区町村・持ち込みや出張の希望だけです。お名前・電話番号・メールアドレス・番地は伝えません。</li><li>お返事を見て「この事業者に頼む」を押したときだけ、その1社にお名前・ご連絡先・ご住所を伝えます。ほかの事業者には伝えません。</li><li>相談に使うため、運営者が内容を見ます。受付とメールの送信には、大手のクラウドサービスを使います。</li><li>終わった相談のお名前・ご連絡先は、90日たったら消します。消してほしいときは、届いたメールにご返信ください。</li><li>条件に合う事業者が見つからないこともあります。そのときもメールでお知らせします。見積もり・修理のお約束・お支払いは、決まった事業者と直接です。このサイトへのお支払いはありません。</li></ul>'''

SECTIONS = [
    ("申し込みの流れ", FLOW),
    ("機械と困りごとを入れる", "@@FORM@@"),
    ("ご連絡先の取り扱い", PRIVACY),
]

GO = '''<!doctype html>
<html lang="ja"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width, initial-scale=1">
<meta name="robots" content="noindex, nofollow"><meta name="referrer" content="no-referrer">
<title>読み込んでいます｜機械修理さがし</title><link rel="icon" href="/favicon.ico" sizes="48x48"><link rel="icon" href="/favicon-192.png" type="image/png" sizes="192x192"><link rel="apple-touch-icon" href="/apple-touch-icon.png"><link rel="stylesheet" href="/style.css">
<style>.go{max-width:560px;padding:24px 16px 56px}.go .box{background:#f4f6f1;border-radius:12px;padding:14px;margin:12px 0;overflow-wrap:anywhere}.go label{display:block;font-weight:700;margin:14px 0 4px}.go input,.go select,.go textarea{display:block;width:100%;box-sizing:border-box;font:inherit;font-size:16px;padding:10px;border:1.5px solid #d6dccf;border-radius:10px;background:#fff}.go input[type=checkbox]{display:inline;width:auto;margin-right:6px}.go button{display:block;width:100%;margin-top:18px;background:#2f6b2f;color:#fff;border:0;border-radius:999px;padding:14px;font:inherit;font-weight:800}.go button.gray{background:#5b625a}.go .note{font-size:.85rem;color:#566;background:none;border:0;padding:0}.go .pt{border-top:1px solid #e4e8df;padding:8px 0}.go textarea{min-height:90px}</style>
</head><body>
<header class="top"><div class="wrap"><a class="logo" href="/repair/">機械修理さがし</a></div></header>
<main class="wrap go"><h1 id="t" hidden></h1><div id="b" aria-live="polite"><p>読み込んでいます…</p></div></main>
<script>
(function(){
  var API = "@@API@@", b = document.getElementById("b"), t = document.getElementById("t");
  var q = new URLSearchParams(location.search);
  if (!API || !q.get("a")) { b.innerHTML = '<p>このページは、届いたメールのリンクから開きます。</p><p><a href="/repair/">機械修理さがしへ</a></p>'; return; }
  function show(r){
    if (!r || !r.ok) { b.innerHTML = "<p>うまく表示できませんでした。時間をおいてもう一度お試しください。</p>"; return; }
    t.textContent = r.title; t.hidden = false; document.title = r.title + "｜機械修理さがし"; b.innerHTML = r.html;
    b.querySelectorAll("form").forEach(function(f){
      f.addEventListener("submit", function(e){
        e.preventDefault();
        var p = new URLSearchParams(new FormData(f)), j = f.getAttribute("data-join");
        if (j) { var k = j.split(":"); p.set(k[1], p.getAll(k[0]).join(",")); p.delete(k[0]); }
        var btn = f.querySelector("button"); if (btn) btn.disabled = true;
        history.replaceState(null, "", location.pathname + "?" + p.toString());
        load(p);
      });
    });
    window.scrollTo(0, 0);
  }
  function load(p){
    p = new URLSearchParams(p); p.set("fmt", "json");
    fetch(API + "?" + p.toString()).then(function(r){ return r.json(); }).then(show).catch(function(){ show(null); });
  }
  load(q);
})();
</script>
</body></html>
'''


def build(root, page):
    """page は build.page。準備中のあいだはサイトマップに入れない（[] を返す）。"""
    d = dict(PAGE, sections=SECTIONS)
    out = page(PATH, d).replace("@@FORM@@", form_html())
    # この画面ではほかの記事への案内・締めの箱を出さない（入力に集中してもらう）
    out = out.split('<nav class="related"')[0] + "</main>" + out.split("</main>", 1)[1] if '<nav class="related"' in out else out
    if not LIVE:
        out = out.replace('<meta name="viewport"', '<meta name="robots" content="noindex">\n<meta name="viewport"', 1)
    out = out.replace("</body>", '<script src="/repair-request.js"></script>\n</body>')
    os.makedirs(os.path.join(root, PATH), exist_ok=True)
    open(os.path.join(root, PATH, "index.html"), "w", encoding="utf-8").write(out)
    os.makedirs(os.path.join(root, "go"), exist_ok=True)
    open(os.path.join(root, "go", "index.html"), "w", encoding="utf-8").write(GO.replace("@@API@@", API))
    return [PATH] if LIVE else []
