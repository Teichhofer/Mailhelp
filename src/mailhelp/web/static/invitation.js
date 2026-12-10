/* The capability stays out of HTTP request URLs, access logs and subsequent browser history. */
"use strict";
document.getElementById("invitation-token").value =
  (new URLSearchParams(window.location.hash.slice(1)).get("token") || "").slice(0, 128);
window.history.replaceState(null, "", window.location.pathname);
