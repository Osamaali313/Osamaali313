#!/usr/bin/env python3
"""
Generate the data-driven profile visuals (stats strip, language bar and the
contribution heatmap) as standalone, themed, CSS-animated SVGs.

Reads the GitHub GraphQL API with GH_TOKEN / GITHUB_TOKEN and writes, for each
theme in .github/visuals/themes.json:

    <out>/<theme>/stats.svg
    <out>/<theme>/langs.svg
    <out>/<theme>/heatmap.svg

Only the Python standard library is used. Motion is plain CSS keyframes, so it
stops under prefers-reduced-motion and nothing depends on scripts or SMIL.

Usage:
    GH_TOKEN=<token> python generate_assets.py [--out assets]
"""
from __future__ import annotations

import argparse
import json
import math
import os
import sys
import urllib.request
from datetime import date, datetime
from html import escape
from pathlib import Path

USERNAME = "Osamaali313"
LANG_EXCLUDE = {"Jupyter Notebook"}
TOP_N_LANGS = 6
THEME_FILE = Path(__file__).resolve().parent.parent / "visuals" / "themes.json"

GRAPHQL = """
query($login: String!) {
  user(login: $login) {
    repositories(first: 100, ownerAffiliations: OWNER, isFork: false) {
      nodes {
        stargazerCount
        languages(first: 10, orderBy: {field: SIZE, direction: DESC}) {
          edges { size node { name } }
        }
      }
    }
    contributionsCollection {
      totalCommitContributions
      contributionCalendar {
        totalContributions
        weeks { contributionDays { contributionCount date weekday } }
      }
    }
    pullRequests { totalCount }
    issues { totalCount }
    repositoriesContributedTo(
      contributionTypes: [COMMIT, PULL_REQUEST, ISSUE, REPOSITORY]
    ) { totalCount }
  }
}
"""


# --- data ------------------------------------------------------------------
def fetch(token: str) -> dict:
    body = json.dumps({"query": GRAPHQL, "variables": {"login": USERNAME}}).encode()
    req = urllib.request.Request(
        "https://api.github.com/graphql",
        data=body,
        headers={
            "Authorization": f"bearer {token}",
            "Content-Type": "application/json",
            "User-Agent": f"{USERNAME}-profile-assets",
        },
    )
    with urllib.request.urlopen(req, timeout=30) as resp:
        payload = json.load(resp)
    if "errors" in payload:
        raise SystemExit(f"GraphQL error: {payload['errors']}")
    return payload["data"]["user"]


def aggregate(user: dict) -> dict:
    repos = user["repositories"]["nodes"]
    lang_bytes: dict[str, float] = {}
    for r in repos:
        for edge in r["languages"]["edges"]:
            name = edge["node"]["name"]
            if name not in LANG_EXCLUDE:
                lang_bytes[name] = lang_bytes.get(name, 0) + edge["size"]
    ranked = sorted(lang_bytes.items(), key=lambda kv: kv[1], reverse=True)[:TOP_N_LANGS]
    total = sum(v for _, v in ranked) or 1
    cc = user["contributionsCollection"]
    return {
        "stars": sum(r["stargazerCount"] for r in repos),
        "commits": cc["totalCommitContributions"],
        "prs": user["pullRequests"]["totalCount"],
        "issues": user["issues"]["totalCount"],
        "contrib": user["repositoriesContributedTo"]["totalCount"],
        "langs": [{"name": n, "pct": v / total * 100} for n, v in ranked],
        "weeks": cc["contributionCalendar"]["weeks"],
        "total": cc["contributionCalendar"]["totalContributions"],
    }


# --- shared svg plumbing -----------------------------------------------------
def load_themes() -> tuple[dict, dict]:
    cfg = json.loads(THEME_FILE.read_text(encoding="utf-8"))
    return cfg["themes"], cfg["fonts"]



LOGO_FILE = Path(__file__).resolve().parent.parent / "visuals" / "logos.json"
LANG_LOGO = {"Python": "python", "JavaScript": "javascript", "TypeScript": "typescript",
             "Rust": "rust", "Go": "go", "HTML": "html5", "CSS": "css"}


def load_logos() -> dict:
    return json.loads(LOGO_FILE.read_text(encoding="utf-8"))


def _lum(hex_color: str) -> float:
    h = hex_color.lstrip("#")[:6]
    ch = [int(h[i:i + 2], 16) / 255 for i in (0, 2, 4)]
    ch = [c / 12.92 if c <= 0.03928 else ((c + 0.055) / 1.055) ** 2.4 for c in ch]
    return 0.2126 * ch[0] + 0.7152 * ch[1] + 0.0722 * ch[2]


def contrast(a: str, b: str) -> float:
    la, lb = sorted((_lum(a), _lum(b)), reverse=True)
    return (la + 0.05) / (lb + 0.05)


def logo(logos: dict, slug: str, x: float, y: float, size: float, bg: str, theme: dict) -> str:
    """Official brand mark in its brand colour, or the theme's text colour if it would not read on bg."""
    ic = logos[slug]
    fill = f"#{ic['hex']}" if contrast(f"#{ic['hex']}", bg) >= 3 else theme["text-1"]
    return (f'<g transform="translate({x:.1f} {y:.1f}) scale({size / 24:.4f})">'
            f'<title>{escape(ic["title"])}</title><path fill="{fill}" d="{ic["path"]}"/></g>')


def root_vars(theme: dict, fonts: dict) -> str:
    items = {**theme, **fonts}
    return ":root{" + ";".join(f"--{k}:{v}" for k, v in items.items()) + "}"


BASE_CSS = """
.frame{fill:var(--panel)}
.edge{fill:none;stroke:var(--border);stroke-width:1}
.h{font:700 18px var(--font-display);fill:var(--text-1)}
.cap{font:400 11px var(--font-mono);fill:var(--text-3)}
.mo{font:600 10px var(--font-mono);letter-spacing:.1em;fill:var(--text-3)}
.sl{font:700 10px var(--font-mono);letter-spacing:.14em;fill:var(--text-3)}
.sv{font:800 24px var(--font-display);letter-spacing:-.01em;fill:var(--text-1)}
.live{fill:var(--lime);animation:blink 1.6s steps(1) infinite}
@keyframes blink{0%,49%{opacity:1}50%,100%{opacity:.25}}
@keyframes rise{from{opacity:0;transform:translateY(10px)}}
@keyframes pop{from{opacity:0;transform:scale(.3)}}
.r{animation:rise .7s cubic-bezier(.22,1,.36,1) backwards}
@media (prefers-reduced-motion:reduce){*{animation:none!important}.beam,.pkt,.shine{display:none}}
"""


def wrap(width: int, height: int, title: str, desc: str, css: str, defs: str, body: str,
         theme: dict, fonts: dict) -> str:
    return (
        f'<svg xmlns="http://www.w3.org/2000/svg" width="{width}" height="{height}" '
        f'viewBox="0 0 {width} {height}" role="img" aria-label="{escape(title)}">'
        f"<title>{escape(title)}</title><desc>{escape(desc)}</desc>"
        f"<style>{root_vars(theme, fonts)}{BASE_CSS}{css}</style>"
        f"<defs>{defs}</defs>"
        f'<rect class="frame" rx="16" width="{width}" height="{height}"/>'
        f"{body}"
        f'<rect class="edge" rx="16" x=".5" y=".5" width="{width - 1}" height="{height - 1}"/>'
        "</svg>"
    )


def fmt(n: int) -> str:
    return f"{n:,}"


# --- stats strip -------------------------------------------------------------
def stats_svg(d: dict, theme: dict, fonts: dict) -> str:
    W, H = 1200, 128
    tiles = [
        ("STARS EARNED", fmt(d["stars"]), "lime"),
        ("COMMITS / 12 MO", fmt(d["commits"]), "cyan"),
        ("PULL REQUESTS", fmt(d["prs"]), "lime"),
        ("ISSUES OPENED", fmt(d["issues"]), "coral"),
        ("REPOS CONTRIBUTED TO", fmt(d["contrib"]), "cyan"),
    ]
    tw = (W - 48 - 4 * 16) / 5
    css = (
        ".tile{fill:var(--panel-2)}"
        ".tv{font:800 34px var(--font-display);letter-spacing:-.02em;fill:var(--text-1)}"
        ".tk{font:700 10px var(--font-mono);letter-spacing:.14em;fill:var(--text-3)}"
        ".acc{transform-box:fill-box;transform-origin:left;animation:grow 1s cubic-bezier(.22,1,.36,1) backwards}"
        "@keyframes grow{from{transform:scaleX(0)}}"
        ".shine{fill:url(#sh);animation:shine 6s linear 2s infinite}"
        "@keyframes shine{from{transform:translateX(-240px)}to{transform:translateX(1440px)}}"
    )
    defs = (
        '<linearGradient id="sh" x1="0" x2="1"><stop offset="0" stop-color="#fff" stop-opacity="0"/>'
        '<stop offset=".5" stop-color="#fff" stop-opacity=".07"/><stop offset="1" stop-color="#fff" stop-opacity="0"/></linearGradient>'
        '<clipPath id="fc"><rect width="1200" height="128" rx="16"/></clipPath>'
    )
    body = ['<g clip-path="url(#fc)"><rect class="shine" x="0" y="0" width="240" height="128"/></g>']
    for i, (k, v, c) in enumerate(tiles):
        x = 24 + i * (tw + 16)
        delay = f"{i * 0.12:.2f}s"
        body.append(
            f'<g class="r" style="animation-delay:{delay}">'
            f'<rect class="tile" rx="12" x="{x:.1f}" y="20" width="{tw:.1f}" height="88"/>'
            f'<rect class="acc" x="{x + 18:.1f}" y="36" width="28" height="3" rx="1.5" '
            f'style="fill:var(--{c});animation-delay:{delay}"/>'
            f'<text class="tk" x="{x + 18:.1f}" y="62">{k}</text>'
            f'<text class="tv" x="{x + 18:.1f}" y="94">{v}</text></g>'
        )
    return wrap(
        W, H, f"GitHub statistics for {USERNAME}",
        "Stars earned, commits in the last twelve months, pull requests, issues and repositories contributed to.",
        css, defs, "".join(body), theme, fonts,
    )


# --- language bar ------------------------------------------------------------
def langs_svg(d: dict, theme: dict, fonts: dict) -> str:
    langs = d["langs"]
    logos = load_logos()
    W, H = 1200, 290
    BX, BY, BW = 24, 62, 1152
    swatch = [("lime", 1), ("cyan", 1), ("coral", 1), ("lime", .55), ("cyan", .55), ("coral", .55)]
    css = (
        ".lv{font:600 13px var(--font-mono);fill:var(--text-1)}"
        ".lp{font:400 13px var(--font-mono);fill:var(--text-3)}"
        ".tile{fill:var(--panel-2)}"
        ".tn{font:600 10px var(--font-mono);letter-spacing:.04em;fill:var(--text-3)}"
        ".grow{transform-box:fill-box;transform-origin:left;animation:grow 1.4s cubic-bezier(.22,1,.36,1) .3s backwards}"
        "@keyframes grow{from{transform:scaleX(0)}}"
        ".shine{fill:url(#sh);animation:shine 5s linear 2s infinite}"
        "@keyframes shine{from{transform:translateX(-120px)}to{transform:translateX(1272px)}}"
        ".lg{transform-box:fill-box;transform-origin:center;animation:pop .5s cubic-bezier(.22,1,.36,1) backwards}"
    )
    defs = (
        '<linearGradient id="sh" x1="0" x2="1"><stop offset="0" stop-color="#fff" stop-opacity="0"/>'
        '<stop offset=".5" stop-color="#fff" stop-opacity=".35"/><stop offset="1" stop-color="#fff" stop-opacity="0"/></linearGradient>'
        f'<clipPath id="bc"><rect x="{BX}" y="{BY}" width="{BW}" height="14" rx="7"/></clipPath>'
    )
    body = [
        '<circle class="live" cx="48" cy="34" r="4"/>'
        '<text class="h r" x="62" y="40">Most used languages</text>'
        f'<text class="cap" x="{W - 24}" y="40" text-anchor="end">BY CODE SIZE · NOTEBOOKS EXCLUDED</text>',
        f'<rect x="{BX}" y="{BY}" width="{BW}" height="14" rx="7" style="fill:var(--panel-2)"/>',
        '<g clip-path="url(#bc)"><g class="grow">',
    ]
    off = 0.0
    for i, lang in enumerate(langs):
        w = BW * lang["pct"] / 100
        c, o = swatch[i % len(swatch)]
        gap = 2 if i < len(langs) - 1 else 0
        body.append(
            f'<rect x="{BX + off:.2f}" y="{BY}" width="{max(w - gap, 0):.2f}" height="14" '
            f'style="fill:var(--{c});opacity:{o}"/>'
        )
        off += w
    body.append(f'</g><rect class="shine" x="{BX}" y="{BY}" width="120" height="14"/></g>')

    cols = 3
    cw = BW / cols
    for i, lang in enumerate(langs):
        c, o = swatch[i % len(swatch)]
        x = BX + (i % cols) * cw
        y = 112 + (i // cols) * 28
        slug = LANG_LOGO.get(lang["name"])
        mark = logo(logos, slug, x + 20, y - 14, 16, theme["panel"], theme) if slug else ""
        tx = x + (44 if slug else 22)
        body.append(
            f'<g class="r" style="animation-delay:{0.5 + i * 0.08:.2f}s">'
            f'<circle cx="{x + 7:.1f}" cy="{y - 4}" r="5" style="fill:var(--{c});opacity:{o}"/>'
            f'{mark}<text class="lv" x="{tx:.1f}" y="{y}">{escape(lang["name"])}</text>'
            f'<text class="lp" x="{x + cw - 32:.1f}" y="{y}" text-anchor="end">{lang["pct"]:.1f}%</text></g>'
        )

    # toolkit strip: official marks for the languages and frameworks used day to day
    body.append(f'<path d="M{BX} 176H{W - BX}" style="stroke:var(--border);stroke-width:1"/>')
    body.append(f'<text class="sl" x="{BX}" y="200">TOOLKIT</text>')
    toolkit = [("python", "Python"), ("typescript", "TypeScript"), ("javascript", "JavaScript"),
               ("rust", "Rust"), ("go", "Go"), ("nextdotjs", "Next.js"), ("nodedotjs", "Node.js"),
               ("react", "React"), ("fastapi", "FastAPI"), ("postgresql", "PostgreSQL"),
               ("docker", "Docker"), ("pytorch", "PyTorch")]
    pitch = BW / len(toolkit)
    for i, (slug, label) in enumerate(toolkit):
        x = BX + i * pitch
        cx = x + (pitch - 8) / 2
        body.append(
            f'<g class="lg" style="animation-delay:{0.6 + i * 0.06:.2f}s">'
            f'<rect class="tile" rx="10" x="{x:.1f}" y="212" width="{pitch - 8:.1f}" height="58"/>'
            f'{logo(logos, slug, cx - 11, 221, 22, theme["panel-2"], theme)}'
            f'<text class="tn" x="{cx:.1f}" y="258" text-anchor="middle">{label}</text></g>'
        )
    return wrap(
        W, H, f"Most used languages by {USERNAME}",
        "Stacked bar of the six most used languages by code size across owned repositories, notebooks excluded, "
        "and a strip of official logos for Python, TypeScript, JavaScript, Rust, Go, Next.js, Node.js, React, FastAPI, PostgreSQL, Docker and PyTorch.",
        css, defs, "".join(body), theme, fonts,
    )


# --- contribution heatmap ----------------------------------------------------
def levels(counts: list[int]) -> list[int]:
    """Map daily counts to 0-4 by quartiles of the non-zero days."""
    nz = sorted(c for c in counts if c > 0)
    if not nz:
        return [0] * len(counts)
    q = [nz[min(len(nz) - 1, int(len(nz) * f))] for f in (0.25, 0.5, 0.75)]
    out = []
    for c in counts:
        out.append(0 if c <= 0 else 1 if c <= q[0] else 2 if c <= q[1] else 3 if c <= q[2] else 4)
    return out


def heatmap_svg(d: dict, theme: dict, fonts: dict) -> str:
    weeks = d["weeks"]
    cols = len(weeks)
    W, H = 1200, 300
    X0, Y0 = 72, 88
    P = min(18.0, 960.0 / cols)
    S = P - 4
    span = cols * P  # width the beam travels across

    grid = [[None] * 7 for _ in range(cols)]
    flat: list[tuple[int, int, int, str]] = []
    for c, wk in enumerate(weeks):
        for day in wk["contributionDays"]:
            r = day["weekday"]
            grid[c][r] = day
            flat.append((c, r, day["contributionCount"], day["date"]))
    lv_flat = levels([f[2] for f in flat])
    lv: dict[tuple[int, int], int] = {(f[0], f[1]): lv_flat[i] for i, f in enumerate(flat)}

    # chronological streaks
    chrono = sorted(flat, key=lambda f: f[3])
    best = run = 0
    for _, _, cnt, _ in chrono:
        run = run + 1 if cnt > 0 else 0
        best = max(best, run)
    active = sum(1 for f in flat if f[2] > 0)

    css = (
        ".c0{fill:var(--border);transform-box:fill-box;transform-origin:center;animation:pop .45s cubic-bezier(.22,1,.36,1) backwards}"
        ".cell{transform-box:fill-box;transform-origin:center;fill:var(--lime)}"
        ".l1{opacity:.3;animation:pop .45s cubic-bezier(.22,1,.36,1) backwards,g1 8s linear infinite}"
        ".l2{opacity:.55;animation:pop .45s cubic-bezier(.22,1,.36,1) backwards,g2 8s linear infinite}"
        ".l3{opacity:.8;animation:pop .45s cubic-bezier(.22,1,.36,1) backwards,g3 8s linear infinite}"
        ".l4{opacity:1;animation:pop .45s cubic-bezier(.22,1,.36,1) backwards,g4 8s linear infinite}"
        ".beam{fill:url(#bm);animation:sweep 8s linear 1.6s infinite}"
        ".path{fill:none;stroke:var(--cyan);stroke-width:1.2;stroke-dasharray:3 5;opacity:.55;stroke-linejoin:round;stroke-linecap:round}"
        ".pkt{fill:none;stroke:var(--cyan);stroke-width:5;stroke-linecap:round;stroke-linejoin:round;"
        "stroke-dasharray:2.5 97.5;filter:url(#gl);animation:go 10s linear 2s infinite}"
        ".pt{fill:var(--cyan)}"
        ".ping{fill:none;stroke:var(--cyan);stroke-width:1.5;opacity:0;transform-box:fill-box;transform-origin:center;animation:ping 10s linear infinite}"
        "@keyframes g1{0%,5%{opacity:1;transform:scale(1.35)}38%,100%{opacity:.3;transform:scale(1)}}"
        "@keyframes g2{0%,5%{opacity:1;transform:scale(1.35)}38%,100%{opacity:.55;transform:scale(1)}}"
        "@keyframes g3{0%,5%{opacity:1;transform:scale(1.4)}38%,100%{opacity:.8;transform:scale(1)}}"
        "@keyframes g4{0%,5%{fill:var(--text-1);transform:scale(1.55)}38%,100%{fill:var(--lime);transform:scale(1)}}"
        f"@keyframes sweep{{from{{transform:translateX(0)}}to{{transform:translateX({span:.0f}px)}}}}"
        "@keyframes go{to{stroke-dashoffset:-100}}"
        "@keyframes ping{0%{opacity:.95;transform:scale(.5)}7%{opacity:0;transform:scale(2.4)}100%{opacity:0}}"
    )
    gx0, gy0, gw, gh = X0 - 8, Y0 - 8, span + 16, 7 * P + 8
    defs = (
        '<linearGradient id="bm" x1="0" x2="1"><stop offset="0" style="stop-color:var(--lime);stop-opacity:0"/>'
        '<stop offset="1" style="stop-color:var(--lime);stop-opacity:.4"/></linearGradient>'
        '<filter id="gl" x="-100%" y="-100%" width="300%" height="300%"><feGaussianBlur stdDeviation="3" result="b"/>'
        '<feMerge><feMergeNode in="b"/><feMergeNode in="SourceGraphic"/></feMerge></filter>'
        f'<clipPath id="gc"><rect x="{gx0}" y="{gy0}" width="{gw:.0f}" height="{gh:.0f}"/></clipPath>'
    )

    body = [
        '<circle class="live" cx="48" cy="38" r="4"/>',
        '<text class="h r" x="62" y="44">Contribution signal</text>',
        f'<text class="cap" x="{W - 48}" y="44" text-anchor="end">LAST 12 MONTHS · UPDATED {date.today():%Y-%m-%d}</text>',
    ]

    # month labels: first column whose week contains the 1st-7th of a new month
    seen = None
    for c, wk in enumerate(weeks):
        first = wk["contributionDays"][0]["date"]
        m = int(first[5:7])
        if m != seen and c <= cols - 3:
            seen = m
            name = datetime.strptime(first, "%Y-%m-%d").strftime("%b")
            body.append(f'<text class="mo" x="{X0 + c * P:.1f}" y="76">{name}</text>')
    for label, row in (("Mon", 1), ("Wed", 3), ("Fri", 5)):
        body.append(f'<text class="mo" x="44" y="{Y0 + row * P + 11:.1f}" text-anchor="end">{label}</text>')

    peaks = []
    for c in range(cols):
        for r in range(7):
            day = grid[c][r]
            if day is None:
                continue
            L = lv[(c, r)]
            cx, cy = X0 + c * P, Y0 + r * P
            de = f"{c * 0.02 + r * 0.01:.3f}"
            if L:
                gd = f"{1.6 + (c * P + S / 2) / span * 8:.3f}"
                body.append(
                    f'<rect class="cell l{L}" rx="4" x="{cx:.1f}" y="{cy:.1f}" width="{S:.1f}" height="{S:.1f}" '
                    f'style="animation-delay:{de}s,{gd}s"><title>{day["date"]}: {day["contributionCount"]}</title></rect>'
                )
                if L >= 3:
                    peaks.append((c, r, L))
            else:
                body.append(
                    f'<rect class="c0" rx="4" x="{cx:.1f}" y="{cy:.1f}" width="{S:.1f}" height="{S:.1f}" '
                    f'style="animation-delay:{de}s"/>'
                )

    body.append(f'<g clip-path="url(#gc)"><rect class="beam" x="{X0 - 18}" y="{Y0 - 8}" width="90" height="{gh:.0f}"/></g>')

    # agent path through spaced peak days
    peaks.sort(key=lambda p: (p[0], -p[2]))
    chosen, last_c = [], -9
    for p in peaks:
        if p[0] - last_c >= 5 and len(chosen) < 9:
            chosen.append(p)
            last_c = p[0]
    if len(chosen) >= 2:
        pts = [(X0 + c * P + S / 2, Y0 + r * P + S / 2) for c, r, _ in chosen]
        cum, tl = [0.0], 0.0
        for a, b in zip(pts, pts[1:]):
            tl += math.hypot(b[0] - a[0], b[1] - a[1])
            cum.append(tl)
        dpath = "M" + "L".join(f"{x:.1f} {y:.1f}" for x, y in pts)
        body.append(f'<path class="path" d="{dpath}"/><path class="pkt" d="{dpath}" pathLength="100"/>')
        for (x, y), cu in zip(pts, cum):
            body.append(
                f'<circle class="pt" cx="{x:.1f}" cy="{y:.1f}" r="2.6"/>'
                f'<circle class="ping" cx="{x:.1f}" cy="{y:.1f}" r="10" style="animation-delay:{2 + cu / tl * 10:.2f}s"/>'
            )

    # legend
    body.append(f'<text class="mo" x="{X0}" y="248">LESS</text>')
    for i, cls in enumerate(["c0", "cell l1", "cell l2", "cell l3", "cell l4"]):
        body.append(
            f'<rect class="{cls}" rx="4" x="{X0 + 40 + i * 20}" y="238" width="12" height="12" style="animation:none"/>'
        )
    body.append(f'<text class="mo" x="{X0 + 148}" y="248">MORE</text>')
    body.append(
        f'<circle class="pt" cx="{X0 + 232}" cy="244" r="3"/>'
        f'<text class="mo" x="{X0 + 244}" y="248">AGENT PATH ACROSS PEAK DAYS</text>'
    )

    # numbers
    body.append(
        '<g class="r" style="animation-delay:.9s">'
        '<text class="sl" x="1056" y="100">TOTAL</text>'
        f'<text class="sv" x="1056" y="128">{fmt(d["total"])}</text>'
        '<text class="sl" x="1056" y="160">LONGEST STREAK</text>'
        f'<text class="sv" x="1056" y="188">{best} days</text>'
        '<text class="sl" x="1056" y="214">ACTIVE DAYS</text>'
        f'<text class="sv" x="1056" y="242">{active}</text></g>'
    )
    body.append(
        f'<text class="cap" x="48" y="276">Generated from the GitHub contribution calendar by a scheduled Action. '
        f'The beam scans the grid; the path links the busiest days.</text>'
    )
    return wrap(
        W, H, f"Contribution heatmap for {USERNAME}",
        f"{d['total']} contributions over the last twelve months, longest streak {best} days, {active} active days.",
        css, defs, "".join(body), theme, fonts,
    )


# --- main --------------------------------------------------------------------
def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--out", default="assets")
    args = ap.parse_args()

    token = os.environ.get("GH_TOKEN") or os.environ.get("GITHUB_TOKEN")
    if not token:
        print("error: set GH_TOKEN or GITHUB_TOKEN", file=sys.stderr)
        return 1

    data = aggregate(fetch(token))
    themes, fonts = load_themes()
    out = Path(args.out)
    for name, theme in themes.items():
        folder = out / name
        folder.mkdir(parents=True, exist_ok=True)
        for fn, build in (("stats.svg", stats_svg), ("langs.svg", langs_svg), ("heatmap.svg", heatmap_svg)):
            (folder / fn).write_text(build(data, theme, fonts), encoding="utf-8")
        print("wrote", folder / "stats.svg", folder / "langs.svg", folder / "heatmap.svg")
    summary = {k: v for k, v in data.items() if k != "weeks"}
    print("data:", json.dumps(summary, indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
