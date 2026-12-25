// Mailhelp web interface: comfort functions only. Every page also works without this file.
"use strict";

// 5.5: idempotency keys also over plain HTTP in the home network. crypto.randomUUID exists
// only in secure contexts; getRandomValues also outside them.
function randomHexKey() {
  var cryptography = window.crypto;
  if (cryptography && typeof cryptography.randomUUID === "function") {
    return cryptography.randomUUID().replace(/-/g, "");
  }
  var hex = "";
  if (cryptography && typeof cryptography.getRandomValues === "function") {
    var bytes = cryptography.getRandomValues(new Uint8Array(16));
    for (var index = 0; index < bytes.length; index++) hex += (bytes[index] < 16 ? "0" : "") + bytes[index].toString(16);
    return hex;
  }
  while (hex.length < 32) hex += Math.floor(Math.random() * 0x10000).toString(16).padStart(4, "0");
  return hex;
}

var MAILHELP_TEXTS = JSON.parse(document.body.dataset.uiTexts || "{}");
function mailhelpText(text) {
  return MAILHELP_TEXTS[text] || text;
}

(function () {
  var HEALTH_INTERVAL = 30000;
  var REFRESH_INTERVAL = 15000;

  function setConnection(state) {
    // Every page rendered by Mailhelp contains this status element.
    var badge = document.getElementById("verbindung");
    var texts = {
      online: mailhelpText("● Verbunden"),
      offline: mailhelpText("PC nicht erreichbar"),
      update: mailhelpText("Neue Daten – bitte neu laden")
    };
    badge.hidden = false;
    badge.dataset.state = state;
    badge.textContent = texts[state];
  }

  function checkHealth() {
    return fetch("/health", { cache: "no-store", credentials: "same-origin" })
      .then(function (response) { setConnection(response.ok ? "online" : "offline"); })
      .catch(function () { setConnection("offline"); });
  }

  // Typed but unsent text must never be lost by an automatic reload.
  function hasTypedText() {
    var fields = document.querySelectorAll("input:not([type]), input[type='text'], textarea");
    return Array.prototype.some.call(fields, function (field) { return field.value.trim() !== "" && field.value !== field.defaultValue; });
  }

  // 9.9.6: a page that reloads only for its notices also keeps a changed switch or choice.
  // 9.10.5: also for one select (*only*), whose options are compared with their initial choice.
  function hasChangedChoice(only) {
    var switches = only ? [] : document.querySelectorAll("input[type='checkbox'], input[type='radio']");
    return Array.prototype.some.call(switches, function (field) { return field.checked !== field.defaultChecked; }) ||
      Array.prototype.some.call(only ? [only] : document.querySelectorAll("select"), function (select) {
        var initial = select.multiple || select.querySelector("option[selected]") ? -1 : 0;
        return Array.prototype.some.call(select.options, function (option) {
          return option.selected !== (option.defaultSelected || option.index === initial);
        });
      });
  }

  // 9.10.5: a revision "<process>.<n>" only grows within one process; an older answer is discarded.
  function older(revision) {
    var shown = String(document.body.dataset.revision).split("."), other = String(revision).split(".");
    return shown.length === 2 && other.length === 2 && shown[0] === other[0] && Number(other[1]) < Number(shown[1]);
  }

  // 9.10.5: an element is found again in new content by its id, or by its place, form, name and value.
  var FIELDS = "input, textarea, select", FOCUSABLE = "a[href], button, input, textarea, select, summary";
  function identity(node) {
    if (node.id) return "#" + node.id;
    var name = node.name || node.getAttribute("href");
    if (!name) return "";
    var form = node.form ? node.form.getAttribute("action") : "";
    var value = /^(checkbox|radio|submit)$/.test(node.type) ? "=" + node.value : "";
    return [node.parentElement.closest("[id]").id, node.tagName, form, name + value].join("|");
  }
  // Each identity once; one that occurs twice (false) is not found again.
  function byIdentity(root, selector) {
    var found = {};
    root.querySelectorAll(selector).forEach(function (node) {
      var key = identity(node);
      found[key] = found[key] === undefined && node;
    });
    return found;
  }
  function changed(field) {
    if (field.tagName === "SELECT") return hasChangedChoice(field);
    if (field.type === "checkbox" || field.type === "radio") return field.checked !== field.defaultChecked;
    return field.value !== field.defaultValue;
  }
  function carry(from, to) {
    if (from.tagName === "SELECT") {
      Array.prototype.forEach.call(to.options, function (option) {
        option.selected = Array.prototype.some.call(from.selectedOptions, function (old) { return old.value === option.value; });
      });
    } else if (from.type === "checkbox" || from.type === "radio") to.checked = from.checked;
    else to.value = from.value;
  }

  // New results replace the content in place. Focus, scroll position, selections and typed drafts stay;
  // if a changed field has no unique place in the new content, nothing is replaced.
  function apply(fresh) {
    var main = document.getElementById("inhalt"), next = fresh.getElementById("inhalt");
    var mine = byIdentity(main, FIELDS), theirs = byIdentity(next, FIELDS), kept = [];
    var lost = Array.prototype.some.call(main.querySelectorAll(FIELDS), function (field) {
      if (!changed(field)) return false;
      var key = identity(field);
      kept.push([key, field]);
      return !key || !mine[key] || !theirs[key];
    });
    if (lost) return false;
    var active = document.activeElement, x = window.scrollX, y = window.scrollY;
    var focused = main.contains(active) ? identity(active) : "";
    // 9.10.6: a section the reader opened or closed (such as the day overview) keeps that state.
    var folds = {};
    main.querySelectorAll("details[id]").forEach(function (fold) { folds[fold.id] = fold.open; });
    main.replaceChildren.apply(main, Array.from(next.childNodes));
    main.querySelectorAll("details[id]").forEach(function (fold) {
      if (fold.id in folds) fold.open = folds[fold.id];
    });
    var now = byIdentity(main, FIELDS);
    kept.forEach(function (pair) {
      var field = now[pair[0]];
      carry(pair[1], field);
      // A folded section with a kept draft or choice stays open.
      for (var fold = field.closest("details"); fold; fold = fold.parentElement.closest("details")) fold.open = true;
    });
    var links = fresh.querySelectorAll(NAV_LINKS);
    document.querySelectorAll(NAV_LINKS).forEach(function (link, index) { link.replaceWith(links[index]); });
    var count = document.getElementById("offen-zahl"), fresher = fresh.getElementById("offen-zahl");
    if (count) count.remove();
    if (fresher) document.querySelector("header .nav").before(fresher);
    ["fingerprint", "notices", "revision", "stateUrl"].forEach(function (name) {
      document.body.dataset[name] = fresh.body.dataset[name];
    });
    main.querySelectorAll("form[method='post']").forEach(function (form) { form.addEventListener("submit", lockForm); });
    // Other scripts set up the new content first (the split view puts its detail pane back).
    document.dispatchEvent(new CustomEvent("mailhelp:updated"));
    var target = focused ? byIdentity(main, FOCUSABLE)[focused] : null;
    if (target) target.focus({preventScroll: true});
    window.scrollTo(x, y);
    return true;
  }
  var NAV_LINKS = '.nav a[href="/"], .tab-bar a[href="/"]';

  var latest = 0, expired = false, stateTimer = 0, retry = null;
  function update() {
    var ticket = ++latest;
    return fetch(location.href, { cache: "no-store", credentials: "same-origin" })
      .then(function (response) {
        if (response.status === 401 || new URL(response.url).pathname === "/anmelden") return expire();
        if (!response.ok) throw new Error("not loaded");
        return response.text();
      })
      .then(function (html) {
        // Only the latest request counts, and never content older than the page shows.
        if (expired || ticket !== latest) return;
        var fresh = new DOMParser().parseFromString(html, "text/html");
        fresh.querySelectorAll("noscript").forEach(function (node) { node.remove(); });
        if (older(fresh.body.dataset.revision)) return;
        setConnection(apply(fresh) ? "online" : "update");
      })
      .catch(offline);
  }

  // 10.7.2: a card that asks a provider comes after the page; without an answer its link stays.
  function loadCards() {
    document.querySelectorAll("[data-fragment]").forEach(function (card) {
      card.setAttribute("aria-busy", "true");
      fetch(card.dataset.fragment, { cache: "no-store", credentials: "same-origin" })
        .then(function (response) {
          if (!response.ok || response.redirected) throw new Error("not loaded");
          return response.text();
        })
        .then(function (html) {
          var fresh = new DOMParser().parseFromString(html, "text/html").body.firstElementChild;
          card.replaceChildren.apply(card, Array.from(fresh.childNodes));
        })
        .catch(function () { card.querySelector("summary .meta").textContent = card.dataset.failed; })
        .then(function () { card.removeAttribute("aria-busy"); });
    });
  }
  loadCards();
  document.addEventListener("mailhelp:updated", loadCards);

  // 9.10.5: after the session ends, the page shows no more data and asks for nothing more.
  function expire() {
    expired = true;
    window.clearInterval(stateTimer);
    document.removeEventListener("visibilitychange", whenVisible);
    document.querySelectorAll(".nav-count, #offen-zahl, .connection-retry").forEach(function (node) { node.remove(); });
    var title = document.createElement("h1"), note = document.createElement("p"), login = document.createElement("a");
    title.textContent = mailhelpText("Sitzung abgelaufen.");
    note.className = "notice notice-warn";
    note.setAttribute("role", "alert");
    note.textContent = mailhelpText("Sitzung abgelaufen. Bitte erneut anmelden.");
    login.className = "button";
    login.href = "/anmelden";
    login.textContent = mailhelpText("Anmelden");
    document.getElementById("inhalt").replaceChildren(title, note, login);
  }

  // 9.10.5: without a connection the page offers to ask again by hand.
  function offline() {
    setConnection("offline");
    if (!retry) {
      retry = document.createElement("button");
      retry.type = "button";
      retry.className = "button connection-retry";
      retry.textContent = mailhelpText("Erneut abrufen");
      retry.addEventListener("click", function () { checkHealth(); checkState(true); });
      document.getElementById("verbindung").after(retry);
    }
    retry.hidden = false;
  }

  function checkState(force) {
    var page = document.body.dataset;
    return fetch(page.stateUrl || "/api/stand", {
      cache: "no-store", credentials: "same-origin", headers: { Accept: "application/json" }
    })
      .then(function (response) {
        if (response.status === 401) return expire();
        if (retry) retry.hidden = true;
        return response.ok ? response.json() : null;
      })
      .then(function (state) {
        if (!state || older(state.revision)) return;
        // The page's own state, and since 9.9.6 its notices wherever the answer names them.
        var own = page.fingerprint !== undefined && state.fingerprint !== page.fingerprint;
        var notices = state.notices !== undefined && state.notices !== page.notices;
        if (!own && !notices && force !== true) return;
        var live = page.live === "yes";
        if (!live && (hasTypedText() || (page.fingerprint === undefined && hasChangedChoice()))) {
          setConnection("update");
          return;
        }
        // The split view updates itself; since 9.10.5 the other live pages too, every other page reloads.
        if (document.dispatchEvent(new CustomEvent("mailhelp:stale", { cancelable: true }))) {
          if (live) update(); else window.location.reload();
        }
      })
      .catch(offline);
  }

  function whenVisible() {
    if (document.visibilityState === "visible") {
      checkHealth();
      checkState();
    }
  }

  // A second tap must not send the same form twice while the first is on its way.
  function lockForm(event) {
    if (event.defaultPrevented) return;
    if (event.submitter && event.submitter.name) {
      var choice = document.createElement("input");
      choice.type = "hidden"; choice.name = event.submitter.name; choice.value = event.submitter.value;
      event.target.appendChild(choice);
    }
    var buttons = event.target.querySelectorAll("button");
    buttons.forEach(function (button) { button.disabled = true; });
    if (event.target.classList.contains("draft-intents")) {
      // The model needs a moment; the page reloads with the draft.
      event.target.querySelector('[role="status"]').textContent = mailhelpText("Entwurf wird erstellt …");
    }
  }

  function start() {
    var command = document.querySelector("[data-command-status]");
    if (command) {
      function progress() {
        fetch(command.dataset.commandStatus, {cache: "no-store", credentials: "same-origin", headers: {Accept: "application/json"}})
          .then(function (response) {
            if (response.status === 401) return {target: "/anmelden"};
            if (!response.ok) throw new Error(mailhelpText("Status gerade nicht verfügbar."));
            return response.json();
          })
          .then(function (result) {
            if (result && result.target) location.replace(result.target);
            else window.setTimeout(progress, 1000);
          })
          .catch(function () {
            command.textContent = mailhelpText("Verbindung unterbrochen. Die Aktion wird nicht erneut gesendet; der Status wird weiter geprüft.");
            window.setTimeout(progress, 2000);
          });
      }
      progress();
    }
    document.querySelectorAll(".setting-help").forEach(function (help) {
      function reveal() { help.classList.remove("dismissed"); }
      help.addEventListener("mouseenter", reveal);
      help.addEventListener("focusin", reveal);
    });
    document.addEventListener("keydown", function (event) {
      if (event.key === "Escape") {
        document.querySelectorAll(".setting-help:hover, .setting-help:focus-within").forEach(function (help) {
          help.classList.add("dismissed");
        });
      }
    });
    document.querySelectorAll("form[method='post']").forEach(function (form) {
      form.addEventListener("submit", lockForm);
    });
    window.addEventListener("online", checkHealth);
    window.addEventListener("offline", function () { setConnection("offline"); });
    checkHealth();
    window.setInterval(checkHealth, HEALTH_INTERVAL);
    if ("serviceWorker" in navigator) {
      // Without the worker only the offline page is missing; everything else works.
      navigator.serviceWorker.register("/sw.js?lang=" + document.documentElement.lang).catch(function () { return null; });
    }
    if (document.body.dataset.fingerprint || document.body.dataset.notices) {
      document.addEventListener("visibilitychange", whenVisible);
      stateTimer = window.setInterval(checkState, REFRESH_INTERVAL);
    }
  }

  start();
})();

// A fixed layer can drift during async scrolling in iOS WebKit. Keep CSS fixed positioning
// normally; if its measured edge leaves the visible viewport, anchor it in document coordinates.
(function () {
  var bar = document.querySelector(".tab-bar"), view = window.visualViewport;
  if (!bar || !view) return;
  var frame = null, anchored = false, original = bar.style.cssText;
  function align() {
    frame = null;
    if (window.matchMedia("(min-width: 900px)").matches) {
      bar.style.cssText = original; anchored = false;
      return;
    }
    var box = bar.getBoundingClientRect(), bottom = view.offsetTop + view.height;
    if (!anchored && Math.abs(box.bottom-bottom) < 2) return;
    anchored = true;
    bar.style.position = "absolute";
    bar.style.inset = "auto";
    bar.style.top = view.pageTop + view.height - box.height + "px";
    bar.style.left = view.pageLeft + "px";
    bar.style.width = view.width + "px";
  }
  function schedule() {
    if (frame === null) frame = requestAnimationFrame(align);
  }
  window.addEventListener("scroll", schedule, {passive: true});
  window.addEventListener("resize", schedule);
  window.addEventListener("pageshow", schedule);
  view.addEventListener("scroll", schedule, {passive: true});
  view.addEventListener("resize", schedule);
  schedule();
})();
