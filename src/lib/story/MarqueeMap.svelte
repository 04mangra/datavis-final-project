<script>
	// Chart 1: a world map inside one big cinema marquee sign.
	// Each country is filled by the film it shows:
	//   gold = global film, blue = local film
	//   brighter = more YouTube trailer views (dim gray-brown = almost none)
	//   mode 'top'   -> each country's #1 film of 2023
	//   mode 'local' -> each country's biggest local hit (most weeks in its Top 10)
	// Countries too small to see on a world map are drawn as dots.
	import * as d3 from 'd3';
	import * as topojson from 'topojson-client';
	import world from 'world-atlas/countries-110m.json';
	import { glowColor, glowAmount, formatViews, GOLD, BLUE, GOLD_LIT, BLUE_LIT, DIM, RED } from './colors.js';

	/** @type {{ countries: any[], mode?: 'top'|'local', highlight?: string[], explore?: boolean }} */
	let { countries, mode = $bindable('top'), highlight = [], explore = false } = $props();

	// Sign geometry (SVG units)
	const W = 1200;
	const H = 700;
	const FRAME = 34; // thickness of the red frame that holds the bulbs
	const HEADER = 62; // the "NOW SHOWING" plate on top
	const board = { x: FRAME, y: FRAME + HEADER, w: W - FRAME * 2, h: H - FRAME * 2 - HEADER };

	const land = topojson.feature(world, world.objects.countries);
	const features = land.features.filter((f) => f.properties.name !== 'Antarctica');
	const projection = d3
		.geoNaturalEarth1()
		.fitExtent(
			[
				[board.x + 10, board.y + 8],
				[board.x + board.w - 10, board.y + board.h - 8]
			],
			{ type: 'FeatureCollection', features }
		);
	const path = d3.geoPath(projection);

	// Small countries missing from the 110m map, placed as dots.
	const dotLonLat = {
		'048': [50.6, 26.1],
		'312': [-61.6, 16.2],
		'344': [114.2, 22.3],
		'462': [73.5, 3.2],
		'470': [14.4, 35.9],
		'474': [-61.0, 14.6],
		'480': [57.6, -20.3],
		'638': [55.5, -21.1],
		'702': [103.8, 1.35]
	};

	const byIso = $derived(new Map(countries.map((c) => [c.iso_numeric, c])));

	function view(c) {
		if (mode === 'top') {
			return { film: c.top_film, views: c.top_views, local: c.top_is_local, weeks: c.top_weeks, has: true };
		}
		return { film: c.local_film, views: c.local_views, local: true, weeks: c.local_weeks, has: !!c.local_film };
	}

	function fillFor(c) {
		if (!c) return '#f3eee5'; // not one of the 93 countries in this data
		const v = view(c);
		if (!v.has) return '#cfc5b5'; // no local hit
		const f = glowColor(v.views, v.local);
		return f === 'none' ? DIM : f;
	}

	const dots = $derived(
		countries
			.filter((c) => dotLonLat[c.iso_numeric])
			.map((c) => {
				const [x, y] = projection(dotLonLat[c.iso_numeric]);
				return { c, x, y };
			})
	);

	const callouts = $derived(
		countries
			.filter((c) => highlight.includes(c.country_iso2))
			.map((c) => {
				const f = features.find((g) => g.id === c.iso_numeric);
				const [x, y] = f ? path.centroid(f) : projection(dotLonLat[c.iso_numeric]);
				const v = view(c);
				// half-width of the label box, sized to fit its longest line
				const half = Math.max(c.country_name.length * 7, `${v.film} · ${formatViews(v.views)}`.length * 4.1) + 14;
				return { c, v, x, y, half };
			})
	);

	// Bulbs all the way round the frame, plus a row under the header.
	const bulbs = (() => {
		const pts = [];
		const step = 26;
		const inset = FRAME / 2;
		for (let x = inset; x <= W - inset; x += step) pts.push([x, inset], [x, H - inset]);
		for (let y = inset + step; y < H - inset; y += step) pts.push([inset, y], [W - inset, y]);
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
			<button role="radio" aria-checked={mode === 'top'} class:on={mode === 'top'} onclick={() => (mode = 'top')}>#1 film</button>
			<button role="radio" aria-checked={mode === 'local'} class:on={mode === 'local'} onclick={() => (mode = 'local')}>Biggest local hit</button>
		</div>
	{/if}

	<svg viewBox="0 0 {W} {H}" role="img" aria-label="World map inside a cinema marquee. Each country is lit by the YouTube trailer views of its film.">
		<defs>
			<filter id="map-glow" x="-10%" y="-10%" width="120%" height="120%">
				<feGaussianBlur stdDeviation="3" result="b" />
				<feMerge><feMergeNode in="b" /><feMergeNode in="SourceGraphic" /></feMerge>
			</filter>
			<filter id="bulb-glow" x="-100%" y="-100%" width="300%" height="300%">
				<feGaussianBlur stdDeviation="3" result="b" />
				<feMerge><feMergeNode in="b" /><feMergeNode in="SourceGraphic" /></feMerge>
			</filter>
		</defs>

		<!-- the marquee: red frame, header plate, chasing bulbs -->
		<rect x="0" y="0" width={W} height={H} rx="18" fill={RED} />
		<rect x="5" y="5" width={W - 10} height={H - 10} rx="14" fill="none" stroke="#ffd23f" stroke-width="3" />
		<rect x={FRAME} y={FRAME} width={W - FRAME * 2} height={HEADER - 6} fill="#1d1a17" />
		<text x={W / 2} y={FRAME + HEADER / 2 + 12} text-anchor="middle" class="header">
			NOW SHOWING · {mode === 'top' ? "EACH COUNTRY'S #1 FILM" : "EACH COUNTRY'S BIGGEST LOCAL HIT"}
		</text>
		<g filter="url(#bulb-glow)">
			{#each bulbs as [bx, by], k (k)}
				<circle cx={bx} cy={by} r="6" class="bulb" class:alt={k % 2 === 1} />
			{/each}
		</g>

		<!-- the board: the world -->
		<rect x={board.x} y={board.y} width={board.w} height={board.h} fill="#fbf3e4" />
		<g>
			{#each features as f (f.properties.name)}
				{@const c = byIso.get(f.id)}
				{@const t = c && view(c).has ? glowAmount(view(c).views) : null}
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
			{#each dots as { c, x, y } (c.iso_numeric)}
				<circle
					cx={x}
					cy={y}
					r="5"
					fill={fillFor(c)}
					stroke="#1d1a17"
					stroke-width="1"
					class="country netflix"
					class:faded={faded(c)}
					role="button"
					tabindex="0"
					aria-label="{c.country_name}: {view(c).has ? view(c).film : 'no local hit'}"
					onpointermove={(e) => onMove(e, c)}
					onpointerleave={() => (hovered = null)}
				/>
			{/each}
		</g>

		{#each callouts as { c, v, x, y, half } (c.iso_numeric)}
			<g class="callout" transform="translate({x},{y})">
				<circle r="5" fill="#1d1a17" />
				<line x1="0" y1="0" x2="0" y2="-46" stroke="#1d1a17" stroke-width="2" />
				<rect x={-half} y="-100" width={half * 2} height="56" rx="4" fill="#fff" stroke="#1d1a17" stroke-width="2.5" />
				<text y="-78" text-anchor="middle" class="c-country">{c.country_name}</text>
				<text y="-60" text-anchor="middle" class="c-film">{v.film} · {formatViews(v.views)}</text>
			</g>
		{/each}
	</svg>

	{#if hovered && hv}
		<div class="tooltip" style="left:{pointer.x}px; top:{pointer.y}px">
			<strong>{hovered.country_name}</strong>
			{#if hv.has}
				<span class="film">{hv.film}</span>
				<span>{hv.local ? 'Local film' : 'Global film'} · {hv.weeks} weeks in the Top 10</span>
				<span class="views">Trailer: {formatViews(hv.views)}</span>
			{:else}
				<span>No local film made its Top 10</span>
			{/if}
		</div>
	{/if}

	<figcaption>
		<span class="legend">
			<strong>YouTube trailer views</strong>
			<span class="ramp-wrap"><span class="ramp" style="background:linear-gradient(90deg,{DIM},{GOLD},{GOLD_LIT})"></span>global film</span>
			<span class="ramp-wrap"><span class="ramp" style="background:linear-gradient(90deg,{DIM},{BLUE},{BLUE_LIT})"></span>local film</span>
			<span class="ends">dim = 200K or fewer · bright = 60M or more</span>
			{#if mode === 'local'}<span class="ramp-wrap"><span class="swatch"></span>no local hit</span>{/if}
			<span class="ramp-wrap"><span class="swatch nodata"></span>not in the data</span>
		</span>
		<span>Hover a country to see its film. Tiny countries are dots.</span>
	</figcaption>
</figure>

<style>
	.marquee-map {
		position: relative;
		width: 100%;
		max-width: 100rem;
		margin: 0;
		color: #1d1a17;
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
		font-size: 26px;
		fill: #ffd23f;
		letter-spacing: 0.04em;
	}
	/* Chasing marquee lights. */
	.bulb {
		fill: #fff6d0;
		animation: chase 1.2s steps(1) infinite;
	}
	.bulb.alt {
		animation-delay: 0.6s;
	}
	@keyframes chase {
		0% {
			fill: #fff6d0;
		}
		50% {
			fill: #f5a3a3;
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
		stroke: #1d1a17;
		stroke-width: 2;
	}
	.callout {
		pointer-events: none;
	}
	.c-country {
		font-family: 'Bungee', system-ui, sans-serif;
		font-size: 16px;
		fill: #d7263d;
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
		border-left: 3px solid #1d1a17;
		box-shadow: 4px 4px 0 rgb(29 26 23 / 0.15);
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
	figcaption {
		display: grid;
		gap: 0.3rem;
		margin-top: 0.75rem;
		font-size: 0.85rem;
		color: #5a524a;
	}
	.legend {
		display: flex;
		flex-wrap: wrap;
		align-items: center;
		gap: 0.4rem 1rem;
		color: #1d1a17;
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
		border: 2px solid #1d1a17;
		border-radius: 999px;
		overflow: hidden;
	}
	.toggle button {
		padding: 0.45rem 1rem;
		background: #fff;
		border: 0;
		color: #1d1a17;
		font: inherit;
		font-weight: 700;
		cursor: pointer;
	}
	.toggle button.on {
		background: #1d1a17;
		color: #ffd23f;
	}
</style>
