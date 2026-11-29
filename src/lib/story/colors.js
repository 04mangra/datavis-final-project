// Shared color rules for the "Popular, but Not Viral" story.
// Gold = global film, blue = local film. How lit a mark is = YouTube trailer views.
// Both base hues pass the dataviz palette validator on the cream page (gold sits under
// 3:1 contrast, so every gold mark also carries a label, tooltip or outline).
import * as d3 from 'd3';

export const PAGE_BG = '#fbf3e4'; // cream, like a Pudding page
export const INK = '#1d1a17';
export const RED = '#d7263d'; // marquee frames and the curtain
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

export function formatViews(views) {
	if (views == null || !(views > 0)) return 'no trailer found';
	if (views >= 1e6) return `${d3.format('.1f')(views / 1e6)}M views`;
	if (views >= 1e3) return `${Math.round(views / 1e3)}K views`;
	return `${views} views`;
}
