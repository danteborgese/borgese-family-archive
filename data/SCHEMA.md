# Encyclopedia schema

This folder is the structured data layer for the Borgese Family Encyclopedia. The Markdown files are the source of truth. `data/public-index.json` is compiled from them.

The older site files (`data/people.json`, `data/sources.json`, and the other JSON used by the HTML pages) stay in place so the current preview site keeps working. New encyclopedia work should use the Markdown files.

## Confidence

Every person, source, story, and photo carries one of:

- `confirmed` — a record says it
- `likely` — records or strong inference point to it, and it is not fully proved
- `family-story` — oral history or a relative's tree, with no record attached

If two records conflict, both stay. Do not pick a winner in silence.

## People: `data/people/<slug>.md`

Canonical slugs:

- Deceased people include a birth year when a source gives one: `paul-borgese-1895`, `thomas-borgese-1929`, `elisa-mariotti-1907`
- Living people never include a birth year: `andrew-borgese`, `gloria-borgese`, `anna-borgese-misilmeri`, `dante-borgese`, `gio-borgese`, `paul-borgese`, `joan-ripple`

YAML frontmatter:

- `id`
- `name` — `First Last (YYYY-YYYY)` for deceased people when both years are known; a place or `b.` / `d.` qualifier when a year is missing. Living people: `First Last` only
- `living`: `true` or `false`
- `parents`, `spouses`, `children`: lists of person ids
- `places`: list of place names already in the notes
- `sources`: list of source ids
- `confidence`

Deceased people may also include `birth_date`, `birth_place`, `death_date`, and `death_place` when a source supports them.

### Living-person privacy wall

This GitHub repository is public. For any person with `living: true`:

- Never include `birth_date`, `birth_year`, `age`, `address`, `phone`, `email`, or other contact details
- Never put a living person's birth year in the slug, the display name, the body, a source, a story, or an open question
- Living relatives appear as names and family links only

## Sources: `data/sources/<src-id>.md`

- `id`, `title`
- `type`: `census | civil-record | manifest | obituary | gravestone | podcast | interview | dna-match | facebook | newspaper | family-tree`
- `date_covered`
- `url`: the exact URL from the notes, or an empty string when no public URL exists. Never invent a URL
- `people`: person ids
- `confidence`

Breakfast with Nana quotes are hyperlinked to the YouTube timestamp from the notes, for example `https://youtu.be/YDgsYOMEG3g?t=494`.

## Stories: `data/stories/<story-id>.md`

- `id`, `title`
- `people`, `sources`
- `confidence`

## Photos: `data/photos/`

See `data/photos/README.md`. Each photo metadata file uses `people`, `sources`, `date_approx`, `caption`, and `confidence`.

## Open questions: `data/open-questions.md`

Each question is tagged with `people`, `sources`, and `who_can_answer` (`Dad`, `Joan`, `Paul`, `Nana`, or `Records`). Living details stay private.

## Validate and build

From the repository root:

```bash
python3 scripts/validate-and-build.py
```

or:

```bash
npm run validate
```

The script:

1. Checks YAML frontmatter on every person, source, story, and photo file
2. Checks that every `parents`, `spouses`, `children`, `people`, and `sources` id resolves
3. Checks that every confidence value is `confirmed`, `likely`, or `family-story`
4. Fails if a living person file contains banned private fields, or if known private living dates leak into the encyclopedia files
5. Writes `data/public-index.json` for search or a future chatbot

The existing site check is still:

```bash
python3 tests/check_family_data.py
```
