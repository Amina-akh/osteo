import * as THREE from "https://unpkg.com/three@0.165.0/build/three.module.js";

function prefersReducedMotion() {
  return window.matchMedia("(prefers-reduced-motion: reduce)").matches;
}

function prefersSaveData() {
  const c = navigator.connection;
  return Boolean(c && c.saveData);
}

function isLowEndDevice() {
  const mem = navigator.deviceMemory || 0;
  const cores = navigator.hardwareConcurrency || 0;
  return (mem && mem <= 4) || (cores && cores <= 4);
}

function clamp(n, a, b) {
  return Math.max(a, Math.min(b, n));
}

const canvas = document.getElementById("hero-3d");
if (!canvas) {
  // no-op
} else if (prefersReducedMotion() || prefersSaveData()) {
  canvas.style.display = "none";
} else {
  const renderer = new THREE.WebGLRenderer({
    canvas,
    antialias: !isLowEndDevice(),
    alpha: true,
    powerPreference: "low-power",
  });
  renderer.setClearColor(0x000000, 0);
  renderer.outputColorSpace = THREE.SRGBColorSpace;
  renderer.toneMapping = THREE.ACESFilmicToneMapping;
  renderer.toneMappingExposure = 1.0;

  const scene = new THREE.Scene();

  const camera = new THREE.PerspectiveCamera(40, 1, 0.01, 20);
  camera.position.set(0, 0.1, 3.1);
  scene.add(camera);

  // Soft “glass” object with warm rim light.
  const geo = new THREE.IcosahedronGeometry(1.05, 3);
  const mat = new THREE.MeshPhysicalMaterial({
    color: 0xffffff,
    metalness: 0.12,
    roughness: 0.18,
    transmission: 0.92,
    thickness: 0.6,
    ior: 1.35,
    clearcoat: 0.65,
    clearcoatRoughness: 0.12,
  });
  const mesh = new THREE.Mesh(geo, mat);
  mesh.position.set(0.25, 0.05, 0);
  scene.add(mesh);

  // Lights: warm key + cool fill + red accent.
  const amb = new THREE.AmbientLight(0xffffff, 0.55);
  scene.add(amb);

  const key = new THREE.DirectionalLight(0xfff3eb, 1.25);
  key.position.set(2.2, 1.2, 2.8);
  scene.add(key);

  const fill = new THREE.DirectionalLight(0xf7f7ff, 0.75);
  fill.position.set(-2.2, -0.4, 1.8);
  scene.add(fill);

  const accent = new THREE.PointLight(0xd42028, 1.15, 9, 2);
  accent.position.set(0.8, 0.6, 1.2);
  scene.add(accent);

  const glow = new THREE.PointLight(0xd42028, 0.75, 7, 2);
  glow.position.set(-0.8, -0.5, 1.4);
  scene.add(glow);

  let raf = 0;
  let running = true;
  let targetRX = 0;
  let targetRY = 0;

  function resize() {
    const rect = canvas.getBoundingClientRect();
    const w = Math.max(1, Math.floor(rect.width));
    const h = Math.max(1, Math.floor(rect.height));
    const dprBase = Math.min(window.devicePixelRatio || 1, 2);
    const dpr = isLowEndDevice() ? Math.min(dprBase, 1.35) : dprBase;
    renderer.setPixelRatio(dpr);
    renderer.setSize(w, h, false);
    camera.aspect = w / h;
    camera.updateProjectionMatrix();
  }

  function onPointerMove(e) {
    const rect = canvas.getBoundingClientRect();
    const x = (e.clientX - rect.left) / Math.max(1, rect.width);
    const y = (e.clientY - rect.top) / Math.max(1, rect.height);
    targetRY = (x - 0.5) * 0.8;
    targetRX = (y - 0.5) * 0.55;
  }

  function onScroll() {
    const y = window.scrollY || 0;
    const t = clamp(y / 520, 0, 1);
    mesh.position.x = 0.25 + t * 0.18;
    mesh.position.y = 0.05 - t * 0.08;
    accent.intensity = 1.15 - t * 0.35;
  }

  function frame(now) {
    if (!running) return;
    const t = now * 0.0006;
    mesh.rotation.y += 0.0065;
    mesh.rotation.x += 0.0045;
    mesh.rotation.x += (targetRX - mesh.rotation.x) * 0.035;
    mesh.rotation.y += (targetRY - mesh.rotation.y) * 0.03;

    // gentle breathing light
    glow.intensity = 0.6 + Math.sin(t) * 0.18;
    renderer.render(scene, camera);
    raf = window.requestAnimationFrame(frame);
  }

  const io = new IntersectionObserver(
    (entries) => {
      const e = entries[0];
      running = Boolean(e && e.isIntersecting);
      if (running) {
        resize();
        onScroll();
        if (!raf) raf = window.requestAnimationFrame(frame);
      } else if (raf) {
        window.cancelAnimationFrame(raf);
        raf = 0;
      }
    },
    { root: null, threshold: 0.06 }
  );
  io.observe(canvas);

  window.addEventListener("resize", resize, { passive: true });
  window.addEventListener("scroll", onScroll, { passive: true });
  window.addEventListener("pointermove", onPointerMove, { passive: true });

  resize();
  onScroll();
}

