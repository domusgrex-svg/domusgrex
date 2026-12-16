/* domusgrex.ltd — advertising consent (Google AdSense, Auto ads).

   The server (backend/site.py ads_head) writes Google Consent Mode defaults before the AdSense
   tag, on public content pages and blog posts only: no advertising cookies and no personalised
   ads until the visitor allows them here. Admin screens and error pages carry no ad code.
   Any element with [data-ad-choices] reopens this bar (footer "Ad choices" link). */
(function () {
  var KEY = "dg_ads_consent"; // "granted" | "declined"
  function get() { try { return localStorage.getItem(KEY); } catch (e) { return null; } }
  function set(v) { try { localStorage.setItem(KEY, v); } catch (e) { /* private mode */ } }
  function update(v) {
    var g = v === "granted" ? "granted" : "denied";
    window.dataLayer = window.dataLayer || [];
    window.gtag = window.gtag || function () { window.dataLayer.push(arguments); };
    window.gtag("consent", "update", { ad_storage: g, ad_user_data: g, ad_personalization: g });
  }
  function close() { var b = document.getElementById("dgConsent"); if (b) b.remove(); }
  function open() {
    if (document.getElementById("dgConsent")) return;
    var c = get();
    var bar = document.createElement("div");
    bar.id = "dgConsent";
    bar.setAttribute("role", "dialog");
    bar.setAttribute("aria-label", "Advertising cookies");
    bar.setAttribute("style", "position:fixed;left:16px;right:16px;bottom:16px;z-index:2147483000;max-width:640px;margin:0 auto;" +
      "background:#fff;color:#002D5B;border:1px solid #D0DCE4;border-radius:14px;box-shadow:0 16px 44px rgba(0,45,91,.18);" +
      "padding:16px 18px;font:14px/1.5 system-ui,-apple-system,'Segoe UI',sans-serif;display:flex;flex-wrap:wrap;gap:12px;align-items:center");
    var btn = "min-height:44px;padding:0 18px;border-radius:10px;font:600 14px system-ui,sans-serif;cursor:pointer;";
    bar.innerHTML =
      '<p style="margin:0;flex:1 1 320px">We use ads to keep our guides free. Allow advertising cookies for more relevant ads? ' +
      'If you decline, ads may still appear, just not personalised. <a href="/privacy" style="color:#006274">Privacy Policy</a>' +
      (c ? ' · Current choice: <b>' + (c === "granted" ? "allowed" : "declined") + "</b>" : "") + "</p>" +
      '<span style="display:flex;gap:8px">' +
      '<button type="button" data-v="granted" style="' + btn + 'background:#002D5B;color:#fff;border:0">Allow</button>' +
      '<button type="button" data-v="declined" style="' + btn + 'background:#fff;color:#002D5B;border:1px solid #D0DCE4">No thanks</button></span>';
    bar.addEventListener("click", function (e) {
      var v = e.target && e.target.getAttribute && e.target.getAttribute("data-v");
      if (!v) return;
      set(v); update(v); close();
    });
    document.body.appendChild(bar);
  }
  document.addEventListener("click", function (e) {
    var a = e.target && e.target.closest && e.target.closest("[data-ad-choices]");
    if (!a) return;
    e.preventDefault(); close(); open();
  });
  function start() { if (!get()) open(); }
  if (document.readyState === "loading") document.addEventListener("DOMContentLoaded", start); else start();
})();
