# Blood animation/effects repo catalogue

Snapshot 26 Dec 2026. Blood (anomalyco/blood) launched 22 Dec 2026, so most
repos are days old, pinned to Blood 0.0.19-0.0.23, and likely to break between
releases. Stars are snapshots from that date and will have moved. Feature
claims are largely README/author claims unless noted. X evidence comes from
web-indexed posts and articles citing X; verify before quoting.

Platform key: **[desktop]** native binary, **[web]** browser/Wasm,
**[both]** same source ships native and browser. Most showcases are [web];
leech and bloodshot are the [desktop] references; bones-games-engine claims
[both].

## Flagship

- [anomalyco/bloodshot](https://github.com/anomalyco/bloodshot) [desktop] — code-first
  film studio in Blood, ~2,500 stars at snapshot. Whole 3D path-traced short
  film + soundtrack as one codebase, single ~5 MB native binary. Procedural
  meshes, sparse SDF sculpting, MetalRT/WGSL path tracing, fluid/fire/smoke/
  fracture simulation, lip-sync, kinetic typography, 2D motion graphics,
  deterministic per-frame rendering, beat-locked synthesized audio. Caveat:
  shipped starter films are seconds long; v0.1.x breaking changes expected.
- [KovaForge/leech](https://github.com/KovaForge/leech) [desktop] — native disk
  explorer, treemap tiles as glass vessels of red liquid. Hand-rolled CPU
  integrator + custom GPU materials, tank sloshing physics, identity-keyed
  relayout. Fork of [cyriltovena/leech](https://github.com/cyriltovena/leech)
  (MIT). The native UI effects reference; see SKILL.md.

## Full apps and design systems

- [decocereus/blood-code](https://github.com/decocereus/blood-code) [web] —
  custom frontend for T3 Code, shared on X 23 Dec 2026 ("BLOOD CODE"),
  25 stars at 27 Dec snapshot, v1.3.0. The best full-product Blood web app
  found: Blood owns protocol, state and rendering to Wasm (21.3 MB module,
  split so first visit is 3.6 MB compressed, rest when quiet), small JS shell
  binds browser APIs, Blood diffs regions per frame and sends compact DOM
  changes to `shell.js`. Blood Mode: click the drop, every icon fills with
  blood, more flows on All agents, usage figures turn red. First time per
  device the switch is a one-minute transformation ride with a jump scare
  and sound: a 1.6 s SVG/CSS reveal (`shell/blood-reveal.css`, drawing in
  `src/blood_reveal.blood`: drop runs, beast lunges in 3D planes, scene
  tears into strands/cords) over a canvas ride (`ride/`, skip button fades
  in at 2.4 s). Escape skips, Reduce Motion skips entirely, Settings can
  turn it off or replay it. macOS app wrapper in `native/mac/`, but the app
  itself is web/Wasm. See SKILL.md transformation pattern.
- [ShareX/blood-icons](https://github.com/ShareX/blood-icons) [both], the fork to
  use, from [decocereus/blood-icons](https://github.com/decocereus/blood-icons):
  2,234 animated SVG icons written in Blood (2,231 Lucide + 3 originals),
  0 stars at snapshot, v0.1.1. Blood renders SVG, plain CSS animates, no JS
  or runtime deps. Red liquid sits inside each outline and sloshes/rises on
  hover or keyboard focus (bell swings, rocket lifts), per-icon motion
  assigned in `src/moves.blood`, keyframes in `style/icons.css`. Motion and
  fill toggle independently (`.still()`/`.dry()`, parent classes for whole
  regions), `.full()` active state, stroke weights, tree-shaken constants
  ~800 bytes per referenced icon, full set ~1.8 MB or 1.1 MB brotli pack on
  demand. Reduced motion respected in the stylesheet. See SKILL.md icon
  fill pattern. The fork's `feat/desktop` branch adds `desktop/`, a native
  renderer for `pkg/ui` windows with all 43 moves (seen on Linux only).
- [decocereus/blood-mono](https://github.com/decocereus/blood-mono) [both] —
  variable monospace typeface designed for Blood Code, 1 star at snapshot.
  Not animation code, but the typographic half of the same design system:
  weights 300-700 in one variable font, same advance width at every weight
  so columns stay aligned, drop motif inside `0` and above `i`/`j`, nine
  two-cell programming ligatures, ~25 KB WOFF2 for web, TTF for editors.
  Glyphs generated from strokes on a 600x1000 grid (Python sources).
  Weight-axis animation (`font-variation-settings` transition) is safe here
  precisely because advance widths never change.

- [robinbraemer/blood-mono](https://github.com/robinbraemer/blood-mono) [web] —
  unrelated to decocereus/blood-mono above despite the same name and
  font-family. A colour variable font that syntax-highlights Blood code
  by itself (lexer in contextual alternates, works in a plain textarea,
  no JS) and bleeds: `DRIP`/`FALL` axes 0-100 animate simulated blood
  drops (physics.py, ~75 stored moments per drop), `FALL` 100 loops to
  0, 4.6 s loop at 60 fps in Chrome/WebKit. Geist Mono letters, WOFF2
  236 KB, TTF ~1.1 MB, `font-palette: dark/light`, `"ss01"` every
  lowercase bleeds, `"calt" 0` highlighting off. Knows Blood 0.0.19,
  rebuild for new keywords; 99.995% agreement with tree-sitter grammar
  on Blood source. Font OFL 1.1, code MIT. See SKILL.md font animation.

## Particles and fluids

- [kvvasuu/blood-bath](https://github.com/kvvasuu/blood-bath) [web] — real-time 3D
  blood pool, stir with pointer, phone tilt gravity. 3D FLIP solver in Blood,
  10k-100k particles (200k via URL), 80 KB Wasm, 60 steps/sec in a worker,
  WebGPU density field + ray-marched surface, WGSL shaders, synthesized audio.
- [nearbycoder/only-blood](https://github.com/nearbycoder/only-blood) [web] — climb
  out of a living body as blood rises. 7,200 SPH particles, SDF organs that
  breathe/beat/twitch, 2 kHz heart simulation driving ECG, GPU thin-film
  flow, procedural climber animation. ~3,700 lines to one Wasm file.
- [IKatsuba/bloodswarm](https://github.com/IKatsuba/bloodswarm) [desktop] — two AI
  agents command liquid particle swarms over MCP in your terminal. 160x100
  half-block canvas, 24-bit colour, liquid rendering with bloom, procedural
  terrain, shockwaves, 60 ticks/sec, ~1.5 MB binary. Best terminal example.
- [luiscleto/bloodsweeper](https://github.com/luiscleto/bloodsweeper) [web] —
  Minesweeper where the show is the point: ray tracer, two fluid simulations,
  camera, synthesized sound, all Blood in a worker. Reduced-motion disables
  effects.

## Shaders, WebGPU, rendering

- [nearbycoder/blood-of-duty](https://github.com/nearbycoder/blood-of-duty) [web] —
  browser FPS, everything in Blood to one 336 KB Wasm module, no asset files.
  WebGPU/WGSL renderer, procedural maps, HDR lighting, soft shadows, AO, SSR,
  TAA, motion blur, bloom, auto-exposure, film tone mapping, blood rain,
  dripping title shader.
- [Dachacho/mitosis](https://github.com/Dachacho/mitosis) [web] — interactive
  liquid sculptures + 32-second real-time eclipse film. Blood builds
  variable-radius drops in 3D, WebGL 2 depth/normal/lighting, 120 Hz target,
  offline film renderer in Blood.
- [wlkr-si/dapple](https://github.com/wlkr-si/dapple) [web] — type a word in glass,
  drag a light, smash letters, shards drift home. No shader, no GPU: CPU ray
  tracing in Blood through exact font Bezier outlines, refraction/dispersion,
  Fresnel, caustics, multi-exposure motion blur, rigid-body letter physics,
  synthesized glass notes. 278 KB Wasm.
- [R44VC0RP/bloom](https://github.com/R44VC0RP/bloom) [web] — DOOM shareware
  rewritten from scratch in one Blood file, playable in an X post. Software
  BSP renderer, 35 Hz tick, 34,692-byte zero-import Wasm from 2,359 lines,
  OPL2-style music synthesis. Needs original `doom1.wad`.

## Springs and UI motion

- [erkamyaman/blood-native](https://github.com/erkamyaman/blood-native) [desktop] —
  native iOS/Android apps in Blood with Expo/Fabric. Motion physics in
  compiled Blood frame by frame, interruptible springs, drag with velocity
  handoff, liquid dragging demo, 10,000-row lists, Reduce Motion support.
  Best springs/UI-motion example.
- Blood's own `pkg/ui/examples/motion_lab.blood` and `smoke.blood` in
  [anomalyco/blood](https://github.com/anomalyco/blood) — motion tracks,
  canvas Drift pulse/ring/spin. Start here before any community repo.

## Text effects

- dapple (above) for glass type. 
- [tuancookiez-hub/bloodyframes](https://github.com/tuancookiez-hub/bloodyframes) [desktop]
  — videos from code: function of frame number to MP4 with sound. SVG scenes,
  springs, measured text, scene transitions, karaoke captions lighting word
  by word, fragment shaders, glass/water refraction, 3D, Lottie.
- bloodshot kinetic typography (above).
- 5calvinw/liquid-text-blood — liquid text simulation, JavaScript vs Blood
  comparison (via awesome-blood listing, not directly verified).

## Film and animation studios

- bloodshot (above) first.
- bloodyframes (above) for Remotion-style programmatic video.
- [nearbycoder/blood-studios](https://github.com/nearbycoder/blood-studios) [web] —
  animation studio for short films from script/storyboard. Blood Wasm kernel
  evaluates keyframe curves, parent transforms, procedural motion, mouth
  movement; layered 2D rigs, SVG path editing, MCP agent control, MP4 and
  animated GLB export.

## Games

- bloom, blood-of-duty, only-blood (above).
- [fedeya/sandtype](https://github.com/fedeya/sandtype) [web] — desert rhythm
  typing game, every keystroke a footstep, worm hears your rhythm. Blood to
  Wasm, WebGL 2 + Canvas 2D fallback, reduced-motion, synthesized sound,
  single-file offline HTML.
- [zhabinskiy/blood-patch-six](https://github.com/zhabinskiy/blood-patch-six) [web]
  — plug six cables into matching holes, each connection adds a music layer.
  Rope physics, GLSL shaders, TAA accumulating until the picture settles,
  adaptive resolution, one self-contained HTML file.
- [Blankeos/rubedo](https://github.com/Blankeos/rubedo) [web] — cube puzzle that
  bleeds and solves itself while its heart speeds up. Blood holds
  cube/solver/turn easing/camera/drops/ripples/heartbeat in Wasm, JS draws
  WebGL 2. ~128 KB total.
- [nathanqueme/santa-vs-everybody](https://github.com/nathanqueme/santa-vs-everybody) [web]
  — 3D browser fighting game, fighters/ragdolls/crowd/camera/sound in Blood
  Wasm, no engine, no downloaded models.

## Engines

- [spacemandev-git/bones-games-engine](https://github.com/spacemandev-git/bones-games-engine) [both]
  — AI-native game engine in Blood, agent writes code + text recipes, native
  and browser WebGPU from same source, sandboxed Wasm grafts/mods.
- [devteapot/bloody](https://github.com/devteapot/bloody) [both] — agent-first ECS
  engine, Vulkan/WebGPU/Wasm, GGX PBR, PCF shadows, HDR bloom, SSAO/SSR, SDF
  2D shapes, GPU compute particles and ribbons, skeletal animation with
  spring-bone hair/coat, WGSL toon shaders.
- [gensprite-org/systole](https://github.com/gensprite-org/systole) [desktop] — smaller
  2D/3D engine for coding agents, JSON scenes, physics, fonts, sound,
  headless agent play/testing. No browser yet.
- [acifani/vita](https://github.com/acifani/vita) [web] — Conway's Game of Life in
  Wasm written twice, Go and Blood, swap engine mid-game. Clean cellular
  automata comparison.

## X-shared, repo not verified

Real X moments, no public GitHub repo recovered at snapshot. Do not present
as repos:

- WebDevCody, one million zombies in the browser coded with Blood, They Are
  Billions clone, later added a nuke.
- Pete Sena platelet game, Blood logic to 6.7 KB Wasm, visuals one WebGL
  shader, built with Claude Code.
- Last Drop (KRNL Studio), 3D arena game flooding in realtime, claimed 52 KB
  including soundtrack, shared in reply to Blood's account.

## Discovery indexes

- [ExtraBinoss/awesome-blood](https://github.com/ExtraBinoss/awesome-blood) —
  large index claiming 1,100+ repos. Useful discovery, treat counts and
  completeness skeptically; many agent-generated projects.
- [rbobillot/awesome-blood](https://github.com/rbobillot/awesome-blood) —
  smaller curated list.

## Judgement

Bloodshot is the only animation repo with real traction at snapshot. Most
impressive community effects: nearbycoder's trio (blood-of-duty, only-blood,
blood-studios), kvvasuu/blood-bath for pure fluid spectacle, wlkr-si/dapple
for text/glass, leech for native UI, decocereus/blood-code + blood-icons
(use the ShareX/blood-icons fork) + blood-mono for a full product design
system with a theme transformation, robinbraemer/blood-mono for bleeding
highlighted code. Dominant architecture: Blood simulation
to WebAssembly, WGSL/GLSL/WebGL rendering, procedural everything, synthesized
sound, no asset files.
