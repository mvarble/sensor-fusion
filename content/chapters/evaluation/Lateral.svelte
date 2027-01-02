<!--
    The lateral error of two localizers over the first 200 seconds of a
    route: one that wanders smoothly and one that holds and jumps. The data
    come from `code/examples/evaluation.py`.
-->
<script>
	import data from '$data/evaluation/compare.json';

	let { children } = $props();

	const W = 720;
	const H = 240;
	const pad = { l: 56, r: 170, t: 14, b: 40 };
	const tmax = data.time[data.time.length - 1];
	const sx = (t) => pad.l + (t / tmax) * (W - pad.l - pad.r);
	const sy = (v) => pad.t + (1 - (Math.max(-1, Math.min(1, v)) + 1) / 2) * (H - pad.t - pad.b);
	const series = [
		{ key: 'smooth', label: 'smooth', color: 'var(--series-1)' },
		{ key: 'jumpy', label: 'relocalizing', color: 'var(--series-2)' },
	];
	const path = (s) => data[s.key].map((v, k) => `${k ? 'L' : 'M'}${sx(data.time[k])},${sy(v)}`).join(' ');
</script>

<div class="figure">
	<svg viewBox="0 0 {W} {H}" role="img" aria-label="Lateral error against time for two localizers">
		<rect x="0" y="0" width={W} height={H} fill="var(--paper-raised)" />
		{#each [-1, -0.5, 0, 0.5, 1] as t (t)}
			<line x1={pad.l} x2={W - pad.r} y1={sy(t)} y2={sy(t)} stroke="var(--rule)" stroke-width="0.6" />
			<text x={pad.l - 6} y={sy(t) + 3} font-size="10" text-anchor="end" fill="var(--muted)">{t}</text>
		{/each}
		{#each [0, 50, 100, 150, 200] as t (t)}
			<text x={sx(t)} y={H - pad.b + 14} font-size="10" text-anchor="middle" fill="var(--muted)">{t}</text>
		{/each}
		<text x={(pad.l + W - pad.r) / 2} y={H - 6} font-size="11" text-anchor="middle" fill="var(--muted)">time (s)</text>
		<text x={pad.l + 4} y={pad.t + 12} font-size="11" fill="var(--muted)">lateral error (m)</text>
		{#each series as s, i (s.key)}
			<path d={path(s)} fill="none" stroke={s.color} stroke-width="1.6" />
			<line x1={W - pad.r + 12} x2={W - pad.r + 30} y1={pad.t + 14 + 20 * i} y2={pad.t + 14 + 20 * i} stroke={s.color} stroke-width="2" />
			<text x={W - pad.r + 36} y={pad.t + 18 + 20 * i} font-size="11" fill="var(--muted)">{s.label}</text>
		{/each}
	</svg>
	{#if children}<div class="caption">{@render children()}</div>{/if}
</div>
