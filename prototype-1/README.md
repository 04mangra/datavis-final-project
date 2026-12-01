# Prototype 1

Our first version of the site, kept for the process book. These files are a copy of the
project as it was at commit `8445dd3`, before the site became the single
"Popular, but Not Viral" story.

Nothing here is part of the live site: SvelteKit only reads `src/`, so this folder is
never built or loaded.

| File | What it was |
|---|---|
| `src/routes/+page.svelte` | The old landing page, with cards linking to each page |
| `src/routes/geography/+page.svelte` | The geography page: a scrolling Netflix story on a world map (each country's #1 film, local hits, regional genres) |
| `src/routes/trailers-box-office/+page.svelte` | "Are movie trailer likes and views on YouTube correlated with its success at the Box Office?" |
| `src/lib/components/NetflixGenres.svelte` | The scroll steps for the geography page |
| `src/lib/components/WorldMap.svelte` | The world map those steps drive |
| `src/lib/components/BackLink.svelte` | "Back" link used on the old pages |
| `static/data/country_genre_summary.csv` | Genre share and "lift" per country (genre map) |
| `static/data/film_reach.csv` | Countries, weeks, regions and best rank per film |
| `static/data/country_profiles.csv` | Per country: top genres, local film share and its 3 most similar "twin" countries |
| `static/data/country_reference.csv` | Region, subregion and languages for Netflix's 94 countries |
| `static/data/netflix_2023_films_enriched.csv` | The 2023 master table the map read (the pipeline keeps its own copy in `pipeline/input/`) |
| `static/analysis_subset.csv` | IMDb Top 250 subset from our very first idea, "what makes a movie successful" |

The data files sit at the same paths they had in the site, so copying `prototype-1/` over
the project root would put everything back where the old code expects it.

To run it again, check out that commit: `git checkout 8445dd3`, then `npm run dev`
(and `git checkout final-project` to come back).
