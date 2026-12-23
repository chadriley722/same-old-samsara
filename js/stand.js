/* the stand: tap a thing (on the stand in the walk, in our tent on /road, or in the row of little pictures) and a small card
   opens with its photos to flip through, name, price, fit and a button to where it is sold. everything it shows comes from the
   page (_build/build.py stand_card, which reads the same APPAREL and JEWELRY lists as the wear page).
   the photos are a strip you swipe, or step along with the two buttons or the arrow keys. on the jewelry's card each photo is
   its own piece, so the name and the button change with it.
   with scripts off none of this runs, and the little pictures are plain links to the same places. */
(function () {
  var data = document.getElementById("stand-data"), dlg = document.getElementById("stand-card");
  if (!data || !dlg) return;
  var things = JSON.parse(data.textContent), $ = function (id) { return document.getElementById(id); };
  var strip = $("stand-strip"), prev = $("stand-prev"), next = $("stand-next"), more = $("stand-more"), fit = $("stand-fit");
  var from = null, now = null, at = 0, calm = matchMedia("(prefers-reduced-motion: reduce)");

  function load(k) {                                          // a photo is only fetched when it is the one you see, or next to it
    var im = strip.children[k], s = now.shots[k];
    if (!im || im.getAttribute("src")) return;
    im.sizes = "(max-width: 460px) 100vw, 430px"; im.srcset = s.set; im.src = s.src;
  }
  function show(k) {
    var s = now.shots[k], n = now.shots.length;
    at = k; load(k); load(k + 1); load(k - 1);
    $("stand-label").textContent = s.label || now.label;
    $("stand-name").textContent = s.name || now.name;
    $("stand-buy").href = s.href || now.href;
    $("stand-count").textContent = (k + 1) + " / " + n;
    $("stand-count").hidden = prev.hidden = next.hidden = n < 2;
    prev.disabled = k === 0; next.disabled = k === n - 1;
  }
  function flip(by) {
    var k = Math.max(0, Math.min(now.shots.length - 1, at + by));
    strip.scrollTo({ left: k * strip.clientWidth, behavior: calm.matches ? "auto" : "smooth" });
  }
  strip.addEventListener("scroll", function () {
    if (!now || !strip.clientWidth) return;
    var k = Math.round(strip.scrollLeft / strip.clientWidth);
    if (k !== at && now.shots[k]) show(k);
  }, { passive: true });
  prev.addEventListener("click", function () { flip(-1); });
  next.addEventListener("click", function () { flip(1); });
  dlg.addEventListener("keydown", function (e) {
    if (e.key === "ArrowLeft" || e.key === "ArrowRight") { e.preventDefault(); flip(e.key === "ArrowLeft" ? -1 : 1); }
  });

  function open(id) {
    var t = things.filter(function (x) { return x.id === id; })[0];
    if (!t) return;
    if (!dlg.open) from = document.activeElement;
    now = t; strip.textContent = "";                          // fresh pictures every time: never the last thing's photo under this one's name, and a failed one is tried again
    t.shots.forEach(function (s) { var im = document.createElement("img"); im.alt = s.alt; im.width = im.height = 720; strip.appendChild(im); });
    $("stand-blurb").textContent = t.blurb;
    fit.textContent = t.fit; fit.hidden = !t.fit;
    more.hidden = !t.more;
    if (t.more) { more.textContent = t.more[0]; more.href = t.more[1]; }
    if (dlg.showModal) { if (!dlg.open) dlg.showModal(); } else dlg.setAttribute("open", "");
    strip.scrollLeft = 0; dlg.scrollTop = 0;
    show(0);
  }
  function close() { if (dlg.close) dlg.close(); else dlg.removeAttribute("open"); }
  dlg.addEventListener("close", function () { if (from && from.focus) from.focus(); from = null; });      // also when Esc closes it
  dlg.querySelector(".stand-x").addEventListener("click", close);
  dlg.addEventListener("click", function (e) { if (e.target === dlg || (e.target.closest && e.target.closest("#stand-more"))) close(); });             // a tap outside the card, or on the link to the rest of it
  document.addEventListener("click", function (e) {
    var b = e.target.closest && e.target.closest("[data-stand]");
    if (!b || e.button || e.metaKey || e.ctrlKey || e.shiftKey || e.altKey) return;           // "open in a new tab" still goes where the link goes
    e.preventDefault(); open(b.dataset.stand);
  });
  window.SOS_STAND = { open: open, close: close };
})();
