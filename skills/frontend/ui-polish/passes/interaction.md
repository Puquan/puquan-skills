# Interaction & Stability Passes

Loaded on demand from [`../SKILL.md`](../SKILL.md). Follow the parent skill's Proof Contract and Safety Valve.

---

## Pass A — 纯键盘通关 (Keyboard only)

**Best for:** Component (modal, dropdown, combobox, form, toolbar) or Page/App (full flow).

### Hard rules
- Operate **without touching the mouse**: `Tab`, `Shift+Tab`, `Enter`, `Space`, `Escape`, and `Arrow` keys only.
- Fix root causes with native `<button>`, `<a>`, `<input>`, `<label>`, semantic landmarks, and visible `:focus-visible` rings.
- Never use positive `tabindex` (`tabindex="1"`) hacks or `onClick` handlers on `<div>`/`<span>` to fake interactive controls.

### Steps
1. **Map every interactive surface** in scope: navigation, menus, dropdowns, popovers, dialogs/drawers, tabs, tables/row actions, and every form submission path.
2. **Walk the keyboard path** in a real browser (or carefully trace DOM/event handlers if headless browser is unavailable, clearly labeling static findings):
   - Tab forward and backward through every control.
   - Open every menu, popover, modal, and drawer via keyboard; verify focus moves inside and stays trapped in modals.
   - Press `Escape` to dismiss; verify focus returns to the exact trigger element.
   - Fill and submit every form (including error states — verify focus/announcement leads to invalid fields).
3. **Record every failure** before fixing:
   - Focus disappears (lost to `document.body` after close/delete/route change).
   - Focus gets trapped outside a modal or escapes out of a modal.
   - Control is skipped (clickable `div`, missing `href`, accidental `tabindex="-1"`).
   - Focus lands on an element that is visually hidden, clipped, or lacks a visible focus ring.
4. **Fix each cause** cleanly using native HTML semantics or the project's UI primitive library (e.g. Base UI / Radix).
5. **Re-run the exact keyboard walkthrough** from start to finish and verify zero regressions.

### Required Proof
Present a Before / After table:

| Surface / Step | Before (Keyboard failure) | After (Fix & `file:line`) | Verified |
| --- | --- | --- | --- |
| Delete confirm dialog | Closing with `Escape` drops focus to `body` | Return focus to trigger ref (`Dialog.tsx:42`) | Live keyboard pass |

List every screen/control that passed cleanly, plus any flow requiring live browser verification if run statically.

---

## Pass B — 骨架屏尺寸对齐 (Size skeletons)

**Best for:** Component or Page/App with Skeleton / placeholder loading states.

### Hard rules
- Measure the **real rendered DOM** in a browser — never eyeball Tailwind `h-4` / `w-32` classes from code alone.
- Match container height, inner spacing, line heights, aspect ratios, and border-radius so the transition from skeleton to loaded content causes zero vertical or horizontal shift.

### Steps
1. **Inventory every Skeleton** in scope and map each one to its loaded counterpart component.
2. **Measure real loaded UI** using the harness's browser automation tool or Playwright (`getBoundingClientRect()` and computed `lineHeight` / `gap` / `padding` / `borderRadius`) across:
   - Target widths (`1440` and `390` for pages; real container width + `320` for components).
   - Representative states (single-line vs multi-line titles, populated rows, optional badges/avatars).
3. **Capture Before screenshots** comparing the current Skeleton state against the loaded state into `.tmp/ui-polish/<run>/before/`.
4. **Resize Skeleton components** to match measured dimensions (prefer shared layout wrappers/grid tracks and `aspect-ratio` / `min-height` over brittle magic pixels).
5. **Capture After screenshots** of the updated Skeleton state vs loaded state into `.tmp/ui-polish/<run>/after/` and run `build-compare.py`.

### Required Proof
1. Dimension table (`Component | Viewport | Loaded height/width | Skeleton Before | Skeleton After | Delta`).
2. `compare.html` path showing Before/After skeleton alignment.
