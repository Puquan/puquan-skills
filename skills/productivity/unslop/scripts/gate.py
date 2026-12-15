#!/usr/bin/env python3
"""Deterministic typography & AI-smell gate for unslop.

Two-tier checks over Markdown prose (skipping fenced code blocks, inline code,
URLs, and markdown/wikilink targets):
  1. Hard errors (typography & punctuation):
     - Shared: em dash (—), en dash (–), double-hyphen dash ( -- ), Chinese
       double em-dash (——), missing space after ASCII comma/semicolon between
       Latin words.
     - zh: half-width punctuation next to CJK (including across **bold**),
       half-width parens hugging CJK, missing space between CJK and Latin/digits,
       full-width ideographic space (　), sentence-closing ASCII .!? after Latin
       in a Chinese line.
     - en: full-width CJK punctuation, curly typographic quotes (“”‘’), space
       before ASCII punctuation.
     - ja: ASCII punctuation next to CJK/Kana, extra space between Japanese and
       Latin.
  2. Smell warnings ([warn:...], skipping blockquotes and quoted spans to
     preserve Voice > Rules):
     - Heading scan (# lines): high-confidence AI contrast/hype/slogan heading
       patterns (zh/en).
     - Body scan: high-confidence AI report/corporate/preamble/summary/metaphor
       clichés (zh/en).

Usage:
  python3 gate.py [--lang auto|zh|en|ja] [--fix] [--strict] [FILE]

Exit codes:
  0  clean ("gate: ok"), --fix output written, or warnings only (prints
     "gate: warn (...)" and never "gate: ok")
  1  hard errors found ("gate: fail (...)"), or warnings found under --strict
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
_HEADING_RE = re.compile(r"^\s{0,3}#{1,6}\s+(.*)$")
_TRAILING_HASH_RE = re.compile(r"\s+#+\s*$")
_QUOTE_PAIRS = (("\u201c", "\u201d"), ("\u2018", "\u2019"), ("「", "」"), ("『", "』"), ("《", "》"))

ZH_HEADING_SMELLS: list[tuple[re.Pattern[str], str, str]] = [
    (
        re.compile(r"(?:不是|并非|别再|不要)[^。！？\n]{1,30}而是|[，,]\s*而不是|你以为[^。！？\n]{1,20}其实"),
        "zh-heading-contrast",
        "Z08/Z15: use a direct factual heading instead of contrast/strawman framing",
    ),
    (
        re.compile(
            r"告别|颠覆|重塑|重构认知|一文读懂|一文看懂|一文讲透|全网最全|保姆级|终极指南|终极|全景解析|深度解析|彻底搞懂|手把手|止血|降维打击|弯道超车|破局"
        ),
        "zh-heading-hype",
        "Z15: replace editorial/hype cliché with a plain, concrete heading",
    ),
    (
        re.compile(r"不搞一刀切|拒绝一刀切|一刀切|绝不|决不|不搞"),
        "zh-heading-slogan",
        "Z15: drop slogan or vow phrasing from heading; state the concrete rule or scope",
    ),
]

ZH_BODY_SMELLS: list[tuple[re.Pattern[str], str, str]] = [
    (
        re.compile(r"值得注意的是|需要指出的是|不可否认的是|毫无疑问|赋能|抓手|组合拳|(?<!控制)闭环(?!控制|反馈|增益|传函)"),
        "zh-body-cliche",
        "Z01: replace report/corporate cliché with plain concrete wording",
    ),
    (
        re.compile(
            r"随着[^，。！？\n]{1,20}(?:的发展|的普及|的演进)|在当今[^，。！？\n]{1,15}的时代|这篇文章接下来|本文将(?:从|探讨|介绍|深入)|先给最短结论"
        ),
        "zh-body-cliche",
        "Z07: cut textbook preamble or meta-commentary and open with the concrete point",
    ),
    (
        re.compile(r"由此可见|综上所述|总而言之|换句话说|也就是说|尽管面临[^，。！？\n]{1,15}挑战"),
        "zh-body-cliche",
        "Z09: stop on the fact instead of restating or adding a stock summary",
    ),
    (
        re.compile(r"护城河|飞轮效应|增长飞轮|生态飞轮|飞轮|技术底座|能力底座|数字底座|主战场|降维打击|瑞士奶酪模型"),
        "zh-body-cliche",
        "Z11: replace empty borrowed metaphor with the concrete mechanism",
    ),
    (
        re.compile(r"砍一刀|补一刀|切一刀|修了一刀|稳稳地?接住|我都接住|不躲[，、]?不藏|不靠猜|不瞎猜"),
        "zh-body-tic",
        "Z02: cut AI verbal tic or replace with the concrete action",
    ),
    (
        re.compile(r"干跑|(?<!冒)烟测(?!试)|夹具"),
        "zh-body-calque",
        "Z06: replace literal dictionary calque with natural Chinese (试运行/冒烟测试/测试数据) or keep English term (fixture)",
    ),
]

EN_HEADING_SMELLS: list[tuple[re.Pattern[str], str, str]] = [
    (
        re.compile(
            r"\bwhy\b[^,\n]{1,50},\s*not\b|\bnot\s+just\b[^,\n]{1,30}\bbut\b|\bit'?s\s+not\b[^,\n]{1,30},\s*it'?s\b",
            re.IGNORECASE,
        ),
        "en-heading-contrast",
        "E07/E17: use a direct factual heading instead of contrast framing",
    ),
    (
        re.compile(
            r"\bsay\s+goodbye\s+to\b|\bthe\s+ultimate\s+guide\b|\breimagining\b|\bredefining\b|\bgame[- ]?chang(?:er|ing)\b|\beverything\s+you\s+need\s+to\s+know\b",
            re.IGNORECASE,
        ),
        "en-heading-hype",
        "E17: replace clickbait/hype phrasing with a plain, concrete heading",
    ),
]

EN_BODY_SMELLS: list[tuple[re.Pattern[str], str, str]] = [
    (
        re.compile(
            r"\bdelve\s+into\b|\bgame[- ]?chang(?:er|ing)\b|\bparadigm\s+shift\b|\bseamless(?:ly)?\s+integrat(?:e|es|ed|ing|ion)\b|\btapestry\s+of\b|\bflywheel\b|\bserves?\s+as\s+a\s+testament\b",
            re.IGNORECASE,
        ),
        "en-body-cliche",
        "E01/E02/E03: replace inflated cliché with plain concrete wording",
    ),
    (
        re.compile(
            r"\b(?:it\s+is|it's)\s+worth\s+noting\b|\bin\s+today'?s\s+fast[- ]paced\b|\blet'?s\s+unpack\b|\bhere'?s\s+the\s+kicker\b",
            re.IGNORECASE,
        ),
        "en-body-cliche",
        "E12: cut throat-clearing preamble and open directly with the point",
    ),
    (
        re.compile(r"\bin\s+conclusion\b|\bto\s+sum\s+up\b", re.IGNORECASE),
        "en-body-cliche",
        "E13: stop on the fact instead of adding a stock summary opener",
    ),
]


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


def smell_exempt_mask(line: str, base_mask: list[bool]) -> list[bool]:
    """Extend base_mask with closed quoted and book-title spans on this line."""
    mask = list(base_mask)
    n = len(line)
    for open_q, close_q in _QUOTE_PAIRS:
        start_idx: int | None = None
        for i, ch in enumerate(line):
            if base_mask[i]:
                continue
            if start_idx is None and ch == open_q:
                start_idx = i
            elif start_idx is not None and ch == close_q:
                for k in range(start_idx, i + 1):
                    mask[k] = True
                start_idx = None

    # Straight ASCII double quotes: pair consecutive unescaped, unmasked quotes.
    dq_start: int | None = None
    for i, ch in enumerate(line):
        if base_mask[i] or ch != '"' or (i > 0 and line[i - 1] == "\\"):
            continue
        if dq_start is None:
            dq_start = i
        else:
            for k in range(dq_start, i + 1):
                mask[k] = True
            dq_start = None

    # Straight ASCII single quotes: ignore contractions/possessives like it's / user's.
    sq_start: int | None = None
    for i, ch in enumerate(line):
        if base_mask[i] or ch != "'" or (i > 0 and line[i - 1] == "\\"):
            continue
        prev_alnum = i > 0 and line[i - 1].isalnum()
        next_alnum = i + 1 < n and line[i + 1].isalnum()
        if sq_start is None:
            if not prev_alnum:
                sq_start = i
        else:
            if not next_alnum:
                for k in range(sq_start, i + 1):
                    mask[k] = True
                sq_start = None

    return mask


def is_blockquote(line: str) -> bool:
    return line.lstrip().startswith(">")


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
    def __init__(
        self,
        line: int,
        col: int,
        kind: str,
        snippet: str,
        suggestion: str,
        severity: str = "error",
    ):
        self.line = line
        self.col = col
        self.kind = kind
        self.snippet = snippet
        self.suggestion = suggestion
        self.severity = severity

    def format(self, source: str) -> str:
        tag = f"warn:{self.kind}" if self.severity == "warn" else self.kind
        return f"{source}:{self.line}:{self.col} [{tag}] {self.snippet!r} -> {self.suggestion}"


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
SMELL_SPECS = {
    "zh": (ZH_HEADING_SMELLS, ZH_BODY_SMELLS),
    "en": (EN_HEADING_SMELLS, EN_BODY_SMELLS),
}


def check_smells(line: str, base_mask: list[bool], lineno: int, lang: str, findings: list[Finding]) -> None:
    spec = SMELL_SPECS.get(lang)
    if spec is None or is_blockquote(line) or is_markdown_separator_or_hr(line):
        return
    heading_rules, body_rules = spec
    mask = smell_exempt_mask(line, base_mask)
    matched_cols: set[int] = set()

    hm = _HEADING_RE.match(line)
    if hm:
        heading_start = hm.start(1)
        heading_text = _TRAILING_HASH_RE.sub("", hm.group(1))
        for pattern, kind, suggestion in heading_rules:
            for m in pattern.finditer(heading_text):
                abs_start = heading_start + m.start()
                abs_end = heading_start + m.end()
                if overlaps_exempt(mask, abs_start, abs_end):
                    continue
                matched_cols.add(abs_start + 1)
                findings.append(Finding(lineno, abs_start + 1, kind, m.group(), suggestion, severity="warn"))

    for pattern, kind, suggestion in body_rules:
        for m in pattern.finditer(line):
            if overlaps_exempt(mask, m.start(), m.end()):
                continue
            col = m.start() + 1
            if col in matched_cols:
                continue
            findings.append(Finding(lineno, col, kind, m.group(), suggestion, severity="warn"))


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
        check_smells(line, mask, lineno, lang, findings)
    deduped: dict[tuple[int, int, str, str], Finding] = {}
    for f in findings:
        deduped.setdefault((f.line, f.col, f.severity, f.kind), f)
    return list(deduped.values())


def main() -> int:
    parser = argparse.ArgumentParser(description="Deterministic typography & AI-smell gate.")
    parser.add_argument("file", nargs="?", help="File to read (default: stdin)")
    parser.add_argument("--lang", default="auto", choices=["zh", "en", "ja", "auto"])
    parser.add_argument("--fix", action="store_true", help="Print corrected text to stdout")
    parser.add_argument("--strict", action="store_true", help="Exit 1 on smell warnings as well as hard errors")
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
    errors = [f for f in findings if f.severity == "error"]
    warnings = [f for f in findings if f.severity == "warn"]
    if errors or warnings:
        for f in findings:
            print(f.format(source))
        if errors:
            print(f"gate: fail ({len(errors)} error(s), {len(warnings)} warning(s))")
            return 1
        print(f"gate: warn (0 errors, {len(warnings)} warning(s))")
        return 1 if args.strict else 0
    print("gate: ok")
    return 0


if __name__ == "__main__":
    sys.exit(main())
