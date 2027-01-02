<!--
    The correlation of the norms of the IMU's and the lidar odometry's angular
    rates against the candidate time offset, on a slalom and on a straight
    road. The data come from `code/examples/calibration.py`.
-->
<script>
	import data from '$data/calibration/offset.json';

	let { children } = $props();

	const W = 720;
	const H = 250;
	const pad = { l: 56, r: 170, t: 14, b: 40 };
	const sx = (v) => pad.l + ((v + 100) / 200) * (W - pad.l - pad.r);
	const sy = (v) => pad.t + (1 - (v + 0.2) / 1.2) * (H - pad.t - pad.b);
	const series = [
		{ key: 'slalom', label: 'slalom', color: 'var(--series-1)' },
		{ key: 'straight', label: 'straight road', color: 'var(--series-2)' },
	];
	const path = (s) => data[s.key].score.map((v, k) => `${k ? 'L' : 'M'}${sx(data.candidates[k])},${sy(v)}`).join(' ');
</script>

<div class="figure">
	<svg viewBox="0 0 {W} {H}" role="img" aria-label="Correlation of angular rate norms against candidate time offset">
		<rect x="0" y="0" width={W} height={H} fill="var(--paper-raised)" />
		{#each [0, 0.5, 1] as t (t)}
			<line x1={pad.l} x2={W - pad.r} y1={sy(t)} y2={sy(t)} stroke="var(--rule)" stroke-width="0.6" />
			<text x={pad.l - 6} y={sy(t) + 3} font-size="10" text-anchor="end" fill="var(--muted)">{t}</text>
		{/each}
		{#each [-100, -50, 0, 50, 100] as t (t)}
			<text x={sx(t)} y={H - pad.b + 14} font-size="10" text-anchor="middle" fill="var(--muted)">{t}</text>
		{/each}
		<line x1={sx(20)} x2={sx(20)} y1={pad.t} y2={H - pad.b} stroke="var(--muted)" stroke-dasharray="4 3" />
		<text x={sx(20) + 4} y={pad.t + 12} font-size="10" fill="var(--muted)">true 20 ms</text>
		<text x={(pad.l + W - pad.r) / 2} y={H - 6} font-size="11" text-anchor="middle" fill="var(--muted)">candidate offset (ms)</text>
		{#each series as s, i (s.key)}
			<path d={path(s)} fill="none" stroke={s.color} stroke-width="2" />
			<line x1={W - pad.r + 12} x2={W - pad.r + 30} y1={pad.t + 14 + 20 * i} y2={pad.t + 14 + 20 * i} stroke={s.color} stroke-width="2" />
			<text x={W - pad.r + 36} y={pad.t + 18 + 20 * i} font-size="11" fill="var(--muted)">{s.label}</text>
		{/each}
	</svg>
	{#if children}<div class="caption">{@render children()}</div>{/if}
</div>
