<script>
	// Netflix-style "Top 10" row: outlined rank numbers over portrait posters.
	// Hovering (or focusing) a card widens it to a landscape backdrop with stat chips
	// and a link to the film's most-viewed YouTube trailer.
	import { formatViews } from './colors.js';

	/** @type {{ films: { rank: number, tmdb_id: string, title: string, n_countries: number, views: number | null, video_id: string, poster: string, backdrop: string }[] }} */
	let { films } = $props();

	/** @type {HTMLDivElement | undefined} */
	let track = $state();
	let atStart = $state(true);
	let atEnd = $state(false);

	function updateEnds() {
		if (!track) return;
		atStart = track.scrollLeft < 8;
		atEnd = track.scrollLeft + track.clientWidth >= track.scrollWidth - 8;
	}

	/** @param {number} dir */
	function page(dir) {
		track?.scrollBy({ left: dir * track.clientWidth * 0.85, behavior: 'smooth' });
	}

	const pad = (n) => String(n).padStart(2, '0');
</script>

<div class="row">
	<div class="track" bind:this={track} onscroll={updateEnds}>
		{#each films as f (f.tmdb_id)}
			<article class="card" aria-label="{f.rank}. {f.title}">
				<span class="rank" aria-hidden="true">{pad(f.rank)}</span>
				<div class="frame">
					<img class="poster" src={f.poster} alt="" loading="lazy" />
					<img class="backdrop" src={f.backdrop} alt="" loading="lazy" />
					<div class="details">
						<h3>{f.title}</h3>
						<ul class="chips">
							<li>{f.views == null ? 'No trailer found' : formatViews(f.views).replace('views', 'trailer views')}</li>
							<li>Top 10 in {f.n_countries === 1 ? 'only the US' : `${f.n_countries} countries`}</li>
						</ul>
						{#if f.video_id}
							<a
								class="watch"
								href="https://www.youtube.com/watch?v={f.video_id}"
								target="_blank"
								rel="noreferrer"
								aria-label="Watch the {f.title} trailer on YouTube"
							>
								<svg viewBox="0 0 24 24" width="16" height="16" aria-hidden="true"><path d="M7 4.5v15l12-7.5z" fill="currentColor" /></svg>
								Watch trailer
							</a>
						{/if}
					</div>
				</div>
			</article>
		{/each}
	</div>

	<button class="arrow prev" disabled={atStart} onclick={() => page(-1)} aria-label="Previous films">
		<svg viewBox="0 0 24 24" width="28" height="28" aria-hidden="true"><path d="M15 5l-7 7 7 7" fill="none" stroke="currentColor" stroke-width="2.2" stroke-linecap="round" stroke-linejoin="round" /></svg>
	</button>
	<button class="arrow next" disabled={atEnd} onclick={() => page(1)} aria-label="More films">
		<svg viewBox="0 0 24 24" width="28" height="28" aria-hidden="true"><path d="M9 5l7 7-7 7" fill="none" stroke="currentColor" stroke-width="2.2" stroke-linecap="round" stroke-linejoin="round" /></svg>
	</button>
</div>

<style>
	.row {
		--h: 24rem; /* card height */
		--w: calc(var(--h) * 2 / 3); /* portrait poster */
		--w-open: calc(var(--h) * 16 / 9); /* landscape backdrop */
		position: relative;
		font-family: 'Helvetica Neue', Helvetica, Arial, sans-serif;
	}
	.track {
		display: flex;
		gap: 1.25rem;
		overflow-x: auto;
		scroll-behavior: smooth;
		scrollbar-width: none;
		padding: 0 3.5rem;
	}
	.track::-webkit-scrollbar {
		display: none;
	}
	.card {
		position: relative;
		flex: 0 0 auto;
		width: var(--w);
		padding-top: 2.6rem; /* room for the rank number to stick out above the frame */
		transition: width 0.45s cubic-bezier(0.2, 0.7, 0.2, 1);
	}
	.card:hover,
	.card:focus-within {
		width: var(--w-open);
	}
	.rank {
		position: absolute;
		top: 0;
		left: 0;
		z-index: 2;
		font-size: 7rem;
		font-weight: 500;
		line-height: 0.85;
		letter-spacing: -0.04em;
		color: transparent;
		-webkit-text-stroke: 3px #f5f5f1;
		/* keeps the outline readable over bright images */
		filter: drop-shadow(0 0 6px rgb(0 0 0 / 0.75));
		pointer-events: none;
	}
	.frame {
		position: relative;
		height: var(--h);
		overflow: hidden;
		background: #221f1f;
	}
	.frame img {
		position: absolute;
		inset: 0;
		width: 100%;
		height: 100%;
		object-fit: cover;
		transition: opacity 0.35s;
	}
	.backdrop {
		opacity: 0;
	}
	.card:hover .backdrop,
	.card:focus-within .backdrop {
		opacity: 1;
	}
	.card:hover .poster,
	.card:focus-within .poster {
		opacity: 0;
	}
	.details {
		position: absolute;
		inset: auto 0 0 0;
		padding: 4rem 1.5rem 1.4rem;
		background: linear-gradient(to top, rgb(0 0 0 / 0.92), rgb(0 0 0 / 0.6) 55%, transparent);
		opacity: 0;
		transition: opacity 0.3s 0.1s;
	}
	.card:hover .details,
	.card:focus-within .details {
		opacity: 1;
	}
	h3 {
		margin: 0 0 0.8rem;
		font-family: 'Bebas Neue', 'Helvetica Neue', Helvetica, Arial, sans-serif;
		font-size: 2.6rem;
		font-weight: 400;
		line-height: 1;
		color: #f5f5f1;
	}
	.chips {
		display: flex;
		flex-wrap: wrap;
		gap: 0.5rem;
		margin: 0 0 1rem;
		padding: 0;
		list-style: none;
	}
	.chips li {
		padding: 0.35rem 0.75rem;
		border-radius: 6px;
		background: rgb(34 31 31 / 0.9);
		border: 1px solid rgb(245 245 241 / 0.15);
		color: #f5f5f1;
		font-size: 0.85rem;
		font-weight: 500;
		white-space: nowrap;
	}
	.watch {
		display: inline-flex;
		align-items: center;
		gap: 0.45rem;
		padding: 0.55rem 1.1rem;
		border-radius: 4px;
		background: #f5f5f1;
		color: #000;
		font-size: 0.9rem;
		font-weight: 700;
	}
	.watch:hover {
		background: #fff;
	}
	.watch:focus-visible {
		outline: 2px solid #e50914;
		outline-offset: 2px;
	}
	.arrow {
		position: absolute;
		top: 2.6rem;
		bottom: 0;
		z-index: 3;
		width: 3rem;
		display: grid;
		place-items: center;
		padding: 0;
		border: 0;
		background: rgb(0 0 0 / 0.55);
		color: #f5f5f1;
		cursor: pointer;
		transition: opacity 0.2s, background 0.2s;
	}
	.arrow:hover,
	.arrow:focus-visible {
		background: rgb(0 0 0 / 0.8);
	}
	.prev {
		left: 0;
	}
	.next {
		right: 0;
	}
	.arrow:disabled {
		opacity: 0;
		pointer-events: none;
	}
</style>
