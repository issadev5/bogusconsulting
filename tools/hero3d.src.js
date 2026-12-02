// 3D-Bildmarke im Hero: zwei verchromte Balken + leuchtender Signal-Punkt.
// Wird mit esbuild zu assets/js/hero3d.js gebündelt (siehe tools/build-js.js).
import {
  WebGLRenderer, Scene, PerspectiveCamera, Group, Shape, ExtrudeGeometry, SphereGeometry,
  MeshPhysicalMaterial, Mesh, PMREMGenerator, ACESFilmicToneMapping, SRGBColorSpace,
  DirectionalLight, MathUtils,
} from 'three';
import { RoomEnvironment } from 'three/examples/jsm/environments/RoomEnvironment.js';

const MARK = { cx: 46.5, cy: 50 }; // Mitte der Artwork-Box (SVG-Koordinaten)

// SVG-Koordinaten (y nach unten) -> Three (y nach oben, um die Mitte zentriert)
const P = (x, y) => [x - MARK.cx, -(y - MARK.cy)];

function barShape(x, y0, y1, w) {
  const r = (y1 - y0) / 2;
  const s = new Shape();
  const rc = 2.5;
  const [ax, ay] = P(x + rc, y0);
  s.moveTo(ax, ay);
  const [bx] = P(x + w - r, y0);
  s.lineTo(bx, ay);
  // runde Kappe rechts (Halbkreis)
  const [cx, cy] = P(x + w - r, y0 + r);
  s.absarc(cx, cy, r, Math.PI / 2, -Math.PI / 2, true);
  const [dx, dy] = P(x + rc, y1);
  s.lineTo(dx, dy);
  const [ex, ey] = P(x, y1 - rc);
  s.quadraticCurveTo(...P(x, y1), ex, ey);
  const [fx, fy] = P(x, y0 + rc);
  s.lineTo(fx, fy);
  s.quadraticCurveTo(...P(x, y0), ax, ay);
  return s;
}

export function createHero(canvas, opts = {}) {
  const renderer = new WebGLRenderer({ canvas, antialias: true, alpha: true, powerPreference: 'high-performance' });
  renderer.setPixelRatio(Math.min(window.devicePixelRatio || 1, opts.maxDpr || 1.75));
  renderer.toneMapping = ACESFilmicToneMapping;
  renderer.toneMappingExposure = 1.05;
  renderer.outputColorSpace = SRGBColorSpace;

  const scene = new Scene();
  const pmrem = new PMREMGenerator(renderer);
  scene.environment = pmrem.fromScene(new RoomEnvironment(), 0.03).texture;

  const camera = new PerspectiveCamera(28, 1, 1, 2000);
  camera.position.set(0, 0, 250);

  const key = new DirectionalLight(0xffffff, 1.6);
  key.position.set(-120, 160, 200);
  scene.add(key);
  const rim = new DirectionalLight(0xffffff, 2.2);
  rim.position.set(180, -40, -160);
  scene.add(rim);

  const depth = 22;
  const extrude = { depth, bevelEnabled: true, bevelThickness: 3.2, bevelSize: 2.6, bevelSegments: 10, curveSegments: 64 };
  const chrome = new MeshPhysicalMaterial({
    color: 0xcfcfcf, metalness: 1, roughness: 0.15, envMapIntensity: 1.1, clearcoat: 0.4, clearcoatRoughness: 0.12,
  });
  const glow = new MeshPhysicalMaterial({
    color: 0xffffff, metalness: 0, roughness: 0.22, emissive: 0xffffff, emissiveIntensity: 0.55, clearcoat: 1, clearcoatRoughness: 0.05,
  });

  const mark = new Group();
  const bars = new Group();
  for (const [y0, y1, w] of [[12, 46, 44], [54, 88, 69]]) {
    const g = new ExtrudeGeometry(barShape(12, y0, y1, w), extrude);
    g.translate(0, 0, -depth / 2);
    bars.add(new Mesh(g, chrome));
  }
  mark.add(bars);
  const [dx, dy] = P(72, 29);
  const dot = new Mesh(new SphereGeometry(9.6, 64, 48), glow);
  dot.position.set(dx, dy, 0);
  mark.add(dot);

  const pivot = new Group(); // für Scroll/Intro
  pivot.add(mark);
  scene.add(pivot);

  // Zustand, der von GSAP animiert wird
  const state = {
    rx: -0.1, ry: -0.42, rz: 0, y: 0, scale: 1, // Grundpose
    dotX: dx, dotY: dy, dotZ: 0, dotScale: 1,
    scrollRy: 0, scrollRx: 0, scrollY: 0, scrollScale: 1,
    pointerX: 0, pointerY: 0,
  };
  const smooth = { px: 0, py: 0 };

  function resize() {
    const r = canvas.getBoundingClientRect();
    const w = Math.max(1, r.width), h = Math.max(1, r.height);
    renderer.setSize(w, h, false);
    camera.aspect = w / h;
    // Objekt passt immer ins Bild, auch bei schmalen Formaten
    const fit = w / h < 1 ? 250 / (w / h) * 0.92 : 250;
    camera.position.z = fit;
    camera.updateProjectionMatrix();
  }
  resize();
  const ro = new ResizeObserver(resize);
  ro.observe(canvas);

  let running = false, raf = 0, t0 = performance.now();
  const idle = opts.idle !== false;
  function frame(now) {
    raf = requestAnimationFrame(frame);
    const t = (now - t0) / 1000;
    smooth.px = MathUtils.lerp(smooth.px, state.pointerX, 0.06);
    smooth.py = MathUtils.lerp(smooth.py, state.pointerY, 0.06);
    const floatY = idle ? Math.sin(t * 0.9) * 2.2 : 0;
    const swayY = idle ? Math.sin(t * 0.35) * 0.16 : 0;
    pivot.rotation.set(
      state.rx + state.scrollRx + smooth.py * 0.22,
      state.ry + state.scrollRy + swayY + smooth.px * 0.38,
      state.rz,
    );
    pivot.position.y = state.y + state.scrollY + floatY;
    const s = state.scale * state.scrollScale;
    pivot.scale.setScalar(s);
    dot.position.set(state.dotX, state.dotY + (idle ? Math.sin(t * 1.6 + 1) * 1.1 : 0), state.dotZ);
    dot.scale.setScalar(state.dotScale);
    renderer.render(scene, camera);
  }
  function start() { if (!running) { running = true; t0 = performance.now() - 1000; raf = requestAnimationFrame(frame); } }
  function stop() { running = false; cancelAnimationFrame(raf); }
  function renderOnce() { frame(performance.now()); cancelAnimationFrame(raf); }

  return { state, start, stop, renderOnce, resize, renderer, materials: { chrome, glow }, lights: { key, rim }, dotRest: { x: dx, y: dy } };
}
