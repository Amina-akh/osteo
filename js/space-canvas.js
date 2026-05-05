(function () {
  "use strict";

  var canvas = document.getElementById("space-canvas");
  if (!canvas) return;

  var ctx = canvas.getContext("2d", { alpha: true });
  var w = 0;
  var h = 0;
  var dpr = 1;
  var blobs = [];
  var ribbons = [];
  var reduced = window.matchMedia("(prefers-reduced-motion: reduce)").matches;
  var raf = 0;

  function resize() {
    dpr = Math.min(window.devicePixelRatio || 1, 2);
    w = window.innerWidth;
    h = window.innerHeight;
    canvas.width = Math.floor(w * dpr);
    canvas.height = Math.floor(h * dpr);
    canvas.style.width = w + "px";
    canvas.style.height = h + "px";
    ctx.setTransform(dpr, 0, 0, dpr, 0, 0);
    initBlobs();
  }

  function initBlobs() {
    blobs.length = 0;
    ribbons.length = 0;
    var n = w < 520 ? 4 : 6;
    for (var i = 0; i < n; i++) {
      blobs.push({
        x: Math.random() * w,
        y: Math.random() * h,
        r: 130 + Math.random() * 240,
        parallax: 0.035 + Math.random() * 0.09,
        sp: 0.3 + Math.random() * 0.45,
        phase: Math.random() * Math.PI * 2,
        // warm organic hues (beige/rose), avoid cold "medical" blues
        hue: 18 + Math.random() * 28,
      });
    }
    for (var j = 0; j < 3; j++) {
      ribbons.push({
        y: h * (0.18 + j * 0.3),
        amp: 16 + j * 7,
        freq: 0.011 + j * 0.0035,
        speed: 0.12 + j * 0.04,
        phase: j * 1.6,
        alpha: 0.05 + j * 0.018,
      });
    }
  }

  function drawBlob(b, t, scroll) {
    var sx = scroll * b.parallax;
    var x = b.x + Math.sin(t * b.sp + b.phase) * 48 + sx;
    var y = b.y + Math.cos(t * b.sp * 0.85 + b.phase * 0.5) * 36 + scroll * b.parallax * 0.28;
    var g = ctx.createRadialGradient(x, y, 0, x, y, b.r);
    g.addColorStop(0, "hsla(" + b.hue + ", 78%, 70%, 0.18)");
    g.addColorStop(0.42, "hsla(" + (b.hue + 14) + ", 60%, 58%, 0.07)");
    g.addColorStop(1, "hsla(35, 35%, 98%, 0)");
    ctx.fillStyle = g;
    ctx.beginPath();
    ctx.arc(x, y, b.r, 0, Math.PI * 2);
    ctx.fill();
  }

  function drawRibbon(r, t, scroll) {
    ctx.beginPath();
    var shift = scroll * 0.045;
    for (var x = -40; x <= w + 40; x += 8) {
      var y = r.y + Math.sin(x * r.freq + t * r.speed + r.phase) * r.amp + shift * 0.18;
      if (x === -40) ctx.moveTo(x, y);
      else ctx.lineTo(x, y);
    }
    ctx.strokeStyle = "rgba(151, 99, 82," + r.alpha + ")";
    ctx.lineWidth = 1.1;
    ctx.stroke();
  }

  function frame(now) {
    if (reduced) return;
    var t = now * 0.001;
    var scroll = window.scrollY || 0;
    ctx.clearRect(0, 0, w, h);
    for (var i = 0; i < blobs.length; i++) drawBlob(blobs[i], t, scroll);
    for (var j = 0; j < ribbons.length; j++) drawRibbon(ribbons[j], t, scroll);
    raf = requestAnimationFrame(frame);
  }

  window.addEventListener("resize", resize, { passive: true });
  resize();
  if (reduced) {
    var scroll0 = window.scrollY || 0;
    var t0 = 0;
    ctx.clearRect(0, 0, w, h);
    for (var a = 0; a < blobs.length; a++) drawBlob(blobs[a], t0, scroll0);
    for (var b = 0; b < ribbons.length; b++) drawRibbon(ribbons[b], t0, scroll0);
  } else {
    raf = requestAnimationFrame(frame);
  }
})();
