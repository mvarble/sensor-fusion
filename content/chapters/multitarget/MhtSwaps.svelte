<!--
    The fraction of runs in which two crossing targets' identities were
    swapped, against the angle between their paths, for multiple hypothesis
    tracking that commits at once or fifteen scans late, with a loose and a
    tight motion model. The data come from `code/examples/multitarget.py`.
-->
<script>
	import data from '$data/multitarget/mht_swaps.json';

	let { children } = $props();

	const names = Object.keys(data).filter((k) => k !== 'angles');
	const label = (name) => {
		const [q, window] = name.split(', ');
		return `${q.replace('q = ', 'q ')}, ${window === '0 scans' ? 'at once' : '15 scans late'}`;
	};
	const W = 720;
	const H = 280;
	const pad = { l: 46, r: 200, t: 14, b: 40 };
	const sx = (i) => pad.l + (i / (data.angles.length - 1)) * (W - pad.l - pad.r);
	const sy = (v) => pad.t + (1 - v / 0.8) * (H - pad.t - pad.b);
</script>

<div class="figure">
	<svg viewBox="0 0 {W} {H}" role="img" aria-label="Fraction of identity swaps against crossing angle for multiple hypothesis tracking">
		<rect x="0" y="0" width={W} height={H} fill="var(--paper-raised)" />
		{#each [0, 0.2, 0.4, 0.6, 0.8] as t (t)}
			<line x1={pad.l} x2={W - pad.r} y1={sy(t)} y2={sy(t)} stroke="var(--rule)" stroke-width="0.6" />
			<text x={pad.l - 6} y={sy(t) + 3} font-size="10" text-anchor="end" fill="var(--muted)">{t}</text>
		{/each}
		{#each data.angles as a, i (i)}
			<text x={sx(i)} y={H - pad.b + 14} font-size="10" text-anchor="middle" fill="var(--muted)">{a}°</text>
		{/each}
		<line x1={pad.l} x2={W - pad.r} y1={sy(0.5)} y2={sy(0.5)} stroke="var(--ink)" stroke-dasharray="4 3" stroke-width="0.8" />
		<text x={(pad.l + W - pad.r) / 2} y={H - 6} font-size="11" text-anchor="middle" fill="var(--muted)">angle between the paths (equally spaced, not to scale)</text>
		<text x={pad.l + 4} y={pad.t + 12} font-size="11" fill="var(--muted)">fraction of runs with the identities swapped</text>
		{#each names as name, i (name)}
			<path
				d={data[name].map((v, k) => `${k ? 'L' : 'M'}${sx(k)},${sy(v)}`).join(' ')}
				fill="none"
				stroke="var(--series-{i + 1})"
				stroke-width="2"
				stroke-dasharray={name.endsWith('0 scans') ? '5 3' : undefined}
			/>
			{#each data[name] as v, k (k)}
				<circle cx={sx(k)} cy={sy(v)} r="3" fill="var(--series-{i + 1})" />
			{/each}
			<line x1={W - pad.r + 14} x2={W - pad.r + 32} y1={pad.t + 14 + 20 * i} y2={pad.t + 14 + 20 * i} stroke="var(--series-{i + 1})" stroke-width="2" stroke-dasharray={name.endsWith('0 scans') ? '5 3' : undefined} />
			<text x={W - pad.r + 36} y={pad.t + 18 + 20 * i} font-size="11" fill="var(--muted)">{label(name)}</text>
		{/each}
		<line x1={W - pad.r + 14} x2={W - pad.r + 32} y1={pad.t + 94} y2={pad.t + 94} stroke="var(--ink)" stroke-dasharray="4 3" />
		<text x={W - pad.r + 36} y={pad.t + 98} font-size="11" fill="var(--muted)">a coin toss</text>
	</svg>
	{#if children}<div class="caption">{@render children()}</div>{/if}
</div>
