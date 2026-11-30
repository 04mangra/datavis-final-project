import { redirect } from '@sveltejs/kit';

// The story now lives at the site root; keep old links working.
export function load() {
	redirect(308, '/');
}
