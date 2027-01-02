<!--
    The filter's standard deviations of heading, wheel scale factor and gyro
    bias over a drive with a turn (light) and a stop (dark), with and without
    the zero angular rate update at rest. The data come from
    `code/examples/vehicle.py`.
-->
<script>
	import data from '$data/vehicle/drive.json';

	let { children } = $props();

	const W = 720;
	const pad = { l: 56, r: 170, t: 14 };
	const panels = [
		{ name: 'heading (°)', index: 0, max: 1.5, ticks: [0, 0.5, 1, 1.5] },
		{ name: 'wheel scale factor (%)', index: 1, max: 1, ticks: [0, 0.5, 1] },
		{ name: 'gyro bias (°/s)', index: 2, max: 0.1, ticks: [0, 0.05, 0.1] },
	].map((p, i) => ({ ...p, y: pad.t + i * 110, h: 80 }));
	const H = pad.t + 3 * 110 + 20;
	const tmax = data.time[data.time.length - 1];
	const sx = (t) => pad.l + (t / tmax) * (W - pad.l - pad.r);
	const sy = (v, p) => p.y + (1 - Math.min(v, p.max) / p.max) * p.h;
	const line = (rows, p) => rows.map((r, k) => `${k ? 'L' : 'M'}${sx(data.time[k])},${sy(r[p.index], p)}`).join(' ');
	const runs = [
		{ key: 'without', label: 'without the update at rest', dash: undefined },
		{ key: 'with', label: 'with it', dash: '5 3' },
	];
</script>

<div class="figure">
	<svg viewBox="0 0 {W} {H}" role="img" aria-label="Standard deviations of heading, scale factor and gyro bias over a drive">
		<rect x="0" y="0" width={W} height={H} fill="var(--paper-raised)" />
		<rect x={sx(30)} y={pad.t} width={sx(40) - sx(30)} height={H - pad.t - 30} fill="var(--rule)" fill-opacity="0.25" />
		<rect x={sx(48)} y={pad.t} width={sx(80) - sx(48)} height={H - pad.t - 30} fill="var(--rule)" fill-opacity="0.6" />
		{#each panels as p (p.name)}
			{#each p.ticks as t (t)}
				<line x1={pad.l} x2={W - pad.r} y1={sy(t, p)} y2={sy(t, p)} stroke="var(--rule)" stroke-width="0.6" />
				<text x={pad.l - 6} y={sy(t, p) + 3} font-size="10" text-anchor="end" fill="var(--muted)">{t}</text>
			{/each}
			<text x={pad.l + 4} y={p.y + 10} font-size="11" fill="var(--muted)">{p.name}</text>
			{#each runs as run, i (run.key)}
				<path d={line(data[run.key].std, p)} fill="none" stroke="var(--series-{i + 1})" stroke-width="2" stroke-dasharray={run.dash} />
			{/each}
		{/each}
		{#each [0, 20, 40, 60, 80, 100, 120] as t (t)}
			<text x={sx(t)} y={H - 16} font-size="10" text-anchor="middle" fill="var(--muted)">{t}</text>
		{/each}
		<text x={(pad.l + W - pad.r) / 2} y={H - 2} font-size="11" text-anchor="middle" fill="var(--muted)">time (s); the turn is shaded light, the stop dark</text>
		{#each runs as run, i (run.key)}
			<line x1={W - pad.r + 12} x2={W - pad.r + 30} y1={pad.t + 14 + 20 * i} y2={pad.t + 14 + 20 * i} stroke="var(--series-{i + 1})" stroke-width="2" stroke-dasharray={run.dash} />
			<text x={W - pad.r + 34} y={pad.t + 18 + 20 * i} font-size="11" fill="var(--muted)">{run.label}</text>
		{/each}
	</svg>
	{#if children}<div class="caption">{@render children()}</div>{/if}
</div>
