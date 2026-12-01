// Shared color rules for the "Popular, but Not Viral" story.
// Gold = global film, blue = local film. How lit a mark is = YouTube trailer views.
// Both base hues pass the dataviz palette validator on the cream page (gold sits under
// 3:1 contrast, so every gold mark also carries a label, tooltip or outline).
import * as d3 from 'd3';

export const PAGE_BG = '#fbf3e4'; // cream, like a Pudding page
export const INK = '#221f1f'; // Netflix palette near-black
export const RED = '#e50914'; // Netflix red: accents and the curtain
export const RED_DARK = '#b81d24'; // Netflix dark red: the marquee frame, so it stands out on the red carpet
export const GOLD = '#e8a200';
export const BLUE = '#1f6fd1';
// Fully lit ends of each ramp: the most trailer views.
export const GOLD_LIT = '#ffd23f';
export const BLUE_LIT = '#4ba3ff';
// An unlit mark: almost no trailer views.
export const DIM = '#d9d0c2';
export const NONE = '#9a9083'; // dashed outline for "no trailer found"

// Trailer views on a log scale: 200K views or fewer is unlit, 60M or more is fully lit.
// The range is set so a typical local hit (~0.8M) reads dim and a typical #1 film
// (~29M) reads lit.
export const GLOW_MIN = 2e5;
export const GLOW_MAX = 6e7;
const glowScale = d3.scaleLog([GLOW_MIN, GLOW_MAX], [0, 1]).clamp(true);

export function glowAmount(views) {
	return views == null || !(views > 0) ? null : glowScale(views);
}

// Fill for a mark: unlit gray at few views, the base hue in the middle, lit at the top.
export function glowColor(views, local) {
	const t = glowAmount(views);
	if (t == null) return 'none';
	const base = local ? BLUE : GOLD;
	const lit = local ? BLUE_LIT : GOLD_LIT;
	return t < 0.6 ? d3.interpolateLab(DIM, base)(t / 0.6) : d3.interpolateLab(base, lit)((t - 0.6) / 0.4);
}

// The map's opening step: how many countries share a country's top film, in six classes.
// One hue (Netflix red's own OKLCH hue, 28°), lightness falling in equal steps
// (L 0.87 -> 0.37); chroma held at 0.16 except where light reds can't reach it in sRGB.
export const SEQ_REDS = ['#fec4bc', '#fe9184', '#e7685b', '#c4483e', '#a12721', '#7c0206'];
export const SHARE_BREAKS = [2, 4, 7, 11, 16];
export const SHARE_LABELS = ['1', '2–3', '4–6', '7–10', '11–15', '16+'];

// Local-hit steps: weeks the local hit spent in its country's Top 10. More weeks = darker.
export const WEEK_BREAKS = [2, 3, 5, 7, 11];
export const WEEK_LABELS = ['1', '2', '3–4', '5–6', '7–10', '11+'];

export function weeksRed(weeks) {
	return weeks > 0 ? SEQ_REDS[d3.bisectRight(WEEK_BREAKS, weeks)] : null;
}

// The theater: trailer views in six classes, evenly spaced on a log scale. More views = darker.
export const VIEW_BREAKS = [6e5, 2e6, 6e6, 2e7, 6e7];
export const VIEW_LABELS = ['under 0.6M', '0.6–2M', '2–6M', '6–20M', '20–60M', '60M+'];

export function viewsRed(views) {
	return views > 0 ? SEQ_REDS[d3.bisectRight(VIEW_BREAKS, views)] : null;
}

export function shareRed(n) {
	return n > 0 ? SEQ_REDS[d3.bisectRight(SHARE_BREAKS, n)] : null;
}

export function formatViews(views) {
	if (views == null || !(views > 0)) return 'no trailer found';
	if (views >= 1e6) return `${d3.format('.1f')(views / 1e6)}M views`;
	if (views >= 1e3) return `${Math.round(views / 1e3)}K views`;
	return `${views} views`;
}
