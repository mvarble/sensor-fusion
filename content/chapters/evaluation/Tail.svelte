<!--
    The fraction of 10 m segments whose relative pose error exceeds each
    value, for the two localizers, on logarithmic axes. The data come from
    `code/examples/evaluation.py`.
-->
<script>
	import data from '$data/evaluation/compare.json';

	let { children } = $props();

	const W = 720;
	const H = 260;
	const pad = { l: 60, r: 170, t: 14, b: 40 };
	const sx = (v) => pad.l + ((Math.log10(Math.max(v, 1e-3)) + 3) / 3.3) * (W - pad.l - pad.r);
	const sy = (v) => pad.t + (-Math.log10(v) / 3.5) * (H - pad.t - pad.b);
	const series = [
		{ key: 'rpe_smooth', label: 'smooth', color: 'var(--series-1)' },
		{ key: 'rpe_jumpy', label: 'relocalizing', color: 'var(--series-2)' },
	];
	const path = (s) => data[s.key].map((v, k) => `${k ? 'L' : 'M'}${sx(v)},${sy(data.exceed[k])}`).join(' ');
</script>

<div class="figure">
	<svg viewBox="0 0 {W} {H}" role="img" aria-label="Exceedance of relative pose error over 10 metres">
		<rect x="0" y="0" width={W} height={H} fill="var(--paper-raised)" />
		{#each [1, 0.1, 0.01, 0.001] as t (t)}
			<line x1={pad.l} x2={W - pad.r} y1={sy(t)} y2={sy(t)} stroke="var(--rule)" stroke-width="0.6" />
			<text x={pad.l - 6} y={sy(t) + 3} font-size="10" text-anchor="end" fill="var(--muted)">{t}</text>
		{/each}
		{#each [0.001, 0.01, 0.1, 1] as t (t)}
			<text x={sx(t)} y={H - pad.b + 14} font-size="10" text-anchor="middle" fill="var(--muted)">{t}</text>
		{/each}
		<text x={(pad.l + W - pad.r) / 2} y={H - 6} font-size="11" text-anchor="middle" fill="var(--muted)">relative pose error over 10 m (m)</text>
		<text x={pad.l + 4} y={H - pad.b - 6} font-size="11" fill="var(--muted)">fraction of segments above</text>
		{#each series as s, i (s.key)}
			<path d={path(s)} fill="none" stroke={s.color} stroke-width="2" />
			<line x1={W - pad.r + 12} x2={W - pad.r + 30} y1={pad.t + 14 + 20 * i} y2={pad.t + 14 + 20 * i} stroke={s.color} stroke-width="2" />
			<text x={W - pad.r + 36} y={pad.t + 18 + 20 * i} font-size="11" fill="var(--muted)">{s.label}</text>
		{/each}
	</svg>
	{#if children}<div class="caption">{@render children()}</div>{/if}
</div>
