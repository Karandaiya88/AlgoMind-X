# AlgoMind X — Design System

**Version:** 1.0
**Status:** Living Document
**Theme:** Dark, Professional, Data-Driven
**Last Updated:** July 2026

---

## 1. Design Philosophy

AlgoMind X should feel like a **professional engineering tool**, not a toy educational app — closer to a DevTools dashboard or an analytics platform than a typical "learning app." The visual language should communicate precision, trust, and clarity, since the product's core value is *data-backed decision-making*.

Principles:
- **Dark-first, not dark-only.** Primary theme is dark; a light theme can follow post-v1 but is not the design priority.
- **Data is the hero.** Charts, benchmark numbers, and visualizations should never compete with decorative UI — the interface recedes, the data leads.
- **Calm, not flashy.** Motion (Framer Motion) is used for clarity (state transitions, step animations), never for decoration alone.

---

## 2. Color System

### 2.1 Base Palette (Dark Theme)

| Token | Hex | Usage |
|---|---|---|
| `--bg-primary` | `#0B0E14` | App background |
| `--bg-secondary` | `#12161F` | Cards, panels |
| `--bg-tertiary` | `#1A1F2B` | Nested surfaces, hover states |
| `--border` | `#232936` | Borders, dividers |
| `--text-primary` | `#F5F7FA` | Primary text |
| `--text-secondary` | `#9AA4B2` | Secondary/muted text |
| `--text-disabled` | `#5A6472` | Disabled states |

### 2.2 Brand / Accent

| Token | Hex | Usage |
|---|---|---|
| `--accent-primary` | `#6366F1` (Indigo) | Primary CTAs, active states, links |
| `--accent-primary-hover` | `#4F46E5` | Hover state for primary accent |
| `--accent-secondary` | `#14B8A6` (Teal) | Secondary highlights, AI Engine branding |

### 2.3 Semantic Colors

| Token | Hex | Usage |
|---|---|---|
| `--success` | `#22C55E` | Success states, "best performer" highlight |
| `--warning` | `#F59E0B` | Warnings, high resource usage |
| `--error` | `#EF4444` | Errors, algorithm failures |
| `--info` | `#3B82F6` | Informational states |

### 2.4 Algorithm Category Colors (for charts/badges)

| Category | Hex |
|---|---|
| Sorting | `#6366F1` (Indigo) |
| Graph — MST | `#14B8A6` (Teal) |
| Graph — Shortest Path | `#3B82F6` (Blue) |
| Graph — Traversal | `#8B5CF6` (Violet) |
| Dynamic Programming | `#F59E0B` (Amber) |
| Backtracking | `#EC4899` (Pink) |

*Rationale: distinct hues per category make Benchmark/Analytics charts scannable at a glance without relying on labels alone.*

---

## 3. Typography

| Role | Font | Weight | Usage |
|---|---|---|---|
| Headings | **Poppins** | 600 / 700 | Page titles, section headers, hero text |
| Body / UI | **Inter** | 400 / 500 | Body copy, labels, buttons, forms |
| Code / Data | **JetBrains Mono** (recommended addition) | 400 | Code snippets, algorithm pseudocode, numeric benchmark values |

### Type Scale (desktop)

| Token | Size | Line Height | Usage |
|---|---|---|---|
| `text-display` | 40px | 48px | Landing page hero |
| `text-h1` | 32px | 40px | Page titles |
| `text-h2` | 24px | 32px | Section headers |
| `text-h3` | 20px | 28px | Card titles |
| `text-body` | 16px | 24px | Default body text |
| `text-small` | 14px | 20px | Secondary text, captions |
| `text-xs` | 12px | 16px | Labels, badges, timestamps |

---

## 4. Spacing & Layout

- **Base unit:** 4px grid (Tailwind default spacing scale — use it, don't invent a parallel system).
- **Container max-width:** 1440px for dashboard/data-heavy screens; 1200px for content/marketing pages.
- **Card padding:** 24px default, 16px for compact/dense data cards (e.g., analytics widgets).
- **Border radius:** `--radius-sm: 6px` (badges, inputs), `--radius-md: 10px` (cards), `--radius-lg: 16px` (modals, major panels).

---

## 5. Iconography

- **Icon set:** Lucide (consistent stroke-based style, matches the "engineering tool" aesthetic).
- **Default stroke width:** 1.5px–2px.
- **Sizing:** 16px (inline/small), 20px (default UI), 24px (section headers/emphasis).

---

## 6. Component Guidelines

### 6.1 Cards
- Background: `--bg-secondary`, border: 1px `--border`, radius: `--radius-md`.
- Hover (interactive cards only): subtle background shift to `--bg-tertiary`, no heavy shadows (dark theme — shadows are less effective; use border/background shifts instead).

### 6.2 Buttons
| Variant | Style |
|---|---|
| Primary | `--accent-primary` background, white text, `--accent-primary-hover` on hover |
| Secondary | Transparent background, `--border` outline, `--text-primary` text |
| Destructive | `--error` background, used sparingly (e.g., delete report) |
| Ghost | No background, `--text-secondary`, used for tertiary actions |

### 6.3 Charts (Benchmark/Analytics)
- Use category colors from §2.4 consistently across every chart — an algorithm's color should never change between screens.
- Gridlines: `--border` at reduced opacity (~40%) — visible but not competing with data.
- Tooltips: `--bg-tertiary` background with `--border` outline, `--text-primary` value text.

### 6.4 Algorithm Visualizer Canvas
- Distinct background (`--bg-primary`, slightly darker than surrounding cards) to visually separate "the stage" from "the UI chrome."
- Active/compared elements: `--accent-primary` highlight.
- Sorted/completed elements: `--success` highlight.
- Elements being swapped/processed: `--warning` highlight (transient state).

---

## 7. Motion (Framer Motion)

- **Purpose-driven only:** motion communicates state change (a comparison happening, a node being visited, a value swapping) — never purely decorative.
- **Default transition:** `ease-out`, 200–300ms for UI transitions (panel opens, modal appears).
- **Visualizer step transitions:** speed is user-controlled (via playback speed slider), default ~500ms per step for a legible pace.
- **Avoid:** bouncy/springy easing on data-heavy screens — it reads as playful, which undercuts the "professional tool" positioning. Reserve spring easing for lightweight marketing/landing page moments only.

---

## 8. Accessibility

- Minimum contrast ratio: 4.5:1 for body text against background (verify all `--text-secondary` on `--bg-*` combinations).
- All interactive elements keyboard-navigable (visualizer playback controls included).
- Color is never the *only* signal — e.g., "best performer" in benchmark results gets a badge/icon in addition to the `--success` color, for colorblind users.
- Respect `prefers-reduced-motion` — visualizer animations should have a reduced-motion fallback (instant state jumps instead of animated transitions).

---

## 9. Responsive Behavior

| Breakpoint | Width | Notes |
|---|---|---|
| Mobile | < 640px | Sidebar collapses to bottom nav or drawer; Visualizer switches to simplified/scrollable view |
| Tablet | 640–1024px | Sidebar collapses to icon-only; charts stack vertically |
| Desktop | > 1024px | Full sidebar + multi-column dashboard/benchmark layouts |

The Algorithm Visualizer and Benchmark comparison charts are the most layout-sensitive components — test these first at every breakpoint before other screens.
