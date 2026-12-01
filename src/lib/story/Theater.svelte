<script>
	// Chart 2: the theater, seen from the stage. Each seat is one film from any country's
	// 2023 Top 10. Front rows = films that charted in 1 country, back rows = 31+ countries.
	// A seat is lit by its trailer views; a dashed seat means no trailer was found.
	// Curtains, footlights, aisles, sconces and exit signs are decoration only.
	import * as d3 from 'd3';
	import { glowColor, formatViews, NONE, RED, INK } from './colors.js';

	/** @type {{ films: any[], focus?: 'none'|'front'|'back', localOnly?: boolean }} */
	let { films, focus = 'none', localOnly = $bindable(false) } = $props();

	const W = 1400;
	const H = 860;
	const CX = W / 2;
	const CY = 745; // stage edge
	const PITCH = 13; // seat spacing along a row
	const SEAT = 11.5; // chair width
	const ROW_GAP = 14;
	const R0 = 165;
	const SPAN = 2.55; // radians of arc each row covers
	const AISLE = 0.07; // radians taken by each of the two aisles

	const buckets = [
		{ key: '1', label: '1 country', test: (n) => n === 1 },
		{ key: '2-3', label: '2–3 countries', test: (n) => n >= 2 && n <= 3 },
		{ key: '4-10', label: '4–10 countries', test: (n) => n >= 4 && n <= 10 },
		{ key: '11-30', label: '11–30 countries', test: (n) => n >= 11 && n <= 30 },
		{ key: '31+', label: '31+ countries', test: (n) => n >= 31 }
	];
	const bucketOf = (n) => buckets.find((b) => b.test(n)).key;

	// Seat angles for a row of radius r: three blocks split by two aisles.
	function rowAngles(r) {
		const usable = SPAN - 2 * AISLE;
		const count = Math.floor((r * usable) / PITCH);
		const per = usable / count;
		const out = [];
		for (let k = 0; k < count; k++) {
			let a = -SPAN / 2 + per * (k + 0.5);
			// push seats past the aisles at one third and two thirds of the span
			if (a > -SPAN / 2 + usable / 3) a += AISLE;
			if (a > -SPAN / 2 + (2 * usable) / 3 + AISLE) a += AISLE;
			out.push(a - Math.PI / 2);
		}
		return out;
	}

	// Lay seats out row by row from the front, fewest countries first.
	const layout = $derived.by(() => {
		const sorted = [...films].sort((a, b) => a.n_countries - b.n_countries);
		const seats = [];
		const rowsOut = [];
		let i = 0;
		let row = 0;
		let r = R0;
		while (i < sorted.length) {
			r = R0 + row * ROW_GAP;
			const angles = rowAngles(r);
			const slice = sorted.slice(i, i + angles.length);
			rowsOut.push({ r, bucket: bucketOf(slice[0].n_countries) });
			slice.forEach((f, k) => {
				const a = angles[k];
				seats.push({
					f,
					x: CX + r * Math.cos(a),
					y: CY + r * Math.sin(a),
					rot: (a * 180) / Math.PI + 90,
					bucket: bucketOf(f.n_countries)
				});
			});
			i += angles.length;
			row++;
		}
		return { seats, rows: rowsOut, rMax: r };
	});

	const seats = $derived(layout.seats);
	const rMax = $derived(layout.rMax);

	// Label each reach group in the left aisle, at the radius of its first row. Groups
	// with only a row or two sit close together, so nudge labels apart if needed.
	const rowLabels = $derived.by(() => {
		const usable = SPAN - 2 * AISLE;
		const a = -Math.PI / 2 - SPAN / 2 + usable / 3 + AISLE / 2;
		let last = -Infinity;
		return buckets
			.map((b) => {
				const rs = layout.rows.filter((r) => r.bucket === b.key);
				if (!rs.length) return null;
				const r = Math.max(rs[0].r, last + 32);
				last = r;
				return { label: b.label, x: CX + r * Math.cos(a), y: CY + r * Math.sin(a) };
			})
			.filter(Boolean);
	});

	// Aisle carpets run from the stage to the back wall.
	const aisles = $derived(
		[1 / 3, 2 / 3].map((u, j) => {
			const usable = SPAN - 2 * AISLE;
			const a = -Math.PI / 2 - SPAN / 2 + usable * u + AISLE * (j + 0.5);
			const w = AISLE * 0.8;
			const p = (rr, aa) => `${CX + rr * Math.cos(aa)} ${CY + rr * Math.sin(aa)}`;
			return `M ${p(R0 - 10, a - w / 2)} L ${p(rMax + 12, a - w / 2)} L ${p(rMax + 12, a + w / 2)} L ${p(R0 - 10, a + w / 2)} Z`;
		})
	);

	const arc = (rr, a0, a1) =>
		`M ${CX + rr * Math.cos(a0)} ${CY + rr * Math.sin(a0)} A ${rr} ${rr} 0 0 1 ${CX + rr * Math.cos(a1)} ${CY + rr * Math.sin(a1)}`;
	const wallA0 = -Math.PI / 2 - SPAN / 2 - 0.05;
	const wallA1 = -Math.PI / 2 + SPAN / 2 + 0.05;
	const sconces = $derived(d3.range(9).map((k) => wallA0 + ((wallA1 - wallA0) * (k + 0.5)) / 9));

	const delaunay = $derived(d3.Delaunay.from(seats, (s) => s.x, (s) => s.y));

	function active(s) {
		if (localOnly && !s.f.is_local) return false;
		if (focus === 'front') return s.bucket === '1';
		if (focus === 'back') return s.bucket === '11-30' || s.bucket === '31+';
		return true;
	}

	let svg;
	let hovered = $state(null);
	let tip = $state({ x: 0, y: 0 });

	function onMove(event) {
		const pt = svg.createSVGPoint();
		pt.x = event.clientX;
		pt.y = event.clientY;
		const p = pt.matrixTransform(svg.getScreenCTM().inverse());
		const s = seats[delaunay.find(p.x, p.y)];
		if (s && Math.hypot(s.x - p.x, s.y - p.y) < 14) {
			hovered = s;
			const box = svg.parentElement.getBoundingClientRect();
			tip = { x: event.clientX - box.left, y: event.clientY - box.top };
		} else hovered = null;
	}

	// Scalloped valance across the top of the frame.
	const valance = (() => {
		const n = 18;
		const w = W / n;
		let d = `M 0 0 L ${W} 0 L ${W} 34`;
		for (let k = n; k > 0; k--) d += ` Q ${w * k - w / 2} 70 ${w * (k - 1)} 34`;
		return d + ' Z';
	})();
	// Legend: sample seats along the trailer-views scale (log, same as the glow).
	const rampViews = [2e5, 1e6, 4e6, 15e6, 6e7];
	const CHAIR_PATHS = [
		'M -4.2 -5 Q -4.2 -6.2 -3 -6.2 L 3 -6.2 Q 4.2 -6.2 4.2 -5 L 4.2 1 L -4.2 1 Z',
		'M -4.8 0.4 h 9.6 v 3.6 h -9.6 Z',
		'M -6 -1.8 h 1.7 v 6 h -1.7 Z',
		'M 4.3 -1.8 h 1.7 v 6 h -1.7 Z'
	];

	const footlights = d3.range(26).map((k) => 300 + (k * 800) / 25);
</script>

<figure class="theater">
	<svg
		bind:this={svg}
		viewBox="0 0 {W} {H}"
		role="img"
		aria-label="A theater seen from the stage. Each seat is a film; front rows are films popular in one country, back rows films popular in 31 or more countries. Seats are lit by trailer views."
		onpointermove={onMove}
		onpointerleave={() => (hovered = null)}
	>
		<defs>
			<!-- one theater chair, front view, facing the stage (down) -->
			<symbol id="chair" viewBox="-6 -6 12 12" overflow="visible">
				<path d="M -4.2 -5 Q -4.2 -6.2 -3 -6.2 L 3 -6.2 Q 4.2 -6.2 4.2 -5 L 4.2 1 L -4.2 1 Z" />
				<rect x="-4.8" y="0.4" width="9.6" height="3.6" rx="1.3" />
				<rect x="-6" y="-1.8" width="1.7" height="6" rx="0.8" />
				<rect x="4.3" y="-1.8" width="1.7" height="6" rx="0.8" />
			</symbol>
			<filter id="seat-glow" x="-20%" y="-20%" width="140%" height="140%">
				<feGaussianBlur stdDeviation="2" result="b" />
				<feMerge><feMergeNode in="b" /><feMergeNode in="SourceGraphic" /></feMerge>
			</filter>
			<linearGradient id="drape" x1="0" x2="1">
				<stop offset="0" stop-color="#9e1428" />
				<stop offset="0.25" stop-color={RED} />
				<stop offset="0.5" stop-color="#9e1428" />
				<stop offset="0.75" stop-color={RED} />
				<stop offset="1" stop-color="#9e1428" />
			</linearGradient>
			<radialGradient id="exit-halo" r="0.5">
				<stop offset="0" stop-color="#3ddc84" stop-opacity="0.35" />
				<stop offset="1" stop-color="#3ddc84" stop-opacity="0" />
			</radialGradient>
			<filter id="exit-glow" x="-30%" y="-60%" width="160%" height="220%">
				<feGaussianBlur stdDeviation="1.6" result="b" />
				<feMerge><feMergeNode in="b" /><feMergeNode in="SourceGraphic" /></feMerge>
			</filter>
			<radialGradient id="sconce" r="0.5">
				<stop offset="0" stop-color="#fff6d0" />
				<stop offset="1" stop-color="#f6d77a" stop-opacity="0" />
			</radialGradient>
		</defs>

		<!-- back wall of the auditorium, with sconces -->
		<path d={arc(rMax + 37, wallA0, wallA1)} fill="none" stroke="#7a1c2b" stroke-width="46" />
		{#each sconces as a, k (k)}
			<circle cx={CX + (rMax + 37) * Math.cos(a)} cy={CY + (rMax + 37) * Math.sin(a)} r="14" fill="url(#sconce)" />
			<circle cx={CX + (rMax + 37) * Math.cos(a)} cy={CY + (rMax + 37) * Math.sin(a)} r="3.5" fill="#f6d77a" />
		{/each}

		<!-- aisle carpets -->
		{#each aisles as d, k (k)}
			<path {d} fill="#b8333f" opacity="0.35" />
		{/each}

		<!-- the seats -->
		<g filter="url(#seat-glow)">
			{#each seats as s (s.f.title)}
				{@const fill = glowColor(s.f.views, s.f.is_local)}
				<use
					href="#chair"
					x={-SEAT / 2}
					y={-SEAT / 2}
					width={SEAT}
					height={SEAT}
					transform="translate({s.x},{s.y}) rotate({s.rot})"
					fill={fill === 'none' ? '#f4ede1' : fill}
					stroke={fill === 'none' ? NONE : 'rgb(34 31 31 / 0.4)'}
					stroke-width="0.6"
					stroke-dasharray={fill === 'none' ? '1.5 1' : null}
					opacity={active(s) ? 1 : 0.1}
				/>
			{/each}
		</g>

		{#if hovered}
			<circle cx={hovered.x} cy={hovered.y} r="10" fill="none" stroke={INK} stroke-width="2" />
		{/if}

		{#each rowLabels as l (l.label)}
			<g transform="translate({l.x},{l.y})" class="row-label">
				<rect x="-70" y="-12" width="140" height="24" rx="11" fill="#fff" stroke="#221f1f" stroke-width="1.5" />
				<text text-anchor="middle" dy="5">{l.label}</text>
			</g>
		{/each}

		<!-- exit signs: lit boxes mounted on the wall, not buttons -->
		{#each [190, W - 190] as ex (ex)}
			<g transform="translate({ex},{122})" aria-hidden="true">
				<ellipse cx="0" cy="2" rx="62" ry="30" fill="url(#exit-halo)" />
				<rect x="-3" y="-30" width="6" height="16" fill="#3a3530" />
				<rect x="-38" y="-16" width="76" height="30" fill="#221f1f" stroke="#3a3530" stroke-width="3" />
				<text x="0" y="7" text-anchor="middle" class="exit" filter="url(#exit-glow)">EXIT</text>
			</g>
		{/each}

		<!-- the stage you're standing on, with footlights -->
		<path d="M 260 {H} L 300 {CY + 18} Q {CX} {CY - 30} {W - 300} {CY + 18} L {W - 260} {H} Z" fill="#5b3a26" />
		<path d="M 300 {CY + 18} Q {CX} {CY - 30} {W - 300} {CY + 18}" fill="none" stroke="#e8a200" stroke-width="4" />
		{#each footlights as fx, k (k)}
			{@const fy = CY + 18 - 48 * (1 - ((fx - CX) / (CX - 300)) ** 2) * 0.5}
			<circle cx={fx} cy={fy + 8} r="4" fill="#f6d77a" />
			<circle cx={fx} cy={fy + 8} r="10" fill="url(#sconce)" />
		{/each}
		<text x={CX} y={H - 30} text-anchor="middle" class="stage">YOU ARE HERE · ON STAGE</text>

		<!-- stage curtains framing the view, tied back at the sides -->
		<path d="M 0 0 L 150 0 Q 120 380 70 520 Q 150 700 210 {H} L 0 {H} Z" fill="url(#drape)" />
		<path d="M {W} 0 L {W - 150} 0 Q {W - 120} 380 {W - 70} 520 Q {W - 150} 700 {W - 210} {H} L {W} {H} Z" fill="url(#drape)" />
		{#each [70, W - 70] as tx (tx)}
			<rect x={tx - 16} y="512" width="32" height="14" rx="6" fill="#e8a200" />
		{/each}
		<path d={valance} fill="url(#drape)" />
		<rect x="0" y="0" width={W} height="10" fill="#e8a200" />
	</svg>

	{#if hovered}
		<div class="tooltip" style="left:{tip.x}px; top:{tip.y}px">
			<strong class="film">{hovered.f.title}</strong>
			<span>
				{hovered.f.n_countries === 1 ? `Top 10 only in ${hovered.f.home}` : `Top 10 in ${hovered.f.n_countries} countries`}
				· {hovered.f.is_local ? 'local film' : 'global film'}
			</span>
			<span class="views">Trailer: {formatViews(hovered.f.views)}</span>
		</div>
	{/if}

	{#snippet chair(fill, dashed = false)}
		<svg class="swatch" viewBox="-7 -7 14 12" aria-hidden="true">
			{#each CHAIR_PATHS as d (d)}
				<path
					{d}
					fill={dashed ? '#f4ede1' : fill}
					stroke={dashed ? NONE : 'rgb(34 31 31 / 0.45)'}
					stroke-width="0.6"
					stroke-dasharray={dashed ? '1.5 1' : null}
				/>
			{/each}
		</svg>
	{/snippet}

	<figcaption class="legend">
		<div class="key">
			<span class="key-title">Each seat</span>
			<span class="item">{@render chair(glowColor(4e6, false))} <span>= one film <small>(2,676 in all)</small></span></span>
		</div>
		<div class="key">
			<span class="key-title">Rows</span>
			<span class="item"><span>Front: Top 10 in <b>1</b> country → back: <b>31+</b> countries</span></span>
		</div>
		<div class="key">
			<span class="key-title">Brightness = YouTube trailer views</span>
			<div class="ramps">
				<span class="ramp-name">Global film</span>
				<span class="ramp">{#each rampViews as v (v)}{@render chair(glowColor(v, false))}{/each}</span>
				<span class="ramp-name">Local film</span>
				<span class="ramp">{#each rampViews as v (v)}{@render chair(glowColor(v, true))}{/each}</span>
				<span></span>
				<span class="ramp-ends"><span>≤200K</span><span>60M+</span></span>
			</div>
		</div>
		<div class="key">
			<span class="key-title">Try it</span>
			<button type="button" class="switch" role="switch" aria-checked={localOnly} onclick={() => (localOnly = !localOnly)}>
				<span class="track" aria-hidden="true"><span class="knob"></span></span>
				Local films only
			</button>
		</div>
		<div class="key">
			<span class="key-title">No trailer</span>
			<span class="item">{@render chair(null, true)} <span>dashed = none found</span></span>
		</div>
	</figcaption>
</figure>

<style>
	.theater {
		position: relative;
		width: 100%;
		max-width: 110rem;
		margin: 0;
		color: #221f1f;
	}
	svg {
		width: 100%;
		height: auto;
		max-height: 76vh;
		display: block;
		touch-action: none;
	}
	use {
		transition: opacity 0.5s;
	}
	.switch {
		display: flex;
		align-items: center;
		gap: 0.5rem;
		padding: 0.25rem 0.8rem 0.25rem 0.3rem;
		border: 2px solid #221f1f;
		border-radius: 999px;
		background: #fff;
		box-shadow: 3px 3px 0 #221f1f;
		font: inherit;
		font-weight: 700;
		color: #221f1f;
		cursor: pointer;
		transition: transform 0.1s, box-shadow 0.1s;
	}
	.switch:hover {
		background: #fff6d0;
	}
	.switch:active {
		transform: translate(2px, 2px);
		box-shadow: 1px 1px 0 #221f1f;
	}
	.switch:focus-visible {
		outline: 3px solid #1f6fd1;
		outline-offset: 2px;
	}
	.track {
		position: relative;
		width: 2.4rem;
		height: 1.3rem;
		border-radius: 999px;
		background: #d9d0c2;
		transition: background 0.2s;
	}
	.knob {
		position: absolute;
		top: 0.15rem;
		left: 0.15rem;
		width: 1rem;
		height: 1rem;
		border-radius: 50%;
		background: #fff;
		border: 1.5px solid #221f1f;
		transition: transform 0.2s;
	}
	.switch[aria-checked='true'] .track {
		background: #1f6fd1;
	}
	.switch[aria-checked='true'] .knob {
		transform: translateX(1.1rem);
	}
	.stage {
		font-family: 'Bungee', system-ui, sans-serif;
		font-size: 18px;
		fill: #f6d77a;
		letter-spacing: 0.1em;
	}
	.exit {
		font-family: 'Bungee', system-ui, sans-serif;
		font-size: 17px;
		letter-spacing: 0.08em;
		fill: #5dff9e;
	}
	.row-label text {
		font-size: 13px;
		font-weight: 700;
		fill: #221f1f;
	}
	.tooltip {
		position: absolute;
		transform: translate(14px, -110%);
		display: grid;
		gap: 0.1rem;
		max-width: 17rem;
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
	/* Legend card under the stage: sample seats, so the key looks like the chart. */
	.legend {
		display: flex;
		flex-wrap: wrap;
		justify-content: center;
		align-items: flex-start;
		gap: 0.6rem 2.2rem;
		width: fit-content;
		max-width: 100%;
		margin: 0.6rem auto 0;
		padding: 0.7rem 1.4rem;
		background: #fff;
		border: 2px solid #221f1f;
		border-radius: 10px;
		box-shadow: 4px 4px 0 rgb(34 31 31 / 0.15);
		font-size: 0.85rem;
		color: #221f1f;
	}
	.key {
		display: grid;
		gap: 0.3rem;
	}
	.key-title {
		font-family: 'Bungee', system-ui, sans-serif;
		font-size: 0.72rem;
		letter-spacing: 0.04em;
		color: #5a524a;
	}
	.item {
		display: flex;
		align-items: center;
		gap: 0.35rem;
	}
	.item small {
		color: #5a524a;
	}
	.swatch {
		width: 1.25rem;
		height: 1.1rem;
		flex: none;
	}
	.ramps {
		display: grid;
		grid-template-columns: auto auto;
		justify-content: start;
		align-items: center;
		column-gap: 0.4rem;
		row-gap: 0.1rem;
	}
	.ramp {
		display: flex;
		align-items: center;
		gap: 0.1rem;
	}
	.ramp-name {
		font-weight: 700;
		white-space: nowrap;
	}
	.ramp-ends {
		display: flex;
		justify-content: space-between;
		font-size: 0.72rem;
		color: #5a524a;
	}
</style>
