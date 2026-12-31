/* free pattern signup: leave an email, get the pdf. The email goes to Kit, for pattern updates only (KIT_FORM in build.py).
   Kit answers in JSON and we wait for it: "You're in" only shows when Kit says so. If it fails the form stays up to try
   again, and the pdf shows anyway. Static site, so it's an honor system. Once someone is signed up, this browser skips the form next time. */
(function () {
  var g = document.querySelector(".pgate");
  if (!g) return;
  var cfg = {};
  try { cfg = JSON.parse(g.dataset.cfg || "{}"); } catch (_) {}
  var form = g.querySelector(".pgate-form"), files = g.querySelector(".pgate-files"), err = g.querySelector(".pgate-err");
  var thanks = files.querySelector(".pgate-thanks"), btn = form.querySelector("button"), btnText = btn.textContent;
  var KEY = "sos_patterns_in", WAIT = 15000, busy = false;
  var BAD_EMAIL = "that email doesn't look right. try again?";
  var FAILED = "the signup didn't go through, so you're not on the list yet. try again?";

  function signedUp(text) {
    form.hidden = true;
    files.hidden = false;
    thanks.textContent = text;
  }
  function say(text) { err.textContent = text; err.hidden = !text; }
  function failed(text) {
    say(text);
    files.hidden = false;
    thanks.textContent = "The pattern is still yours. Here it is.";
  }
  try { if (localStorage.getItem(KEY)) return signedUp("Welcome back. Here it is."); } catch (_) {}

  /* resolves only when Kit says the signup worked. anything else is an error, and error.email = Kit didn't like the address */
  function send(email) {
    if (!cfg.kit || !window.fetch) return Promise.reject(new Error("no signup"));
    var stop = window.AbortController ? new AbortController() : null, timer;
    var late = new Promise(function (_, no) { timer = setTimeout(function () { no(new Error("too slow")); if (stop) stop.abort(); }, WAIT); });
    var ask = fetch("https://app.kit.com/forms/" + encodeURIComponent(cfg.kit) + "/subscriptions", {
      method: "POST", headers: { Accept: "application/json" }, body: new URLSearchParams({ email_address: email }), signal: stop ? stop.signal : undefined
    }).then(function (r) {
      if (!r.ok) throw new Error("kit " + r.status);
      return r.json();
    }).then(function (a) {
      if (a && a.status === "success") return;
      var no = new Error("kit said " + (a && a.status));
      no.email = !!(a && a.errors && [].concat(a.errors.fields || []).indexOf("email_address") > -1);
      throw no;
    });
    var done = function () { clearTimeout(timer); };
    ask.then(done, done);
    return Promise.race([ask, late]);
  }

  form.addEventListener("submit", function (ev) {
    ev.preventDefault();
    if (busy) return;
    var email = (form.email.value || "").trim();
    if (!/^[^\s@]+@[^\s@]+\.[^\s@]{2,}$/.test(email)) { say(BAD_EMAIL); form.email.focus(); return; }
    say("");
    busy = true; btn.disabled = true; btn.textContent = "one second";
    var ready = function () { busy = false; btn.disabled = false; btn.textContent = btnText; };
    send(email).then(function () {
      ready();
      try { localStorage.setItem(KEY, "1"); } catch (_) {}
      signedUp("You're in. Here it is.");
      var a = files.querySelector("a"); if (a) a.focus();
    }, function (why) {
      ready();
      failed(why && why.email ? BAD_EMAIL : FAILED);
      btn.focus();
    });
  });
})();
