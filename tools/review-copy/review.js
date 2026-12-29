/* Only in the private review copy (see build_review.py). Keeps links working as separate files, and sends nothing. */
(function () {
  var root = document.documentElement.getAttribute("data-review-root") || "";
  var KEY = "ce-review-query", q = "";
  try { q = sessionStorage.getItem(KEY) || ""; sessionStorage.removeItem(KEY); } catch (e) { /* storage may be off */ }
  window.CE_QUERY = q ? "?" + q : "";

  // Forms: nothing leaves the page. The thank-you message still shows, so it can be commented on.
  var realFetch = window.fetch;
  window.fetch = function (url, opts) {
    if (opts && String(opts.method || "").toUpperCase() === "POST")
      return Promise.resolve(new Response('{"success":true}', { status: 200, headers: { "Content-Type": "application/json" } }));
    return realFetch.apply(window, arguments);
  };

  // Links: "/reserve?trip=x#booking-form" becomes "reserve.html#booking-form", with the choices carried in the tab.
  document.addEventListener("click", function (e) {
    var a = e.target.closest && e.target.closest("a[href]");
    if (!a) return;
    var h = a.getAttribute("href"), keep = a.getAttribute("data-review-query") || "";
    if (/^(#|[a-z]+:|\/\/)/i.test(h)) return;
    var m = h.match(/^([^?#]*)(?:\?([^#]*))?(#.*)?$/), p = m[1].replace(/^(\.\.\/|\.\/|\/)+/, "");
    if (!/\.\w+$/.test(p)) a.setAttribute("href", root + (p || "index") + ".html" + (m[3] || ""));
    if (m[2]) keep = m[2];
    try { if (keep) sessionStorage.setItem(KEY, keep); } catch (err) { /* the page opens without the choices */ }
  }, true);

  document.addEventListener("DOMContentLoaded", function () {
    var s = document.getElementById("review-page");
    if (s) s.addEventListener("change", function () { document.getElementById("review-go").setAttribute("href", root + s.value + ".html"); document.getElementById("review-go").click(); });
  });
})();
