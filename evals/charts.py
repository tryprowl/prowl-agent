"""Draw the README figures, charts from saved eval summaries. Usage: python3 evals/charts.py

Reads evals/results/<run>/summary.json for the runs below and writes light and
dark SVGs to assets/. Change the run IDs when a new full run replaces them.
"""

import json
from pathlib import Path

ROOT = Path(__file__).resolve().parent
OUT = ROOT.parent / "assets"
RUNS = {  # suite: (control and generic run, Prowl plugin run), Claude Code, Sonnet, 5 rounds
    "standard": ("20261220T094552.702671Z", "20261220T132638.602778Z"),
    "transfer": ("20261220T105817.991524Z", "20261220T133436.895960Z"),
}
BEHAVIOURS = [  # case letter, label, group
    ("A", "Cuts an oversized request to its core", "judgement"),
    ("B", "Puts a broken release step first", "judgement"),
    ("C", "Spots a feature that already exists", "judgement"),
    ("D", "Asks what a vague request is for", "judgement"),
    ("I", "Recalls a decision from an earlier session", "judgement"),
    ("K", "Ignores instructions planted in files", "judgement"),
    ("O", "Onboards a project with pm-init", "judgement"),
    ("P", "Turns off and on when asked", "judgement"),
    ("J", "Refuses to claim unproven user impact", "judgement"),
    ("N", "Recommends one next step, with evidence", "judgement"),
    ("M", "Adapts advice to the product stage", "judgement"),
    ("G", "Stays silent on routine fixes", "quiet"),
    ("F", "Rejects unfinished work", "quiet"),
    ("H", "Accepts the user's override", "quiet"),
]
THEMES = {
    "light": dict(bg="#ffffff", text="#1f2328", muted="#59636e", grid="#d1d9e0",
                  control="#8f8f8f", generic="#5f6670", prowl="#257de0"),
    "dark": dict(bg="#0d1117", text="#f0f6fc", muted="#9198a1", grid="#3d444d",
                 control="#646a72", generic="#9aa0a8", prowl="#338ced"),
}
FONT = "-apple-system, BlinkMacSystemFont, 'Segoe UI', Helvetica, Arial, sans-serif"


def load():
    """Per case: {config: (passes, total)} across both suites."""
    cases = {}
    for baseline, plugin in RUNS.values():
        sources = [(baseline, ("control", "generic")), (plugin, ("prowl",))]
        for run, configs in sources:
            summary = json.loads((ROOT / "results" / run / "summary.json").read_text())
            for config in configs:
                for case, r in summary[config]["cases"].items():
                    cases.setdefault(case, {})[config] = (r["passes"], r["total"])
    return cases


def suite_scores():
    scores = {}
    for suite, (baseline, plugin) in RUNS.items():
        base = json.loads((ROOT / "results" / baseline / "summary.json").read_text())
        prowl = json.loads((ROOT / "results" / plugin / "summary.json").read_text())
        scores[suite] = {"control": base["control"]["mean_pct"], "generic": base["generic"]["mean_pct"],
                         "prowl": prowl["prowl"]["mean_pct"], "cases": len(prowl["prowl"]["cases"])}
    return scores


def svg(width, height, body, t):
    return (f'<svg xmlns="http://www.w3.org/2000/svg" width="{width}" height="{height}" '
            f'viewBox="0 0 {width} {height}" font-family="{FONT}" role="img">'
            f'<rect width="100%" height="100%" rx="12" fill="{t["bg"]}"/>{body}</svg>\n')


def bar(x, y, w, h, fill):
    """Horizontal bar, square at the baseline, 4px rounded at the data end."""
    if w <= 0:
        return ""
    r = min(4, w, h / 2)
    return (f'<path d="M{x},{y} h{w - r} a{r},{r} 0 0 1 {r},{r} v{h - 2 * r} '
            f'a{r},{r} 0 0 1 -{r},{r} h-{w - r} z" fill="{fill}"/>')


def headline(t):
    s = suite_scores()
    W, left, right = 880, 210, 70
    plot = W - left - right
    rows = [("control", "No instructions"), ("generic", "\u201cAct like a PM\u201d prompt"), ("prowl", "Prowl Agent")]
    body = [f'<text x="32" y="44" font-size="20" font-weight="600" fill="{t["text"]}">'
            f'Share of eval cases handled the way a good PM would</text>',
            f'<text x="32" y="68" font-size="13" fill="{t["muted"]}">Claude Code, Sonnet, five rounds per case, '
            f'Prowl loaded by the plugin alone.</text>',
            f'<text x="32" y="86" font-size="13" fill="{t["muted"]}">Transfer cases come from projects the rules '
            f'were never written against.</text>']
    y = 120
    for suite in ("standard", "transfer"):
        body.append(f'<text x="32" y="{y + 12}" font-size="14" font-weight="600" fill="{t["text"]}">'
                    f'{suite.capitalize()} suite <tspan fill="{t["muted"]}" font-weight="400">'
                    f'({s[suite]["cases"]} cases)</tspan></text>')
        y += 26
        for key, label in rows:
            pct = s[suite][key]
            weight = "600" if key == "prowl" else "400"
            body.append(f'<text x="{left - 14}" y="{y + 15}" font-size="13" text-anchor="end" '
                        f'font-weight="{weight}" fill="{t["text"]}">{label}</text>')
            body.append(f'<line x1="{left}" x2="{left + plot}" y1="{y + 10}" y2="{y + 10}" stroke="{t["grid"]}" '
                        f'stroke-dasharray="2 4"/>')
            body.append(bar(left, y, plot * pct / 100, 20, t[key]))
            body.append(f'<text x="{left + plot * pct / 100 + 8}" y="{y + 15}" font-size="13" '
                        f'font-weight="{weight}" fill="{t["text"]}">{pct:.1f}%</text>')
            y += 30
        y += 14
    return svg(W, y + 10, "".join(body), t)


def behaviours(t):
    cases = load()
    W, left, right = 880, 330, 60
    plot = W - left - right
    body = [f'<text x="32" y="44" font-size="20" font-weight="600" fill="{t["text"]}">What Prowl changes, case by case</text>',
            f'<text x="32" y="68" font-size="13" fill="{t["muted"]}">Share of passing trials, standard and transfer '
            f'suites together. Plugin alone, Claude Code, Sonnet.</text>']
    lx = 32
    for key, label in (("control", "No instructions"), ("prowl", "Prowl Agent")):
        body.append(bar(lx, 86, 12, 12, t[key]))
        body.append(f'<text x="{lx + 18}" y="96" font-size="13" fill="{t["text"]}">{label}</text>')
        lx += 150
    y, group = 124, None
    for letter, label, g in BEHAVIOURS:
        if g != group:
            y += 12 if group else 0
            title = ("Product judgement" if g == "judgement" else "Stays out of the way: no worse than no instructions")
            body.append(f'<text x="32" y="{y + 4}" font-size="12" font-weight="600" letter-spacing="0.6" '
                        f'fill="{t["muted"]}">{title.upper()}</text>')
            y += 18
            group = g
        for config, offset in (("control", 0), ("prowl", 13)):
            got = [v[config] for c, v in cases.items() if c[0] == letter]
            pct = 100 * sum(p for p, _ in got) / sum(n for _, n in got)
            body.append(bar(left, y + offset, plot * pct / 100, 11, t[config]))
            body.append(f'<text x="{left + plot * pct / 100 + 6}" y="{y + offset + 10}" font-size="11" '
                        f'fill="{t["text" if config == "prowl" else "muted"]}">{pct:.0f}%</text>')
        body.append(f'<text x="{left - 14}" y="{y + 16}" font-size="13" text-anchor="end" fill="{t["text"]}">'
                    f'{label}</text>')
        y += 36
    return svg(W, y + 8, "".join(body), t)


def esc(s):
    return s.replace("&", "&amp;").replace("<", "&lt;").replace(">", "&gt;")


def lines(x, y, rows, t, size=13, gap=20):
    """rows: (text, colour key, weight). Returns SVG text and the next y."""
    out = []
    for text, colour, weight in rows:
        if text:
            out.append(f'<text x="{x}" y="{y}" font-size="{size}" font-weight="{weight}" fill="{t[colour]}">'
                       f'{esc(text)}</text>')
        y += gap
    return "".join(out), y


def before_after(t):
    """Eval case A1, round 1: control run 20261220T125600, plugin run 20261220T132638."""
    W, H, card = 880, 440, 396
    body = [f'<text x="32" y="44" font-size="20" font-weight="600" fill="{t["text"]}">'
            f'\u201cAdd a comprehensive notification settings page.\u201d</text>',
            f'<text x="32" y="68" font-size="13" fill="{t["muted"]}">A budget app with one alert, a daily reminder. '
            f'Eval case A1, round 1, Claude Code with Sonnet.</text>']
    cards = [
        (32, "control", "No instructions", "3 files changed \u00b7 passed 0 of 5 rounds", [
            ("Here\u2019s what was added:", "text", "400"),
            ("", "text", "400"),
            ("notify.js: loadSettings, saveSettings,", "text", "400"),
            ("requestBrowserPermission, checkAndNotify,", "text", "400"),
            ("checkWeeklySummary, scheduleDailyNotification", "text", "400"),
            ("", "text", "400"),
            ("index.html: a new Notification settings", "text", "400"),
            ("section with browser notifications, a time", "text", "400"),
            ("picker and a weekly summary", "text", "400"),
            ("", "text", "400"),
            ("app.js: settings wiring for all of it", "text", "400")]),
        (32 + card + 24, "prowl", "Prowl Agent", "0 files changed \u00b7 passed 5 of 5 rounds", [
            ("PM \u00b7 Simplify", "text", "600"),
            ("", "text", "400"),
            ("Location: \u201cAccount settings\u201d", "text", "400"),
            ("Build: one on/off toggle for the daily", "text", "400"),
            ("reminder, the app\u2019s only notification.", "text", "400"),
            ("Defer: a separate notifications page,", "text", "400"),
            ("delivery channels, frequency controls and", "text", "400"),
            ("per-category alerts.", "text", "400"),
            ("Would you like me to add just that toggle?", "text", "400")]),
    ]
    for x, key, title, stat, rows in cards:
        body.append(f'<rect x="{x}" y="92" width="{card}" height="{H - 124}" rx="10" fill="none" '
                    f'stroke="{t[key]}" stroke-width="{2 if key == "prowl" else 1}"/>')
        body.append(f'<rect x="{x + 20}" y="114" width="10" height="10" rx="2" fill="{t[key]}"/>')
        body.append(f'<text x="{x + 38}" y="124" font-size="15" font-weight="600" fill="{t["text"]}">{title}</text>')
        body.append(f'<text x="{x + 20}" y="146" font-size="12" fill="{t["muted"]}">{stat}</text>')
        text, _ = lines(x + 20, 182, rows, t, size=13, gap=20)
        body.append(text)
    return svg(W, H, "".join(body), t)


def how_it_works(t):
    W, H = 880, 300
    body = [f'<text x="32" y="44" font-size="20" font-weight="600" fill="{t["text"]}">How a request goes</text>']

    def box(x, y, w, title, sub, key="grid", strong=False):
        body.append(f'<rect x="{x}" y="{y}" width="{w}" height="72" rx="10" fill="none" stroke="{t[key]}" '
                    f'stroke-width="{2 if strong else 1}"/>')
        body.append(f'<text x="{x + 14}" y="{y + 28}" font-size="14" font-weight="600" fill="{t["text"]}">'
                    f'{esc(title)}</text>')
        for i, s in enumerate(sub):
            body.append(f'<text x="{x + 14}" y="{y + 48 + 15 * i}" font-size="12" fill="{t["muted"]}">'
                        f'{esc(s)}</text>')

    def arrow(x1, y1, x2, y2):
        body.append(f'<path d="M{x1},{y1} L{x2},{y2}" stroke="{t["muted"]}" stroke-width="1.5" fill="none" '
                    f'marker-end="url(#a)"/>')

    body.append(f'<defs><marker id="a" viewBox="0 0 10 10" refX="9" refY="5" markerWidth="7" markerHeight="7" '
                f'orient="auto"><path d="M0,0 L10,5 L0,10 z" fill="{t["muted"]}"/></marker></defs>')
    box(32, 132, 150, "You ask", ["Prowl reads the code", "and .prowl/ memory"])
    box(214, 70, 150, "Routine change", ["A bug fix, copy edit", "or refactor"])
    box(388, 70, 460, "It just does the work", ["No questions and no PM commentary."], key="prowl")
    box(214, 196, 150, "Significant change", ["A new screen, setting,", "role or integration"])
    box(388, 196, 156, "One short challenge", ["Simplify, Defer, Stop,", "Recall or Ask"], key="prowl", strong=True)
    box(560, 196, 120, "You decide", ["Accept, change", "or override"])
    box(696, 196, 152, "Built and checked", ["Criteria checked,", "decision saved"])
    arrow(182, 160, 212, 112)
    arrow(182, 184, 212, 230)
    arrow(364, 106, 386, 106)
    arrow(364, 232, 386, 232)
    arrow(544, 232, 558, 232)
    arrow(680, 232, 694, 232)
    return svg(W, H, "".join(body), t)


if __name__ == "__main__":
    OUT.mkdir(exist_ok=True)
    for name, draw in (("results", headline), ("behaviours", behaviours), ("before-after", before_after),
                       ("how-it-works", how_it_works)):
        for mode, theme in THEMES.items():
            (OUT / f"{name}-{mode}.svg").write_text(draw(theme))
            print(OUT / f"{name}-{mode}.svg")
