<script>
	import { onMount } from 'svelte';
	import { asset } from '$app/paths';
	import * as d3 from 'd3';
	import Scrolly from '#lib/story/Scrolly.svelte';
	import MarqueeMap from '#lib/story/MarqueeMap.svelte';
	import Theater from '#lib/story/Theater.svelte';
	import Phone from '#lib/story/Phone.svelte';
	import Posters from '#lib/story/Posters.svelte';
	import Top10Row from '#lib/story/Top10Row.svelte';
	import Icebergs from '#lib/story/Icebergs.svelte';
	import { formatViews } from '#lib/story/colors.js';

	let countries = $state([]);
	let films = $state([]);
	let top10 = $state([]);

	// The comparison page after the map: these countries' biggest local hits, from the data.
	const COMPARE = [
		{ iso: 'IN', poster: asset('/posters/611359.jpg') },
		{ iso: 'VN', poster: asset('/posters/1057914.jpg') },
		{ iso: 'US', poster: asset('/top10/438695-poster.jpg') }
	];
	const compare = $derived(
		COMPARE.map(({ iso, poster }) => {
			const c = countries.find((d) => d.country_iso2 === iso);
			return c && { iso, poster, country: c.country_name, film: c.local_film, weeks: +c.local_weeks, views: c.local_views };
		}).filter(Boolean)
	);
	let exploreMode = $state('local');

	/**
	 * Ties the underline to scroll position: sets --p on the node from 0 (heading just
	 * entering at the bottom of the screen) to 1 (heading 40% of the way up).
	 * @param {HTMLElement} node
	 */
	function drawOnScroll(node) {
		let frame = 0;
		const update = () => {
			frame = 0;
			const top = node.getBoundingClientRect().top;
			const vh = window.innerHeight;
			const p = Math.min(1, Math.max(0, (vh * 0.95 - top) / (vh * 0.55)));
			node.style.setProperty('--p', p.toFixed(3));
		};
		const onScroll = () => {
			if (!frame) frame = requestAnimationFrame(update);
		};
		update();
		window.addEventListener('scroll', onScroll, { passive: true });
		window.addEventListener('resize', onScroll);
		return {
			destroy() {
				cancelAnimationFrame(frame);
				window.removeEventListener('scroll', onScroll);
				window.removeEventListener('resize', onScroll);
			}
		};
	}

	// The closing watchlist: one-country local hits with long Top 10 runs, one per country.
	// Weeks and views are read from story_films.csv so they always match the data.
	const WATCHLIST = [
		'Hustler vs Scammer',
		'The Diary of Paulina P.',
		'Decision to Leave',
		'Luxembourg, Luxembourg',
		'Thunder Monk',
		'Lesson in Murder'
	];
	const TICKET_PAPER = ['#ffd23f', '#ffb3c1', '#9fd3ff', '#b8e986', '#ffc58a', '#d9c2ff'];
	const watchlist = $derived(WATCHLIST.map((t) => films.find((f) => f.title === t)).filter(Boolean));

	const n = (v) => (v === '' ? null : +v);

	onMount(async () => {
		const [c, f, t] = await Promise.all([
			d3.csv(asset('/data/story_countries.csv')),
			d3.csv(asset('/data/story_films.csv')),
			d3.csv(asset('/data/top10_films.csv'))
		]);
		top10 = t.map((d) => ({
			...d,
			rank: +d.rank,
			weeks_at_1: +d.weeks_at_1,
			n_countries: +d.n_countries,
			views: n(d.most_viewed_views),
			video_id: d.most_viewed_video_id,
			// image paths in the CSV are site-root paths; prefix the base path for GitHub Pages
			poster: d.poster && asset(d.poster),
			backdrop: d.backdrop && asset(d.backdrop)
		}));
		countries = c.map((d) => ({
			...d,
			col: +d.col,
			row: +d.row,
			top_views: n(d.top_views),
			local_views: n(d.local_views),
			top_is_local: d.top_is_local === 'true'
		}));
		films = f.map((d) => ({
			...d,
			n_countries: +d.n_countries,
			weeks: +d.weeks,
			views: n(d.views),
			is_local: d.is_local === 'true'
		}));
	});


	// Chart 1 steps: one change per box.
	const mapSteps = [
		`<p>Netflix publishes a weekly Top 10 for <span class="num">93</span> countries, and we collected every list from 2023. Each shaded country shows its <strong>top film of the year</strong>, the one that ranked highest over the whole year.</p>
		 <p>Notice how often the same film comes up: <strong>the darker a country, the more countries share its top film</strong>. Hover over a country to see which film it is.</p>`,
		`<p>Look closer at the three biggest patches. <em>Paw Patrol: The Movie</em>, <em>F9: The Fast Saga</em> and <em>Dr. Seuss' The Grinch</em> were all made in the same country: <strong>the United States</strong>.</p>
		 <p>Between them, they're the top film in <span class="num">42</span> of the <span class="num">93</span> countries, and their trailers are huge: <span class="num">28.9M</span>, <span class="num">55.9M</span> and <span class="num">52.4M</span> views on YouTube.</p>`,
		`<p>Now look at the films each country made for itself. <span class="num">59</span> of the <span class="num">93</span> countries had a local film in their Top 10, and each one here shows its <strong>biggest local hit</strong>.</p>
		 <p><strong>The darker the red, the more weeks that film spent in its country's Top 10.</strong> <span class="num">18</span> of them stayed for 7 weeks or more. Hover over a country to see its film.</p>`,
		`<p>Three local hits, three very different trailers.</p>`
	];

	// Chart 2 steps.
	const theaterSteps = [
		`<p>Three films could be a coincidence. So here is <strong>every film</strong> that made a Netflix Top 10 in 2023: <span class="num">2,676</span> seats, one per film.</p>
		 <p>Front rows: a hit in just one country. Back rows: a hit in 31 or more. <strong>The darker the seat, the more YouTube views its trailer has.</strong> An empty seat means no trailer at all.</p>`,
		`<p>The front rows are the biggest group: <span class="num">1,119</span> films were a Top 10 hit in only one country.</p>
		 <p>Their trailers have a median of <span class="num">0.9M</span> views, and <span class="num">36%</span> have no trailer at all.</p>`,
		`<p>Move back and the empty seats thin out: <span class="num">36%</span> of the front rows have no trailer, then <span class="num">29%</span>, <span class="num">24%</span>, <span class="num">19%</span>, and just <span class="num">10%</span> at the back.</p>`,
		`<p>Buzz climbs with reach. Films that charted in <span class="num">11–30</span> countries have a median of <span class="num">4.7M</span> trailer views, about <span class="num">5×</span> the front rows.</p>
		 <p>At the very back (<span class="num">31+</span> countries) it levels off at <span class="num">3.6M</span>.</p>`
	];
</script>

<svelte:head>
	<title>Popular, but Not Viral · Movie Vis</title>
	<meta name="description" content="The Netflix hits your feed never showed you." />
	<link rel="preconnect" href="https://fonts.googleapis.com" />
	<link rel="preconnect" href="https://fonts.gstatic.com" crossorigin="anonymous" />
	<link
		href="https://fonts.googleapis.com/css2?family=Bebas+Neue&family=Bungee&family=Walter+Turncoat&family=Source+Serif+4:ital,opsz,wght@0,8..60,400;0,8..60,700;1,8..60,400&display=swap"
		rel="stylesheet"
	/>
</svelte:head>

<div class="story">
<!-- Step 1: Exposition. -->
<header class="hero">
	<p class="eyebrow">Netflix Top 10 · 93 countries · 2023</p>
	<h1>Popular, but Not Viral</h1>
	<p class="dek">The Netflix hits your feed never showed you</p>
	<div class="hero-text">
		<p>
			You cozy up by the TV, ready to spend your night off immersed in an exciting new movie. But when
			you open up Netflix, there's a never-ending wall of movie posters fighting for your attention.
		</p>
		<p>
			If you're anything like me, your next pick is probably the one with the most buzz. You scroll through social media, 
			check out critics' recommendations, and watch trending trailers. 
			The film that everyone is talking about is usually the one you end up watching.
			
			In places like the USA, the most popular films are often global blockbusters, with trailers that have millions of views.
			
		</p>
		<p>
			But what about the rest of the world? Does the social media buzz reflect what people are actually watching in other countries? Or are there hidden gems that never make it to your feed?
		</p>
	</div>
</header>

<!-- Step 1b: The 2023 US Top 10, Netflix style. -->
<section class="top10" aria-labelledby="top10-title">
	<div class="top10-head">
		<h2 id="top10-title">Top 10 Movies in the US on Netflix in 2023</h2>
	</div>
	{#if top10.length}
		<Top10Row films={top10} />
	{/if}
	<div class="hero-text top10-after">
		<p class="feed-question">How many of these did your social media feed ever show you?</p>
	</div>
</section>

<main>

	<!-- Step 2: Exposition -> Rising action. Chart 1. -->
	<!-- Red carpet: velvet background behind the map heading and the marquee map. -->
	<div class="carpet">
		<h2 class="section-title gold" id="map">
			So what are people around the world
			<span class="scribble" use:drawOnScroll
				>actually<svg viewBox="0 0 200 12" preserveAspectRatio="none" aria-hidden="true"
					><defs
						><linearGradient id="scribble-gold" x1="0" x2="1" y1="0" y2="0"
							><stop offset="0" stop-color="#f6d77a" /><stop offset="0.4" stop-color="#fffbe8" /><stop
								offset="0.7"
								stop-color="#fff3c4"
							/><stop offset="1" stop-color="#f6d77a" /></linearGradient
						></defs
					><path pathLength="1" d="M3 7 C 30 3, 56 10, 84 6 S 134 2, 160 6 S 188 10, 197 3" /></svg
				></span
			>
			watching?
		</h2>
		{#if countries.length}
			<Scrolly id="map" steps={mapSteps}>
				{#snippet graphic(step)}
					<MarqueeMap
							{countries}
							{films}
							mode={['intro', 'origin', 'local', 'local'][step]}
							highlight={step === 3 ? ['IN', 'VN', 'US'] : []}
						/>
				{/snippet}
			</Scrolly>
		{/if}

	</div>

	<!-- After the map: the three local hits as icebergs (views above water, weeks below). -->
	<section class="scene" id="icebergs">
		<Icebergs />
		<div class="scene-box">
			<h2>Popular, but invisible online</h2>
			<p>
				Each of these films was its country's biggest local hit. Above the water: how many people watched its trailer. Below:
				how many weeks it stayed in the Top 10.
			</p>
			<p class="pull"><em>Hustler vs Scammer</em> went the deepest, but its tip barely breaks the surface.</p>
		</div>
	</section>

	<!-- Between the map and the theater: three local hits side by side, Netflix style. -->
	{#if compare.length === 3}
		<section class="compare" aria-label="Three local hits compared">
			<div class="compare-card">
				<p>
					No local hit lasted longer than <em>Hustler vs Scammer</em>. It spent <strong>25 weeks</strong> in Vietnam's Top 10,
					nearly twice as long as <em>Sing 2</em> in the US and almost three times as long as <em>Tu Jhoothi Main Makkaar</em> in
					India.
				</p>
				<p>
					But online, it barely exists: its trailer has <strong>16K</strong> views. <em>Sing 2</em>'s has <strong>49.7M</strong>,
					and <em>Tu Jhoothi Main Makkaar</em>'s has <strong>78.2M</strong>, thousands of times more.
				</p>
				<div class="compare-posters">
					{#each compare as f (f.iso)}
						<figure class="compare-film" class:feature={f.iso === 'VN'}>
							<img src={f.poster} alt="Poster for {f.film}" loading="lazy" />
							<figcaption>
								<span class="cf-country">{f.country}</span>
								<span class="cf-title">{f.film}</span>
								<span class="cf-stat"><b>{f.weeks}</b> weeks in the Top 10</span>
								<span class="cf-stat"><b>{formatViews(f.views).replace(' views', '')}</b> trailer views</span>
							</figcaption>
						</figure>
					{/each}
				</div>
				<p class="compare-punch">Popular, but not viral.</p>
			</div>
		</section>
	{/if}

	<!-- Step 4: Climax (evidence). Chart 2, on the same red carpet as the map. -->
	<div class="carpet">
		<h2 class="section-title gold" id="theater">It's not just a few films</h2>
		{#if films.length}
			<Scrolly id="theater" steps={theaterSteps} lane={false}>
				{#snippet graphic(step)}
					<Theater {films} focus={['none', 'front', 'empty', 'back'][step]} />
				{/snippet}
			</Scrolly>
		{/if}
	</div>

	<!-- Step 5a: Falling action. Where does this happen? -->
	<section class="panel wide" id="posters">
		<div class="panel-text">
			<h2>Who watches quietly?</h2>
			<p>
				In some countries, the films people love most barely register online. South Korea, Poland and Vietnam fill their Top
				10s with films whose trailers get a fraction of the views.
			</p>
			<p>
				But local doesn't always mean invisible. <strong>63%</strong> of India's Top 10 films were Indian, and their trailers are
				huge: a median of <strong>16.7M</strong> views, because Bollywood is big on YouTube.
			</p>
		</div>
		<Posters />
	</section>

	<!-- Step 5b: Falling action. What's hidden from you? -->
	<section class="panel" id="hidden">
		<Phone variant="hidden" />
		<div class="panel-text">
			<h2>What the algorithm didn't show you</h2>
			<p>
				Feeds and trending pages tend to show you what's already big: a trailer with millions of views gets shown to millions
				more. A local hit with a few thousand views never gets that first push.
			</p>
			<p>
				So the foreign films that do reach the US are the ones that already went global. Americans watched <em>Nowhere</em>
				from Spain, <em>AKA</em> from France and <em>JUNG_E</em> from Korea, but all 20 non-English films in the US Top 10 were
				already hits in 30 to 93 countries. The hits that stayed home never trended, so they never reached you.
			</p>
		</div>
	</section>

	<!-- Step 6: Conclusion. Chart 1 again, free to explore. -->
	<section class="conclusion" id="explore">
		<h2>If you judged what the world watches by what's popular online, you'd miss a large share of it.</h2>
		<p>The next <em>Parasite</em> might already be #1 somewhere. It just doesn't have the trailer views yet. Pick a country and find it.</p>
		{#if countries.length}
			<MarqueeMap {countries} bind:mode={exploreMode} explore />
		{/if}
		<ol class="takeaways">
			<li>Every country has its own hits that never travel.</li>
			<li>Online buzz mostly goes to the global blockbusters.</li>
			<li>If you only watch what's trending, you're missing what millions of people love.</li>
		</ol>

		<section class="watchlist" aria-labelledby="watchlist-title">
			<p class="wl-kicker">Your next movie night</p>
			<h3 id="watchlist-title"><span>Six hidden hits to look up</span></h3>
			<p class="wl-dek">Each was a Top 10 hit in just one country, where people kept watching it for weeks.</p>
			<ul>
				{#each watchlist as f, i (f.title)}
					<li class="ticket" style="--paper:{TICKET_PAPER[i % TICKET_PAPER.length]}; --tilt:{[-2, 1.5, -1, 2, -1.5, 1][i % 6]}deg">
						<div class="t-main">
							<span class="t-admit">Admit one · {f.home}</span>
							<span class="t-title">{f.title}</span>
							<span class="t-views">{f.views ? `Trailer: ${formatViews(f.views)}` : 'No trailer online'}</span>
						</div>
						<div class="t-stub" aria-label="{f.weeks} weeks in the Top 10">
							<span class="t-num">{f.weeks}</span>
							<span class="t-unit">weeks in<br />the Top 10</span>
						</div>
					</li>
				{/each}
			</ul>
		</section>
	</section>

	<!-- Step 7: Data sources and authors. -->
	<footer class="credits" id="sources">
		<h2>Data sources &amp; authors</h2>

		<div class="credit-grid">
			<section>
				<h3>Authors</h3>
				<p class="authors">Julia Zaki &amp; Pooja Mangra</p>
				<p class="small">Data visualization final project, 2026</p>
			</section>

			<section>
				<h3>Data sources</h3>
				<ul>
					<li>
						<strong>Netflix Top 10</strong>: weekly Top 10 films for 93 countries, 2023 (49,290 country-weeks).
						<a href="https://top10.netflix.com/" rel="noreferrer">top10.netflix.com</a>
					</li>
					<li>
						<strong>TMDB</strong> (The Movie Database): genres, language, country of origin and film posters.
						<a href="https://www.themoviedb.org/" rel="noreferrer">themoviedb.org</a>
					</li>
					<li>
						<strong>YouTube Data API</strong>: view counts and thumbnails of each film's most-viewed trailer, pulled November
						2026. <a href="https://developers.google.com/youtube/v3" rel="noreferrer">developers.google.com/youtube</a>
					</li>
				</ul>
			</section>

			<section>
				<h3>Notes on the data</h3>
				<ul>
					<li>A film is <em>local</em> when its country of origin is the country whose Top 10 it is in.</li>
					<li>Trailer views measure YouTube only, not all of social media.</li>
					<li>Some films had no trailer we could match (dashed outlines); some of those are matching misses.</li>
					<li>A few "local" flags depend on TMDB's origin data and may be wrong.</li>
					<li><em>Parasite</em> and <em>Squid Game</em> are background context, not part of the dataset.</li>
				</ul>
			</section>
		</div>
		<p class="small">This product uses the TMDB API but is not endorsed or certified by TMDB.</p>
	</footer>
</main>
</div>

<style>
	/* The story page has its own light, loud look (cream page, marquee type),
	   independent of the dark theme used by the other pages. */
	.story {
		min-height: 100vh;
		background: #fbf3e4;
		color: #221f1f;
		font-family: 'Source Serif 4', Georgia, serif;
		font-size: 1.1rem;
		overflow-x: clip;
	}
	/* Palette gold with near-black text, so selections read on black, red and cream. */
	.story :global(::selection) {
		background: #f6d77a;
		color: #221f1f;
	}
	main {
		max-width: 80rem;
		margin: 0 auto;
		padding: 0 1.5rem 6rem;
	}
	h1,
	h2 {
		font-family: 'Bungee', system-ui, sans-serif;
		font-weight: 400;
		line-height: 1.05;
	}
	/* Opening section: Netflix palette on black. The rest of the page is still cream. */
	.hero {
		background: #000;
		color: #f5f5f1;
		display: flex;
		flex-direction: column;
		align-items: center;
		justify-content: center;
		/* Same space above the eyebrow and below the intro. */
		padding: 9rem 1.5rem;
		text-align: center;
	}
	.hero-text {
		max-width: 38rem;
		text-align: justify;
		font-family: 'Helvetica Neue', Helvetica, Arial, sans-serif;
	}
	.hero .hero-text p:last-child {
		margin-bottom: 0;
	}
	.eyebrow {
		display: inline-block;
		margin: 0 0 1rem;
		color: #f5f5f1;
		font-family: 'Helvetica Neue', Helvetica, Arial, sans-serif;
		font-weight: 700;
		font-size: 0.8rem;
		letter-spacing: 0.1em;
		text-transform: uppercase;
	}
	h1 {
		margin: 0;
		font-family: 'Bebas Neue', 'Helvetica Neue', Helvetica, Arial, sans-serif;
		font-size: clamp(3.2rem, 8vw, 6.5rem);
		color: #e50914;
	}
	.dek {
		margin: 0.75rem 0 2rem;
		font-family: 'Helvetica Neue', Helvetica, Arial, sans-serif;
		font-size: clamp(1.3rem, 2.4vw, 1.8rem);
		color: #e50914;
	}
	/* The Top 10 row continues the black opening section. */
	.top10 {
		background: #000;
		color: #f5f5f1;
		/* Ends below the question by the same gap as subtitle to intro: 2rem + one 1.1rem paragraph margin. */
		padding: 0 0 3.1rem;
		font-family: 'Helvetica Neue', Helvetica, Arial, sans-serif;
	}
	/* The closing question sits under the row, in the same column as the opening text. */
	.top10-after {
		margin: 5rem auto 0;
		padding: 0 1.5rem;
		box-sizing: content-box;
	}
	.top10-head {
		padding: 0 3.5rem 1.5rem;
	}
	.top10-head h2 {
		margin: 0 0 0.4rem;
		font-family: 'Helvetica Neue', Helvetica, Arial, sans-serif;
		font-size: clamp(1.6rem, 3vw, 2.4rem);
		font-weight: 700;
		line-height: 1.1;
	}
	.feed-question {
		font-size: 1.35rem;
		font-weight: 700;
		text-align: center;
		margin-bottom: 0;
	}
	/* Red carpet: velvet in title red #e50914, shaded toward Netflix dark red #b81d24.
	   Layers: soft sheen, fine pile lines, grain, and dark-red folds at the edges. */
	.carpet {
		margin-inline: calc(50% - 50vw);
		padding: 9rem calc(50vw - 50%) 8rem;
		background-color: #e50914;
		background-image:
			radial-gradient(ellipse 60% 45% at 50% 0%, rgb(255 255 255 / 0.12), transparent 70%),
			radial-gradient(ellipse 120% 85% at 50% 45%, transparent 45%, rgb(184 29 36 / 0.85)),
			repeating-linear-gradient(90deg, rgb(255 255 255 / 0.03) 0 1px, transparent 1px 3px),
			repeating-linear-gradient(0deg, rgb(120 0 10 / 0.08) 0 1px, transparent 1px 4px),
			url("data:image/svg+xml,%3Csvg xmlns='http://www.w3.org/2000/svg' width='160' height='160'%3E%3Cfilter id='n'%3E%3CfeTurbulence type='fractalNoise' baseFrequency='0.9' numOctaves='2' stitchTiles='stitch'/%3E%3CfeColorMatrix values='0 0 0 0 0 0 0 0 0 0 0 0 0 0 0 0 0 0 0.3 0'/%3E%3C/filter%3E%3Crect width='100%25' height='100%25' filter='url(%23n)'/%3E%3C/svg%3E");
	}
	.carpet > .section-title {
		margin-top: 0;
	}
	/* A narrower text lane on the map scrolly, so the map itself can be bigger. */
	.carpet :global(.box) {
		max-width: 20rem;
		background: #fbf3e4;
	}
	@media (min-width: 70rem) {
		.carpet :global(.lane .graphic) {
			padding-left: calc(20rem + 4vw);
			padding-right: 1.5vw;
		}
	}
	/* The iceberg scene: full screen, blue sea and sky. */
	.scene {
		position: relative;
		width: 100vw;
		height: 100vh;
		min-height: 40rem;
		margin-inline: calc(50% - 50vw);
		/* One unit of the 1440x900 iceberg drawing, which scales to fit the scene
		   (preserveAspectRatio meet), so the box can follow the drawing. */
		container-type: size;
		--u: min(100cqw / 1440, 100cqh / 900);
	}
	.scene-box {
		position: absolute;
		/* waterline is 50 units above centre; start 40 units below it, under its labels */
		top: calc(50% - 10 * var(--u));
		left: calc(50% - 696 * var(--u)); /* lines up with the waterline labels */
		max-width: 22rem;
		padding: 1.25rem 1.5rem;
		background: #fff;
		border-left: 4px solid #1f6fd1;
		box-shadow: 6px 6px 0 rgb(11 42 85 / 0.15);
		color: #221f1f;
		line-height: 1.5;
	}
	.scene-box h2 {
		margin: 0 0 0.75rem;
		font-size: clamp(1.4rem, 2.4vw, 2rem);
		color: #0b2a55;
	}
	.scene-box p {
		margin: 0 0 0.75rem;
	}
	.scene-box p:last-child {
		margin-bottom: 0;
	}
	.scene-box .pull {
		font-weight: 700;
		color: #1f6fd1;
	}
	/* The comparison page: the intro's Netflix look (black, Helvetica, Netflix red). */
	.compare {
		display: grid;
		place-items: center;
		min-height: 100vh;
		margin-inline: calc(50% - 50vw);
		padding: 5rem calc(50vw - 50% + 1.5rem);
		background: #000;
		color: #f5f5f1;
		font-family: 'Helvetica Neue', Helvetica, Arial, sans-serif;
	}
	.compare-card {
		max-width: 58rem;
		text-align: center;
	}
	.compare-card > p {
		max-width: 38rem;
		margin: 0 auto 1rem;
		line-height: 1.6;
		text-align: justify;
	}
	.compare-card strong {
		color: #fff;
	}
	.compare-posters {
		display: grid;
		grid-template-columns: 1fr 1.25fr 1fr;
		align-items: end;
		gap: 1.75rem;
		max-width: 42rem; /* keeps the whole page on one screen at 1440x900 */
		margin: 2.25rem auto 1.5rem;
	}
	.compare-film {
		margin: 0;
	}
	.compare-film img {
		display: block;
		width: 100%;
		aspect-ratio: 2 / 3;
		object-fit: cover;
		border-radius: 4px;
		background: #221f1f;
		box-shadow: 0 14px 30px rgb(0 0 0 / 0.6);
	}
	.compare-film.feature img {
		outline: 3px solid #e50914;
		outline-offset: 4px;
	}
	.compare-film figcaption {
		display: grid;
		align-content: start;
		gap: 0.15rem;
		min-height: 7.2rem; /* same height for every caption, so the poster bottoms line up */
		margin-top: 0.9rem;
		font-size: 0.9rem;
		color: #b3b3ae;
	}
	.cf-country {
		font-size: 0.75rem;
		font-weight: 700;
		letter-spacing: 0.12em;
		text-transform: uppercase;
		color: #e50914;
	}
	.cf-title {
		font-weight: 700;
		font-size: 1.05rem;
		color: #f5f5f1;
	}
	.cf-stat b {
		color: #f5f5f1;
		font-variant-numeric: tabular-nums;
	}
	.compare-punch {
		margin: 0.5rem auto 0 !important;
		font-family: 'Bebas Neue', 'Helvetica Neue', Helvetica, Arial, sans-serif;
		font-size: clamp(2.6rem, 6vw, 4.5rem);
		line-height: 1;
		text-align: center !important;
		color: #e50914;
	}
	/* Metallic gold lettering: a banded gold gradient clipped to the text. The gradient is
	   one line tall (matches the heading's 1.25 line-height) and repeats, so every line,
	   including the inline-block "actually", gets its own highlight.
	   .section-title.gold outranks .section-title's red. */
	.section-title.gold,
	.section-title.gold .scribble {
		background-image: linear-gradient(
			180deg,
			#fffbe8 6%,
			#fff3c4 30%,
			#f6d77a 52%,
			#fff3c4 64%,
			#f6d77a 92%
		);
		background-size: 100% 1.25em;
		background-repeat: repeat-y;
		-webkit-background-clip: text;
		background-clip: text;
		color: transparent;
	}
	.section-title.gold {
		/* dark-red edge keeps the pale gold readable on the bright red */
		filter: drop-shadow(0 2px 0 #7a0a10) drop-shadow(0 0 10px rgb(80 0 0 / 0.45));
	}
	/* "actually": a hand-drawn gold underline that draws in as you scroll (--p, 0 to 1). */
	.scribble {
		position: relative;
		display: inline-block;
		white-space: nowrap;
	}
	.scribble svg {
		position: absolute;
		left: -3%;
		bottom: -0.24em;
		width: 106%;
		height: 0.3em; /* keeps the 200x12 drawing roughly in proportion at this width */
		overflow: visible;
	}
	.scribble path {
		fill: none;
		stroke: url(#scribble-gold);
		stroke-width: 3.2;
		stroke-linecap: round;
		stroke-linejoin: round;
		stroke-dasharray: 1;
		stroke-dashoffset: calc(1 - var(--p, 0));
	}
	@media (prefers-reduced-motion: reduce) {
		.scribble path {
			stroke-dashoffset: 0;
		}
	}
	/* A little more line spacing so the underline has room under its line. */
	.section-title.gold {
		line-height: 1.25;
	}
	.section-title {
		max-width: 56rem;
		margin: 10rem auto 0;
		font-size: clamp(2.2rem, 5vw, 4rem);
		color: #e50914;
		text-align: center;
	}
	.panel {
		display: grid;
		grid-template-columns: minmax(0, 1fr) minmax(0, 1.5fr);
		align-items: center;
		gap: 4rem;
		margin: 12rem 0;
	}
	.panel.wide {
		grid-template-columns: 1fr;
		justify-items: center;
	}
	.panel.wide .panel-text {
		max-width: 44rem;
		text-align: center;
	}
	.panel-text h2 {
		margin: 0 0 1.25rem;
		font-size: clamp(2rem, 4.5vw, 3.4rem);
		color: #e50914;
	}
	.panel-text p {
		max-width: 36rem;
	}
	.panel.wide .panel-text p {
		margin-inline: auto;
	}
	/* "Who watches quietly?": the text gets one full screen of cream, centred both ways,
	   with the poster wall directly below. */
	#posters {
		margin-top: 0;
		gap: 0;
	}
	#posters .panel-text {
		min-height: 100vh;
		display: grid;
		place-content: center;
	}
	.conclusion {
		margin: 12rem 0 6rem;
		display: grid;
		justify-items: center;
		text-align: center;
		gap: 1rem;
	}
	.conclusion h2 {
		max-width: 60rem;
		margin: 0;
		font-size: clamp(2rem, 4.5vw, 3.6rem);
		color: #e50914;
	}
	.conclusion > p {
		max-width: 40rem;
		margin: 0 0 2rem;
		font-size: 1.25rem;
	}
	.takeaways {
		max-width: 40rem;
		margin: 3rem 0 0;
		padding: 1.5rem 1.5rem 1.5rem 3rem;
		text-align: left;
		display: grid;
		gap: 0.75rem;
		font-size: 1.2rem;
		background: #fff;
		border-left: 4px solid #221f1f;
		box-shadow: 6px 6px 0 rgb(34 31 31 / 0.12);
	}
	/* Closing watchlist: a fan of real cinema tickets, each with a tear-off stub. */
	.watchlist {
		width: min(68rem, 100%);
		margin: 6rem 0 3rem;
	}
	.wl-kicker {
		margin: 0 0 0.6rem;
		font-family: 'Walter Turncoat', cursive;
		font-size: 1.2rem;
		color: #1f6fd1;
	}
	.watchlist h3 {
		margin: 0;
	}
	.watchlist h3 span {
		display: inline-block;
		padding: 0.55rem 1.6rem 0.45rem;
		background: #221f1f;
		border: 4px solid #e50914;
		border-radius: 8px;
		box-shadow: 0 0 0 4px #221f1f;
		font-family: 'Bungee', system-ui, sans-serif;
		font-weight: 400;
		font-size: clamp(1.3rem, 2.8vw, 2rem);
		color: #f6d77a;
		letter-spacing: 0.03em;
	}
	.wl-dek {
		margin: 1.2rem auto 2.75rem;
		max-width: 36rem;
		font-size: 1.1rem;
	}
	.watchlist ul {
		list-style: none;
		margin: 0;
		padding: 0;
		display: grid;
		grid-template-columns: repeat(auto-fit, minmax(19rem, 1fr));
		gap: 2rem 1.75rem;
		text-align: left;
	}
	.ticket {
		--notch: 0.75rem;
		display: grid;
		grid-template-columns: 1fr 5.5rem;
		min-height: 8.5rem;
		background: var(--paper);
		color: #221f1f;
		transform: rotate(var(--tilt));
		filter: drop-shadow(5px 6px 0 rgb(34 31 31 / 0.2));
		transition: transform 0.2s;
		/* half-circle notches where the stub tears off */
		-webkit-mask: radial-gradient(circle var(--notch) at calc(100% - 5.5rem) 0, #0000 98%, #000) top / 100% 51% no-repeat,
			radial-gradient(circle var(--notch) at calc(100% - 5.5rem) 100%, #0000 98%, #000) bottom / 100% 51% no-repeat;
		mask: radial-gradient(circle var(--notch) at calc(100% - 5.5rem) 0, #0000 98%, #000) top / 100% 51% no-repeat,
			radial-gradient(circle var(--notch) at calc(100% - 5.5rem) 100%, #0000 98%, #000) bottom / 100% 51% no-repeat;
	}
	.ticket:hover {
		transform: rotate(0deg) scale(1.03);
	}
	.t-main {
		display: flex;
		flex-direction: column;
		gap: 0.35rem;
		padding: 0.95rem 1rem 0.9rem 1.15rem;
		/* a printed inner border, like a real ticket */
		background:
			linear-gradient(#221f1f, #221f1f) 0.5rem 0.5rem / calc(100% - 1rem) 1.5px no-repeat,
			linear-gradient(#221f1f, #221f1f) 0.5rem calc(100% - 0.5rem) / calc(100% - 1rem) 1.5px no-repeat;
	}
	.t-admit {
		font-family: 'Bungee', system-ui, sans-serif;
		font-size: 0.7rem;
		letter-spacing: 0.12em;
		text-transform: uppercase;
		opacity: 0.75;
	}
	.t-title {
		flex: 1;
		font-family: 'Bungee', system-ui, sans-serif;
		font-size: 1.2rem;
		line-height: 1.1;
	}
	.t-views {
		font-size: 0.85rem;
		font-weight: 700;
	}
	.t-stub {
		display: grid;
		place-content: center;
		justify-items: center;
		gap: 0.2rem;
		border-left: 3px dashed rgb(34 31 31 / 0.55);
		background: rgb(255 255 255 / 0.35);
		text-align: center;
	}
	.t-num {
		font-family: 'Bungee', system-ui, sans-serif;
		font-size: 2.4rem;
		line-height: 1;
	}
	.t-unit {
		font-size: 0.68rem;
		font-weight: 700;
		line-height: 1.2;
		text-transform: uppercase;
		letter-spacing: 0.04em;
	}
	@media (prefers-reduced-motion: reduce) {
		.ticket {
			transition: none;
		}
	}
	/* Quiet on purpose: the credits are reference, not part of the show. */
	.credits {
		max-width: 64rem;
		margin: 0 auto;
		padding: 2.5rem 0 0;
		border-top: 1px solid #d6ccbc;
		font-size: 0.9rem;
		color: #4a433c;
	}
	.credits h2 {
		margin: 0 0 1.25rem;
		font-family: 'Source Serif 4', Georgia, serif;
		font-weight: 700;
		font-size: 1.3rem;
		color: #221f1f;
	}
	.credit-grid {
		display: grid;
		grid-template-columns: minmax(0, 0.7fr) minmax(0, 1.3fr) minmax(0, 1.3fr);
		gap: 2rem;
	}
	.credits h3 {
		margin: 0 0 0.5rem;
		font-size: 0.75rem;
		font-weight: 700;
		letter-spacing: 0.08em;
		text-transform: uppercase;
		color: #5a524a;
	}
	.credits ul {
		margin: 0;
		padding-left: 1.1rem;
		display: grid;
		gap: 0.5rem;
	}
	.credits a {
		text-decoration: underline;
		overflow-wrap: anywhere;
	}
	.authors {
		margin: 0;
		font-size: 1rem;
		font-weight: 700;
		color: #221f1f;
	}
	.small {
		margin: 1.5rem 0 0;
		font-size: 0.8rem;
		color: #5a524a;
	}
	.credit-grid .small {
		margin-top: 0.25rem;
	}
	@media (max-width: 52rem) {
		.credit-grid {
			grid-template-columns: 1fr;
		}
	}
	@media (max-width: 52rem) {
		.panel {
			grid-template-columns: 1fr;
		}
	}
</style>
