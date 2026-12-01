"""Download the images used on the story page: TMDB posters for the poster wall and
YouTube trailer thumbnails for the phone illustrations.

Run from the project root, with TMDB_API_KEY set in .env:
    python3 pipeline/fetch_posters.py

Writes static/posters/<tmdb_id>.jpg for each film below, and
static/thumbs/<youtube_id>.jpg for each trailer on the phones. The page falls back to
a typographic poster or a plain thumbnail when a file is missing.
"""
import sys
from pathlib import Path

import requests
from dotenv import load_dotenv
import os

from fetch_trailers import REPO_ROOT, TMDB_BASE, tmdb_auth

# Films on the poster wall (country -> biggest local hit), by TMDB id.
FILMS = {
    849869: "Kill Boksoon",
    881764: "Girls to Buy",
    1057914: "Hustler vs Scammer",
    778946: "Mission Majnu",
    611359: "Tu Jhoothi Main Makkaar",  # comparison page after the map
}
IMAGE_BASE = "https://image.tmdb.org/t/p/w500"
OUT_DIR = REPO_ROOT / "static" / "posters"

# Trailers shown on the phones (most-viewed trailer per film, from final_project_data.csv).
THUMBS = [
    "TlbnGSMJQbQ",  # Despicable Me 2
    "HZ7PAyCDwEg",  # Hobbs & Shaw
    "odM92ap8_c0",  # Godzilla vs. Kong
    "zAGVQLHvwOY",  # Joker
    "RFinNxS5KN4",  # Jurassic World
    "scNmYjoR-qM",  # Adipurush
    "rCfgqxLwT20",  # Hustler vs Scammer
    "L-XhraxUsAs",  # Face Off 6
    "Yjs8Q16pKnI",  # Girls to Buy
    "BMznIv8jL9s",  # Kutsal Damacana 4
]
THUMB_DIR = REPO_ROOT / "static" / "thumbs"


def fetch_thumbs():
    THUMB_DIR.mkdir(parents=True, exist_ok=True)
    for vid in THUMBS:
        img = requests.get(f"https://i.ytimg.com/vi/{vid}/mqdefault.jpg", timeout=30)
        if img.status_code != 200:
            print(f"  no thumbnail: {vid}")
            continue
        (THUMB_DIR / f"{vid}.jpg").write_bytes(img.content)
        print(f"  thumbnail {vid}")


def main():
    load_dotenv(REPO_ROOT / ".env")
    key = os.getenv("TMDB_API_KEY")
    if not key:
        sys.exit(f"TMDB_API_KEY is missing from {REPO_ROOT / '.env'}")
    params, headers = tmdb_auth(key)
    OUT_DIR.mkdir(parents=True, exist_ok=True)

    for tmdb_id, title in FILMS.items():
        r = requests.get(f"{TMDB_BASE}/movie/{tmdb_id}", params=params, headers=headers, timeout=20)
        r.raise_for_status()
        poster_path = r.json().get("poster_path")
        if not poster_path:
            print(f"  no poster on TMDB: {title}")
            continue
        img = requests.get(f"{IMAGE_BASE}{poster_path}", timeout=30)
        img.raise_for_status()
        out = OUT_DIR / f"{tmdb_id}.jpg"
        out.write_bytes(img.content)
        print(f"  {title} -> {out.relative_to(REPO_ROOT)}")

    fetch_thumbs()


if __name__ == "__main__":
    main()
