// Bird stage: tiny cartoon birds moving the way each species typically does,
// around a little platform feeder, a tree trunk and a branch. Drawn on a
// canvas; no images. Used by assets/species-panel.js.
//
//   const stage = BirdStage.mount(container, ["Tufted Titmouse", ...]);
//   stage.destroy();
//
// Behaviors (one per species, from the table below or name keywords):
//   flit      quick in-and-out: grab a seed at the feeder, dart to the branch
//   hop       hops along the ground and the tray, feeds longer
//   walk      walks the ground with a head bob, now and then flies up
//   cling     hitches up the trunk and taps (woodpeckers), visits the feeder
//   nuthatch  works headfirst down the trunk, takes a seed and leaves
//   swoop     perches, sallies out and back (bluebirds, phoebes)
//   hover     hovers and darts (hummingbirds)
//   squirrel  scurries, climbs the pole, raids the tray
//   bee       buzzes about
// Bigger animals displace smaller ones at the feeder, as at a real one.
(function () {
  "use strict";

  // Cartoon look per species. c = colors: body, belly, head, wing, beak;
  // extras: crest, cap, mask, bib, cheek, nape, rump, eyebrow, breast, flank,
  // bars (wing bars), throat, tailUp (cocked tail), longTail, beakType
  // (cone | thin | chisel | long), size (0.7 small .. 1.4 large).
  const S = {
    "Northern Cardinal": { b: "hop", size: 1.05, c: { body: "#d8262b", belly: "#e2453f", head: "#d8262b", wing: "#b51d22", beak: "#f26b3a" }, crest: true, mask: "#1a1a1a", beakType: "cone" },
    "Tufted Titmouse": { b: "flit", size: 0.85, c: { body: "#8d939c", belly: "#eceae6", head: "#8d939c", wing: "#7b818a", beak: "#2b2b2b" }, crest: true, flank: "#e8a77a", cap: "#2b2b2b", capFront: true },
    "Carolina Chickadee": { b: "flit", size: 0.72, c: { body: "#8a9098", belly: "#ece6dc", head: "#1d1d1d", wing: "#767c84", beak: "#222" }, cheek: "#f4f4f2", bib: "#1d1d1d" },
    "Black-capped Chickadee": { b: "flit", size: 0.75, c: { body: "#8a9098", belly: "#efe4d2", head: "#1d1d1d", wing: "#6f747b", beak: "#222" }, cheek: "#f6f6f4", bib: "#1d1d1d", bars: "#d9d9d9" },
    "Chestnut-backed Chickadee": { b: "flit", size: 0.72, c: { body: "#8b4a2b", belly: "#e8e3db", head: "#3a2b22", wing: "#77808a", beak: "#222" }, cheek: "#f4f4f2", bib: "#2a2420" },
    "Carolina Wren": { b: "flit", size: 0.8, c: { body: "#a8622f", belly: "#e6b97f", head: "#a8622f", wing: "#8f5226", beak: "#3b2a1e" }, eyebrow: "#f5efe3", tailUp: true, beakType: "thin" },
    "Eastern Bluebird": { b: "swoop", size: 0.9, c: { body: "#3a6fd1", belly: "#f2f0ea", head: "#3a6fd1", wing: "#2f5fbf", beak: "#222" }, breast: "#d9773a" },
    "Mourning Dove": { b: "walk", size: 1.2, c: { body: "#c9ad8f", belly: "#dcc3a8", head: "#c4b1a0", wing: "#b3987c", beak: "#2b2b2b" }, longTail: true, spots: "#3b3029", smallHead: true },
    "Common Ground Dove": { b: "walk", size: 0.8, c: { body: "#b29a86", belly: "#c9a99a", head: "#a9a1a3", wing: "#9b8674", beak: "#c4544a" }, spots: "#5a3a2e", smallHead: true },
    "Rock Pigeon": { b: "walk", size: 1.3, c: { body: "#8f96a3", belly: "#9aa1ae", head: "#6d7584", wing: "#9aa1ae", beak: "#333" }, bars: "#2d2d33", throat: "#5e8a6e", smallHead: true },
    "Red-bellied Woodpecker": { b: "cling", size: 1.05, c: { body: "#e6ded2", belly: "#ece4d8", head: "#e6ded2", wing: "#222", beak: "#222" }, nape: "#e0312b", capRed: true, barred: true, beakType: "chisel" },
    "Downy Woodpecker": { b: "cling", size: 0.8, c: { body: "#f2f2f0", belly: "#f4f4f2", head: "#f2f2f0", wing: "#1d1d1d", beak: "#222" }, nape: "#e0312b", cap: "#1d1d1d", spots: "#f4f4f2", beakType: "chisel" },
    "Hairy Woodpecker": { b: "cling", size: 1.0, c: { body: "#f2f2f0", belly: "#f4f4f2", head: "#f2f2f0", wing: "#1d1d1d", beak: "#222" }, nape: "#e0312b", cap: "#1d1d1d", spots: "#f4f4f2", beakType: "chisel" },
    "White-breasted Nuthatch": { b: "nuthatch", size: 0.85, c: { body: "#6f87a3", belly: "#f2f2f0", head: "#f2f2f0", wing: "#5d7591", beak: "#333" }, cap: "#1d1d1d", beakType: "long" },
    "Red-breasted Nuthatch": { b: "nuthatch", size: 0.72, c: { body: "#6f87a3", belly: "#d9894d", head: "#f2f2f0", wing: "#5d7591", beak: "#333" }, cap: "#1d1d1d", eyebrow: "#f5f5f5", beakType: "long" },
    "Brown Headed Nuthatch": { b: "nuthatch", size: 0.68, c: { body: "#6f87a3", belly: "#ece6dc", head: "#8a5a3a", wing: "#5d7591", beak: "#333" }, beakType: "long" },
    "Pine Warbler": { b: "flit", size: 0.75, c: { body: "#9a9a3c", belly: "#efd94a", head: "#a2a240", wing: "#6f7268", beak: "#333" }, bars: "#e8e8e0", beakType: "thin" },
    "Yellow-rumped Warbler": { b: "flit", size: 0.75, c: { body: "#7d8592", belly: "#ece8e0", head: "#7d8592", wing: "#5b6270", beak: "#222" }, rump: "#f2d23a", flank: "#f2d23a", beakType: "thin" },
    "Yellow-throated Warbler": { b: "flit", size: 0.75, c: { body: "#8d939c", belly: "#f2f2ee", head: "#8d939c", wing: "#6f747b", beak: "#222" }, throat: "#f4d03a", mask: "#1d1d1d", beakType: "thin" },
    "Blue Jay": { b: "hop", size: 1.25, c: { body: "#3f78c9", belly: "#eef0f2", head: "#3f78c9", wing: "#2f68b9", beak: "#1d1d1d" }, crest: true, bib: "#1d1d1d", bars: "#f4f4f4", longTail: true },
    "House Finch": { b: "hop", size: 0.82, c: { body: "#9b7f6c", belly: "#e8ddd2", head: "#d23a3a", wing: "#86705f", beak: "#9a8a80" }, breast: "#d84a44", beakType: "cone" },
    "American Goldfinch": { b: "flit", size: 0.72, c: { body: "#f4d21c", belly: "#f6dc3c", head: "#f4d21c", wing: "#1d1d1d", beak: "#f0a050" }, cap: "#1d1d1d", bars: "#f4f4f4", beakType: "cone" },
    "Dark-eyed Junco": { b: "hop", size: 0.82, c: { body: "#5d636d", belly: "#f2f2f0", head: "#4f555f", wing: "#4f555f", beak: "#f0b9b2" }, beakType: "cone" },
    "White-throated Sparrow": { b: "hop", size: 0.88, c: { body: "#9b6b42", belly: "#b9bcc0", head: "#2b2b2b", wing: "#8a5a33", beak: "#777" }, throat: "#f8f8f6", eyebrow: "#f5f2e8", stripes: "#f5f2e8", beakType: "cone" },
    "Song Sparrow": { b: "hop", size: 0.85, c: { body: "#8f6a4b", belly: "#ece6dc", head: "#8a5f3f", wing: "#7a5636", beak: "#777" }, spots: "#6a4a33", beakType: "cone" },
    "Chipping Sparrow": { b: "hop", size: 0.74, c: { body: "#a37a52", belly: "#d7d9db", head: "#b85a2a", wing: "#8a6440", beak: "#333" }, eyebrow: "#f5f5f2", beakType: "cone" },
    "House Sparrow": { b: "hop", size: 0.85, c: { body: "#9b7452", belly: "#c9c6c0", head: "#8a8a8a", wing: "#86603e", beak: "#2b2b2b" }, bib: "#1d1d1d", cheek: "#ecebe6", nape: "#8a5a33", bars: "#f4f4f4", beakType: "cone" },
    "Eastern Towhee": { b: "hop", size: 1.0, c: { body: "#1d1d1d", belly: "#f2f2f0", head: "#1d1d1d", wing: "#1d1d1d", beak: "#222" }, flank: "#c4612e", longTail: true, beakType: "cone" },
    "American Robin": { b: "hop", size: 1.15, c: { body: "#5d5a58", belly: "#d9672e", head: "#2b2b2b", wing: "#55524f", beak: "#e8b23a" }, beakType: "thin" },
    "Northern Mockingbird": { b: "hop", size: 1.05, c: { body: "#8d8f92", belly: "#ecebe8", head: "#8d8f92", wing: "#55575a", beak: "#222" }, bars: "#f4f4f4", longTail: true, beakType: "thin" },
    "Gray Catbird": { b: "hop", size: 0.95, c: { body: "#6f747a", belly: "#787d83", head: "#6f747a", wing: "#62676d", beak: "#222" }, cap: "#1d1d1d", longTail: true, tailUp: true, beakType: "thin" },
    "Brown Headed Cowbird": { b: "walk", size: 0.95, c: { body: "#1d1f22", belly: "#1d1f22", head: "#5a4636", wing: "#1d1f22", beak: "#222" }, beakType: "cone" },
    "Common Grackle": { b: "walk", size: 1.2, c: { body: "#1d1f2b", belly: "#232637", head: "#2a3a6a", wing: "#1d1f2b", beak: "#111" }, longTail: true, eye: "#f2e14a", beakType: "long" },
    "European Starling": { b: "walk", size: 1.0, c: { body: "#22252c", belly: "#2a2e36", head: "#22252c", wing: "#2a2e36", beak: "#e8c23a" }, spots: "#e8e4d8", beakType: "long" },
    "Red Winged Blackbird": { b: "walk", size: 1.0, c: { body: "#16171a", belly: "#16171a", head: "#16171a", wing: "#16171a", beak: "#111" }, shoulder: "#e0312b", beakType: "long" },
    "American Crow": { b: "walk", size: 1.4, c: { body: "#141518", belly: "#141518", head: "#141518", wing: "#1b1c20", beak: "#111" }, beakType: "long" },
    "Fish Crow": { b: "walk", size: 1.35, c: { body: "#141518", belly: "#141518", head: "#141518", wing: "#1b1c20", beak: "#111" }, beakType: "long" },
    "Eastern Phoebe": { b: "swoop", size: 0.85, c: { body: "#6b6560", belly: "#ece8dc", head: "#4f4a46", wing: "#5d5853", beak: "#222" }, tailWag: true, beakType: "thin" },
    "Great Crested Flycatcher": { b: "swoop", size: 1.0, c: { body: "#6f6a52", belly: "#f0d84a", head: "#6f6a52", wing: "#5d5847", beak: "#222" }, crest: true, throat: "#a7a7a9", beakType: "thin" },
    "Anna's Hummingbird": { b: "hover", size: 0.6, c: { body: "#4a8a5a", belly: "#c9ccc8", head: "#d8327a", wing: "#9aa6a0", beak: "#222" }, beakType: "needle" },
    "Ruby-throated Hummingbird": { b: "hover", size: 0.58, c: { body: "#4a8a5a", belly: "#e2e4e0", head: "#4a8a5a", wing: "#9aa6a0", beak: "#222" }, throat: "#d8263a", beakType: "needle" },
    "Blue tit": { b: "flit", size: 0.68, c: { body: "#7b9a5a", belly: "#f0d84a", head: "#f4f4f2", wing: "#4a86c9", beak: "#222" }, cap: "#3d7cc9", mask: "#1d2a4a" },
    "Great tit": { b: "flit", size: 0.8, c: { body: "#7b9a5a", belly: "#f0d84a", head: "#1d1d1d", wing: "#6a7f8a", beak: "#222" }, cheek: "#f4f4f2", bib: "#1d1d1d", stripe: "#1d1d1d" },
    "Coal tit": { b: "flit", size: 0.66, c: { body: "#6f7882", belly: "#e8dccb", head: "#1d1d1d", wing: "#5d6670", beak: "#222" }, cheek: "#f4f4f2", bib: "#1d1d1d", bars: "#f4f4f4" },
    "Nuthatch": { b: "nuthatch", size: 0.85, c: { body: "#6f87a3", belly: "#d9a070", head: "#6f87a3", wing: "#5d7591", beak: "#333" }, mask: "#1d1d1d", beakType: "long" },
    "Robin": { b: "hop", size: 0.82, c: { body: "#8a7a5a", belly: "#f2f0ea", head: "#8a7a5a", wing: "#7a6a4c", beak: "#222" }, breast: "#e3752e", faceOrange: true, beakType: "thin" },
    "Eastern Gray Squirrel": { b: "squirrel", size: 1.0 },
    "Squirrel": { b: "squirrel", size: 1.0 },
    "Western Honeybee": { b: "bee", size: 0.4 },
  };
  S["Yellow Rumped Warbler"] = S["Yellow-rumped Warbler"];
  S["House FInch"] = S["House Finch"];
  S["Common Ground-Dove"] = S["Common Ground Dove"];
  S["Brown-headed Nuthatch"] = S["Brown Headed Nuthatch"];
  S["Brown-headed Cowbird"] = S["Brown Headed Cowbird"];
  S["Red-winged Blackbird"] = S["Red Winged Blackbird"];

  // Name keywords for species without their own entry. Large waders,
  // raptors, waterfowl and the like get no cartoon (null).
  const KEYWORDS = [
    [/\b(hummingbird)s?\b/i, { b: "hover", size: 0.6, c: { body: "#4a8a5a", belly: "#dcdedb", head: "#4a8a5a", wing: "#9aa6a0", beak: "#222" }, beakType: "needle" }],
    [/\b(sapsucker|flicker|woodpecker)s?\b/i, { b: "cling", size: 1.0, c: { body: "#e9e4dc", belly: "#efe9df", head: "#e9e4dc", wing: "#222", beak: "#222" }, nape: "#e0312b", barred: true, beakType: "chisel" }],
    [/\b(nuthatch|creeper)s?\b/i, { b: "nuthatch", size: 0.78, c: { body: "#6f87a3", belly: "#ece8e0", head: "#ece8e0", wing: "#5d7591", beak: "#333" }, cap: "#1d1d1d", beakType: "long" }],
    [/\b(warbler|vireo|kinglet|gnatcatcher|parula|redstart|yellowthroat|ovenbird|waterthrush)s?\b/i, { b: "flit", size: 0.7, c: { body: "#8f9442", belly: "#ecd86a", head: "#8f9442", wing: "#6d7158", beak: "#333" }, bars: "#ecece4", beakType: "thin" }],
    [/\b(chickadee|titmouse|tit|wren|bushtit)s?\b/i, { b: "flit", size: 0.75, c: { body: "#8d8a86", belly: "#ece6dc", head: "#6d6a66", wing: "#77736e", beak: "#2b2b2b" }, beakType: "thin" }],
    [/\b(flycatcher|phoebe|pewee|kingbird)s?\b/i, { b: "swoop", size: 0.9, c: { body: "#77756a", belly: "#ece8da", head: "#66645a", wing: "#626055", beak: "#222" }, beakType: "thin" }],
    [/\b(bluebird|thrush|veery|robin)s?\b/i, { b: "hop", size: 1.0, c: { body: "#7a6a58", belly: "#efe6da", head: "#7a6a58", wing: "#6a5c4c", beak: "#3a3a3a" }, spots: "#5a4a3a", beakType: "thin" }],
    [/\b(sparrow|junco|towhee|finch|bunting|grosbeak|siskin|longspur|cardinal|tanager)s?\b/i, { b: "hop", size: 0.85, c: { body: "#957052", belly: "#e2dbd0", head: "#8a6748", wing: "#7e5e42", beak: "#888" }, spots: "#6a4c34", beakType: "cone" }],
    [/\b(dove|pigeon)s?\b/i, { b: "walk", size: 1.15, c: { body: "#b9a48f", belly: "#cdb8a4", head: "#aaa09a", wing: "#a28e7a", beak: "#333" }, smallHead: true, longTail: true }],
    [/\b(grackle|blackbird|cowbird|starling|crow|raven|jay)s?\b/i, { b: "walk", size: 1.15, c: { body: "#1d1f24", belly: "#23262c", head: "#1d1f24", wing: "#23262c", beak: "#111" }, beakType: "long" }],
    [/\b(catbird|mockingbird|thrasher)s?\b/i, { b: "hop", size: 1.0, c: { body: "#7d7f82", belly: "#d9d7d2", head: "#7d7f82", wing: "#66686b", beak: "#222" }, longTail: true, beakType: "thin" }],
    [/\b(swallow|martin|swift)s?\b/i, { b: "swoop", size: 0.85, c: { body: "#2f4a7a", belly: "#ece8e0", head: "#2f4a7a", wing: "#26406c", beak: "#222" }, beakType: "thin" }],
  ];

  function lookup(name) {
    if (S[name]) return S[name];
    for (const [re, v] of KEYWORDS) if (re.test(name)) return v;
    return null;
  }
  const drawable = (name) => !!lookup(name);

  // ---- scene ---------------------------------------------------------------
  function scene(w, h) {
    return {
      w, h,
      ground: h - 10,
      trunkX: 16,
      feeder: { x: w * 0.55, y: h * 0.52, half: Math.min(34, w * 0.13) },
      branch: { x0: w * 0.72, x1: w - 4, y: 26 },
    };
  }

  function drawScene(ctx, sc, dark) {
    const bark = dark ? "#5a4636" : "#8a6a4e";
    // ground
    ctx.fillStyle = dark ? "#26301f" : "#cfe0b8";
    ctx.fillRect(0, sc.ground, sc.w, sc.h - sc.ground);
    // trunk
    ctx.fillStyle = bark;
    ctx.fillRect(sc.trunkX - 7, 0, 14, sc.ground);
    ctx.strokeStyle = dark ? "#4a3a2c" : "#76593f"; ctx.lineWidth = 1;
    for (let y = 8; y < sc.ground; y += 14) { ctx.beginPath(); ctx.moveTo(sc.trunkX - 4, y); ctx.lineTo(sc.trunkX + 2, y + 5); ctx.stroke(); }
    // branch
    ctx.strokeStyle = bark; ctx.lineWidth = 4; ctx.lineCap = "round";
    ctx.beginPath(); ctx.moveTo(sc.branch.x1 + 6, sc.branch.y - 4); ctx.lineTo(sc.branch.x0, sc.branch.y); ctx.stroke();
    ctx.lineWidth = 2; ctx.beginPath(); ctx.moveTo(sc.branch.x0 + 18, sc.branch.y - 1); ctx.lineTo(sc.branch.x0 + 8, sc.branch.y - 10); ctx.stroke();
    // feeder: pole, tray, seed
    const f = sc.feeder;
    ctx.strokeStyle = dark ? "#777" : "#666"; ctx.lineWidth = 2;
    ctx.beginPath(); ctx.moveTo(f.x, f.y + 3); ctx.lineTo(f.x, sc.ground); ctx.stroke();
    ctx.fillStyle = dark ? "#6b5a48" : "#9b8266";
    ctx.fillRect(f.x - f.half, f.y, f.half * 2, 4);
    ctx.fillStyle = dark ? "#cdb98a" : "#7a6640";
    for (let i = -f.half + 4; i < f.half - 3; i += 5) ctx.fillRect(f.x + i, f.y - 1.5, 2.2, 1.6);
  }

  // ---- drawing the animals ---------------------------------------------------
  function ellipse(ctx, x, y, rx, ry, rot, fill) {
    ctx.beginPath(); ctx.ellipse(x, y, rx, ry, rot || 0, 0, Math.PI * 2); ctx.fillStyle = fill; ctx.fill();
  }

  // Bird drawn facing right at origin, body length about 2u; then mirrored,
  // rotated (cling) and placed by the caller's transform.
  function drawBird(ctx, sp, a, u) {
    const c = sp.c;
    const flying = a.mode === "fly" || a.mode === "hover";
    const head = sp.smallHead ? 0.36 : 0.46;
    const bob = a.bob || 0, peck = a.peck || 0;
    // tail
    const tailLen = sp.longTail ? 1.25 : 0.85;
    const tailAng = (sp.tailUp ? -0.7 : 0.25) + (sp.tailWag ? Math.sin(a.t * 9) * 0.25 : 0) + (a.flick || 0);
    ctx.save(); ctx.translate(-0.8 * u, 0.05 * u); ctx.rotate(Math.PI + tailAng);
    ctx.beginPath(); ctx.moveTo(0, -0.18 * u); ctx.lineTo(tailLen * u, -0.26 * u); ctx.lineTo(tailLen * u, 0.26 * u); ctx.lineTo(0, 0.18 * u); ctx.closePath();
    ctx.fillStyle = c.wing; ctx.fill(); ctx.restore();
    if (sp.rump) ellipse(ctx, -0.72 * u, -0.18 * u, 0.2 * u, 0.13 * u, 0, sp.rump);
    // legs
    if (!flying) {
      ctx.strokeStyle = "#3a3330"; ctx.lineWidth = Math.max(1, 0.09 * u);
      ctx.beginPath(); ctx.moveTo(-0.1 * u, 0.5 * u); ctx.lineTo(-0.15 * u, 0.85 * u); ctx.moveTo(0.18 * u, 0.5 * u); ctx.lineTo(0.2 * u, 0.85 * u); ctx.stroke();
    }
    // body and belly
    ellipse(ctx, 0, 0, 0.95 * u, 0.6 * u, 0, c.body);
    ellipse(ctx, 0.15 * u, 0.22 * u, 0.72 * u, 0.36 * u, 0, c.belly);
    if (sp.breast) ellipse(ctx, 0.42 * u, 0.12 * u, 0.42 * u, 0.32 * u, 0, sp.breast);
    if (sp.flank) ellipse(ctx, -0.1 * u, 0.24 * u, 0.38 * u, 0.2 * u, 0, sp.flank);
    if (sp.spots) { ctx.fillStyle = sp.spots; for (const [sx, sy] of [[-0.3, -0.1], [0.05, 0.15], [0.3, 0.05], [-0.1, 0.32], [0.2, 0.34]]) ellipse(ctx, sx * u, sy * u, 0.07 * u, 0.06 * u, 0, sp.spots); }
    // head (bobs and pecks)
    const hx = 0.78 * u + bob * 0.25 * u + peck * 0.25 * u, hy = -0.42 * u + peck * 0.5 * u;
    ellipse(ctx, hx, hy, head * u, head * u, 0, c.head);
    if (sp.cheek) ellipse(ctx, hx + 0.02 * u, hy + 0.1 * u, head * 0.62 * u, head * 0.42 * u, 0, sp.cheek);
    if (sp.cap) { ctx.save(); ctx.beginPath(); ctx.ellipse(hx, hy, head * u, head * u, 0, Math.PI * 1.02, Math.PI * (sp.capFront ? 1.75 : 1.98)); ctx.lineTo(hx, hy); ctx.closePath(); ctx.fillStyle = sp.cap; ctx.fill(); ctx.restore(); }
    if (sp.capRed) { ctx.save(); ctx.beginPath(); ctx.ellipse(hx, hy, head * u, head * u, 0, Math.PI * 1.0, Math.PI * 1.9); ctx.lineTo(hx, hy); ctx.closePath(); ctx.fillStyle = sp.nape; ctx.fill(); ctx.restore(); }
    else if (sp.nape) ellipse(ctx, hx - head * 0.75 * u, hy - head * 0.2 * u, head * 0.35 * u, head * 0.3 * u, 0, sp.nape);
    if (sp.faceOrange) ellipse(ctx, hx + 0.12 * u, hy + 0.1 * u, head * 0.75 * u, head * 0.7 * u, 0, sp.breast);
    if (sp.throat) ellipse(ctx, hx + 0.08 * u, hy + head * 0.75 * u, head * 0.5 * u, head * 0.32 * u, 0, sp.throat);
    if (sp.bib) ellipse(ctx, hx + 0.05 * u, hy + head * 0.85 * u, head * 0.5 * u, head * 0.35 * u, 0, sp.bib);
    if (sp.eyebrow) { ctx.strokeStyle = sp.eyebrow; ctx.lineWidth = Math.max(1, 0.08 * u); ctx.beginPath(); ctx.moveTo(hx - 0.25 * u, hy - 0.14 * u); ctx.lineTo(hx + 0.28 * u, hy - 0.12 * u); ctx.stroke(); }
    if (sp.mask) ellipse(ctx, hx + head * 0.62 * u, hy + 0.03 * u, head * 0.42 * u, head * 0.34 * u, 0, sp.mask);
    if (sp.crest) {
      ctx.beginPath(); ctx.moveTo(hx - head * 0.6 * u, hy - head * 0.55 * u); ctx.lineTo(hx - head * 0.9 * u, hy - head * 1.55 * u); ctx.lineTo(hx + head * 0.25 * u, hy - head * 0.85 * u); ctx.closePath();
      ctx.fillStyle = sp.capFront ? c.head : c.head; ctx.fill();
    }
    // beak
    const bt = sp.beakType || "short";
    const bl = { cone: 0.32, thin: 0.36, chisel: 0.5, long: 0.48, needle: 0.9, short: 0.26 }[bt] * u;
    const bw = { cone: 0.2, thin: 0.08, chisel: 0.1, long: 0.09, needle: 0.04, short: 0.12 }[bt] * u;
    const bx = hx + head * 0.92 * u, by = hy + 0.04 * u;
    ctx.beginPath(); ctx.moveTo(bx - 0.02 * u, by - bw); ctx.lineTo(bx + bl, by + (bt === "needle" ? 0.08 * u : 0)); ctx.lineTo(bx - 0.02 * u, by + bw); ctx.closePath();
    ctx.fillStyle = c.beak; ctx.fill();
    // eye
    ellipse(ctx, hx + head * 0.38 * u, hy - head * 0.12 * u, Math.max(1, 0.1 * u), Math.max(1, 0.1 * u), 0, sp.eye || "#111");
    // wing: folded on the body, or flapping
    if (flying) {
      const flap = Math.sin(a.t * (a.mode === "hover" ? 60 : 22));
      ctx.save(); ctx.translate(-0.05 * u, -0.25 * u); ctx.rotate(-0.4 - flap * 0.9);
      ellipse(ctx, -0.35 * u, 0, 0.7 * u, 0.24 * u, 0, a.mode === "hover" ? "rgba(170,180,175,0.55)" : c.wing);
      ctx.restore();
    } else {
      ellipse(ctx, -0.12 * u, -0.05 * u, 0.62 * u, 0.34 * u, -0.12, c.wing);
      if (sp.barred) { ctx.strokeStyle = "#f2efe8"; ctx.lineWidth = Math.max(1, 0.06 * u); for (let i = -0.55; i < 0.4; i += 0.18) { ctx.beginPath(); ctx.moveTo(i * u, -0.3 * u); ctx.lineTo((i + 0.06) * u, 0.2 * u); ctx.stroke(); } }
      if (sp.bars) { ctx.strokeStyle = sp.bars; ctx.lineWidth = Math.max(1, 0.06 * u); ctx.beginPath(); ctx.moveTo(-0.45 * u, -0.08 * u); ctx.lineTo(0.15 * u, -0.06 * u); ctx.stroke(); }
      if (sp.shoulder) ellipse(ctx, 0.12 * u, -0.2 * u, 0.18 * u, 0.1 * u, 0, sp.shoulder);
    }
  }

  function drawSquirrel(ctx, a, u) {
    const gray = "#8b8a88", light = "#d9d4cc";
    const tw = Math.sin(a.t * 6) * 0.15 + (a.flick || 0);
    // tail: big curl behind
    ctx.save(); ctx.translate(-0.9 * u, -0.1 * u); ctx.rotate(-1.1 + tw);
    ellipse(ctx, 0, -0.75 * u, 0.42 * u, 0.95 * u, 0.2, "#9a9896");
    ellipse(ctx, 0.05 * u, -0.75 * u, 0.26 * u, 0.72 * u, 0.2, "#b3b0ac");
    ctx.restore();
    ellipse(ctx, 0, 0, 0.95 * u, 0.5 * u, 0, gray);
    ellipse(ctx, 0.2 * u, 0.2 * u, 0.6 * u, 0.25 * u, 0, light);
    const hx = 0.9 * u + (a.peck || 0) * 0.2 * u, hy = -0.3 * u + (a.peck || 0) * 0.25 * u;
    ellipse(ctx, hx, hy, 0.4 * u, 0.33 * u, 0, gray);
    ellipse(ctx, hx - 0.12 * u, hy - 0.35 * u, 0.1 * u, 0.15 * u, -0.3, gray);
    ellipse(ctx, hx + 0.18 * u, hy - 0.05 * u, Math.max(1, 0.07 * u), Math.max(1, 0.07 * u), 0, "#111");
    ellipse(ctx, hx + 0.38 * u, hy + 0.05 * u, Math.max(1, 0.06 * u), Math.max(1, 0.05 * u), 0, "#333");
    const leg = a.mode === "run" ? Math.sin(a.t * 30) * 0.2 * u : 0;
    ctx.strokeStyle = "#6f6e6c"; ctx.lineWidth = Math.max(1, 0.14 * u); ctx.lineCap = "round";
    ctx.beginPath(); ctx.moveTo(-0.5 * u, 0.35 * u); ctx.lineTo(-0.55 * u + leg, 0.62 * u); ctx.moveTo(0.5 * u, 0.35 * u); ctx.lineTo(0.55 * u - leg, 0.62 * u); ctx.stroke();
  }

  function drawBee(ctx, a, u) {
    ellipse(ctx, 0, 0, 0.9 * u, 0.55 * u, 0, "#e8b830");
    ctx.fillStyle = "#2a2118"; for (const x of [-0.35, 0.05, 0.42]) ctx.fillRect(x * u, -0.5 * u, 0.16 * u, 1.0 * u);
    const f = Math.sin(a.t * 70);
    ellipse(ctx, -0.1 * u, -0.6 * u - f * 0.1 * u, 0.45 * u, 0.25 * u, -0.4, "rgba(230,240,255,0.7)");
  }

  // ---- behavior --------------------------------------------------------------
  const rnd = (a, b) => a + Math.random() * (b - a);
  const pick = (arr) => arr[Math.floor(Math.random() * arr.length)];

  function makeAgent(name, sc, i) {
    const sp = lookup(name);
    const a = { name, sp, b: sp.b, t: Math.random() * 10, x: rnd(30, sc.w - 20), y: sc.ground - 6, face: Math.random() < 0.5 ? 1 : -1,
      mode: "perch", timer: rnd(0.3, 2), u: 7 * (sp.size || 1), rank: (sp.size || 1) * (sp.b === "squirrel" ? 10 : 1) };
    a.offstage = true; // everyone starts off-stage and arrives
    a.x = Math.random() < 0.5 ? -20 : sc.w + 20; a.y = rnd(10, sc.ground - 20);
    a.mode = "away"; a.timer = 0.4 + i * rnd(0.8, 1.6);
    return a;
  }

  function flyTo(a, x, y, then, speed) {
    a.mode = a.b === "hover" ? "hover" : "fly";
    a.fx = a.x; a.fy = a.y; a.tx = x; a.ty = y; a.then = then;
    const d = Math.hypot(x - a.x, y - a.y);
    a.dur = Math.max(0.25, d / (speed || (a.b === "walk" ? 90 : 130)));
    a.prog = 0;
    a.face = x >= a.x ? 1 : -1;
  }

  // Perch spots
  function spots(sc, a) {
    const f = sc.feeder, gy = sc.ground - a.u * 0.85;
    return {
      feeder: () => ({ x: f.x + rnd(-f.half + 6, f.half - 6), y: f.y - a.u * 0.85 }),
      branch: () => ({ x: rnd(sc.branch.x0 + 8, sc.branch.x1 - 6), y: sc.branch.y - a.u * 0.85 }),
      ground: () => ({ x: rnd(40, sc.w - 16), y: gy }),
      trunk: () => ({ x: sc.trunkX + 7 + a.u * 0.55, y: rnd(16, sc.ground - 18) }),
      off: () => ({ x: Math.random() < 0.5 ? -24 : sc.w + 24, y: rnd(5, sc.h * 0.5) }),
    };
  }

  // Feeder occupancy: bigger animals displace smaller ones
  function claimFeeder(a, agents) {
    for (const o of agents) {
      if (o === a || o.at !== "feeder") continue;
      if (o.rank < a.rank * 0.95) { o.timer = 0; o.scared = true; }
    }
  }

  function decide(a, sc, agents) {
    const P = spots(sc, a);
    // A much bigger animal on the tray (a squirrel, a jay) keeps small birds off it
    const bully = (o) => o !== a && o.at === "feeder" && o.rank > a.rank * 1.3;
    const go = (where, then) => {
      if (where === "feeder" && agents.some(bully)) where = a.b === "walk" || a.b === "hop" ? "ground" : "branch";
      const p = P[where](); a.at = null;
      flyTo(a, p.x, p.y, () => { a.at = where; then(); });
      if (where === "feeder") claimFeeder(a, agents);
    };
    const perch = (secs, mode) => { a.mode = mode || "perch"; a.timer = secs; };
    a.scared = false;
    switch (a.b) {
      case "flit": {
        const r = Math.random();
        if (a.at === "feeder") go(r < 0.55 ? "branch" : "off", () => perch(rnd(0.4, 1.2)));
        else if (a.at === "branch" || a.at === "ground") go(r < 0.7 ? "feeder" : "off", () => perch(rnd(0.4, 1.1), a.at === "feeder" ? "feed" : "perch"));
        else go(r < 0.75 ? "feeder" : "branch", () => perch(rnd(0.5, 1.2), a.at === "feeder" ? "feed" : "perch"));
        break;
      }
      case "hop": {
        if (a.at === "ground" && Math.random() < 0.6) { a.mode = "hop"; a.hopFrom = a.x; a.hopTo = Math.min(sc.w - 12, Math.max(36, a.x + a.face * rnd(8, 22) * (Math.random() < 0.25 ? -1 : 1))); a.face = a.hopTo > a.x ? 1 : -1; a.prog = 0; a.dur = 0.28; a.baseY = a.y; break; }
        const r = Math.random();
        if (a.at === "feeder") go(r < 0.5 ? "ground" : r < 0.8 ? "branch" : "off", () => perch(rnd(1, 2.5), a.at === "ground" ? "feed" : "perch"));
        else go(r < 0.55 ? "feeder" : "ground", () => perch(rnd(1.5, 3.5), "feed"));
        break;
      }
      case "walk": {
        if (a.at === "ground" && Math.random() < 0.75) { a.mode = "walk"; a.walkTo = Math.min(sc.w - 12, Math.max(36, a.x + (Math.random() < 0.5 ? -1 : 1) * rnd(15, 50))); a.face = a.walkTo > a.x ? 1 : -1; break; }
        if (a.at === "ground") go(Math.random() < 0.55 ? "feeder" : "branch", () => perch(rnd(2, 4), a.at === "feeder" ? "feed" : "perch"));
        else go("ground", () => perch(rnd(1, 2), "feed"));
        break;
      }
      case "cling": {
        if (a.at === "trunk" && Math.random() < 0.75) { a.mode = "hitch"; a.hitches = Math.floor(rnd(2, 5)); a.timer = 0.25; break; }
        if (a.at === "trunk") go("feeder", () => perch(rnd(1.5, 3), "feed"));
        else go("trunk", () => perch(rnd(0.6, 1.4), "tap"));
        break;
      }
      case "nuthatch": {
        if (a.at === "trunk" && Math.random() < 0.6) { a.mode = "descend"; a.hitches = Math.floor(rnd(2, 5)); a.timer = 0.22; break; }
        if (a.at === "trunk") go("feeder", () => perch(rnd(0.4, 0.9), "feed"));
        else go("trunk", () => perch(rnd(0.5, 1.2), "perch"));
        break;
      }
      case "swoop": {
        if (a.at === "branch") { const g = P.ground(); flyTo(a, g.x, g.y, () => { a.at = "ground"; a.mode = "feed"; a.timer = 0.35; }, 170); }
        else go(Math.random() < 0.3 ? "feeder" : "branch", () => perch(rnd(1.2, 2.6), a.at === "feeder" ? "feed" : "perch"));
        break;
      }
      case "hover": {
        const p = { x: rnd(40, sc.w - 20), y: rnd(14, sc.ground - 30) };
        flyTo(a, p.x, p.y, () => { a.mode = "hover"; a.timer = rnd(0.5, 1.5); a.at = "air"; }, 220);
        break;
      }
      case "squirrel": {
        if (a.at === "feeder") { a.mode = "run"; a.at = null; a.runTo = rnd(40, sc.w - 20); a.y = sc.ground - a.u * 0.62; a.face = a.runTo > a.x ? 1 : -1; break; }
        if (a.at === "ground" && Math.random() < 0.5) { a.mode = "climb"; a.face = sc.feeder.x > a.x ? 1 : -1; break; }
        a.mode = "run"; a.runTo = Math.random() < 0.15 ? (Math.random() < 0.5 ? -30 : sc.w + 30) : rnd(40, sc.w - 20); a.y = sc.ground - a.u * 0.62; a.face = a.runTo > a.x ? 1 : -1;
        break;
      }
      case "bee": {
        flyTo(a, rnd(30, sc.w - 10), rnd(10, sc.ground - 10), () => { a.mode = "hover"; a.timer = rnd(0.3, 1); a.at = "air"; }, 60);
        break;
      }
    }
  }

  function step(a, dt, sc, agents) {
    a.t += dt;
    a.peck = 0; a.bob = 0; a.flick = 0;
    switch (a.mode) {
      case "away": a.timer -= dt; if (a.timer <= 0) { a.at = null; decide(a, sc, agents); } return;
      case "fly": case "hover": {
        if (a.dur) {
          a.prog = Math.min(1, a.prog + dt / a.dur);
          const k = a.prog, e = k < 0.5 ? 2 * k * k : 1 - Math.pow(-2 * k + 2, 2) / 2;
          a.x = a.fx + (a.tx - a.fx) * e;
          // bounding flight for small birds, a gentle arc for big ones
          const arc = a.b === "flit" || a.b === "hop" ? Math.sin(k * Math.PI * 3) * 4 : 0;
          a.y = a.fy + (a.ty - a.fy) * e - Math.sin(k * Math.PI) * Math.min(18, Math.abs(a.tx - a.fx) * 0.15) + arc;
          if (a.prog >= 1) { a.dur = 0; a.x = a.tx; a.y = a.ty; const off = a.x < -10 || a.x > sc.w + 10; if (off) { a.mode = "away"; a.timer = rnd(1, 4); a.at = null; } else if (a.then) a.then(); }
          return;
        }
        a.timer -= dt; a.y += Math.sin(a.t * 8) * 0.15; if (a.timer <= 0) decide(a, sc, agents); return;
      }
      case "perch": a.timer -= dt; a.flick = Math.sin(a.t * 3) > 0.97 ? -0.3 : 0; if (Math.sin(a.t * 1.7 + a.x) > 0.96) a.face = -a.face; if (a.timer <= 0 || a.scared) decide(a, sc, agents); return;
      case "feed": case "tap": a.timer -= dt; a.peck = Math.max(0, Math.sin(a.t * (a.mode === "tap" ? 26 : 12))) * 0.6; if (a.timer <= 0 || a.scared) decide(a, sc, agents); return;
      case "hop": {
        a.prog = Math.min(1, a.prog + dt / a.dur);
        a.x = a.hopFrom + (a.hopTo - a.hopFrom) * a.prog; a.y = a.baseY - Math.sin(a.prog * Math.PI) * 5;
        if (a.prog >= 1) { a.y = a.baseY; a.mode = "feed"; a.timer = rnd(0.3, 1.0); }
        return;
      }
      case "walk": {
        const dx = a.walkTo - a.x, v = 18 * dt;
        a.bob = Math.sin(a.t * 12) * 0.6;
        if (Math.abs(dx) <= v) { a.x = a.walkTo; a.mode = "feed"; a.timer = rnd(0.6, 1.6); } else a.x += Math.sign(dx) * v;
        return;
      }
      case "hitch": case "descend": {
        a.timer -= dt;
        if (a.timer <= 0) {
          a.y += (a.mode === "hitch" ? -1 : 1) * rnd(5, 9);
          a.y = Math.max(14, Math.min(sc.ground - 16, a.y));
          a.hitches -= 1; a.timer = 0.32;
          if (a.hitches <= 0) { a.mode = a.b === "cling" ? "tap" : "perch"; a.timer = rnd(0.5, 1.2); }
        }
        return;
      }
      case "run": {
        const dx = a.runTo - a.x, v = 70 * dt;
        if (Math.abs(dx) <= v) {
          a.x = a.runTo;
          if (a.x < -10 || a.x > sc.w + 10) { a.mode = "away"; a.timer = rnd(2, 5); a.at = null; return; }
          a.at = "ground"; a.mode = "perch"; a.timer = rnd(0.4, 1.2);
        } else a.x += Math.sign(dx) * v;
        return;
      }
      case "climb": {
        // run to the pole, climb, then sit on the tray and eat
        const f = sc.feeder;
        if (Math.abs(a.x - f.x) > 2) { a.x += Math.sign(f.x - a.x) * Math.min(Math.abs(f.x - a.x), 70 * dt); return; }
        a.y -= 45 * dt;
        if (a.y <= f.y - a.u * 0.62) { a.y = f.y - a.u * 0.62; a.at = "feeder"; claimFeeder(a, agents); a.mode = "feed"; a.timer = rnd(2.5, 4.5); }
        return;
      }
    }
  }

  function drawAgent(ctx, a) {
    if (a.mode === "away") return;
    ctx.save();
    ctx.translate(a.x, a.y);
    const onTrunk = (a.b === "cling" || a.b === "nuthatch") && a.at === "trunk" && a.mode !== "fly";
    if (onTrunk) {
      // vertical on the bark: woodpeckers head up, nuthatches head down
      // belly against the bark in both cases
      if (a.b === "nuthatch") ctx.rotate(Math.PI / 2);
      else { ctx.rotate(-Math.PI / 2); ctx.scale(1, -1); }
    } else if (a.mode === "climb" && a.y < a.groundY - 2) {
      ctx.rotate(-Math.PI / 2);
    } else {
      ctx.scale(a.face, 1);
    }
    if (a.b === "squirrel") drawSquirrel(ctx, a, a.u);
    else if (a.b === "bee") drawBee(ctx, a, a.u);
    else drawBird(ctx, a.sp, a, a.u);
    ctx.restore();
  }

  function isDark() {
    const m = getComputedStyle(document.body).backgroundColor.match(/\d+/g);
    return m ? (0.299 * m[0] + 0.587 * m[1] + 0.114 * m[2]) < 128 : false;
  }

  function mount(container, names, opts = {}) {
    const list = names.filter(drawable);
    if (!list.length) return null;
    const canvas = document.createElement("canvas");
    canvas.className = "bird-stage";
    canvas.setAttribute("role", "img");
    canvas.setAttribute("aria-label", `Cartoon of ${list.slice(0, 4).join(", ")}${list.length > 4 ? " and others" : ""} moving the way they typically do`);
    container.append(canvas);
    const ctx = canvas.getContext("2d");
    const reduced = matchMedia("(prefers-reduced-motion: reduce)").matches;
    let sc, agents = [], raf = 0, last = 0, alive = true;

    function size() {
      const w = Math.max(160, container.clientWidth), h = opts.height || 136, dpr = window.devicePixelRatio || 1;
      canvas.width = w * dpr; canvas.height = h * dpr; canvas.style.width = w + "px"; canvas.style.height = h + "px";
      ctx.setTransform(dpr, 0, 0, dpr, 0, 0);
      sc = scene(w, h);
      const per = list.length === 1 ? (lookup(list[0]).b === "squirrel" ? 1 : 3) : 1;
      agents = list.slice(0, opts.max || 6).flatMap((n) => Array.from({ length: per }, () => n)).map((n, i) => { const a = makeAgent(n, sc, i); a.groundY = sc.ground - a.u * 0.62; return a; });
    }
    size();

    function frame(now) {
      if (!alive) return;
      const dt = Math.min(0.05, (now - (last || now)) / 1000); last = now;
      const dark = isDark();
      ctx.clearRect(0, 0, sc.w, sc.h);
      drawScene(ctx, sc, dark);
      for (const a of agents) { if (!reduced) step(a, dt, sc, agents); }
      // draw small things in front of big ones
      [...agents].sort((p, q) => q.u - p.u).forEach((a) => drawAgent(ctx, a));
      raf = requestAnimationFrame(frame);
    }
    if (reduced) {
      // Still picture: place everyone at the feeder, branch or ground once
      for (const a of agents) { const P = spots(sc, a); const p = P[a.b === "walk" ? "ground" : a.b === "cling" || a.b === "nuthatch" ? "trunk" : "feeder"](); a.x = p.x; a.y = p.y; a.mode = "perch"; a.at = a.b === "cling" || a.b === "nuthatch" ? "trunk" : null; }
    }
    raf = requestAnimationFrame(frame);
    const ro = new ResizeObserver(() => { if (Math.abs(container.clientWidth - sc.w) > 4) size(); });
    ro.observe(container);
    return { destroy() { alive = false; cancelAnimationFrame(raf); ro.disconnect(); canvas.remove(); } };
  }

  window.BirdStage = { mount, drawable };
})();
