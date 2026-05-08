(function () {
  "use strict";

  var TG_BASE = "https://t.me/marina24071";

  var tariffs = [
    {
      id: "primary",
      badge: "старт",
      title: "Первичный приём",
      meta: "60–90 мин, картина и мягкая работа",
      price: "7 000 – 12 000 ₽",
    },
    {
      id: "repeat",
      badge: "продолжение",
      title: "Повторный сеанс",
      meta: "Если мы знакомы и запрос локальный",
      price: "5 000 – 9 000 ₽",
    },
    {
      id: "bio",
      badge: "ритм",
      title: "Биодинамика",
      meta: "Нервная система и глубина присутствия",
      price: "8 000 – 15 000 ₽",
    },
    {
      id: "pack",
      badge: "курс",
      title: "Пакет 5 сеансов",
      meta: "Скидка 10–15%, количество не навязываю",
      price: "индивидуально",
    },
  ];

  function $(sel, root) {
    return (root || document).querySelector(sel);
  }

  function buildMessage(tariffId, extra) {
    var t = tariffs.find(function (x) {
      return x.id === tariffId;
    });
    if (!t) return "";
    var lines = [
      "Здравствуйте!",
      "Хочу записаться: " + t.title + " (" + t.price + ").",
    ];
    if (extra && String(extra).trim()) {
      lines.push("");
      lines.push(String(extra).trim());
    }
    return lines.join("\n");
  }

  function updateUI() {
    var form = $("#tariff-form");
    if (!form) return;
    var selected = form.querySelector('input[name="tariff"]:checked');
    var id = selected ? selected.value : "primary";
    var note = $("#note-field");
    var extra = note ? note.value : "";
    var preview = $("#message-preview");
    var linkBtn = $("#tg-open");

    var msg = buildMessage(id, extra);
    if (preview) preview.textContent = msg;

    var url = TG_BASE + "?text=" + encodeURIComponent(msg);
    if (linkBtn) linkBtn.setAttribute("href", url);

    var options = form.querySelectorAll(".tariff-option");
    options.forEach(function (opt) {
      var inp = opt.querySelector('input[type="radio"]');
      opt.classList.toggle("is-selected", inp && inp.checked);
      if (inp) opt.setAttribute("aria-checked", inp.checked ? "true" : "false");
    });
  }

  function initTariffs() {
    var form = $("#tariff-form");
    if (!form) return;
    form.addEventListener("change", updateUI);
    var note = $("#note-field");
    if (note) note.addEventListener("input", updateUI);
    updateUI();
  }

  function initLightbox() {
    var overlay = $("#lightbox");
    var imgEl = $("#lightbox-img");
    var closeBtn = $("#lightbox-close");
    if (!overlay || !imgEl) return;

    function close() {
      overlay.hidden = true;
      overlay.setAttribute("aria-hidden", "true");
      document.body.style.overflow = "";
    }

    function open(src, alt) {
      imgEl.src = src;
      imgEl.alt = alt || "Кадр для Reels";
      overlay.hidden = false;
      overlay.setAttribute("aria-hidden", "false");
      document.body.style.overflow = "hidden";
      if (closeBtn) closeBtn.focus();
    }

    document.querySelectorAll(".gen-card").forEach(function (btn) {
      btn.addEventListener("click", function () {
        var img = btn.querySelector("img");
        if (!img) return;
        open(img.src, img.alt || btn.getAttribute("aria-label"));
      });
    });

    overlay.addEventListener("click", function (e) {
      if (e.target === overlay) close();
    });
    if (closeBtn) closeBtn.addEventListener("click", close);
    document.addEventListener("keydown", function (e) {
      if (e.key === "Escape" && !overlay.hidden) close();
    });
  }

  document.addEventListener("DOMContentLoaded", function () {
    initTariffs();
    initLightbox();
  });
})();
