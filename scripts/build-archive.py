#!/usr/bin/env python3
"""Compile data/archive.json for the five-view archive app."""

from __future__ import annotations

import json
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
DATA = ROOT / "data"

BRANCHES = {
    "borgese": {
        "label": "Borgese",
        "color": "#7D8F69",
        "ids": {
            "tommaso-borgese-misilmeri", "angela-portanova", "giovanni-borgese-1886",
            "paul-borgese-1895", "borgese-brother-of-paul", "paul-sibling-unknown",
            "thomas-borgese-1915", "rosalia-borgese-hackensack", "thomas-borgese-1929",
            "joseph-borgese", "peter-anthony-borgese", "anna-borgese-misilmeri",
            "anna-borgese-early-1900s", "antonino-borgese", "borgese-ocello",
            "rosalia-ocello", "giuseppe-ocello",
        },
    },
    "farinella": {
        "label": "Farinella",
        "color": "#6E8494",
        "ids": {
            "francesco-farinella", "rosa-leone", "josephine-farinella-1904",
            "florence-farinella", "mary-farinella", "nympha-farinella",
            "francis-farinella", "peter-farinella-1907", "anthony-farinella",
            "charlie-farinella", "josephine-citta-farinella-1911",
            "rosalia-farinella-1877", "rose-farinella-peter", "frank-farinella-peter",
        },
    },
    "saracco": {
        "label": "Saracco",
        "color": "#B56A4A",
        "ids": {
            "francesco-saracco", "angelo-saracco", "palmerina-soave",
            "giovanni-saracco-1903", "pierino-saracco", "saracco-sister-oldest",
            "pasqualina-saracco", "dina-saracco", "carlo-mirto",
            "mario-lovisolo", "anna-lovisolo", "linda-lovisolo",
            "danielle-ronga", "theresa-ronga-clutz", "palma-ronga",
        },
    },
    "mariotti": {
        "label": "Mariotti",
        "color": "#C4A574",
        "ids": {
            "fortunato-mariotti", "filomena-mariotti", "enrico-mariotti-1878",
            "enrico-mariotti-sister", "maria-della-costanza", "lucia-cherry",
            "della-costanza-husband", "guido-mariotti-1904", "elisa-mariotti-1907",
            "tersilla-mariotti", "raphael-mariotti-1911", "giovanni-alerot",
            "delia-mariotti",
        },
    },
    "tontini": {
        "label": "Tontini",
        "color": "#8A7560",
        "ids": {
            "giuseppe-tontini-1890", "walter-p-tontini-1915",
            "ugo-stephen-tontini-1919", "eside-margaret-vagnini-1919",
            "joseph-p-tontini", "stephen-hugo-tontini", "francis-tontini",
            "montreal-tontini-cousin",
        },
    },
}

PLACE_ALIASES = {
    "manhattan": "Manhattan, New York",
    "manhattan, new york": "Manhattan, New York",
    "queens": "Queens, New York",
    "queens, new york": "Queens, New York",
    "new york": "New York City",
    "new york city": "New York City",
    "hackensack": "Hackensack, New Jersey",
    "hackensack, new jersey": "Hackensack, New Jersey",
    "woods hole": "Woods Hole, Massachusetts",
    "woods hole, massachusetts": "Woods Hole, Massachusetts",
    "falmouth, massachusetts": "Falmouth, Massachusetts",
    "castelnuovo belbo": "Castelnuovo Belbo",
    "misilmeri": "Misilmeri",
    "pesaro": "Pesaro",
    "cattolica": "Cattolica",
    "palermo": "Palermo",
    "astoria, new york": "Astoria, New York",
    "rego park, new york": "Rego Park, New York",
    "las vegas": "Las Vegas, Nevada",
    "las vegas, nevada": "Las Vegas, Nevada",
    "pinelawn, new york": "Pinelawn, New York",
    "east farmingdale, new york": "East Farmingdale, New York",
    "hempstead, new york": "Hempstead, New York",
    "middle village, queens, new york": "Queens, New York",
    "italy": "Italy",
}


def load_json(name: str):
    return json.loads((DATA / name).read_text(encoding="utf-8"))


def branch_for(pid: str) -> str:
    for key, info in BRANCHES.items():
        if pid in info["ids"]:
            return key
    return "borgese"


def parse_photo(path: Path) -> dict:
    text = path.read_text(encoding="utf-8")
    meta = {}
    current = None
    body = ""
    if text.startswith("---"):
        _, raw, body = text.split("---", 2)
        for line in raw.splitlines():
            if line.startswith("  - ") and current:
                meta.setdefault(current, []).append(line[4:].strip())
                continue
            if ":" in line:
                key, rest = line.split(":", 1)
                key = key.strip()
                rest = rest.strip().strip('"')
                if rest == "":
                    meta[key] = []
                    current = key
                else:
                    meta[key] = rest
                    current = None
    return meta


def year_of(value) -> int | None:
    if not value:
        return None
    match = re.search(r"(1[6-9]\d{2}|20\d{2})", str(value))
    return int(match.group(1)) if match else None


def main() -> None:
    index = load_json("public-index.json")
    maps = load_json("map.json")
    people = index["people"]
    sources = {item["id"]: item for item in index["sources"]}
    stories = index["stories"]

    people_out = []
    for person in people:
        item = dict(person)
        item["branch"] = branch_for(person["id"])
        if person.get("living"):
            item.pop("birth_date", None)
            item.pop("death_date", None)
            item.pop("birth_place", None)
            item.pop("death_place", None)
        people_out.append(item)

    artifacts = []
    seen_files = set()
    for path in sorted((DATA / "photos").glob("img-*.md")):
        meta = parse_photo(path)
        file_path = meta.get("file") or ""
        if not file_path or file_path in seen_files:
            continue
        if not (ROOT / file_path).exists():
            continue
        seen_files.add(file_path)
        people_ids = meta.get("people") or []
        if isinstance(people_ids, str):
            people_ids = [people_ids]
        source_ids = meta.get("sources") or []
        if isinstance(source_ids, str):
            source_ids = [source_ids]
        kind = "photo"
        lower = file_path.lower()
        if "/ancestry/" in lower:
            kind = "ancestry"
        elif "/newspapers/" in lower or "/obits/" in lower:
            kind = "newspaper"
        elif "/records/" in lower:
            kind = "record"
        elif "/graves/" in lower:
            kind = "gravestone"
        elif "/places/" in lower or "/ships/" in lower:
            kind = "place"
        branch = branch_for(people_ids[0]) if people_ids else "borgese"
        artifacts.append(
            {
                "id": meta.get("id") or path.stem,
                "file": file_path,
                "title": meta.get("caption") or path.stem,
                "caption": meta.get("caption") or "",
                "date": meta.get("date_approx") or "",
                "people": people_ids,
                "sources": source_ids,
                "confidence": meta.get("confidence") or "confirmed",
                "kind": kind,
                "branch": branch,
                "harvested": "/ancestry/" in lower or "/newspapers/" in lower,
            }
        )

    coords = {}
    for place in maps.get("places") or []:
        coords[place["name"].lower()] = {
            "lat": place["lat"],
            "lng": place["lng"],
            "region": place.get("region") or "",
        }
    extra_coords = {
        "new york city": {"lat": 40.7128, "lng": -74.0060, "region": "New York"},
        "manhattan, new york": {"lat": 40.7831, "lng": -73.9712, "region": "New York City"},
        "queens, new york": {"lat": 40.7282, "lng": -73.7949, "region": "New York City"},
        "hackensack, new jersey": {"lat": 40.8859, "lng": -74.0435, "region": "Bergen County"},
        "woods hole, massachusetts": {"lat": 41.5265, "lng": -70.6731, "region": "Falmouth"},
        "falmouth, massachusetts": {"lat": 41.5515, "lng": -70.6148, "region": "Cape Cod"},
        "las vegas, nevada": {"lat": 36.1699, "lng": -115.1398, "region": "Nevada"},
        "pinelawn, new york": {"lat": 40.7456, "lng": -73.3912, "region": "Long Island"},
        "east farmingdale, new york": {"lat": 40.7293, "lng": -73.4271, "region": "Long Island"},
        "hempstead, new york": {"lat": 40.7062, "lng": -73.6187, "region": "Long Island"},
        "astoria, new york": {"lat": 40.7644, "lng": -73.9235, "region": "Queens"},
        "rego park, new york": {"lat": 40.7256, "lng": -73.8526, "region": "Queens"},
        "italy": {"lat": 42.5, "lng": 12.5, "region": "Italy"},
        "palermo": {"lat": 38.1157, "lng": 13.3615, "region": "Sicily"},
        "fano": {"lat": 43.8405, "lng": 13.0167, "region": "Marche, Italy"},
        "fano, italy": {"lat": 43.8405, "lng": 13.0167, "region": "Marche, Italy"},
        "pesaro, italy": {"lat": 43.9098, "lng": 12.9131, "region": "Marche, Italy"},
        "derby, connecticut": {"lat": 41.3207, "lng": -73.0890, "region": "New Haven County, Connecticut"},
        "montreal": {"lat": 45.5019, "lng": -73.5674, "region": "Quebec, Canada"},
    }
    coords.update(extra_coords)

    places = {}
    for person in people_out:
        if person.get("living"):
            continue
        for raw in person.get("places") or []:
            key = PLACE_ALIASES.get(raw.lower(), raw)
            bucket = places.setdefault(
                key,
                {
                    "id": re.sub(r"[^a-z0-9]+", "-", key.lower()).strip("-"),
                    "name": key,
                    "people": [],
                    "events": [],
                    "artifacts": [],
                },
            )
            if person["id"] not in bucket["people"]:
                bucket["people"].append(person["id"])
            if person.get("birth_place") and raw.lower() in person.get("birth_place", "").lower():
                bucket["events"].append(
                    {
                        "personId": person["id"],
                        "label": "Birth place",
                        "confidence": person.get("confidence"),
                    }
                )
            if person.get("death_place") and raw.lower() in person.get("death_place", "").lower():
                bucket["events"].append(
                    {
                        "personId": person["id"],
                        "label": "Death place",
                        "confidence": person.get("confidence"),
                    }
                )

    for artifact in artifacts:
        for pid in artifact["people"]:
            person = next((item for item in people_out if item["id"] == pid), None)
            if not person or person.get("living"):
                continue
            for raw in person.get("places") or []:
                key = PLACE_ALIASES.get(raw.lower(), raw)
                if key in places and artifact["id"] not in places[key]["artifacts"]:
                    places[key]["artifacts"].append(artifact["id"])

    leads_path = DATA / "leads.json"
    leads_doc = json.loads(leads_path.read_text(encoding="utf-8")) if leads_path.exists() else {"leads": []}
    leads = leads_doc.get("leads") or []
    people_ids = {person["id"] for person in people_out}
    for lead in leads:
        for pid in lead.get("person_ids") or []:
            if pid not in people_ids:
                raise SystemExit(f"lead {lead.get('id')} cites missing person {pid}")
        for raw in lead.get("places") or []:
            key = PLACE_ALIASES.get(raw.lower(), raw.split(",")[0].strip() if raw.lower().endswith(", italy") else raw)
            if raw.lower() in {"pesaro, italy"}:
                key = "Pesaro"
            if raw.lower() in {"fano, italy", "fano"}:
                key = "Fano"
            places.setdefault(
                key,
                {
                    "id": re.sub(r"[^a-z0-9]+", "-", key.lower()).strip("-"),
                    "name": key,
                    "people": [],
                    "events": [],
                    "artifacts": [],
                },
            )

    required = [
        "Misilmeri",
        "Castelnuovo Belbo",
        "Pesaro",
        "Fano",
        "New York City",
        "Manhattan, New York",
        "Queens, New York",
        "Hackensack, New Jersey",
        "Woods Hole, Massachusetts",
    ]
    for name in required:
        places.setdefault(
            name,
            {
                "id": re.sub(r"[^a-z0-9]+", "-", name.lower()).strip("-"),
                "name": name,
                "people": [],
                "events": [],
                "artifacts": [],
            },
        )

    place_list = []
    for name, item in places.items():
        lookup = coords.get(name.lower()) or coords.get(name.split(",")[0].lower())
        if not lookup:
            continue
        item["lat"] = lookup["lat"]
        item["lng"] = lookup["lng"]
        item["region"] = lookup.get("region") or ""
        place_list.append(item)
    place_list.sort(key=lambda item: item["name"])

    timeline = []
    for person in people_out:
        if person.get("living"):
            continue
        if person.get("birth_date"):
            timeline.append(
                {
                    "id": f"birth-{person['id']}",
                    "year": year_of(person["birth_date"]),
                    "date": person["birth_date"],
                    "title": f"{person['name'].split(' (')[0]} is born",
                    "text": person.get("summary") or "",
                    "people": [person["id"]],
                    "confidence": person.get("confidence"),
                    "kind": "event",
                    "branch": person["branch"],
                    "sources": person.get("sources") or [],
                }
            )
        if person.get("death_date"):
            timeline.append(
                {
                    "id": f"death-{person['id']}",
                    "year": year_of(person["death_date"]),
                    "date": person["death_date"],
                    "title": f"{person['name'].split(' (')[0]} dies",
                    "text": person.get("death_place") or "",
                    "people": [person["id"]],
                    "confidence": person.get("confidence"),
                    "kind": "event",
                    "branch": person["branch"],
                    "sources": person.get("sources") or [],
                }
            )
    for story in stories:
        living_only = all(
            next((p.get("living") for p in people_out if p["id"] == pid), False)
            for pid in story.get("people") or ["x"]
        )
        if living_only:
            continue
        timeline.append(
            {
                "id": story["id"],
                "year": None,
                "date": "",
                "title": story["title"],
                "text": story.get("body") or "",
                "people": [pid for pid in story.get("people") or []],
                "confidence": story.get("confidence"),
                "kind": "story",
                "branch": branch_for((story.get("people") or ["paul-borgese-1895"])[0]),
                "sources": story.get("sources") or [],
            }
        )
    timeline.sort(key=lambda item: (item["year"] is None, item["year"] or 9999, item["title"]))

    research_notes = [
        {
            "id": "hint-guido-1937-marriage",
            "title": "Unverified lead: Guido Mariotti 1937 marriage index",
            "text": "A New York State marriage index lists Guido Mariotti married Delia Tamburini on 21 January 1937, certificate 1392. Index only, no parents listed. Not treated as confirmed.",
            "url": "https://www.ancestry.com/search/collections/61632/records/4061077",
            "confidence": "unverified",
        },
        {
            "id": "hint-giovanni-1930-bronx",
            "title": "Unverified lead: 1930 Bronx Giovanni Sarracco census",
            "text": "A 1930 census hint lists Giovanni Sarracco as a boarder in the Bronx. Dates differ from Giovanni Saracco (1903-1969). Not treated as confirmed.",
            "url": "https://www.ancestry.com/search/collections/6224/records/30534468",
            "confidence": "unverified",
        },
        {
            "id": "hint-enrico-1930-marriage",
            "title": "Unverified lead: 1930 Manhattan Enrico Mariotti marriage index",
            "text": "A New York City marriage index lists an Enrico Mariotti marrying Ada Bellochio on 25 September 1930. Likely a different man, because Maria Della Costanza died in 1959 as Marie Mariotti. Not treated as confirmed.",
            "url": "https://www.ancestry.com/search/collections/9105/records/3693614",
            "confidence": "unverified",
        },
    ]

    archive = {
        "title": "Borgese Family Archive",
        "privacy": index["privacy"],
        "branches": {
            key: {"label": info["label"], "color": info["color"]}
            for key, info in BRANCHES.items()
        },
        "people": people_out,
        "sources": index["sources"],
        "stories": stories,
        "artifacts": artifacts,
        "places": place_list,
        "timeline": timeline,
        "researchNotes": research_notes,
        "leads": leads,
        "openQuestions": index.get("open_questions") or "",
        "defaultRoot": "dante-borgese",
    }
    (DATA / "archive.json").write_text(json.dumps(archive, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
    print(f"archive people={len(people_out)} artifacts={len(artifacts)} places={len(place_list)} timeline={len(timeline)} leads={len(leads)}")


if __name__ == "__main__":
    main()
