<!--
    The error of stereo depth against range: simulated standard deviation and
    mean error (dots), with the first-order standard deviation and the
    second-order bias (lines). The data come from `code/examples/perception.py`.
-->
<script>
	import data from '$data/perception/stereo.json';

	let { children } = $props();

	const W = 720;
	const H = 270;
	const pad = { l: 56, r: 190, t: 14, b: 40 };
	const sx = (z) => pad.l + (z / 80) * (W - pad.l - pad.r);
	const sy = (v) => pad.t + (1 - v / 20) * (H - pad.t - pad.b);
	const line = (ys) => data.range.map((z, k) => `${k ? 'L' : 'M'}${sx(z)},${sy(ys[k])}`).join(' ');
	const series = [
		{ name: 'standard deviation', sim: 'std', theory: 'std_theory' },
		{ name: 'mean error (bias)', sim: 'bias', theory: 'bias_theory' },
	];
</script>

<div class="figure">
	<svg viewBox="0 0 {W} {H}" role="img" aria-label="Stereo depth error against range">
		<rect x="0" y="0" width={W} height={H} fill="var(--paper-raised)" />
		{#each [0, 5, 10, 15, 20] as t (t)}
			<line x1={pad.l} x2={W - pad.r} y1={sy(t)} y2={sy(t)} stroke="var(--rule)" stroke-width="0.6" />
			<text x={pad.l - 6} y={sy(t) + 3} font-size="10" text-anchor="end" fill="var(--muted)">{t} m</text>
		{/each}
		{#each [0, 20, 40, 60, 80] as z (z)}
			<text x={sx(z)} y={H - pad.b + 14} font-size="10" text-anchor="middle" fill="var(--muted)">{z}</text>
		{/each}
		<text x={(pad.l + W - pad.r) / 2} y={H - 6} font-size="11" text-anchor="middle" fill="var(--muted)">range (m)</text>
		<text x={pad.l + 4} y={pad.t + 12} font-size="11" fill="var(--muted)">depth error</text>
		{#each series as s, i (s.name)}
			<path d={line(data[s.theory])} fill="none" stroke="var(--series-{i + 1})" stroke-width="1.5" />
			{#each data[s.sim] as v, k (k)}
				<circle cx={sx(data.range[k])} cy={sy(v)} r="3.5" fill="var(--series-{i + 1})" />
			{/each}
			<line x1={W - pad.r + 12} x2={W - pad.r + 30} y1={pad.t + 14 + 20 * i} y2={pad.t + 14 + 20 * i} stroke="var(--series-{i + 1})" stroke-width="1.5" />
			<circle cx={W - pad.r + 21} cy={pad.t + 14 + 20 * i} r="3.5" fill="var(--series-{i + 1})" />
			<text x={W - pad.r + 36} y={pad.t + 18 + 20 * i} font-size="11" fill="var(--muted)">{s.name}</text>
		{/each}
	</svg>
	{#if children}<div class="caption">{@render children()}</div>{/if}
</div>
