<script>
	// Illustration: three icebergs filling the screen, one per country's biggest local hit
	// (the same three films as the comparison page that follows). Tip above the water =
	// trailer views (tip area scales with views, so the 16K tip really is that small).
	// Body under the water = weeks in that country's Top 10.
	// Numbers come from static/data/story_countries.csv (local_film, local_weeks, local_views).
	const films = [
		{ title: 'Tu Jhoothi Main Makkaar', where: "India's biggest local hit", weeks: 9, views: 78172583, cx: 640 },
		{ title: 'Hustler vs Scammer', where: "Vietnam's biggest local hit", weeks: 25, views: 16075, cx: 960 },
		{ title: 'Sing 2', where: "The US's biggest local hit", weeks: 13, views: 49663761, cx: 1250 }
	];
	const W = 1440;
	const H = 900;
	const WATER = 400;
	const MAX_TIP = 220;
	const WEEK = 15; // px of depth per week in the Top 10
	const MIN_LABEL = 150; // a tip this short still gets its label this high, with an arrow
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
	const waves = Array.from({ length: 72 }, (_, k) => k * 60 - W);
</script>

<figure class="icebergs">
	<svg
		viewBox="0 0 {W} {H}"
		preserveAspectRatio="xMidYMid meet"
		overflow="visible"
		role="img"
		aria-label="Three icebergs. Tu Jhoothi Main Makkaar, India's biggest local hit: a 78.2 million view tip on 9 weeks in the Top 10. Hustler vs Scammer, Vietnam's: a tiny 16 thousand view tip on a 25-week body. Sing 2, the US's: a 49.7 million view tip on 13 weeks."
	>
		<defs>
			<linearGradient id="sky" gradientUnits="userSpaceOnUse" x1="0" y1="0" x2="0" y2={WATER}>
				<stop offset="0" stop-color="#f4f9ff" />
				<stop offset="1" stop-color="#cfe4f8" />
			</linearGradient>
			<linearGradient id="sea" gradientUnits="userSpaceOnUse" x1="0" y1={WATER} x2="0" y2={H}>
				<stop offset="0" stop-color="#2f7fd8" />
				<stop offset="1" stop-color="#0b2a55" />
			</linearGradient>
			<linearGradient id="ice" x1="0" y1="0" x2="1" y2="1">
				<stop offset="0" stop-color="#ffffff" />
				<stop offset="1" stop-color="#e3f0fc" />
			</linearGradient>
		</defs>
		<!-- sky and sea run far past the drawing so they fill any window shape -->
		<rect x={-W} y={-H} width={W * 3} height={WATER + H} fill="url(#sky)" />
		<rect x={-W} y={WATER} width={W * 3} height={H * 2 - WATER} fill="url(#sea)" />

		{#each films as f (f.title)}
			{@const h = tipH(f.views)}
			{@const d = f.weeks * WEEK}
			{@const top = WATER - Math.max(h, MIN_LABEL)}
			<path d={below(f.cx, d)} fill="#9cc8f2" stroke="#0b2a55" stroke-width="2" opacity="0.95" />
			<path d={above(f.cx, h)} fill="url(#ice)" stroke="#0b2a55" stroke-width="3" stroke-linejoin="round" />

			<!-- above the water: name, country, views -->
			<text x={f.cx} y={top - 50} text-anchor="middle" class="name">{f.title}</text>
			<text x={f.cx} y={top - 27} text-anchor="middle" class="where">{f.where}</text>
			{#if h < MIN_LABEL}
				<text x={f.cx} y={WATER - 78} text-anchor="middle" class="views">{fmt(f.views)} views</text>
				<path d="M {f.cx} {WATER - 66} L {f.cx} {WATER - 14}" stroke="#0b2a55" stroke-width="2" />
				<path d="M {f.cx - 7} {WATER - 16} L {f.cx + 7} {WATER - 16} L {f.cx} {WATER - 4} Z" fill="#0b2a55" />
				<text x={f.cx - 12} y={WATER - 28} text-anchor="end" class="note">the whole tip</text>
			{:else}
				<text x={f.cx} y={WATER - 36} text-anchor="middle" class="views">{fmt(f.views)} views</text>
			{/if}

			<!-- below the water: weeks, under the body -->
			<text x={f.cx} y={WATER + d + 34} text-anchor="middle" class="depth">{f.weeks} weeks</text>
			<text x={f.cx} y={WATER + d + 58} text-anchor="middle" class="depth-sub">in the Top 10</text>
		{/each}

		<!-- waterline and wave marks -->
		<line x1={-W} x2={W * 2} y1={WATER} y2={WATER} stroke="#0b2a55" stroke-width="3" />
		{#each waves as wx (wx)}
			<path d="M {wx} {WATER + 14} q 15 -8 30 0" fill="none" stroke="#bcdcff" stroke-width="2" opacity="0.6" />
		{/each}
		<text x={24} y={WATER - 14} class="axis">ONLINE BUZZ ↑</text>
		<text x={24} y={WATER + 34} class="axis under">WHAT PEOPLE WATCHED ↓</text>
	</svg>
</figure>

<style>
	.icebergs {
		position: relative;
		margin: 0;
		width: 100%;
		height: 100%;
		overflow: hidden; /* the sky and sea run past the drawing; keep them inside the scene */
	}
	svg {
		width: 100%;
		height: 100%;
		display: block;
	}
	.name {
		font-family: 'Bungee', system-ui, sans-serif;
		font-size: 24px;
		fill: #0b2a55;
	}
	.where {
		font-size: 17px;
		font-weight: 700;
		fill: #2a5d93;
	}
	.views {
		font-family: 'Bungee', system-ui, sans-serif;
		font-size: 26px;
		fill: #1f6fd1;
	}
	.note {
		font-family: 'Walter Turncoat', cursive;
		font-size: 18px;
		fill: #0b2a55;
	}
	.depth {
		font-family: 'Bungee', system-ui, sans-serif;
		font-size: 24px;
		fill: #fff;
	}
	.depth-sub {
		font-size: 17px;
		font-weight: 700;
		fill: #dbeaff;
	}
	.axis {
		font-family: 'Bungee', system-ui, sans-serif;
		font-size: 16px;
		fill: #0b2a55;
	}
	.axis.under {
		fill: #dbeaff;
	}
</style>
