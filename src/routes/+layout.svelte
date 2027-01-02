<script>
	import '@mvarble/mesearch-ui/fonts';
	import 'katex/dist/katex.min.css';
	import '@mvarble/mesearch-markdown/styles/katex.css';
	import '@mvarble/mesearch-ui/styles/index.css';
	import '$lib/book.css';

	import { goto, invalidateAll } from '$app/navigation';
	import { Shell, configure } from '@mvarble/mesearch-ui';
	import site from '$site';
	import { href } from '$lib/format';
	import { base } from '$app/paths';

	let { children } = $props();

	configure({ lang: site.lang, kinds: { chapter: 'Chapter', appendix: 'Appendix', book: 'Book' } });

	if (import.meta.hot) {
		import.meta.hot.on('mesearch-cms:update', () => void invalidateAll());
	}
</script>

<!--
	The book's mark: two wide Gaussians, the beliefs of two sensors, and the
	narrow one their fusion gives. It is also static/favicon.svg.
-->
{#snippet logo()}
	<svg class="logo" viewBox="0 0 32 32" width="30" height="30" aria-hidden="true"><g fill="none" stroke="currentColor" stroke-linecap="round" stroke-linejoin="round"><path d="M4.00,23.90 L4.62,23.51 L5.23,23.03 L5.85,22.45 L6.46,21.78 L7.08,21.04 L7.69,20.23 L8.31,19.39 L8.92,18.57 L9.54,17.79 L10.15,17.10 L10.77,16.56 L11.38,16.19 L12.00,16.01 L12.62,16.05 L13.23,16.29 L13.85,16.73 L14.46,17.33 L15.08,18.05 L15.69,18.85 L16.31,19.69 L16.92,20.52 L17.54,21.31 L18.15,22.03 L18.77,22.66 L19.38,23.21 L20.00,23.66 L20.62,24.02 L21.23,24.30 L21.85,24.51 L22.46,24.66 L23.08,24.78 L23.69,24.85 L24.31,24.91 L24.92,24.94 L25.54,24.97 L26.15,24.98 L26.77,24.99 L27.38,24.99 L28.00,25.00" stroke-width="1.6" stroke-opacity="0.6"/><path d="M4.00,25.00 L4.62,24.99 L5.23,24.99 L5.85,24.98 L6.46,24.97 L7.08,24.94 L7.69,24.91 L8.31,24.85 L8.92,24.78 L9.54,24.66 L10.15,24.51 L10.77,24.30 L11.38,24.02 L12.00,23.66 L12.62,23.21 L13.23,22.66 L13.85,22.03 L14.46,21.31 L15.08,20.52 L15.69,19.69 L16.31,18.85 L16.92,18.05 L17.54,17.33 L18.15,16.73 L18.77,16.29 L19.38,16.05 L20.00,16.01 L20.62,16.19 L21.23,16.56 L21.85,17.10 L22.46,17.79 L23.08,18.57 L23.69,19.39 L24.31,20.23 L24.92,21.04 L25.54,21.78 L26.15,22.45 L26.77,23.03 L27.38,23.51 L28.00,23.90" stroke-width="1.6" stroke-opacity="0.6"/><path d="M4.00,25.00 L4.62,25.00 L5.23,25.00 L5.85,25.00 L6.46,25.00 L7.08,25.00 L7.69,25.00 L8.31,24.99 L8.92,24.97 L9.54,24.91 L10.15,24.76 L10.77,24.43 L11.38,23.78 L12.00,22.63 L12.62,20.82 L13.23,18.29 L13.85,15.20 L14.46,11.98 L15.08,9.27 L15.69,7.71 L16.31,7.71 L16.92,9.27 L17.54,11.98 L18.15,15.20 L18.77,18.29 L19.38,20.82 L20.00,22.63 L20.62,23.78 L21.23,24.43 L21.85,24.76 L22.46,24.91 L23.08,24.97 L23.69,24.99 L24.31,25.00 L24.92,25.00 L25.54,25.00 L26.15,25.00 L26.77,25.00 L27.38,25.00 L28.00,25.00" stroke-width="2.4"/><path d="M4,25.6 L28,25.6" stroke-width="1.6"/></g></svg>
{/snippet}

<svelte:head>
	{#if site.author}<meta name="author" content={site.author} />{/if}
</svelte:head>

<Shell
	title={site.title}
	home={href('')}
	links={[{ url: `${href('')}#contents`, label: 'Contents', icon: 'book' }]}
	search={`${base}/search.json`}
	navigate={goto}
	{logo}
>
	{@render children()}
</Shell>
