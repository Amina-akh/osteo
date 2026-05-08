(function () {
  "use strict";

  if (window.matchMedia("(prefers-reduced-motion: reduce)").matches) return;

  var root = document.querySelector(".liquid-backdrop");
  if (!root) return;

  var ticking = false;
  function update() {
    var y = window.scrollY || 0;
    root.style.transform = "translate3d(0," + (y * 0.038).toFixed(2) + "px,0)";
    ticking = false;
  }

  window.addEventListener(
    "scroll",
    function () {
      if (!ticking) {
        ticking = true;
        window.requestAnimationFrame(update);
      }
    },
    { passive: true }
  );
})();
