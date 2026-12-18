/* UI controller for the URL shortener website. */
(function () {
  "use strict";

  const HISTORY_KEY = "shortener.recent";
  const HISTORY_LIMIT = 6;

  const shortener = window.createShortener(window.SHORTENER_CONFIG || {});

  const form = document.getElementById("shorten-form");
  const urlInput = document.getElementById("url-input");
  const aliasInput = document.getElementById("alias-input");
  const aliasOptions = document.getElementById("alias-options");
  const aliasPrefix = document.getElementById("alias-prefix");
  const submitButton = document.getElementById("submit-button");
  const message = document.getElementById("message");
  const resultBox = document.getElementById("result");
  const shortLink = document.getElementById("short-link");
  const resultTarget = document.getElementById("result-target");
  const copyButton = document.getElementById("copy-button");
  const recentSection = document.getElementById("recent-section");
  const recentList = document.getElementById("recent-list");
  const modeBadge = document.getElementById("mode-badge");
  const modeNote = document.getElementById("mode-note");

  let currentShortUrl = "";
  let copyResetTimer = null;

  function applyMode() {
    if (shortener.mode === "self-hosted") {
      modeBadge.textContent = "Connected to your server";
      modeNote.textContent = "Self-hosted link service";
      aliasOptions.hidden = false;
      aliasPrefix.textContent =
        (window.SHORTENER_CONFIG.shortBaseUrl || window.SHORTENER_CONFIG.apiBaseUrl)
          .replace(/\/+$/, "") + "/";
      return;
    }

    modeBadge.textContent = "Demo mode";
    modeNote.textContent = "Demo mode · links are created with is.gd";
    aliasOptions.hidden = true;
  }

  function normalizeInput(rawValue) {
    const value = rawValue.trim();
    if (!value) {
      return "";
    }
    if (value.indexOf("://") === -1) {
      return "https://" + value;
    }
    return value;
  }

  function setMessage(text) {
    message.textContent = text || "";
  }

  function showResult(link) {
    currentShortUrl = link.shortUrl;
    shortLink.textContent = link.shortUrl;
    shortLink.href = link.shortUrl;
    resultTarget.textContent = link.targetUrl;
    resultBox.hidden = false;
    copyButton.textContent = "Copy";
  }

  function readHistory() {
    try {
      const raw = window.localStorage.getItem(HISTORY_KEY);
      const items = raw ? JSON.parse(raw) : [];
      return Array.isArray(items) ? items : [];
    } catch (error) {
      return [];
    }
  }

  function saveHistory(items) {
    try {
      window.localStorage.setItem(HISTORY_KEY, JSON.stringify(items));
    } catch (error) {
      /* Storage can be disabled. Recent links are optional. */
    }
  }

  function addToHistory(link) {
    const items = readHistory().filter(function (item) {
      return item.shortUrl !== link.shortUrl;
    });
    items.unshift({
      shortUrl: link.shortUrl,
      targetUrl: link.targetUrl,
    });
    saveHistory(items.slice(0, HISTORY_LIMIT));
    renderHistory();
  }

  function renderHistory() {
    const items = readHistory();
    recentList.textContent = "";
    recentSection.hidden = items.length === 0;

    items.forEach(function (item) {
      const listItem = document.createElement("li");
      listItem.className = "recent-item";

      const anchor = document.createElement("a");
      anchor.className = "recent-link";
      anchor.href = item.shortUrl;
      anchor.target = "_blank";
      anchor.rel = "noopener";
      anchor.textContent = item.shortUrl;

      const target = document.createElement("span");
      target.className = "recent-target";
      target.textContent = item.targetUrl;
      target.title = item.targetUrl;

      listItem.appendChild(anchor);
      listItem.appendChild(target);
      recentList.appendChild(listItem);
    });
  }

  async function copyCurrentLink() {
    if (!currentShortUrl) {
      return;
    }
    try {
      await navigator.clipboard.writeText(currentShortUrl);
      copyButton.textContent = "Copied";
    } catch (error) {
      const helper = document.createElement("textarea");
      helper.value = currentShortUrl;
      helper.setAttribute("readonly", "");
      helper.style.position = "fixed";
      helper.style.opacity = "0";
      document.body.appendChild(helper);
      helper.select();
      const copied = document.execCommand("copy");
      document.body.removeChild(helper);
      copyButton.textContent = copied ? "Copied" : "Copy failed";
    }
    window.clearTimeout(copyResetTimer);
    copyResetTimer = window.setTimeout(function () {
      copyButton.textContent = "Copy";
    }, 1600);
  }

  async function handleSubmit(event) {
    event.preventDefault();
    setMessage("");

    const url = normalizeInput(urlInput.value);
    if (!url) {
      setMessage("Enter a URL to shorten.");
      urlInput.focus();
      return;
    }

    const alias = shortener.supportsAlias
      ? aliasInput.value.trim().toLowerCase()
      : "";

    if (
      alias &&
      !/^[a-z0-9][a-z0-9-]{2,31}$/.test(alias)
    ) {
      setMessage(
        "The alias must be 3 to 32 characters: lowercase letters, digits or hyphens."
      );
      return;
    }

    submitButton.disabled = true;
    submitButton.textContent = "Shortening…";

    try {
      const link = await shortener.shorten(url, alias);
      showResult(link);
      addToHistory(link);
      aliasInput.value = "";
    } catch (error) {
      const text =
        error instanceof window.ShortenerError
          ? error.message
          : "Something went wrong. Try again.";
      setMessage(text);
    } finally {
      submitButton.disabled = false;
      submitButton.textContent = "Shorten";
    }
  }

  applyMode();
  renderHistory();
  form.addEventListener("submit", handleSubmit);
  copyButton.addEventListener("click", copyCurrentLink);

  urlInput.focus();
})();
