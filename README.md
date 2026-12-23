# Borgese family archive

A private family archive with five views: Tree, Artifacts, Timeline, Places, and Summary.

Dante approved a shareable GitHub Pages copy, hidden from search. Every page sends `noindex, nofollow`, and `robots.txt` disallows the whole site. There is no sitemap and no analytics. Do not add tracking.

The preview is served at `https://danteborgese.github.io/borgese-family-archive/`. Asset paths are relative, so the same files work from that subdirectory.

To look at the site on your own computer:

```bash
python3 scripts/validate-and-build.py
python3 scripts/build-archive.py
python3 -m http.server 8765
```

Then open http://127.0.0.1:8765/

Opening the HTML files directly will not load the data. A tiny local server is enough.

## What a mark means

- **Confirmed** — a record says it.
- **Likely** — records point to it, and it is not fully proved.
- **Family story** — Nana said it, or a relative's tree says it with no record attached. It is not presented as a fact.

When two records disagree, both stay on the page.

Living people, and anyone who might be living, are names and family links only. Do not put birth dates, birth years, addresses, phone numbers, or emails on a living person.

## Data

Structured Markdown files for people, sources, stories, and photos live under `data/people/`, `data/sources/`, `data/stories/`, and `data/photos/`. Tagging rules are in `data/SCHEMA.md`.

```bash
python3 scripts/validate-and-build.py
python3 scripts/build-archive.py
```

The first command writes `data/public-index.json`. The second writes `data/archive.json` for the five-view app.

Research leads live in `data/leads.json`. They are not confirmed tree facts. The site shows them on a linked person's Notes tab, in a tagged Places drawer, in Cmd+K search, and in the Summary appendix.

Harvested Ancestry scans live in `assets/records/ancestry/`. Newspapers.com clippings live in `assets/records/newspapers/`.

## Check

```bash
python3 tests/check_family_data.py
python3 scripts/validate-and-build.py
```
