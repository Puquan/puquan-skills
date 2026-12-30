# Visual & Subtraction Passes

Loaded on demand from [`../SKILL.md`](../SKILL.md). Follow the parent skill's Proof Contract and Safety Valve.

---

## Pass A — 多端弱网巡检 (Polish pass)

**Best for:** Page/App (also works on a component mounted in a page).

### Steps
1. **Capture Before baseline** in a real browser (using the harness's browser automation tool or Playwright) across:
   - Desktop (`1440×900`), tablet (`768×1024` when responsive breakpoints exist), and mobile (`390×844`).
   - Touch emulation enabled on mobile width.
   - Throttled network (3G / Slow 4G) with cache disabled on initial load.
2. **Inspect rendered output** (not just CSS classes) for:
   - Horizontal overflow, clipped text, overlapping controls, awkward line wraps.
   - Broken or missing loading states under slow network.
   - Touch targets smaller than `44×44px` or cramped adjacent buttons.
   - Alignment, spacing rhythm, and contrast issues across widths.
3. **Fix root causes** one issue class at a time; avoid band-aid `overflow: hidden` that hides clipped content.
4. **Capture After screenshots** at the exact same viewports, scroll positions, and states into `.tmp/ui-polish/<run>/after/` with matching filenames, write `notes.json`, and run `build-compare.py`.

**Completion criterion:** every fix has a matched Before/After pair in `compare.html` and a one-line root-cause summary; any viewport or flow not tested live is explicitly listed.

---

## Pass B — UI 去 AI 味（文案 + 冗余元素减法）

**Best for:** Component (copy pass) or Page/App (copy + element pass).

**Safety valve:** always capture Before screenshots and present the proposed cut list first. Stop for approval before editing unless the user explicitly asked for direct edits (`+ fix` / `直接改`).

### Two tiers (pick by severity or user request)

1. **轻度：砍多余文案 (Cut the extra words)**
   - Cut slogans, marketing taglines, subtitles that merely restate the heading, section helper paragraphs, and redundant secondary labels.
   - **Rule:** if removing helper text makes a screen or control unclear, fix the layout, grouping, visual hierarchy, or affordance—never restore filler copy.
   - **Preserve:** field names, primary/secondary actions, headers, validation errors, permission messages, empty states stating situation + next action, and accessibility `aria-label`s.

2. **重度：砍冗余 UI 元素 (Remove the slop)**
   - Audit every visual element against the screen's single primary job. Challenge nested cards, decorative borders/dividers, ornamental badges/pills, gratuitous KPI summary strips, filler icons, and decorative gradients.
   - Ask: *"If I had to strip 75% of the non-essential chrome on this screen, what actually earns its pixels?"*
   - Never delete functional controls, required business data, or domain-critical warnings; flag ambiguous removals in a "需确认" section instead of guessing.

### Steps
1. Capture Before screenshots (`1440` & `390` for pages; real container width for components) into `.tmp/ui-polish/<run>/before/`.
2. Present a crisp cut list (`元素 / 位置 (file:line) | 为什么冗余 | 删后布局如何自解释`) plus any ambiguous items needing user confirmation. Stop for approval.
3. Apply approved cuts, adjust layout/spacing so hierarchy stays clear without filler words, capture matched After screenshots, and run `build-compare.py`.

**Completion criterion:** approved cuts applied cleanly without breaking functionality, `compare.html` generated with matched viewports, and zero unexplained filler copy remains on target surfaces.

---

## Pass C — 设计规范重建 (Rebuild on a scale)

**Best for:** Page/App whose visual hierarchy, spacing, typography, or color palette has drifted into inconsistency.

**Safety valve:** diagnose and propose the token scale first; stop for user approval before rewriting styles.

### Steps
1. **Audit live visuals first**: run the app, open every target page in a real browser (browser automation tool or Playwright), and capture Before screenshots at `1440` and `390` into `.tmp/ui-polish/<run>/before/`.
2. **Name the 5 biggest problems**: list the top 5 hierarchy and density problems (e.g. competing visual weights, inconsistent card padding, too many font sizes, noisy accent colors, weak figure-ground separation).
3. **Define a tight scale** (aligning with the repo's existing design system if one exists; otherwise proposing a clean local scale):
   - **Spacing scale** (e.g. `4 / 8 / 12 / 16 / 24 / 32 / 48px`)
   - **Type scale** (max 4–5 distinct size/weight roles)
   - **Color tokens**: max **5** semantic color tokens (surface, subtle surface, border, primary text, muted text / accent) — **no decorative gradients**.
4. **Stop for approval** on the 5 problems + proposed token scale.
5. **Rebuild using only those tokens** across the target pages.
6. **Verify visually**: capture After screenshots at `1440` and `390`, inspect both widths carefully, fix anything that looks cramped, clipped, or misaligned, and generate `compare.html`.

**Completion criterion:** target surfaces use only the approved spacing/type/color tokens with zero decorative gradients, both `1440` and `390` look balanced in `compare.html`, and all existing flows remain intact.
