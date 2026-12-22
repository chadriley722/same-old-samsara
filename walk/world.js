/* same old samsara · the walk · the world
   The walk's scene: the made up land, the things on it, where the camera goes, and what moves.
   The drawing itself is done by the print engine (print.js). */

import { m4, v3, lerp, clamp, smooth, DEG, TAU, rng } from "./m.js";
import * as land from "./land.js";
import * as shapes from "./mesh.js";
import { INK } from "./glsl.js";
import { lightAt, MOON_DIR } from "./light.js";
import { Printer, NEAR, FAR, rotY, local, angDiff, angLerp, mMove, mTurnX, mTurnY, mTurnZ } from "./print.js";

export const STOP_IDS = ["gate", "films", "make", "wear", "land", "field-guide", "follow", "say-hi", "road"];
const P = land.PLACES;
const at = (x, z, dy = 0) => [x, land.height(x, z) + dy, z];

/* where the camera looks at each stop, and how far the picture is slid over to leave room for the words.
   side: which side the card sits on (wide screens). on narrow screens the card is underneath and the picture slides up. */
const VIEWS = [
  { look: at(12, 84, 1.3), lookN: at(15, 84, 1.3), shift: [0.1, -0.22], shiftN: [0, -0.4] },          // the gate: straight up the one track
  { look: at(P.screen[0], P.screen[1], 1.55), shift: [0.27, 0], shiftN: [0, 0.42] },                    // films
  { look: at(11.7, 18.0, 1.8), shift: [-0.27, 0], shiftN: [0, 0.42] },                                 // make
  { look: at(P.apple[0] + 2.0, P.apple[1] + 2.4, 1.75), shift: [0.3, 0.04], shiftN: [0, 0.3] },        // the stand, under the apple tree. on a narrow screen it slides up a little less than the others: its sign has to clear the bar at the top
  { look: at(-42, land.riverZ(-42) + 2, 2.6), shift: [0.25, -0.04], shiftN: [0, 0.36] },                // the land: down the river
  { look: at(P.log[0] + 0.35, P.log[1] - 1.4, 0.75), lookN: at(P.log[0] + 0.15, P.log[1] - 0.2, 0.75), shift: [-0.27, 0], shiftN: [0, 0.42] },   // the field guide: the mossy log
  { look: at(P.fire[0], P.fire[1], 1.0), shift: [-0.27, 0.02], shiftN: [0, 0.42] },                     // follow along: the fire
  { look: at(P.mailbox[0], P.mailbox[1], 1.2), shift: [0.27, 0.02], shiftN: [0, 0.42] },                // say hi: the mailbox
  { look: at(78, land.roadZ(78) - 1.2, 1.5), lookN: at(72, land.roadZ(72) - 1.2, 1.5), shift: [0.25, -0.06], shiftN: [0, 0.3] },   // the road, heading east
];
const STOP_S = STOP_IDS.map((id) => land.trail.stops[id]);

// the bird is a crow or a raven (shapes.BIRDS). both are drawn a good deal bigger than life, so they read from across the
// meadow. which one: the page says so (data-bird on the walk, written by BIRD in _build/build.py). everything about how it
// flies, lands and waits is the same for both, and the code below still calls it "the raven".

export class World extends Printer {
  /** tier: 2 desktop, 1 phone, 0 weak. throws if WebGL2 is not there. */
  constructor(canvas, opts = {}) {
    super(canvas, opts);
    this.fireKick = 0; this.beadKick = 0; this.flag = 0; this.ravenHop = 0;
    this.moonDir = MOON_DIR; this.lowGround = land.WATER_Y + 4;
    this.build();
  }
  lightAt(u, night) { return lightAt(u, night, this.lit, this.shade); }

  /* ---------- everything on the land (runs again if the browser drops the GL context) ---------- */
  scene(q) {
    const tier = this.tier;
    // the ground and the ribbons on it
    const G = land.buildGround(tier === 2 ? 220 : tier === 1 ? 180 : 150);
    this.ground = this.groundMesh(G.pos, G.nor, G.mask, G.idx);
    const ribbon = (pts, hw, lift, flat, track = null) => {
      const r = land.buildRibbon(pts, hw, lift, flat), n = r.pos.length / 3, mask = new Float32Array(n * 4);
      for (let k = 0; k < n; k++) {
        mask[k * 4] = r.uv[k * 2]; mask[k * 4 + 1] = r.uv[k * 2 + 1]; mask[k * 4 + 2] = flat == null ? land.woodsAmt(r.pos[k * 3], r.pos[k * 3 + 2]) : 0;
        if (track) mask[k * 4 + 3] = track(k >> 1);
      }
      return this.groundMesh(r.pos, null, mask, r.idx);
    };
    // the two rut track runs from the road, through the gate, to the camper. past the camper its ruts close up into the footpath,
    // which goes round the loop. coming back, the path opens out into a track again and runs into the first one at the fork.
    // it is one ribbon in two pieces: the way back lies a hair lower, so where the two meet the track you came in on stays whole.
    const tp = land.trailRibbonPoints(), fork = Math.round(land.FORK / 2), half = Math.round(land.trail.stops.land / 2);
    const leg = (a, b, lift) => ribbon(tp.slice(a, b + 1), (i) => land.trailHalfWidth((a + i) * 2), lift, null, (i) => land.trackAmt((a + i) * 2));
    this.ribbons.push({ mesh: leg(half, fork + 2, 0.045), kind: 1 }, { mesh: leg(0, half, 0.06), kind: 1 },
                      { mesh: ribbon(land.roadPoints(), 3.1, 0.07), kind: 3 }, { mesh: ribbon(land.riverPoints(), 8.2, 0, land.WATER_Y), kind: 4, flat: true });

    // trees: one mesh per kind and distance, drawn many times
    const trees = land.plantTrees(q);
    trees.push({ x: P.camTree[0], y: land.height(P.camTree[0], P.camTree[1]) - 0.1, z: P.camTree[1], scale: 1.15, yaw: 1, species: 2, ink: 1, lod: 0 });
    if (tier < 2) for (const t of trees) if (t.lod === 0 && land.trailDist(t.x, t.z) > 9) t.lod = 1;
    const rand = rng(7);
    for (let sp = 0; sp < 3; sp++) for (let lod = 0; lod < 3; lod++) {
      const list = trees.filter((t) => t.species === sp && t.lod === lod);
      if (!list.length) continue;
      const data = new Float32Array(list.length * 8);
      list.forEach((t, k) => data.set([t.x, t.y, t.z, t.scale, Math.cos(t.yaw), Math.sin(t.yaw), t.ink, 8 + ((rand() * 28) | 0) * 8], k * 8));
      const mesh = this.mesh(shapes.buildTree(sp, lod).build());
      this.instances(mesh, data);
      this.trees.push({ mesh, lod, cull: sp !== 2 });
    }

    // goldenrod, grass, fern
    const plants = land.plantMeadow(q), gold = [], green = [];
    for (let k = 0; k < plants.length; k += 6) (plants[k + 5] === 0 ? gold : green).push(plants[k], plants[k + 1], plants[k + 2], plants[k + 3], plants[k + 4], plants[k + 5]);
    this.plants.push(this.plantMesh(new Float32Array(gold), 0), this.plantMesh(new Float32Array(green), 1));

    // things
    let nextId = 16;
    const standAt = (i) => land.trailAt(STOP_S[i]);          // where you stand at stop i: things are turned to face it
    const put = (geo, x, z, yaw = 0, dy = 0, extra = {}) => {
      const built = geo.build();
      const p = { mesh: this.mesh(built), model: rotY(m4.create(), x, land.height(x, z) + dy, z, yaw), id: nextId, x, z, yaw, y: land.height(x, z) + dy, ...extra };
      if (this.opts.keepGeo) p.geo = built;                  // the workbench keeps the shape, to measure what the bird stands on (walk-dev.html?geo)
      nextId = nextId >= 240 ? 16 : nextId + 8;
      this.props.push(p); return p;
    };
    put(shapes.gate(), 0, 118);
    this.mailbox = put(shapes.mailbox(), P.mailbox[0], P.mailbox[1], 0);
    this.flagProp = put(shapes.mailboxFlag(), P.mailbox[0], P.mailbox[1], 0);
    const scr = put(shapes.screen(), P.screen[0], P.screen[1], Math.atan2(standAt(1)[0] - P.screen[0], standAt(1)[2] - P.screen[1]));
    // the camera faces the sheet and throws the film on it. nothing is drawn between them (Chad, Nov 13: the four fine lines
    // from the lens to the corners of the picture are gone). the camera stands right between you and the sheet, so anything
    // in the beam, lines, a cone of light or dust, lands on top of the picture, and the picture is the thing to look at.
    put(shapes.tripod(), P.tripod[0], P.tripod[1], Math.atan2(P.screen[0] - P.tripod[0], P.screen[1] - P.tripod[1]));
    const camperYaw = 0.965;       // the door and the awning face the morning sun, and the trail
    this.camper = put(shapes.camper(), P.camper[0], P.camper[1], camperYaw);
    put(shapes.table(), P.table[0], P.table[1], camperYaw);
    put(shapes.chair(INK.RUST), P.table[0] + 0.45, P.table[1] + 0.95, camperYaw + 3.0);
    put(shapes.chair(INK.LEAF_DARK), P.table[0] + 1.0, P.table[1] - 1.15, camperYaw - 1.45);
    put(shapes.truck(), P.truck[0], P.truck[1], 0.4);
    put(shapes.fireRing(), P.fire[0], P.fire[1]);
    // two chairs pulled up to the fire, each turned to face it (so they angle in toward each other)
    const seat = (ink, a) => { const x = P.fire[0] + Math.cos(a) * 2.05, z = P.fire[1] + Math.sin(a) * 2.05; return put(shapes.chair(ink), x, z, Math.atan2(P.fire[0] - x, P.fire[1] - z)); };
    this.chairA = seat(INK.LEAF_DARK, 0.47);
    seat(INK.RUST, -0.47);
    this.flames = put(shapes.flames(), P.fire[0], P.fire[1]);
    // the coffee: a pot and two mugs on a stump on your side of the fire, just right of the flames so it hides neither them
    // nor the chairs. the spout points at the fire.
    const [cx, cz] = [P.fire[0] + 2.75, P.fire[1] - 0.42];
    this.pot = put(shapes.coffee(), cx, cz, Math.atan2(cz - P.fire[1], P.fire[0] - cx));
    // its steam is not a shape: it is drawn over the print, soft and see-through (walk/print.js, this.wisps)
    this.wisps = [{ at: local(this.pot, [0.25, 0.71, 0]), size: [0.34, 1.15], col: [0.99, 0.95, 0.84], amt: 0 }];      // it leaves from the spout
    this.apple = put(shapes.appleTree(), P.apple[0], P.apple[1], 0.4, -0.1);
    // the stand, under the old apple tree, turned to face where you stop (the beads that hung in the tree are on its counter now)
    const sx = P.apple[0] + 2.3, sz = P.apple[1] + 2.9, me = standAt(3);
    this.stand = put(shapes.stand(), sx, sz, Math.atan2(me[0] - sx, me[2] - sz));
    put(shapes.shed(), P.shed[0], P.shed[1], -1.3);
    const FG = STOP_IDS.indexOf("field-guide");
    // the log lies with its mushroom side toward you and the raven's end nearest. the trail cam's tree is behind it, to the left.
    this.log = put(shapes.mossyLog(), P.log[0], P.log[1], Math.atan2(standAt(FG)[0] - P.log[0], standAt(FG)[2] - P.log[1]) - 0.53);
    const camDir = Math.atan2(standAt(FG)[0] - P.camTree[0], standAt(FG)[2] - P.camTree[1]);
    put(shapes.trailCam(), P.camTree[0] + Math.sin(camDir) * 0.36, P.camTree[1] + Math.cos(camDir) * 0.36, camDir, 1.05);
    this.raccoon = put(shapes.raccoon(), P.camTree[0] + Math.sin(camDir + 1.35) * 0.62, P.camTree[1] + Math.cos(camDir + 1.35) * 0.62, camDir - 0.5);
    put(shapes.riverRocks(), P.riverRock[0], P.riverRock[1], 0.2, 0.25);
    put(shapes.stakes(), P.stakes[0], P.stakes[1], 0.5);
    // a fence along the front, either side of the gate
    const posts = land.fencePosts(), fence = new shapes.Geo(), wire = [INK.PEPPER, 0, 9, 0];
    posts.forEach((p, k) => {
      fence.add(shapes.fencePost(), { pos: p, yaw: k });
      const n = posts[k + 1];
      if (n && Math.abs(n[0] - p[0]) < 4) for (const h of [0.55, 1.0]) fence.add(shapes.tube([p[0], p[1] + h, p[2]], [n[0], n[1] + h, n[2]], 0.009, 0.009, 3, wire, 2, false));
    });
    this.props.push({ mesh: this.mesh(fence.build()), model: m4.create(), id: 248 });
    // the raven, and the geese
    const piece = (g) => ({ mesh: this.mesh(g.build()), m: m4.create() });
    const B = (this.bird = shapes.BIRDS[this.opts.bird] || shapes.BIRDS.crow);
    this.raven = {
      torso: piece(B.torso()), folded: piece(B.folded()), legs: piece(B.legs()), head: piece(B.head()),
      jaw: piece(B.jaw()), tail: piece(B.tail()),
      arm: [piece(B.arm(1)), piece(B.arm(-1))], hand: [piece(B.hand(1)), piece(B.hand(-1))],
      root: m4.create(), draw: [], pos: [0, 0, 0], yaw: 0, bank: 0, climb: 0, u: 0, dir: 1, wait: 0, turn: 0, beat: 0,
      air: false, settle: 2.6, fresh: true,          // settle: it lands (and first appears) with its wings up, like the logo, then folds them
    };
    const goose = new shapes.Geo().add(shapes.goose()).add(shapes.gooseWing(1)).add(shapes.gooseWing(-1));
    this.geese = this.mesh(goose.build());
    const gd = new Float32Array(9 * 8);
    for (let k = 0; k < 9; k++) { const s = k === 0 ? 0 : (k % 2 ? 1 : -1) * Math.ceil(k / 2); gd.set([s * 1.9, Math.abs(s) * 0.25, -Math.abs(s) * 2.3, 1.5, 1, 0, 0, 0], k * 8); }
    this.instances(this.geese, gd);
    this.geeseModel = m4.create();

    // where the raven waits at each stop
    this.perches = [
      [1.9, land.height(1.9, 118) + 2.62, 118],
      local(scr, [-1.85, 2.9, 0]),
      local(this.camper, [-4.55, 3.7, 0.95]),
      [P.apple[0] + 0.2, land.height(P.apple[0], P.apple[1]) + 5.45, P.apple[1] + 0.1],
      [P.riverRock[0] - 3.2, land.WATER_Y + 0.95, P.riverRock[1] - 0.6],
      local(this.log, [2.1, 0.74, 0]),
      local(this.chairA, [0.05, 1.06, -0.3]),
      [P.mailbox[0], this.mailbox.y + 1.5, P.mailbox[1] - 0.12],
      at(62, land.roadZ(62) - 1.5, 8),                       // off down the road, ahead of you
    ];
    // the crow's own perches (Nov 18). the raven's spots were set by eye, and its body hid its feet. on three of them the feet
    // were beside the thing, not on it, and the crow is small enough to show it. so the crow gets its own spot there, a way to
    // face (face: a turn, or null for "side on to you"), and how wide it stands (stance: 1 is its own width).
    //   the screen: the very top of the pole (the pole leans, the old spot was 11 cm to one side). feet together, the top is 9 cm across.
    //   the chair: on the rail along the top of the back, facing out from the fire, so both feet are on the rail.
    //   the mailbox: in the middle of the box, along it, so its feet are either side of the ridge.
    // the raven keeps every spot it had: none of this runs for it.
    this.perchFace = this.perches.map(() => null); this.perchStance = this.perches.map(() => 1);
    if (B.footBack) {
      const FEET = 0.2 - 0.008;                               // a perch point is this far above the feet. 8 mm of the foot goes into the thing, so it touches
      this.perches[1] = local(scr, [-1.85 - 2.75 * Math.sin(0.04), 2.75 * Math.cos(0.04) + FEET, 0]); this.perchStance[1] = 0.42;
      this.perches[6] = local(this.chairA, [0.03, shapes.CHAIR_RAIL[1] + 0.017 + FEET, shapes.CHAIR_RAIL[2]]); this.perchFace[6] = this.chairA.yaw + Math.PI;
      this.perches[3] = local(this.stand, [shapes.STAND.roof[0], shapes.STAND.roof[1] + FEET, shapes.STAND.roof[2]]); this.perchFace[3] = this.stand.yaw - Math.PI / 2; this.perchStance[3] = 0.42;      // on the far end of the board along the front of the stand's roof (the end away from the words), looking back along it
      this.perches[7] = [P.mailbox[0], this.mailbox.y + 1.265 + Math.sqrt(0.01 - (0.052 * B.size) ** 2) + FEET, P.mailbox[1] + 0.1]; this.perchFace[7] = Math.PI;
    }
    if (B.perchDrop) this.perches.forEach((p, k) => { p[1] -= B.perchDrop[k] || 0; });       // each bird stands at its own height (shapes.BIRDS)
    this.lampAt = local(this.camper, [-1.1, 1.7, 2.7]);

    // specks: sparks off the fire, monarchs over the goldenrod
    const seeds = new Float32Array(64 * 4), r2 = rng(3);
    for (let k = 0; k < seeds.length; k++) seeds[k] = r2();
    this.motes = this.moteMesh(seeds);
    const S = land.trail.stops;                                                // a few spots along the meadow stretches of the trail
    this.monarchs = [S.films - 44, S.films + 66, S.make + 32, S.follow + 65, S.follow + 145].map((i) => land.trailAt(i));
  }

  /* ---------- the camera ---------- */
  /** u: stop progress (0 = the gate, 8 = the road). head: [yaw, pitch] a small look-around, in radians.
      slide: 0 turns off the sideways slide that makes room for the cards (used for the still prints).
      seen: how much of the canvas height is in view, from the top (phone toolbars hide the bottom of it). */
  camera(u, head, slide = 1, seen = 1) {
    const aspect = this.cssW / this.cssH, last = STOP_IDS.length - 1;
    u = clamp(u, 0, last);
    const k = Math.min(Math.floor(u), last - 1), f = u - k, e = f * f * (3 - 2 * f);
    const s = lerp(STOP_S[k], STOP_S[k + 1], e);
    const g = land.trailAt(s), eye = [g[0], g[1] + land.EYE, g[2]];
    const narrow = 1 - smooth(0.8, 1.25, aspect);
    const look = (i) => { const v = VIEWS[i], t = v.lookN && narrow > 0 ? v3.lerp(v.look, v.lookN, narrow) : v.look; const d = v3.sub(t, eye); return [Math.atan2(d[0], -d[2]), Math.atan2(d[1], Math.hypot(d[0], d[2]))]; };
    const A = look(k), B = look(k + 1);
    // between stops you look where you are going
    const ahead = land.trailAt(Math.min(s + 18, land.trail.n - 1)), far = Math.hypot(ahead[0] - g[0], ahead[2] - g[2]);
    const walkYaw = far > 1 ? Math.atan2(ahead[0] - g[0], -(ahead[2] - g[2])) : A[0];
    const ww = Math.pow(Math.sin(Math.PI * f), 2) * clamp((STOP_S[k + 1] - STOP_S[k]) / 70, 0, 1) * 0.92;
    let yaw = angLerp(angLerp(A[0], B[0], e), walkYaw, ww) + head[0];
    const walkPitch = clamp(Math.atan2(ahead[1] - g[1], Math.max(far, 1)) * 0.85 - 0.02, -0.3, 0.3);   // up the slope when it climbs
    let pitch = lerp(lerp(A[1], B[1], e), walkPitch, ww) + head[1];
    pitch = clamp(pitch, -1.2, 1.2);
    const fwd = [Math.sin(yaw) * Math.cos(pitch), Math.sin(pitch), -Math.cos(yaw) * Math.cos(pitch)];
    const va = VIEWS[k], vb = VIEWS[k + 1];
    const sh = (v) => [lerp(v.shift[0], v.shiftN[0], narrow), lerp(v.shift[1], v.shiftN[1], narrow)];
    const sa = sh(va), sb = sh(vb), shift = [lerp(sa[0], sb[0], e) * (1 - ww * 0.8) * slide, lerp(sa[1], sb[1], e) * (1 - ww * 0.5) * slide * seen + (1 - seen)];
    const hfov = lerp(46, 80, smooth(0.5, 1.8, aspect)) * DEG;
    const vfov = clamp(2 * Math.atan(Math.tan(hfov / 2) / aspect), 42 * DEG, 82 * DEG);
    m4.lookAt(this.view, eye, v3.add(eye, fwd), [0, 1, 0]);
    m4.perspective(this.proj, vfov, aspect, NEAR, FAR, shift[0], shift[1]);
    m4.mul(this.vp, this.proj, this.view);
    const right = v3.norm(v3.cross(fwd, [0, 1, 0])), up = v3.cross(right, fwd);
    return (this.cam = { eye, fwd, right, up, tanV: Math.tan(vfov / 2), tanH: Math.tan(vfov / 2) * aspect, shift, yaw, s, k, f, e, ww });
  }

  /** workbench only: a close look at the raven from any side. spy: { dist, yaw, pitch, fov } */
  spy({ dist = 6, yaw = 0, pitch = 0.1, fov = 30 }) {
    const t = v3.add(this.raven.pos, [0, 0.2, 0]), fwd = [Math.sin(yaw) * Math.cos(pitch), -Math.sin(pitch), -Math.cos(yaw) * Math.cos(pitch)];
    const eye = v3.sub(t, v3.scale(fwd, dist)), aspect = this.cssW / this.cssH, vfov = fov * DEG;
    m4.lookAt(this.view, eye, t, [0, 1, 0]);
    m4.perspective(this.proj, vfov, aspect, NEAR, FAR, 0, 0);
    m4.mul(this.vp, this.proj, this.view);
    const right = v3.norm(v3.cross(fwd, [0, 1, 0])), up = v3.cross(right, fwd);
    return (this.cam = { ...this.cam, eye, fwd, right, up, tanV: Math.tan(vfov / 2), tanH: Math.tan(vfov / 2) * aspect, shift: [0, 0] });
  }
  /* The raven. It leaves a little after you do and is waiting before you arrive. In the air it soars: a few slow, deep
     beats to get going, then a long glide on flat wings with the tips spread, and a wings-up landing (the pose in the
     logo). Stop half way and it wheels in a circle until you walk on. Sitting, it turns side on, watches you, and looks about. */
  flyRaven(u, time, dt, still) {
    const R = this.raven, J = shapes.RAVEN, n = STOP_IDS.length, k = clamp(Math.floor(u), 0, n - 2), f = u - k;
    const ft = smooth(0.1, 0.62, f);
    const end = k === n - 2 && ft >= 0.999;                                  // the last stop: it stays up, circling
    const air = (ft > 0.001 && ft < 0.999) || end;

    // where the walk says it should be: off its perch, out in front of where you are looking (so it leads you, and stays
    // in the picture), then down to the next perch
    const c = this.cam, fl = Math.hypot(c.fwd[0], c.fwd[2]) || 1, G = [c.eye[0] + (c.fwd[0] / fl) * 24, 0, c.eye[2] + (c.fwd[2] / fl) * 24];
    G[1] = Math.max(c.eye[1] + 5.5, land.height(G[0], G[2]) + 4.5);
    const spot = (uu) => {
      const kk = clamp(Math.floor(uu), 0, n - 2), t = smooth(0.1, 0.62, clamp(uu - kk, 0, 1)), A = this.perches[kk], B = this.perches[kk + 1];
      const sw = Math.sin(Math.PI * t), lead = Math.pow(sw, 0.8) * 0.85;
      return [lerp(lerp(A[0], B[0], t), G[0], lead), lerp(lerp(A[1], B[1], t), G[1], lead) + sw, lerp(lerp(A[2], B[2], t), G[2], lead)];
    };
    const here = spot(u), want = [here[0], here[1], here[2]], swell = Math.sin(Math.PI * ft);
    // stand still while it is up there, and it circles
    if (Math.abs(u - R.u) > 1e-6) R.dir = u > R.u ? 1 : -1;
    const idle = Math.abs(u - R.u) <= 0.03 * dt;
    R.u = u;
    R.wait = still || !air ? 0 : clamp(R.wait + (idle ? dt * 0.7 : -dt * 3), 0, 1);
    if (!still) R.turn += dt * 0.62;
    const ring = end ? 9 : 7 * smooth(0, 1, R.wait) * Math.sqrt(swell);
    want[0] += Math.cos(R.turn) * ring; want[1] += Math.sin(R.turn * 0.5) * ring * 0.1; want[2] += Math.sin(R.turn) * ring;

    // it is carried toward that point, and faces the way it is really moving (so it never flies backwards)
    const p = R.pos, jump = still || R.fresh || Math.hypot(want[0] - p[0], want[2] - p[2]) > 70, ease = jump ? 1 : 1 - Math.exp(-dt * 12);
    const from = [p[0], p[1], p[2]], h = Math.max(dt, 1e-3);
    for (let i = 0; i < 3; i++) p[i] += (want[i] - p[i]) * ease;
    R.fresh = false;
    const vx = jump ? 0 : (p[0] - from[0]) / h, vy = jump ? 0 : (p[1] - from[1]) / h, vz = jump ? 0 : (p[2] - from[2]) / h, sp = Math.hypot(vx, vz);

    let pitch, armUp, handUp, armBack, handBack, twist, fan, tailDown, legs, wings, headTurn, nod, gape, hop = 0, vee = 0, stance = 1, back = 0;
    if (air) {
      let to = R.yaw;
      if (jump) { const next = spot(u + 0.004 * R.dir); to = end ? -R.turn : Math.atan2(next[0] - here[0], next[2] - here[2]); }
      else if (sp > 0.6) to = Math.atan2(vx, vz);
      const d = angDiff(R.yaw, to), rate = jump ? (end ? -0.62 : 0) : d * 6;        // how fast it is turning: it leans into the turn
      R.yaw = jump ? to : R.yaw + d * (1 - Math.exp(-dt * 6));
      R.bank += (clamp(-rate * 0.55, -0.7, 0.7) - R.bank) * (jump ? 1 : 1 - Math.exp(-dt * 3.5));
      R.climb += (clamp(vy / Math.max(sp, 4), -0.45, 0.45) - R.climb) * (jump ? 1 : 1 - Math.exp(-dt * 4));
      const leave = end ? 0.5 : R.dir > 0 ? ft : 1 - ft;                         // 0 at the perch it left, 1 at the one it is making for
      const rise = end ? 0 : (1 - smooth(0.02, 0.18, leave)) * (1 - R.wait);      // a couple of slow beats to get going, then it glides
      const flare = end ? 0 : smooth(0.8, 0.975, leave);                         // the landing: wings up, tail fanned, legs down
      R.beat = still ? 0.9 : R.beat + dt * 12.5;                                 // two beats a second: slow and deep
      const B = rise * 0.8;
      armUp = lerp(0.1, 1, flare) + B * 0.85 * Math.sin(R.beat) + Math.sin(time * 1.1) * 0.03;
      handUp = lerp(0.2, 0.3, flare) + B * 0.7 * Math.sin(R.beat - 1.1);
      armBack = lerp(0.06, -0.1, flare) + B * 0.08;
      handBack = lerp(0.16, -0.04, flare) + B * (0.3 - 0.3 * Math.sin(R.beat + 0.4));
      twist = lerp(0, -0.5, flare) + B * 0.15 * Math.cos(R.beat);
      pitch = lerp(0.03 + R.climb * 0.8, 0.55, flare) + B * 0.1;
      fan = lerp(lerp(0.8, 0.55, rise), 1, flare); tailDown = lerp(0.02 - R.climb * 0.3, 0.45, flare);
      legs = flare; wings = 1;
      headTurn = clamp(-R.bank * 0.6, -0.4, 0.4); nod = 0.1 + flare * 0.25; gape = 0.04 + this.ravenHop * 0.45;
      R.settle = 1;                                                              // when it lands it holds its wings up a moment
    } else {
      const toYou = Math.atan2(c.eye[0] - p[0], c.eye[2] - p[2]), side = toYou - 1.15;      // side on, bill to the left, as in the logo
      const fixed = this.perchFace[Math.round(u)], face = fixed == null ? side : fixed;     // or the way this perch has it stand (the crow, on a rail)
      R.yaw = jump ? face : angLerp(R.yaw, face, 1 - Math.exp(-dt * 5));
      R.bank = 0; R.climb = 0;
      if (this.ravenHop > 0.6) R.settle = Math.max(R.settle, 0.95);               // poked: the wings go up
      if (!still) R.settle = Math.max(0, R.settle - dt);
      const up = still ? (u < 0.02 ? 1 : 0) : smooth(0.15, 0.5, R.settle);        // 1 wings up, 0 folded away
      armUp = lerp(-0.25, 1.15, up); handUp = lerp(-0.5, 0.2, up); armBack = lerp(0.9, 0, up); handBack = lerp(1.3, -0.04, up);
      twist = lerp(0, -0.25, up); pitch = lerp(0.4, 0.55, up) - this.ravenHop * 0.2; fan = lerp(0.55, 1, up); tailDown = lerp(-0.03, 0.3, up);      // folded, the tail tip stays level with its feet
      vee = up * 0.4;                                                             // one wing a little forward, one back: the V in the logo
      legs = 1; wings = up > 0.02 ? 1 : 0;
      headTurn = clamp(angDiff(R.yaw, toYou), -1.3, 1.3) * 0.3 + (still ? 0 : Math.sin(Math.floor(time / 2.9) * 7.31) * 0.35 * (1 - this.ravenHop));      // mostly in profile, so the bill shows
      if (fixed != null) headTurn = clamp(angDiff(R.yaw, side), -1.15, 1.15) * 0.85 + (still ? 0 : Math.sin(Math.floor(time / 2.9) * 7.31) * 0.18 * (1 - this.ravenHop));      // its body faces the perch's way: the head turns to show the bill
      stance = this.perchStance[Math.round(u)]; back = (this.bird.footBack || 0) * this.bird.size;
      nod = 0.06 + (still ? 0 : Math.sin(Math.floor(time / 4.3) * 3.7) * 0.1) - this.ravenHop * 0.35;
      gape = 0.04 + this.ravenHop * 0.5;
      hop = Math.abs(Math.sin(time * 14)) * this.ravenHop * 0.12;
    }
    R.air = air;
    this.ravenHop *= Math.exp(-dt * 6);

    // pose the pieces
    const set = (piece, m) => { piece.m.set(m); return piece.m; };
    // standing, the crow's feet (not its body) are over the perch point: the body sits `back` behind them
    const root = mTurnZ(rotY(R.root, p[0] - Math.sin(R.yaw) * back, p[1] + (air ? 0 : 0.272 * this.bird.size - 0.208) + hop, p[2] - Math.cos(R.yaw) * back, R.yaw, this.bird.size), R.bank);
    const body = mTurnX(set(R.torso, root), -pitch);
    set(R.folded, body);
    const lm = mTurnX(set(R.legs, root), -0.4 * (1 - legs));
    if (stance !== 1) for (let i = 0; i < 3; i++) lm[i] *= stance;                  // feet together on a narrow perch
    const head = mTurnY(mTurnX(mMove(set(R.head, body), J.head[0], J.head[1], J.head[2]), pitch * 0.9 + nod), headTurn);
    for (let i = 0; i < 12; i++) head[i] *= this.bird.headSize;                   // a raven's head and bill are big for its body. a crow's are not
    mTurnX(mMove(set(R.jaw, head), J.jaw[0], J.jaw[1], J.jaw[2]), gape);
    const tail = mTurnZ(mTurnX(mMove(set(R.tail, body), J.tail[0], J.tail[1], J.tail[2]), -tailDown), air ? -R.bank * 0.5 : 0.3);
    for (let i = 0; i < 3; i++) tail[i] *= fan;
    for (let i = 0; i < 2; i++) {
      const s = i ? -1 : 1;
      const arm = mTurnX(mTurnY(mTurnZ(mMove(set(R.arm[i], body), s * J.shoulder[0], J.shoulder[1], J.shoulder[2]), s * armUp), s * armBack - vee), twist);
      mTurnY(mTurnZ(mMove(set(R.hand[i], arm), s * J.wrist, 0, 0), s * handUp), s * handBack);
    }
    R.draw.length = 0;
    R.draw.push(R.torso, R.head, R.jaw, R.tail);
    if (wings) R.draw.push(R.arm[0], R.arm[1], R.hand[0], R.hand[1]); else R.draw.push(R.folded);
    if (legs > 0.12) R.draw.push(R.legs);
    this.hot.raven = [p[0], p[1] + (air ? 0 : 0.3), p[2]];
  }

  /* the things that move on their own: the raven, the fire, the flag, the geese */
  animate(u, time, L, dt, still) {
    this.flyRaven(u, time, dt, still);
    // fire
    this.fireKick *= Math.exp(-dt * 2.2); this.beadKick *= Math.exp(-dt * 1.8);
    this.fire = clamp(L.fire + this.fireKick, 0, 1.6);
    const fl = this.flames, fs = 0.5 + this.fire * 0.7;
    rotY(fl.model, fl.x, fl.y, fl.z, time * 0.3, 1); fl.model[5] = fs; fl.hidden = this.fire < 0.03;
    this.hot.fire = [fl.x, fl.y + 0.7, fl.z];
    // steam off the coffee
    this.wisps[0].amt = 0.62 * smooth(4.6, 5.4, u) * (1 - smooth(6.7, 7.3, u));     // only around the fire: nothing is worked out for it anywhere else
    this.hot.coffee = [this.pot.x, this.pot.y + 0.95, this.pot.z];
    // the mailbox flag goes up when you get there
    this.flag += (smooth(6.55, 6.95, u) - this.flag) * (1 - Math.exp(-dt * 7));
    const m = this.flagProp.model, ang = (1 - this.flag) * -1.5708, c = Math.cos(ang), s = Math.sin(ang);
    m.set([1, 0, 0, 0, 0, c, s, 0, 0, -s, c, 0, this.mailbox.x + 0.112, this.mailbox.y + 1.19, this.mailbox.z + 0.22, 1]);
    this.hot.mailbox = [this.mailbox.x, this.mailbox.y + 1.25, this.mailbox.z + 0.1];
    for (const k in shapes.STAND_TAP) this.hot["stand-" + k] = local(this.stand, shapes.STAND_TAP[k]);
    this.hot["stand-sign"] = local(this.stand, shapes.STAND.sign);
    this.sign = { text: "the stand", stop: 3, width: shapes.SIGN[0], chars: 4.9, font: "600 {px}px Fraunces, Georgia, serif", ink: "#2e2d2b" };       // chars: the board is this many letter heights wide. font + ink: for the still print (walk-dev.html). the live page styles .stand-sign
    this.hot.cam = [P.camTree[0], land.height(P.camTree[0], P.camTree[1]) + 1.05, P.camTree[1]];
    // the raccoon looks round the trunk when you stop at the trail cam
    const peek = smooth(4.72, 4.95, u) * (1 - smooth(5.12, 5.4, u));
    this.raccoon.hidden = peek < 0.02;
    if (!this.raccoon.hidden) { const r = this.raccoon; rotY(r.model, r.x, r.y - (1 - peek) * 0.5, r.z, r.yaw + (1 - peek) * 0.9, 1.25); }
    // geese going south over the river at the end of the day
    const gt = (u - 3.7) / 1.1;
    this.geeseOn = gt > 0 && gt < 1;
    if (this.geeseOn) rotY(this.geeseModel, lerp(-190, 150, gt), land.WATER_Y + 78 + Math.sin(gt * 9) * 2, lerp(-330, -40, gt), Math.atan2(340, 290), 1);
  }

  /* the fire, the lamp under the awning, the lantern on the mailbox */
  pools(L, state) {
    const fy = land.height(P.fire[0], P.fire[1]), flick = 0.85 + 0.15 * Math.sin(state.time * 13) * Math.sin(state.time * 7.3);
    const mb = this.mailbox, la = this.lampAt;
    return [[P.fire[0], fy + 0.6, P.fire[1], 7.5 + this.fire * 3, la[0], la[1], la[2], 6.5, mb.x, mb.y + 0.8, mb.z - 0.3, 3.4],
            [0.96, 0.62, 0.2, clamp(this.fire, 0, 1) * flick * 0.9, 0.97, 0.78, 0.38, L.lamp * 0.7, 0.98, 0.8, 0.4, L.lamp * 0.8]];
  }

  /* the raven and the geese */
  extras(o, depthOnly) {
    const gl = this.gl;
    gl.vertexAttrib4f(4, 1, 0, 0, 232);
    for (const piece of this.raven.draw) { o.m("uModel", piece.m); gl.bindVertexArray(piece.mesh.vao); gl.drawElements(gl.TRIANGLES, piece.mesh.count, piece.mesh.type, 0); }
    if (this.geeseOn && !depthOnly) {
      o.m("uModel", this.geeseModel);
      gl.bindVertexArray(this.geese.vao); gl.drawElementsInstanced(gl.TRIANGLES, this.geese.count, this.geese.type, 0, this.geese.n);
    }
  }

  /* sparks off the fire, monarchs over the goldenrod */
  specks(mo, L, state) {
    const gl = this.gl;
    if (this.fire > 0.03) {
      mo.v3("uOrigin", [P.fire[0], land.height(P.fire[0], P.fire[1]) + 0.3, P.fire[1]]);
      mo.f("uSpec", 0, state.time, clamp(this.fire * 0.8, 0, 1), 0.035); mo.f("uMoteCol", 0.97, 0.72, 0.22);
      gl.drawArraysInstanced(gl.TRIANGLE_STRIP, 0, 4, this.motes.n);
    }
    const fly = clamp(L.w[0] * 1.4 + L.w[2] * 0.6, 0, 1);
    if (fly > 0.05) {
      mo.f("uSpec", 1, state.time, fly, 0.13); mo.f("uMoteCol", 0.86, 0.4, 0.12);
      for (const o of this.monarchs) { mo.v3("uOrigin", o); gl.drawArraysInstanced(gl.TRIANGLE_STRIP, 0, 4, 18); }
    }
  }

  /** what you would hear from where you stand, each 0..1 (for the optional sound) */
  ears() {
    const e = this.cam.eye, L = this.light;
    const toRiver = Math.abs(e[2] - land.riverZ(e[0])), toFire = Math.hypot(e[0] - P.fire[0], e[2] - P.fire[1]);
    return { wind: L.wind, river: 1 - smooth(14, 95, toRiver), fire: clamp(this.fire, 0, 1) * (1 - smooth(4, 38, toFire)),
             night: L.stars, day: clamp(L.w[0] + L.w[1] * 0.8 + L.w[2] * 0.5, 0, 1) };
  }
}
