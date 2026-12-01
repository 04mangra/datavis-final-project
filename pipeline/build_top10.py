"""
Build the "Top 10 Movies in the US" row for the story's opening.

    output/final_project_data.csv --rank films by US rank points-->
        top 10 films + weeks in the US Top 10 + countries reached + trailer views
        + TMDB poster (portrait) and textless backdrop (landscape)
    --> output/top10_films.csv and static/top10/{tmdb_id}-{poster,backdrop}.jpg

Read-only input: output/final_project_data.csv (from fetch_netflix_trailers.py).
Cache-first like the other scripts: TMDB details + image lists are saved to
raw/tmdb_netflix_details/{tmdb_id}.json, and an image already on disk is never
downloaded again. YouTube is never called.

Usage (from the repo root):
    python pipeline/build_top10.py
    cp pipeline/output/top10_films.csv static/data/   # publish to the app
"""

import csv
import json
import logging
import os
import sys
from collections import Counter, defaultdict
from pathlib import Path

from dotenv import load_dotenv

from fetch_trailers import APIError, REPO_ROOT, TMDB_BASE, get_json, session, tmdb_auth, write_atomic

PIPELINE_DIR = Path(__file__).resolve().parent
INPUT_CSV = PIPELINE_DIR / "output" / "final_project_data.csv"  # read-only
OUTPUT_CSV = PIPELINE_DIR / "output" / "top10_films.csv"
DETAILS_CACHE = PIPELINE_DIR / "raw" / "tmdb_netflix_details"
IMAGE_DIR = REPO_ROOT / "static" / "top10"

TMDB_IMG = "https://image.tmdb.org/t/p"
POSTER_SIZE, BACKDROP_SIZE = "w500", "w1280"
TOP_N = 10
COUNTRY = "US"  # whose weekly Top 10 is ranked

COLUMNS = [
    "rank", "tmdb_id", "title", "points", "weeks_in_top10", "weeks_at_1", "n_countries",
    "most_viewed_views", "most_viewed_video_id", "trailer_status",
    "poster", "backdrop",
]

log = logging.getLogger("build_top10")


def rank_films(rows):
    """Top films in COUNTRY's weekly Top 10 by rank points.

    Each week a film earns 11 - rank points (10 at #1 down to 1 at #10), summed over
    the year. Ties are broken by weeks in the Top 10, then title. n_countries counts
    every country whose Top 10 the film reached, worldwide.
    """
    points, weeks, at_one, countries, info = Counter(), Counter(), Counter(), defaultdict(set), {}
    for row in rows:
        tid = row["tmdb_id"].strip()
        if not tid:
            continue
        countries[tid].add(row["country_iso2"])
        if row["country_iso2"] != COUNTRY:
            continue
        info.setdefault(tid, row)
        rank = int(row["weekly_rank"])
        points[tid] += 11 - rank
        weeks[tid] += 1
        if rank == 1:
            at_one[tid] += 1
    ranked = sorted(points, key=lambda t: (-points[t], -weeks[t], info[t]["show_title"]))
    return [{"tmdb_id": t, "points": points[t], "weeks_in_top10": weeks[t], "weeks_at_1": at_one[t],
             "n_countries": len(countries[t]), "row": info[t]} for t in ranked[:TOP_N]]


def fetch_details(tmdb_id, auth_params, auth_headers):
    path = DETAILS_CACHE / f"{tmdb_id}.json"
    if path.exists():
        return json.loads(path.read_text(encoding="utf-8"))
    details = get_json(f"{TMDB_BASE}/movie/{tmdb_id}",
                       params={**auth_params, "append_to_response": "images",
                               "include_image_language": "en,null"},
                       headers=auth_headers, label=f"TMDB details {tmdb_id}")
    write_atomic(path, json.dumps(details, indent=2))
    return details


def pick_backdrop(details):
    """Prefer a textless backdrop (no language tag), most-voted first."""
    backdrops = (details.get("images") or {}).get("backdrops") or []
    textless = [b for b in backdrops if b.get("iso_639_1") is None and b.get("file_path")]
    if textless:
        return max(textless, key=lambda b: (b.get("vote_average") or 0, b.get("vote_count") or 0))["file_path"]
    return details.get("backdrop_path")


def download(file_path, size, dest):
    """Save one TMDB image unless it is already on disk. Returns True on success."""
    if dest.exists():
        return True
    if not file_path:
        return False
    try:
        resp = session.get(f"{TMDB_IMG}/{size}{file_path}", timeout=30)
    except Exception as e:  # message deliberately omits the URL and exception text
        log.warning("image download failed for %s (%s)", dest.name, type(e).__name__)
        return False
    if resp.status_code != 200:
        log.warning("image download failed for %s (HTTP %d)", dest.name, resp.status_code)
        return False
    tmp = dest.with_name(dest.name + ".tmp")
    tmp.write_bytes(resp.content)
    os.replace(tmp, dest)
    return True


def main():
    logging.basicConfig(level=logging.INFO, format="%(asctime)s %(levelname)s %(message)s",
                        datefmt="%H:%M:%S")
    load_dotenv(REPO_ROOT / ".env")
    tmdb_key = os.getenv("TMDB_API_KEY")
    if not tmdb_key:
        log.error("Missing from %s: TMDB_API_KEY", REPO_ROOT / ".env")
        return 1
    for d in (DETAILS_CACHE, IMAGE_DIR, OUTPUT_CSV.parent):
        d.mkdir(parents=True, exist_ok=True)

    with INPUT_CSV.open(newline="", encoding="utf-8") as f:
        top = rank_films(csv.DictReader(f))

    auth_params, auth_headers = tmdb_auth(tmdb_key)
    out = []
    for rank, film in enumerate(top, 1):
        tid, row = film["tmdb_id"], film["row"]
        try:
            details = fetch_details(tid, auth_params, auth_headers)
        except APIError as e:
            log.error("%s. Stopping; rerun to resume from cache.", e)
            return 1
        poster_file = IMAGE_DIR / f"{tid}-poster.jpg"
        backdrop_file = IMAGE_DIR / f"{tid}-backdrop.jpg"
        has_poster = download(details.get("poster_path"), POSTER_SIZE, poster_file)
        has_backdrop = download(pick_backdrop(details), BACKDROP_SIZE, backdrop_file)
        out.append({
            "rank": rank, "tmdb_id": tid, "title": row["show_title"],
            "points": film["points"], "weeks_in_top10": film["weeks_in_top10"],
            "weeks_at_1": film["weeks_at_1"], "n_countries": film["n_countries"],
            "most_viewed_views": row["most_viewed_views"] or None,
            "most_viewed_video_id": row["most_viewed_video_id"] or None,
            "trailer_status": row["trailer_status"],
            "poster": f"/top10/{poster_file.name}" if has_poster else None,
            "backdrop": f"/top10/{backdrop_file.name}" if has_backdrop else None,
        })
        log.info("%2d. %s (%d points, %d weeks in the %s Top 10)",
                 rank, row["show_title"], film["points"], film["weeks_in_top10"], COUNTRY)

    tmp = OUTPUT_CSV.with_name(OUTPUT_CSV.name + ".tmp")
    with tmp.open("w", newline="", encoding="utf-8") as f:
        writer = csv.DictWriter(f, fieldnames=COLUMNS)
        writer.writeheader()
        writer.writerows(out)
    os.replace(tmp, OUTPUT_CSV)
    log.info("Done. Wrote %s", OUTPUT_CSV.relative_to(REPO_ROOT))
    return 0


if __name__ == "__main__":
    sys.exit(main())
