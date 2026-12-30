/**
 * engine/simulate_rapier_05.mjs — Simulación física REAL con @dimforge/rapier3d-compat
 * para `0.5_reel1_v4_rapier_physics.mp4`.
 *
 * Modela una balanza rígida pivotada en (0, 0, 0) con resorte de retorno + cuerpos rígidos
 * cayendo bajo gravedad real (-9.81 m/s²):
 *   - Esferas esmeralda ("Progreso / Fertilizantes") caen en el brazo izquierdo.
 *   - Bloques metálicos carmesí ("Riesgo / Armas") caen en el brazo derecho y la inclinan.
 *   - Un contrapeso dorado ("Ética") desciende y estabiliza el equilibrio.
 *
 * Salida determinística JSON @ 30 fps para renderizado Three.js en HyperFrames.
 */
import fs from "node:fs";
import path from "node:path";
import { createRequire } from "node:module";

const require = createRequire(import.meta.url);
const RAPIER = require("./tools/rapier_lab/node_modules/@dimforge/rapier3d-compat/dist/rapier.cjs");

const OUT_PATH = process.argv[2] || "exportar/_rapier_05_frames.json";
const DURATION = Number(process.argv[3] || 37.5);
const FPS = 30;
const SUBSTEPS = 4;

await RAPIER.init();

const world = new RAPIER.World({ x: 0.0, y: -9.81, z: 0.0 });

// Piso inferior invisible/visible en y = -4.2
const groundBody = world.createRigidBody(RAPIER.RigidBodyDesc.fixed().setTranslation(0, -4.4, 0));
world.createCollider(RAPIER.ColliderDesc.cuboid(10, 0.25, 4).setRestitution(0.35).setFriction(0.6), groundBody);

// Fulcro fijo + barra de balanza pivotada con junta revolute alrededor del eje Z
const pivotAnchor = world.createRigidBody(RAPIER.RigidBodyDesc.fixed().setTranslation(0, -0.3, 0));
const beamBody = world.createRigidBody(
  RAPIER.RigidBodyDesc.dynamic()
    .setTranslation(0, -0.3, 0)
    .setAngularDamping(2.8)
    .setLinearDamping(0.5)
);
world.createCollider(
  RAPIER.ColliderDesc.cuboid(3.1, 0.14, 0.55).setDensity(2.2).setFriction(0.85).setRestitution(0.25),
  beamBody
);
// Topes suaves en los extremos de la barra para que los objetos reboten adentro
world.createCollider(RAPIER.ColliderDesc.cuboid(0.10, 0.35, 0.55).setTranslation(-3.05, 0.25, 0), beamBody);
world.createCollider(RAPIER.ColliderDesc.cuboid(0.10, 0.35, 0.55).setTranslation(3.05, 0.25, 0), beamBody);

const revParams = RAPIER.JointData.revolute(
  { x: 0, y: 0, z: 0 },
  { x: 0, y: 0, z: 0 },
  { x: 0, y: 0, z: 1 }
);
const revJoint = world.createImpulseJoint(revParams, pivotAnchor, beamBody, true);
revJoint.setLimits(-0.52, 0.52);

// Cuerpos que irán cayendo en tiempos sincronizados con el VTT de 0.5_reel1
const SPAWNS = [
  // Fertilizantes / Progreso (izq., esmeralda)
  { id: "g1", t: 0.6, kind: "sphere", color: "#34d399", x: -2.15, y: 5.2, z: 0.0, r: 0.42, mass: 1.4 },
  { id: "g2", t: 1.8, kind: "sphere", color: "#10b981", x: -1.45, y: 5.6, z: 0.08, r: 0.36, mass: 1.1 },
  { id: "g3", t: 3.1, kind: "sphere", color: "#6ee7b7", x: -2.35, y: 5.4, z: -0.06, r: 0.34, mass: 1.0 },
  // Armas / Riesgo (der., carmesí — inclinan dramáticamente la balanza)
  { id: "r1", t: 4.5, kind: "box", color: "#ff5c6c", x: 1.95, y: 5.8, z: 0.0, r: 0.46, mass: 2.3 },
  { id: "r2", t: 5.8, kind: "box", color: "#e11d48", x: 2.35, y: 6.1, z: 0.06, r: 0.42, mass: 2.2 },
  { id: "r3", t: 8.6, kind: "box", color: "#fb7185", x: 1.55, y: 5.8, z: -0.06, r: 0.38, mass: 1.9 },
  // Ética en la ciencia (izq., dorado — equilibra y estabiliza la balanza!)
  { id: "e1", t: 14.0, kind: "octa", color: "#facc15", x: -1.95, y: 6.2, z: 0.0, r: 0.56, mass: 3.1 },
  { id: "e2", t: 16.5, kind: "octa", color: "#fde047", x: -1.15, y: 5.9, z: 0.04, r: 0.38, mass: 1.4 },
  // Derechos humanos / biósfera (esferas cian suaves)
  { id: "c1", t: 23.8, kind: "sphere", color: "#38bdf8", x: -0.35, y: 5.8, z: 0.0, r: 0.34, mass: 0.9 },
  { id: "c2", t: 25.4, kind: "sphere", color: "#38bdf8", x: 0.35, y: 6.0, z: 0.0, r: 0.34, mass: 0.9 },
  // Decisión final (cubo/emblema dorado centrado)
  { id: "f1", t: 30.2, kind: "octa", color: "#facc15", x: 0.0, y: 6.2, z: 0.0, r: 0.50, mass: 1.6 },
];

const activeBodies = new Map();
const totalFrames = Math.ceil(DURATION * FPS);
const dt = 1.0 / (FPS * SUBSTEPS);
const frames = [];

function spawnBody(def) {
  const bd = RAPIER.RigidBodyDesc.dynamic()
    .setTranslation(def.x, def.y, def.z)
    .setLinvel((def.x > 0 ? -0.15 : 0.15), -0.4, 0)
    .setAngvel({ x: 0.2, y: 0.4, z: (def.x > 0 ? -0.5 : 0.5) })
    .setLinearDamping(0.28)
    .setAngularDamping(0.32);
  const body = world.createRigidBody(bd);
  let cd;
  if (def.kind === "sphere") {
    cd = RAPIER.ColliderDesc.ball(def.r);
  } else if (def.kind === "box") {
    cd = RAPIER.ColliderDesc.cuboid(def.r, def.r, def.r);
  } else {
    cd = RAPIER.ColliderDesc.ball(def.r);
  }
  cd.setMass(def.mass).setRestitution(0.42).setFriction(0.72);
  world.createCollider(cd, body);
  activeBodies.set(def.id, body);
}

for (let fi = 0; fi <= totalFrames; fi++) {
  const t = fi / FPS;
  for (const s of SPAWNS) {
    if (!activeBodies.has(s.id) && t >= s.t) {
      spawnBody(s);
    }
  }
  for (let st = 0; st < SUBSTEPS; st++) {
    // Resorte de retorno ético (suave antes de t=14, fuerte tras construir el código ético)
    const rot = beamBody.rotation();
    const angleZ = 2 * Math.atan2(rot.z, rot.w);
    const k = t >= 14.0 ? 22.0 : 4.5;
    beamBody.applyTorqueImpulse({ x: 0, y: 0, z: -k * angleZ * dt }, true);
    world.step();
  }
  const bPos = beamBody.translation();
  const bRot = beamBody.rotation();
  const objs = {};
  for (const [id, b] of activeBodies.entries()) {
    const p = b.translation();
    const r = b.rotation();
    objs[id] = [
      Number(p.x.toFixed(3)),
      Number(p.y.toFixed(3)),
      Number(p.z.toFixed(3)),
      Number(r.x.toFixed(3)),
      Number(r.y.toFixed(3)),
      Number(r.z.toFixed(3)),
      Number(r.w.toFixed(3)),
    ];
  }
  frames.push({
    beam: [
      Number(bPos.x.toFixed(3)),
      Number(bPos.y.toFixed(3)),
      Number(bPos.z.toFixed(3)),
      Number(bRot.x.toFixed(3)),
      Number(bRot.y.toFixed(3)),
      Number(bRot.z.toFixed(3)),
      Number(bRot.w.toFixed(3)),
    ],
    objs,
  });
}

fs.mkdirSync(path.dirname(path.resolve(OUT_PATH)), { recursive: true });
fs.writeFileSync(
  OUT_PATH,
  JSON.stringify({ fps: FPS, duration: DURATION, spawns: SPAWNS, frames })
);
console.log(`RAPIER_SIM_OK: ${OUT_PATH} (${frames.length} frames, ${SPAWNS.length} bodies)`);
