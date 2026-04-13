(function () {
  "use strict";

  var main = document.querySelector(".app-main");
  var body = document.body;
  var backBtn = document.getElementById("screen-back");
  var mq = window.matchMedia("(max-width: 900px)");

  function screenIds() {
    return [
      "home",
      "wizard",
      "availability",
      "method",
      "help",
      "session",
      "prices",
      "matrix",
      "reviews",
      "blog",
      "booking",
      "contacts",
    ];
  }

  function isScreenNav() {
    return body.classList.contains("js-screen-nav");
  }

  function setActiveScreen(id) {
    if (!main) return;
    if (screenIds().indexOf(id) === -1) id = "home";
    main.querySelectorAll("section").forEach(function (sec) {
      sec.classList.remove("is-active-screen");
    });
    var target = document.getElementById(id);
    if (target) target.classList.add("is-active-screen");
    body.dataset.appScreen = id;
    if (backBtn) backBtn.hidden = id === "home" || !isScreenNav();
    window.scrollTo(0, 0);
    syncDock(id);
    window.dispatchEvent(new Event("appscreenchange"));
  }

  function syncDock(activeId) {
    var key = activeId === "top" ? "home" : activeId;
    document.querySelectorAll("[data-dock]").forEach(function (a) {
      var href = (a.getAttribute("href") || "").replace("#", "");
      if (href === "top") href = "home";
      a.classList.toggle("is-active", href === key);
    });
  }

  function enableScreenNav() {
    body.classList.add("js-screen-nav");
  }

  function disableScreenNav() {
    body.classList.remove("js-screen-nav");
    if (backBtn) backBtn.hidden = true;
    main.querySelectorAll("section").forEach(function (sec) {
      sec.classList.remove("is-active-screen");
    });
    delete body.dataset.appScreen;
  }

  function applyLayout() {
    if (mq.matches) {
      enableScreenNav();
      setActiveScreen(body.dataset.appScreen || "home");
    } else {
      disableScreenNav();
    }
  }

  if (backBtn) {
    backBtn.addEventListener("click", function () {
      setActiveScreen("home");
    });
  }

  document.addEventListener("click", function (e) {
    if (!mq.matches || !isScreenNav()) return;
    var a = e.target.closest("a[href^='#']");
    if (!a) return;
    var href = a.getAttribute("href");
    if (!href || href === "#") return;
    var id = href.slice(1);
    if (id === "top") id = "home";
    if (screenIds().indexOf(id) === -1) return;
    e.preventDefault();
    setActiveScreen(id);
  });

  mq.addEventListener("change", applyLayout);
  applyLayout();

  if ("IntersectionObserver" in window) {
    var obs = new IntersectionObserver(
      function (entries) {
        if (mq.matches && isScreenNav()) return;
        entries.forEach(function (en) {
          if (en.isIntersecting) en.target.classList.add("section-shell--lit");
          else en.target.classList.remove("section-shell--lit");
        });
      },
      { root: null, threshold: 0.22, rootMargin: "-7% 0px -7% 0px" }
    );
    document.querySelectorAll(".section-shell").forEach(function (el) {
      obs.observe(el);
    });
  }

  document.querySelectorAll(".price-card").forEach(function (card) {
    ["touchstart", "mousedown"].forEach(function (ev) {
      card.addEventListener(
        ev,
        function () {
          card.classList.add("is-touch-glow");
        },
        { passive: true }
      );
    });
    ["touchend", "touchcancel", "mouseup", "mouseleave"].forEach(function (ev) {
      card.addEventListener(
        ev,
        function () {
          card.classList.remove("is-touch-glow");
        },
        { passive: true }
      );
    });
  });
})();
