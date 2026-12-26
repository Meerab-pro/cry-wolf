"""
website.py - keeps the site folder up to date with the model.

It writes: site/data.js, site/charts/, site/report.html and site/code.html.
The other site files (index.html, style.css, model.js, app.js) are written by hand.
"""
import base64
import html
import json
import re
import shutil
from pathlib import Path

import numpy as np

import settings
from cry_wolf import model

ROOT = Path(__file__).resolve().parent.parent
SITE = ROOT / "site"


def pack_events(chances, floods):
    """One small number per event: 2 x (how many thresholds would warn) + (1 if it floods)."""
    if len(settings.THRESHOLDS) > 127:
        raise ValueError("The website can hold at most 127 thresholds.")
    would_warn = np.searchsorted(np.array(settings.THRESHOLDS, float), chances, side="right")
    return base64.b64encode((2 * would_warn + floods).astype(np.uint8).tobytes()).decode()


def write_data(best):
    params = model.get_params()
    data = {
        "settings": {**params, "EVENTS": settings.EVENTS},
        "thresholds": settings.THRESHOLDS,
        "best": float(best),
        "simple": params["COST_ACT"] / params["COST_FLOOD"],
        "events": pack_events(*model.make_events(params)),
    }
    (SITE / "data.js").write_text(
        "// Made by run_all.py. Don't edit: change settings.py and run it again.\n"
        f"var CRY_WOLF_DATA = {json.dumps(data)};\n"
        'if (typeof module !== "undefined") module.exports = CRY_WOLF_DATA;\n', encoding="utf-8")


def _inline(text):
    """Bold, italics, code, pictures and links inside one line of the report."""
    codes = []

    def keep(match):
        codes.append(html.escape(match[1]))
        return f"\0{len(codes) - 1}\0"

    text = html.escape(re.sub(r"`([^`]*)`", keep, text), quote=False)
    text = re.sub(r"!\[(.*?)\]\((.*?)\)", r'<img src="\2" alt="\1">', text)
    text = re.sub(r"\*\*(.+?)\*\*", r"<strong>\1</strong>", text)
    text = re.sub(r"\*(.+?)\*", r"<em>\1</em>", text)
    text = re.sub(r"(?<![\"=])(https://\S+)", r'<a href="\1">\1</a>', text)
    return re.sub("\0(\\d+)\0", lambda m: f"<code>{codes[int(m[1])]}</code>", text)


def markdown_to_html(text):
    """Only the kinds of Markdown that report.md uses."""
    lines, out, i = text.split("\n"), [], 0
    item = re.compile(r"^(- |\d+\. )")
    while i < len(lines):
        line = lines[i]
        if line.startswith("|"):
            rows = []
            while i < len(lines) and lines[i].startswith("|"):
                rows.append([_inline(c.strip()) for c in lines[i].strip().strip("|").split("|")])
                i += 1
            head = "".join(f'<th scope="col">{c}</th>' for c in rows[0])
            body = "".join("<tr>" + "".join(f"<td>{c}</td>" for c in r) + "</tr>" for r in rows[2:])
            out.append(f'<div class="table"><table><thead><tr>{head}</tr></thead><tbody>{body}</tbody></table></div>')
            continue
        if item.match(line):
            tag, items = ("ul" if line.startswith("-") else "ol"), []
            while i < len(lines) and item.match(lines[i]):
                items.append(f"<li>{_inline(item.sub('', lines[i]))}</li>")
                i += 1
            out.append(f"<{tag}>{''.join(items)}</{tag}>")
            continue
        if line.startswith("#"):
            level = len(line) - len(line.lstrip("#"))
            out.append(f"<h{level}>{_inline(line[level:].strip())}</h{level}>")
        elif line.startswith("> "):
            out.append(f"<blockquote>{_inline(line[2:])}</blockquote>")
        elif line.strip():
            out.append(f"<p>{_inline(line)}</p>")
        i += 1
    return "\n".join(out)


def _page(title, kind, body):
    return f"""<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>{title}</title>
<link rel="icon" href="data:,">
<link rel="stylesheet" href="style.css">
</head>
<body>
<main class="report {kind}">
<p class="no-print"><a href="index.html">Back to the website</a></p>
{body}
</main>
</body>
</html>
"""


def write_report_page():
    body = markdown_to_html((ROOT / "report.md").read_text(encoding="utf-8"))
    (SITE / "report.html").write_text(_page("Cry Wolf: the full report", "", body), encoding="utf-8")


def write_code_page():
    """Every code file on one page. Survey answers are never shown."""
    names = ["settings.py", "cry_wolf/model.py", "run_all.py", "test_site.py"]
    names += [f"cry_wolf/{f.name}" for f in sorted((ROOT / "cry_wolf").glob("*.py"))
              if f.name not in ("model.py", "__init__.py")]
    names += ["site/model.js", "site/app.js"]
    parts = ["<h1>The code</h1>",
             "<p>Start with <code>settings.py</code> (every assumption) and <code>cry_wolf/model.py</code> "
             "(the maths). Tap a file to open it. AI wrote the code.</p>"]
    for i, name in enumerate(names):
        text = html.escape((ROOT / name).read_text(encoding="utf-8"))
        parts.append(f"<details{' open' if i == 0 else ''}><summary>{name}</summary><pre>{text}</pre></details>")
    (SITE / "code.html").write_text(_page("Cry Wolf: the code", "code", "\n".join(parts)), encoding="utf-8")


def build(best):
    write_data(best)
    (SITE / "charts").mkdir(exist_ok=True)
    for picture in sorted((ROOT / "charts").glob("*.png")):
        shutil.copyfile(picture, SITE / "charts" / picture.name)
    write_report_page()
    write_code_page()
