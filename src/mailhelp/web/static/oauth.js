"use strict";
const returned = document.querySelector("[data-oauth-return]");
if (returned) window.location.replace(returned.href);
const continuation = document.querySelector("form[data-oauth-continue]");
if (continuation) continuation.requestSubmit();
