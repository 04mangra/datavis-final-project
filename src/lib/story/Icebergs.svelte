<script>
	// Illustration: two icebergs filling the screen. Tip above the water = trailer views
	// (tip area scales with views, so the 16K tip really is that small). Body under the
	// water = weeks in the country's Top 10. Both films were Top 10 hits in one country only.
	const films = [
		{ title: 'Trolls', where: 'Top 10 only in the US', weeks: 7, views: 36398890, cx: 820, color: '#8a5f00' },
		{ title: 'Hustler vs Scammer', where: 'Top 10 only in Vietnam', weeks: 25, views: 16075, cx: 1210, color: '#1f6fd1' }
	];
	const W = 1440;
	const H = 900;
	const WATER = 400;
	const MAX_TIP = 270;
	const WEEK = 18; // px of depth per week in the Top 10
	const maxViews = Math.max(...films.map((f) => f.views));
	const tipH = (v) => MAX_TIP * Math.sqrt(v / maxViews);
	const fmt = (v) => (v >= 1e6 ? `${(v / 1e6).toFixed(1)}M` : `${Math.round(v / 1e3)}K`);

	function above(cx, h) {
		const w = Math.max(3, h * 0.75);
		return `M ${cx - w} ${WATER} L ${cx - w * 0.45} ${WATER - h * 0.65} L ${cx - w * 0.1} ${WATER - h} L ${cx + w * 0.3} ${WATER - h * 0.8} L ${cx + w * 0.6} ${WATER - h * 0.45} L ${cx + w} ${WATER} Z`;
	}
	function below(cx, depth) {
		const w = Math.max(60, depth * 0.32);
		return `M ${cx - w * 0.9} ${WATER} L ${cx + w * 0.95} ${WATER} L ${cx + w} ${WATER + depth * 0.3} L ${cx + w * 0.65} ${WATER + depth * 0.75} L ${cx + w * 0.1} ${WATER + depth}
			L ${cx - w * 0.45} ${WATER + depth * 0.88} L ${cx - w} ${WATER + depth * 0.45} Z`;
	}
	const waves = Array.from({ length: 24 }, (_, k) => k * 60);
</script>

<figure class="icebergs">
	<svg
		viewBox="0 0 {W} {H}"
		preserveAspectRatio="xMidYMid slice"
		role="img"
		aria-label="Two icebergs. Trolls, a US-only hit: a big tip of 36.4 million trailer views on 7 weeks in the Top 10. Hustler vs Scammer, a Vietnam-only hit: a tiny tip of 16 thousand views on a 25-week body."
	>
		<defs>
			<linearGradient id="sky" x1="0" y1="0" x2="0" y2="1">
				<stop offset="0" stop-color="#fbf3e4" />
				<stop offset="1" stop-color="#dcecf9" />
			</linearGradient>
			<linearGradient id="sea" x1="0" y1="0" x2="0" y2="1">
				<stop offset="0" stop-color="#2f7fd8" />
				<stop offset="1" stop-color="#0b2a55" />
			</linearGradient>
		</defs>
		<rect width={W} height={WATER} fill="url(#sky)" />
		<rect y={WATER} width={W} height={H - WATER} fill="url(#sea)" />

		{#each films as f (f.title)}
			{@const h = tipH(f.views)}
			{@const d = f.weeks * WEEK}
			<path d={below(f.cx, d)} fill="#9cc8f2" stroke="#0b2a55" stroke-width="2" opacity="0.95" />
			<path d={above(f.cx, h)} fill="#fff" stroke="#1d1a17" stroke-width="3" stroke-linejoin="round" />
			<text x={f.cx - Math.max(60, d * 0.32) - 16} y={WATER + Math.max(d * 0.55, 60)} text-anchor="end" class="depth">
				{f.weeks} weeks
			</text>
			<text x={f.cx - Math.max(60, d * 0.32) - 16} y={WATER + Math.max(d * 0.55, 60) + 26} text-anchor="end" class="depth-sub">in the Top 10</text>
		{/each}

		<!-- labels above the water -->
		<text x={films[0].cx} y={WATER - tipH(films[0].views) - 52} text-anchor="middle" class="name">{films[0].title}</text>
		<text x={films[0].cx} y={WATER - tipH(films[0].views) - 28} text-anchor="middle" class="where">{films[0].where}</text>
		<text x={films[0].cx} y={WATER - 40} text-anchor="middle" class="views" fill={films[0].color}>
			{fmt(films[0].views)} views
		</text>

		<text x={films[1].cx} y={WATER - 240} text-anchor="middle" class="name">{films[1].title}</text>
		<text x={films[1].cx} y={WATER - 216} text-anchor="middle" class="where">{films[1].where}</text>
		<text x={films[1].cx} y={WATER - 70} text-anchor="middle" class="views" fill={films[1].color}>{fmt(films[1].views)} views</text>
		<path d="M {films[1].cx} {WATER - 58} L {films[1].cx} {WATER - 14}" stroke="#1d1a17" stroke-width="2" marker-end="url(#arrow)" />
		<text x={films[1].cx - 14} y={WATER - 26} text-anchor="end" class="note">the whole tip</text>
		<defs>
			<marker id="arrow" viewBox="0 0 10 10" refX="5" refY="9" markerWidth="8" markerHeight="8" orient="auto">
				<path d="M 0 0 L 10 0 L 5 10 Z" fill="#1d1a17" transform="rotate(-90 5 5)" />
			</marker>
		</defs>

		<!-- waterline and wave marks -->
		<line x1="0" x2={W} y1={WATER} y2={WATER} stroke="#1d1a17" stroke-width="3" />
		{#each waves as wx (wx)}
			<path d="M {wx} {WATER + 14} q 15 -8 30 0" fill="none" stroke="#bcdcff" stroke-width="2" opacity="0.6" />
		{/each}
		<text x={W - 24} y={WATER - 14} text-anchor="end" class="axis">ONLINE BUZZ ↑</text>
		<text x={W - 24} y={WATER + 34} text-anchor="end" class="axis under">WHAT PEOPLE WATCHED ↓</text>
	</svg>
	<figcaption>
		Above the water: YouTube trailer views (tip area scales with views). Below: weeks in the country's Netflix Top 10.
	</figcaption>
</figure>

<style>
	.icebergs {
		position: relative;
		margin: 0;
		width: 100%;
		height: 100%;
	}
	svg {
		width: 100%;
		height: 100%;
		display: block;
	}
	.name {
		font-family: 'Bungee', system-ui, sans-serif;
		font-size: 30px;
		fill: #1d1a17;
	}
	.where {
		font-size: 18px;
		font-weight: 700;
		fill: #5a524a;
	}
	.views {
		font-family: 'Bungee', system-ui, sans-serif;
		font-size: 30px;
	}
	.note {
		font-family: 'Walter Turncoat', cursive;
		font-size: 18px;
		fill: #1d1a17;
	}
	.depth {
		font-family: 'Bungee', system-ui, sans-serif;
		font-size: 24px;
		fill: #fff;
	}
	.depth-sub {
		font-size: 18px;
		font-weight: 700;
		fill: #dbeaff;
	}
	.axis {
		font-family: 'Bungee', system-ui, sans-serif;
		font-size: 16px;
		fill: #1d1a17;
	}
	.axis.under {
		fill: #dbeaff;
	}
	figcaption {
		position: absolute;
		left: 0;
		right: 0;
		bottom: 0.75rem;
		text-align: center;
		font-size: 0.85rem;
		color: #dbeaff;
	}
</style>
