<!--
    The median error of hand-eye calibration against how much the drive rolls
    and pitches the car. The data come from `code/examples/calibration.py`.
-->
<script>
	import data from '$data/calibration/excitation.json';

	let { children } = $props();

	const W = 720;
	const H = 280;
	const pad = { l: 56, r: 190, t: 14, b: 40 };
	const lx = (v) => Math.log10(v);
	const sx = (v) => pad.l + ((lx(v) + 2) / 3) * (W - pad.l - pad.r);
	const sy = (v) => pad.t + (1 - (Math.max(-2, Math.min(4, lx(v))) + 2) / 6) * (H - pad.t - pad.b);
	const series = [
		{ key: 'rotation', scale: 1, label: 'rotation (deg)', color: 'var(--series-1)' },
		{ key: 'height', scale: 100, label: 'height (cm)', color: 'var(--series-2)' },
		{ key: 'lateral', scale: 100, label: 'lateral (cm)', color: 'var(--series-3)' },
	];
	const path = (s) => data[s.key].map((v, k) => `${k ? 'L' : 'M'}${sx(data.tilt[k])},${sy(s.scale * v)}`).join(' ');
</script>

<div class="figure">
	<svg viewBox="0 0 {W} {H}" role="img" aria-label="Calibration error against roll and pitch excitation">
		<rect x="0" y="0" width={W} height={H} fill="var(--paper-raised)" />
		{#each [0.01, 0.1, 1, 10, 100, 1000, 10000] as t (t)}
			<line x1={pad.l} x2={W - pad.r} y1={sy(t)} y2={sy(t)} stroke="var(--rule)" stroke-width="0.6" />
			<text x={pad.l - 6} y={sy(t) + 3} font-size="10" text-anchor="end" fill="var(--muted)">{t}</text>
		{/each}
		{#each [0.01, 0.1, 1, 10] as t (t)}
			<text x={sx(t)} y={H - pad.b + 14} font-size="10" text-anchor="middle" fill="var(--muted)">{t}</text>
		{/each}
		<text x={(pad.l + W - pad.r) / 2} y={H - 6} font-size="11" text-anchor="middle" fill="var(--muted)">spread of roll and pitch per interval (deg)</text>
		<text x={W - pad.r - 4} y={pad.t + 12} font-size="11" text-anchor="end" fill="var(--muted)">median error</text>
		{#each series as s, i (s.key)}
			<path d={path(s)} fill="none" stroke={s.color} stroke-width="2" />
			{#each data[s.key] as v, k (k)}
				<circle cx={sx(data.tilt[k])} cy={sy(s.scale * v)} r="2.5" fill={s.color} />
			{/each}
			<line x1={W - pad.r + 12} x2={W - pad.r + 30} y1={pad.t + 14 + 20 * i} y2={pad.t + 14 + 20 * i} stroke={s.color} stroke-width="2" />
			<text x={W - pad.r + 36} y={pad.t + 18 + 20 * i} font-size="11" fill="var(--muted)">{s.label}</text>
		{/each}
	</svg>
	{#if children}<div class="caption">{@render children()}</div>{/if}
</div>
