# Popular, but Not Viral: project context

A scrollytelling data story about the 2023 Netflix Top 10 and YouTube trailer views.
Message: being in a country's Top 10 is not the same as being popular online.
Audience: US movie lovers who find films through trailers and trending lists.
Authors: Julia Zaki & Pooja Mangra.

## Stack
- SvelteKit (runs on Vite). Dev server: `npm run dev`, http://localhost:5173.
- Svelte 5 runes ($state, $derived, $props, $bindable; not legacy `$:`).
- D3 for scales, color, geo projection, CSV loading and Delaunay hover. Svelte renders
  data marks with {#each}.
- Scrollama for the scroll steps; topojson-client + world-atlas for the map.
- Import from `src/lib` with the `#lib/...` alias.
- Static site (`@sveltejs/adapter-static`, every page prerendered). Every pushed commit on
  `main` deploys to GitHub Pages (`.github/workflows/deploy.yml`) at
  https://04mangra.github.io/datavis-final-project/. Paths to `static/` files must go
  through `asset()` so they work under that base path.

## File layout
- `src/routes/+page.svelte`: the whole story (the site has one page). Section order:
  intro + US Netflix Top 10 row, marquee map (on a red carpet), three-film comparison, theater seats (red carpet), poster wall, "Not trending" phone, conclusion
  (explorable map, takeaways, ticket watchlist), data sources & authors.
- `src/lib/story/`: one component per scene (`MarqueeMap`, `Theater`,
  `Posters`, `Phone`, `Top10Row`), `Scrolly` (sticky graphic + text boxes) and
  `colors.js` (the red sequential palette `SEQ_REDS`, its class breaks and helpers
  `shareRed`, `weeksRed`, `viewsRed`, plus `formatViews`).
- `static/data/`: CSVs the page loads. `static/posters`, `static/thumbs`, `static/top10`:
  downloaded images, committed so no API key is needed to run the site.
- `pipeline/`: Python and Node scripts that fetch and build the data. Raw API responses
  are cached in `pipeline/raw/`.
- `prototype-1/`: our first version and the data files only it used (moved out of
  `static/`). Not part of the site.

## Story rules
- Only two charts: the marquee world map and the theater seats. Every other scene is an
  illustration. Do not add or swap chart types without asking.
- One change per scroll step.
- Look: Pudding-style text boxes over sticky graphics; cream page (#fbf3e4), big, fun and
  loud type (Bungee, Bungee Shade, Walter Turncoat, Source Serif 4). Credits stay quiet.
- One color rule everywhere: a single red sequential scale (`SEQ_REDS`, six classes),
  where darker always means more. Each chart's legend names what "more" is:
  - map, top film: how many countries share that film (`SHARE_BREAKS`)
  - map, biggest local hit: weeks in that country's Top 10 (`WEEK_BREAKS`)
  - theater: YouTube trailer views (`VIEW_BREAKS`, log-spaced, 0.6M to 60M)
- No data is light gray (`#e2ddd5`); on the map, hatched = no local film in that
  country's Top 10. Pale gold marks only "where the three were made" on the map's origin
  step, always with a label. No trailer = an empty seat in the theater, "no trailer" on
  the phone.
- Every number in the text must come from the data files. Recheck it when data changes.

## Data constraints
Load CSVs with d3.csv in onMount. Every value loads as a string: convert numbers and
booleans before use.

- `final_project_data.csv`: the master table. One row per country × week × rank:
  93 countries × 53 weeks × 10 ranks = 49,290 rows, 2,676 films. Films only, 2023 only.
  Russia is in `country_reference.csv` (94 countries) but has no 2023 rows.
- `week` is an ISO date string ("2023-12-31"), the last day of the Netflix week.
- `is_local_film` is the string "True"/"False" in the master table but "true"/"false"
  in `story_films.csv` and `story_countries.csv`. Compare to the right string.
- Local = the film's TMDB origin country is the country whose Top 10 it is in. It is a
  per-row fact. In `story_films.csv`, `is_local` is true if the film is local in any
  country it charted in.
- `most_viewed_views` is blank in 5,588 rows. Use `trailer_status` to say why: ok,
  no_trailer, no_tmdb_match, video_unavailable, views_hidden. Blank views mean
  "no trailer", never 0. Keep these films in counts and show them as "no trailer" (an empty seat in the theater).
- Trailer views: the most-viewed official YouTube trailer per film (TMDB videos, type
  Trailer, official, language en / original / untagged). Same value in every row of a
  film. Pulled November 2026, so they are lifetime totals, not 2023 views.
- `weeks` in `story_films.csv` is film-weeks summed over all countries. It equals
  "weeks in that country's Top 10" only when `n_countries` is 1. Say which one a view shows.
- "Countries reached" (`n_countries`) and "weeks in the Top 10" are different measures.
  So are "#1 film" (most weeks at #1) and "biggest local hit" (most weeks in the Top 10
  among local films).
- Films are keyed by `show_title` (no title maps to two TMDB ids in 2023).
- Rebuild the story CSVs with `node pipeline/build_story_data.mjs`.

## Secrets
- The TMDB and YouTube keys live only in `.env`, which is gitignored. Never commit it,
  print a key, or put one in a URL in code.

## Git workflow
- Two people push to `final-project`. Run `git fetch` before pushing; if the branch is
  behind, rebase onto the remote and check the page still loads before pushing.
- The live site only updates when `main` changes. Ask before pushing to `main`.
- After checking each working feature, remind us to commit. Prefer small,
  single-purpose commits with clear messages.
- If restoring an old version, explain what will be discarded first.

## Definition of done
- `npm run dev` runs with no console errors, including while scrolling and hovering.
- Every scene renders at 1440×900 with no overlapping text; check with a screenshot.
- Numbers in the text match the data files.
- Data sources and authors are named in the credits.

## Working with us
- Never make assumptions. Before building anything, ask clarifying questions about every
  open decision (content, data choices, design, behaviour), and wait for the answers.
