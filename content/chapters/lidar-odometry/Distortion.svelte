<!--
    One sweep of the lidar at 20 m/s, from above, in the sensor's frame at the
    start of the sweep: as the lidar reports it, and deskewed with the true
    motion. Colour runs from the start of the sweep to its end. The data come
    from `code/examples/odometry.py`.
-->
<script>
	import data from '$data/odometry/distortion.json';

	let { children } = $props();

	let fixed = $state(false);
	let points = $derived(fixed ? data.deskewed : data.raw);

	const W = 720;
	const H = 380;
	const span = { x: [-30, 30], y: [-16, 16] };
	const sx = (x) => ((x - span.x[0]) / (span.x[1] - span.x[0])) * W;
	const sy = (y) => H - ((y - span.y[0]) / (span.y[1] - span.y[0])) * H;
	const colour = (f) => `color-mix(in oklab, var(--series-2) ${Math.round(100 * f)}%, var(--series-1))`;
</script>

<div class="figure">
	<svg viewBox="0 0 {W} {H}" role="img" aria-label="A lidar sweep from a moving car, before and after deskewing">
		<rect x="0" y="0" width={W} height={H} fill="var(--paper-raised)" />
		{#each points as [x, y], i (i)}
			{#if x > span.x[0] && x < span.x[1] && y > span.y[0] && y < span.y[1]}
				<circle cx={sx(x)} cy={sy(y)} r="1.4" style="fill: {colour(data.fraction[i])}" />
			{/if}
		{/each}
		<polygon points="{sx(0)},{sy(0.9)} {sx(1.8)},{sy(0)} {sx(0)},{sy(-0.9)}" fill="var(--ink)" />
		<g font-size="11" fill="var(--muted)">
			<text x="8" y={H - 8}>10 m</text>
			<line x1="40" x2={40 + (10 / (span.x[1] - span.x[0])) * W} y1={H - 12} y2={H - 12} stroke="var(--ink)" stroke-width="1.2" />
			<circle cx={W - 250} cy={H - 12} r="3" style="fill: {colour(0)}" />
			<text x={W - 244} y={H - 8}>start of the sweep</text>
			<circle cx={W - 130} cy={H - 12} r="3" style="fill: {colour(1)}" />
			<text x={W - 124} y={H - 8}>end of the sweep</text>
		</g>
	</svg>
	<div class="controls">
		<label><input type="radio" bind:group={fixed} value={false} /> as measured</label>
		<label><input type="radio" bind:group={fixed} value={true} /> deskewed</label>
	</div>
	<p class="readout">speed {data.speed.toFixed(0)} m/s · largest correction {data.largest.toFixed(2)} m</p>
	{#if children}<div class="caption">{@render children()}</div>{/if}
</div>
