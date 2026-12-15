#!/usr/bin/env python3
"""Build a self-contained HTML before/after visual review page from a screenshot folder.

Supported input layouts inside <run_dir>:
1. Subdirectories:
     before/<id>.png  and/or  after/<id>.png
2. Flat files:
     <id>-before.png  /  <id>-after.png
     <id>.before.png  /  <id>.after.png

Optional metadata file:
  <run_dir>/notes.json
    Either:
      { "<id>": "short note" }
    Or:
      { "<id>": { "title": "...", "note": "...", "viewport": "1440" } }

Usage:
  python3 build-compare.py .tmp/ui-polish/2026-12-15-dashboard
  python3 build-compare.py .tmp/ui-polish/run-1 --title "Dashboard Unslop" --embed
"""

from __future__ import annotations

import argparse
import base64
import html
import json
import mimetypes
import os
from pathlib import Path
import re
import sys

IMAGE_EXTS = {".png", ".jpg", ".jpeg", ".webp", ".gif"}
FLAT_RE = re.compile(r"^(?P<id>.+?)[._-](?P<side>before|after)$", re.IGNORECASE)
VIEWPORT_RE = re.compile(r"(?:^|[-_@])(?P<vp>\d{3,4}(?:x\d{3,4})?)(?:px)?$", re.IGNORECASE)


def detect_viewport(pair_id: str) -> str:
    match = VIEWPORT_RE.search(pair_id)
    return match.group("vp") if match else ""


def load_notes(run_dir: Path) -> dict[str, dict[str, str]]:
    notes_path = run_dir / "notes.json"
    if not notes_path.exists():
        return {}
    raw = json.loads(notes_path.read_text(encoding="utf-8"))
    if not isinstance(raw, dict):
        raise ValueError(f"{notes_path}: expected top-level JSON object")
    out: dict[str, dict[str, str]] = {}
    for key, val in raw.items():
        if isinstance(val, str):
            out[str(key)] = {"note": val}
        elif isinstance(val, dict):
            out[str(key)] = {
                "title": str(val.get("title", "")).strip(),
                "note": str(val.get("note", "")).strip(),
                "viewport": str(val.get("viewport", "")).strip(),
            }
    return out


def discover_pairs(run_dir: Path) -> list[dict[str, object]]:
    grouped: dict[str, dict[str, Path]] = {}

    for side in ("before", "after"):
        side_dir = run_dir / side
        if side_dir.is_dir():
            for path in sorted(side_dir.rglob("*")):
                if path.is_file() and path.suffix.lower() in IMAGE_EXTS:
                    rel_id = path.relative_to(side_dir).with_suffix("").as_posix()
                    grouped.setdefault(rel_id, {})[side] = path

    for path in sorted(run_dir.iterdir()):
        if not path.is_file() or path.suffix.lower() not in IMAGE_EXTS:
            continue
        match = FLAT_RE.match(path.stem)
        if not match:
            continue
        pair_id = match.group("id")
        side = match.group("side").lower()
        grouped.setdefault(pair_id, {}).setdefault(side, path)

    notes = load_notes(run_dir)
    pairs: list[dict[str, object]] = []
    for pair_id in sorted(grouped):
        entry = grouped[pair_id]
        meta = notes.get(pair_id, {})
        viewport = meta.get("viewport") or detect_viewport(pair_id)
        pairs.append(
            {
                "id": pair_id,
                "title": meta.get("title") or pair_id,
                "note": meta.get("note") or "",
                "viewport": viewport,
                "before": entry.get("before"),
                "after": entry.get("after"),
            }
        )
    return pairs


def image_src(path: Path, out_dir: Path, embed: bool) -> str:
    if embed:
        mime, _ = mimetypes.guess_type(path.name)
        mime = mime or "image/png"
        b64 = base64.b64encode(path.read_bytes()).decode("ascii")
        return f"data:{mime};base64,{b64}"
    rel = os.path.relpath(path.resolve(), out_dir.resolve())
    return Path(rel).as_posix()


def render_card(pair: dict[str, object], index: int, out_dir: Path, embed: bool) -> str:
    pair_id = str(pair["id"])
    title = html.escape(str(pair["title"]))
    note = html.escape(str(pair["note"]))
    viewport = str(pair["viewport"])
    vp_attr = html.escape(viewport or "other")
    vp_badge = f'<span class="badge">{html.escape(viewport)}</span>' if viewport else ""

    before_path = pair["before"]
    after_path = pair["after"]
    assert before_path is None or isinstance(before_path, Path)
    assert after_path is None or isinstance(after_path, Path)

    before_src = html.escape(image_src(before_path, out_dir, embed)) if before_path else ""
    after_src = html.escape(image_src(after_path, out_dir, embed)) if after_path else ""

    note_html = f'<p class="note">{note}</p>' if note else ""

    if before_path and after_path:
        body = f"""
        <div class="stage mode-target" data-state="after">
          <div class="slider-view">
            <div class="slider-frame" style="--pos: 50%">
              <img class="img-after" src="{after_src}" alt="{title} after" loading="lazy" />
              <div class="img-before-wrap">
                <img class="img-before" src="{before_src}" alt="{title} before" loading="lazy" />
              </div>
              <div class="divider" aria-hidden="true"></div>
              <span class="tag tag-before">Before</span>
              <span class="tag tag-after">After</span>
              <input class="scrubber" type="range" min="0" max="100" value="50"
                     aria-label="Compare before and after for {title}" />
            </div>
          </div>
          <div class="side-view">
            <figure>
              <figcaption>Before</figcaption>
              <img src="{before_src}" alt="{title} before" loading="lazy" />
            </figure>
            <figure>
              <figcaption>After</figcaption>
              <img src="{after_src}" alt="{title} after" loading="lazy" />
            </figure>
          </div>
          <div class="toggle-view">
            <div class="toggle-bar">
              <button type="button" class="ab-btn" data-show="before">Before</button>
              <button type="button" class="ab-btn is-active" data-show="after">After</button>
              <span class="hint">点击图片或按钮快速切换 Before / After</span>
            </div>
            <div class="toggle-frame" title="Click to toggle Before / After">
              <img class="toggle-before" src="{before_src}" alt="{title} before" loading="lazy" />
              <img class="toggle-after" src="{after_src}" alt="{title} after" loading="lazy" />
            </div>
          </div>
        </div>
        """
        status_badge = '<span class="badge badge-paired">Before / After</span>'
    else:
        side_label = "Before (only)" if before_path else "After (only)"
        single_src = before_src if before_path else after_src
        body = f"""
        <div class="single-view">
          <figure>
            <figcaption>{side_label}</figcaption>
            <img src="{single_src}" alt="{title} {side_label}" loading="lazy" />
          </figure>
        </div>
        """
        status_badge = f'<span class="badge badge-single">{side_label}</span>'

    return f"""
    <section class="card" id="shot-{index}" data-viewport="{vp_attr}" data-id="{html.escape(pair_id)}">
      <header class="card-head">
        <div class="card-title-row">
          <h2>{title}</h2>
          <div class="badges">{vp_badge}{status_badge}</div>
        </div>
        {note_html}
      </header>
      {body}
    </section>
    """


def build_html(pairs: list[dict[str, object]], title: str, out_dir: Path, embed: bool) -> str:
    paired_count = sum(1 for p in pairs if p["before"] and p["after"])
    single_count = len(pairs) - paired_count
    viewports = sorted({str(p["viewport"]) for p in pairs if p["viewport"]})

    vp_buttons = ""
    if len(viewports) > 1:
        pills = ['<button type="button" class="pill is-active" data-vp="all">全部</button>']
        for vp in viewports:
            esc = html.escape(vp)
            pills.append(f'<button type="button" class="pill" data-vp="{esc}">{esc}</button>')
        vp_buttons = f'<div class="group" role="group" aria-label="Viewport filter">{"".join(pills)}</div>'

    summary_parts = [f"{paired_count} 组对比"]
    if single_count:
        summary_parts.append(f"{single_count} 张单侧截图")
    summary = " · ".join(summary_parts)

    cards_html = "\n".join(
        render_card(pair, idx + 1, out_dir, embed) for idx, pair in enumerate(pairs)
    )
    safe_title = html.escape(title)

    return f"""<!doctype html>
<html lang="zh-CN">
<head>
  <meta charset="utf-8" />
  <meta name="viewport" content="width=device-width, initial-scale=1" />
  <title>{safe_title}</title>
  <style>
    :root {{
      --bg: #f6f6f4;
      --surface: #ffffff;
      --border: rgba(0, 0, 0, 0.1);
      --text: #161616;
      --muted: #666666;
      --accent: #111111;
      --accent-fg: #ffffff;
    }}
    * {{ box-sizing: border-box; }}
    body {{
      margin: 0;
      background: var(--bg);
      color: var(--text);
      font-family: -apple-system, BlinkMacSystemFont, "Segoe UI", Roboto, sans-serif;
      line-height: 1.5;
    }}
    .topbar {{
      position: sticky;
      top: 0;
      z-index: 20;
      display: flex;
      flex-wrap: wrap;
      align-items: center;
      justify-content: space-between;
      gap: 12px;
      padding: 12px 20px;
      background: rgba(255, 255, 255, 0.92);
      backdrop-filter: blur(8px);
      border-bottom: 1px solid var(--border);
    }}
    .brand {{
      display: flex;
      align-items: baseline;
      gap: 10px;
    }}
    .brand h1 {{
      margin: 0;
      font-size: 16px;
      font-weight: 600;
    }}
    .summary {{
      font-size: 13px;
      color: var(--muted);
      font-variant-numeric: tabular-nums;
    }}
    .controls {{
      display: flex;
      flex-wrap: wrap;
      align-items: center;
      gap: 10px;
    }}
    .group {{
      display: inline-flex;
      padding: 2px;
      background: #ecece8;
      border-radius: 8px;
      gap: 2px;
    }}
    .pill, .ab-btn {{
      border: 0;
      background: transparent;
      color: var(--text);
      font-size: 12px;
      font-weight: 500;
      padding: 5px 10px;
      border-radius: 6px;
      cursor: pointer;
    }}
    .pill.is-active, .ab-btn.is-active {{
      background: var(--surface);
      box-shadow: 0 1px 2px rgba(0, 0, 0, 0.08);
    }}
    main {{
      max-width: 1480px;
      margin: 0 auto;
      padding: 20px;
      display: grid;
      gap: 20px;
    }}
    .card {{
      background: var(--surface);
      border: 1px solid var(--border);
      border-radius: 12px;
      overflow: hidden;
    }}
    .card.is-hidden {{ display: none; }}
    .card-head {{
      padding: 14px 16px;
      border-bottom: 1px solid var(--border);
    }}
    .card-title-row {{
      display: flex;
      flex-wrap: wrap;
      align-items: center;
      justify-content: space-between;
      gap: 8px;
    }}
    .card h2 {{
      margin: 0;
      font-size: 14px;
      font-weight: 600;
    }}
    .badges {{ display: flex; gap: 6px; }}
    .badge {{
      font-size: 11px;
      padding: 2px 7px;
      border-radius: 999px;
      background: #efefec;
      color: #444;
      font-variant-numeric: tabular-nums;
    }}
    .badge-single {{ background: #fff3cd; color: #7a5400; }}
    .note {{
      margin: 6px 0 0;
      font-size: 13px;
      color: var(--muted);
    }}
    .stage, .single-view {{ padding: 16px; }}
    .slider-view, .side-view, .toggle-view {{ display: none; }}
    body[data-mode="slider"] .slider-view {{ display: block; }}
    body[data-mode="side"] .side-view {{ display: grid; grid-template-columns: repeat(2, minmax(0, 1fr)); gap: 14px; }}
    body[data-mode="toggle"] .toggle-view {{ display: block; }}

    .slider-frame {{
      position: relative;
      display: inline-block;
      width: 100%;
      background: #fafafa;
      border: 1px solid var(--border);
      border-radius: 8px;
      overflow: hidden;
      user-select: none;
    }}
    .slider-frame img {{
      display: block;
      width: 100%;
      height: auto;
    }}
    .img-before-wrap {{
      position: absolute;
      inset: 0;
      clip-path: inset(0 calc(100% - var(--pos)) 0 0);
      pointer-events: none;
    }}
    .divider {{
      position: absolute;
      top: 0;
      bottom: 0;
      left: var(--pos);
      width: 2px;
      background: var(--accent);
      box-shadow: 0 0 0 1px rgba(255, 255, 255, 0.7);
      pointer-events: none;
    }}
    .tag {{
      position: absolute;
      top: 10px;
      padding: 3px 8px;
      font-size: 11px;
      font-weight: 600;
      border-radius: 999px;
      background: rgba(17, 17, 17, 0.78);
      color: #fff;
      pointer-events: none;
    }}
    .tag-before {{ left: 10px; }}
    .tag-after {{ right: 10px; }}
    .scrubber {{
      position: absolute;
      inset: 0;
      width: 100%;
      height: 100%;
      margin: 0;
      opacity: 0;
      cursor: ew-resize;
    }}

    figure {{
      margin: 0;
      border: 1px solid var(--border);
      border-radius: 8px;
      overflow: hidden;
      background: #fafafa;
    }}
    figcaption {{
      padding: 6px 10px;
      font-size: 12px;
      font-weight: 600;
      color: var(--muted);
      border-bottom: 1px solid var(--border);
      background: var(--surface);
    }}
    figure img, .toggle-frame img {{
      display: block;
      width: 100%;
      height: auto;
    }}

    .toggle-bar {{
      display: flex;
      align-items: center;
      gap: 6px;
      margin-bottom: 10px;
    }}
    .hint {{
      margin-left: 6px;
      font-size: 12px;
      color: var(--muted);
    }}
    .toggle-frame {{
      border: 1px solid var(--border);
      border-radius: 8px;
      overflow: hidden;
      cursor: pointer;
    }}
    .stage[data-state="after"] .toggle-before {{ display: none; }}
    .stage[data-state="before"] .toggle-after {{ display: none; }}

    @media (max-width: 760px) {{
      body[data-mode="side"] .side-view {{ grid-template-columns: 1fr; }}
    }}
  </style>
</head>
<body data-mode="slider">
  <header class="topbar">
    <div class="brand">
      <h1>{safe_title}</h1>
      <span class="summary">{summary}</span>
    </div>
    <div class="controls">
      <div class="group" role="group" aria-label="View mode">
        <button type="button" class="pill is-active" data-mode-btn="slider">滑块对比</button>
        <button type="button" class="pill" data-mode-btn="side">左右并排</button>
        <button type="button" class="pill" data-mode-btn="toggle">快速切换</button>
      </div>
      {vp_buttons}
    </div>
  </header>
  <main>
    {cards_html}
  </main>
  <script>
    document.querySelectorAll('[data-mode-btn]').forEach((btn) => {{
      btn.addEventListener('click', () => {{
        document.body.dataset.mode = btn.dataset.modeBtn;
        document.querySelectorAll('[data-mode-btn]').forEach((b) =>
          b.classList.toggle('is-active', b === btn)
        );
      }});
    }});
    document.querySelectorAll('[data-vp]').forEach((btn) => {{
      btn.addEventListener('click', () => {{
        const vp = btn.dataset.vp;
        document.querySelectorAll('[data-vp]').forEach((b) =>
          b.classList.toggle('is-active', b === btn)
        );
        document.querySelectorAll('.card').forEach((card) => {{
          const match = vp === 'all' || card.dataset.viewport === vp;
          card.classList.toggle('is-hidden', !match);
        }});
      }});
    }});
    document.querySelectorAll('.scrubber').forEach((input) => {{
      input.addEventListener('input', () => {{
        input.closest('.slider-frame').style.setProperty('--pos', input.value + '%');
      }});
    }});
    document.querySelectorAll('.stage').forEach((stage) => {{
      const setState = (state) => {{
        stage.dataset.state = state;
        stage.querySelectorAll('.ab-btn').forEach((b) =>
          b.classList.toggle('is-active', b.dataset.show === state)
        );
      }};
      stage.querySelectorAll('.ab-btn').forEach((btn) => {{
        btn.addEventListener('click', () => setState(btn.dataset.show));
      }});
      const frame = stage.querySelector('.toggle-frame');
      if (frame) {{
        frame.addEventListener('click', () => {{
          setState(stage.dataset.state === 'after' ? 'before' : 'after');
        }});
      }}
    }});
  </script>
</body>
</html>
"""


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="Build a before/after visual comparison HTML page.")
    parser.add_argument("run_dir", type=Path, help="Directory containing before/after screenshots.")
    parser.add_argument("--title", default="", help="Page title (defaults to directory name).")
    parser.add_argument("--out", type=Path, default=None, help="Output HTML path (default: <run_dir>/compare.html).")
    parser.add_argument("--embed", action="store_true", help="Embed images as base64 data URIs.")
    args = parser.parse_args(argv)

    run_dir: Path = args.run_dir
    if not run_dir.is_dir():
        print(f"error: run directory does not exist: {run_dir}", file=sys.stderr)
        return 1

    try:
        pairs = discover_pairs(run_dir)
    except (OSError, ValueError, json.JSONDecodeError) as exc:
        print(f"error: failed to scan {run_dir}: {exc}", file=sys.stderr)
        return 1

    if not pairs:
        print(
            f"error: no before/after screenshots found in {run_dir} "
            "(expected before/<id>.png & after/<id>.png, or <id>-before.png & <id>-after.png)",
            file=sys.stderr,
        )
        return 1

    out_path = args.out if args.out is not None else run_dir / "compare.html"
    out_path.parent.mkdir(parents=True, exist_ok=True)
    title = args.title.strip() or f"UI Polish Compare — {run_dir.name}"
    html_text = build_html(pairs, title, out_path.parent, args.embed)
    out_path.write_text(html_text, encoding="utf-8")

    paired = sum(1 for p in pairs if p["before"] and p["after"])
    unpaired = len(pairs) - paired
    print(f"wrote {out_path} ({paired} paired, {unpaired} single-sided)")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
