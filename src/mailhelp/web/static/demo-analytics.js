"use strict";
(() => {
  const root = document.querySelector("[data-demo-analytics]");
  if (!root) return;
  const id = root.dataset.demoAnalytics;
  const dialog = root.querySelector("[data-demo-consent]");
  const cookieName = "inboxstride_demo_consent", revision = "9.2-v1", lifetime = 15552000;
  let loaded = false, choice = null;
  const seen = new Set();
  function read() {
    try {
      const raw = document.cookie.split("; ").find(item => item.startsWith(cookieName + "="));
      const value = JSON.parse(decodeURIComponent(raw.split("=").slice(1).join("=")));
      return value.revision === revision && ["analytics", "necessary"].includes(value.choice) &&
        Number.isFinite(value.at) && value.at <= Date.now() && Date.now() - value.at < lifetime * 1000 ? value : null;
    } catch (_) { return null; }
  }
  function remember(key) {
    if (seen.has(key)) return false;
    seen.add(key);
    try {
      const name = "demo-stat:" + key;
      if (sessionStorage.getItem(name)) return false;
      sessionStorage.setItem(name, "1");
    } catch (_) { /* In-memory deduplication remains available. */ }
    return true;
  }
  function emit(name, key) {
    if (!remember(key) || !loaded || !choice || choice.choice !== "analytics") return;
    window.gtag("event", name, {send_to: id, surface: "demo",
      language: document.documentElement.lang === "en" ? "en" : "de",
      page_location: location.origin + "/demo", page_title: "inboxstride Demo", page_referrer: ""});
  }
  function scan() {
    document.querySelectorAll("[data-demo-event]").forEach(node => {
      const name = node.dataset.demoEvent;
      if (["demo_action_success", "demo_action_reject"].includes(name)) emit(name, node.dataset.demoKey);
    });
    const stage = document.querySelector("[data-demo-stage]")?.dataset.demoStage;
    if (stage && stage !== "0" && document.querySelector('form[action="/aktion"]')) {
      emit("demo_proposal_view", "proposal:" + stage);
    }
  }
  function start() {
    if (loaded) return;
    loaded = true;
    window.dataLayer = window.dataLayer || [];
    window.gtag = function () { window.dataLayer.push(arguments); };
    window["ga-disable-" + id] = false;
    window.gtag("consent", "default", {analytics_storage: "granted", ad_storage: "denied",
      ad_user_data: "denied", ad_personalization: "denied"});
    window.gtag("set", {page_location: location.origin + "/demo", page_title: "inboxstride Demo", page_referrer: "",
      allow_google_signals: false, allow_ad_personalization_signals: false, user_data: {},
      cookie_domain: location.hostname, cookie_expires: lifetime, cookie_update: false});
    window.gtag("js", new Date());
    window.gtag("config", id, {send_page_view: false});
    const script = document.createElement("script");
    script.async = true;
    script.src = "https://www.googletagmanager.com/gtag/js?id=" + id;
    document.head.appendChild(script);
    const stage = document.querySelector("[data-demo-stage]")?.dataset.demoStage || "0";
    emit(stage === "0" ? "demo_entry_view" : stage === "1" ? "demo_start" : "demo_reset", "stage:" + stage);
    scan();
  }
  function revoke() {
    window["ga-disable-" + id] = true;
    document.cookie.split(";").forEach(item => {
      const name = item.split("=")[0].trim();
      if (/^_ga(?:_|$)/.test(name)) {
        ["", location.hostname].forEach(domain => {
          document.cookie = name + "=; Max-Age=0; Path=/" + (domain ? "; Domain=" + domain : "");
        });
      }
    });
    if (loaded) location.reload();
  }
  function save(value) {
    choice = {revision, choice: value, at: Date.now()};
    try {
      document.cookie = cookieName + "=" + encodeURIComponent(JSON.stringify(choice)) +
        "; Path=/; Max-Age=" + lifetime + "; SameSite=Lax" + (location.protocol === "https:" ? "; Secure" : "");
    } catch (_) { /* The explicit choice still applies to this document. */ }
    dialog.close();
    if (value === "analytics") start(); else revoke();
  }
  function sync() {
    choice = read();
    if (loaded && (!choice || choice.choice !== "analytics")) revoke();
    else if (choice?.choice === "analytics") start();
    else if (!choice && !dialog.open) dialog.showModal();
  }
  root.querySelector("[data-demo-settings]").hidden = false;
  root.querySelector("[data-demo-settings]").addEventListener("click", () => dialog.showModal());
  root.querySelector("[data-demo-accept]").addEventListener("click", () => save("analytics"));
  root.querySelector("[data-demo-reject]").addEventListener("click", () => save("necessary"));
  root.querySelector("[data-demo-close]").addEventListener("click", () => dialog.close());
  choice = read();
  // Do not send historical results when someone first consents after making a decision.
  if (choice?.choice !== "analytics") scan();
  sync();
  new MutationObserver(scan).observe(document.querySelector("main"), {childList: true, subtree: true});
  window.addEventListener("focus", sync);
  document.addEventListener("visibilitychange", sync);
  window.setInterval(sync, 60000);
})();
