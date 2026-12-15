(() => {
  if (parent === self) return;
  const data = window.frameElement?.dataset.analyticsSettings;
  if (!data) return;
  const settings = JSON.parse(data);
  const allowed = new Set(["membership_registration","membership_enquiry","course_completion","outbound_referral_click","outbound_link_click"]);
  window.dataLayer = [];
  function gtag() { dataLayer.push(arguments); }
  const denied = {ad_storage:"denied",ad_user_data:"denied",ad_personalization:"denied",analytics_storage:"denied"};
  gtag("consent","default",denied);
  gtag("consent","update",{...denied,analytics_storage:"granted"});
  gtag("js",new Date());
  const page = {page_location:settings.location, page_referrer:"", page_title:settings.title || ""};
  gtag("config",settings.id,{...page,send_page_view:false,allow_google_signals:false,allow_ad_personalization_signals:false,cookie_expires:15552000});
  gtag("event","page_view",page);
  addEventListener("message", (event) => {
    if (event.source !== parent || event.origin !== window.origin || !allowed.has(event.data?.event)) return;
    const category = event.data.category;
    if (!["","academy","referral","external"].includes(category)) return;
    gtag("event",event.data.event,{...page,link_category:category});
  });
  const tag = document.createElement("script");
  tag.async = true;
  tag.referrerPolicy = "no-referrer";
  tag.src = "https://www.googletagmanager.com/gtag/js?id=" + encodeURIComponent(settings.id);
  document.head.append(tag);
  parent.postMessage("site-analytics-ready",window.origin);
})();
