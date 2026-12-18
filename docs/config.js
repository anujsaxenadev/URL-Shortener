/*
 * Website configuration.
 *
 * Leave apiBaseUrl empty to use demo mode. Demo mode shortens links through the
 * free is.gd API, so the website works on GitHub Pages without a backend.
 *
 * To use your own link service, set both values. Example for local development:
 *   apiBaseUrl: "http://127.0.0.1:8000",
 *   shortBaseUrl: "http://127.0.0.1:8001",
 *
 * For production, point apiBaseUrl and shortBaseUrl at your public domain.
 */
window.SHORTENER_CONFIG = {
  apiBaseUrl: "",
  shortBaseUrl: "",
};
