#!/usr/bin/env python3
"""Deterministic typography & punctuation gate for unslop.

Checks prose while skipping fenced code blocks, inline code, URLs, and markdown
or wikilink targets:
  - Shared: em dash (—), en dash (–), double-hyphen dash ( -- ), Chinese double
    em-dash (——), missing space after ASCII comma/semicolon between Latin words.
  - zh: half-width punctuation next to CJK (including across **bold** markers),
    half-width parens hugging CJK, missing space between CJK and Latin/digits,
    full-width ideographic space (　), sentence-closing ASCII .!? after Latin in
    a Chinese line.
  - en: full-width CJK punctuation, curly typographic quotes (“”‘’), space before
    ASCII punctuation.
  - ja: ASCII punctuation next to CJK/Kana, extra space between Japanese and Latin.

Usage:
  python3 gate.py [--lang auto|zh|en|ja] [--fix] [FILE]

Exit codes:
  0  clean ("gate: ok"), or --fix output written to stdout
  1  findings printed to stdout
  2  unreadable input file
"""

from __future__ import annotations

import argparse
import re
import sys

CJK = "一-鿿㐀-䶿"
KANA = "぀-ヿ"
HANGUL = "가-힣"

URL_RE = re.compile(r"https?://(?:\([^()]*\)|[A-Za-z0-9\-._~:/?#\[\]@!$&'*+,;=%])+")
MD_LINK_RE = re.compile(r"\[[^\]]*\](\((?:[^()]|\([^()]*\))*\))")
WIKILINK_RE = re.compile(r"\[\[([^\[\]|]*)(?:\|([^\[\]]*))?\]\]")

_HANGUL_RE = re.compile(f"[{HANGUL}]")
_KANA_RE = re.compile(f"[{KANA}]")
_CJK_RE = re.compile(f"[{CJK}]")
_LATIN_RE = re.compile(r"[A-Za-z0-9]")
_LINE_END_RE = re.compile(r"(\r\n|\r|\n)\Z")
_CJK_KANA_HANGUL_RE = re.compile(f"[{CJK}{KANA}{HANGUL}]")
_LINE_SPLIT_RE = re.compile(r"\r\n|\r|\n")

FULLWIDTH = {",": "，", ".": "。", ";": "；", ":": "：", "!": "！", "?": "？"}
_HALFWIDTH = "".join(FULLWIDTH)
_CJK_PUNCT = "".join(FULLWIDTH.values()) + "、"
FULLPAREN = {"(": "（", ")": "）"}
CURLY_QUOTES = {"\u201c": '"', "\u201d": '"', "\u2018": "'", "\u2019": "'"}


def _inline_code_spans(line: str):
    i, n = 0, len(line)
    while i < n:
        if line[i] != "`":
            i += 1
            continue
        j = i
        while j < n and line[j] == "`":
            j += 1
        run = j - i
        k = j
        while k < n:
            if line[k] == "`":
                end = k
                while end < n and line[end] == "`":
                    end += 1
                if end - k == run:
                    yield (i, end)
                    i = end
                    break
                k = end
            else:
                k += 1
        else:
            i = j


def exempt_mask(line: str) -> list[bool]:
    mask = [False] * len(line)
    spans: list[tuple[int, int]] = []
    for m in MD_LINK_RE.finditer(line):
        spans.append((m.start(1), m.end(1)))
    for m in WIKILINK_RE.finditer(line):
        target_group = 2 if m.group(2) is not None else 1
        spans.append((m.start(target_group), m.end(target_group)))
    for m in URL_RE.finditer(line):
        s, e = m.start(), m.end()
        while e > s and line[e - 1] in _HALFWIDTH and e < len(line) and _CJK_KANA_HANGUL_RE.match(line[e]):
            e -= 1
        spans.append((s, e))
    spans.extend(_inline_code_spans(line))
    for s, e in spans:
        for i in range(s, e):
            mask[i] = True
    return mask


def overlaps_exempt(mask: list[bool], start: int, end: int) -> bool:
    return any(mask[start:end])


def split_line_ending(raw: str) -> tuple[str, str]:
    m = _LINE_END_RE.search(raw)
    return (raw[: m.start()], m.group()) if m else (raw, "")


def _split_keepends(text: str) -> list[str]:
    if not text:
        return []
    lines: list[str] = []
    start = 0
    for m in _LINE_SPLIT_RE.finditer(text):
        lines.append(text[start : m.end()])
        start = m.end()
    if start < len(text):
        lines.append(text[start:])
    return lines


def fence_state(line: str, fence: tuple[str, int] | None) -> tuple[str, int] | None:
    indent = len(line) - len(line.lstrip(" "))
    if indent > 3:
        return fence
    stripped = line[indent:]
    if fence is None:
        for ch in ("`", "~"):
            if stripped.startswith(ch * 3):
                run = len(stripped) - len(stripped.lstrip(ch))
                return (ch, run)
        return None
    ch, length = fence
    if stripped.startswith(ch * length):
        run = len(stripped) - len(stripped.lstrip(ch))
        if run >= length and not stripped[run:].strip():
            return None
    return fence


def is_markdown_separator_or_hr(line: str) -> bool:
    s = line.strip()
    if not s:
        return False
    if re.fullmatch(r"[-*_ ]{3,}", s) and len(s.replace(" ", "")) >= 3:
        return True
    if "|" in s and re.fullmatch(r"[\s|:\-]+", s):
        return True
    return False


def detect_lang(text: str) -> str:
    saw_cjk = saw_hangul = False
    fence: tuple[str, int] | None = None
    for raw in _split_keepends(text):
        body, _ = split_line_ending(raw)
        was_in_fence = fence is not None
        fence = fence_state(body, fence)
        if fence is not None or was_in_fence:
            continue
        prose = "".join(c for c, m in zip(body, exempt_mask(body)) if not m)
        if _KANA_RE.search(prose):
            return "ja"
        saw_cjk = saw_cjk or bool(_CJK_RE.search(prose))
        saw_hangul = saw_hangul or bool(_HANGUL_RE.search(prose))
    return "zh" if saw_cjk else "ko" if saw_hangul else "en"


class Finding:
    def __init__(self, line: int, col: int, kind: str, snippet: str, suggestion: str):
        self.line = line
        self.col = col
        self.kind = kind
        self.snippet = snippet
        self.suggestion = suggestion

    def format(self, source: str) -> str:
        return f"{source}:{self.line}:{self.col} [{self.kind}] {self.snippet!r} -> {self.suggestion}"


def check_dash(line: str, mask: list[bool], lineno: int, findings: list[Finding]) -> None:
    if is_markdown_separator_or_hr(line):
        return
    for m in re.finditer(r"\u2014+|\u2013|(?<=\s)--(?=\s)", line):
        if overlaps_exempt(mask, m.start(), m.end()):
            continue
        findings.append(Finding(lineno, m.start() + 1, "dash", m.group(), "replace dash with comma, period, colon, or parens"))


def check_latin_space(line: str, mask: list[bool], lineno: int, findings: list[Finding]) -> None:
    for m in re.finditer(r"[A-Za-z][,;][A-Za-z]", line):
        if overlaps_exempt(mask, m.start(), m.end()):
            continue
        p = m.group()[1]
        findings.append(Finding(lineno, m.start() + 2, "missing-space-after-punct", m.group(), f"add a space after '{p}'"))


def check_zh(line: str, mask: list[bool], lineno: int, findings: list[Finding]) -> None:
    for m in re.finditer(f"[{CJK}][*_]*[{_HALFWIDTH}]", line):
        if overlaps_exempt(mask, m.start(), m.end()):
            continue
        p = m.group()[-1]
        findings.append(Finding(lineno, m.end(), "zh-halfwidth-punct", m.group(), f"{p} -> {FULLWIDTH[p]}"))
    for m in re.finditer(f"[{_HALFWIDTH}][*_]*[{CJK}]", line):
        if overlaps_exempt(mask, m.start(), m.end()):
            continue
        p = m.group()[0]
        findings.append(Finding(lineno, m.start() + 1, "zh-halfwidth-punct", m.group(), f"{p} -> {FULLWIDTH[p]}"))
    for m in re.finditer(f"[{CJK}][A-Za-z0-9]|[A-Za-z0-9][{CJK}]", line):
        if overlaps_exempt(mask, m.start(), m.end()):
            continue
        findings.append(Finding(lineno, m.start() + 1, "zh-missing-space", m.group(), "add a space between CJK and Latin/digit"))
    check_dash(line, mask, lineno, findings)
    for m in re.finditer("　", line):
        if overlaps_exempt(mask, m.start(), m.end()):
            continue
        findings.append(Finding(lineno, m.start() + 1, "zh-fullwidth-space", "　", "use a half-width space or remove it"))
    if _CJK_RE.search(line):
        for m in re.finditer(rf"[A-Za-z0-9%)]([.!?])(?=$|[{CJK}{_CJK_PUNCT}])", line):
            if overlaps_exempt(mask, m.start(), m.end()):
                continue
            p = m.group(1)
            findings.append(Finding(lineno, m.start(1) + 1, "zh-halfwidth-punct", m.group(), f"{p} -> {FULLWIDTH[p]}"))
    check_latin_space(line, mask, lineno, findings)
    for m in re.finditer(r"[()]", line):
        if overlaps_exempt(mask, m.start(), m.end()):
            continue
        i = m.start()
        left = line[i - 1] if i > 0 else ""
        right = line[i + 1] if i + 1 < len(line) else ""
        if _CJK_RE.match(left) or _CJK_RE.match(right):
            paren = m.group()
            findings.append(Finding(lineno, i + 1, "zh-halfwidth-paren", paren, f"{paren} -> {FULLPAREN[paren]}"))


def check_en(line: str, mask: list[bool], lineno: int, findings: list[Finding]) -> None:
    if is_markdown_separator_or_hr(line):
        return
    check_dash(line, mask, lineno, findings)
    check_latin_space(line, mask, lineno, findings)
    for m in re.finditer(f"[{_CJK_PUNCT}]", line):
        if overlaps_exempt(mask, m.start(), m.end()):
            continue
        findings.append(Finding(lineno, m.start() + 1, "en-fullwidth-punct", m.group(), "use ASCII punctuation"))
    for m in re.finditer("[\u201c\u201d\u2018\u2019]", line):
        if overlaps_exempt(mask, m.start(), m.end()):
            continue
        q = m.group()
        findings.append(Finding(lineno, m.start() + 1, "en-curly-quote", q, f"use straight quote {CURLY_QUOTES[q]!r}"))
    for m in re.finditer(r"(?<=\S) +[,.;:!?]", line):
        if overlaps_exempt(mask, m.start(), m.end()):
            continue
        findings.append(Finding(lineno, m.start() + 1, "en-space-before-punct", m.group(), "remove space before punctuation"))


def check_ja(line: str, mask: list[bool], lineno: int, findings: list[Finding]) -> None:
    check_dash(line, mask, lineno, findings)
    for m in re.finditer(f"[{CJK}{KANA}][*_]*[{_HALFWIDTH}]|[{_HALFWIDTH}][*_]*[{CJK}{KANA}]", line):
        if overlaps_exempt(mask, m.start(), m.end()):
            continue
        findings.append(Finding(lineno, m.start() + 1, "ja-ascii-punct", m.group(), "use full-width 、。！？：；"))
    for m in re.finditer(f"[{CJK}{KANA}] +[A-Za-z]|[A-Za-z] +[{CJK}{KANA}]", line):
        if overlaps_exempt(mask, m.start(), m.end()):
            continue
        findings.append(Finding(lineno, m.start() + 1, "ja-extra-space", m.group(), "remove space between Japanese and Latin"))


CHECKERS = {"zh": check_zh, "en": check_en, "ja": check_ja}


def fix_zh_line(line: str) -> str:
    mask = exempt_mask(line)
    chars = list(line)
    for m in re.finditer(f"[{CJK}][*_]*[{_HALFWIDTH}]", line):
        if not overlaps_exempt(mask, m.start(), m.end()):
            chars[m.end() - 1] = FULLWIDTH[line[m.end() - 1]]
    for m in re.finditer(f"[{_HALFWIDTH}][*_]*[{CJK}]", line):
        if not overlaps_exempt(mask, m.start(), m.end()):
            chars[m.start()] = FULLWIDTH[line[m.start()]]
    if _CJK_RE.search(line):
        for m in re.finditer(rf"[A-Za-z0-9%)]([.!?])(?=$|[{CJK}{_CJK_PUNCT}])", line):
            if not overlaps_exempt(mask, m.start(), m.end()):
                chars[m.start(1)] = FULLWIDTH[line[m.start(1)]]
    drop = [False] * len(chars)
    for p, ch in enumerate(chars):
        if ch in _CJK_PUNCT and not mask[p]:
            for step in (1, -1):
                q = p + step
                while 0 <= q < len(chars) and chars[q] == " " and not mask[q]:
                    drop[q] = True
                    q += step
    if any(drop):
        chars = [c for i, c in enumerate(chars) if not drop[i]]
        mask = [mk for i, mk in enumerate(mask) if not drop[i]]
    result: list[str] = []
    for i, ch in enumerate(chars):
        if result and not (mask[i - 1] or mask[i]):
            prev = result[-1]
            if (_CJK_RE.match(prev) and _LATIN_RE.match(ch)) or (_LATIN_RE.match(prev) and _CJK_RE.match(ch)):
                result.append(" ")
        result.append(ch)
    return "".join(result)


def fix_en_line(line: str) -> str:
    mask = exempt_mask(line)
    chars = list(line)
    for i, ch in enumerate(chars):
        if not mask[i] and ch in CURLY_QUOTES:
            chars[i] = CURLY_QUOTES[ch]
    return "".join(chars)


def fix_text(text: str, lang: str) -> str:
    if lang not in ("zh", "en"):
        return text
    fixer = fix_zh_line if lang == "zh" else fix_en_line
    out: list[str] = []
    fence: tuple[str, int] | None = None
    for raw in _split_keepends(text):
        body, ending = split_line_ending(raw)
        was_in_fence = fence is not None
        fence = fence_state(body, fence)
        if fence is not None or was_in_fence:
            out.append(raw)
            continue
        out.append(fixer(body) + ending)
    return "".join(out)


def iter_findings(text: str, lang: str) -> list[Finding]:
    findings: list[Finding] = []
    checker = CHECKERS.get(lang)
    if checker is None:
        return findings
    fence: tuple[str, int] | None = None
    for lineno, raw in enumerate(_split_keepends(text), start=1):
        line, _ = split_line_ending(raw)
        was_in_fence = fence is not None
        fence = fence_state(line, fence)
        if fence is not None or was_in_fence:
            continue
        mask = exempt_mask(line)
        checker(line, mask, lineno, findings)
    deduped: dict[tuple[int, int, str], Finding] = {}
    for f in findings:
        deduped.setdefault((f.line, f.col, f.kind), f)
    return list(deduped.values())


def main() -> int:
    parser = argparse.ArgumentParser(description="Deterministic typography & punctuation gate.")
    parser.add_argument("file", nargs="?", help="File to read (default: stdin)")
    parser.add_argument("--lang", default="auto", choices=["zh", "en", "ja", "auto"])
    parser.add_argument("--fix", action="store_true", help="Print corrected text to stdout")
    args = parser.parse_args()

    source = args.file or "-"
    if args.file and args.file != "-":
        try:
            with open(args.file, encoding="utf-8", errors="replace", newline="") as f:
                text = f.read()
        except OSError as e:
            print(f"gate: cannot read {args.file}: {e.strerror or e}", file=sys.stderr)
            return 2
    else:
        text = sys.stdin.buffer.read().decode("utf-8", "replace")

    lang = detect_lang(text) if args.lang == "auto" else args.lang

    if lang == "ko":
        if args.fix:
            sys.stdout.write(text)
        else:
            print("gate: ok")
        return 0

    if args.fix:
        sys.stdout.write(fix_text(text, lang))
        return 0

    findings = iter_findings(text, lang)
    if findings:
        for f in findings:
            print(f.format(source))
        return 1
    print("gate: ok")
    return 0


if __name__ == "__main__":
    sys.exit(main())
