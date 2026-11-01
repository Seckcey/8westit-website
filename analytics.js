(function () {
  "use strict";

  // Public GA4 web-stream Measurement ID (not the numeric GA4 Property ID).
  const GA4_MEASUREMENT_ID = "G-33982TC49Q";
  const GOOGLE_TAG_SCRIPT = "https://www.googletagmanager.com/gtag/js?id=";
  const ALLOWED_HOSTS = ["8westit.com", "www.8westit.com"];
  const CONSENT_STORAGE_KEY = "8westit.analytics-consent.v1";
  const CONSENT_GRANTED = "granted";
  const CONSENT_DENIED = "denied";
  const CONSENT_UNSET = "unset";
  const KNOWN_PLANS = ["founding", "crew", "fleet", "harbor"];
  const FALLBACK_PAGE = {
    location: "https://8westit.com/404.html",
    path: "/404.html"
  };

  let consentState = CONSENT_UNSET;
  let consentDefaultsSet = false;
  let googleTagRequested = false;
  let eventsAttached = false;
  let consentPrompt = null;

  const PAGE_CONTEXTS = {
    home: {
      category: "business_home"
    },
    productLanding: {
      category: "product_landing"
    },
    trail: {
      category: "trail"
    },
    pricing: {
      category: "pricing"
    },
    services: {
      category: "services"
    },
    serviceArea: {
      category: "service_area"
    },
    signin: {
      category: "app_launcher"
    },
    privacy: {
      category: "privacy"
    },
    blogIndex: {
      category: "blog_index"
    },
    blogPost: {
      category: "blog_post"
    },
    notFound: {
      category: "not_found"
    }
  };

  const REFERRER_CONTEXTS = {
    direct: { category: "direct", location: "" },
    sameSite: { category: "same_site", location: "https://8westit.com/" },
    google: { category: "google", location: "https://www.google.com/" },
    bing: { category: "bing", location: "https://www.bing.com/" },
    duckduckgo: { category: "duckduckgo", location: "https://duckduckgo.com/" },
    yahoo: { category: "yahoo", location: "https://search.yahoo.com/" },
    brave: { category: "brave", location: "https://search.brave.com/" },
    ecosia: { category: "ecosia", location: "https://www.ecosia.org/" },
    linkedin: { category: "linkedin", location: "https://www.linkedin.com/" },
    facebook: { category: "facebook", location: "https://www.facebook.com/" },
    instagram: { category: "instagram", location: "https://www.instagram.com/" },
    reddit: { category: "reddit", location: "https://www.reddit.com/" },
    x: { category: "x", location: "https://x.com/" },
    other: { category: "external_other", location: "" }
  };

  function isProductionHost() {
    return ALLOWED_HOSTS.indexOf(window.location.hostname) !== -1;
  }

  function measurementIdConfigured() {
    return /^G-[A-Z0-9]+$/.test(GA4_MEASUREMENT_ID);
  }

  function planFrom(href) {
    const match = /[?&]plan=([a-z]{1,16})(?:&|$)/i.exec(href);
    if (!match) return "unspecified";
    const candidate = match[1].toLowerCase();
    return KNOWN_PLANS.indexOf(candidate) === -1 ? "other" : candidate;
  }

  function sourceArea(link) {
    if (link.closest(".central-feature")) return "homepage_central";
    if (link.closest(".central-hero")) return "central_hero";
    if (link.closest(".central-closing")) return "central_closing";
    if (link.closest(".founding-bar")) return "founding_bar";
    if (link.closest(".site-header")) return "primary_navigation";
    if (link.closest(".trail-home-section")) return "homepage_trail";
    if (link.closest(".trail-landing-hero")) return "trail_hero";
    if (link.closest(".trail-story")) return "trail_story";
    if (link.closest(".trail-workflow-section")) return "trail_workflow";
    if (link.closest(".hero")) return "hero";
    if (link.closest("#pricing") || link.closest(".pricing-grid")) return "pricing";
    if (link.closest("#how")) return "how_it_works";
    if (link.closest("#apps")) return "apps";
    if (link.closest("#answers")) return "answers";
    if (link.closest("#services")) return "services";
    if (link.closest("#milepost")) return "milepost";
    if (link.closest("#security")) return "security";
    if (link.closest("#contact") || link.closest(".contact")) return "contact";
    if (link.closest(".site-footer")) return "footer";
    return "page";
  }

  function pageContext(canonicalPath) {
    const path = (canonicalPath || "/").toLowerCase();
    if (path === "/central/" || path === "/central/index.html") return { category: "central_preview" };

    if (path === "/" || path === "/index.html") return PAGE_CONTEXTS.home;
    if (
      path === "/8-west-it-365" ||
      path === "/8-west-it-365/" ||
      path === "/8-west-it-365/index.html"
    ) {
      return PAGE_CONTEXTS.productLanding;
    }
    if (path === "/trail" || path === "/trail/" || path === "/trail/index.html") {
      return PAGE_CONTEXTS.trail;
    }
    if (path === "/pricing.html") return PAGE_CONTEXTS.pricing;
    if (path === "/services.html") return PAGE_CONTEXTS.services;
    if (path === "/service-area.html") return PAGE_CONTEXTS.serviceArea;
    if (path === "/signin.html") return PAGE_CONTEXTS.signin;
    if (path === "/privacy.html") return PAGE_CONTEXTS.privacy;
    if (path === "/blog" || path === "/blog/" || path === "/blog/index.html") {
      return PAGE_CONTEXTS.blogIndex;
    }
    if (path.indexOf("/blog/posts/") === 0) return PAGE_CONTEXTS.blogPost;
    return PAGE_CONTEXTS.notFound;
  }

  function referrerContext() {
    if (!document.referrer) return REFERRER_CONTEXTS.direct;

    try {
      const referrer = new URL(document.referrer);
      const host = referrer.hostname.toLowerCase();

      if (ALLOWED_HOSTS.indexOf(host) !== -1) return REFERRER_CONTEXTS.sameSite;
      if (/(^|\.)google\.[a-z.]+$/.test(host)) return REFERRER_CONTEXTS.google;
      if (host === "bing.com" || host.endsWith(".bing.com")) return REFERRER_CONTEXTS.bing;
      if (host === "duckduckgo.com" || host.endsWith(".duckduckgo.com")) {
        return REFERRER_CONTEXTS.duckduckgo;
      }
      if (host === "yahoo.com" || host.endsWith(".yahoo.com")) return REFERRER_CONTEXTS.yahoo;
      if (host === "search.brave.com") return REFERRER_CONTEXTS.brave;
      if (host === "ecosia.org" || host.endsWith(".ecosia.org")) return REFERRER_CONTEXTS.ecosia;
      if (host === "linkedin.com" || host.endsWith(".linkedin.com")) {
        return REFERRER_CONTEXTS.linkedin;
      }
      if (host === "facebook.com" || host.endsWith(".facebook.com")) {
        return REFERRER_CONTEXTS.facebook;
      }
      if (host === "instagram.com" || host.endsWith(".instagram.com")) {
        return REFERRER_CONTEXTS.instagram;
      }
      if (host === "reddit.com" || host.endsWith(".reddit.com")) return REFERRER_CONTEXTS.reddit;
      if (host === "x.com" || host === "twitter.com" || host.endsWith(".twitter.com")) {
        return REFERRER_CONTEXTS.x;
      }
    } catch (_) {
      return REFERRER_CONTEXTS.other;
    }

    return REFERRER_CONTEXTS.other;
  }

  function privacySafePage() {
    const canonical = document.querySelector('link[rel="canonical"][href]');
    if (!canonical) return FALLBACK_PAGE;

    try {
      const page = new URL(canonical.getAttribute("href"));
      const allowedHost = ALLOWED_HOSTS.indexOf(page.hostname.toLowerCase()) !== -1;
      if (page.protocol !== "https:" || page.port || !allowedHost) return FALLBACK_PAGE;

      const path = page.pathname || "/";
      return { location: page.origin + path, path: path };
    } catch (_) {
      return FALLBACK_PAGE;
    }
  }

  function prepareGoogleTag() {
    window.dataLayer = window.dataLayer || [];
    window.gtag = window.gtag || function gtag() {
      window.dataLayer.push(arguments);
    };

    if (consentDefaultsSet) return;

    window.gtag("consent", "default", {
      analytics_storage: CONSENT_DENIED,
      ad_storage: CONSENT_DENIED,
      ad_user_data: CONSENT_DENIED,
      ad_personalization: CONSENT_DENIED,
      functionality_storage: CONSENT_DENIED,
      personalization_storage: CONSENT_DENIED,
      security_storage: CONSENT_DENIED,
      wait_for_update: 500
    });
    window.gtag("set", "ads_data_redaction", true);
    consentDefaultsSet = true;
  }

  function updateGoogleConsent(analyticsStorage) {
    prepareGoogleTag();
    window.gtag("consent", "update", {
      analytics_storage: analyticsStorage,
      ad_storage: CONSENT_DENIED,
      ad_user_data: CONSENT_DENIED,
      ad_personalization: CONSENT_DENIED,
      functionality_storage: CONSENT_DENIED,
      personalization_storage: CONSENT_DENIED,
      security_storage: CONSENT_DENIED
    });
  }

  function sendPageView(page, referrer, canonicalPage) {
    window.gtag("event", "page_view", {
      environment: "production",
      page_category: page.category,
      page_location: canonicalPage.location,
      page_referrer: referrer.location,
      referrer_category: referrer.category
    });
  }

  function loadGoogleTag() {
    if (googleTagRequested || consentState !== CONSENT_GRANTED) return;
    if (!isProductionHost() || !measurementIdConfigured()) return;

    googleTagRequested = true;
    const canonicalPage = privacySafePage();
    const page = pageContext(canonicalPage.path);
    const referrer = referrerContext();

    const script = document.createElement("script");
    script.async = true;
    script.src = GOOGLE_TAG_SCRIPT + encodeURIComponent(GA4_MEASUREMENT_ID);
    document.head.appendChild(script);

    window.gtag("js", new Date());
    window.gtag("config", GA4_MEASUREMENT_ID, {
      allow_google_signals: false,
      allow_ad_personalization_signals: false,
      send_page_view: false,
      cookie_flags: "SameSite=Lax;Secure",
      page_location: canonicalPage.location,
      page_referrer: referrer.location,
      page_title: page.category
    });
    sendPageView(page, referrer, canonicalPage);
  }

  function trackEvent(name, data) {
    if (consentState !== CONSENT_GRANTED || !googleTagRequested) return;

    try {
      window.gtag(
        "event",
        name,
        Object.assign({ environment: "production" }, data || {})
      );
    } catch (_) {
      // Analytics must never interrupt navigation or contact actions.
    }
  }

  function trackApprovedLink(link) {
    const href = link.getAttribute("href") || "";
    const area = sourceArea(link);
    if (href === "/central/") {
      trackEvent("central_explored", { source_area: area, product: "central" });
      return;
    }
    if (document.body.classList.contains("central-site") && href === "#coverage") {
      trackEvent("central_coverage_viewed", { source_area: area, product: "central" });
      return;
    }
    if (href === "https://central.8westit.com/") {
      trackEvent("central_signin_clicked", { source_area: area, product: "central" });
      return;
    }

    if (href === "#contact" || href === "/#contact") {
      trackEvent("consultation_button_clicked", { source_area: area });
      return;
    }

    if (/^https:\/\/id\.8westit\.com\/signup\.php/i.test(href)) {
      trackEvent("signup_link_clicked", { source_area: area, plan: planFrom(href) });
      return;
    }

    if (/^https:\/\/id\.8westit\.com/i.test(href)) {
      trackEvent("suite_signin_clicked", { source_area: area });
      return;
    }

    if (/^https:\/\/safeharbor\.8westit\.com/i.test(href)) {
      trackEvent("sandbox_opened", { source_area: area });
      return;
    }

    if (/^https:\/\/8wt\.8westit\.com\/?(?:$|[?#])/i.test(href)) {
      trackEvent("trail_game_opened", { source_area: area });
      return;
    }

    if (/^mailto:sales@/i.test(href)) {
      trackEvent("sales_email_clicked", { source_area: area });
      return;
    }

    if (/^mailto:/i.test(href)) {
      trackEvent("contact_email_clicked", { source_area: area });
      return;
    }

    if (/^https:\/\/support\.8westit\.com\/?(?:$|[?#])/i.test(href)) {
      trackEvent("milepost_login_clicked", { source_area: area });
      return;
    }

    if (href === "/pricing.html" || href === "pricing.html" || href === "#pricing" || href === "/8-west-it-365/#pricing" || href === "/pricing.html#msp-plans") {
      trackEvent("pricing_link_clicked", { source_area: area });
      return;
    }

    if (href === "/services.html" || href === "services.html") {
      trackEvent("service_link_clicked", {
        destination_category: "services",
        source_area: area
      });
      return;
    }

    if (href === "/service-area.html" || href === "service-area.html") {
      trackEvent("service_link_clicked", {
        destination_category: "service_area",
        source_area: area
      });
      return;
    }

    if (href === "#security" || href === "/#security") {
      trackEvent("service_link_clicked", {
        destination_category: "security",
        source_area: area
      });
      return;
    }

    if (href === "/blog/" || href.indexOf("/blog/") === 0) {
      trackEvent("blog_link_clicked", { source_area: area });
    }
  }

  function attachEvents() {
    if (eventsAttached) return;

    document.addEventListener("click", function (event) {
      const target = event.target;
      const link = target && target.closest ? target.closest("a[href]") : null;
      if (link) trackApprovedLink(link);
    });
    const completedExamples = new Set();
    document.addEventListener("westy:example-completed", function (event) {
      const example = event.detail && event.detail.example;
      if (["reply", "device", "onboarding"].indexOf(example) === -1 || completedExamples.has(example)) return;
      completedExamples.add(example);
      trackEvent("westy_example_completed", { example: example });
    });
    document.addEventListener("westy:inquiry-accepted", function (event) {
      const kind = event.detail && event.detail.kind;
      if (["consultation", "walkthrough"].indexOf(kind) === -1) return;
      trackEvent("inquiry_submitted", { inquiry_kind: kind });
    });
    eventsAttached = true;
  }

  function readStoredConsent() {
    try {
      const stored = window.localStorage.getItem(CONSENT_STORAGE_KEY);
      if (stored === CONSENT_GRANTED || stored === CONSENT_DENIED) return stored;
    } catch (_) {
      // Storage may be unavailable in a hardened or private browser.
    }
    return CONSENT_UNSET;
  }

  function storeConsent(value) {
    try {
      window.localStorage.setItem(CONSENT_STORAGE_KEY, value);
    } catch (_) {
      // The safe fallback is session-only consent with no Google tag on reload.
    }
  }

  function appendText(element, value) {
    element.appendChild(document.createTextNode(value));
  }

  function makeElement(tagName, className, copy) {
    const element = document.createElement(tagName);
    if (className) element.className = className;
    if (copy) appendText(element, copy);
    return element;
  }

  function currentChoiceLabel() {
    if (consentState === CONSENT_GRANTED) return "Current choice: analytics allowed.";
    if (consentState === CONSENT_DENIED) return "Current choice: analytics declined.";
    return "Current choice: not selected. Analytics are off.";
  }

  function updatePreferenceStatus() {
    const statuses = document.querySelectorAll("[data-analytics-preference-status]");
    statuses.forEach(function (status) {
      while (status.firstChild) status.removeChild(status.firstChild);
      appendText(status, currentChoiceLabel());
    });
  }

  function closeConsentPrompt() {
    if (!consentPrompt) return;
    consentPrompt.remove();
    consentPrompt = null;
  }

  function applyConsentChoice(value) {
    const reloadAfterWithdrawal =
      value === CONSENT_DENIED && googleTagRequested;

    consentState = value;
    storeConsent(value);

    if (isProductionHost()) {
      updateGoogleConsent(value);
      if (value === CONSENT_GRANTED) loadGoogleTag();
    }

    if (reloadAfterWithdrawal) {
      window.location.reload();
      return;
    }

    updatePreferenceStatus();
    closeConsentPrompt();
  }

  function showConsentPrompt(focusPrompt) {
    if (consentPrompt) {
      if (focusPrompt) consentPrompt.focus();
      return;
    }

    const panel = makeElement("section", "analytics-consent");
    panel.setAttribute("role", "dialog");
    panel.setAttribute("aria-modal", "false");
    panel.setAttribute("aria-labelledby", "analytics-consent-title");
    panel.setAttribute("aria-describedby", "analytics-consent-copy");
    panel.setAttribute("tabindex", "-1");

    const body = makeElement("div", "analytics-consent__body");
    const copy = makeElement("div", "analytics-consent__copy");
    const title = makeElement("h2", "analytics-consent__title", "Your analytics choice");
    title.id = "analytics-consent-title";
    const explanation = makeElement(
      "p",
      "",
      "Allow privacy-bounded Google Analytics to help us understand which parts of 8 West IT are useful. The Google tag stays off unless you allow it, and advertising features stay disabled."
    );
    explanation.id = "analytics-consent-copy";
    const privacyLink = makeElement("a", "analytics-consent__link", "Read the privacy policy");
    privacyLink.href = "/privacy.html#analytics-preferences";
    copy.appendChild(title);
    copy.appendChild(explanation);
    copy.appendChild(privacyLink);

    const actions = makeElement("div", "analytics-consent__actions");
    const decline = makeElement("button", "button button-secondary", "Decline analytics");
    decline.type = "button";
    decline.addEventListener("click", function () {
      applyConsentChoice(CONSENT_DENIED);
    });
    const allow = makeElement("button", "button button-primary", "Allow analytics");
    allow.type = "button";
    allow.addEventListener("click", function () {
      applyConsentChoice(CONSENT_GRANTED);
    });
    actions.appendChild(decline);
    actions.appendChild(allow);

    body.appendChild(copy);
    body.appendChild(actions);
    panel.appendChild(body);
    document.body.appendChild(panel);
    consentPrompt = panel;

    if (focusPrompt) panel.focus();
  }

  function attachPreferenceControls() {
    const controls = document.querySelectorAll("[data-analytics-preferences]");
    controls.forEach(function (control) {
      control.addEventListener("click", function () {
        showConsentPrompt(true);
      });
    });
  }

  function initializeAnalytics() {
    consentState = readStoredConsent();
    attachPreferenceControls();
    updatePreferenceStatus();

    if (isProductionHost()) {
      prepareGoogleTag();
      attachEvents();
      if (consentState === CONSENT_GRANTED) {
        updateGoogleConsent(CONSENT_GRANTED);
        loadGoogleTag();
      }
    }

    if (consentState === CONSENT_UNSET) showConsentPrompt(false);
  }

  if (document.readyState === "loading") {
    document.addEventListener("DOMContentLoaded", initializeAnalytics, { once: true });
  } else {
    initializeAnalytics();
  }
})();
