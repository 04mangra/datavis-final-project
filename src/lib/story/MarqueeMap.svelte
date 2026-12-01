<script>
	// Chart 1: a world map inside one big cinema marquee sign.
	// Each country is filled by the film it shows:
	//   gold = global film, blue = local film
	//   brighter = more YouTube trailer views (dim gray-brown = almost none)
	//   mode 'intro' -> the 93 countries in the data, shaded red by how many countries share
	//                   their top film (darker = more), before gold/blue is introduced
	//   mode 'origin'-> spotlight on the three most-shared top films; everything else greys out
	//                   and the countries they were made in turn gold
	//   mode 'top'   -> each country's top film of 2023 (most rank points: 10 for #1 ... 1 for #10)
	//   mode 'local' -> each country's biggest local hit (the local film with the most weeks in
	//                   its Top 10), shaded red by those weeks (darker = more)
	import * as d3 from 'd3';
	import * as topojson from 'topojson-client';
	import world from 'world-atlas/countries-50m.json';
	import { glowColor, glowAmount, formatViews, GOLD, BLUE, GOLD_LIT, BLUE_LIT, DIM, SEQ_REDS, SHARE_LABELS, shareRed, WEEK_LABELS, weeksRed } from './colors.js';

	/** @type {{ countries: any[], films?: any[], mode?: 'intro'|'origin'|'top'|'local', highlight?: string[], explore?: boolean }} */
	let { countries, films = [], mode = $bindable('top'), highlight = [], explore = false } = $props();

	// Sign geometry (SVG units)
	const W = 1200;
	const H = 700;
	const FRAME = 24; // thickness of the red frame that holds the bulbs
	const HEADER = 50; // the "NOW SHOWING" plate on top
	const board = { x: FRAME, y: FRAME + HEADER, w: W - FRAME * 2, h: H - FRAME * 2 - HEADER };

	const land = topojson.feature(world, world.objects.countries);
	// Natural Earth folds Guadeloupe, Martinique and Réunion into France; the Netflix data
	// has them as their own countries, so split those islands out (by where they sit).
	const OVERSEAS = [
		{ id: '312', name: 'Guadeloupe', test: ([x, y]) => x > -62 && x < -60.9 && y > 15.7 && y < 16.6 },
		{ id: '474', name: 'Martinique', test: ([x, y]) => x > -61.3 && x < -60.7 && y > 14.3 && y < 15 },
		{ id: '638', name: 'Réunion', test: ([x, y]) => x > 55 && x < 56 && y > -21.5 && y < -20.8 }
	];
	const features = land.features
		.filter((f) => f.properties.name !== 'Antarctica')
		.flatMap((f) => {
			if (f.id !== '250' || f.geometry.type !== 'MultiPolygon') return [f];
			const rest = [];
			const split = OVERSEAS.map((o) => ({ ...o, polys: [] }));
			for (const poly of f.geometry.coordinates) {
				const c = d3.geoCentroid({ type: 'Polygon', coordinates: poly });
				const o = split.find((s) => s.test(c));
				(o ? o.polys : rest).push(poly);
			}
			return [
				{ ...f, geometry: { type: 'MultiPolygon', coordinates: rest } },
				...split
					.filter((o) => o.polys.length)
					.map((o) => ({ type: 'Feature', id: o.id, properties: { name: o.name }, geometry: { type: 'MultiPolygon', coordinates: o.polys } }))
			];
		});
	const projection = d3
		.geoNaturalEarth1()
		.fitExtent(
			[
				[board.x + 6, board.y + 6],
				[board.x + board.w - 6, board.y + board.h - 6]
			],
			{ type: 'FeatureCollection', features }
		);
	const path = d3.geoPath(projection);

	const NO_DATA_INTRO = '#e2ddd5'; // intro step: neutral grey, so it never reads as a light red

	// How many countries have each film as their top film.
	const shareCount = $derived(d3.rollup(countries, (v) => v.length, (c) => c.top_film));

	const byIso = $derived(new Map(countries.map((c) => [c.iso_numeric, c])));

	function view(c) {
		if (mode !== 'local') {
			return { film: c.top_film, views: c.top_views, local: c.top_is_local, weeks: c.top_weeks, has: true };
		}
		return { film: c.local_film, views: c.local_views, local: true, weeks: c.local_weeks, has: !!c.local_film };
	}

	const ORIGIN_GOLD = '#f6d77a';
	const redMode = $derived(mode === 'intro' || mode === 'origin' || mode === 'local');

	function fillFor(c) {
		if (!c) return redMode ? NO_DATA_INTRO : '#f3eee5'; // not one of the 93 countries in this data
		const v = view(c);
		if (!v.has) return mode === 'local' ? 'url(#no-local)' : '#cfc5b5'; // no local hit
		if (mode === 'intro') return shareRed(shareCount.get(c.top_film)) ?? NO_DATA_INTRO;
		if (mode === 'local') return weeksRed(+v.weeks) ?? NO_DATA_INTRO;
		if (mode === 'origin') {
			if (originIso.has(c.country_iso2)) return ORIGIN_GOLD;
			return top3Films.has(c.top_film) ? shareRed(shareCount.get(c.top_film)) : NO_DATA_INTRO;
		}
		const f = glowColor(v.views, v.local);
		return f === 'none' ? DIM : f;
	}

	const CALLOUT_DX = { IN: -150, VN: 90 };
	const callouts = $derived(
		countries
			.filter((c) => highlight.includes(c.country_iso2))
			.map((c) => {
				const f = features.find((g) => g.id === c.iso_numeric);
				const [x, y] = path.centroid(f);
				const v = view(c);
				// half-width of the label box, sized to fit its longest line
				const half = Math.max(c.country_name.length * 7, `${v.film} · ${formatViews(v.views)}`.length * 4.1) + 14;
				// sideways nudge so neighbouring callouts (India, Vietnam) don't overlap
				const dx = CALLOUT_DX[c.country_iso2] ?? 0;
				return { c, v, x, y, half, dx };
			})
	);

	// The three films that are the top film in the most countries, and where they were made
	// (TMDB production countries, from story_films.csv).
	const top3 = $derived([...shareCount].sort((a, b) => b[1] - a[1]).slice(0, 3));
	const top3Films = $derived(new Set(top3.map(([film]) => film)));
	const originsOf = (film) => (films.find((f) => f.title === film)?.origin_countries ?? '').split('|').filter(Boolean);
	const nameOf = (iso2) => countries.find((c) => c.country_iso2 === iso2)?.country_name ?? iso2;
	const originIso = $derived(new Set(top3.flatMap(([film]) => originsOf(film))));

	// Intro and origin steps: label those three films. Each label hangs off one of its
	// countries and sits in empty space nearby; the origin step adds where it was made.
	const SHARED_ANCHOR = { AU: [-10, 100], EG: [-40, 125], GB: [-135, -45] };
	const shared = $derived.by(() => {
		if (mode !== 'intro' && mode !== 'origin') return [];
		return top3.map(([film, n]) => {
			const mine = countries.filter((c) => c.top_film === film);
			const lead = mine.find((c) => SHARED_ANCHOR[c.country_iso2]) ?? mine[0];
			const f = features.find((g) => g.id === lead.iso_numeric);
			const [x, y] = f ? path.centroid(f) : [0, 0];
			const [dx, dy] = SHARED_ANCHOR[lead.country_iso2] ?? [0, -60];
			const meta = `top film in ${n} countries`;
			const v = mine[0].top_views;
			const made = mode === 'origin' ? `Made in the ${originsOf(film).map((o) => (o === 'US' ? 'US' : nameOf(o))).join(' & ')} · ${formatViews(v).replace('views', 'trailer views')}` : null;
			const half = Math.max(film.length * 4.6, meta.length * 3.7, (made?.length ?? 0) * 3.7) + 12;
			return { film, x, y, lx: x + dx, ly: y + dy, half, meta, made };
		});
	});

	// Bulbs along the middle of the frame, evenly spaced on each side with one in every corner.
	const bulbs = (() => {
		const pts = [];
		const m = FRAME / 2;
		const nx = Math.round((W - 2 * m) / 26);
		const ny = Math.round((H - 2 * m) / 26);
		for (let i = 0; i <= nx; i++) {
			const x = m + ((W - 2 * m) * i) / nx;
			pts.push([x, m], [x, H - m]);
		}
		for (let j = 1; j < ny; j++) {
			const y = m + ((H - 2 * m) * j) / ny;
			pts.push([m, y], [W - m, y]);
		}
		return pts;
	})();

	let hovered = $state(null);
	let pointer = $state({ x: 0, y: 0 });
	let wrap;
	const hv = $derived(hovered ? view(hovered) : null);

	function onMove(event, c) {
		if (!c) return;
		const box = wrap.getBoundingClientRect();
		pointer = { x: event.clientX - box.left, y: event.clientY - box.top };
		hovered = c;
	}
	const faded = (c) => highlight.length > 0 && !(c && highlight.includes(c.country_iso2));
</script>

<figure class="marquee-map" bind:this={wrap}>
	{#if explore}
		<div class="toggle" role="radiogroup" aria-label="What the map shows">
			<button role="radio" aria-checked={mode === 'top'} class:on={mode === 'top'} onclick={() => (mode = 'top')}>Top film</button>
			<button role="radio" aria-checked={mode === 'local'} class:on={mode === 'local'} onclick={() => (mode = 'local')}>Biggest local hit</button>
		</div>
	{/if}

	<svg viewBox="0 0 {W} {H}" role="img" aria-label="World map inside a cinema marquee. Each country is lit by the YouTube trailer views of its film.">
		<defs>
			<filter id="map-glow" x="-10%" y="-10%" width="120%" height="120%">
				<feGaussianBlur stdDeviation="3" result="b" />
				<feMerge><feMergeNode in="b" /><feMergeNode in="SourceGraphic" /></feMerge>
			</filter>
			<linearGradient id="frame-red" x1="0" y1="0" x2="0" y2="1">
				<stop offset="0" stop-color="#c8262e" />
				<stop offset="1" stop-color="#9c1820" />
			</linearGradient>
			<radialGradient id="bulb-lit" cx="0.4" cy="0.38" r="0.65">
				<stop offset="0" stop-color="#fffdf3" />
				<stop offset="0.55" stop-color="#fff3c4" />
				<stop offset="1" stop-color="#f6d77a" />
			</radialGradient>
			<filter id="bulb-glow" x="-100%" y="-100%" width="300%" height="300%">
				<feGaussianBlur stdDeviation="2.2" result="b" />
				<feMerge><feMergeNode in="b" /><feMergeNode in="SourceGraphic" /></feMerge>
			</filter>
			<!-- local steps: in the data, but no local film made its Top 10 -->
			<pattern id="no-local" width="6" height="6" patternUnits="userSpaceOnUse" patternTransform="rotate(45)">
				<rect width="6" height="6" fill="#f2ede5" />
				<line x1="0" y1="0" x2="0" y2="6" stroke="#b3a99b" stroke-width="1.5" />
			</pattern>
		</defs>

		<!-- the marquee: red frame with gold pinstripes, header plate, chasing bulbs -->
		<rect x="1" y="1" width={W - 2} height={H - 2} rx="16" fill="url(#frame-red)" stroke="#5c0008" stroke-width="2" />
		<rect x="4.5" y="4.5" width={W - 9} height={H - 9} rx="13" fill="none" stroke="#f6d77a" stroke-width="1.2" opacity="0.85" />
		<g filter="url(#bulb-glow)">
			{#each bulbs as [bx, by], k (k)}
				<circle cx={bx} cy={by} r="5.6" fill="#5c0008" />
				<circle cx={bx} cy={by} r="4.2" fill="url(#bulb-lit)" class="bulb" class:alt={k % 2 === 1} />
			{/each}
		</g>
		<!-- the opening: header plate on top of the board, edged in dark red and gold -->
		<rect x={FRAME - 3} y={FRAME - 3} width={W - FRAME * 2 + 6} height={H - FRAME * 2 + 6} rx="4" fill="#5c0008" />
		<rect x={FRAME - 1.5} y={FRAME - 1.5} width={W - FRAME * 2 + 3} height={H - FRAME * 2 + 3} rx="3" fill="none" stroke="#f6d77a" stroke-width="1.2" />
		<rect x={FRAME} y={FRAME} width={W - FRAME * 2} height={HEADER} fill="#221f1f" />
		<text x={W / 2} y={FRAME + HEADER / 2} text-anchor="middle" dominant-baseline="central" class="header">
			NOW SHOWING · {mode === 'local' ? "EACH COUNTRY'S BIGGEST LOCAL HIT" : "EACH COUNTRY'S TOP FILM"}
		</text>

		<!-- the board: the world -->
		<rect x={board.x} y={board.y} width={board.w} height={board.h} fill="#fbf3e4" />
		<line x1={board.x} y1={board.y + 0.75} x2={board.x + board.w} y2={board.y + 0.75} stroke="#f6d77a" stroke-width="1.5" />
		<g>
			{#each features as f (f.properties.name)}
				{@const c = byIso.get(f.id)}
				{@const t = c && view(c).has && mode !== 'intro' ? glowAmount(view(c).views) : null}
				<path
					d={path(f)}
					fill={fillFor(c)}
					stroke="#fff"
					stroke-width="0.7"
					class="country"
					class:netflix={!!c}
					class:faded={faded(c)}
					class:hot={hovered && c === hovered}
					filter={t != null && t > 0.75 ? 'url(#map-glow)' : null}
					role={c ? 'button' : undefined}
					tabindex={c ? 0 : undefined}
					aria-label={c ? `${c.country_name}: ${view(c).has ? view(c).film : 'no local hit'}` : undefined}
					onpointermove={(e) => onMove(e, c)}
					onpointerleave={() => (hovered = null)}
					onfocus={() => c && (hovered = c)}
					onblur={() => (hovered = null)}
				/>
			{/each}
		</g>

		{#each shared as d (d.film)}
			{@const h = d.made ? 60 : 44}
			<g class="dark-label">
				<line x1={d.x} y1={d.y} x2={d.lx} y2={d.ly} stroke="#221f1f" stroke-width="1.5" />
				<circle cx={d.x} cy={d.y} r="3.5" fill="#221f1f" />
				<rect x={d.lx - d.half} y={d.ly - h / 2} width={d.half * 2} height={h} rx="4" fill="#fff" stroke="#221f1f" stroke-width="2" />
				<text x={d.lx} y={d.ly - h / 2 + 18} text-anchor="middle" class="d-film">{d.film}</text>
				{#if d.made}<text x={d.lx} y={d.ly - h / 2 + 35} text-anchor="middle" class="d-meta strong">{d.made}</text>{/if}
				<text x={d.lx} y={d.ly + h / 2 - 9} text-anchor="middle" class="d-meta">{d.meta}</text>
			</g>
		{/each}

		<!-- Origin step: where the three films were made -->
		{#if mode === 'origin'}
			{#each [...originIso] as iso (iso)}
				{@const c = countries.find((k) => k.country_iso2 === iso)}
				{@const [ox, oy] = iso === 'US' ? projection([-98, 39]) : c ? path.centroid(features.find((g) => g.id === c.iso_numeric)) : [0, 0]}
				<g class="dark-label">
					<!-- tag sits down-left of the country, in the empty Pacific -->
					<line x1={ox} y1={oy} x2={ox - 150} y2={oy + 120} stroke="#221f1f" stroke-width="1.5" />
					<circle cx={ox} cy={oy} r="3.5" fill="#221f1f" />
					<rect x={ox - 262} y={oy + 102} width="224" height="36" rx="4" fill="#221f1f" />
					<text x={ox - 150} y={oy + 125} text-anchor="middle" class="origin-label">★ All three made here</text>
				</g>
			{/each}
		{/if}

		{#each callouts as { c, v, x, y, half, dx } (c.iso_numeric)}
			<g class="callout" transform="translate({x},{y})">
				<circle r="5" fill="#221f1f" />
				<line x1="0" y1="0" x2={dx} y2="-44" stroke="#221f1f" stroke-width="2" />
				<rect x={dx - half} y="-100" width={half * 2} height="56" rx="4" fill="#fff" stroke="#221f1f" stroke-width="2.5" />
				<text x={dx} y="-78" text-anchor="middle" class="c-country">{c.country_name}</text>
				<text x={dx} y="-60" text-anchor="middle" class="c-film">{v.film} · {formatViews(v.views)}</text>
			</g>
		{/each}
	</svg>

	{#if hovered && hv}
		<div class="tooltip" style="left:{pointer.x}px; top:{pointer.y}px">
			<strong>{hovered.country_name}</strong>
			{#if hv.has}
				<span class="film">{hv.film}</span>
				{#if mode === 'local'}
					<span>Local hit · {hv.weeks} {+hv.weeks === 1 ? 'week' : 'weeks'} in the Top 10</span>
				{:else if redMode}
					{@const n = shareCount.get(hovered.top_film)}
					<span>Top film in {n} {n === 1 ? 'country' : 'countries'} · {hv.weeks} weeks in the Top 10</span>
				{:else}
					<span>{hv.local ? 'Local film' : 'Global film'} · {hv.weeks} weeks in the Top 10</span>
					<span class="views">Trailer: {formatViews(hv.views)}</span>
				{/if}
			{:else}
				<span>No local film made its Top 10</span>
			{/if}
		</div>
	{/if}

	<figcaption>
		<span class="legend">
			{#if mode === 'local'}
				<strong>Weeks the local hit spent in its country's Top 10</strong>
				<span class="steps-key" aria-label="Six classes from 1 week to 11 or more weeks">
					{#each SEQ_REDS as col, k (col)}
						<span class="step-key"><span class="step-sw" style="background:{col}"></span>{WEEK_LABELS[k]}</span>
					{/each}
				</span>
				<span class="ramp-wrap"><span class="swatch hatch"></span>no local film in its Top 10</span>
			{:else if redMode}
				<strong>Countries sharing this top film</strong>
				<span class="steps-key" aria-label="Six classes from 1 country to 16 or more countries">
					{#each SEQ_REDS as col, k (col)}
						<span class="step-key"><span class="step-sw" style="background:{col}"></span>{SHARE_LABELS[k]}</span>
					{/each}
				</span>
				{#if mode === 'origin'}
					<span class="ramp-wrap"><span class="swatch" style="background:{ORIGIN_GOLD}"></span>where the three were made</span>
					<span class="ramp-wrap"><span class="swatch" style="background:{NO_DATA_INTRO}"></span>other countries</span>
				{/if}
			{:else}
				<strong>YouTube trailer views</strong>
				<span class="ramp-wrap"><span class="ramp" style="background:linear-gradient(90deg,{DIM},{GOLD},{GOLD_LIT})"></span>global film</span>
				<span class="ramp-wrap"><span class="ramp" style="background:linear-gradient(90deg,{DIM},{BLUE},{BLUE_LIT})"></span>local film</span>
				<span class="ends">dim = 200K or fewer · bright = 60M or more</span>
				{#if mode === 'local'}<span class="ramp-wrap"><span class="swatch"></span>no local hit</span>{/if}
			{/if}
			{#if mode !== 'origin'}
				<span class="ramp-wrap"><span class="swatch nodata" style={redMode ? `background:${NO_DATA_INTRO}` : ''}></span>not in the data</span>
			{/if}
		</span>
	</figcaption>
</figure>

<style>
	.marquee-map {
		position: relative;
		width: 100%;
		max-width: 100rem;
		margin: 0;
		color: #221f1f;
	}
	svg {
		width: 100%;
		height: auto;
		max-height: 80vh;
		display: block;
		overflow: visible;
	}
	.header {
		font-family: 'Bungee', system-ui, sans-serif;
		font-size: 22px;
		fill: #f6d77a;
		letter-spacing: 0.12em;
	}
	/* Chasing marquee lights: alternate bulbs dim and brighten. */
	.bulb {
		animation: chase 1.2s steps(1) infinite;
	}
	.bulb.alt {
		animation-delay: 0.6s;
	}
	@keyframes chase {
		0% {
			opacity: 1;
		}
		50% {
			opacity: 0.35;
		}
	}
	@media (prefers-reduced-motion: reduce) {
		.bulb {
			animation: none;
		}
	}
	.country {
		transition:
			fill 0.7s,
			opacity 0.4s;
		outline: none;
	}
	.country.netflix {
		cursor: pointer;
	}
	.country.faded {
		opacity: 0.2;
	}
	.country.hot,
	.country.netflix:focus {
		stroke: #221f1f;
		stroke-width: 2;
	}
	.callout {
		pointer-events: none;
	}
	.c-country {
		font-family: 'Bungee', system-ui, sans-serif;
		font-size: 16px;
		fill: #e50914;
	}
	.c-film {
		font-size: 14px;
		font-weight: 700;
		font-style: italic;
	}
	.tooltip {
		position: absolute;
		transform: translate(14px, -110%);
		display: grid;
		gap: 0.1rem;
		min-width: 13rem;
		padding: 0.7rem 0.85rem;
		background: #fff;
		border-left: 3px solid #221f1f;
		box-shadow: 4px 4px 0 rgb(34 31 31 / 0.15);
		font-size: 0.9rem;
		pointer-events: none;
		z-index: 5;
	}
	.tooltip .film {
		font-style: italic;
		font-size: 1rem;
	}
	.tooltip .views {
		font-weight: 700;
		font-variant-numeric: tabular-nums;
	}
	/* The caption sits on its own cream card so it reads on any background. */
	figcaption {
		display: grid;
		gap: 0.3rem;
		margin-top: 0.75rem;
		padding: 0.6rem 0.9rem;
		background: #fbf3e4;
		border-radius: 6px;
		box-shadow: 0 2px 0 rgb(34 31 31 / 0.25);
		font-size: 0.85rem;
		color: #5a524a;
	}
	.swatch.hatch {
		background: repeating-linear-gradient(45deg, #f2ede5 0 2px, #b3a99b 2px 3.5px);
		border: 1px solid #b3a99b;
	}
	.steps-key {
		display: inline-flex;
		gap: 2px;
	}
	.step-key {
		display: grid;
		justify-items: center;
		gap: 0.15rem;
		font-size: 0.72rem;
		line-height: 1.1;
		color: #221f1f;
		font-variant-numeric: tabular-nums;
	}
	.step-sw {
		display: block;
		width: 3.6rem;
		height: 0.75rem;
	}
	.step-key:first-child .step-sw {
		border-radius: 3px 0 0 3px;
	}
	.step-key:last-child .step-sw {
		border-radius: 0 3px 3px 0;
	}
	.legend {
		display: flex;
		flex-wrap: wrap;
		align-items: center;
		gap: 0.4rem 1rem;
		color: #221f1f;
	}
	.ramp-wrap {
		display: inline-flex;
		align-items: center;
		gap: 0.35rem;
	}
	.ramp {
		display: inline-block;
		width: 4rem;
		height: 0.75rem;
		border-radius: 3px;
	}
	.swatch {
		display: inline-block;
		width: 0.9rem;
		height: 0.9rem;
		border-radius: 2px;
		background: #cfc5b5;
	}
	.swatch.nodata {
		background: #f3eee5;
		border: 1px solid #d6ccbc;
	}
	.ends {
		color: #5a524a;
	}
	.toggle {
		display: inline-flex;
		margin-bottom: 0.75rem;
		border: 2px solid #221f1f;
		border-radius: 999px;
		overflow: hidden;
	}
	.toggle button {
		padding: 0.45rem 1rem;
		background: #fff;
		border: 0;
		color: #221f1f;
		font: inherit;
		font-weight: 700;
		cursor: pointer;
	}
	.toggle button.on {
		background: #221f1f;
		color: #f6d77a;
	}
	/* Intro and origin steps: labels for the most-shared top films */
	.d-meta.strong {
		font-weight: 700;
	}
	.origin-label {
		font-family: 'Bungee', system-ui, sans-serif;
		font-size: 14px;
		fill: #f6d77a;
		letter-spacing: 0.04em;
	}
	.dark-label {
		pointer-events: none;
	}
	.d-film {
		font-family: 'Bungee', system-ui, sans-serif;
		font-size: 14px;
		fill: #5c0008;
	}
	.d-meta {
		font-family: 'Source Serif 4', Georgia, serif;
		font-size: 12.5px;
		fill: #221f1f;
	}
</style>
