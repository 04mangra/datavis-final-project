<script>
	// Chart 2: the theater, seen from the stage. Each seat is one film from any country's
	// 2023 Top 10. Front rows = films that charted in 1 country, back rows = 31+ countries.
	// A seat's red shade is its trailer views (darker = more); an empty, outline-only seat
	// means no trailer was found.
	// Frame, curtains, footlights, aisles and sconces are decoration only, styled like the
	// map's marquee: dark red and gold around a cream floor.
	import * as d3 from 'd3';
	import { viewsRed, formatViews, INK, SEQ_REDS, VIEW_LABELS } from './colors.js';

	/** @type {{ films: any[], focus?: 'none'|'front'|'empty'|'back' }} */
	let { films, focus = 'none' } = $props();

	const EMPTY_STROKE = '#221f1f'; // outline of an empty seat (no trailer)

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
		if (focus === 'empty') return !(s.f.views > 0);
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
		aria-label="A theater seen from the stage. Each seat is a film; front rows are films popular in one country, back rows films popular in 31 or more countries. Darker seats have more trailer views; empty seats have no trailer."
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
			<!-- curtain folds in the marquee's reds -->
			<linearGradient id="drape" x1="0" x2="1">
				<stop offset="0" stop-color="#7c0206" />
				<stop offset="0.25" stop-color="#c8262e" />
				<stop offset="0.5" stop-color="#8c1018" />
				<stop offset="0.75" stop-color="#c8262e" />
				<stop offset="1" stop-color="#7c0206" />
			</linearGradient>
			<clipPath id="proscenium"><rect x="0" y="0" width={W} height={H} rx="16" /></clipPath>
			<radialGradient id="sconce" r="0.5">
				<stop offset="0" stop-color="#fff6d0" />
				<stop offset="1" stop-color="#f6d77a" stop-opacity="0" />
			</radialGradient>
		</defs>

		<g clip-path="url(#proscenium)">
		<!-- cream floor, so the red seats read clearly on the carpet -->
		<rect x="0" y="0" width={W} height={H} fill="#fbf3e4" />
		<!-- back wall of the auditorium, with sconces -->
		<path d={arc(rMax + 37, wallA0, wallA1)} fill="none" stroke="#5c0008" stroke-width="46" />
		<path d={arc(rMax + 14, wallA0, wallA1)} fill="none" stroke="#f6d77a" stroke-width="1.5" />
		{#each sconces as a, k (k)}
			<circle cx={CX + (rMax + 37) * Math.cos(a)} cy={CY + (rMax + 37) * Math.sin(a)} r="14" fill="url(#sconce)" />
			<circle cx={CX + (rMax + 37) * Math.cos(a)} cy={CY + (rMax + 37) * Math.sin(a)} r="3.5" fill="#f6d77a" />
		{/each}

		<!-- aisle carpets -->
		{#each aisles as d, k (k)}
			<path {d} fill="#221f1f" opacity="0.07" />
		{/each}

		<!-- the seats -->
		<g>
			{#each seats as s (s.f.title)}
				{@const fill = viewsRed(s.f.views)}
				<use
					href="#chair"
					x={-SEAT / 2}
					y={-SEAT / 2}
					width={SEAT}
					height={SEAT}
					transform="translate({s.x},{s.y}) rotate({s.rot})"
					fill={fill ?? 'none'}
					stroke={fill ? 'rgb(34 31 31 / 0.35)' : EMPTY_STROKE}
					stroke-width={fill ? 0.5 : 0.9}
					opacity={active(s) ? 1 : 0.1}
				/>
			{/each}
		</g>

		{#if hovered}
			<circle cx={hovered.x} cy={hovered.y} r="10" fill="none" stroke={INK} stroke-width="2" />
		{/if}

		{#each rowLabels as l (l.label)}
			<g transform="translate({l.x},{l.y})" class="row-label">
				<rect x="-66" y="-11" width="132" height="22" rx="11" fill="#fbf3e4" stroke="#221f1f" stroke-width="1.2" />
				<text text-anchor="middle" dy="5">{l.label}</text>
			</g>
		{/each}

		<!-- the stage you're standing on, with footlights -->
		<path d="M 260 {H} L 300 {CY + 18} Q {CX} {CY - 30} {W - 300} {CY + 18} L {W - 260} {H} Z" fill="#221f1f" />
		<path d="M 300 {CY + 18} Q {CX} {CY - 30} {W - 300} {CY + 18}" fill="none" stroke="#f6d77a" stroke-width="2.5" />
		{#each footlights as fx, k (k)}
			{@const fy = CY + 18 - 48 * (1 - ((fx - CX) / (CX - 300)) ** 2) * 0.5}
			<circle cx={fx} cy={fy + 8} r="4" fill="#f6d77a" />
			<circle cx={fx} cy={fy + 8} r="10" fill="url(#sconce)" />
		{/each}

		<!-- stage curtains framing the view, tied back at the sides -->
		<path d="M 0 0 L 150 0 Q 120 380 70 520 Q 150 700 210 {H} L 0 {H} Z" fill="url(#drape)" />
		<path d="M {W} 0 L {W - 150} 0 Q {W - 120} 380 {W - 70} 520 Q {W - 150} 700 {W - 210} {H} L {W} {H} Z" fill="url(#drape)" />
		<!-- gold edge on each curtain, gold tie-backs, valance and rod -->
		<path d="M 150 0 Q 120 380 70 520 Q 150 700 210 {H}" fill="none" stroke="#f6d77a" stroke-width="1.5" opacity="0.8" />
		<path d="M {W - 150} 0 Q {W - 120} 380 {W - 70} 520 Q {W - 150} 700 {W - 210} {H}" fill="none" stroke="#f6d77a" stroke-width="1.5" opacity="0.8" />
		{#each [70, W - 70] as tx (tx)}
			<rect x={tx - 16} y="512" width="32" height="12" rx="6" fill="#f6d77a" stroke="#7c0206" stroke-width="1" />
		{/each}
		<path d={valance} fill="url(#drape)" />
		<path d={valance} fill="none" stroke="#f6d77a" stroke-width="1.2" opacity="0.8" />
		<rect x="0" y="0" width={W} height="9" fill="#f6d77a" />
		</g>
		<!-- proscenium frame: dark red edge with a gold pinstripe, like the marquee -->
		<rect x="1.5" y="1.5" width={W - 3} height={H - 3} rx="15" fill="none" stroke="#5c0008" stroke-width="3" />
		<rect x="6" y="6" width={W - 12} height={H - 12} rx="11" fill="none" stroke="#f6d77a" stroke-width="1.2" opacity="0.85" />
	</svg>

	{#if hovered}
		<div class="tooltip" style="left:{tip.x}px; top:{tip.y}px">
			<strong class="film">{hovered.f.title}</strong>
			<span>
				{hovered.f.n_countries === 1 ? `Top 10 only in ${hovered.f.home}` : `Top 10 in ${hovered.f.n_countries} countries`}
			</span>
			<span class="views">Trailer: {formatViews(hovered.f.views)}</span>
		</div>
	{/if}

	{#snippet chair(fill)}
		<svg class="swatch" viewBox="-7 -7 14 12" aria-hidden="true">
			{#each CHAIR_PATHS as d (d)}
				<path
					{d}
					fill={fill ?? 'none'}
					stroke={fill ? 'rgb(34 31 31 / 0.45)' : EMPTY_STROKE}
					stroke-width={fill ? 0.6 : 0.9}
				/>
			{/each}
		</svg>
	{/snippet}

	<figcaption class="legend">
		<div class="key">
			<span class="key-title">Each seat</span>
			<span class="item">{@render chair(SEQ_REDS[3])} <span>= one film <small>(2,676 in all)</small></span></span>
		</div>
		<div class="key">
			<span class="key-title">Rows</span>
			<span class="item"><span>Front: Top 10 in <b>1</b> country → back: <b>31+</b> countries</span></span>
		</div>
		<div class="key">
			<span class="key-title">YouTube trailer views</span>
			<span class="ramp">
				{#each SEQ_REDS as col, k (col)}
					<span class="ramp-step">{@render chair(col)}<small>{VIEW_LABELS[k]}</small></span>
				{/each}
			</span>
		</div>
		<div class="key">
			<span class="key-title">Empty seat</span>
			<span class="item">{@render chair(null)} <span>= no trailer found</span></span>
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
	/* Legend card under the stage: a cream card like the map's, with sample seats. */
	.legend {
		display: flex;
		flex-wrap: wrap;
		justify-content: center;
		align-items: flex-start;
		gap: 0.6rem 2.2rem;
		width: fit-content;
		max-width: 100%;
		margin: 0.75rem auto 0;
		padding: 0.7rem 1.3rem;
		background: #fbf3e4;
		border-radius: 6px;
		box-shadow: 0 2px 0 rgb(34 31 31 / 0.25);
		font-size: 0.85rem;
		color: #221f1f;
	}
	.key {
		display: grid;
		gap: 0.3rem;
	}
	.key-title {
		font-weight: 700;
		font-size: 0.8rem;
		color: #221f1f;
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
	.ramp {
		display: flex;
		align-items: flex-start;
		gap: 0.35rem;
	}
	.ramp-step {
		display: grid;
		justify-items: center;
		gap: 0.1rem;
	}
	.ramp-step small {
		font-size: 0.68rem;
		color: #5a524a;
		white-space: nowrap;
	}
</style>
