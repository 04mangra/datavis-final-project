<script>
	import { asset } from '$app/paths';
	// Illustration: four country posters on a theater lobby wall. Spotlight strength and
	// poster brightness = the median trailer views of that country's Top 10 films; the
	// billing block carries the stats. Numbers from static/data/story_countries.csv.
	const posters = [
		{ country: 'South Korea', film: 'Kill Boksoon', tmdb: 849869, local: 37, median: '2.4M', lit: false, tilt: -3 },
		{ country: 'Poland', film: 'Girls to Buy', tmdb: 881764, local: 13, median: '2.8M', lit: false, tilt: 2 },
		{ country: 'Vietnam', film: 'Hustler vs Scammer', tmdb: 1057914, local: 15, median: '3.0M', lit: false, tilt: -1.5 },
		{ country: 'India', film: 'Tu Jhoothi Main Makkaar', tmdb: 611359, local: 63, median: '16.7M', lit: true, tilt: 3 }
	];
	// Real film posters (downloaded by pipeline/fetch_posters.py). A poster whose
	// image is missing falls back to the typographic design.
	// Images render only after mount, so a missing file's error event is never lost
	// before the page hydrates.
	import { onMount } from 'svelte';
	let missing = $state({});
	let ready = $state(false);
	onMount(() => (ready = true));
</script>

<figure class="lobby">
	<div class="wall">
		<div class="molding" aria-hidden="true"></div>
		<div class="posters">
			{#each posters as p (p.country)}
				<div class="slot" class:lit={p.lit}>
					<div class="beam" aria-hidden="true"></div>
					<div class="lamp" aria-hidden="true"></div>
					<div class="frame" style="--tilt:{p.tilt}deg">
						<div class="poster" class:photo={ready && !missing[p.tmdb]}>
							{#if ready && !missing[p.tmdb]}
								<img
									src={asset(`/posters/${p.tmdb}.jpg`)}
									alt="Poster for {p.film}"
									onerror={() => (missing = { ...missing, [p.tmdb]: true })}
								/>
							{/if}
							<span class="kicker">{p.lit ? 'Loud at home' : 'Quiet at home'}</span>
							<span class="country">{p.country}</span>
							<span class="starring">starring <em>{p.film}</em></span>
							<span class="billing">
								<b>{p.local}%</b> LOCAL FILMS<br /><b>{p.median}</b> MEDIAN TRAILER VIEWS
							</span>
						</div>
					</div>
				</div>
			{/each}
		</div>
		<div class="floor" aria-hidden="true"></div>
	</div>
	<figcaption>
		Each poster is a country, starring its biggest local hit. The brighter the spotlight, the more trailer views its Top 10 films
		got (median).
	</figcaption>
</figure>

<style>
	.lobby {
		justify-self: start;
		margin: 0;
		width: 100vw;
		margin-left: calc(50% - 50vw);
	}
	.wall {
		position: relative;
		padding: 7rem 4vw 0;
		/* striped lobby wallpaper */
		background:
			repeating-linear-gradient(90deg, rgb(0 0 0 / 0.08) 0 22px, transparent 22px 44px),
			linear-gradient(180deg, #6e1424, #8f1c2f 70%, #6e1424);
		overflow: hidden;
	}
	.molding {
		position: absolute;
		left: 0;
		right: 0;
		top: 3.5rem;
		height: 10px;
		background: #e8a200;
		box-shadow: 0 4px 0 #b37b00;
	}
	.posters {
		position: relative;
		z-index: 1;
		display: grid;
		grid-template-columns: repeat(4, minmax(0, 15rem));
		justify-content: center;
		align-items: start;
		gap: 3vw;
	}
	.slot {
		position: relative;
		display: grid;
		justify-items: center;
	}
	/* a brass wall lamp above each poster, and its beam of light */
	.lamp {
		position: absolute;
		top: -4.2rem;
		width: 3.2rem;
		height: 1.1rem;
		border-radius: 0 0 2rem 2rem;
		background: #e8a200;
		box-shadow: 0 2px 0 #b37b00;
	}
	.beam {
		position: absolute;
		top: -3.2rem;
		width: 150%;
		height: 120%;
		clip-path: polygon(42% 0, 58% 0, 100% 100%, 0 100%);
		background: linear-gradient(180deg, rgb(255 246 208 / 0.25), transparent 85%);
		pointer-events: none;
	}
	.lit .beam {
		background: linear-gradient(180deg, rgb(255 246 208 / 0.95), rgb(255 210 63 / 0.25) 70%, transparent);
	}
	.frame {
		position: relative;
		width: 100%;
		padding: 10px;
		background: linear-gradient(135deg, #f5c542, #b37b00 50%, #f5c542);
		border-radius: 3px;
		transform: rotate(var(--tilt));
		box-shadow: 10px 14px 0 rgb(0 0 0 / 0.3);
	}
	.lit .frame {
		transform: rotate(var(--tilt)) scale(1.08);
		box-shadow:
			10px 14px 0 rgb(0 0 0 / 0.3),
			0 0 90px 20px rgb(255 210 63 / 0.7);
	}
	.poster {
		aspect-ratio: 2 / 3;
		display: flex;
		flex-direction: column;
		justify-content: flex-end;
		gap: 0.5rem;
		padding: 1.1rem 0.9rem;
		background: linear-gradient(180deg, #5d6f84, #2a3646);
		color: #dfe6ee;
		text-align: center;
		filter: grayscale(0.4) brightness(0.75);
		overflow: hidden;
	}
	.lit .poster {
		background: linear-gradient(180deg, #ffe27a, #ffb800);
		color: #221f1f;
		filter: none;
	}
	/* With a real poster: the image fills the frame and the country's details sit on a
	   plate underneath, so they never cover the poster's own title. */
	.poster.photo {
		aspect-ratio: auto;
		justify-content: flex-start;
		padding: 0 0 0.9rem;
		gap: 0.35rem;
		background: #14141a;
		color: #fff;
	}
	.poster.photo img {
		display: block;
		width: 100%;
		aspect-ratio: 2 / 3;
		object-fit: cover;
		margin-bottom: 0.5rem;
	}
	.poster.photo > span {
		padding: 0 0.8rem;
	}
	.lit .poster.photo {
		background: linear-gradient(180deg, #ffe27a, #ffb800);
		color: #221f1f;
	}
	.kicker {
		font-family: 'Walter Turncoat', cursive;
		font-size: 0.95rem;
		color: #a9d4ff;
	}
	.lit .kicker {
		color: #e50914;
	}
	.country {
		font-family: 'Bungee', system-ui, sans-serif;
		font-size: clamp(1.1rem, 1.9vw, 1.7rem);
		line-height: 1.05;
		overflow-wrap: anywhere;
	}
	.starring {
		font-size: 0.95rem;
	}
	.billing {
		margin-top: 0.4rem;
		padding-top: 0.5rem;
		border-top: 1px solid currentColor;
		font-size: 0.7rem;
		line-height: 1.45;
		letter-spacing: 0.05em;
	}
	.floor {
		height: 5rem;
		margin: 4rem -4vw 0;
		background:
			radial-gradient(circle at 25% 50%, rgb(255 210 63 / 0.25) 0 3px, transparent 4px) 0 0 / 28px 28px,
			#3a1018;
		border-top: 8px solid #221f1f;
	}
	figcaption {
		max-width: 60rem;
		margin: 1rem auto 0;
		padding: 0 1.5rem;
		text-align: center;
		font-size: 0.85rem;
		color: #5a524a;
	}
	@media (max-width: 52rem) {
		.posters {
			grid-template-columns: repeat(2, minmax(0, 13rem));
			row-gap: 6rem;
		}
	}
</style>
