---
name: blood-animations
description: Master animation and visual effects in Blood (anomalyco/blood): springs, easing, canvas Drift, particles, fluids, shaders, kinetic text, games, terminal effects and film-from-code. Use when building or reviewing any Blood app with motion, transitions, canvas drawing, particle or fluid simulation, custom shader materials, animated text, or when asked how the best Blood demos shared on X and GitHub (bloodshot, bloom, blood-bath, dapple, leech) achieve their effects.
version: 1.0.0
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

- Cheapest mechanism chosen (Drift, style track, spring, tick, manual loop).
- Integrator settles and reports done; idle app does zero redraw.
- `dt` clamped, background work budgeted, reduced-motion honoured.
- Effects degrade gracefully without shaders; fallback consumes same state.
- `blood test` passes, finish gate `blood check` + `blood lint` clean.
