"""
Add YouTube trailer view counts to the Netflix 2023 top-10 films data.

    tmdb_id --TMDB /videos (en + original language + untagged)--> official
            YouTube trailer IDs --YouTube videos.list (50 per call)--> views

For each film the most-viewed official trailer wins. Every input row is kept
(one row per country / week / rank) and gets three new columns:
most_viewed_video_id, most_viewed_views and trailer_status.

Same cache-first, resumable design as fetch_trailers.py, with its own caches
so the IMDb caches (and build_subset.py's stats_pulled_on) are left alone:
    raw/tmdb_netflix/{tmdb_id}.json      TMDB videos, one file per film
    raw/youtube_netflix/batch_NNNN.json  YouTube stats, 50 IDs per batch
Rerun after an interruption or a YouTube quota stop (exit code 2).

Usage (from the repo root):
    python pipeline/fetch_netflix_trailers.py
"""

import csv
import json
import logging
import os
import sys
from collections import Counter
from pathlib import Path

from dotenv import load_dotenv

from fetch_trailers import (
    APIError, QuotaExceeded, REPO_ROOT, TMDB_BASE,
    fetch_youtube, get_json, tmdb_auth, trailer_candidates, video_info, write_atomic,
)

PIPELINE_DIR = Path(__file__).resolve().parent
INPUT_CSV = PIPELINE_DIR / "input" / "netflix_2023_films_enriched.csv"  # read-only
OUTPUT_CSV = PIPELINE_DIR / "output" / "final_project_data.csv"
TMDB_CACHE = PIPELINE_DIR / "raw" / "tmdb_netflix"
YT_CACHE = PIPELINE_DIR / "raw" / "youtube_netflix"

NEW_COLUMNS = ["most_viewed_video_id", "most_viewed_views", "trailer_status"]

log = logging.getLogger("fetch_netflix_trailers")


def video_languages(original_language):
    """English, the film's original language, and trailers with no language tag."""
    langs = ["en"]
    if original_language and original_language != "en":
        langs.append(original_language)
    return langs + ["null"]


def fetch_tmdb_videos(tmdb_id, original_language, auth_params, auth_headers):
    """Return the cached record for one film, fetching it if missing."""
    path = TMDB_CACHE / f"{tmdb_id}.json"
    if path.exists():
        return json.loads(path.read_text(encoding="utf-8"))

    langs = video_languages(original_language)
    try:
        videos = get_json(f"{TMDB_BASE}/movie/{tmdb_id}/videos",
                          params={**auth_params, "language": "en-US",
                                  "include_video_language": ",".join(langs)},
                          headers=auth_headers, label=f"TMDB videos {tmdb_id}")
    except APIError as e:
        if e.status != 404:
            raise
        videos = None  # TMDB has no such movie: cache it so it isn't re-requested

    record = {"tmdb_id": tmdb_id, "video_languages": langs, "videos": videos}
    write_atomic(path, json.dumps(record, indent=2))
    return record


def film_result(record, yt_items):
    """Return (video_id, views, status) for one film. Missing values are None."""
    if record is None:
        return None, None, "fetch_error"  # TMDB request failed; rerun to retry
    if record["videos"] is None:
        return None, None, "no_tmdb_match"
    candidate_ids, _ = trailer_candidates(record)
    if not candidate_ids:
        return None, None, "no_trailer"
    available = [video_info(yt_items[v]) for v in candidate_ids if v in yt_items]
    if not available:
        return None, None, "video_unavailable"
    best = max(available, key=lambda v: v["views"] if v["views"] is not None else -1)
    if best["views"] is None:
        return best["id"], None, "views_hidden"
    return best["id"], best["views"], "ok"


def main():
    logging.basicConfig(level=logging.INFO, format="%(asctime)s %(levelname)s %(message)s",
                        datefmt="%H:%M:%S")
    load_dotenv(REPO_ROOT / ".env")
    tmdb_key, yt_key = os.getenv("TMDB_API_KEY"), os.getenv("YOUTUBE_API_KEY")
    missing = [name for name, val in [("TMDB_API_KEY", tmdb_key), ("YOUTUBE_API_KEY", yt_key)]
               if not val]
    if missing:
        log.error("Missing from %s: %s", REPO_ROOT / ".env", ", ".join(missing))
        return 1

    for d in (TMDB_CACHE, YT_CACHE, OUTPUT_CSV.parent):
        d.mkdir(parents=True, exist_ok=True)
    with INPUT_CSV.open(newline="", encoding="utf-8") as f:
        reader = csv.DictReader(f)
        in_columns = reader.fieldnames
        rows = list(reader)

    # One lookup per unique film (rows without a tmdb_id are "no match" rows).
    films = {}
    for row in rows:
        tmdb_id = row["tmdb_id"].strip()
        if tmdb_id:
            films.setdefault(tmdb_id, row["original_language"].strip())

    # Stage 1: TMDB
    auth_params, auth_headers = tmdb_auth(tmdb_key)
    records = {}
    for n, (tmdb_id, lang) in enumerate(films.items(), 1):
        try:
            records[tmdb_id] = fetch_tmdb_videos(tmdb_id, lang, auth_params, auth_headers)
        except APIError as e:
            if e.status == 401:
                log.error("TMDB rejected the API key (HTTP 401). Check TMDB_API_KEY.")
                return 1
            log.warning("%s (will retry on next run)", e)
            records[tmdb_id] = None
        if n % 250 == 0 or n == len(films):
            log.info("TMDB: %d/%d films", n, len(films))

    # Stage 2: YouTube
    all_ids = {vid for r in records.values() if r for vid in trailer_candidates(r)[0]}
    try:
        yt_items = fetch_youtube(all_ids, yt_key, cache_dir=YT_CACHE)
    except QuotaExceeded:
        return 2
    except APIError as e:
        log.error("%s. Stopping; rerun to resume from cache.", e)
        return 1

    # Stage 3: output. Every input row is kept; None is written as an empty cell.
    results = {tid: film_result(rec, yt_items) for tid, rec in records.items()}
    no_id = (None, None, "no_tmdb_match")
    out_rows = []
    for row in rows:
        vid, views, status = results.get(row["tmdb_id"].strip(), no_id)
        out_rows.append({**row, "most_viewed_video_id": vid,
                         "most_viewed_views": views, "trailer_status": status})

    tmp = OUTPUT_CSV.with_name(OUTPUT_CSV.name + ".tmp")
    with tmp.open("w", newline="", encoding="utf-8") as f:
        writer = csv.DictWriter(f, fieldnames=in_columns + NEW_COLUMNS)
        writer.writeheader()
        writer.writerows(out_rows)
    os.replace(tmp, OUTPUT_CSV)

    film_counts = Counter(status for _, _, status in results.values())
    log.info("Done. Wrote %s (%d rows)", OUTPUT_CSV.relative_to(REPO_ROOT), len(out_rows))
    log.info("  films with tmdb_id:  %d", len(films))
    for status in ("ok", "no_trailer", "video_unavailable", "views_hidden",
                   "no_tmdb_match", "fetch_error"):
        if film_counts[status]:
            log.info("  %-18s %d", status + ":", film_counts[status])
    log.info("  rows without tmdb_id: %d", sum(1 for r in rows if not r["tmdb_id"].strip()))
    return 0


if __name__ == "__main__":
    sys.exit(main())
