(function () {
  "use strict";

  const ANALYTICS_SCRIPT = "https://analytics.8westventures.com/script.js";
  const WEBSITE_ID = "55ff5195-9059-495e-a2fc-5a707081404d";
  const ALLOWED_HOSTS = ["8westit.com", "www.8westit.com"];
  const pendingEvents = [];

  function sourceArea(link) {
    if (link.closest(".site-header")) return "primary_navigation";
    if (link.closest(".hero")) return "hero";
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

    if (/^mailto:/i.test(href)) {
      trackEvent("contact_email_clicked", { source_area: area });
      return;
    }

    if (/^https:\/\/support\.8westit\.com\/?(?:$|[?#])/i.test(href)) {
      trackEvent("milepost_login_clicked", { source_area: area });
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
