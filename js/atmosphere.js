(function () {
  "use strict";

  var canvas = document.getElementById("atmosphere");
  if (!canvas) return;

  var ctx = canvas.getContext("2d", { alpha: true });
  var particles = [];
  var reduced = window.matchMedia("(prefers-reduced-motion: reduce)").matches;
  var w = 0;
  var h = 0;
  var dpr = 1;
  var running = true;

  function prefersLowMotion() {
    return window.matchMedia("(prefers-reduced-motion: reduce)").matches;
  }

  function resize() {
    dpr = Math.min(window.devicePixelRatio || 1, 2);
    w = window.innerWidth;
    h = window.innerHeight;
    canvas.width = Math.floor(w * dpr);
    canvas.height = Math.floor(h * dpr);
    canvas.style.width = w + "px";
    canvas.style.height = h + "px";
    ctx.setTransform(dpr, 0, 0, dpr, 0, 0);
    initParticles();
  }

  function initParticles() {
    particles.length = 0;
    if (w < 1 || h < 1) return;
    var area = w * h;
    var count = Math.floor(Math.min(68, Math.max(22, area / 28000)));
    if (w < 480) count = Math.floor(count * 0.68);
    for (var i = 0; i < count; i++) {
      particles.push({
        x: Math.random() * w,
        y: Math.random() * h,
        vx: (Math.random() - 0.5) * 0.09,
        vy: (Math.random() - 0.5) * 0.09 - 0.025,
        r: Math.random() * 0.9 + 0.3,
        a: Math.random() * 0.05 + 0.018,
        tw: Math.random() * Math.PI * 2,
      });
    }
  }

  function tick() {
    if (!running) return;
    if (prefersLowMotion()) {
      ctx.clearRect(0, 0, w, h);
      running = false;
      return;
    }
    ctx.clearRect(0, 0, w, h);
    var t = performance.now() * 0.00028;
    for (var i = 0; i < particles.length; i++) {
      var p = particles[i];
      p.tw += 0.007;
      p.x += p.vx + Math.sin(p.tw) * 0.05;
      p.y += p.vy + Math.cos(p.tw * 0.7) * 0.035;
      if (p.x < -8) p.x = w + 8;
      if (p.x > w + 8) p.x = -8;
      if (p.y < -8) p.y = h + 8;
      if (p.y > h + 8) p.y = -8;
      var flicker = 0.68 + 0.32 * Math.sin(t * 2 + p.tw);
      ctx.beginPath();
      ctx.fillStyle = "rgba(125, 211, 252," + (p.a * flicker) + ")";
      ctx.arc(p.x, p.y, p.r, 0, Math.PI * 2);
      ctx.fill();
    }
    requestAnimationFrame(tick);
  }

  reduced = prefersLowMotion();
  window.addEventListener("resize", resize, { passive: true });
  resize();
  if (!reduced) requestAnimationFrame(tick);
})();
