<!--
    The fraction of a detector's errors inside the 95% interval that a noise
    model claims, by range, for a fixed noise and for a learned one trained
    on detections out to 60 m. The data come from `code/examples/learned.py`.
-->
<script>
	import data from '$data/learned/coverage.json';

	let { children } = $props();

	const W = 720;
	const H = 250;
	const pad = { l: 56, r: 170, t: 14, b: 40 };
	const sx = (v) => pad.l + ((v - 5) / 115) * (W - pad.l - pad.r);
	const sy = (v) => pad.t + (1 - (v - 0.3) / 0.7) * (H - pad.t - pad.b);
	const series = [
		{ key: 'fixed', label: 'fixed noise', color: 'var(--series-1)' },
		{ key: 'learned', label: 'learned noise', color: 'var(--series-2)' },
	];
	const path = (s) => data[s.key].map((v, k) => `${k ? 'L' : 'M'}${sx(data.range[k])},${sy(v)}`).join(' ');
</script>

<div class="figure">
	<svg viewBox="0 0 {W} {H}" role="img" aria-label="Coverage of the 95 percent interval against range">
		<rect x="0" y="0" width={W} height={H} fill="var(--paper-raised)" />
		<rect x={sx(60)} y={pad.t} width={sx(120) - sx(60)} height={H - pad.t - pad.b} fill="var(--rule)" fill-opacity="0.35" />
		<text x={sx(90)} y={H - pad.b - 8} font-size="10" text-anchor="middle" fill="var(--muted)">beyond the training data</text>
		{#each [0.4, 0.6, 0.8, 1] as t (t)}
			<line x1={pad.l} x2={W - pad.r} y1={sy(t)} y2={sy(t)} stroke="var(--rule)" stroke-width="0.6" />
			<text x={pad.l - 6} y={sy(t) + 3} font-size="10" text-anchor="end" fill="var(--muted)">{t}</text>
		{/each}
		<line x1={pad.l} x2={W - pad.r} y1={sy(0.95)} y2={sy(0.95)} stroke="var(--muted)" stroke-dasharray="4 3" />
		<text x={pad.l + 4} y={sy(0.95) - 4} font-size="10" fill="var(--muted)">0.95</text>
		{#each [5, 20, 40, 60, 80, 100, 120] as t (t)}
			<text x={sx(t)} y={H - pad.b + 14} font-size="10" text-anchor="middle" fill="var(--muted)">{t}</text>
		{/each}
		<text x={(pad.l + W - pad.r) / 2} y={H - 6} font-size="11" text-anchor="middle" fill="var(--muted)">range (m)</text>
		{#each series as s, i (s.key)}
			<path d={path(s)} fill="none" stroke={s.color} stroke-width="2" />
			<line x1={W - pad.r + 12} x2={W - pad.r + 30} y1={pad.t + 14 + 20 * i} y2={pad.t + 14 + 20 * i} stroke={s.color} stroke-width="2" />
			<text x={W - pad.r + 36} y={pad.t + 18 + 20 * i} font-size="11" fill="var(--muted)">{s.label}</text>
		{/each}
	</svg>
	{#if children}<div class="caption">{@render children()}</div>{/if}
</div>
