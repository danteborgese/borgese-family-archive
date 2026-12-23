#!/usr/bin/env python3
"""Apply 22 December 2026 Nana interview and Ancestry harvest updates."""

from __future__ import annotations

import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
DATA = ROOT / "data"
PEOPLE = DATA / "people"
SOURCES = DATA / "sources"
STORIES = DATA / "stories"
PHOTOS = DATA / "photos"


def write(path: Path, text: str) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(text.strip() + "\n", encoding="utf-8")


def person(**kwargs) -> str:
    lists = {
        "married_names",
        "also_known_as",
        "parents",
        "spouses",
        "children",
        "places",
        "sources",
    }
    order = [
        "id",
        "name",
        "birth_name",
        "married_names",
        "also_known_as",
        "living",
        "parents",
        "spouses",
        "children",
        "places",
        "sources",
        "confidence",
        "birth_date",
        "birth_place",
        "death_date",
        "death_place",
    ]
    lines = ["---"]
    for key in order:
        if key not in kwargs:
            continue
        value = kwargs[key]
        if key in lists:
            lines.append(f"{key}:")
            for item in value:
                lines.append(f"  - {item}")
            if not value:
                lines[-1] = f"{key}: []"
        elif isinstance(value, bool):
            lines.append(f"{key}: {'true' if value else 'false'}")
        elif value is None:
            continue
        else:
            text = str(value)
            if any(ch in text for ch in ":#{}[]&*?|>!%@`'\""):
                lines.append(f'{key}: "{text}"')
            else:
                lines.append(f"{key}: {text}")
    body = kwargs["body"].strip()
    return "\n".join(lines) + "\n---\n\n" + body + "\n"


def source(**kwargs) -> str:
    people = kwargs["people"]
    lines = [
        "---",
        f"id: {kwargs['id']}",
        f'title: "{kwargs["title"]}"',
        f"type: {kwargs['type']}",
        f"date_covered: {kwargs['date_covered']}",
        f'url: "{kwargs.get("url", "")}"',
        "people:",
    ]
    for pid in people:
        lines.append(f"  - {pid}")
    if not people:
        lines[-1] = "people: []"
    lines += [f"confidence: {kwargs['confidence']}", "---", "", kwargs["body"].strip(), ""]
    return "\n".join(lines)


def story(**kwargs) -> str:
    lines = [
        "---",
        f"id: {kwargs['id']}",
        f'title: "{kwargs["title"]}"',
        "people:",
    ]
    for pid in kwargs["people"]:
        lines.append(f"  - {pid}")
    lines.append("sources:")
    for sid in kwargs["sources"]:
        lines.append(f"  - {sid}")
    lines += [f"confidence: {kwargs['confidence']}", "---", "", kwargs["body"].strip(), ""]
    return "\n".join(lines)


def photo(**kwargs) -> str:
    lines = [
        "---",
        f"id: {kwargs['id']}",
        f"file: {kwargs['file']}",
        "people:",
    ]
    for pid in kwargs["people"]:
        lines.append(f"  - {pid}")
    lines.append("sources:")
    for sid in kwargs["sources"]:
        lines.append(f"  - {sid}")
    lines += [
        f"date_approx: {kwargs['date_approx']}",
        f'caption: "{kwargs["caption"]}"',
        f"confidence: {kwargs['confidence']}",
        "---",
        "",
        kwargs["caption"],
        "",
    ]
    return "\n".join(lines)


# --- sources ---
SOURCES_DATA = [
    dict(
        id="src-nana-interview-2026-12-22",
        title="Nana interview with Dante Borgese, December 22, 2026",
        type="interview",
        date_covered="2026-12-22",
        url="",
        people=[
            "gloria-borgese",
            "paul-borgese-1895",
            "thomas-borgese-1915",
            "elisa-mariotti-1907",
            "guido-mariotti-1904",
            "tersilla-mariotti",
            "raphael-mariotti-1911",
            "lucia-cherry",
            "maria-della-costanza",
            "giovanni-saracco-1903",
            "pasqualina-saracco",
            "dina-saracco",
            "josephine-farinella-1904",
        ],
        confidence="family-story",
        body="In-person oral history recorded by Dante Borgese with Gloria Borgese on December 22, 2026. Family stories stay marked as family story unless a record corroborates them.",
    ),
    dict(
        id="src-1959-maria-mariotti-death-index",
        title="New York City death index, 1959, Marie Mariotti, Queens, certificate 4399",
        type="civil-record",
        date_covered="1959-04-10",
        url="",
        people=["maria-della-costanza"],
        confidence="confirmed",
        body="The 1959 New York City death index lists MARIOTTI MARIE, age 75, died April 10, Queens, certificate 4399. The married surname Mariotti is on the index.",
    ),
    dict(
        id="src-1939-enrico-mariotti-burial",
        title="Enrico Mariotti burial, St. Charles Cemetery, Pinelawn, May 15, 1939",
        type="civil-record",
        date_covered="1939-05-15",
        url="https://www.ancestry.com/search/collections/61778/records/2480876",
        people=["enrico-mariotti-1878"],
        confidence="confirmed",
        body="Dad's Ancestry profile records burial on May 15, 1939, at St. Charles Cemetery, Pinelawn, New York, citing the New York City death index.",
    ),
    dict(
        id="src-1915-enrico-canada-border",
        title="Enrico Mariotti Canada border crossing, 1915",
        type="manifest",
        date_covered="1915",
        url="",
        people=["enrico-mariotti-1878"],
        confidence="confirmed",
        body="Harvested Ancestry scan of Enrico Mariotti's 1915 Canada border crossing.",
    ),
    dict(
        id="src-1925-census-enrico-mariotti",
        title="1925 New York State census, Enrico Mariotti household",
        type="census",
        date_covered="1925",
        url="",
        people=["enrico-mariotti-1878", "maria-della-costanza"],
        confidence="confirmed",
        body="Harvested Ancestry scan of the 1925 New York State census for Enrico Mariotti.",
    ),
    dict(
        id="src-1930-census-enrico-mariotti-image",
        title="1930 U.S. census, Manhattan, Enrico Mariotti household",
        type="census",
        date_covered="1930",
        url="",
        people=[
            "enrico-mariotti-1878",
            "maria-della-costanza",
            "guido-mariotti-1904",
            "elisa-mariotti-1907",
            "tersilla-mariotti",
            "raphael-mariotti-1911",
        ],
        confidence="confirmed",
        body="Harvested 1930 census image of the Enrico Mariotti household in Manhattan. The earlier index names Tessie and Ralph match Tersilla and Raphael.",
    ),
    dict(
        id="src-1962-ralph-mariotti-death",
        title="Nevada certificate of death, Ralph Mariotti, November 14, 1962, Las Vegas",
        type="civil-record",
        date_covered="1962-11-14",
        url="",
        people=["raphael-mariotti-1911", "enrico-mariotti-1878", "maria-della-costanza", "elisa-mariotti-1907"],
        confidence="confirmed",
        body="Nevada death certificate: Ralph Mariotti, born November 10, 1911, Italy, died November 14, 1962, Las Vegas. Father Enrico Mariotti. Mother's maiden name Maria Della Costanza. Informant Mrs. John Saracco. Burial or cremation listed as November 17, 1962, Long Island, New York.",
    ),
    dict(
        id="src-1929-ralph-mariotti-naturalization",
        title="Ralph Mariotti naturalization, 1929",
        type="civil-record",
        date_covered="1929",
        url="",
        people=["raphael-mariotti-1911"],
        confidence="confirmed",
        body="Harvested Ancestry scans of Ralph Mariotti's 1929 naturalization papers and index card.",
    ),
    dict(
        id="src-1934-tersilla-alerot-marriage",
        title="New York City marriage license index, Tersilla Mariotti, 1934",
        type="civil-record",
        date_covered="1934",
        url="",
        people=["tersilla-mariotti", "giovanni-alerot"],
        confidence="confirmed",
        body="Harvested 1934 marriage-license index page. The bride line reads Tersilla, age 25. Dad's Ancestry harvest identifies the groom as Giovanni Alerot.",
    ),
    dict(
        id="src-1938-tersilla-naturalization",
        title="Tessie Mariotti declaration of intention, January 31, 1938",
        type="civil-record",
        date_covered="1938-01-31",
        url="",
        people=["tersilla-mariotti"],
        confidence="confirmed",
        body="Declaration of intention of Tessie Mariotti, born Pesaro, Italy, January 5, 1909. The form is dated January 31, 1938. This record confirms Tessie as Tersilla.",
    ),
    dict(
        id="src-giovanni-alerot-naturalization",
        title="Giovanni Alerot naturalization papers",
        type="civil-record",
        date_covered="1930s",
        url="",
        people=["giovanni-alerot"],
        confidence="confirmed",
        body="Harvested Ancestry scan of Giovanni Alerot's naturalization papers, page 2.",
    ),
    dict(
        id="src-farinella-censuses-1910-1920",
        title="Frank Farinella household censuses, 1910, 1915, and 1920, Manhattan",
        type="census",
        date_covered="1910/1920",
        url="",
        people=["francesco-farinella", "rosa-leone", "josephine-farinella-1904"],
        confidence="confirmed",
        body="Harvested census scans for the Frank Farinella and Rosa Leone household, including Josephine.",
    ),
    dict(
        id="src-1940-census-rosa-leone",
        title="1940 U.S. census, Rosa Leone, Manhattan",
        type="census",
        date_covered="1940",
        url="",
        people=["rosa-leone"],
        confidence="confirmed",
        body="Harvested 1940 census scan listing Rosa Leone as widowed head of household in New York.",
    ),
    dict(
        id="src-rosa-leone-naturalization-index",
        title="Rosa Leone NYC naturalization petition index",
        type="civil-record",
        date_covered="undated",
        url="",
        people=["rosa-leone"],
        confidence="confirmed",
        body="Harvested NYC index to naturalization petitions for Rosa Leone.",
    ),
    dict(
        id="src-1961-paolo-passenger-list",
        title="Paolo Borgese New York passenger list, 1961",
        type="manifest",
        date_covered="1961",
        url="",
        people=["paul-borgese-1895"],
        confidence="confirmed",
        body="Harvested 1961 New York passenger list for Paolo Borgese.",
    ),
    dict(
        id="src-1979-paolo-nj-death-index",
        title="New Jersey death index, Paul Borgese, January 9, 1979",
        type="civil-record",
        date_covered="1979-01-09",
        url="",
        people=["paul-borgese-1895"],
        confidence="confirmed",
        body="New Jersey Index of Deaths for 1979 lists BORGESE, PAUL, certificate 02381, died 01/09/79, age 83.",
    ),
    dict(
        id="src-1925-saracco-mariotti-marriage-license",
        title="New York City marriage license, Giovanni Saracco and Elisa Mariotti, 1925",
        type="civil-record",
        date_covered="1925",
        url="",
        people=["giovanni-saracco-1903", "elisa-mariotti-1907"],
        confidence="confirmed",
        body="Harvested two-page 1925 marriage license for Elisa Mariotti and Giovanni Saracco.",
    ),
    dict(
        id="src-1927-giovanni-saracco-manifest",
        title="Giovanni Saracco Ellis Island manifest, 1927",
        type="manifest",
        date_covered="1927",
        url="",
        people=["giovanni-saracco-1903"],
        confidence="confirmed",
        body="Harvested 1927 Ellis Island passenger manifest for Giovanni Saracco.",
    ),
    dict(
        id="src-wwii-draft-john-saracco",
        title="World War II draft card, John Saracco",
        type="civil-record",
        date_covered="1942",
        url="",
        people=["giovanni-saracco-1903", "elisa-mariotti-1907"],
        confidence="confirmed",
        body="Draft card for John Saracco, born June 4, 1903, Italy. The person who will always know his address is Elsie Saracco.",
    ),
    dict(
        id="src-wwii-draft-thomas-borgese-1929",
        title="World War II draft card, Thomas A. Borgese, born January 21, 1929",
        type="civil-record",
        date_covered="1942",
        url="",
        people=["thomas-borgese-1929"],
        confidence="confirmed",
        body="Draft card for Thomas A. Borgese, born January 21, 1929, New York City. This card belongs to Thomas Borgese (1929-2005), not Thomas Borgese (1915-1972).",
    ),
    dict(
        id="src-1993-josephine-nj-death-index",
        title="New Jersey death index, Josephine Farinella Borgese, February 1993",
        type="civil-record",
        date_covered="1993-02",
        url="",
        people=["josephine-farinella-1904"],
        confidence="confirmed",
        body="Harvested New Jersey death index entry for Josephine Farinella Borgese, February 1993, Hackensack.",
    ),
    dict(
        id="src-paul-j-regents-clipping",
        title="Queens Regents Scholarship listing naming Paul J. Borgese as an alternate",
        type="newspaper",
        date_covered="undated",
        url="",
        people=["paul-borgese"],
        confidence="confirmed",
        body="Newspaper clipping listing Paul J. Borgese as an alternate. Living person: name only on the archive pages.",
    ),
    dict(
        id="src-harvest-ancestry-scans-2026-12-22",
        title="Ancestry harvest scans added December 22, 2026",
        type="family-tree",
        date_covered="2026-12-22",
        url="https://www.ancestry.com/family-tree/tree/173495800/listofallpeople",
        people=["paul-borgese-1895", "enrico-mariotti-1878", "giovanni-saracco-1903"],
        confidence="confirmed",
        body="Inventory of confirmed Ancestry scans harvested for tree 173495800. Unverified hints stay off confirmed biographies.",
    ),
]

for item in SOURCES_DATA:
    write(SOURCES / f"{item['id']}.md", source(**item))

# --- people updates ---
write(
    PEOPLE / "lucia-cherry.md",
    person(
        id="lucia-cherry",
        name="Lucia Della Costanza (years unknown)",
        birth_name="Lucia Ceri",
        married_names=["Lucia Della Costanza"],
        also_known_as=["Lucia Ceri", "Lucia", "Luccia", "Cherry"],
        living=False,
        parents=[],
        spouses=["della-costanza-husband"],
        children=["maria-della-costanza"],
        places=["Pesaro", "Cattolica"],
        sources=[
            "src-nana-call-2026-12-05",
            "src-bwn-ep1-nana",
            "src-1922-verdi-mariotti",
            "src-nana-interview-2026-12-22",
        ],
        confidence="family-story",
        body="Birth name Lucia Ceri, pronounced Cherry. Married name Lucia Della Costanza, confirmed on the 1922 Giuseppe Verdi passenger list that names grandmother Lucia Della Costanza of Pesaro. Nana said Lucia married a poor man surnamed Della Costanza and was cut off from her wealthy family. Nana thinks a cleric the family met was likely Lucia Ceri's brother. Birth and death dates are not in a record we have.",
    ),
)

write(
    PEOPLE / "maria-della-costanza.md",
    person(
        id="maria-della-costanza",
        name="Maria Mariotti (1884-1959)",
        birth_name="Maria Della Costanza",
        married_names=["Maria Mariotti", "Marie Mariotti"],
        also_known_as=["Marie Mariotti", "Maria Della Costanza"],
        living=False,
        parents=["lucia-cherry", "della-costanza-husband"],
        spouses=["enrico-mariotti-1878"],
        children=[
            "guido-mariotti-1904",
            "elisa-mariotti-1907",
            "tersilla-mariotti",
            "raphael-mariotti-1911",
        ],
        places=["Pesaro", "Cattolica", "New York", "Queens, New York"],
        sources=[
            "src-1922-verdi-mariotti",
            "src-1925-saracco-mariotti-marriage",
            "src-nana-call-2026-12-05",
            "src-dad-ancestry-tree",
            "src-1959-maria-mariotti-death-index",
            "src-1962-ralph-mariotti-death",
            "src-nana-interview-2026-12-22",
        ],
        confidence="confirmed",
        birth_date="1884",
        birth_place="Italy",
        death_date="1959-04-10",
        death_place="Queens, New York",
        body="Mother of Elisa Mariotti. Birth name Maria Della Costanza. The 1959 New York City death index lists Marie Mariotti, age 75, died April 10, Queens, certificate 4399, so the married name Mariotti is confirmed. Ralph Mariotti's 1962 death certificate gives the mother's maiden name as Maria Della Costanza. Nana said Maria's mother was Lucia Ceri.",
    ),
)

write(
    PEOPLE / "enrico-mariotti-1878.md",
    person(
        id="enrico-mariotti-1878",
        name="Enrico Mariotti (1878-1939)",
        birth_name="Enrico Mariotti",
        married_names=[],
        also_known_as=["Henry Mariotti", "Henry"],
        living=False,
        parents=["fortunato-mariotti", "filomena-mariotti"],
        spouses=["maria-della-costanza"],
        children=[
            "guido-mariotti-1904",
            "elisa-mariotti-1907",
            "tersilla-mariotti",
            "raphael-mariotti-1911",
        ],
        places=["Pesaro", "New York", "Manhattan, New York", "Pinelawn, New York"],
        sources=[
            "src-1921-enrico-declaration",
            "src-1922-verdi-mariotti",
            "src-1925-saracco-mariotti-marriage",
            "src-dad-ancestry-tree",
            "src-bwn-ep4-nana",
            "src-1939-enrico-mariotti-burial",
            "src-1915-enrico-canada-border",
            "src-1925-census-enrico-mariotti",
            "src-1930-census-enrico-mariotti-image",
            "src-nana-interview-2026-12-22",
        ],
        confidence="confirmed",
        birth_date="1878",
        birth_place="Pesaro, Italy",
        death_date="1939-05-12",
        death_place="New York",
        body="Father of Guido, Elisa, Tersilla, and Raffaello. Also called Henry. A 1921 declaration index says March 21, 1878; Dad's Ancestry profile says May 21, 1878. Both days stay. Death May 12, 1939. Burial May 15, 1939, St. Charles Cemetery, Pinelawn. Harvested records include a 1915 Canada border crossing and the 1925 and 1930 censuses. Nana said Enrico had a sister who inherited the family land outside Pesaro, and that he later forgave his parents.",
    ),
)

write(
    PEOPLE / "tersilla-mariotti.md",
    person(
        id="tersilla-mariotti",
        name="Tersilla Mariotti (1909-1987)",
        birth_name="Tersilla Mariotti",
        married_names=[],
        also_known_as=["Tessie Mariotti", "Tessie", "Pina"],
        living=False,
        parents=["enrico-mariotti-1878", "maria-della-costanza"],
        spouses=["giovanni-alerot"],
        children=[],
        places=["Pesaro", "New York"],
        sources=[
            "src-nana-call-2026-12-05",
            "src-bwn-ep1-nana",
            "src-dad-ancestry-tree",
            "src-1938-tersilla-naturalization",
            "src-1934-tersilla-alerot-marriage",
            "src-1930-census-enrico-mariotti-image",
            "src-nana-interview-2026-12-22",
        ],
        confidence="confirmed",
        birth_date="1909-01-05",
        birth_place="Pesaro, Italy",
        death_date="1987-04",
        body="Third child of Enrico Mariotti and Maria Della Costanza. Nana called her Tersilla and Pina. Her 1938 declaration of intention uses Tessie Mariotti and gives birth January 5, 1909, Pesaro. The 1938 form still uses Mariotti, so the display name stays Mariotti. A 1934 marriage-license index names Tersilla, age 25, and the harvest identifies Giovanni Alerot as the groom. Dad's Ancestry tree gives death April 1987.",
    ),
)

write(
    PEOPLE / "raphael-mariotti-1911.md",
    person(
        id="raphael-mariotti-1911",
        name="Ralph Mariotti (1911-1962)",
        birth_name="Raffaello Mariotti",
        married_names=[],
        also_known_as=["Ralph Mariotti", "Raphael Mariotti", "Raffaello", "Pino"],
        living=False,
        parents=["enrico-mariotti-1878", "maria-della-costanza"],
        spouses=[],
        children=[],
        places=["Italy", "Las Vegas, Nevada", "Long Island, New York"],
        sources=[
            "src-nana-call-2026-12-05",
            "src-bwn-ep1-nana",
            "src-dad-ancestry-tree",
            "src-1962-ralph-mariotti-death",
            "src-1929-ralph-mariotti-naturalization",
            "src-1930-census-enrico-mariotti-image",
            "src-nana-interview-2026-12-22",
        ],
        confidence="confirmed",
        birth_date="1911-11-10",
        birth_place="Italy",
        death_date="1962-11-14",
        death_place="Las Vegas, Nevada",
        body="Youngest of the four Mariotti children. Nana called him Raffaello and Pino. His 1962 Nevada death certificate uses Ralph Mariotti, born November 10, 1911, Italy, died November 14, 1962, Las Vegas, and names father Enrico Mariotti and mother Maria Della Costanza. Informant Mrs. John Saracco. Naturalized in 1929.",
    ),
)

write(
    PEOPLE / "guido-mariotti-1904.md",
    person(
        id="guido-mariotti-1904",
        name="Guido Mariotti (1904-1990)",
        birth_name="Guido Mariotti",
        married_names=[],
        also_known_as=[],
        living=False,
        parents=["enrico-mariotti-1878", "maria-della-costanza"],
        spouses=[],
        children=[],
        places=["Pesaro", "Astoria, New York", "East Farmingdale, New York"],
        sources=[
            "src-nana-call-2026-12-05",
            "src-bwn-ep1-nana",
            "src-dad-ancestry-tree",
            "src-findagrave-guido-mariotti-1990",
            "src-nana-interview-2026-12-22",
        ],
        confidence="likely",
        birth_date="1904-09-28",
        birth_place="Pesaro, Italy",
        death_date="1990-06-25",
        death_place="Astoria, New York",
        body="Oldest of the four Mariotti children, confirmed by Nana on December 22, 2026. Dad's Ancestry tree gives birth September 28, 1904, Pesaro, and death June 25, 1990, Astoria. Find a Grave memorial 177826029 lists burial June 29, 1990, at Saint Charles Cemetery. A 1937 marriage-index hint for a Guido Mariotti remains unverified and is not treated as his marriage.",
    ),
)

write(
    PEOPLE / "elisa-mariotti-1907.md",
    person(
        id="elisa-mariotti-1907",
        name="Elisa Saracco (1907-2010)",
        birth_name="Elisa Mariotti",
        married_names=["Elisa Saracco"],
        also_known_as=["Lisa", "Noni", "Elise Saracco", "Elsie Saracco"],
        living=False,
        parents=["enrico-mariotti-1878", "maria-della-costanza"],
        spouses=["giovanni-saracco-1903"],
        children=["gloria-borgese"],
        places=["Pesaro", "New York", "Falmouth, Massachusetts", "Woods Hole, Massachusetts"],
        sources=[
            "src-1942-elisa-naturalization",
            "src-1922-verdi-mariotti",
            "src-1925-saracco-mariotti-marriage",
            "src-1925-saracco-mariotti-marriage-license",
            "src-1969-john-saracco-obit",
            "src-2010-elisa-saracco-obit",
            "src-ssdi-elisa-saracco",
            "src-dante-noni-name",
            "src-dante-elisa-cremation-2026",
            "src-gravestone-sweeps-2026",
            "src-nana-interview-2026-12-22",
            "src-wwii-draft-john-saracco",
        ],
        confidence="confirmed",
        birth_date="1907-05-31",
        birth_place="Pesaro, Italy",
        death_date="2010-08-28",
        death_place="Falmouth, Massachusetts",
        body="Second of the four Mariotti children. Birth name Elisa Mariotti. Married Giovanni Saracco in 1925. John's draft card names Elsie Saracco. Nana said Elisa had two brothers and one sister: Guido, Elisa, Tersilla, and Raffaello. During World War II Elisa sent coffee and clothing to an aunt in northern Italy. She was cremated in Falmouth, and her ashes were spread over Vineyard Sound.",
    ),
)

write(
    PEOPLE / "thomas-borgese-1915.md",
    person(
        id="thomas-borgese-1915",
        name="Thomas Borgese (1915-1972)",
        birth_name="Thomas Borgese",
        married_names=[],
        also_known_as=[],
        living=False,
        parents=["borgese-brother-of-paul"],
        spouses=["rosalia-borgese-hackensack"],
        children=["joseph-borgese", "peter-anthony-borgese"],
        places=["Palermo", "Hackensack, New Jersey"],
        sources=[
            "src-dad-ancestry-tree",
            "src-1972-thomas-borgese-obit-record",
            "src-1972-thomas-borgese-obit-star-ledger",
            "src-1972-dicamillo-borgese-engagement",
            "src-findagrave-thomas-borgese-1972",
            "src-nana-interview-2026-12-22",
        ],
        confidence="likely",
        birth_date="1915-02-25",
        birth_place="Palermo, Italy",
        death_date="1972-10",
        death_place="Hackensack, New Jersey",
        body="A different Thomas Borgese from Thomas Borgese (1929-2005). Born February 25, 1915, Palermo, died October 1972, Hackensack. The 1972 notices name him as widower of Rosalia and father of Joseph and Peter. Nana said he was Paolo Borgese's nephew, the son of a brother of Paolo who was not Giovanni, and that he had a food importing or exporting business. The harvested World War II draft card labeled Thomas Borgese is the 1929 card and is not this man's record.",
    ),
)

write(
    PEOPLE / "pasqualina-saracco.md",
    person(
        id="pasqualina-saracco",
        name="Pasqualina Saracco (1905-1993)",
        birth_name="Pasqualina Saracco",
        married_names=[],
        also_known_as=["Pasqualina Lovisolo"],
        living=False,
        parents=["angelo-saracco", "palmerina-soave"],
        spouses=["mario-lovisolo"],
        children=["anna-lovisolo", "linda-lovisolo"],
        places=[],
        sources=[
            "src-nana-call-2026-12-05",
            "src-dna-match-leads",
            "src-nana-interview-2026-12-22",
        ],
        confidence="family-story",
        birth_date="1905",
        death_date="1993",
        body="Sister of Giovanni Saracco. Nana placed her third among the five siblings. She married Mario Lovisolo. Nana said their daughters were Anna and Linda, and told the doll-naming story about the name Linda. The married surname is a family story; no record we opened uses it as a confirmed married name, so the display name stays Saracco.",
    ),
)

write(
    PEOPLE / "dina-saracco.md",
    person(
        id="dina-saracco",
        name="Claudina Saracco (1909-1993)",
        birth_name="Claudina Saracco",
        married_names=[],
        also_known_as=["Dina Saracco", "Dina Ronga", "Claudina"],
        living=False,
        parents=["angelo-saracco", "palmerina-soave"],
        spouses=["danielle-ronga"],
        children=["theresa-ronga-clutz", "palma-ronga"],
        places=[],
        sources=["src-nana-call-2026-12-05", "src-nana-interview-2026-12-22"],
        confidence="family-story",
        birth_date="1909",
        death_date="1993",
        body="Youngest Saracco sibling, called Dina. Nana identified her as Claudina Saracco, 1909-1993, matching Theresa Clutz's tree entry. Nana said she married Danielle Ronga and that their daughters were Theresa Ronga Clutz and Palma.",
    ),
)

write(
    PEOPLE / "pierino-saracco.md",
    person(
        id="pierino-saracco",
        name="Peter Saracco (years unknown)",
        birth_name="Peter Saracco",
        married_names=[],
        also_known_as=["Pierino", "Peter", "Pino"],
        living=False,
        parents=["angelo-saracco", "palmerina-soave"],
        spouses=[],
        children=[],
        places=["Castelnuovo Belbo", "Argentina"],
        sources=["src-nana-call-2026-12-05", "src-bwn-ep1-nana", "src-nana-interview-2026-12-22"],
        confidence="family-story",
        body="Brother of Giovanni Saracco, called Peter and Pierino. Nana placed him second among the five siblings. Earlier family stories said a brother emigrated to Argentina.",
    ),
)

write(
    PEOPLE / "saracco-sister-oldest.md",
    person(
        id="saracco-sister-oldest",
        name="Saracco sister (oldest, years unknown)",
        birth_name="Saracco sister",
        married_names=[],
        also_known_as=["Margaret"],
        living=False,
        parents=["angelo-saracco", "palmerina-soave"],
        spouses=[],
        children=[],
        places=["Castelnuovo Belbo", "United States"],
        sources=["src-nana-call-2026-12-05", "src-bwn-ep1-nana", "src-nana-interview-2026-12-22"],
        confidence="family-story",
        body="Oldest Saracco sibling in Nana's December 22, 2026 estimate. Given name not confirmed. Nana wondered whether the name was Margaret and said she was not confident.",
    ),
)

write(
    PEOPLE / "paul-borgese-1895.md",
    person(
        id="paul-borgese-1895",
        name="Paul Borgese (1895-1979)",
        birth_name="Paul Borgese",
        married_names=[],
        also_known_as=["Paolo Borgese", "Paulo Borgese", "Paolo", "Paulo"],
        living=False,
        parents=["tommaso-borgese-misilmeri", "angela-portanova"],
        spouses=["josephine-farinella-1904"],
        children=["thomas-borgese-1929"],
        places=["Misilmeri", "New York", "Hackensack, New Jersey"],
        sources=[
            "src-1938-paul-borgese-naturalization",
            "src-1921-sofia-paolo-borgese",
            "src-1927-paul-josephine-marriage",
            "src-1942-draft-paul-borgese",
            "src-ssdi-paul-borgese",
            "src-bwn-holiday-nana",
            "src-dad-ancestry-tree",
            "src-1961-paolo-passenger-list",
            "src-1979-paolo-nj-death-index",
            "src-nana-interview-2026-12-22",
        ],
        confidence="confirmed",
        birth_date="1895-12-15",
        birth_place="Misilmeri, Palermo, Italy",
        death_date="1979-01-09",
        death_place="New Jersey",
        body="Father of Thomas Borgese (1929-2005). Records give birth December 15, 1895, Misilmeri. Nana said the family celebrated December 18. Both stay. The 1979 New Jersey death index lists Paul Borgese, died January 9, 1979, age 83. A 1961 New York passenger list is in the harvest. Nana said Paolo had a brother Giovanni, called John, and at least one other brother, the father of Thomas Borgese (1915-1972).",
    ),
)

write(
    PEOPLE / "giovanni-borgese-1886.md",
    person(
        id="giovanni-borgese-1886",
        name="Giovanni Borgese (b. 1886)",
        birth_name="Giovanni Borgese",
        married_names=[],
        also_known_as=["John Borgese", "John"],
        living=False,
        parents=["tommaso-borgese-misilmeri", "angela-portanova"],
        spouses=[],
        children=[],
        places=["Misilmeri"],
        sources=[
            "src-1886-giovanni-borgese-birth",
            "src-1905-giovanni-borgese-manifest",
            "src-1912-giovanni-borgese-manifest",
            "src-nana-interview-2026-12-22",
        ],
        confidence="confirmed",
        birth_date="1886-02-18",
        birth_place="Misilmeri, Palermo, Italy",
        body="Born February 18, 1886, Misilmeri, to Tommaso Borgese and Angela Portanova. Nana said Paolo's brother Giovanni was called John. Nana also said Thomas Borgese (1915-1972) was the son of a different brother, not this John.",
    ),
)

write(
    PEOPLE / "josephine-farinella-1904.md",
    person(
        id="josephine-farinella-1904",
        name="Josephine Borgese (1904-1993)",
        birth_name="Josephine Farinella",
        married_names=["Josephine Borgese"],
        also_known_as=["Giuseppina Farinella", "Josie Borgese"],
        living=False,
        parents=["francesco-farinella", "rosa-leone"],
        spouses=["paul-borgese-1895"],
        children=["thomas-borgese-1929"],
        places=["New York", "Manhattan, New York", "Hackensack, New Jersey"],
        sources=[
            "src-1938-paul-borgese-naturalization",
            "src-1927-paul-josephine-marriage",
            "src-1940-census-borgese",
            "src-1950-census-borgese",
            "src-2005-thomas-borgese-obit",
            "src-dad-ancestry-tree",
            "src-farinella-censuses-1910-1920",
            "src-1993-josephine-nj-death-index",
            "src-nana-interview-2026-12-22",
        ],
        confidence="confirmed",
        birth_date="1904-01-18",
        birth_place="New York",
        death_date="1993-02",
        death_place="Hackensack, New Jersey",
        body="Mother of Thomas Borgese (1929-2005). Birth name Josephine Farinella. Nana said Josephine was one of eight siblings, five girls and three boys. Harvested censuses cover the Farinella household in 1910, 1915, and 1920. The 1993 New Jersey death index is in the harvest.",
    ),
)

write(
    PEOPLE / "francesco-farinella.md",
    person(
        id="francesco-farinella",
        name="Frank Farinella (b. about 1871)",
        birth_name="Francesco Farinella",
        married_names=[],
        also_known_as=["Frank Farinella", "Francesco"],
        living=False,
        parents=[],
        spouses=["rosa-leone"],
        children=[
            "florence-farinella",
            "josephine-farinella-1904",
            "mary-farinella",
            "peter-farinella-1907",
            "anthony-farinella",
            "charlie-farinella",
            "nympha-farinella",
            "francis-farinella",
        ],
        places=["Italy", "New York", "Manhattan, New York"],
        sources=[
            "src-dad-ancestry-tree",
            "src-farinella-censuses-1910-1920",
            "src-nana-interview-2026-12-22",
        ],
        confidence="likely",
        birth_date="about 1871",
        birth_place="Italy",
        body="Josephine Farinella's father, called Frank on the harvested censuses. Dad's Ancestry tree lists eight children. Nana said Josephine was one of eight siblings, five girls and three boys.",
    ),
)

write(
    PEOPLE / "rosa-leone.md",
    person(
        id="rosa-leone",
        name="Rose Farrinella (b. about 1884)",
        birth_name="Rosa Leone",
        married_names=["Rose Farrinella"],
        also_known_as=["Rosa Leone", "Rose"],
        living=False,
        parents=[],
        spouses=["francesco-farinella"],
        children=[
            "florence-farinella",
            "josephine-farinella-1904",
            "mary-farinella",
            "peter-farinella-1907",
            "anthony-farinella",
            "charlie-farinella",
            "nympha-farinella",
            "francis-farinella",
        ],
        places=["Italy", "New York", "Manhattan, New York"],
        sources=[
            "src-1950-census-borgese",
            "src-dad-ancestry-tree",
            "src-farinella-censuses-1910-1920",
            "src-1940-census-rosa-leone",
            "src-rosa-leone-naturalization-index",
        ],
        confidence="likely",
        birth_date="about 1884",
        birth_place="Italy",
        body="Birth name Rosa Leone. The 1950 census lists Rose Farrinella. Harvested records include the 1910-1920 household censuses, the 1940 census as widowed head of household, and a naturalization index.",
    ),
)

write(
    PEOPLE / "peter-farinella-1907.md",
    person(
        id="peter-farinella-1907",
        name="Peter Farinella (1907-1962)",
        birth_name="Peter Farinella",
        married_names=[],
        also_known_as=[],
        living=False,
        parents=["francesco-farinella", "rosa-leone"],
        spouses=["josephine-citta-farinella-1911"],
        children=["rose-farinella-peter", "frank-farinella-peter"],
        places=["Hempstead, New York", "Middle Village, Queens, New York"],
        sources=[
            "src-findagrave-peter-farinella-1962",
            "src-gravestone-sweeps-2026",
            "src-dad-ancestry-tree",
            "src-nana-interview-2026-12-22",
        ],
        confidence="likely",
        birth_date="1907",
        death_date="1962-10-27",
        death_place="Hempstead, Nassau County, New York",
        body="Nana said Josephine's brother Peter had a daughter Rose and a son Frank. Dad's Ancestry tree lists Peter about 1908. Find a Grave memorial 306500836 lists Peter Farinella, 1907-1962, buried with Josephine Citta Farinella. The identification of that grave with Josephine's brother is likely.",
    ),
)

write(
    PEOPLE / "giovanni-saracco-1903.md",
    person(
        id="giovanni-saracco-1903",
        name="Giovanni Saracco (1903-1969)",
        birth_name="Giovanni Saracco",
        married_names=[],
        also_known_as=["John Saracco", "John", "Johnny"],
        living=False,
        parents=["angelo-saracco", "palmerina-soave"],
        spouses=["elisa-mariotti-1907"],
        children=["gloria-borgese"],
        places=["Castelnuovo Belbo", "New York", "Astoria, New York", "Rego Park, New York", "East Farmingdale, New York"],
        sources=[
            "src-1903-giovanni-saracco-birth",
            "src-1925-saracco-mariotti-marriage",
            "src-1925-saracco-mariotti-marriage-license",
            "src-1927-giovanni-saracco-manifest",
            "src-wwii-draft-john-saracco",
            "src-1969-john-saracco-obit",
            "src-2010-elisa-saracco-obit",
            "src-bwn-ep1-nana",
            "src-dad-ancestry-tree",
            "src-findagrave-john-saracco-1969",
            "src-nana-interview-2026-12-22",
        ],
        confidence="confirmed",
        birth_date="1903-06-04",
        birth_place="Castelnuovo Belbo, Italy",
        death_date="1969-07-22",
        death_place="United States",
        body="Father of Gloria Borgese, known as John. Born June 4, 1903, Castelnuovo Belbo. Married Elisa Mariotti in 1925. Harvested records include the 1925 marriage license, a 1927 Ellis Island manifest, and the World War II draft card naming Elsie Saracco. Nana listed five siblings: an unnamed older sister, Peter, Pasqualina, Giovanni, and Dina.",
    ),
)

# new people
new_people = [
    dict(
        id="giovanni-alerot",
        name="Giovanni Alerot (1911-1997)",
        birth_name="Giovanni Alerot",
        married_names=[],
        also_known_as=[],
        living=False,
        parents=[],
        spouses=["tersilla-mariotti"],
        children=[],
        places=["Italy"],
        sources=["src-1934-tersilla-alerot-marriage", "src-giovanni-alerot-naturalization", "src-dad-ancestry-tree"],
        confidence="likely",
        birth_date="1911-09-14",
        birth_place="Italy",
        death_date="1997-01-04",
        body="Named on Dad's Ancestry tree as Tersilla Mariotti's husband. Birth September 14, 1911, Italy, and death January 4, 1997, are tree dates. Harvested scans include the 1934 marriage-license index and his naturalization papers.",
    ),
    dict(
        id="borgese-brother-of-paul",
        name="Borgese brother of Paolo (years unknown)",
        birth_name="Borgese brother of Paolo",
        married_names=[],
        also_known_as=[],
        living=False,
        parents=["tommaso-borgese-misilmeri", "angela-portanova"],
        spouses=[],
        children=["thomas-borgese-1915"],
        places=[],
        sources=["src-nana-interview-2026-12-22"],
        confidence="family-story",
        body="Nana said Thomas Borgese (1915-1972) was the son of a brother of Paolo Borgese who was not Giovanni. The brother's given name is not known.",
    ),
    dict(
        id="enrico-mariotti-sister",
        name="Mariotti sister of Enrico (years unknown)",
        birth_name="Mariotti sister of Enrico",
        married_names=[],
        also_known_as=[],
        living=False,
        parents=["fortunato-mariotti", "filomena-mariotti"],
        spouses=[],
        children=[],
        places=["Pesaro"],
        sources=["src-nana-interview-2026-12-22"],
        confidence="family-story",
        body="Nana said Enrico Mariotti had a sister who inherited the parents' land outside Pesaro after marrying the son of the next-door neighbor. Her given name is not known.",
    ),
    dict(
        id="charlie-farinella",
        name="Charlie Farinella (years unknown)",
        birth_name="Charlie Farinella",
        married_names=[],
        also_known_as=["Charles Farinella"],
        living=False,
        parents=["francesco-farinella", "rosa-leone"],
        spouses=[],
        children=[],
        places=[],
        sources=["src-dad-ancestry-tree", "src-nana-interview-2026-12-22"],
        confidence="family-story",
        body="Nana said one of Josephine's three brothers may have been named Charlie. Dad's Ancestry tree lists Charlie about 1912. The name is not confirmed by a record we opened.",
    ),
    dict(
        id="mario-lovisolo",
        name="Mario Lovisolo",
        birth_name="Mario Lovisolo",
        married_names=[],
        also_known_as=[],
        living=True,
        parents=[],
        spouses=["pasqualina-saracco"],
        children=["anna-lovisolo", "linda-lovisolo"],
        places=[],
        sources=["src-nana-interview-2026-12-22"],
        confidence="family-story",
        body="Husband of Pasqualina Saracco. Living status unknown: name and family links only.",
    ),
    dict(
        id="anna-lovisolo",
        name="Anna Lovisolo",
        birth_name="Anna Lovisolo",
        married_names=[],
        also_known_as=["Anna"],
        living=True,
        parents=["mario-lovisolo", "pasqualina-saracco"],
        spouses=[],
        children=[],
        places=[],
        sources=["src-nana-interview-2026-12-22"],
        confidence="family-story",
        body="Daughter of Pasqualina Saracco and Mario Lovisolo. Living: name and family links only.",
    ),
    dict(
        id="linda-lovisolo",
        name="Linda Lovisolo",
        birth_name="Linda Lovisolo",
        married_names=[],
        also_known_as=["Linda"],
        living=True,
        parents=["mario-lovisolo", "pasqualina-saracco"],
        spouses=[],
        children=[],
        places=[],
        sources=["src-nana-interview-2026-12-22"],
        confidence="family-story",
        body="Daughter of Pasqualina Saracco and Mario Lovisolo. Living: name and family links only.",
    ),
    dict(
        id="danielle-ronga",
        name="Danielle Ronga",
        birth_name="Danielle Ronga",
        married_names=[],
        also_known_as=[],
        living=True,
        parents=[],
        spouses=["dina-saracco"],
        children=["theresa-ronga-clutz", "palma-ronga"],
        places=[],
        sources=["src-nana-interview-2026-12-22"],
        confidence="family-story",
        body="Husband of Claudina Saracco. Living status unknown: name and family links only.",
    ),
    dict(
        id="theresa-ronga-clutz",
        name="Theresa Clutz",
        birth_name="Theresa Ronga",
        married_names=["Theresa Clutz"],
        also_known_as=["Theresa Ronga Clutz"],
        living=True,
        parents=["danielle-ronga", "dina-saracco"],
        spouses=[],
        children=[],
        places=[],
        sources=["src-nana-interview-2026-12-22"],
        confidence="family-story",
        body="Daughter of Claudina Saracco and Danielle Ronga. Living: name and family links only.",
    ),
    dict(
        id="palma-ronga",
        name="Palma Ronga",
        birth_name="Palma Ronga",
        married_names=[],
        also_known_as=["Palma"],
        living=True,
        parents=["danielle-ronga", "dina-saracco"],
        spouses=[],
        children=[],
        places=[],
        sources=["src-nana-interview-2026-12-22"],
        confidence="family-story",
        body="Daughter of Claudina Saracco and Danielle Ronga. Living: name and family links only.",
    ),
    dict(
        id="rose-farinella-peter",
        name="Rose Farinella",
        birth_name="Rose Farinella",
        married_names=[],
        also_known_as=["Rose"],
        living=True,
        parents=["peter-farinella-1907"],
        spouses=[],
        children=[],
        places=[],
        sources=["src-nana-interview-2026-12-22"],
        confidence="family-story",
        body="Daughter of Peter Farinella. Living: name and family links only.",
    ),
    dict(
        id="frank-farinella-peter",
        name="Frank Farinella",
        birth_name="Frank Farinella",
        married_names=[],
        also_known_as=["Frank"],
        living=True,
        parents=["peter-farinella-1907"],
        spouses=[],
        children=[],
        places=[],
        sources=["src-nana-interview-2026-12-22"],
        confidence="family-story",
        body="Son of Peter Farinella. Living: name and family links only.",
    ),
]

for item in new_people:
    write(PEOPLE / f"{item['id']}.md", person(**item))

# parent/child reciprocity updates
def patch_frontmatter_list(path: Path, key: str, values: list[str]) -> None:
    text = path.read_text(encoding="utf-8")
    meta, body = text.split("\n---\n", 1)
    lines = meta.splitlines()
    out = []
    i = 0
    replaced = False
    while i < len(lines):
        if lines[i].startswith(f"{key}:"):
            out.append(f"{key}:")
            for value in values:
                out.append(f"  - {value}")
            if not values:
                out[-1] = f"{key}: []"
            i += 1
            while i < len(lines) and lines[i].startswith("  - "):
                i += 1
            replaced = True
            continue
        out.append(lines[i])
        i += 1
    if not replaced:
        raise SystemExit(f"{path} missing {key}")
    path.write_text("\n".join(out) + "\n---\n" + body, encoding="utf-8")


patch_frontmatter_list(
    PEOPLE / "angelo-saracco.md",
    "children",
    [
        "saracco-sister-oldest",
        "pierino-saracco",
        "pasqualina-saracco",
        "giovanni-saracco-1903",
        "dina-saracco",
    ],
)
patch_frontmatter_list(
    PEOPLE / "palmerina-soave.md",
    "children",
    [
        "saracco-sister-oldest",
        "pierino-saracco",
        "pasqualina-saracco",
        "giovanni-saracco-1903",
        "dina-saracco",
    ],
)
patch_frontmatter_list(
    PEOPLE / "tommaso-borgese-misilmeri.md",
    "children",
    ["giovanni-borgese-1886", "paul-borgese-1895", "borgese-brother-of-paul", "paul-sibling-unknown"],
)
patch_frontmatter_list(
    PEOPLE / "angela-portanova.md",
    "children",
    ["giovanni-borgese-1886", "paul-borgese-1895", "borgese-brother-of-paul", "paul-sibling-unknown"],
)
patch_frontmatter_list(
    PEOPLE / "fortunato-mariotti.md",
    "children",
    ["enrico-mariotti-1878", "enrico-mariotti-sister"],
)
patch_frontmatter_list(
    PEOPLE / "filomena-mariotti.md",
    "children",
    ["enrico-mariotti-1878", "enrico-mariotti-sister"],
)
patch_frontmatter_list(
    PEOPLE / "josephine-citta-farinella-1911.md",
    "children",
    ["rose-farinella-peter", "frank-farinella-peter"],
)

# living people cannot mention birth/death/age in body; already handled.

# stories
STORIES_DATA = [
    dict(
        id="story-mariotti-four-children",
        title="The four Mariotti children",
        people=["guido-mariotti-1904", "elisa-mariotti-1907", "tersilla-mariotti", "raphael-mariotti-1911", "gloria-borgese"],
        sources=["src-nana-interview-2026-12-22"],
        confidence="family-story",
        body="On December 22, 2026, Nana said Elisa had two brothers and one sister, in birth order Guido, Elisa, Tersilla, and Raffaello. Census and vital records later support the same four children under the names Guido, Elisa, Tessie or Tersilla, and Ralph.",
    ),
    dict(
        id="story-lucia-ceri-marriage",
        title="Lucia Ceri and the Della Costanza marriage",
        people=["lucia-cherry", "della-costanza-husband", "maria-della-costanza", "gloria-borgese"],
        sources=["src-nana-interview-2026-12-22", "src-1922-verdi-mariotti"],
        confidence="family-story",
        body="Nana said Maria's mother was Lucia Ceri, pronounced Cherry, and that Lucia married a poor man surnamed Della Costanza. The 1922 passenger list names Lucia Della Costanza of Pesaro. Nana thinks a cleric the family met was likely Lucia Ceri's brother.",
    ),
    dict(
        id="story-thomas-borgese-nephew",
        title="Thomas Borgese of Hackensack",
        people=["thomas-borgese-1915", "paul-borgese-1895", "giovanni-borgese-1886", "gloria-borgese"],
        sources=["src-nana-interview-2026-12-22", "src-1972-thomas-borgese-obit-record"],
        confidence="family-story",
        body="Nana said Paolo Borgese kept a relationship with his nephew Thomas Borgese of Hackensack, and that Thomas was the son of a brother who was not Giovanni. She said Thomas had a food importing or exporting business and two sons.",
    ),
    dict(
        id="story-saracco-five-siblings",
        title="Giovanni Saracco's five siblings",
        people=["giovanni-saracco-1903", "saracco-sister-oldest", "pierino-saracco", "pasqualina-saracco", "dina-saracco", "gloria-borgese"],
        sources=["src-nana-interview-2026-12-22"],
        confidence="family-story",
        body="Nana listed Giovanni's five siblings as an unnamed daughter, perhaps Margaret, Peter called Pierino, Pasqualina, Giovanni, and Dina. She identified Dina as Claudina Saracco.",
    ),
    dict(
        id="story-linda-doll-name",
        title="The doll named Linda",
        people=["pasqualina-saracco", "gloria-borgese"],
        sources=["src-nana-interview-2026-12-22"],
        confidence="family-story",
        body="Nana said that while playing dolls she named her doll Linda. Years later, Pasqualina's daughter Anna named a baby sister Linda after that favorite name. Living relatives are named only.",
    ),
    dict(
        id="story-enrico-sister-land",
        title="Enrico Mariotti's sister and the Pesaro land",
        people=["enrico-mariotti-1878", "enrico-mariotti-sister", "gloria-borgese"],
        sources=["src-nana-interview-2026-12-22"],
        confidence="family-story",
        body="Nana said Enrico's parents lived outside Pesaro and left the land to his sister, who had married the neighbor's son. Enrico was unhappy about being cut out, and later forgave them.",
    ),
    dict(
        id="story-noni-wartime-letters",
        title="Noni's wartime letters from northern Italy",
        people=["elisa-mariotti-1907", "gloria-borgese"],
        sources=["src-nana-interview-2026-12-22"],
        confidence="family-story",
        body="Nana said an aunt in northern Italy wrote during World War II about shortages under Mussolini. Elisa sent foods such as coffee and sometimes clothing. The aunt's name is still unknown.",
    ),
    dict(
        id="story-farinella-eight-siblings",
        title="Josephine Farinella's eight siblings",
        people=["josephine-farinella-1904", "peter-farinella-1907", "charlie-farinella", "anthony-farinella", "gloria-borgese"],
        sources=["src-nana-interview-2026-12-22", "src-dad-ancestry-tree"],
        confidence="family-story",
        body="Nana said Josephine was one of eight siblings, five girls and three boys. She named Peter, with a daughter Rose and a son Frank, and said another brother may have been Charlie.",
    ),
    dict(
        id="story-auntie-madeline-unrelated",
        title="Auntie Madeline is not on this tree",
        people=["gloria-borgese"],
        sources=["src-nana-interview-2026-12-22"],
        confidence="family-story",
        body="Nana said Auntie Madeline was the aunt of Dante's mother and is unrelated to the Borgese, Saracco, and Mariotti tree.",
    ),
]
for item in STORIES_DATA:
    write(STORIES / f"{item['id']}.md", story(**item))

write(
    STORIES / "story-paul-birthday-conflict.md",
    story(
        id="story-paul-birthday-conflict",
        title="Paul Borgese's birthday: records and family memory",
        people=["paul-borgese-1895", "gloria-borgese", "thomas-borgese-1929"],
        sources=[
            "src-1942-draft-paul-borgese",
            "src-1938-paul-borgese-naturalization",
            "src-ssdi-paul-borgese",
            "src-bwn-holiday-nana",
            "src-dad-ancestry-tree",
            "src-nana-interview-2026-12-22",
        ],
        confidence="confirmed",
        body="Records say December 15, 1895: the 1942 draft card, the 1938 naturalization petition, and the Social Security Death Index. The Holiday Special says [December 18th was Grandpa's birthday](https://youtu.be/YDgsYOMEG3g?t=494). On December 22, 2026, Nana said she thinks December 18, at least that is when she celebrated it. Both dates stay.",
    ),
)

write(
    STORIES / "story-lucia-cherry-disowned.md",
    story(
        id="story-lucia-cherry-disowned",
        title="Lucia Ceri disowned for marrying a poor man",
        people=["lucia-cherry", "della-costanza-husband", "maria-della-costanza", "gloria-borgese"],
        sources=["src-nana-call-2026-12-05", "src-bwn-ep1-nana", "src-nana-interview-2026-12-22"],
        confidence="family-story",
        body="Nana said Lucia Ceri was born into a wealthy family, was educated, and was disowned because she married a poor man surnamed Della Costanza. Quote from the December 5 call: \"And then she was disowned by the family because she married a poor man.\"",
    ),
)

# source people lists that referenced removed ids
write(
    SOURCES / "src-1930-census-enrico-mariotti.md",
    source(
        id="src-1930-census-enrico-mariotti",
        title="1930 U.S. census index, Manhattan, Enrico Marriotti household",
        type="census",
        date_covered="1930",
        url="https://www.familysearch.org/ark:/61903/1:1:X4K6-6R7",
        people=["enrico-mariotti-1878", "tersilla-mariotti", "raphael-mariotti-1911"],
        confidence="likely",
        body="Index names included Ralph and Tessie. The harvested 1930 census image and later vital records identify those names with Raphael and Tersilla.",
    ),
)
write(
    SOURCES / "src-bwn-ep2-nana.md",
    source(
        id="src-bwn-ep2-nana",
        title="Breakfast with Nana, episode 2, career, education, teaching",
        type="podcast",
        date_covered="2024-09-05",
        url="https://youtu.be/CMMEK5L47no",
        people=["gloria-borgese", "jesse"],
        confidence="family-story",
        body="YouTube episode 2. [A conversation that once mentioned Auntie Madeline](https://youtu.be/CMMEK5L47no?t=4025). Nana later said Auntie Madeline is unrelated to this tree. Living relatives are names only.",
    ),
)

# photos for harvested scans
HARVEST = [
    ("img-elisa-1922-verdi", "assets/records/ancestry/elisa-mariotti-1922-verdi-manifest.jpg", ["elisa-mariotti-1907", "maria-della-costanza"], ["src-1922-verdi-mariotti"], "1922", "Elisa Mariotti Giuseppe Verdi passenger manifest, 1922.", "manifest"),
    ("img-marriage-1925-p1", "assets/records/ancestry/elisa-mariotti-giovanni-saracco-1925-marriage-license-p1.jpg", ["elisa-mariotti-1907", "giovanni-saracco-1903"], ["src-1925-saracco-mariotti-marriage-license"], "1925", "1925 marriage license, Elisa Mariotti and Giovanni Saracco, page 1.", "civil-record"),
    ("img-marriage-1925-p2", "assets/records/ancestry/giovanni-saracco-elisa-mariotti-1925-marriage-license-p2.jpg", ["elisa-mariotti-1907", "giovanni-saracco-1903"], ["src-1925-saracco-mariotti-marriage-license"], "1925", "1925 marriage license, Elisa Mariotti and Giovanni Saracco, page 2.", "civil-record"),
    ("img-elisa-1934-savoia", "assets/records/ancestry/elisa-saracco-1934-conte-di-savoia-manifest.jpg", ["elisa-mariotti-1907"], ["src-1934-elisa-return-trips"], "1934", "Elisa Saracco Conte di Savoia manifest, 1934.", "manifest"),
    ("img-elisa-1944-nat-index", "assets/records/ancestry/elisa-saracco-1944-naturalization-index.jpg", ["elisa-mariotti-1907"], ["src-1942-elisa-naturalization"], "1944", "Elisa Saracco naturalization index.", "civil-record"),
    ("img-enrico-1910-florida", "assets/records/ancestry/enrico-mariotti-1910-florida-manifest.jpg", ["enrico-mariotti-1878"], ["src-harvest-ancestry-scans-2026-12-22"], "1910", "Enrico Mariotti Florida manifest, 1910.", "manifest"),
    ("img-enrico-1915-canada", "assets/records/ancestry/enrico-mariotti-1915-canada-border-crossing.jpg", ["enrico-mariotti-1878"], ["src-1915-enrico-canada-border"], "1915", "Enrico Mariotti Canada border crossing, 1915.", "manifest"),
    ("img-enrico-1918-draft", "assets/records/ancestry/enrico-mariotti-1918-wwi-draft.jpg", ["enrico-mariotti-1878"], ["src-harvest-ancestry-scans-2026-12-22"], "1918", "Enrico Mariotti World War I draft card.", "civil-record"),
    ("img-enrico-1925-census", "assets/records/ancestry/enrico-mariotti-1925-ny-state-census.jpg", ["enrico-mariotti-1878", "maria-della-costanza"], ["src-1925-census-enrico-mariotti"], "1925", "1925 New York State census, Enrico Mariotti household.", "census"),
    ("img-enrico-1929-declaration", "assets/records/ancestry/enrico-mariotti-1929-naturalization-declaration.jpg", ["enrico-mariotti-1878"], ["src-harvest-ancestry-scans-2026-12-22"], "1929", "Enrico Mariotti naturalization declaration, 1929.", "civil-record"),
    ("img-enrico-1930-census", "assets/records/ancestry/enrico-mariotti-1930-census-manhattan.jpg", ["enrico-mariotti-1878", "maria-della-costanza", "guido-mariotti-1904", "elisa-mariotti-1907", "tersilla-mariotti", "raphael-mariotti-1911"], ["src-1930-census-enrico-mariotti-image"], "1930", "1930 U.S. census, Manhattan, Enrico Mariotti household.", "census"),
    ("img-alerot-nat-p2", "assets/records/ancestry/giovanni-alerot-naturalization-p2.jpg", ["giovanni-alerot"], ["src-giovanni-alerot-naturalization"], "1930s", "Giovanni Alerot naturalization papers, page 2.", "civil-record"),
    ("img-giovanni-borgese-1905", "assets/records/ancestry/giovanni-borgese-1905-ellis-island-manifest-misilmeri.jpg", ["giovanni-borgese-1886"], ["src-1905-giovanni-borgese-manifest"], "1905", "Giovanni Borgese Ellis Island manifest, 1905, residence Misilmeri.", "manifest"),
    ("img-giovanni-borgese-1912", "assets/records/ancestry/giovanni-borgese-1912-ellis-island-manifest.jpg", ["giovanni-borgese-1886"], ["src-1912-giovanni-borgese-manifest"], "1912", "Giovanni Borgese Ellis Island manifest, 1912.", "manifest"),
    ("img-saracco-1921-pesaro", "assets/records/ancestry/giovanni-saracco-1921-pesaro-manifest.jpg", ["giovanni-saracco-1903"], ["src-harvest-ancestry-scans-2026-12-22"], "1921", "Giovanni Saracco passenger manifest, 1921.", "manifest"),
    ("img-saracco-1927-ellis", "assets/records/ancestry/giovanni-saracco-1927-ellis-island-manifest.jpg", ["giovanni-saracco-1903"], ["src-1927-giovanni-saracco-manifest"], "1927", "Giovanni Saracco Ellis Island manifest, 1927.", "manifest"),
    ("img-saracco-wwii-draft", "assets/records/ancestry/giovanni-saracco-wwii-draft-card.jpg", ["giovanni-saracco-1903", "elisa-mariotti-1907"], ["src-wwii-draft-john-saracco"], "1942", "World War II draft card for John Saracco, born June 4, 1903.", "civil-record"),
    ("img-farinella-1910-census", "assets/records/ancestry/josephine-farinella-1910-census-manhattan.jpg", ["francesco-farinella", "rosa-leone", "josephine-farinella-1904"], ["src-farinella-censuses-1910-1920"], "1910", "1910 census, Manhattan, Frank Farinella household.", "census"),
    ("img-farinella-1915-census", "assets/records/ancestry/josephine-farinella-1915-ny-state-census.jpg", ["francesco-farinella", "rosa-leone", "josephine-farinella-1904"], ["src-farinella-censuses-1910-1920"], "1915", "1915 New York State census, Frank Farinella household.", "census"),
    ("img-farinella-1920-census", "assets/records/ancestry/josephine-farinella-1920-census-manhattan.jpg", ["francesco-farinella", "rosa-leone", "josephine-farinella-1904"], ["src-farinella-censuses-1910-1920"], "1920", "1920 census, Manhattan, Frank Farinella household.", "census"),
    ("img-josephine-1993-death", "assets/records/ancestry/josephine-farinella-1993-nj-death-index.jpg", ["josephine-farinella-1904"], ["src-1993-josephine-nj-death-index"], "1993", "1993 New Jersey death index, Josephine Farinella Borgese.", "civil-record"),
    ("img-maria-1959-death", "assets/records/ancestry/maria-della-costanza-1959-nyc-death-index.jpg", ["maria-della-costanza"], ["src-1959-maria-mariotti-death-index"], "1959", "1959 New York City death index, Marie Mariotti, Queens, certificate 4399.", "civil-record"),
    ("img-paolo-1921-manifest", "assets/records/ancestry/paolo-borgese-1921-ellis-island-manifest.jpg", ["paul-borgese-1895"], ["src-1921-sofia-paolo-borgese"], "1921", "Paolo Borgese Ellis Island manifest, 1921.", "manifest"),
    ("img-paolo-1961-list", "assets/records/ancestry/paolo-borgese-1961-ny-passenger-list.jpg", ["paul-borgese-1895"], ["src-1961-paolo-passenger-list"], "1961", "Paolo Borgese New York passenger list, 1961.", "manifest"),
    ("img-paolo-1979-death", "assets/records/ancestry/paolo-borgese-1979-nj-death-index.jpg", ["paul-borgese-1895"], ["src-1979-paolo-nj-death-index"], "1979", "1979 New Jersey death index, Paul Borgese, died January 9, 1979.", "civil-record"),
    ("img-paul-1942-draft-harvest", "assets/records/ancestry/paul-borgese-1942-wwii-draft-card.jpg", ["paul-borgese-1895"], ["src-1942-draft-paul-borgese"], "1942", "World War II draft card, Paul Borgese, harvested Ancestry scan.", "civil-record"),
    ("img-paul-1950-census", "assets/records/ancestry/paul-borgese-1950-census-queens.jpg", ["paul-borgese-1895", "josephine-farinella-1904"], ["src-1950-census-borgese"], "1950", "1950 census, Queens, Paul Borgese household.", "census"),
    ("img-paul-nat-index", "assets/records/ancestry/paul-borgese-naturalization-index-card.jpg", ["paul-borgese-1895"], ["src-1938-paul-borgese-naturalization"], "1938", "Paul Borgese naturalization index card.", "civil-record"),
    ("img-paul-nat-p2", "assets/records/ancestry/paul-borgese-naturalization-p2.jpg", ["paul-borgese-1895"], ["src-1938-paul-borgese-naturalization"], "1938", "Paul Borgese naturalization papers, page 2.", "civil-record"),
    ("img-paul-nat-p1", "assets/records/ancestry/paul-borgese-naturalization-petition-p1.jpg", ["paul-borgese-1895"], ["src-1938-paul-borgese-naturalization"], "1938", "Paul Borgese naturalization petition, page 1.", "civil-record"),
    ("img-paul-1940-census", "assets/records/ancestry/paul-borgess-1940-census-manhattan.jpg", ["paul-borgese-1895", "josephine-farinella-1904"], ["src-1940-census-borgese"], "1940", "1940 census, Manhattan, Paul Borgese household.", "census"),
    ("img-ralph-1929-nat", "assets/records/ancestry/ralph-mariotti-1929-naturalization.jpg", ["raphael-mariotti-1911"], ["src-1929-ralph-mariotti-naturalization"], "1929", "Ralph Mariotti naturalization papers, 1929.", "civil-record"),
    ("img-ralph-1962-death", "assets/records/ancestry/ralph-mariotti-1962-nevada-death-certificate.jpg", ["raphael-mariotti-1911", "enrico-mariotti-1878", "maria-della-costanza"], ["src-1962-ralph-mariotti-death"], "1962", "Nevada death certificate, Ralph Mariotti, November 14, 1962.", "civil-record"),
    ("img-ralph-nat-index", "assets/records/ancestry/ralph-mariotti-naturalization-index.jpg", ["raphael-mariotti-1911"], ["src-1929-ralph-mariotti-naturalization"], "1929", "Ralph Mariotti naturalization index card.", "civil-record"),
    ("img-rosa-1940-census", "assets/records/ancestry/rosa-leone-1940-census-manhattan.jpg", ["rosa-leone"], ["src-1940-census-rosa-leone"], "1940", "1940 census, Rosa Leone, Manhattan.", "census"),
    ("img-rosa-nat-index", "assets/records/ancestry/rosa-leone-nyc-naturalization-index.jpg", ["rosa-leone"], ["src-rosa-leone-naturalization-index"], "undated", "Rosa Leone NYC naturalization petition index.", "civil-record"),
    ("img-saracco-1940-census", "assets/records/ancestry/saracco-family-1940-census-queens.jpg", ["giovanni-saracco-1903", "elisa-mariotti-1907"], ["src-1940-census-saracco"], "1940", "1940 census, Queens, Saracco household.", "census"),
    ("img-saracco-1950-census", "assets/records/ancestry/saracco-family-1950-census-queens.jpg", ["giovanni-saracco-1903", "elisa-mariotti-1907"], ["src-1950-census-saracco"], "1950", "1950 census, Queens, Saracco household.", "census"),
    ("img-tersilla-1934-marriage", "assets/records/ancestry/tersilla-mariotti-giovanni-alerot-1934-marriage-license.jpg", ["tersilla-mariotti", "giovanni-alerot"], ["src-1934-tersilla-alerot-marriage"], "1934", "1934 marriage-license index, Tersilla Mariotti.", "civil-record"),
    ("img-tersilla-nat-p1", "assets/records/ancestry/tersilla-mariotti-naturalization-p1.jpg", ["tersilla-mariotti"], ["src-1938-tersilla-naturalization"], "1938", "Tessie Mariotti declaration of intention, January 31, 1938, born Pesaro January 5, 1909.", "civil-record"),
    ("img-thomas-1929-draft", "assets/records/ancestry/thomas-borgese-wwii-draft-card.jpg", ["thomas-borgese-1929"], ["src-wwii-draft-thomas-borgese-1929"], "1942", "World War II draft card for Thomas A. Borgese, born January 21, 1929.", "civil-record"),
    ("img-news-daily-news-1969", "assets/records/newspapers/Daily_News_1969_07_24_69.jpg", ["giovanni-saracco-1903"], ["src-1969-john-saracco-obit"], "1969-07-24", "Daily News, July 24, 1969, John Saracco death notice.", "newspaper"),
    ("img-news-engagement-1972", "assets/records/newspapers/Di_Camillo_Borgese_engagement_Thomas_and_Rosalia_Borgese_son_Peter.jpg", ["thomas-borgese-1915", "peter-anthony-borgese", "rosalia-borgese-hackensack"], ["src-1972-dicamillo-borgese-engagement"], "1972-08-11", "1972 engagement notice naming Peter Borgese, son of Thomas and Rosalia.", "newspaper"),
    ("img-news-regents-paul-j", "assets/records/newspapers/Paul_J_Borgese_Queens_Regents_Scholarship_Awards_alternate_John_Adams_HS_Ozone_Park.jpg", ["paul-borgese"], ["src-paul-j-regents-clipping"], "undated", "Queens Regents Scholarship listing naming Paul J. Borgese as an alternate.", "newspaper"),
    ("img-news-record-1972-10-12-17", "assets/records/newspapers/The_Record_1972_10_12_17.jpg", ["thomas-borgese-1915"], ["src-1972-thomas-borgese-obit-record"], "1972-10-12", "The Record, October 12, 1972, page with Thomas Borgese notice.", "newspaper"),
    ("img-news-record-1972-10-12-40", "assets/records/newspapers/The_Record_1972_10_12_40.jpg", ["thomas-borgese-1915"], ["src-1972-thomas-borgese-obit-record"], "1972-10-12", "The Record, October 12, 1972, Thomas Borgese obituary page.", "newspaper"),
    ("img-news-record-1972-10-13-15", "assets/records/newspapers/The_Record_1972_10_13_15.jpg", ["thomas-borgese-1915"], ["src-1972-thomas-borgese-obit-record"], "1972-10-13", "The Record, October 13, 1972, Thomas Borgese notice.", "newspaper"),
    ("img-news-record-1972-10-13-24", "assets/records/newspapers/The_Record_1972_10_13_24.jpg", ["thomas-borgese-1915"], ["src-1972-thomas-borgese-obit-record"], "1972-10-13", "The Record, October 13, 1972, additional Thomas Borgese notice.", "newspaper"),
    ("img-news-star-ledger-1972", "assets/records/newspapers/Thomas_Borgese_death_notice_Star_Ledger_Oct_12_1972.jpg", ["thomas-borgese-1915"], ["src-1972-thomas-borgese-obit-star-ledger"], "1972-10-12", "Star-Ledger, October 12, 1972, Thomas Borgese death notice.", "newspaper"),
    ("img-news-record-obit-1972", "assets/records/newspapers/Thomas_Borgese_obituary_The_Record_Oct_12_1972_p40.jpg", ["thomas-borgese-1915"], ["src-1972-thomas-borgese-obit-record"], "1972-10-12", "The Record, October 12, 1972, Thomas Borgese obituary.", "newspaper"),
]

catalog = []
for pid, file, people, sources, date, caption, kind in HARVEST:
    write(
        PHOTOS / f"{pid}.md",
        photo(
            id=pid,
            file=file,
            people=people,
            sources=sources,
            date_approx=date,
            caption=caption,
            confidence="confirmed",
        ),
    )
    catalog.append(
        {
            "id": pid,
            "file": file,
            "people": people,
            "sources": sources,
            "date": date,
            "caption": caption,
            "kind": kind,
            "recordType": kind,
            "harvested": True,
        }
    )

# existing photos already in the repo
for path in sorted(PHOTOS.glob("img-*.md")):
    if path.stem in {item["id"] for item in catalog}:
        continue
    text = path.read_text(encoding="utf-8")
    # keep existing catalog entries from companion files
    file_line = next((line.split(": ", 1)[1] for line in text.splitlines() if line.startswith("file: ")), "")
    caption_line = next((line.split(": ", 1)[1].strip('"') for line in text.splitlines() if line.startswith("caption: ")), path.stem)
    catalog.append(
        {
            "id": path.stem,
            "file": file_line,
            "people": [],
            "sources": [],
            "date": "",
            "caption": caption_line,
            "kind": "photo",
            "recordType": "photo",
            "harvested": False,
        }
    )

(DATA / "artifacts.json").write_text(json.dumps(catalog, indent=2) + "\n", encoding="utf-8")

# remove superseded people
for stale in ["tessie-1930.md", "ralph-1930.md", "farinella-brother-1.md", "farinella-brother-2.md", "auntie-madeline.md"]:
    target = PEOPLE / stale
    if target.exists():
        target.unlink()

# groups
write(
    DATA / "groups.json",
    json.dumps(
        {
            "unplaced": [
                {"id": "lucci", "note": "Likely one of Nana's grandchildren. The notes do not say which parent."},
                {"id": "joe-cousin", "note": "A cousin on the Mariotti side. No last name was given. Name only."},
                {"id": "fran-cousin", "note": "Nana called Fran Joe's sister, a cousin on the Mariotti side. No last name was given. Name only."},
                {"id": "jesse", "note": "Living. Name only. Named in a story about a photograph with Tom. No parent is stated on this page."},
            ]
        },
        indent=2,
    )
    + "\n",
)

print("updated encyclopedia files")
print("harvest photos", len(HARVEST))
print("catalog", len(catalog))
