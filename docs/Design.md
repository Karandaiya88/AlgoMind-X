# AlgoMind X — Design System

**Version:** 2.0 — "Lab Notebook + REPL Trace"
**Status:** Living Document
**Last Updated:** July 2026

---

## 0. Version Note

v1.0 of this document specified a generic dark-theme-with-indigo-accent
system, common to countless AI/SaaS dashboards. It shipped, was reviewed,
and read as templated rather than intentional. v2.0 replaces it with a
palette and typographic system derived specifically from what this
product does — trace an algorithm's execution step by step, the way a
lab notebook or a REPL session would.

---

## 1. Design Philosophy

AlgoMind X's core mechanic is watching computation happen one step at a
time. The design leans into that directly: the visual language borrows
from two real, specific artifacts — a CS lab notebook (ruled paper,
complexity notation as marginalia) and a live REPL/terminal trace
(monospace status lines, a blinking cursor). Nothing here is decorative;
every structural device (the complexity badges, the prompt-line status
text) carries real information a DAA student would actually want.

---

## 2. Color System

| Token | Hex | Usage |
|---|---|---|
| `ink` | `#14130F` | Base background — warm graphite-black |
| `paper` | `#1D1B17` | Elevated surfaces (cards, visualizer canvas) |
| `paper2` | `#252219` | Nested/hover surfaces |
| `rule` | `#35322B` | Borders, hairlines, gridlines |
| `chalk` | `#F3EFE6` | Primary text — warm off-white |
| `fog` | `#A39B8B` | Secondary/muted text |
| `dust` | `#6B6459` | Disabled/tertiary text |
| `signal` | `#E8A33D` | **Primary accent** — amber, evokes CRT-terminal phosphor; used for active trace steps, complexity badges, primary buttons |
| `signal-dim` / `signal-bright` | `#B87F2C` / `#F5B95C` | Hover/pressed states |
| `moss` | `#7FA287` | Success / visited / completed states |
| `brick` | `#C1584A` | Error / reject / negative states |
| `wire` | `#5C8AA6` | Info / structural accent (edges, secondary highlights) |

**Why amber, not indigo:** indigo-on-near-black is the default accent for
most AI-generated tech products right now — it reads as "template," not
"choice." Amber ties to a specific, real piece of computing history
(phosphor terminal displays) that's thematically appropriate for a tool
about watching programs execute.

### Category Colors (charts/badges)

| Category | Hex |
|---|---|
| Sorting | `#E8A33D` (signal) |
| Graph — MST | `#7FA287` (moss) |
| Graph — Shortest Path | `#5C8AA6` (wire) |
| Graph — Traversal | `#B491C8` |
| Dynamic Programming | `#D4A857` |
| Backtracking | `#C1584A` (brick) |

---

## 3. Typography

| Role | Font | Usage |
|---|---|---|
| Display | **Spectral** (serif, italic for wordmark/eyebrows) | Headings only, used with restraint — textbook lineage |
| Body | **IBM Plex Sans** | UI text, labels, descriptions |
| Data / Trace | **IBM Plex Mono** | ALL numbers: trace status lines, complexity notation, step counters, board coordinates |

IBM Plex Sans and Plex Mono are a real designed pair (same type family,
built to work together) — not two unrelated fonts forced into
cooperation. Spectral is used sparingly: page titles and the wordmark
only, never body copy.

---

## 4. Signature Element — Complexity Notation as Structure

Instead of generic "01 / 02 / 03" numbering on the home page's algorithm
index, each entry is labeled with its **actual Big-O complexity**
(`O(n log n)`, `O(V+E)`, `O(N!)`, etc.), rendered in a bordered mono badge
(`components/ui/ComplexityBadge.tsx`). This is real, load-bearing content
for a DAA audience — complexity class is the single most important fact
about any algorithm in this catalog — not decoration standing in for a
sequence number.

---

## 5. The REPL Trace Motif

Every visualizer's status line (`components/ui/PromptLine.tsx`) is styled
like a terminal prompt: a `›` chevron, monospace text, and a blinking
cursor block (`animate-blink`, respects `prefers-reduced-motion`). This
ties every lab page back to the same underlying idea — you're watching a
trace execute — rather than each visualizer inventing its own status
treatment.

---

## 6. Layout & Components

- **Border radius:** small and rectangular (`sm: 3px`, `md: 5px`,
  `lg: 8px`) — a "lab equipment control" feel, not the soft rounded-full
  pill look common to SaaS dashboards.
- **Buttons** (`components/ui/Button.tsx`): mono, uppercase, small tracking.
  Primary = amber fill; secondary = outlined, amber on hover.
- **Home page ("Lab Index"):** a ruled table-of-contents, grouped by
  category the way a textbook TOC would be, each row showing complexity
  badge → name (serif) → category (mono eyebrow) → arrow.
- **Background texture:** a barely-visible horizontal rule pattern
  (`app/globals.css`) — reinforces "ruled paper" without being loud.

---

## 7. Motion

Restrained, per the frontend-design principle of spending boldness in one
place: the prompt-line cursor blink is the signature animation. Visualizer
step transitions remain purpose-driven (state changes only). No page-load
choreography or decorative hover effects beyond a simple underline/arrow
shift — extra motion reads as "AI-generated" faster than almost anything
else.

---

## 8. Accessibility

- Minimum contrast ratio 4.5:1 verified for `chalk`/`fog` on `ink`/`paper`.
- `:focus-visible` outline in `signal` amber on all interactive elements
  (`app/globals.css`).
- `prefers-reduced-motion` respected globally, including the cursor blink.
- Color is never the only signal — e.g. MST edge states pair color with
  line weight, not color alone.

---

## 9. Rollout Status

**Fully migrated (as of this pass):** home page, all 10 lab pages, all 8
visualizer components (`AlgorithmVisualizer`, `GraphVisualizer`,
`WeightedGraphVisualizer`, `MSTVisualizer`, `KnapsackVisualizer`,
`FloydWarshallVisualizer`, `NQueensVisualizer`, `BenchmarkChart`), shared
`TopBar`/`ComplexityBadge`/`Button`/`PromptLine` components, design
tokens, typography, global styles. Verified with `tsc --noEmit` (zero
errors) after the full migration pass.

**Known remaining polish (not blocking, cosmetic only):** the home
page's index rows use inline badge styling duplicated from
`ComplexityBadge` rather than importing the component directly — low
priority, same visual output either way.
