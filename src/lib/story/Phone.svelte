<script>
	// Illustration: a smartphone showing a generic video app's "Trending" page.
	//   variant 'trending' -> the most-viewed trailers (what the internet recommends)
	//   variant 'hidden'   -> one-country hits with many Top 10 weeks and few views
	// Numbers come from static/data/story_films.csv.
	import { asset } from '$app/paths';
	import { formatViews } from './colors.js';

	let { variant = 'trending' } = $props();

	const trending = [
		{ title: 'Despicable Me 2', views: 125696180, tone: '#ffd23f', vid: 'TlbnGSMJQbQ' },
		{ title: 'Hobbs & Shaw', views: 124447217, tone: '#ff6b35', vid: 'HZ7PAyCDwEg' },
		{ title: 'Godzilla vs. Kong', views: 111645951, tone: '#d7263d', vid: 'odM92ap8_c0' },
		{ title: 'Joker', views: 103935131, tone: '#7bc96f', vid: 'zAGVQLHvwOY' },
		{ title: 'Jurassic World', views: 94559248, tone: '#3f8fd6', vid: 'RFinNxS5KN4' },
		{ title: 'Adipurush', views: 93959386, tone: '#b06ad6', vid: 'scNmYjoR-qM' }
	];
	const hidden = [
		{ title: 'Face Off 6', country: 'Vietnam', weeks: 13, views: 195682, tone: '#b81d24', vid: 'L-XhraxUsAs' },
		{ title: 'Girls to Buy', country: 'Poland', weeks: 10, views: 469057, tone: '#c4483e', vid: 'Yjs8Q16pKnI' },
		{ title: 'İllegal Hayatlar', country: 'Turkey', weeks: 8, views: null, tone: '#7c0206' },
		{ title: 'Jagun Jagun', country: 'Nigeria', weeks: 7, views: null, tone: '#b81d24' },
		{ title: 'Kutsal Damacana 4', country: 'Turkey', weeks: 7, views: 150264, tone: '#c4483e', vid: 'BMznIv8jL9s' },
		{ title: 'Moo 2', country: 'Thailand', weeks: 7, views: null, tone: '#7c0206' }
	];
	const items = $derived(variant === 'trending' ? trending : hidden);
</script>

<figure class="phone-wrap">
	<div class="phone" class:hidden={variant === 'hidden'}>
		<span class="side-btn top" aria-hidden="true"></span>
		<span class="side-btn bottom" aria-hidden="true"></span>
		<div class="screen">
			<div class="status" aria-hidden="true">
				<span>9:41</span>
				<span class="island"></span>
				<span class="icons">▂▄▆ ▮</span>
			</div>
			<div class="search" aria-hidden="true">⌕ Search trailers</div>
			<div class="bar">
				<span class="tab on">{variant === 'trending' ? '🔥 Trending' : 'Not trending'}</span>
				<span class="tab">Movies</span>
				<span class="tab">Trailers</span>
			</div>
			<ul>
				{#each items as it (it.title)}
					<li>
						<!-- Real trailer thumbnail (static/thumbs, from pipeline/fetch_posters.py); the
						     gradient underneath shows if the file is missing or there is no trailer. -->
						<div class="thumb" class:none={!it.vid} style="--tone:{it.tone};{it.vid ? `background-image:url(${asset(`/thumbs/${it.vid}.jpg`)}), linear-gradient(135deg, ${it.tone}, #221f1f 150%)` : ''}">
							{#if it.vid}
								<svg viewBox="0 0 24 24" aria-hidden="true"><path d="M8 5v14l11-7z" fill="currentColor" /></svg>
							{:else}
								<span class="no-trailer">no trailer</span>
							{/if}
						</div>
						<div class="meta">
							<span class="name">{it.title} · Official Trailer</span>
							{#if variant === 'trending'}
								<span class="views big">{formatViews(it.views)}</span>
							{:else}
								<span class="weeks">{it.weeks} weeks in {it.country}'s Top 10</span>
								<span class="views small">{formatViews(it.views)}</span>
							{/if}
						</div>
					</li>
				{/each}
			</ul>
			<span class="home" aria-hidden="true"></span>
		</div>
	</div>
	<figcaption>
		{#if variant === 'trending'}
			The most-viewed trailers of films in a 2023 Netflix Top 10.
		{:else}
			Hits in just one country, with the trailer views they got.
		{/if}
	</figcaption>
</figure>

<style>
	.phone-wrap {
		margin: 0;
		display: grid;
		justify-items: center;
		gap: 2.5rem;
	}
	/* A modern smartphone: tall 9:19.5 body, thin bezel, rounded corners. */
	.phone {
		position: relative;
		width: min(20rem, 80vw);
		aspect-ratio: 9 / 19.5;
		padding: 0.6rem;
		background: #221f1f;
		border-radius: 3rem;
		transform: rotate(-4deg);
		box-shadow:
			0 0 0 3px #3a3530,
			0 0 0 16px #f6d77a,
			20px 24px 0 16px rgb(34 31 31 / 0.18);
	}
	.phone.hidden {
		transform: rotate(4deg);
		box-shadow:
			0 0 0 3px #3a3530,
			0 0 0 16px #e50914,
			20px 24px 0 16px rgb(34 31 31 / 0.18);
	}
	.side-btn {
		position: absolute;
		right: -6px;
		width: 4px;
		border-radius: 2px;
		background: #3a3530;
	}
	.side-btn.top {
		top: 22%;
		height: 3.5rem;
	}
	.side-btn.bottom {
		top: 36%;
		height: 2.2rem;
	}
	.screen {
		position: relative;
		height: 100%;
		padding: 0.6rem 0.85rem 1.6rem;
		background: #fff;
		border-radius: 2.5rem;
		overflow: hidden;
		display: flex;
		flex-direction: column;
	}
	.status {
		display: flex;
		align-items: center;
		justify-content: space-between;
		padding: 0.2rem 0.6rem 0.6rem;
		font-family: system-ui, sans-serif;
		font-size: 0.72rem;
		font-weight: 700;
		color: #221f1f;
	}
	.island {
		width: 5.5rem;
		height: 1.5rem;
		border-radius: 999px;
		background: #221f1f;
	}
	.icons {
		font-size: 0.6rem;
		letter-spacing: -0.05em;
	}
	.search {
		margin-bottom: 0.6rem;
		padding: 0.4rem 0.75rem;
		border-radius: 999px;
		background: #f0e8da;
		color: #8a8279;
		font-family: system-ui, sans-serif;
		font-size: 0.72rem;
	}
	.bar {
		display: flex;
		gap: 0.35rem;
		margin-bottom: 0.8rem;
	}
	.tab {
		padding: 0.2rem 0.55rem;
		border-radius: 999px;
		background: #f0e8da;
		color: #5a524a;
		font-family: system-ui, sans-serif;
		font-size: 0.68rem;
		white-space: nowrap;
	}
	.tab.on {
		background: #221f1f;
		color: #f6d77a;
		font-weight: 700;
	}
	ul {
		list-style: none;
		margin: 0;
		padding: 0;
		display: grid;
		gap: 0.8rem;
	}
	li {
		display: grid;
		grid-template-columns: 5.6rem minmax(0, 1fr);
		gap: 0.55rem;
		align-items: start;
	}
	.thumb {
		aspect-ratio: 16 / 9;
		border-radius: 6px;
		display: grid;
		place-items: center;
		/* the thumbnail image is set inline (so its URL resolves from the page, not this
		   stylesheet); the gradient shows if the file is missing */
		background: linear-gradient(135deg, var(--tone), #221f1f 150%);
		background-size: cover;
		background-position: center;
		background-repeat: no-repeat;
		color: #fff;
		overflow: hidden;
	}
	.thumb svg {
		width: 1.4rem;
		padding: 0.25rem 0.4rem;
		border-radius: 6px;
		background: rgb(0 0 0 / 0.55);
	}
	.thumb.none {
		background: repeating-linear-gradient(45deg, #e9e1d3 0 6px, #f4eee4 6px 12px);
		border: 1.5px dashed #9a9083;
	}
	.no-trailer {
		font-family: system-ui, sans-serif;
		font-size: 0.6rem;
		font-weight: 700;
		color: #5a524a;
	}
	.meta {
		display: grid;
		gap: 0.1rem;
		font-family: system-ui, sans-serif;
		font-size: 0.72rem;
		line-height: 1.25;
	}
	.name {
		font-weight: 700;
		color: #221f1f;
	}
	.views.big {
		color: #e50914;
		font-weight: 800;
		font-size: 0.85rem;
	}
	.weeks {
		color: #b81d24;
		font-weight: 800;
		font-size: 0.78rem;
	}
	.views.small {
		color: #8a8279;
		font-size: 0.68rem;
	}
	.home {
		position: absolute;
		bottom: 0.55rem;
		left: 50%;
		width: 7rem;
		height: 0.3rem;
		border-radius: 999px;
		background: #221f1f;
		transform: translateX(-50%);
	}
	figcaption {
		font-size: 0.85rem;
		color: #5a524a;
		text-align: center;
	}
</style>
