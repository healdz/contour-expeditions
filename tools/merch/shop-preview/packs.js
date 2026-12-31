// Private preview only: product pictures come from pack-<trip>.js files instead of one file each. build_preview.py fills in __TRIPS__.
(function () {
  var TRIPS = __TRIPS__, got = {}, asked = {}, BLANK = "data:image/gif;base64,R0lGODlhAQABAIAAAAAAAP///yH5BAEAAAAALAAAAAABAAEAAAIBRAA7";
  function packOf(f) { var n = f.replace(/\.\w+$/, "").replace(/-(black|light-grey|grey|dark-green|navy)$/, ""); return TRIPS.filter(function (t) { return n.slice(-t.length - 1) === "-" + t; })[0] || "other"; }
  function fix(im) {
    var m = /^assets\/shop\/([\w-]+\.(?:jpg|webp))/.exec(im.getAttribute("src") || "");
    if (m) im.dataset.pic = m[1]; else if (!im.dataset.pic || im.getAttribute("src") !== BLANK) return;
    var f = im.dataset.pic, k = packOf(f);
    if (got[k]) { if (got[k][f]) im.src = "data:image/webp;base64," + got[k][f]; return; }
    if (m) im.src = BLANK;
    if (!asked[k]) { asked[k] = 1; var s = document.createElement("script"); s.src = "assets/shop/pack-" + k + ".js"; document.head.appendChild(s); }
  }
  function all(r) { if (r.tagName === "IMG") fix(r); else if (r.querySelectorAll) r.querySelectorAll("img").forEach(fix); }
  window.shopPack = function (k, v) { got[k] = v; all(document); };
  new MutationObserver(function (ms) { ms.forEach(function (m) { if (m.type === "attributes") fix(m.target); else m.addedNodes.forEach(all); }); })
    .observe(document.documentElement, { childList: true, subtree: true, attributes: true, attributeFilter: ["src"] });
})();
