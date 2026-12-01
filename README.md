# Popular, but Not Viral

**The Netflix hits your feed never showed you.** A scrollytelling data story about the
films in every country's 2023 Netflix Top 10, and how many YouTube trailer views they got.
Being in a country's Top 10 is not the same as being popular online: local hits are
nearly invisible on the internet, so viewers in the US mostly hear about foreign films
that have already gone global.

By **Julia Zaki & Pooja Mangra**, data visualization final project.

**Live site:** https://04mangra.github.io/datavis-final-project/

- **Audience:** movie lovers in the US who find films through trailers and trending lists.
- **Research question:** does a film's popularity on Netflix match its popularity online,
  and how does that differ across countries?
- **Answer:** no. Local hits get a median of 0.84M trailer views, about 34× fewer than the
  median #1 film (28.9M).

## The story

The full storyboard, with the idea behind each step, is in [`STORYBOARD.md`](STORYBOARD.md).

The page scrolls like a Pudding story: text boxes pass over a sticky graphic, with one
change per step. There are two charts; every other scene is an illustration.

| Step | Scene | What it shows |
|---|---|---|
| Exposition | Netflix-style Top 10 row | The US's top 10 films of 2023: mostly global blockbusters with millions of trailer views. Then: what about the rest of the world? |
| Rising action | **Chart 1: marquee world map** (on a red carpet) | Each country's top film, darker the more countries share it. The three biggest (*Paw Patrol*, *F9*, *The Grinch*) were all made in the US and top 42 of 93 countries. Then each country's biggest *local* hit, darker the more weeks it spent in the Top 10 |
| Climax | Netflix-style comparison page | India's, Vietnam's and the US's biggest local hits side by side. *Hustler vs Scammer* lasted 25 weeks in Vietnam with 16K trailer views; *Sing 2* has 49.7M and *Tu Jhoothi Main Makkaar* 78.2M |
| Not just a few films | **Chart 2: theater seats** (red carpet) | All 2,676 films, one seat each. Front rows are one-country hits, back rows are hits in 31+ countries; darker seat = more trailer views, empty seat = no trailer. Empty seats thin out toward the back (36% to 10%) |
| Falling action | Poster wall, "Not trending" phone | South Korea, Poland and Vietnam watch quietly; India is the exception (63% local films, 16.7M median views). Then the local hits the algorithm never surfaced |
| Conclusion | Explorable map, ticket watchlist | Takeaways, the map free to explore (top film / biggest local hit), and six hidden hits to look up |

**Color:** one red scale everywhere, and darker always means more. Each legend says what
"more" is: countries sharing the film or weeks in the Top 10 on the map, trailer views in
the theater (log scale, 0.6M to 60M). Light gray = no data, hatched = no local film in
that country's Top 10, empty seat = no trailer found.

## Run it

**You need:** [Node.js](https://nodejs.org) 22.17 or newer (we used 24) and npm. Python 3
is only needed to rebuild the data.

```sh
git clone https://github.com/04mangra/datavis-final-project.git
cd datavis-final-project
git checkout final-project
npm install
npm run dev        # open http://localhost:5173
```

No API keys are needed to run the site: all data and images are committed.

```sh
npm run build      # static production build in build/
npm run preview    # serve the build locally
```

The site is a static build (`@sveltejs/adapter-static`). Every push to `main` rebuilds it
and publishes it to GitHub Pages with `BASE_PATH=/datavis-final-project`; locally the base
path is empty.

## Project layout

| Path | What it holds |
|---|---|
| [`STORYBOARD.md`](STORYBOARD.md) | Our storyboard: research question, audience, message, and each step of the story with how the visualization shows it |
| [`CLAUDE.md`](CLAUDE.md) | Project rules for our AI coding assistant (Claude Code), which it reads at the start of every session: stack, story rules, data constraints, git workflow, definition of done |
| `src/routes/+page.svelte` | The whole story (the site has one page) |
| `src/lib/story/` | One component per scene: `MarqueeMap`, `Theater`, `Posters`, `Phone`, `Top10Row`, plus `Scrolly` and `colors.js` (the red palette and its class breaks) |
| `static/data/` | The CSV files the page loads (see below) |
| `static/posters/`, `static/thumbs/`, `static/top10/` | Film posters and trailer thumbnails |
| `pipeline/` | Scripts that fetch and build the data; raw API responses are cached in `pipeline/raw/` |
| `.github/workflows/deploy.yml` | Builds the site and publishes it to GitHub Pages on every push to `main` |
| [`prototype-1/`](prototype-1/) | Our first version (genre map) and the data only it used |

## Built with

**Website** (installed by `npm install`, versions from `package.json`)

| Library | Version | Used for |
|---|---|---|
| [SvelteKit](https://svelte.dev/docs/kit) | 3.0 | App framework and dev server |
| [adapter-static](https://svelte.dev/docs/kit/adapter-static) | 4.0 | Prerendered static build for GitHub Pages |
| [Svelte](https://svelte.dev) | 5.57 | Components, with runes (`$state`, `$derived`, `$props`) |
| [Vite](https://vite.dev) | 8.3 | Build tool behind SvelteKit |
| [D3](https://d3js.org) | 7.9 | Scales, color interpolation, map projection, CSV loading, Delaunay hover |
| [Scrollama](https://github.com/russellsamora/scrollama) | 3.2 | Triggering each scroll step |
| [topojson-client](https://github.com/topojson/topojson-client) | 3.1 | Turning the world map file into country shapes |
| [world-atlas](https://github.com/topojson/world-atlas) | 2.0 | World country boundaries (1:110m) |

**Data pipeline**

| Library | Version | Used for |
|---|---|---|
| Python | 3 | Fetch scripts (`pipeline/*.py`) |
| [requests](https://requests.readthedocs.io) | 2.31+ | Calling the TMDB and YouTube APIs |
| [python-dotenv](https://github.com/theskumar/python-dotenv) | 1.0+ | Reading API keys from `.env` |
| Node.js + D3 | (same as above) | `pipeline/build_story_data.mjs` |

**Fonts** (Google Fonts): Bungee, Bungee Shade, Walter Turncoat, Source Serif 4, Bebas Neue.

## Data

### Sources

| Source | What we took | Link |
|---|---|---|
| Netflix Top 10 | Weekly Top 10 films for each country, 2023 | https://top10.netflix.com |
| TMDB (The Movie Database) API | Genres, original language, production country, release year, posters, and each film's list of trailers | https://developer.themoviedb.org/docs |
| YouTube Data API v3 | View counts and thumbnails of each film's most-viewed official trailer, pulled November 2026 | https://developers.google.com/youtube/v3 |
| ISO country regions | Region and subregion per country | https://github.com/lukes/ISO-3166-Countries-with-Regional-Codes |
| Country languages | Main languages per country | https://github.com/mledoze/countries |

This product uses the TMDB API but is not endorsed or certified by TMDB.

### Files in `static/data/`

| File | Rows | What it is | Used by |
|---|---|---|---|
| `final_project_data.csv` | 49,290 | The master table: one row per country × week × rank in 2023 (93 countries × 53 weeks × 10 ranks; 2,676 films). Each film's genre, origin, language and local flag, plus its most-viewed trailer (`most_viewed_video_id`, `most_viewed_views`, `trailer_status`) | Build scripts |
| `story_films.csv` | 2,676 | One row per film: countries charted in, weeks in the Top 10, trailer views, local or not | Theater, watchlist |
| `story_countries.csv` | 93 | One row per country: #1 film, biggest local hit, trailer views for both, median trailer views | Marquee map, comparison page |
| `exposition_countries.csv` | 93 | Each country's #1 film (most weeks at #1, ties broken alphabetically) with its numeric ISO code for the map | `build_story_data.mjs` |
| `top10_films.csv` | 10 | The US's top 10 films of 2023, ranked by points summed over every week (10 for #1 down to 1 for #10), with trailer views and countries reached | Netflix Top 10 row |

### How the data was built

1. **Netflix Top 10:** filtered to films (no TV) in 2023. Russia is in the country list
   but has no 2023 data, because Netflix left Russia in 2022, so the story covers 93 countries.
2. **Joined to TMDB by title:** the year a film first charted picks between films with the
   same title, and unmatched titles were fixed by hand. 2,503 films matched exactly, 120
   matched an alternate title (marked for checking), 8 matched with no genre, 45 had no match.
3. **Joined to the country table** on `country_iso2` for region and languages.
4. **Local flag:** a film is *local* when its TMDB production country is the country whose
   Top 10 it appears in.
5. **Trailer views:** only YouTube videos that TMDB lists as an *official* "Trailer", in
   English, the film's original language, or with no language tag. The most-viewed one wins.
   Of 2,676 films: 1,918 have views, 704 have no official trailer, 45 had no TMDB match,
   7 trailers are no longer available, 2 hide their views. These films are kept and shown
   as "no trailer".

### Data constraints

- Every CSV value loads as a string: convert numbers before using them.
- One row of the master table is one film in one country in one week, not one film.
- The local flag is `"True"`/`"False"` in `final_project_data.csv` but `"true"`/`"false"`
  in `story_films.csv` and `story_countries.csv`.
- A blank view count means "no trailer", never 0. `trailer_status` says why.
- Trailer views are lifetime totals pulled in November 2026, not 2023 views.
- In `story_films.csv`, `weeks` is summed over every country a film charted in; it equals
  weeks in one country only when `n_countries` is 1.
- A few local flags depend on TMDB's production-country data and may be wrong. Trailer
  views measure YouTube only, not all of social media.

### Rebuilding the data

API keys go in a `.env` file at the project root (gitignored, never committed):

```sh
TMDB_API_KEY=...
YOUTUBE_API_KEY=...
```

```sh
pip install -r pipeline/requirements.txt
python pipeline/fetch_netflix_trailers.py   # adds trailer views -> pipeline/output/final_project_data.csv
cp pipeline/output/final_project_data.csv static/data/
node pipeline/build_story_data.mjs          # -> static/data/story_films.csv, story_countries.csv
python pipeline/build_top10.py              # -> pipeline/output/top10_films.csv + static/top10/
cp pipeline/output/top10_films.csv static/data/
python pipeline/fetch_posters.py            # -> static/posters/, static/thumbs/
```

Every raw API response is cached in `pipeline/raw/`, so rerunning a script never repeats a
request it has already made. If YouTube's daily quota runs out, rerun the same script the
next day and it picks up where it stopped.

## Prototype 1

Our first version asked which genres each country watches more than the world average,
shown on a scrolling world map. We replaced it when we changed our question to popularity
vs. virality. Its code and the data files only it used are kept in
[`prototype-1/`](prototype-1/); see its README for how to view it.

## Credits

Julia Zaki & Pooja Mangra. Data from Netflix, TMDB and YouTube (see [Sources](#sources)).
Film posters and trailer thumbnails belong to their owners and are used for this
educational project only.
