<!--
    Monte Carlo localization on the street: the map's horizontal slice in
    grey, the particles in colour, and the true position of the car, at a
    chosen step. The data come from `code/examples/localization.py`.
-->
<script>
	import data from '$data/localization/monte-carlo.json';

	let { children } = $props();

	let step = $state(0);
	let shown = $derived(data.steps[step]);

	const W = 720;
	const H = 300;
	const span = { x: [-70, 70], y: [-28, 28] };
	const sx = (x) => ((x - span.x[0]) / (span.x[1] - span.x[0])) * W;
	const sy = (y) => H - ((y - span.y[0]) / (span.y[1] - span.y[0])) * H;
	const inside = ([x, y]) => x > span.x[0] && x < span.x[1] && y > span.y[0] && y < span.y[1];
	const map = data.map.filter(inside);
</script>

<div class="figure">
	<svg viewBox="0 0 {W} {H}" role="img" aria-label="Particles of a Monte Carlo localization converging on a street">
		<rect x="0" y="0" width={W} height={H} fill="var(--paper-raised)" />
		{#each map as [x, y], i (i)}
			<circle cx={sx(x)} cy={sy(y)} r="0.9" fill="var(--muted)" fill-opacity="0.5" />
		{/each}
		{#each shown.particles.filter(inside) as [x, y], i (i)}
			<circle cx={sx(x)} cy={sy(y)} r="1.6" fill="var(--series-1)" fill-opacity="0.6" />
		{/each}
		<circle cx={sx(shown.truth[0])} cy={sy(shown.truth[1])} r="5" fill="none" stroke="var(--series-2)" stroke-width="2" />
		<g font-size="11" fill="var(--muted)">
			<circle cx={W - 240} cy={H - 12} r="3" fill="var(--series-1)" />
			<text x={W - 234} y={H - 8}>particles</text>
			<circle cx={W - 160} cy={H - 12} r="4" fill="none" stroke="var(--series-2)" stroke-width="2" />
			<text x={W - 152} y={H - 8}>true position</text>
			<text x="8" y={H - 8}>20 m</text>
			<line x1="40" x2={40 + (20 / (span.x[1] - span.x[0])) * W} y1={H - 12} y2={H - 12} stroke="var(--ink)" stroke-width="1.2" />
		</g>
	</svg>
	<div class="controls">
		<label>step <input type="range" min="0" max={data.steps.length - 1} step="1" bind:value={step} /> {step}</label>
	</div>
	{#if children}<div class="caption">{@render children()}</div>{/if}
</div>
