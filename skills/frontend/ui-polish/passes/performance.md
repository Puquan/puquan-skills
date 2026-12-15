# Frontend Performance & Asset Passes

Loaded on demand from [`../SKILL.md`](../SKILL.md). Follow the parent skill's Proof Contract and Safety Valve.

**Scope guard:** these are **Page / App-level** passes. Do not run them when the user asked to polish a single isolated component unless that component pulls in a large dependency on first paint.

---

## Pass A — 首屏体积 & LCP 瘦身 (A smaller first load)

### Steps
1. **Measure baseline (real production build)**:
   - Run the project's real production build command (`package.json` scripts).
   - Record gzipped initial JS (total initial entry chunks + largest chunks/dependencies) and, when a browser + built server can run, real LCP on a throttled connection.
   - Never estimate bundle sizes from source file counts.
2. **Identify first-paint bloat**:
   - Inspect bundle output / chunk map for heavy dependencies and routes that are not visible on first paint (charts, rich-text/code editors, PDF/export libs, heavy modals/drawers, secondary routes, oversized icon barrels).
3. **Apply surgical loading improvements**:
   - Lazy-load non-first-paint routes and heavy below-the-fold or interaction-gated components (`dynamic import`, `React.lazy`, framework dynamic loaders).
   - Add **prefetch on hover / focus** for lazy routes or dialogs triggered by navigation controls so perceived latency stays instant.
   - Keep loading fallbacks sized to real content so lazy loading does not introduce CLS.
4. **Verify nothing breaks**:
   - Re-run production build, typecheck/tests, and click through lazy-loaded flows (including prefetch behavior).
   - Record post-fix gzipped initial JS and LCP using the exact same method.

### Required Proof
Output a `Before | After | Delta` table (total initial gzip JS, affected chunks/routes, LCP if measured, plus exact build command used), and list what was lazy-loaded + prefetched.

---

## Pass B — Web 字体瘦身 (Faster web fonts)

### Hard rules
- **Zero visual regression**: do not change how rendered text looks.
- **Do not touch `font-display` or fallback font stacks** (unless the user explicitly asks).
- **Preserve vertical metrics & kerning**: when subsetting (e.g. with `pyftsubset` / `fonttools`), keep `hhea`/`OS/2` metrics and layout features (`kern`, used `GPOS`/`GSUB`) intact so line-height and character spacing never shift.

### Steps
1. **Measure baseline first**:
   - Record exact byte size of every shipped font file (`.woff2` / `.woff` / `.ttf`) and total font bytes downloaded on each key page.
   - Capture Before screenshots (`1440` & `390`) of representative text-heavy pages into `.tmp/ui-polish/<run>/before/`.
2. **Audit actual font usage**:
   - Check which scripts/character ranges, font weights, variable font axes (e.g. `wght`, `opsz`, `ital`), and OpenType features (`tnum`, `ss01`, `liga`, etc.) the site actually uses in CSS/HTML/content.
3. **Subset and split into two tiers per font family**:
   - **Core subset** (small file covering primary characters/weights needed on first paint) → `<link rel="preload" as="font" type="font/woff2" crossorigin>`.
   - **Extended subset** (remaining characters/symbols/extra scripts) → gated behind `@font-face` `unicode-range` so browsers download it only when a page contains matching code points.
   - Keep output in `woff2` (Brotli-compressed).
4. **Verify visually and quantitatively**:
   - Capture After screenshots at identical viewports/scroll positions into `.tmp/ui-polish/<run>/after/`.
   - Pixel-diff Before vs After (or inspect closely in `compare.html`) and explicitly explain every visible difference (target: zero visible difference).
   - Generate `compare.html` with `build-compare.py`.

### Required Proof
1. **Per-font bytes table**: `Font | Before | Core (preloaded) | Extended (unicode-range) | Total After | Saved`.
2. **Per-page font bytes table**: `Page | Before | After | Delta`.
3. `compare.html` path + pixel-diff verdict (noting any tool unavailable locally if subsetting could not be executed).
