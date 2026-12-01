import { redirect } from '@sveltejs/kit';
import { resolve } from '$app/paths';

// The story now lives at the site root; keep old links working.
export function load() {
	redirect(308, resolve('/'));
}
