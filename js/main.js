(function () {
  "use strict";

  var suggestionTimer = null;
  var SUGGESTIONS = [
    "В первом сообщении добавьте одну фразу: что для вас значит «стало легче», так я точнее настрою темп и контакт, без лишних догадок.",
    "Напишите, какой у вас сейчас ритм дня (смены, экран, спорт, бессонница), это часть контекста, не «лишняя информация».",
    "Если не любите неожиданные касания, скажите прямо в чате: подстрою присутствие рук так, чтобы нервная система не «на дыбах».",
    "Можете обозначить цель на 1–2 недели в одном предложении, не план лечения, а бытовой ориентир: сон, работа, прогулки.",
    "Если важна тишина на приёме, напишите «нужен минимум слов»: я оставлю больше пространства под ваше дыхание.",
  ];

  function randomSuggestion() {
    return SUGGESTIONS[Math.floor(Math.random() * SUGGESTIONS.length)];
  }

  function clearSuggestionTimer() {
    if (suggestionTimer) {
      clearTimeout(suggestionTimer);
      suggestionTimer = null;
    }
  }

  function hideSuggestion() {
    var box = document.getElementById("wizard-suggestion");
    var txt = document.getElementById("wizard-suggestion-text");
    if (box) box.hidden = true;
    if (txt) txt.textContent = "";
  }

  function scheduleSuggestion() {
    clearSuggestionTimer();
    var box = document.getElementById("wizard-suggestion");
    var txt = document.getElementById("wizard-suggestion-text");
    if (!box || !txt) return;
    hideSuggestion();
    suggestionTimer = setTimeout(function () {
      txt.textContent = randomSuggestion();
      box.hidden = false;
      suggestionTimer = null;
    }, 2600);
  }

  var toggle = document.querySelector(".menu-toggle");
  var mobile = document.getElementById("mobile-nav");
  if (toggle && mobile) {
    toggle.addEventListener("click", function () {
      var open = toggle.getAttribute("aria-expanded") === "true";
      toggle.setAttribute("aria-expanded", open ? "false" : "true");
      if (open) mobile.setAttribute("hidden", "");
      else mobile.removeAttribute("hidden");
    });
    mobile.querySelectorAll("a").forEach(function (a) {
      a.addEventListener("click", function () {
        toggle.setAttribute("aria-expanded", "false");
        mobile.setAttribute("hidden", "");
      });
    });
  }

  var dockLinks = document.querySelectorAll("[data-dock]");
  var dockSections = ["home", "wizard", "availability", "prices", "booking"];
  function updateDockActive() {
    if (!dockLinks.length) return;
    if (document.body.classList.contains("js-screen-nav")) {
      var cur = document.body.dataset.appScreen || "home";
      var dockable = { home: 1, wizard: 1, availability: 1, prices: 1, booking: 1 };
      dockLinks.forEach(function (a) {
        var id = (a.getAttribute("href") || "").replace("#", "");
        if (id === "top") id = "home";
        a.classList.toggle("is-active", dockable[id] && id === cur);
      });
      return;
    }
    var y = window.scrollY + window.innerHeight * 0.26;
    var current = "home";
    for (var i = 0; i < dockSections.length; i++) {
      var el = document.getElementById(dockSections[i]);
      if (!el) continue;
      var top = el.getBoundingClientRect().top + window.scrollY;
      if (top <= y) current = dockSections[i];
    }
    dockLinks.forEach(function (a) {
      var id = (a.getAttribute("href") || "").replace("#", "");
      if (id === "top") id = "home";
      a.classList.toggle("is-active", id === current);
    });
  }
  updateDockActive();
  window.addEventListener("scroll", updateDockActive, { passive: true });
  window.addEventListener("resize", updateDockActive);

  var chips = document.querySelectorAll("#wizard-chips .chip");
  var wizardRun = document.getElementById("wizard-run");
  var wizardReset = document.getElementById("wizard-reset");
  var wizardResult = document.getElementById("wizard-result");
  var wizardTitle = document.getElementById("wizard-result-title");
  var wizardText = document.getElementById("wizard-result-text");
  var wizardPrice = document.getElementById("wizard-result-price");
  var wizardSlot = document.getElementById("wizard-result-slot");
  var wizardWa = document.getElementById("wizard-wa");
  var wizardWaMsg = document.getElementById("wizard-wa-msg");

  function hasKey(keys, k) {
    return keys.indexOf(k) !== -1;
  }

  function clearSlotPick() {
    document.querySelectorAll(".slot-chip").forEach(function (el) {
      el.classList.remove("slot-chip--pick");
    });
  }

  function pickSlot(id) {
    clearSlotPick();
    var el = document.getElementById("slot-" + id);
    if (el) el.classList.add("slot-chip--pick");
  }

  function recommendOne(keys) {
    var n = keys.length;
    var first = hasKey(keys, "first");
    var rep = hasKey(keys, "repeat");
    var spine = hasKey(keys, "spine");
    var head = hasKey(keys, "head");
    var stress = hasKey(keys, "stress");
    var fatigue = hasKey(keys, "fatigue");
    var hormone = hasKey(keys, "hormone");

    var out = {
      title: "",
      text: "",
      price: "",
      slotLabel: "",
      slotId: "a",
      waLine: "",
    };

    if (first && head && fatigue) {
      out.title = "Первичный приём, голова и усталость";
      out.text =
        "Первый контакт и смешанный запрос: виски/шея плюс «батарейка села». Стартую с целостной диагностики и спокойного темпа, чтобы нервная система не ушла в перегруз.";
      out.price = "Ориентир по цене: 7 000 – 12 000 ₽ (60–90 мин).";
      out.slotLabel = "Лучше взять более длинное окно, вечер или выходной.";
      out.slotId = "a";
      out.waLine =
        "Здравствуйте! Первый раз у остеопата, болит голова и сильная усталость, навигатор предложил первичный приём. Хочу записаться.";
      return out;
    }
    if (first && head && !fatigue) {
      out.title = "Первичный приём, с головой";
      out.text =
        "Если виски/шея на переднем плане и вы впервые, важно спокойно собрать историю и посмотреть шею в связке с плечами и дыханием, без резких тестов.";
      out.price = "Ориентир по цене: 7 000 – 12 000 ₽.";
      out.slotLabel = "Подойдёт время, когда после приёма не нужно сразу в экран.";
      out.slotId = "b";
      out.waLine =
        "Здравствуйте! Первый приём, беспокоит голова, хочу записаться по навигатору с сайта.";
      return out;
    }
    if (first && fatigue && !head) {
      out.title = "Первичный или биодинамика";
      out.text =
        "Усталость «в теле» без выраженной головной боли на первом плане, часто нужен и разбор истории, и мягкий угол через ритм; уточню в чате, сколько времени взять.";
      out.price = "Ориентир: 7 000 – 15 000 ₽ в зависимости от формата.";
      out.slotLabel = "Можно начать с середины недели — см. окна ниже.";
      out.slotId = "b";
      out.waLine =
        "Здравствуйте! Первый раз, очень устала в теле, навигатор предложил разобрать формат. Хочу записаться.";
      return out;
    }
    if (first && stress) {
      out.title = "Первичный приём, с тревогой";
      out.text =
        "Тревога и стресс, это уже часть картины тела. На старте важно заранее обозначить контакт: темп, слова, паузы, я подстроюсь под вашу нервную систему.";
      out.price = "Ориентир по цене: 7 000 – 12 000 ₽.";
      out.slotLabel = "Удобен день, когда после сеанса не нужны толпы и срочные дедлайны.";
      out.slotId = "c";
      out.waLine =
        "Здравствуйте! Первый приём, много стресса и тревоги, хочу записаться, как подсказал навигатор.";
      return out;
    }
    if (first && hormone) {
      out.title = "Первичный приём, таз и цикл";
      out.text =
        "Запросы цикла и таза требуют аккуратного сбора контекста и, при необходимости, связки с наблюдением врача. Начинаем с мягкой диагностики и ясных границ.";
      out.price = "Ориентир по цене: 7 000 – 12 000 ₽.";
      out.slotLabel = "Логичнее не торопиться, выберите окно с запасом времени.";
      out.slotId = "a";
      out.waLine =
        "Здравствуйте! Первичный приём, вопросы по тазу и циклу, хочу записаться.";
      return out;
    }
    if (rep && spine && head && n <= 4) {
      out.title = "Повторный или удлинённый сеанс";
      out.text =
        "Мы уже знакомы, и запрос одновременно по шее/спине и голове, иногда лучше чуть больше времени на связку зон, чем «быстрый точечный» формат.";
      out.price = "Ориентир: 5 000 – 9 000 ₽ или дольше по согласованию.";
      out.slotLabel = "Посмотрите дневные окна, проще интегрировать отклик.";
      out.slotId = "b";
      out.waLine =
        "Здравствуйте! Был приём раньше, сейчас спина и голова, хочу повторную запись.";
      return out;
    }
    if (head && hormone && !first) {
      out.title = "Связка голова, гормональный фон";
      out.text =
        "Без фантазий про «всё из-за гормонов»: смотрим на тело целиком и при необходимости направляю к врачу. Формат подбираем после короткого уточнения в чате.";
      out.price = "Ориентир: 7 000 – 12 000 ₽.";
      out.slotLabel = "Любое из окон ниже, в сообщении можно расписать цикл.";
      out.slotId = "c";
      out.waLine =
        "Здравствуйте! Голова и вопросы по циклу/тазу, хочу обсмотреть приём.";
      return out;
    }
    if (head && stress && !first) {
      out.title = "Биодинамика или повторный";
      out.text =
        "Голова на фоне стресса часто просит и мягкую работу с тканями, и больше тишины для нервной системы, сравним два варианта в переписке.";
      out.price = "Ориентир: 5 000 – 15 000 ₽.";
      out.slotLabel = "Выберите удобное окно ниже — отмечу, что смотреть в первую очередь.";
      out.slotId = "b";
      out.waLine =
        "Здравствуйте! Голова и стресс после навигатора, хочу записаться.";
      return out;
    }
    if (fatigue && head && !first) {
      out.title = "Усталость и голова, не первый раз";
      out.text =
        "Если приёмы уже были, можно короче собрать контекст и уйти в мягкий ритм, иногда ближе биодинамика, иногда остеопатический повтор; напишите, что откликалось раньше.";
      out.price = "Ориентир: 5 000 – 15 000 ₽.";
      out.slotLabel = "Середина недели часто комфортнее по нагрузке до/после.";
      out.slotId = "b";
      out.waLine =
        "Здравствуйте! Уже был приём, сейчас усталость и голова, хочу записаться.";
      return out;
    }

    if (first || n >= 4 || (spine && head) || (hormone && (stress || fatigue || spine))) {
      out.title = "Первичный приём";
      out.text =
        "Нужен спокойный разбор истории и целостная диагностика руками, так выглядит старт, если запрос смешанный или вы впервые.";
      out.price = "Ориентир по цене: 7 000 – 12 000 ₽ (60–90 мин).";
      out.slotLabel = "Логично занять более длинное окно, например ближайший вечер.";
      out.slotId = "a";
      out.waLine =
        "Здравствуйте! По навигатору мне подошёл первичный приём. Хочу записаться и уточнить детали.";
    } else if (rep && n <= 3 && (spine || head) && !stress && !fatigue) {
      out.title = "Повторный сеанс";
      out.text =
        "Если мы уже знакомы и запрос локальный (шея/спина/голова без выраженного стресса), чаще достаточно повторного формата.";
      out.price = "Ориентир по цене: 5 000 – 9 000 ₽.";
      out.slotLabel = "Можно выбрать дневное окно, обычно комфортнее для поддержки.";
      out.slotId = "b";
      out.waLine =
        "Здравствуйте! По навигатору подходит повторный сеанс. Хочу записаться.";
    } else if ((stress || fatigue) && !(spine || head || hormone)) {
      out.title = "Биодинамическая сессия";
      out.text =
        "Когда на первом плане усталость, тревога и «перегруз нервной системы», чаще уместен спокойный биодинамический угол.";
      out.price = "Ориентир по цене: 8 000 – 15 000 ₽.";
      out.slotLabel = "Подойдёт спокойное время в середине недели, меньше шума до и после.";
      out.slotId = "b";
      out.waLine =
        "Здравствуйте! Навигатор предложил биодинамическую сессию. Хочу записаться.";
    } else if (stress || fatigue) {
      out.title = "Первичный или биодинамика";
      out.text =
        "Сочетание «тело + нервная система» часто требует и диагностики, и мягкого углубления, уточню в чате, что ближе по времени.";
      out.price = "Цена: ориентир 7 000 – 15 000 ₽ в зависимости от выбранного формата.";
      out.slotLabel = "Нажмите любое время ниже — в сообщении можно попросить сравнить два формата.";
      out.slotId = "c";
      out.waLine =
        "Здравствуйте! Навигатор показал вариант между первичным и биодинамикой, хочу обсудить.";
    } else {
      out.title = "Первичный приём";
      out.text =
        "Универсальный безопасный старт: соберём контекст и поймём, какой ритм работы вам комфортнее.";
      out.price = "Ориентир по цене: 7 000 – 12 000 ₽.";
      out.slotLabel = "Рекомендую ближайшее свободное окно ниже.";
      out.slotId = "a";
      out.waLine =
        "Здравствуйте! Хочу записаться на первичный приём после навигатора на сайте.";
    }
    return out;
  }

  function secondVariant(keys, primary) {
    var t = (primary.title || "").toLowerCase();
    if (t.indexOf("биодинам") !== -1) {
      return {
        title: "Первичный приём",
        text: "Если нужна целостная картина тела и разбор истории с диагностикой руками, первичный формат даёт больше времени и опоры.",
        price: "Ориентир: 7 000 – 12 000 ₽ (60–90 мин).",
        slotLabel: "Удобнее взять более длинное окно, например вечернее.",
        slotId: "a",
        waLine:
          "Здравствуйте! Навигатор предложил второй вариант, первичный приём (рядом с биодинамикой). Хочу записаться.",
      };
    }
    if (t.indexOf("повтор") !== -1) {
      return {
        title: "Первичный приём",
        text: "Если давно не были или запрос снова смешанный, первичный разбор может быть уместнее, чем сразу короткий повтор.",
        price: "Ориентир: 7 000 – 12 000 ₽.",
        slotLabel: "Можно выбрать длинное окно и в чате уточнить нюансы.",
        slotId: "a",
        waLine:
          "Здравствуйте! Второй вариант навигатора, первичный приём. Хочу обсудить запись.",
      };
    }
    return {
      title: "Биодинамическая сессия",
      text: "Когда важен ритм, тишина для нервной системы и мягкое углубление без разгонной механики, этот формат часто дополняет остеопатический старт.",
      price: "Ориентир: 8 000 – 15 000 ₽.",
      slotLabel: "Часто комфортно тихое время в середине недели.",
      slotId: "b",
      waLine:
        "Здравствуйте! Навигатор предложил второй вариант, биодинамическую сессию. Хочу записаться.",
    };
  }

  function recommendTwo(keys) {
    var a = recommendOne(keys);
    var b = secondVariant(keys, a);
    if (a.title === b.title && a.waLine === b.waLine) {
      b = {
        title: "Биодинамическая сессия",
        text: "Альтернатива с акцентом на нервную систему и восстановление ритма, без давления на тело.",
        price: "Ориентир: 8 000 – 15 000 ₽.",
        slotLabel: "Середина или конец недели, меньше шума до и после.",
        slotId: "b",
        waLine:
          "Здравствуйте! Навигатор дал второй вариант, биодинамику. Хочу записаться.",
      };
    }
    return [a, b];
  }

  var lastWizardVariants = [];
  var wizardResultSingle = document.getElementById("wizard-result-single");
  var wizardResultDual = document.getElementById("wizard-result-dual");
  var wizardVariant0 = document.getElementById("wizard-variant-0");
  var wizardVariant1 = document.getElementById("wizard-variant-1");
  var wizardVariantNote = document.getElementById("wizard-variant-note");
  var wizardV0Title = document.getElementById("wizard-v0-title");
  var wizardV0Text = document.getElementById("wizard-v0-text");
  var wizardV0Price = document.getElementById("wizard-v0-price");
  var wizardV1Title = document.getElementById("wizard-v1-title");
  var wizardV1Text = document.getElementById("wizard-v1-text");
  var wizardV1Price = document.getElementById("wizard-v1-price");

  function applyWizardVariant(i) {
    var v = lastWizardVariants[i];
    if (!v || !wizardWa) return;
    pickSlot(v.slotId);
    wizardWa.href = "https://wa.me/79387824796?text=" + encodeURIComponent(v.waLine);
    if (wizardWaMsg) {
      wizardWaMsg.textContent = "Написать в WhatsApp (вариант " + (i + 1) + ")";
    }
    if (wizardVariantNote) wizardVariantNote.textContent = v.slotLabel;
    if (wizardVariant0) {
      wizardVariant0.classList.toggle("is-selected", i === 0);
      wizardVariant0.setAttribute("aria-pressed", i === 0 ? "true" : "false");
    }
    if (wizardVariant1) {
      wizardVariant1.classList.toggle("is-selected", i === 1);
      wizardVariant1.setAttribute("aria-pressed", i === 1 ? "true" : "false");
    }
  }

  if (wizardVariant0) {
    wizardVariant0.addEventListener("click", function () {
      applyWizardVariant(0);
    });
  }
  if (wizardVariant1) {
    wizardVariant1.addEventListener("click", function () {
      applyWizardVariant(1);
    });
  }

  function updateWizardMeter() {
    var skin = document.getElementById("wizard-skin");
    var fill = document.getElementById("wizard-meter-fill");
    var n = document.querySelectorAll("#wizard-chips .chip.is-on").length;
    if (fill) {
      fill.style.width = Math.min(100, 10 + n * 16) + "%";
    }
    if (skin) {
      skin.classList.toggle("wizard-skin--live", n > 0);
    }
  }

  chips.forEach(function (chip) {
    chip.addEventListener("click", function () {
      chip.classList.toggle("is-on");
      updateWizardMeter();
    });
  });
  updateWizardMeter();

  if (wizardRun && wizardResult && wizardTitle && wizardText && wizardPrice && wizardSlot && wizardWa) {
    wizardRun.addEventListener("click", function () {
      clearSuggestionTimer();
      hideSuggestion();
      var keys = [];
      document.querySelectorAll("#wizard-chips .chip.is-on").forEach(function (c) {
        keys.push(c.getAttribute("data-key"));
      });
      if (!keys.length) {
        if (wizardResultDual) wizardResultDual.hidden = true;
        if (wizardResultSingle) wizardResultSingle.hidden = false;
        wizardTitle.textContent = "Выберите хотя бы один пункт";
        wizardText.textContent = "Так навигатор поймёт контекст, даже одна отметка уже помогает.";
        wizardPrice.textContent = "";
        wizardSlot.textContent = "";
        wizardResult.hidden = false;
        clearSlotPick();
        wizardWa.href =
          "https://wa.me/79387824796?text=" + encodeURIComponent("Здравствуйте! Хочу записаться на приём.");
        if (wizardWaMsg) wizardWaMsg.textContent = "Написать в WhatsApp";
        wizardResult.scrollIntoView({ behavior: "smooth", block: "nearest" });
        return;
      }
      var pair = recommendTwo(keys);
      lastWizardVariants = pair;
      if (wizardResultSingle) wizardResultSingle.hidden = true;
      if (wizardResultDual) wizardResultDual.hidden = false;
      if (wizardV0Title) wizardV0Title.textContent = pair[0].title;
      if (wizardV0Text) wizardV0Text.textContent = pair[0].text;
      if (wizardV0Price) wizardV0Price.textContent = pair[0].price;
      if (wizardV1Title) wizardV1Title.textContent = pair[1].title;
      if (wizardV1Text) wizardV1Text.textContent = pair[1].text;
      if (wizardV1Price) wizardV1Price.textContent = pair[1].price;
      wizardResult.hidden = false;
      applyWizardVariant(0);
      wizardResult.scrollIntoView({ behavior: "smooth", block: "nearest" });
      scheduleSuggestion();
    });
  }

  if (wizardReset && wizardResult) {
    wizardReset.addEventListener("click", function () {
      chips.forEach(function (c) {
        c.classList.remove("is-on");
      });
      updateWizardMeter();
      lastWizardVariants = [];
      if (wizardResultDual) wizardResultDual.hidden = true;
      if (wizardResultSingle) wizardResultSingle.hidden = false;
      if (wizardVariant0) {
        wizardVariant0.classList.remove("is-selected");
        wizardVariant0.setAttribute("aria-pressed", "false");
      }
      if (wizardVariant1) {
        wizardVariant1.classList.remove("is-selected");
        wizardVariant1.setAttribute("aria-pressed", "false");
      }
      if (wizardVariantNote) wizardVariantNote.textContent = "";
      wizardResult.hidden = true;
      clearSlotPick();
      clearSuggestionTimer();
      hideSuggestion();
    });
  }

  var form = document.getElementById("booking-form");
  if (form) {
    form.addEventListener("submit", function (e) {
      e.preventDefault();
      var fd = new FormData(form);
      var name = (fd.get("name") || "").toString().trim();
      var contact = (fd.get("contact") || "").toString().trim();
      var message = (fd.get("message") || "").toString().trim();
      var lines = ["Здравствуйте! Хочу записаться на приём."];
      if (name) lines.push("Имя: " + name);
      if (contact) lines.push("Контакт: " + contact);
      if (message) lines.push("Комментарий: " + message);
      var text = lines.join("\n");
      var url = "https://wa.me/79387824796?text=" + encodeURIComponent(text);
      window.open(url, "_blank", "noopener,noreferrer");
    });
  }

  function waUrl(text) {
    return "https://wa.me/79387824796?text=" + encodeURIComponent(text);
  }

  var SLOT_WEEKS = [
    [
      { day: "Вт", time: "16:30", line: "Добрый день! Хочу записаться на вт 16:30 (остеопатия)." },
      { day: "Чт", time: "11:00", line: "Добрый день! Хочу записаться на чт 11:00." },
      { day: "Сб", time: "14:00", line: "Добрый день! Хочу записаться на сб 14:00." },
    ],
    [
      { day: "Пн", time: "10:00", line: "Добрый день! Хочу записаться на пн 10:00." },
      { day: "Ср", time: "15:30", line: "Добрый день! Хочу записаться на ср 15:30." },
      { day: "Пт", time: "12:15", line: "Добрый день! Хочу записаться на пт 12:15." },
    ],
    [
      { day: "Ср", time: "18:00", line: "Добрый день! Хочу записаться на ср 18:00." },
      { day: "Пт", time: "17:00", line: "Добрый день! Хочу записаться на пт 17:00." },
      { day: "Вс", time: "11:30", line: "Добрый день! Хочу записаться на вс 11:30." },
    ],
    [
      { day: "Вт", time: "12:00", line: "Добрый день! Хочу записаться на вт 12:00." },
      { day: "Чт", time: "19:00", line: "Добрый день! Хочу записаться на чт 19:00." },
      { day: "Сб", time: "10:30", line: "Добрый день! Хочу записаться на сб 10:30." },
    ],
  ];

  function applySlotWeek(weekIndex) {
    var week = SLOT_WEEKS[weekIndex] || SLOT_WEEKS[0];
    var ids = ["a", "b", "c"];
    week.forEach(function (slot, i) {
      var el = document.getElementById("slot-" + ids[i]);
      if (!el) return;
      var dayEl = el.querySelector(".slot-day");
      var timeEl = el.querySelector(".slot-time");
      if (dayEl) dayEl.textContent = slot.day;
      if (timeEl) timeEl.textContent = slot.time;
      el.href = waUrl(slot.line);
    });
    var hint = document.getElementById("slot-week-hint");
    if (hint) {
      hint.textContent =
        "Неделя " +
        (weekIndex + 1) +
        " из 4, дни примерные, время подтверждаю вручную, без лишних полей.";
    }
    document.querySelectorAll(".slot-week-dot").forEach(function (d, i) {
      d.classList.toggle("is-active", i === weekIndex);
    });
  }

  var slotRange = document.getElementById("slot-week-range");
  if (slotRange) {
    var mini = document.getElementById("slot-week-mini");
    if (mini && !mini.querySelector(".slot-week-dot")) {
      for (var di = 0; di < SLOT_WEEKS.length; di++) {
        var sp = document.createElement("button");
        sp.type = "button";
        sp.className = "slot-week-dot";
        sp.setAttribute("aria-label", "Неделя " + (di + 1));
        sp.dataset.weekIndex = String(di);
        mini.appendChild(sp);
      }
      mini.querySelectorAll(".slot-week-dot").forEach(function (btn) {
        btn.addEventListener("click", function () {
          var ix = +btn.getAttribute("data-week-index");
          slotRange.value = String(ix);
          applySlotWeek(ix);
        });
      });
    }
    slotRange.addEventListener("input", function () {
      applySlotWeek(+slotRange.value);
    });
    applySlotWeek(+slotRange.value);
  }

  document.querySelectorAll("[data-review-tab]").forEach(function (tab) {
    tab.addEventListener("click", function () {
      var cat = tab.getAttribute("data-review-tab") || "all";
      document.querySelectorAll("[data-review-tab]").forEach(function (t) {
        var on = t === tab;
        t.classList.toggle("is-active", on);
        t.setAttribute("aria-selected", on ? "true" : "false");
      });
      document.querySelectorAll(".review-card").forEach(function (card) {
        var c = card.getAttribute("data-review-cat") || "";
        card.hidden = !(cat === "all" || c === cat);
      });
    });
  });

  window.addEventListener("appscreenchange", updateDockActive);
})();
