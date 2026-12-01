// Builds the data files for the "Popular, but Not Viral" story page.
// Run from the project root: node pipeline/build_story_data.mjs
//
// Writes:
//   static/data/story_countries.csv  one row per country: #1 film, biggest local hit,
//                                    trailer views for both, and a tile-grid position
//   static/data/story_films.csv      one row per film: countries reached, weeks, trailer views
import fs from 'node:fs';
import * as d3 from 'd3';
import * as topojson from 'topojson-client';

const world = JSON.parse(fs.readFileSync('node_modules/world-atlas/countries-110m.json', 'utf8'));

const rows = d3.csvParse(fs.readFileSync('static/data/final_project_data.csv', 'utf8'));
const exposition = d3.csvParse(fs.readFileSync('static/data/exposition_countries.csv', 'utf8'));

const num = (v) => (v === '' || v == null ? null : +v);

// ---- Films ----
// A film's trailer views are the same in every row, so take the first non-empty value.
const films = d3
	.rollups(
		rows,
		(g) => {
			const countries = new Set(g.map((d) => d.country_name));
			const withViews = g.find((d) => d.most_viewed_views !== '');
			return {
				title: g[0].show_title,
				n_countries: countries.size,
				weeks: g.length, // film-weeks summed over all countries
				views: withViews ? +withViews.most_viewed_views : null,
				trailer_status: g[0].trailer_status,
				is_local: g.some((d) => d.is_local_film === 'True'),
				// Only meaningful for one-country films: the country it was a hit in.
				home: countries.size === 1 ? g[0].country_name : '',
				release_year: g[0].release_year,
				origin_countries: g[0].origin_countries
			};
		},
		(d) => d.show_title
	)
	.map(([, v]) => v);

const filmByTitle = new Map(films.map((f) => [f.title, f]));

// ---- Countries ----
const byCountry = d3.group(rows, (d) => d.country_name);

const countries = exposition.map((e) => {
	const g = byCountry.get(e.country_name) ?? [];
	// Weeks in this country's Top 10, per local film. Ties go to the film with more rank
	// points (11 - rank each week: 10 for #1 ... 1 for #10), then to the title.
	const localWeeks = d3
		.rollups(
			g.filter((d) => d.is_local_film === 'True'),
			(v) => [v.length, d3.sum(v, (d) => 11 - +d.weekly_rank)],
			(d) => d.show_title
		)
		.sort((a, b) => b[1][0] - a[1][0] || b[1][1] - a[1][1] || a[0].localeCompare(b[0]))
		.map(([title, [weeks]]) => [title, weeks]);
	const [localTitle, localW] = localWeeks[0] ?? ['', null];
	const top = filmByTitle.get(e.top_film);
	const local = localTitle ? filmByTitle.get(localTitle) : null;
	return {
		country_name: e.country_name,
		country_iso2: e.country_iso2,
		iso_numeric: e.iso_numeric,
		region: e.region,
		top_film: e.top_film,
		top_weeks: e.weeks_in_top10,
		top_reach: top?.n_countries ?? '',
		top_views: top?.views ?? '',
		top_is_local: g.some((d) => d.show_title === e.top_film && d.is_local_film === 'True'),
		local_film: localTitle,
		local_weeks: localW ?? '',
		local_views: local?.views ?? '',
		local_share: (g.filter((d) => d.is_local_film === 'True').length / g.length).toFixed(3),
		median_views: d3.median(g, (d) => num(d.most_viewed_views)) ?? ''
	};
});

// ---- Tile grid ----
// Place each country on a grid cell near its real location. Countries too small for
// the 110m world map get a hand-entered [lon, lat].
const fallback = {
	'048': [50.6, 26.1], // Bahrain
	'312': [-61.6, 16.2], // Guadeloupe
	'344': [114.2, 22.3], // Hong Kong
	'462': [73.5, 3.2], // Maldives
	'470': [14.4, 35.9], // Malta
	'474': [-61.0, 14.6], // Martinique
	'480': [57.6, -20.3], // Mauritius
	'638': [55.5, -21.1], // Réunion
	'702': [103.8, 1.35] // Singapore
};
const features = new Map(
	topojson.feature(world, world.objects.countries).features.map((f) => [f.id, f])
);
const COLS = 20;
const ROWS = 13;
// Equirectangular, trimmed to the latitudes Netflix countries cover, with most of the
// Atlantic squeezed out so the tiles can be bigger.
const x = d3.scaleLinear([-125, -55, -20, 150], [0, 5.5, 6.5, COLS - 1]);
const y = d3.scaleLinear([65, -45], [0, ROWS - 1]);

const located = countries.map((c) => {
	const f = features.get(c.iso_numeric);
	const [lon, lat] = f ? d3.geoCentroid(f) : fallback[c.iso_numeric];
	// Some centroids land oddly (France includes overseas parts; US includes Alaska).
	const fix = { FR: [2.5, 46.5], US: [-98, 39], NO: [9, 61], RU: [40, 56], CA: [-100, 52] };
	const [lo, la] = fix[c.country_iso2] ?? [lon, lat];
	return { c, gx: x(lo), gy: y(la) };
});

// Greedy placement, west to east: each country takes the free cell nearest its real
// location. Crowded regions (Europe, the Caribbean) spill into neighbouring cells.
const taken = new Set();
located
	.sort((a, b) => a.gx - b.gx || a.gy - b.gy)
	.forEach((p) => {
		let best = null;
		for (let r = 0; r < ROWS; r++) {
			for (let col = 0; col < COLS; col++) {
				if (taken.has(`${col},${r}`)) continue;
				const d = (col - p.gx) ** 2 + ((r - p.gy) * 1.2) ** 2;
				if (!best || d < best.d) best = { col, r, d };
			}
		}
		taken.add(`${best.col},${best.r}`);
		p.c.col = best.col;
		p.c.row = best.r;
	});

// Hand fixes where the greedy pass put a country in a neighbour's spot.
const byIso = new Map(countries.map((c) => [c.country_iso2, c]));
for (const [a, b] of [
	['PL', 'DK'],
	['SK', 'LT']
]) {
	const ca = byIso.get(a);
	const cb = byIso.get(b);
	[ca.col, cb.col, ca.row, cb.row] = [cb.col, ca.col, cb.row, ca.row];
}

fs.writeFileSync('static/data/story_countries.csv', d3.csvFormat(countries));
fs.writeFileSync(
	'static/data/story_films.csv',
	d3.csvFormat(films.sort((a, b) => a.n_countries - b.n_countries || a.title.localeCompare(b.title)))
);

console.log(`countries: ${countries.length}, films: ${films.length}`);
console.log(`countries with a local hit: ${countries.filter((c) => c.local_film).length}`);
console.log(
	`median #1 views: ${d3.median(countries, (c) => num(c.top_views))}, median local-hit views: ${d3.median(countries, (c) => num(c.local_views))}`
);
