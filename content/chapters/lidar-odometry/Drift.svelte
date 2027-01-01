<!--
    The position error of lidar odometry against the distance driven, with and
    without deskewing. The data come from `code/examples/odometry.py`.
-->
<script>
	import data from '$data/odometry/drift.json';

	let { children } = $props();

	const names = Object.keys(data);
	const W = 720;
	const H = 300;
	const pad = { l: 46, r: 180, t: 14, b: 38 };
	const top = 2.0;
	const sx = (v) => pad.l + (v / 90) * (W - pad.l - pad.r);
	const sy = (v) => pad.t + ((top - Math.min(v, top)) / top) * (H - pad.t - pad.b);
	const path = (d) => d.error.map((e, k) => `${k ? 'L' : 'M'}${sx(d.distance[k])},${sy(e)}`).join(' ');
</script>

<div class="figure">
	<svg viewBox="0 0 {W} {H}" role="img" aria-label="Odometry error against distance driven">
		<rect x="0" y="0" width={W} height={H} fill="var(--paper-raised)" />
		{#each [0, 0.5, 1, 1.5, 2] as t (t)}
			<line x1={pad.l} x2={W - pad.r} y1={sy(t)} y2={sy(t)} stroke="var(--rule)" stroke-width="0.6" />
			<text x={pad.l - 6} y={sy(t) + 3} font-size="10" text-anchor="end" fill="var(--muted)">{t}</text>
		{/each}
		{#each [0, 15, 30, 45, 60, 75, 90] as t (t)}
			<text x={sx(t)} y={H - pad.b + 14} font-size="10" text-anchor="middle" fill="var(--muted)">{t}</text>
		{/each}
		<text x={(pad.l + W - pad.r) / 2} y={H - 6} font-size="11" text-anchor="middle" fill="var(--muted)">distance driven (m)</text>
		<text x={pad.l + 4} y={pad.t + 12} font-size="11" fill="var(--muted)">position error (m), clipped at {top}</text>
		{#each names as name, i (name)}
			<path d={path(data[name])} fill="none" stroke="var(--series-{i + 1})" stroke-width="2" />
			<line x1={W - pad.r + 14} x2={W - pad.r + 32} y1={pad.t + 14 + 20 * i} y2={pad.t + 14 + 20 * i} stroke="var(--series-{i + 1})" stroke-width="2" />
			<text x={W - pad.r + 36} y={pad.t + 18 + 20 * i} font-size="11" fill="var(--muted)">{name}</text>
		{/each}
	</svg>
	{#if children}<div class="caption">{@render children()}</div>{/if}
</div>
