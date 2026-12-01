/* 掲載フォームの自動送信（スパム）対策（2026-12-01）
   - 人には見えない入力欄（#fgw）
   - フォームを開いてから送信までの時間
   - reCAPTCHA v3（画面には出ない。右下にバッジだけ表示）
   判定は受付側（GAS）で行う。ここでは値を集めて payload に足すだけ。 */
(function () {
  var SITE_KEY = '6LditDsuAAAAABmAXyUEeqfE_XvbkFoYxCqNmBwv'; // 公開してよいキー（サイトキー）
  var t0 = Date.now();
  var asked = false;

  function load() {
    if (asked || !SITE_KEY) return;
    asked = true;
    var s = document.createElement('script');
    s.src = 'https://www.google.com/recaptcha/api.js?render=' + SITE_KEY;
    s.async = true;
    document.head.appendChild(s);
  }
  if (document.readyState === 'complete') load();
  else window.addEventListener('load', load);

  function token() {
    return new Promise(function (resolve) {
      if (!SITE_KEY) return resolve('');
      load();
      var done = false, tries = 0;
      function finish(v) { if (!done) { done = true; resolve(v || ''); } }
      setTimeout(function () { finish(''); }, 10000); // 読み込めないときは token なしで送る（受付側で判断）
      (function wait() {
        if (done) return;
        if (window.grecaptcha && grecaptcha.ready && grecaptcha.execute) {
          grecaptcha.ready(function () {
            try {
              grecaptcha.execute(SITE_KEY, { action: 'contact' }).then(finish, function () { finish(''); });
            } catch (e) { finish(''); }
          });
        } else if (++tries < 40) {
          setTimeout(wait, 200);
        } else {
          finish('');
        }
      })();
    });
  }

  window.FG = {
    guard: function (payload) {
      var h = document.getElementById('fgw');
      payload.hp = h ? h.value : '';
      payload.el = Date.now() - t0;
      return token().then(function (tk) { if (tk) payload.rc = tk; return payload; });
    }
  };
})();
