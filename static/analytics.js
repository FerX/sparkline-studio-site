// Basic opt-in. Never load a remote tag on preview hosts.
(() => {
  const panel = document.querySelector("#stats-choice");
  if (!panel || location.origin !== "https://sparkline.studio") return;
  const id = "G-Y0EPPV0FGT";
  const key = "sparkline-stats-v1";
  const settings = document.querySelector("#stats-settings");
  const duration = 184 * 86400;
  let active = false;
  function preference() {
    try {
      const saved = JSON.parse(localStorage.getItem(key));
      if (saved && saved.until > Date.now()) return saved.choice;
    } catch { /* Storage is optional. */ }
    return null;
  }
  function start() {
    if (active) return;
    active = true;
    window.dataLayer = window.dataLayer || [];
    function gtag() { window.dataLayer.push(arguments); }
    gtag("consent", "default", {analytics_storage:"granted", ad_storage:"denied",
      ad_user_data:"denied", ad_personalization:"denied"});
    gtag("js", new Date());
    // Only explicit campaign fields. Never forward the full query or fragment.
    const campaign = {};
    const query = new URLSearchParams(location.search);
    for (const [parameter, field] of Object.entries({
      utm_source:"campaign_source", utm_medium:"campaign_medium",
      utm_campaign:"campaign_name", utm_content:"campaign_content"
    })) {
      const value = query.get(parameter);
      if (value && /^[a-z0-9][a-z0-9_-]{0,63}$/i.test(value)) campaign[field] = value;
    }
    gtag("config", id, {
      ...campaign,
      allow_google_signals:false, allow_ad_personalization_signals:false,
      cookie_expires:duration, cookie_update:false,
      page_location:location.origin + location.pathname,
      page_referrer:document.referrer ? new URL(document.referrer).origin : ""
    });
    const script = document.createElement("script");
    script.async = true;
    script.src = "https://www.googletagmanager.com/gtag/js?id=" + id;
    document.head.append(script);
    document.addEventListener("click", event => {
      const link = event.target.closest("a");
      if (!active || !link) return;
      if (link.closest(".package-links")) {
        const {system, package:variant, format, version, build} = link.dataset;
        const url = new URL(link.href);
        gtag("event", "download_click", {
          package_os:system, package_variant:variant, package_format:format,
          release_version:version, release_build:build, link_url:url.origin + url.pathname
        });
      }
      else if (link.href === "https://github.com/FerX/sparkline-studio")
        gtag("event", "github_click", {placement:link.closest("footer") ? "footer" : "content"});
    });
  }
  function stop() {
    for (const name of ["_ga", "_ga_" + id.slice(2)]) {
      for (const domain of ["", "; Domain=sparkline.studio"])
        document.cookie = name + "=; Max-Age=0; Path=/" + domain;
    }
    if (!active) return;
    active = false;
    window["ga-disable-" + id] = true;
    location.reload();
  }
  function apply(choice) {
    panel.hidden = !!choice;
    if (choice === "yes") start();
    else stop();
  }
  settings.hidden = false;
  settings.onclick = () => {
    panel.hidden = false;
    panel.querySelector("button").focus();
  };
  panel.querySelectorAll("button").forEach(button => {
    button.onclick = () => {
      const choice = button.value;
      try {
        localStorage.setItem(key, JSON.stringify({choice, until:Date.now() + duration * 1000}));
      } catch { /* Apply the choice for this page only. */ }
      apply(choice);
    };
  });
  window.addEventListener("storage", event => {
    if (!event.key || event.key === key) apply(preference());
  });
  window.addEventListener("pageshow", event => { if (event.persisted) apply(preference()); });
  apply(preference());
})();
