<!--
    The position error along the road of two filters through a tunnel (shaded),
    with the band of two claimed standard deviations: one that fuses the
    registration as an independent measurement everywhere, and one that skips
    it where the geometry is degenerate. The data come from
    `code/examples/lio.py`.
-->
<script>
	import data from '$data/lio/tunnel.json';

	let { children } = $props();

	const runs = [
		{ key: 'naive', label: 'fusing every registration' },
		{ key: 'aware', label: 'skipping degenerate ones' },
	];
	const W = 720;
	const pad = { l: 56, r: 20, t: 14 };
	const panelH = 110;
	const H = pad.t + 2 * (panelH + 30) + 20;
	const ymax = 10;
	const tmax = data.time[data.time.length - 1];
	const sx = (t) => pad.l + (t / tmax) * (W - pad.l - pad.r);
	const sy = (v, i) => pad.t + i * (panelH + 30) + (1 - (Math.max(-ymax, Math.min(ymax, v)) + ymax) / (2 * ymax)) * panelH;
	const line = (ys, i) => ys.map((v, k) => `${k ? 'L' : 'M'}${sx(data.time[k])},${sy(v, i)}`).join(' ');
	const band = (run, i) => {
		const up = data[run].std.map((s, k) => `${k ? 'L' : 'M'}${sx(data.time[k])},${sy(2 * s, i)}`).join(' ');
		const down = data[run].std.map((s, k) => `L${sx(data.time[k])},${sy(-2 * s, i)}`).reverse().join(' ');
		return `${up} ${down} Z`;
	};
</script>

<div class="figure">
	<svg viewBox="0 0 {W} {H}" role="img" aria-label="Position error and claimed uncertainty of two filters through a tunnel">
		<rect x="0" y="0" width={W} height={H} fill="var(--paper-raised)" />
		{#each runs as run, i (run.key)}
			<rect x={sx(data.tunnel[0])} y={sy(ymax, i)} width={sx(data.tunnel[1]) - sx(data.tunnel[0])} height={panelH} fill="var(--rule)" fill-opacity="0.45" />
			{#each [-10, -5, 0, 5, 10] as t (t)}
				<line x1={pad.l} x2={W - pad.r} y1={sy(t, i)} y2={sy(t, i)} stroke="var(--rule)" stroke-width="0.6" />
				<text x={pad.l - 6} y={sy(t, i) + 3} font-size="10" text-anchor="end" fill="var(--muted)">{t} m</text>
			{/each}
			<path d={band(run.key, i)} fill="var(--series-{i + 1})" fill-opacity="0.25" stroke="none" />
			<path d={line(data[run.key].error, i)} fill="none" stroke="var(--series-{i + 1})" stroke-width="2" />
			<text x={pad.l + 4} y={sy(ymax, i) + 12} font-size="11" fill="var(--muted)">{run.label}: error, and two claimed standard deviations</text>
		{/each}
		{#each [0, 10, 20, 30, 40, 50, 60] as t (t)}
			<text x={sx(t)} y={H - 20} font-size="10" text-anchor="middle" fill="var(--muted)">{t}</text>
		{/each}
		<text x={(pad.l + W - pad.r) / 2} y={H - 6} font-size="11" text-anchor="middle" fill="var(--muted)">time (s); the tunnel is shaded</text>
	</svg>
	{#if children}<div class="caption">{@render children()}</div>{/if}
</div>
