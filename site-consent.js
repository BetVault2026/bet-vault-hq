(() => {
  const script = document.currentScript;
  const {ga, clarityId, policy, clarityPage, bet} = script.dataset;
  const canonical = document.querySelector("link[rel=canonical]");
  const canonicalUrl = canonical ? new URL(canonical.href) : null;
  const isProduction = canonicalUrl?.origin === location.origin;
  const key = "site-cookie-preferences-v1";
  const allowed = new Set(["membership_registration","membership_enquiry","course_completion","outbound_referral_click","outbound_link_click"]);
  let preference = null;
  let frame;
  let ready = false;
  let queue = [];
  try {
    const saved = JSON.parse(localStorage.getItem(key));
    if (saved && Date.now() - saved.time < 180 * 86400000 && typeof saved.ga === "boolean" && typeof saved.clarity === "boolean") preference = saved;
  } catch {}

  function send(event, category = "") {
    if (!isProduction || !preference?.ga || !allowed.has(event)) return;
    if (!["","academy","referral","external"].includes(category)) return;
    const payload = {event, category};
    if (ready) frame.contentWindow.postMessage(payload, location.origin);
    else if (queue.length < 30) queue.push(payload);
  }
  window.siteAnalytics = {send};

  window.addEventListener("message", (event) => {
    if (event.origin !== location.origin || event.source !== frame?.contentWindow || event.data !== "site-analytics-ready") return;
    ready = true;
    for (const payload of queue) frame.contentWindow.postMessage(payload, location.origin);
    queue = [];
  });

  function enable() {
    if (!isProduction) return;
    if (preference?.ga && !frame) {
      const path = canonicalUrl.pathname;
      if (path) {
        frame = document.createElement("iframe");
        frame.hidden = true;
        frame.title = "Website statistics";
        frame.setAttribute("sandbox","allow-scripts allow-same-origin");
        frame.referrerPolicy = "no-referrer";
        const data = JSON.stringify({id:ga, location:canonicalUrl.origin + path, title:document.title}).replace(/</g, "\\u003c");
        frame.srcdoc = '<!doctype html><html><head><meta name="referrer" content="no-referrer"><script type="application/json" id="analytics-settings">' + data + '</' + 'script><script src="/analytics-frame.js" defer></' + 'script></head><body></body></html>';
        document.body.append(frame);
      }
    }
    if (preference?.clarity && clarityPage === "yes" && !location.search && !location.hash && !document.querySelector(":is(form,input,textarea,[contenteditable]):not(.cookie-preferences *)") && !window.clarity) {
      document.body.setAttribute("data-clarity-mask", "true");
      window.clarity = function () { (window.clarity.q ||= []).push(arguments); };
      window.clarity("consentv2", {ad_Storage:"denied",analytics_Storage:"granted"});
      const tag = document.createElement("script");
      tag.async = true;
      tag.referrerPolicy = "no-referrer";
      tag.src = "https://www.clarity.ms/tag/" + clarityId;
      document.head.append(tag);
    }
  }

  const panel = document.createElement("section");
  panel.className = "cookie-preferences";
  panel.hidden = Boolean(preference);
  panel.setAttribute("aria-labelledby","cookie-heading");
  panel.innerHTML = '<h2 id="cookie-heading">Cookie preferences</h2><p>Optional analytics help us improve the site. Choose which tools to allow, or reject both.</p><div class="cookie-actions"><button type="button" data-choice="accept">Accept all</button><button type="button" data-choice="reject">Reject optional</button><button type="button" data-choice="manage" aria-expanded="false">Manage preferences</button></div><form hidden><label><input type="checkbox" name="statistics"> Google Analytics statistics</label><label><input type="checkbox" name="recordings"> Microsoft Clarity page interaction recordings</label><button type="submit">Save preferences</button></form><p><a href="' + policy + '">Cookie policy</a></p>';
  const form = panel.querySelector("form");
  const manage = panel.querySelector('[data-choice="manage"]');
  const footer = document.querySelector("footer") || document.body;
  const button = document.createElement("button");
  button.type = "button";
  button.className = "cookie-settings-link";
  button.textContent = "Cookie settings";
  footer.append(button);
  document.body.append(panel);

  function openOptions() {
    form.elements.statistics.checked = Boolean(preference?.ga);
    form.elements.recordings.checked = Boolean(preference?.clarity);
    form.hidden = false;
    manage.setAttribute("aria-expanded","true");
    form.elements.statistics.focus();
  }
  function save(gaAllowed, clarityAllowed) {
    const restart = Boolean(preference?.clarity && !clarityAllowed && window.clarity);
    if (!gaAllowed) {
      frame?.remove();
      frame = null;
      ready = false;
      queue = [];
    }
    if (restart) window.clarity("consentv2", {ad_Storage:"denied",analytics_Storage:"denied"});
    preference = {ga:gaAllowed, clarity:clarityAllowed, time:Date.now()};
    let saved = false;
    try { localStorage.setItem(key, JSON.stringify(preference)); saved = true; } catch {}
    for (const item of document.cookie.split(";")) {
      const name = item.trim().split("=")[0];
      if ((!gaAllowed && /^_ga($|_)/.test(name)) || (!clarityAllowed && /^_cl(c|s)k$/.test(name))) {
        document.cookie = name + "=; Max-Age=0; Path=/; Secure";
        document.cookie = name + "=; Max-Age=0; Path=/; Secure; Domain=" + location.hostname.replace(/^www\./,"");
      }
    }
    panel.hidden = true;
    button.focus();
    if (restart && saved) location.reload();
    else enable();
  }
  panel.querySelector('[data-choice="accept"]').addEventListener("click", () => save(true,true));
  panel.querySelector('[data-choice="reject"]').addEventListener("click", () => save(false,false));
  manage.addEventListener("click", openOptions);
  button.addEventListener("click", () => { panel.hidden = false; openOptions(); });
  form.addEventListener("submit", (event) => {
    event.preventDefault();
    save(form.elements.statistics.checked, form.elements.recordings.checked);
  });
  document.addEventListener("click", (event) => {
    const link = event.target.closest?.("a[href]");
    if (!link) return;
    const target = new URL(link.href);
    if (!/^https?:$/.test(target.protocol) || target.hostname === location.hostname) return;
    if (link.relList.contains("sponsored") || link.hasAttribute("data-referral")) send("outbound_referral_click","referral");
    else if (bet === "yes") send("outbound_link_click","external");
  });
  document.querySelector("[data-membership-form]")?.addEventListener("submit", () => send("membership_enquiry"));
  enable();
})();
