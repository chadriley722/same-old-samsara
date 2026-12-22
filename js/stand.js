/* the stand: tap a thing (on the stand in the walk, in our tent on /road, or in the row of little pictures) and a small card
   opens with its photo, name, price, fit and a button to where it is sold. everything it shows comes from the page
   (_build/build.py stand_card, which reads the same APPAREL and JEWELRY lists as the wear page).
   with scripts off none of this runs, and the little pictures are plain links to the same places. */
(function () {
  var data = document.getElementById("stand-data"), dlg = document.getElementById("stand-card");
  if (!data || !dlg) return;
  var things = JSON.parse(data.textContent), $ = function (id) { return document.getElementById(id); };
  var photo = $("stand-photo"), fit = $("stand-fit"), buy = $("stand-buy"), more = $("stand-more"), from = null;
  photo.addEventListener("load", function () { photo.style.visibility = ""; });

  function open(id) {
    var t = things.filter(function (x) { return x.id === id; })[0];
    if (!t) return;
    if (!dlg.open) from = document.activeElement;
    if (photo.getAttribute("src") !== t.src) {                // never the last thing's photo under this thing's name
      photo.style.visibility = "hidden";
      photo.srcset = t.set; photo.sizes = "(max-width: 460px) 100vw, 430px"; photo.src = t.src;
    }
    photo.alt = t.alt;
    $("stand-label").textContent = t.label;
    $("stand-name").textContent = t.name;
    $("stand-blurb").textContent = t.blurb;
    fit.textContent = t.fit; fit.hidden = !t.fit;
    buy.href = t.href; buy.textContent = t.button;
    if (t.out) { buy.target = "_blank"; buy.rel = "noopener"; } else { buy.removeAttribute("target"); buy.removeAttribute("rel"); }
    more.hidden = !t.more;
    if (t.more) { more.textContent = t.more[0]; more.href = t.more[1]; }
    if (dlg.showModal) { if (!dlg.open) dlg.showModal(); } else dlg.setAttribute("open", "");
    dlg.scrollTop = 0;
  }
  function close() { if (dlg.close) dlg.close(); else dlg.removeAttribute("open"); }
  dlg.addEventListener("close", function () { if (from && from.focus) from.focus(); from = null; });      // also when Esc closes it
  dlg.querySelector(".stand-x").addEventListener("click", close);
  dlg.addEventListener("click", function (e) { if (e.target === dlg) close(); });             // a tap outside the card
  document.addEventListener("click", function (e) {
    var b = e.target.closest && e.target.closest("[data-stand]");
    if (!b || e.button || e.metaKey || e.ctrlKey || e.shiftKey || e.altKey) return;           // "open in a new tab" still goes where the link goes
    e.preventDefault(); open(b.dataset.stand);
  });
  window.SOS_STAND = { open: open, close: close };
})();
