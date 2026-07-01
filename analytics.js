(function () {
  "use strict";

  /*
    8 West IT Frontdoor Analytics Readiness

    This file is intentionally privacy-safe by default.

    Google Analytics is NOT active unless a real GA4 Measurement ID is added.
    Replace the placeholder below only after the GA4 property is created and
    privacy review is complete.

    Example GA4 Measurement ID format:
    G-XXXXXXXXXX
  */

  const GA_MEASUREMENT_ID = "G-REPLACE-WITH-REAL-ID";

  const analyticsEnabled =
    typeof GA_MEASUREMENT_ID === "string" &&
    GA_MEASUREMENT_ID.startsWith("G-") &&
    GA_MEASUREMENT_ID !== "G-REPLACE-WITH-REAL-ID";

  function loadGoogleTag(measurementId) {
    const script = document.createElement("script");
    script.async = true;
    script.src = "https://www.googletagmanager.com/gtag/js?id=" + encodeURIComponent(measurementId);
    document.head.appendChild(script);

    window.dataLayer = window.dataLayer || [];
    window.gtag = function gtag() {
      window.dataLayer.push(arguments);
    };

    window.gtag("js", new Date());
    window.gtag("config", measurementId, {
      anonymize_ip: true
    });
  }

  function trackEvent(eventName, params) {
    if (!analyticsEnabled || typeof window.gtag !== "function") {
      return;
    }

    window.gtag("event", eventName, params || {});
  }

  function getLinkLabel(link) {
    return (
      link.getAttribute("aria-label") ||
      link.textContent ||
      link.href ||
      "unknown_link"
    ).trim();
  }

  function attachContactTracking() {
    const contactLinks = document.querySelectorAll('a[href^="mailto:"]');

    contactLinks.forEach(function (link) {
      link.addEventListener("click", function () {
        trackEvent("contact_click", {
          link_text: getLinkLabel(link),
          link_url: link.href
        });
      });
    });
  }

  function attachOutboundTracking() {
    const currentHost = window.location.hostname;
    const links = document.querySelectorAll("a[href^='http']");

    links.forEach(function (link) {
      try {
        const linkHost = new URL(link.href).hostname;

        if (linkHost && linkHost !== currentHost) {
          link.addEventListener("click", function () {
            trackEvent("outbound_link_click", {
              link_text: getLinkLabel(link),
              link_url: link.href
            });
          });
        }
      } catch (error) {
        // Ignore malformed URLs. The internet made them, not us.
      }
    });
  }

  function initAnalyticsReadiness() {
    if (analyticsEnabled) {
      loadGoogleTag(GA_MEASUREMENT_ID);
    }

    attachContactTracking();
    attachOutboundTracking();
  }

  if (document.readyState === "loading") {
    document.addEventListener("DOMContentLoaded", initAnalyticsReadiness);
  } else {
    initAnalyticsReadiness();
  }
})();