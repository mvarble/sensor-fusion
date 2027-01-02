<!--
    For each sweep of a swerving car, the RMS distance of the deskewed points
    from exactly deskewed ones, on a logarithmic axis: without deskewing, with
    the previous sweep's constant twist, and with the IMU. The data come from
    `code/examples/lio.py`.
-->
<script>
	import data from '$data/lio/deskew.json';

	let { children } = $props();

	const names = ['none', 'constant twist', 'IMU'];
	const labels = { none: 'not deskewed', 'constant twist': 'constant twist', IMU: 'IMU' };
	const W = 720;
	const H = 260;
	const pad = { l: 56, r: 170, t: 14, b: 40 };
	const yr = [-3, 0];
	const sx = (t) => pad.l + (t / 2) * (W - pad.l - pad.r);
	const sy = (v) => pad.t + (1 - (Math.log10(v) - yr[0]) / (yr[1] - yr[0])) * (H - pad.t - pad.b);
	const ticks = { '-3': '1 mm', '-2': '1 cm', '-1': '10 cm', '0': '1 m' };
</script>

<div class="figure">
	<svg viewBox="0 0 {W} {H}" role="img" aria-label="Deskewing error per sweep for three methods">
		<rect x="0" y="0" width={W} height={H} fill="var(--paper-raised)" />
		{#each [-3, -2, -1, 0] as e (e)}
			<line x1={pad.l} x2={W - pad.r} y1={sy(10 ** e)} y2={sy(10 ** e)} stroke="var(--rule)" stroke-width="0.6" />
			<text x={pad.l - 6} y={sy(10 ** e) + 3} font-size="10" text-anchor="end" fill="var(--muted)">{ticks[e]}</text>
		{/each}
		{#each [0, 0.5, 1, 1.5, 2] as t (t)}
			<text x={sx(t)} y={H - pad.b + 14} font-size="10" text-anchor="middle" fill="var(--muted)">{t}</text>
		{/each}
		<text x={(pad.l + W - pad.r) / 2} y={H - 6} font-size="11" text-anchor="middle" fill="var(--muted)">time (s)</text>
		<text x={pad.l + 4} y={pad.t + 12} font-size="11" fill="var(--muted)">RMS error of the deskewed points</text>
		{#each names as name, i (name)}
			<path d={data[name].map((v, k) => `${k ? 'L' : 'M'}${sx(data.time[k])},${sy(v)}`).join(' ')} fill="none" stroke="var(--series-{i + 1})" stroke-width="2" />
			{#each data[name] as v, k (k)}
				<circle cx={sx(data.time[k])} cy={sy(v)} r="2.5" fill="var(--series-{i + 1})" />
			{/each}
			<line x1={W - pad.r + 12} x2={W - pad.r + 30} y1={pad.t + 14 + 20 * i} y2={pad.t + 14 + 20 * i} stroke="var(--series-{i + 1})" stroke-width="2" />
			<text x={W - pad.r + 34} y={pad.t + 18 + 20 * i} font-size="11" fill="var(--muted)">{labels[name]}</text>
		{/each}
	</svg>
	{#if children}<div class="caption">{@render children()}</div>{/if}
</div>
