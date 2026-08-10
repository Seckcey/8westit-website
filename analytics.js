(function () {
  "use strict";

  const ANALYTICS_SCRIPT = "https://analytics.8westventures.com/script.js";
  const WEBSITE_ID = "55ff5195-9059-495e-a2fc-5a707081404d";
  const ALLOWED_HOSTS = ["8westit.com", "www.8westit.com"];
  const pendingEvents = [];

  // Plans are read from a fixed list, never from the URL. A signup link is the
  // one place a query string reaches this file, and echoing an arbitrary value
  // into an event property would quietly reintroduce the free-form tracking the
  // Umami migration removed.
  const KNOWN_PLANS = ["founding", "crew", "fleet", "harbor"];

  function planFrom(href) {
    const match = /[?&]plan=([a-z]{1,16})(?:&|$)/i.exec(href);
    if (!match) return "unspecified";
    const candidate = match[1].toLowerCase();
    return KNOWN_PLANS.indexOf(candidate) === -1 ? "other" : candidate;
  }

  function sourceArea(link) {
    if (link.closest(".founding-bar")) return "founding_bar";
    if (link.closest(".site-header")) return "primary_navigation";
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

  function flushEvents() {
    if (!window.umami || typeof window.umami.track !== "function") return;

    while (pendingEvents.length) {
      const event = pendingEvents.shift();
      try {
        window.umami.track(event.name, event.data);
      } catch (_) {
        pendingEvents.length = 0;
      }
    }
  }

  function trackEvent(name, data) {
    const eventData = Object.assign({ environment: "production" }, data || {});

    if (window.umami && typeof window.umami.track === "function") {
      try {
        window.umami.track(name, eventData);
      } catch (_) {
        // Analytics must never interrupt navigation or contact actions.
      }
      return;
    }

    if (pendingEvents.length < 20) {
      pendingEvents.push({ name: name, data: eventData });
    }
  }

  function trackApprovedLink(link) {
    const href = link.getAttribute("href") || "";
    const area = sourceArea(link);

    if (href === "#contact" || href === "/#contact") {
      trackEvent("consultation_button_clicked", { source_area: area });
      return;
    }

    // The top of the funnel. Without this the whole MSP motion is invisible:
    // every signup click used to land in contact_email_clicked, where it was
    // indistinguishable from somebody emailing about a printer.
    if (/^https:\/\/id\.8westit\.com\/signup\.php/i.test(href)) {
      trackEvent("signup_started", { source_area: area, plan: planFrom(href) });
      return;
    }

    if (/^https:\/\/id\.8westit\.com/i.test(href)) {
      trackEvent("suite_signin_clicked", { source_area: area });
      return;
    }

    // The public Safeharbor sandbox — the closest thing to a product trial, and
    // worth separating from a sign-in.
    if (/^https:\/\/safeharbor\.8westit\.com/i.test(href)) {
      trackEvent("sandbox_opened", { source_area: area });
      return;
    }

    if (/^mailto:sales@/i.test(href)) {
      trackEvent("walkthrough_requested", { source_area: area });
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

    if (href === "/pricing.html" || href === "pricing.html") {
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
    document.addEventListener("click", function (event) {
      const target = event.target;
      const link = target && target.closest ? target.closest("a[href]") : null;
      if (link) trackApprovedLink(link);
    });
  }

  function loadAnalytics() {
    if (ALLOWED_HOSTS.indexOf(window.location.hostname) === -1) return;

    attachEvents();

    const script = document.createElement("script");
    script.async = true;
    script.src = ANALYTICS_SCRIPT;
    script.setAttribute("data-website-id", WEBSITE_ID);
    script.setAttribute("data-domains", ALLOWED_HOSTS.join(","));
    script.setAttribute("data-exclude-search", "true");
    script.setAttribute("data-exclude-hash", "true");
    script.addEventListener("load", flushEvents, { once: true });
    document.head.appendChild(script);
  }

  if (document.readyState === "loading") {
    document.addEventListener("DOMContentLoaded", loadAnalytics, { once: true });
  } else {
    loadAnalytics();
  }
})();
