"""Write index.html listing the public decks in the repository root.

Decks with speaker notes (*_full.html) and review pages (*_review.html) are
left out of the list; they stay reachable only by their direct link.
"""

import html
import re
import sys
from pathlib import Path

ROOT = Path(sys.argv[1]) if len(sys.argv) > 1 else Path(".")
EXCLUDED_SUFFIXES = ("_full", "_review")
# The <title> sits in the document head, well before the embedded assets.
HEAD_BYTES = 1_000_000


def deck_title(path):
    with path.open("rb") as f:
        head = f.read(HEAD_BYTES).decode("utf-8", errors="replace")
    match = re.search(r"<title>(.*?)</title>", head, re.S | re.I)
    if not match:
        return path.stem
    title = re.sub(r"<br\s*/?>", " ", match.group(1), flags=re.I)
    title = re.sub(r"<[^>]+>", "", title)
    return " ".join(html.unescape(title).split())


def deck_date(stem):
    match = re.search(r"_(\d{4})(\d{2})(\d{2})$", stem)
    if match:
        return "-".join(match.groups())
    match = re.match(r"(\d{4}-\d{2})", stem)
    return match.group(1) if match else ""


def deck_event(stem):
    event = re.sub(r"_\d{8}$", "", stem)
    return event.replace("_", " ")


decks = []
for path in ROOT.glob("*.html"):
    if path.name == "index.html" or path.stem.endswith(EXCLUDED_SUFFIXES):
        continue
    pdf = path.with_suffix(".pdf")
    decks.append(
        {
            "file": path.name,
            "title": deck_title(path),
            "date": deck_date(path.stem),
            "event": deck_event(path.stem),
            "pdf": pdf.name if pdf.exists() else None,
        }
    )
decks.sort(key=lambda d: (d["date"], d["file"]), reverse=True)

rows = []
for deck in decks:
    pdf = (
        f' · <a href="{html.escape(deck["pdf"])}">PDF</a>'
        if deck["pdf"]
        else ""
    )
    rows.append(
        "      <li>"
        f'<span class="date">{html.escape(deck["date"])}</span>'
        f'<span class="deck"><a href="{html.escape(deck["file"])}">'
        f'{html.escape(deck["title"])}</a>'
        f'<span class="event">{html.escape(deck["event"])}{pdf}</span></span>'
        "</li>"
    )

page = f"""<!DOCTYPE html>
<html lang="en">
<head>
  <meta charset="utf-8">
  <meta name="viewport" content="width=device-width, initial-scale=1">
  <title>Slides | epiforecasts</title>
  <style>
    body {{ font-family: system-ui, -apple-system, "Segoe UI", sans-serif; max-width: 52rem; margin: 3rem auto; padding: 0 1.25rem; line-height: 1.5; color: #222; }}
    h1 {{ margin-bottom: 0.25rem; }}
    p.intro {{ color: #555; margin-top: 0; }}
    ul {{ list-style: none; padding: 0; }}
    li {{ display: flex; gap: 1.25rem; padding: 0.6rem 0; border-bottom: 1px solid #eee; }}
    .date {{ flex: 0 0 6.5rem; color: #666; font-variant-numeric: tabular-nums; }}
    .deck {{ display: flex; flex-direction: column; }}
    .event {{ color: #777; font-size: 0.85rem; }}
    a {{ color: #1a5fa8; }}
  </style>
</head>
<body>
  <h1>Slides</h1>
  <p class="intro">Slides from talks given by members of the <a href="https://epiforecasts.io">epiforecasts</a> group, newest first.</p>
  <ul>
{chr(10).join(rows)}
  </ul>
</body>
</html>
"""

(ROOT / "index.html").write_text(page, encoding="utf-8")
print(f"Listed {len(decks)} decks")
