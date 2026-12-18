/*
 * Shortener adapters.
 *
 * Every shortener has the same shape:
 *   mode          -> "self-hosted" or "demo"
 *   supportsAlias -> true or false
 *   shorten(url, alias) -> Promise<{ code, shortUrl, targetUrl, createdAt }>
 *
 * Let the UI depend on this small contract, not on a specific provider.
 */
(function (global) {
  "use strict";

  class ShortenerError extends Error {
    constructor(message) {
      super(message);
      this.name = "ShortenerError";
    }
  }

  function stripTrailingSlashes(value) {
    return String(value || "").replace(/\/+$/, "");
  }

  class BackendShortener {
    constructor(apiBaseUrl, shortBaseUrl) {
      this.mode = "self-hosted";
      this.supportsAlias = true;
      this._apiBaseUrl = stripTrailingSlashes(apiBaseUrl);
      this._shortBaseUrl = stripTrailingSlashes(shortBaseUrl) || this._apiBaseUrl;
    }

    async shorten(url, alias) {
      let response;
      try {
        response = await fetch(this._apiBaseUrl + "/api/links", {
          method: "POST",
          headers: {
            "Content-Type": "application/json",
            Accept: "application/json",
          },
          body: JSON.stringify(alias ? { url: url, alias: alias } : { url: url }),
        });
      } catch (error) {
        throw new ShortenerError(
          "Cannot reach the server. Check that it is running."
        );
      }

      const payload = await response.json().catch(function () {
        return {};
      });

      if (!response.ok) {
        const detail =
          typeof payload.detail === "string"
            ? payload.detail
            : "Could not shorten this URL.";
        throw new ShortenerError(detail);
      }

      return {
        code: payload.code,
        shortUrl: payload.short_url,
        targetUrl: payload.target_url,
        createdAt: payload.created_at,
      };
    }
  }

  class DemoShortener {
    constructor() {
      this.mode = "demo";
      this.supportsAlias = false;
    }

    async shorten(url) {
      const endpoint =
        "https://is.gd/create.php?format=json&url=" + encodeURIComponent(url);
      let response;
      try {
        response = await fetch(endpoint);
      } catch (error) {
        throw new ShortenerError(
          "Cannot reach the shortening service. Check your connection."
        );
      }

      const payload = await response.json().catch(function () {
        return {};
      });

      if (payload.errorcode || !payload.shorturl) {
        throw new ShortenerError(
          payload.errormessage || "Please enter a valid URL."
        );
      }

      const shortUrl = payload.shorturl;
      return {
        code: shortUrl.split("/").pop(),
        shortUrl: shortUrl,
        targetUrl: url,
        createdAt: new Date().toISOString(),
      };
    }
  }

  function createShortener(config) {
    const settings = config || {};
    if (settings.apiBaseUrl) {
      return new BackendShortener(settings.apiBaseUrl, settings.shortBaseUrl);
    }
    return new DemoShortener();
  }

  global.ShortenerError = ShortenerError;
  global.createShortener = createShortener;
})(window);
