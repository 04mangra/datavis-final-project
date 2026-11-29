<script>
	// A full-width sticky graphic with text boxes that scroll up over it, one change per
	// box, styled after The Pudding's "gendered descriptions" body-parts section.
	import { onMount } from 'svelte';

	// lane: on wide screens, reserve a strip on the left for the text boxes so they never
	// cover the graphic. Without it the graphic gets the full width and boxes pass over it.
	/** @type {{ id: string, steps: string[], graphic: import('svelte').Snippet<[number]>, lane?: boolean }} */
	let { id, steps, graphic, lane = true } = $props();

	let activeStep = $state(0);

	onMount(() => {
		let scroller;
		let cancelled = false;
		import('scrollama').then(({ default: scrollama }) => {
			if (cancelled) return;
			scroller = scrollama();
			scroller
				.setup({ step: `[data-scrolly="${id}"] .story-step`, offset: 0.6 })
				.onStepEnter(({ index }) => (activeStep = index));
		});
		const onResize = () => scroller?.resize();
		window.addEventListener('resize', onResize);
		return () => {
			cancelled = true;
			window.removeEventListener('resize', onResize);
			scroller?.destroy();
		};
	});
</script>

<section class="scrolly" class:lane data-scrolly={id}>
	<div class="graphic">
		{@render graphic(activeStep)}
	</div>
	<div class="steps">
		{#each steps as html, i (i)}
			<div class="story-step" class:active={activeStep === i}>
				<!-- Step text is written in this repo, not user input. -->
				<div class="box">{@html html}</div>
			</div>
		{/each}
	</div>
</section>

<style>
	/* Break out of the page column so the graphic gets the whole screen width. */
	.scrolly {
		position: relative;
		width: 100vw;
		margin-left: calc(50% - 50vw);
	}
	.graphic {
		position: sticky;
		top: 0;
		height: 100vh;
		display: grid;
		place-items: center;
		padding: 1.5rem 2vw;
	}
	.steps {
		position: relative;
		z-index: 2;
		margin-top: -55vh;
		pointer-events: none;
	}
	.story-step {
		padding-bottom: 90vh;
	}
	.story-step:last-child {
		padding-bottom: 45vh;
	}
	.box {
		pointer-events: auto;
		max-width: 27rem;
		margin: 0 0 0 3vw;
		padding: 1.5rem;
		background: #fff;
		border-left: 3px solid #1d1a17;
		box-shadow: 6px 6px 0 rgb(29 26 23 / 0.12);
		font-size: 1.1rem;
		line-height: 1.6;
		color: #1d1a17;
	}
	.box :global(p) {
		margin: 0 0 0.8rem;
	}
	.box :global(p:last-child) {
		margin: 0;
	}
	/* Key words wear the chart's colors, so the text doubles as the legend. */
	.box :global(.chip) {
		padding: 0 0.35rem;
		border-radius: 4px;
		font-family: 'Walter Turncoat', cursive;
		white-space: nowrap;
	}
	.box :global(.chip.global) {
		background: rgb(232 162 0 / 0.28);
		color: #6b4a00;
	}
	.box :global(.chip.local) {
		background: rgb(31 111 209 / 0.2);
		color: #0f3f7a;
	}
	.box :global(.num) {
		font-weight: 800;
		font-variant-numeric: tabular-nums;
	}
	/* Wide screens: the boxes get a lane on the left so they never cover the chart. */
	@media (min-width: 70rem) {
		.lane .graphic {
			padding-left: calc(27rem + 5vw);
		}
	}
	@media (max-width: 48rem) {
		.box {
			margin: 0 auto;
			max-width: 90vw;
		}
	}
</style>
