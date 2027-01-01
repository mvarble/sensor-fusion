<!--
    Two scans of the simulated street seen from above: the target scan in grey
    and the source scan in colour, placed by the estimate after a chosen
    iteration of point-to-point or point-to-plane ICP. The dashed outline of
    the source at the true pose is drawn faintly for reference. The data come
    from `code/examples/registration.py`.
-->
<script>
	import data from '$data/registration/top-view.json';

	let { children } = $props();

	const methods = Object.keys(data.tracks);
	let method = $state(methods[0]);
	let step = $state(0);
	let track = $derived(data.tracks[method]);
	let shown = $derived(track[Math.min(step, track.length - 1)]);

	const W = 720;
	const H = 380;
	const span = { x: [-34, 34], y: [-18, 18] };
	const sx = (x) => ((x - span.x[0]) / (span.x[1] - span.x[0])) * W;
	const sy = (y) => H - ((y - span.y[0]) / (span.y[1] - span.y[0])) * H;
	const inside = ([x, y]) => x > span.x[0] && x < span.x[1] && y > span.y[0] && y < span.y[1];
	const target = data.target.filter(inside);
</script>

<div class="figure">
	<svg viewBox="0 0 {W} {H}" role="img" aria-label="Two lidar scans of a street from above, aligned by ICP">
		<rect x="0" y="0" width={W} height={H} fill="var(--paper-raised)" />
		{#each target as [x, y], i (i)}
			<circle cx={sx(x)} cy={sy(y)} r="1.1" fill="var(--muted)" fill-opacity="0.55" />
		{/each}
		{#each data.truth.filter(inside) as [x, y], i (i)}
			<circle cx={sx(x)} cy={sy(y)} r="2.2" fill="none" stroke="var(--ink)" stroke-opacity="0.25" stroke-width="0.5" />
		{/each}
		{#each shown.filter(inside) as [x, y], i (i)}
			<circle cx={sx(x)} cy={sy(y)} r="1.5" fill="var(--series-1)" />
		{/each}
		<g font-size="11" fill="var(--muted)">
			<text x="8" y={H - 8}>10 m</text>
			<line x1="40" x2={40 + (10 / (span.x[1] - span.x[0])) * W} y1={H - 12} y2={H - 12} stroke="var(--ink)" stroke-width="1.2" />
			<circle cx={W - 250} cy={H - 12} r="2" fill="var(--muted)" />
			<text x={W - 244} y={H - 8}>target</text>
			<circle cx={W - 190} cy={H - 12} r="2" fill="var(--series-1)" />
			<text x={W - 184} y={H - 8}>source, at the estimate</text>
			<circle cx={W - 48} cy={H - 12} r="2.2" fill="none" stroke="var(--ink)" stroke-opacity="0.4" stroke-width="0.6" />
			<text x={W - 42} y={H - 8}>truth</text>
		</g>
	</svg>
	<div class="controls">
		<label>
			method
			<select bind:value={method}>
				{#each methods as m (m)}<option value={m}>{m}</option>{/each}
			</select>
		</label>
		<label>iteration <input type="range" min="0" max={track.length - 1} step="1" bind:value={step} /> {Math.min(step, track.length - 1)}</label>
	</div>
	{#if children}<div class="caption">{@render children()}</div>{/if}
</div>
