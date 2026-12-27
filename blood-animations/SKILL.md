---
name: blood-animations
description: Master animation and visual effects in Blood (anomalyco/blood) for BOTH native desktop apps (pkg/ui on macOS/Linux/Windows) and web apps (Blood to WebAssembly, ui.web, browser canvas/WebGPU/WGSL): springs, easing, canvas Drift, particles, fluids, shaders, kinetic text, games, terminal effects and film-from-code. Use when building or reviewing any Blood desktop or web app with motion, transitions, canvas drawing, particle or fluid simulation, custom shader materials, animated text, or when asked how the best Blood demos shared on X and GitHub (bloodshot, bloom, blood-bath, dapple, leech, blood-code, blood-icons) achieve their effects, including full-app theme transformations, animated icon fills, bleeding variable-font axes (robinbraemer/blood-mono), and skip/reduced-motion contracts for long sequences, or whether an effect belongs on desktop, web, or shared code.
version: 1.5.0
author: McoreD
license: MIT

metadata:
  hermes:
    tags: [blood, animation, motion, springs, easing, canvas, particles, fluids, shaders, wgpu, webassembly, games, ui]
    related_skills: [grow-together]
---

# blood-animations

Blood is Anomaly/OpenCode's pre-alpha language (repo created 12 Dec 2026, first
release 0.0.19 on 22 Dec 2026, native + WebAssembly). It has no back-compat
before 1.0 and crypto/TLS are unaudited. Pin an exact toolchain version, verify
APIs against that version (`blood map --sig`, `blood guide ui`), and read the
upstream skill first: `skills/blood/SKILL.md` in
[anomalyco/blood](https://github.com/anomalyco/blood).

Inner loop: edit, `blood test`. Finish gate once: `blood check` + `blood lint`
(+ `blood build` for binaries).

This skill covers both targets. Blood compiles to native code and to
WebAssembly, and the animation core is shared; the host around it is not.
Decide the target first, then read that section. Verified against upstream
`docs/targets.md`, `docs/guide/ui.md`, `pkg/ui/README.md` and
`pkg/ui/web/README.md` at the Dec 2026 snapshot (toolchain 0.0.21 installed,
upstream checkout 0.0.23); anything not verified there is marked unverified.

## Desktop or web: decision table

| Question | Native desktop (`pkg/ui`) | Web (Wasm + browser) |
|---|---|---|
| Entry | `ui.run` (1 window), `ui.app.run`, `ui.app.Runner` (multi-window), low-level `ui.Scene` + `ui.Window` | `ui.App<Msg>` via `ui.web.Surface<Msg>` + `pkg/ui/web/js` host, or hand-rolled JS host around a Wasm kernel |
| Renderer | GPU native: Metal (macOS), wgpu/Vulkan (Linux), Direct3D 12 (Windows) | `ui.web` host: WebGPU with shared WGSL, Canvas 2D fallback; or your own WebGPU/WebGL/Canvas 2D in JS |
| Build | `blood build app.main -o app` (add `--target macos-arm64` / `linux-x64` / `windows-x64` to cross-compile) | `blood build app --cdylib --target wasm32-unknown-unknown -o app.wasm` (needs `wasm-ld`) |
| Ship | One native binary per OS/arch; installers, signing, auto-update are your problem | Static files: HTML + JS + `.wasm`; any static host/CDN; instant updates, cache-bust the wasm |
| Bundle budget | Binary size barely matters; leech/bloodshot class is ~1.5-5 MB | Every KB is download: showcases run 34 KB (bloom) to ~336 KB (blood-of-duty); gzip/brotli the wasm, procedural assets, no asset files |
| Input | Mouse (left/right/middle to `v.on_input`), keyboard, IME, screen reader (not Linux) | Pointer Events (mouse/touch/pen unified), keyboard, DOM editor bridge for text/IME; touch has no hover |
| Resize/DPR | Host display link, window scale factor; `v.vp()` cheap, `v.width()` rebuilds | ResizeObserver + `devicePixelRatio` (host caps scale at 3); canvas backing store = CSS size x DPR |
| Reduced motion | `ui.MotionPref` via `Scene.prefer` | Host reads `matchMedia('(prefers-reduced-motion: reduce)')` and passes it in; also honour it in JS effects |
| Files/system | Real filesystem, dialogs/notifications/clipboard via `ui.desktop` (Linux `Unsupported`, Windows partial) | Sandboxed: no filesystem, fetch/CORS rules, clipboard/file APIs need user gesture + permission |
| Threads | Real threads/tasks | One thread in Wasm (`Tasks.width() == 1`, PoolTasks inline); Web Workers are separate Wasm instances, message-passing only |
| Best for | Tools, disk/file apps, long sessions, offline, GPU materials, tray/hotkeys | Demos, games, shareable links, X-post-playable effects, zero-install |
| Watch out | Windows experimental, Linux host deps, per-OS shader dialects for custom materials | WebGPU not in every browser (Canvas 2D fallback required), tab throttling/background rAF stops, mobile GPU/thermal limits |

Shared code (write once, both targets): simulation/integrator, springs and
easing, particle/fluid state, procedural generation, sound synthesis,
deterministic seeds, layout maths in points, tests. Keep it in a plain
package with no `ui` dep so it builds for native and `wasm32-unknown-unknown`
unchanged, and unit-test it headless.

What does not transfer: entry point and host loop, renderer/shader dialect
(Metal/WGSL-wgpu/HLSL native vs WGSL/GLSL in browser), input event source,
text editing/IME, filesystem and dialogs, threading, deployment. Put those
behind a thin per-target shell; never fork the simulation.

Rule of thumb: if the effect is the product and people must try it in one
click, web first. If it touches the user's machine (files, disks, hotkeys,
tray) or runs all day, desktop. If both, shared core + two shells, and
budget for the web shell's fallback renderer from day one.

## Pick the cheapest mechanism that moves

Blood's UI is declarative retained (Elm-like): `draw(state, mut v)` declares the
tree, `on(mut state, msg, cmds)` is the only place state changes. There is no
user rAF loop in the normal path; the host display link ticks only while
something moves. Four mechanisms, cheapest first:

1. **Canvas `Drift`** — strokes re-evaluated on paint frames with no `draw` at
   all, a pure function of absolute time. Cheapest continuous motion.
2. **Style tracks** — `animate: true`, `transition: .Curve(spring)`,
   `cmds.animate(id, prop, to, token)`, FLIP layout springs, shared-element
   `v.shared(tag)`. Closed-form springs sampled at present time, so late frames
   land correctly.
3. **`v.spring(name, target, token)`** — a named sprung number inside `draw`;
   redraws each frame until landed. Do not also put `animate` on what it moves.
4. **Timer ticks** — `cmds.after(std.time.millis(16), .Tick)` re-armed in `on`
   for per-frame simulation (physics, particles). One-shot only; there is no
   repeating timer. Most expensive: full rebuild each frame, keep state small
   and reuse buffers with `.clear()`.

Manual loops exist for games/tools: `ui.Scene` + `ui.Window` with
`poll_inputs_with(timeout, ...)`, `scene.invalidate()`, `scene.wants_frame()`.
See leech below.

## Springs and easing (pkg/motion)

```blood
pub struct Spring { pub duration: f32, pub bounce: f32 } // bounce 0 = no overshoot
pub struct Token { pub enter: Spring, pub exit: Spring }
```

Tokens: `INSTANT`, `SNAP`, `SETTLE`, `REFLOW`, `GLIDE`, `MORPH` (bounce .16),
`POP` (bounce .15), `DRIFT`, `SWIFT`, `LEAD`, `TRAIL`, `CAMERA`. Name
`motion.*` directly only with a `motion` dep in `package.blood`.

Easing (`motion.Ease`): `Linear, Smoothstep, CubicIn/Out/InOut, ExpoOut,
QuadOut, QuartOut, QuintOut, CircOut, BackOut, Bezier{x1,y1,x2,y2}` plus
presets `Ease.snap()` arrival, `Ease.whip()` rest-to-rest, `Ease.glide()`,
`Ease.crisp()`, `Ease.exit()` departure. Evaluate with
`motion.ease_at(ease, u)`; `curve_window(t_ns, start_ns, dur_ns, ease)` maps
absolute time to 0..1. `Ease` is not wired into `Style.transition` (springs
only); use it manually with frame time in canvas/draw.

Rules from upstream source: snap/glide/crisp for arrivals, whip for
camera/morph/wipe, exit for departures, Smoothstep only for
opacity/colour/light, never position/scale/camera.

Hand-rolled core (verified on blood 0.0.21, `blood test` + `blood run` pass):

```blood
namespace anim_test

pub fn ease_out_quart(u: f32) -> f32 {
    let t = 1.0 - u
    1.0 - t * t * t * t
}

// Frame-rate-independent exponential approach. k~7 scanning, k~11 settled.
pub fn approach(x: f32, target: f32, dt: f32, k: f32) -> f32 {
    x + (target - x) * (1.0 - std.f32.exp(-dt * k))
}

// Underdamped spring: overshoot sells liquid/elasticity. Snap at rest so
// `moving` can go false and the app goes truly idle.
pub fn spring_step(x: f32, v: f32, target: f32, dt: f32) -> (f32, f32) {
    let pull = (target - x) * 46.0 - v * 8.0
    let nv = v + pull * dt
    (x + nv * dt, nv)
}
```

## Style animation, transforms, opacity

`ui.Style` fields that animate: `scale`, `rotation` (degrees, clockwise, about
`anchor_x/anchor_y`, default centre), `opacity`, `hover_opacity`,
`pressed_opacity`, `enter_dy`, `fade_enter`, `fade_exit`, `radius`,
`border_w`, colours, `gradient` (2-stop linear only, no angle/radial),
`shadow_*`, `frost` (macOS only, max 8 nodes/frame), `glass`/`glass_rim`.

- `animate: true` opts into FLIP X/Y + property transitions.
  `transition: .Curve(spring)` explicit spring, `.Snap` lands now.
- No translate field, no non-uniform scale, no matrix on Style. Movement comes
  from layout + FLIP, `enter_dy`, `ui.Prop.X/Y` tracks, or canvas coordinates.
- Animatable props: `X, Y, Alpha, Shared, Scroll, Width, Height, Radius,
  Border, Red, Green, Blue, FillAlpha, OffsetW, OffsetH, Scale, Rotation`.
- `v.spring_size()` springs a node's fixed w/h before placement.
- Keys must be stable across frames (`ui.key("root").child("panel")`) or a node
  loses focus/animation state. Never cache `StyleId` across frames.
- Respect `ui.MotionPref { Full, Reduced, Instant }` via `Scene.prefer`;
  Reduced snaps geometry, keeps fade/scroll.

Minimal animated app shape (`ui.run` form; requires `ui` + `motion` deps):

```blood
namespace counter

@derive(Copy, Eq) enum Msg { Flip }
@derive(Copy) struct State { on: bool = false }

fn draw(s: State, mut v: ui.View<Msg>) {
    let open = v.spring("panel", if s.on { 1.0 } else { 0.0 }, motion.SETTLE)
    let root = v.style(ui.Style { bg: .Some(ui.Theme.dark().bg), pad: ui.Insets.all(24.0) })
    v.col("root", ui.Box { h: .Fill, gap: 12.0, style: root }) { mut v =>
        v.rect("bar", ui.Box { w: .Fixed(40.0 + 200.0 * open), h: .Fixed(8.0),
            style: v.style(ui.Style { bg: .Some(ui.Color.from_rgb(0xdc2626u32, 1.0)),
                radius: 4.0, opacity: 0.3 + 0.7 * open }) })
        v.button("flip", "Flip", .Flip)
    }
}

fn on(mut s: State, move msg: Msg, move cmds: ui.Cmds<Msg>) -> ui.Cmds<Msg> {
    match msg { .Flip => s.on = !s.on }
    move cmds
}

pub fn main() -> u8 {
    provide { ui.WindowHost } { ui.run("Counter", 320.0, 200.0, State {}, draw, on) }
}
```

Note: two entry points exist with different `on` signatures, `ui.run`
(`move cmds -> Cmds`) and `ui.app.run` (`mut cmds -> ()`). Do not mix them.
Verify against your pinned version; the snippet above follows the 0.0.23
README/checklist form and was not compile-tested on 0.0.21.

## Canvas

`v.canvas(key, size) { mut c, t => ... }`, coordinates in points from (0,0),
painter allocates nothing. Limits: 256 strokes + 128 triangles per canvas,
extras dropped (`Ctx.dropped()`, `ui.lint_layout` flags overflow). Split
canvases or use `v.tris` for meshes.

Primitives: `line`, `quad_bezier`, `cubic_bezier`, `pulse`, `arc`, `ring`,
`tri`/`tri_solid` (vertex-colour gradient fills). No filled rect/circle/path:
fills are triangles, circles are stroked arcs/rings, rounded rects are
`v.rect`/`v.paint_rect`.

`StrokeStyle { width, ink, s0, s1, tail_feather_px, dash_period, dash_duty,
caps, drift }`: `s0/s1` is the visible arc-length window, so line-drawing
animations are a window sweep. `Drift { Still, Slide{period_ns},
Spin{rad_per_s}, Fill{period_ns}, Breathe{period_ns, low} }` animates with no
redraw. Canonical demo: `pkg/ui/examples/smoke.blood` (Slide pulse on a
bezier, Fill ring, Spin arc). Frame time: `ui.Time` with `seconds()`,
`cycle_ms(period)` phase in [0,1) for manual easing. A plain canvas painter
only reruns on rebuild; continuous manual motion needs Drift, ticks, or
`v.spring`.

Colour: `ui.Color` linear sRGB straight alpha. Blend with
`Color.mix_srgb(a, b, t)`, never interpolate linear channels. Dither dark
gradients (interleaved gradient noise) to kill banding.

## Input as impulse

Raw input: `v.on_input { e => ... }` with `InputKind { Down{button,clicks},
Move, Up, Wheel, Key, Text, Focus, Blur, Leave, Cancel }`, `e.x/e.y` relative
to node rect, `e.time_ns`. Down returning `.Send`/`.Take` captures the pointer.
Non-left buttons reach the nearest `on_input`; controls act only on left, so
visible actions beat hidden context menus. `v.on_drag` gives
`DragEvent { kind, x, y, dx, dy, rect }` with `ratio_x/ratio_y`.

Convert gestures to physical impulses scaled by pointer velocity, not fixed
tweens: hover stirs, press splashes, navigation sloshes in its direction,
deletion drains before relayout. Motion should narrate causality.

## Particles, fluids, simulation

There is no particle system in Blood; every showcase hand-rolls one. Pattern:

- Fixed-step integrator `advance(dt) -> bool` returning "still moving", with
  settle thresholds and snap-to-rest so idle costs zero redraw.
- Clamp `dt` (leech: 50 ms) so a stall never explodes physics. Two half-steps
  keep fast modes stable at low frame rates.
- Budget background work per frame (leech merges scan data ~5 ms/frame) so
  streaming data animates instead of hitching.
- Animation state lives on the datum, keyed by identity across relayouts:
  match new cells to predecessors by id and inherit position/velocity/phase.
  Layout changes become glides for free, no tween bookkeeping.
- Store positions relative to the parent frame (fractions); children travel
  with a moving parent.
- Deterministic seeds per entity (`id % 32`, hash) for stable procedural
  variation. No textures, no particle buffers unless the effect is the point.
- Detail LOD by entity size: small entities skip noise/bubbles/reflections;
  fade labels by entity velocity, a label on a moving cell cannot be read.
- Pure integrator = fixed-step unit tests (`advance(1/60)` until false) and
  headless replay rendering (`ui.Window.headless`, scripted `Tick` inputs,
  pipe frames to ffmpeg) for video/docs.

Scale references: blood-bath runs a 3D FLIP fluid solver in Blood, 10k-100k
particles, 60 steps/sec in a worker, 80 KB WebAssembly. only-blood runs 7,200
SPH particles plus SDF organs. bloodswarm does liquid particle swarms in a
terminal at 60 ticks/sec. See [references/repo-catalogue.md](references/repo-catalogue.md).

## Shaders and custom materials

- No user fragment-shader API in `pkg/ui` draw. `PaintRect.material` selects a
  registered custom pipeline slot (1..8); upstream has no public registration
  function, unregistered slots fall back to plain rect.
- `pkg/shader` is separate: WGSL fragment shaders as data
  (`fn shade(uv, px) -> vec4f`, host `frame.{resolution,time,dpr,pointer,seed}`),
  deterministic CPU reference renderer, uniform packing for wgpu/WebGPU/Metal
  hosts. Bridge into UI by rendering per tick + `Window.replace_image`, or
  external textures. No direct bind.
- The browser showcases do Blood simulation to WebAssembly + WGSL/GLSL/WebGL
  rendering in JS. That split, Blood owns state/physics/sound synthesis, GPU
  owns appearance, is the dominant architecture. Keep it.
- Native custom materials are possible via FFI registration per OS (Metal /
  WGSL-wgpu / HLSL-D3D12), as leech does, but that is fork/patch territory:
  three shader dialects, no cross-compiler, fragile. Register slots
  independently, bool-gate each feature, keep a quad-only fallback renderer
  consuming the same simulation. A shader failure must leave flat UI intact.
- State packing trick (leech): repurpose quad channels as a data packet,
  `fill` = level + wave modes, `border_color` = mode 3 + stir + bit-packed
  flags/seed, `radius` = pointer fraction, `border_w` = wrapping clock.
  Document the decoder, mind premultiplication (`level = fill.x / alpha`),
  use integer clock turns so wrapping is seamless. Teach as workaround, not
  idiom.

Shader effect vocabulary worth stealing: SDF rounded-rect with scale-aware AA,
gradient (Perlin-style, not value) noise with domain warp for veins/caustics,
`exp(-d/k)` falloffs for glow/meniscus, `tanh` soft-clamp surfaces against
lid/floor, two offset surfaces for a meniscus seen from above, hash-seeded
procedural bubbles, additive halo via alpha 0 + premultiplied blending,
size-gated detail (`smoothstep(9,34,small)`).

## Text effects

- `v.text/label/text_box`, `v.measure_text`, `ui.Font.sized/aligned`,
  `letter_spacing`, `tabular_digits`. Colour/opacity/transform from Style.
- Rolling digits: `ui.kit.rolling_number` with `Odometer`.
- Kinetic type: per-word/per-letter nodes with staggered `curve_window`
  phases, karaoke caption lighting (bloodyframes), liquid text (SPH over
  glyph shapes), glass letters with CPU ray tracing through exact font Bezier
  outlines, refraction/dispersion/Fresnel/caustics, rigid-body shatter
  (dapple, no GPU at all).
- Counter roll-up: exponential approach on the displayed value, snap when
  close. Labels fade while their cell moves.

## Full-app theme transformation (blood-code pattern)

[decocereus/blood-code](https://github.com/decocereus/blood-code) is the
reference for animating a whole product, not a demo: a T3 Code frontend
where Blood owns protocol, state and rendering to Wasm, a small JS shell
binds browser APIs, and Blood diffs regions per frame into compact DOM
changes. Its Blood Mode switch is the pattern to steal:

- **Theme as a mode, not a palette swap.** One toggle (click the drop)
  changes everything at once: every icon fills with blood, more liquid
  flows on the All agents page, usage figures turn red. Design the mode as
  a set of coordinated state changes (icon fill level, ambient flow,
  accent figures), then animate the transition between modes. A theme that
  only recolours cannot carry a transformation sequence.
- **First time is a ceremony, later times are a switch.** First enable per
  device plays a one-minute ride with a jump scare and sound; after that
  the toggle is instant. Persist "seen it" per device, and put off/replay
  in Settings (Appearance) so the ceremony is opt-in after first run.
- **Layer the sequence.** Blood Code stacks a 1.6 s SVG/CSS reveal over a
  canvas ride: drop pools and runs from the toggle's origin point
  (`--bc-origin-x/y` custom properties, so the effect starts where the
  user clicked), a beast lunges through parallel 3D planes
  (`preserve-3d`, staggered `translateZ`, eyes wake, jaw opens), then the
  scene tears into strands that thin to cords and drop, handing over to
  the ride canvas. Choreograph in named phases with absolute millisecond
  offsets in CSS comments; each phase is plain CSS keyframes over
  Blood-generated SVG, so the Wasm side only emits the drawing once.
- **Hide the app while it transforms.** `html.bc-riding body > :not(...)`
  sets the real UI opacity 0 and the overlay is `position: fixed`,
  max z-index, `contain: strict`, `pointer-events: none` for the reveal.
  The page under a full-screen sequence need not be drawn; spend the frame
  budget on the effect. Swap the theme underneath during the covered
  moment so the reveal lands on the finished state, never a half-themed UI.
- **Sound is part of the sequence**, gated by the same skip contract below
  and by the browser gesture rule (the toggle click is the gesture).

## Icon fill / fluid level animation (blood-icons pattern)

[ShareX/blood-icons](https://github.com/ShareX/blood-icons), our fork of
[decocereus/blood-icons](https://github.com/decocereus/blood-icons): 2,234
animated SVG icons, Blood renders the SVG, plain CSS animates, zero JS.
The reusable mechanics:

- **Liquid inside the outline.** Each icon carries a `.bi-blood` shape
  clipped to the glyph; open drawings are "dipped": two copies of the
  artwork, `.bi-dry` clipped above a level line `--l`, `.bi-wet` clipped
  below it, using `clip-path: polygon(...) view-box`. Animate the level by
  transitioning the clip polygons, not the path data.
- **Slosh, then settle higher.** On hover/focus the fill translates and
  rotates through a damped keyframe (`bi-slosh`, 0.9 s) and the level line
  tilts via asymmetric clip percentages, ending a little higher for as
  long as the pointer/focus stays. Level is state (`.full()` = filled,
  active), motion is decoration; keep them separate.
- **Per-icon motion vocabulary.** One keyframe catalogue (swing, launch,
  beat, hop, pour, shake, flip, twinkle...) with per-part stagger
  (`animation-delay: calc(var(--i) * 70ms)`), assigned per icon in data
  (`moves.blood`), triggered by `:hover`/`:focus-visible` on the icon or
  its link/button/menuitem/tab ancestor, or a `data-blood-hover` container.
  Transform origins are semantic (bell swings from its top, rocket lifts
  from bottom-right).
- **Independent switches.** Motion off (`.still()`), fill off (`.dry()`),
  each also as a parent class that stills/dries a whole region, so a theme
  mode can flood or drain every icon at once. Ink colour and stroke weight
  are CSS variables. This is how Blood Mode fills all icons: one class on
  the root, every icon transitions its level.
- **Pay only for icons used.** Referencing icon constants tree-shakes to
  ~800 bytes each; runtime name lookup ships the full ~1.8 MB set or a
  1.1 MB brotli pack loaded on demand. Same budget logic as wasm: static
  references by default, pack only for pickers.
- Companion typeface [blood-mono](https://github.com/decocereus/blood-mono):
  variable weight 300-700 with constant advance width, so animating
  `font-variation-settings: "wght"` never reflows columns. If you animate
  type weight, demand that property from the font.

## Using blood-icons in an app (verified v0.1.1)

Default icon set for Blood web apps. 2,231 Lucide icons plus 3 originals
(`agents`, `mac-mini`, `mac-studio`), Blood renders SVG, CSS animates,
zero JS, no runtime deps. Pin the version.

**Always use the fork, [ShareX/blood-icons](https://github.com/ShareX/blood-icons)**,
for installs, reading source and changes. The original,
decocereus/blood-icons, takes bug reports but not PRs, so changes live in
the fork; pull new upstream releases into it. Keep `LICENSE` and `NOTICE`
(MIT, plus Lucide ISC and Feather MIT) when redistributing.

**Desktop apps:** the web package below (SVG plus CSS) does not animate in a
native window. Use `blood_icons_desktop` instead, see the next section.

Install and first icon:

```sh
blood pkg add github:ShareX/blood-icons@v0.1.1 --name=blood_icons
```

```blood
// once per page: inline stylesheet, or serve style/icons.css (10.5 KB)
"<style>${blood_icons.STYLE}</style>"

// decorative icon, class passes through (Tailwind size-4 etc)
blood_icons.svg(blood_icons.art.ROCKET, "size-4")

// builder form
blood_icons.icon(blood_icons.art.BELL).class("size-4").weight(.Bold).title("Alerts").svg()
blood_icons.icon(blood_icons.art.BELL).still().svg()   // no motion
blood_icons.icon(blood_icons.art.BELL).dry().svg()     // outline only
blood_icons.icon(blood_icons.art.STAR).full().svg()    // filled, active state
blood_icons.icon(blood_icons.art.BELL).motion(false).blood(false).svg()
```

Rules that matter:

- **Constants tree-shake.** Name rule: Lucide kebab to UPPER_SNAKE
  (`arrow-left` -> `blood_icons.art.ARROW_LEFT`, `trash-2` -> `TRASH_2`).
  Each referenced icon ships ~800 bytes. Never use runtime lookup in
  production UI just for convenience.
- **Runtime lookup tiers**, only for pickers/saved names, each returns a
  row or `""` for unknown: `blood_icons.find(MINE, "rocket")` ships only
  your sorted constant list; `blood_icons.Pack.read(text).named("rocket")`
  loads `pack/blood-icons.txt` on demand (~1.1 MB brotli);
  `blood_icons.named("rocket")` ships the full set (~1.8 MB).
  `NAMES`/`OWN`/`ALSO` (324 aliases, accepts `trash2`), `SETS`/`MORE`
  picker categories, `lucide(name)` for original Lucide artwork.
- **Colour and weight are CSS variables.** Icons inherit `currentColor`;
  liquid is `--blood-icon-ink` (default `#cf1a30`); weight
  `--blood-icon-weight` 0/.4/.9 = `.weight(.Light/.Regular/.Bold)`.
  Set ink on `:root` or a theme class to rebrand every icon at once.
- **Triggers.** Motion plays on hover/focus-visible of the icon or its
  link/button/label/summary/role=button/menuitem/option/tab ancestor.
  Other containers: add `data-blood-hover`. Programmatic: add class
  `blood-icon-go`. Region switches: parent `.blood-icons-still` /
  `.blood-icons-dry` still/drain every icon inside, the Blood Mode flood
  mechanism. Per-icon classes: `blood-icon-still`, `blood-icon-dry`,
  `blood-icon-full` (also honours Tailwind `fill-current`).
- **Accessibility.** Decorative by default (`aria-hidden`); `.title("...")`
  adds `role="img"`, `aria-label` and `<title>`. All motion is inside
  `@media (prefers-reduced-motion: no-preference)`, so reduced-motion
  users get the still filled icon with no code. Still/dry are independent:
  dry+full renders filled in text colour, useful for selected states
  without red.
- **Plain HTML/CSS, no Blood at build time:** generate the SVG strings
  from a Blood program (or the gallery: `blood build gallery.main -o
  icons-page && ./icons-page > gallery.html`), paste markup, link
  `icons.css`. Animation is pure CSS from there. React/other frameworks:
  no package exists (unverified, none in repo); render the SVG string via
  `dangerouslySetInnerHTML` or pre-render to components, keep classes and
  CSS variables, do not rewrite keyframes in JS.
- **Custom icons:** no public registration API. Options: fork and edit
  `tools/pen.ts`/`tools/moves.ts` then regenerate (`bun tools/draw.ts`,
  `blood test`), or hand-write SVG reusing the class contract
  (`.blood-icon`, `.bi-body`, `.bi-blood`, `.bi-ink`, `.bi-dry`/`.bi-wet`
  with `--l` level, a `bi-*` motion class) so it floods/stills/dries with
  the set. Second route is pattern-matching the CSS, verify visually.
- **Desktop (pkg/ui):** no SVG icon widget verified upstream. Render the
  icon string to PNG at build time (any SVG rasteriser, 2x/3x, still and
  full variants) and draw as image, or draw the glyph path on canvas.
  Hover slosh does not transfer; animate level/transform with pkg/motion
  springs instead, same still/dry/full states. Mark desktop icon motion
  as hand-rolled, not blood-icons.
- **Licence:** MIT (decocereus) plus Lucide ISC and Feather MIT for the
  artwork. Redistributing icons or the pack: include both `LICENSE` and
  `NOTICE` from the repo.

## Using blood-icons in a desktop app (fork branch `feat/desktop`)

`blood_icons_desktop` draws the same 2,234 icons into RGBA images for `pkg/ui`
windows: no browser, SVG or CSS at run time. All 43 CSS moves are ported with
their exact curves. Seen working on Linux; Windows and macOS are not tried yet.

It is not in a tag yet, so pin both packages to one commit in `package.blood`:

```blood
Dep { name: "blood_icons", source: .Git { url: "https://github.com/ShareX/blood-icons", rev: "c7cb2ade92c5731672fca682523116a7367454f9" } }
Dep { name: "blood_icons_desktop", source: .Git { url: "https://github.com/ShareX/blood-icons", rev: "c7cb2ade92c5731672fca682523116a7367454f9", path: "desktop" } }
```

It also pins `pkg/svg` and `pkg/motion` from
[ShareX/blood](https://github.com/ShareX/blood). Keep the app's own `ui` and
`svg` pins on the same toolkit commit as `desktop/package.blood`. Two
different commits fail with `svg 0.1.0 is pinned twice with different rev`.

```blood
let renderer = blood_icons_desktop.renderer_new()
let .Some(icon) = blood_icons_desktop.parse_row(blood_icons.art.CAMERA) else { return }
let frame = renderer.render(icon, blood_icons_desktop.Options {
    size_pt: 24.0,
    pad_pt: 4.0,            // room for moves that leave the icon box
    scale: 2.0,             // the window's scale factor
    ink: svg.rgba(244u8, 244u8, 245u8, 255u8),
    blood: blood_icons_desktop.default_blood_color(),
    weight: .Regular,
    fill: .None,            // .None rest level, .Some(0.0) outline, .Some(1.0) full
    time_s: -1.0,           // seconds since the move started, below 0 at rest
    hovering: false,
    reduced_motion: false,
})
tex = window.replace_image(tex, frame.pixels.view_of(), frame.width, frame.height)
```

- **Hover is yours.** There is no CSS trigger. Store the start time on hover or
  keyboard focus, pass the elapsed `time_s` each frame, and set `hovering`.
- **Stop at `frame.done`.** Keep the last image and draw no more frames, so an
  idle window costs nothing.
- **Redraw on change only:** theme, scale factor, fill level or size.
- **Reduced motion is not automatic.** Pass the app's setting.
- **Any move on any icon:** `renderer.render_move(icon, "bi-shake", opts)`, for
  example on something missing.
- **Accessibility is yours.** The icon is a plain image: put the name on the
  button or row that holds it.
- Working example: `desktop/demo/main.blood` (`--headless-render out.png` for
  a still picture in tests).

## Using decocereus/blood-mono in an app (verified, fonts in repo)

Name collision: two unrelated fonts are both called Blood Mono. This
section is [decocereus/blood-mono](https://github.com/decocereus/blood-mono),
the plain variable typeface. The bleeding, syntax-highlighting one is
[robinbraemer/blood-mono](https://github.com/robinbraemer/blood-mono),
next section. Both register as font-family "Blood Mono", so never load
both on one page under that name; rename one in `@font-face` if an app
truly needs both.

[decocereus/blood-mono](https://github.com/decocereus/blood-mono):
variable monospace for code, drop motif in `0`/`i`/`j`/punctuation,
distinct `1`/`l`/`I`/`|`, constant advance width across weights.
Use for code, terminals, tabular figures, and any animated-weight text.
Do not use as a UI/body font, for Greek/Cyrillic, heavy box drawing, or
where italics are required: v0.1 is upright only, 199 visible chars
(ASCII, most of Latin-1, €, ₹, arrows, comparisons, check marks, light
box drawing), fallback font required beyond that.

Web, self-hosted (no CDN in repo; copy the file, ~25 KB WOFF2):

```css
@font-face {
  font-family: "Blood Mono";
  src: url("BloodMono.woff2") format("woff2");
  font-weight: 300 700;
  font-display: swap;
}
code, pre { font-family: "Blood Mono", ui-monospace, monospace; }
```

- Weights Light 300 to Bold 700, one variable file. Animate with
  `font-variation-settings: "wght" 300` to `700` or `font-weight`
  transition; columns never reflow. Respect reduced motion for weight
  animation the same as any motion.
- Nine ligatures, two cells each: `->  =>  <-  !=  ==  <=  >=  |>  ::`.
  Disable with `font-variant-ligatures: none` where literal characters
  matter (diffs, docs about operators, copy-paste-critical text).
- Pin by copying `fonts/BloodMono.woff2` (web) or
  `fonts/BloodMono[wght].ttf` (~95 KB, desktop/editor) at a known commit;
  no versioned package or release was verified in the repo. Cache-bust
  the filename on update.
- Desktop/editor/terminal: install the variable TTF via the OS font
  manager, select **Blood Mono**, enable contextual alternates if the
  editor needs them for ligatures. In a pkg/ui app, bundle the TTF as an
  asset and register it with the platform font stack; exact Blood API for
  custom font registration is unverified, check `pkg/ui` README for the
  current `ui.Font` surface before promising it. Fallback chain must
  cover missing glyphs.
- Build from source if modifying: glyphs are strokes on a 600x1000 grid
  in `sources/letters.py`, `sources/pen.py` draws, `sources/build.py`
  emits variable TTF+WOFF2 (Python venv, `requirements.txt`).
- Licence: MIT, include copyright and licence notice when redistributing
  the font files. Bug reports welcome, PRs not accepted.
- Pairing: blood-icons + blood-mono + `--blood-icon-ink` red is the
  blood-code design system; adopt all three or none for a coherent look,
  mixing the red icons with an unrelated mono reads as a theme accident.

## Font animation: robinbraemer/blood-mono (verified, fonts in repo)

[robinbraemer/blood-mono](https://github.com/robinbraemer/blood-mono):
a font that syntax-highlights Blood code and bleeds. No JavaScript, no
markup: the lexer is inside the font (contextual alternates propagate
state letter to letter, colour-font layers per token kind), so it works
in a plain `<textarea>` while typing, where no highlighter can reach.
Letters are Geist Mono. Fan project, not by the Blood team. Use it for
Blood code display/editing surfaces, bleeding headlines, and demos;
use decocereus/blood-mono (above) for general code/terminal/tabular
text in an app design system. It highlights Blood only; other languages
get plain Geist Mono shapes with wrong colours, so turn highlighting
off there (`"calt" 0`, below).

Files: `fonts/BloodMono.woff2` 236 KB web, `fonts/BloodMono.ttf`
~1.1 MB desktop. Self-host and pin at a known commit, cache-bust on
update; no package/CDN verified in repo.

Dry highlighted code:

```css
@font-face {
  font-family: "Blood Mono";
  src: url("BloodMono.woff2") format("woff2");
}
pre, code, textarea {
  font-family: "Blood Mono", monospace;
  font-palette: dark; /* or light */
  font-kerning: none;
}
```

Bleeding: two variable axes, both 0 to 100. `DRIP` how far blood runs
down, `FALL` time from one drop to the next; at `FALL` 100 everything
is back where it was at 0, so it loops seamlessly. Animate via a
registered custom property (plain `font-variation-settings` values do
not interpolate in keyframes without `@property`):

```css
@property --fall { syntax: "<number>"; inherits: true; initial-value: 0 }
@keyframes fall { to { --fall: 100 } }

pre.bleeding {
  line-height: 1.75; /* drops land on the next line */
  font-variation-settings: "DRIP" 100, "FALL" var(--fall);
  animation: fall 4.6s linear infinite;
}
@media (prefers-reduced-motion: reduce) {
  pre.bleeding { animation: none; font-variation-settings: "DRIP" 100, "FALL" 30 }
}
```

Static states from the repo demo: dry `"DRIP" 0, "FALL" 0`; still but
wet `"DRIP" 100, "FALL" 30`; headline bleed without falling on text
below `"DRIP" 95`. Reduced motion: freeze at still-wet (above), do not
just slow the loop. Give bleeding blocks bottom padding
(`padding-bottom: 1.605em` in the demo) or drops clip at the box edge.

Features and colours:

- `font-feature-settings: "ss01"` lets every lowercase letter bleed,
  for headlines (default: keywords bleed).
- `font-feature-settings: "calt" 0` turns highlighting off, leaving
  plain mono; use for non-Blood code, CSS snippets, inline code.
- `font-palette: dark` / `light` selects the built-in colour palettes.
  Recolour with `@font-palette-values` overriding palette entries;
  exact entry indices are in the font, inspect before promising a
  brand colour mapping (unverified here).

Accuracy and limits, from the repo: agrees with Blood tree-sitter
grammar on 99.995% of 138.5M characters of Blood source. It knows
Blood 0.0.19 keywords; later versions need a rebuild (`uv run
build.py`, deterministic bytes; `uv run compare.py path/to/blood`
re-checks against a Blood checkout). Multi-line strings colour as code
(browser shapes one line at a time), types/calls are heuristics
(capitalised word, word before `(`), and editors that colour code
themselves break it by splitting lines. Physics: drops simulated
(gravity, surface tension, viscosity at blood values), ~75 stored
moments per drop interpolated by the browser, 4.6 s loop is about
seven times slower than real blood.

Performance: tested Chrome and WebKit on macOS at 60 fps. Still, a
236 KB font animating glyph outlines every frame is a hero/demo
surface, not body text: one bleeding block per view, pause off-screen
(`animation-play-state` via IntersectionObserver) and in background
tabs, and never animate `FALL` on a large editable document without
measuring typing latency.

Desktop: the TTF installs like any font, but `DRIP`/`FALL` animation
needs a host that animates variable axes and colour palettes; most
editors/terminals will show static (possibly highlighted) text, and
pkg/ui custom-font plus variable-axis support is unverified. Treat
desktop as static still-wet at best, web as the animated target.

Licence: font SIL OFL 1.1 (based on Geist Mono, keep the OFL notice
when redistributing; do not sell the font alone), repo code MIT.


## Skip / reduced-motion contract for long sequences

Any sequence longer than a transition (transformation rides, intros,
jump scares, sound) ships with all of these, blood-code style:

- **Escape skips**, always, from the first frame. Also a visible skip
  button (theirs fades in at 2.4 s, bottom-right, shows the `Esc` hint,
  hidden kbd on touch). Skipping lands on the finished state, not a
  half-state.
- **Reduce Motion skips entirely**, not "plays faster": check
  `prefers-reduced-motion` before starting, and in CSS gate the whole
  effect inside `@media (prefers-reduced-motion: no-preference)` as
  blood-icons does, so the still state is the default rendering.
- **First time only per device**, persisted; Settings offers off and
  replay. Never make a user sit through a minute twice.
- **Sound follows the same contract**: no audio when skipped, reduced, or
  replayed-off; start only from the user gesture that triggered it.
- Desktop equivalent: `ui.MotionPref` Reduced/Instant snaps geometry and
  skips ceremonies the same way; keep the contract identical across shells.

## Film, video and games from code

- Deterministic per-frame rendering: animation as a function of frame number
  or absolute time, never wall-clock accumulation. bloodshot (path-traced 3D
  film + soundtrack in one ~5 MB binary), bloodyframes (function of frame
  number to MP4, springs, scene transitions, fragment shaders),
  blood-studios (keyframe curves + procedural motion in a Blood Wasm kernel).
- Games: fixed tick (bloom DOOM at 35 Hz, 34 KB zero-import Wasm), procedural
  everything (no model/texture/audio files; synthesize sound), WebGPU/WGSL
  post chain (bloom, TAA, motion blur, tone mapping) in blood-of-duty.
- Terminal: half-block pixels, 24-bit colour, density-field liquid with bloom
  (bloodswarm). Reduced-motion switches everywhere (sandtype, bloodsweeper,
  blood-native).

## Native desktop in detail (macOS / Linux / Windows)

`pkg/ui` draws native desktop windows on the GPU: layout, text, controls,
keyboard, screen reader, animation. Manifest needs FFI allowed:

```blood
Package {
    name: "counter"
    entry: "counter.main"
    deps: [
        Dep { name: "ui", source: .Blood, allow_ffi: true, allow_callbacks: ["blood_ui_live_relayout_cb"] }
    ]
}
```

The callback lets the window redraw while you drag its edge. `ui.run` returns
0 on clean close, 2 if the window could not open. Multi-window/panels/
overlays: `ui.app.Runner` (`ui.app` package, `on` takes `mut cmds`, returns
nothing, do not mix with `ui.run`'s `move cmds -> Cmds` form).

Per-OS reality (upstream `pkg/ui/README.md`, Dec 2026 snapshot):

- **macOS** (15+, Apple Silicon release binary; x64 cross-compile only):
  Xcode Command Line Tools 16.3+. Metal renderer. `frost` and `glass` styles
  are macOS-only; frost needs `overlay: true`, non-opaque fill, max 8 nodes.
- **Linux** (x64 tested in CI, arm64 release CI): Clang 19+, Vulkan driver,
  `wgpu-native` v29, dev packages for Wayland, XCB, xkbcommon, FreeType,
  HarfBuzz, Fontconfig. Without them the build still supports headless tests
  but `ui.run` returns 2. No screen reader, no IME under Wayland, no
  horizontal scrolling, triangle edges not antialiased. wgpu-native reserves
  large GPU blocks (128 MiB device / 64 MiB CPU-visible) unless rebuilt with
  `MemoryHints::MemoryUsage`.
- **Windows** (10/11 x64): experimental, tested in CI; arm64 cross-compile
  ABI checks only. Win32 + Direct3D 12 + DirectWrite. No notifications or
  stored credentials via `ui.desktop`.
- Modifiers: `v.key` matches exactly; on Linux/Windows Ctrl maps to `cmd`,
  Super/Windows key maps to `ctrl`. Left/right/middle buttons reach
  `v.on_input`; controls act on left only.
- Targets: `macos-arm64`, `macos-x64`, `linux-x64`, `linux-arm64`,
  `windows-x64`, `windows-arm64` via `--target`; musl triples for static
  Linux. Cross-compiling the compiler target is not the same as the `ui`
  host libraries being present; verify a window actually opens per OS.

Desktop animation specifics: host display link ticks only while something
moves, so the settle-and-idle discipline above is also your battery story.
Manual loop (`ui.Scene` + `poll_inputs_with(timeout, ...)`,
`scene.wants_frame()`) for games/tools, leech-style: 1 ms poll animating,
60 ms idle. Headless: `ui.Window.headless`, `ui.FakeShell`,
`--headless-render out.png --frames 2` for docs/CI frames.

## Web in detail (Wasm + browser)

Two architectures, pick one:

1. **`ui.web` host adapter** — same `ui.App<Msg>` draw/on model as desktop,
   rendered in the browser. `pkg/ui/web` (`namespace ui.web`, depends on
   `ui` + `abi`) gives a zero-import, growable 12-plane frame snapshot,
   accessibility projection, portal placement, input/edit bridge, plus JS
   modules: `js/host.js` (`start`), `js/window.js` (`openWindow`),
   `js/render.js` (WebGPU renderer, Canvas 2D fallback), `js/editor.js`
   (UTF-16/UTF-8 DOM editor bridge), `js/abi.js` (wire contract). The host
   expects `#surface`, `#access`, `#back`, `#labels` elements, loads
   `surface.wasm`, creates overlay canvases, wires ResizeObserver +
   window resize, caps DPR scale at 3, reads
   `prefers-reduced-motion`, and falls back to Canvas 2D when WebGPU adapter/
   device/context is unavailable (some effects are WebGPU-only there:
   per-pixel tail feather, IGN dither; glass/glow shadows approximated).
   Keep the vendored JS ABI-compatible with the Blood version that built the
   wasm; upstream's own site vendors it and warns about exactly this.
2. **Wasm kernel + hand-rolled JS renderer** — the showcase architecture
   (blood-bath, blood-of-duty, bloom, dapple, rubedo). Blood owns state,
   physics, procedural generation, sound synthesis; JS owns WebGPU/WGSL or
   WebGL/GLSL or Canvas 2D appearance. More work, total control, smallest
   bundles, effects the `ui` canvas caps (256 strokes / 128 tris) cannot do.

Build (verified on blood 0.0.21: a one-export animation kernel built to
3,674 bytes wasm, 1,703 gzipped):

```sh
blood build app --cdylib --target wasm32-unknown-unknown -o app.wasm
```

Needs `wasm-ld` (macOS: `brew install llvm lld`, or set
`BLOOD_CC`/`BLOOD_WASM_LD`). Aliases: `wasm32` = `wasm32-unknown-unknown`,
`wasi`/`wasip1` = `wasm32-wasip1` (WASI: stdio only, not a browser target).
Exports: `@export("step") pub fn step(...)` plus manifest
`ffi: Ffi { symbols: ["step"] }`; `--export-memory` when JS must read/write
buffers. JS side: `u32` arrives signed (`x >>> 0`), `u64` is `BigInt`,
refresh typed-array views after `memory.grow`, scratch via
`e.blood_alloc(n, 16)` / `e.blood_free(p, n)`, call `__wasm_call_ctors()`
once if exported. Zero-import modules are achievable and worth it: no host
functions, instantiate anywhere, embed in one HTML file.

Browser rules that bite animation work:

- **Frame loop**: `requestAnimationFrame` is the display link; it stops in
  background tabs and throttles in iframes. Drive simulation from rAF
  timestamps with clamped `dt`, never `setInterval`; on visibility return,
  clamp or pause instead of fast-forwarding physics.
- **Resize/DPR**: size the canvas backing store to CSS size x
  `devicePixelRatio` (cap ~2-3 for perf), reallocate on ResizeObserver, and
  keep simulation coordinates in CSS points so a DPR change is not a
  relayout. Pointer coordinates arrive in CSS pixels; convert once.
- **Input**: Pointer Events unify mouse/touch/pen; `setPointerCapture` for
  drags; touch has no hover, so hover-stir effects need a touch equivalent;
  prevent scroll/zoom gestures on the canvas (`touch-action: none`) only
  where the effect owns the gesture. Audio needs a user gesture before
  `AudioContext` starts; synthesize after first interaction.
- **WebGPU vs fallback**: feature-detect `navigator.gpu`, adapter, device;
  ship a Canvas 2D or WebGL 2 fallback that consumes the same simulation
  (sandtype and `ui.web` both do). A shader failure must leave flat,
  working UI, same rule as desktop materials.
- **Bundle**: gzip/brotli on the server, `application/wasm` MIME type,
  long-cache hashed filenames, procedural everything (meshes, textures,
  sound) instead of asset downloads. Benchmark claim upstream: Blood wasm
  ~25-27% smaller than the Rust equivalent after gzip; treat as a benchmark,
  measure your own module.
- **Embedding**: one self-contained HTML file (wasm base64 or inlined) is
  the shareable unit, playable from a link or an X post (bloom). For app
  embedding, isolate in an iframe or shadow DOM so host CSS/JS cannot break
  the canvas, and pause when off-screen (IntersectionObserver).
- **Deployment**: static hosting only, no server needed; COOP/COEP headers
  only if you need SharedArrayBuffer/threads (unverified for Blood wasm
  threading; default is one thread, workers are separate instances).
- **Mobile**: thermal throttling and weaker GPUs; adaptive resolution and
  particle budgets by device, reduced-motion honoured, test on a real phone
  (blood-bath's tilt gravity is the fun version of this).

Unverified at snapshot: Blood wasm thread support beyond one thread,
`ui.web` stability/API guarantees (pre-alpha, ABI version checked in JS and
mismatches throw), and any official one-command web scaffold; upstream site
build is the reference, not a template.

## Leech, the native reference

[KovaForge/leech](https://github.com/KovaForge/leech) (fork of
[cyriltovena/leech](https://github.com/cyriltovena/leech), MIT) is a native
disk explorer: squarified treemap, each tile a glass vessel filled with red
liquid proportional to reclaimable share. No canvas/timer/particle/animation
abstraction anywhere; hand-rolled `dt` integrator on CPU + custom fragment
materials on GPU. Steal these:

1. `moving: bool` from the integrator gates poll timeout (1 ms animating,
   60 ms idle) and redraw. Shader clock freezes when settled.
2. Per-cell state inline in a Copy struct: `now/rest` rects, `seen` fade,
   `level/goal/speed` spring, `wave[3]/push[3]` sloshing modes, `stir`
   roughness, `contact` pointer impulse, `light` reflection.
3. Real tank physics: mode shapes `cos(n*pi*x/w)`, rates
   `rate^2 = g*k*tanh(k*d)`, so a small vessel ripples and a large one heaves
   with one gravity constant (700 pt/s^2, low, vessels look larger).
4. Impulses projected onto modes, clamped below breaking-wave amplitude.
5. Easing catalogue: exponential approach for glide, quartic-out
   `1-(1-zoom)^4` for folder zoom with crossfade, smoothstep for reversible
   2D-to-3D unfold, linear fade-in.
6. One paint node for thousands of cells: `paint_rect`/`paint_text` absolute,
   three passes (tiles, halos, labels), cull tiny/off-map.
7. Identity-preserving relayout, ebb delay after trash (watch it drain, then
   close the gap), label stillness fade, detail LOD, deterministic seeds.
8. Graceful degradation per material slot + quad-only fallback (40-column
   surface sampling) consuming the same simulation.
9. Headless deterministic replay to ffmpeg; physics unit-tested as a state
   machine.

Caveat: channel packing and three shader dialects work around `pkg/ui`
material limits via fork patches. Fix limits in your fork, offer patches
upstream, drop them when upstream lands them (see grow-together).

## Performance checklist

- Warm frames allocate nothing by design; canvas painter allocates nothing.
  Assert with `ui.FakeShell`/`Window.headless` + `std.perf.heap_allocs()`.
- Hoist `v.style(...)` out of loops when reused; memoize static subtrees with
  `col_rev/row_rev` + `canvas_static` (memo around live canvas is skipped).
- Avoid `v.width()/height()` in animation loops (rebuilds on resize);
  `v.vp()` is cheap.
- Caps drop silently: 256 strokes, 128 tris, 8 frosted nodes. Check
  `Ctx.dropped()` in development.
- Profile: `blood profile ENTRY --lines/--alloc/--heap-live`. Overflow traps
  by default; `@overflow(wrap)` only for wrapping math. Avoid hidden clones
  (`get` clones, `get_view` borrows).

## Syntax reminders for snippets

No imports, qualified paths (`ui.View`, `motion.SETTLE`). `pub`/`priv` on
items. No `let mut`; `let x = 0` is mutable. `mut`/`move` at signature and call
site. No trailing `;`. `//` comments only. Brace closures
`v.col("root", box) { mut v => ... }`. Variants `.Some(x)`, `.Fixed(6.0)`.
UI floats need decimals (`320.0`). Conversions `x.to_f32()`, no `as`.
Interpolation `"$name"`, `"${expr}"`. Struct spread `ui.Style { radius: 10.0,
..base }`. `needs {}`/`fails {}` after return type.

## Repo catalogue

Best Blood animation/effects repos shared on X and GitHub, by technique, with
links and caveats: [references/repo-catalogue.md](references/repo-catalogue.md).
Snapshot Dec 2026; most are days old, pinned to Blood 0.0.19-0.0.23, expect
breakage between releases. Verify before citing stars or features.

## Done means

- Target chosen deliberately: desktop, web, or shared core + two shells,
  per the decision table; simulation code has no host dependency.
- Desktop: window verified opening on each shipped OS, not just compiling;
  macOS-only styles degrade elsewhere; Windows treated as experimental.
- Web: wasm size measured gzipped, WebGPU path and Canvas 2D/WebGL fallback
  both run, resize/DPR and touch checked, background-tab pause handled.
- Cheapest mechanism chosen (Drift, style track, spring, tick, manual loop).
- Integrator settles and reports done; idle app does zero redraw.
- `dt` clamped, background work budgeted, reduced-motion honoured.
- Long sequences (transformation, intro, scare, sound) have the full skip
  contract: Escape + visible skip, Reduce Motion skips entirely, first
  time per device only, off/replay in settings.
- Effects degrade gracefully without shaders; fallback consumes same state.
- `blood test` passes, finish gate `blood check` + `blood lint` clean.
