<!--
    The error of the estimated clock offset at each exchange: from the two-way
    formula alone, and from the filter that fits the least-delayed exchanges.
    The data come from `code/examples/clocks.py`.
-->
<script>
	import data from '$data/clocks/sync.json';

	let { children } = $props();

	const W = 720;
	const H = 250;
	const pad = { l: 56, r: 170, t: 14, b: 40 };
	const tmax = data.time[data.time.length - 1];
	const sx = (t) => pad.l + (t / tmax) * (W - pad.l - pad.r);
	const sy = (v) => pad.t + (1 - (Math.max(-3, Math.min(1, v)) + 3) / 4) * (H - pad.t - pad.b);
	const runs = [
		{ key: 'naive', label: 'each exchange alone' },
		{ key: 'filtered', label: 'least-delay filter' },
	];
</script>

<div class="figure">
	<svg viewBox="0 0 {W} {H}" role="img" aria-label="Clock offset error against time for two estimators">
		<rect x="0" y="0" width={W} height={H} fill="var(--paper-raised)" />
		{#each [-3, -2, -1, 0, 1] as t (t)}
			<line x1={pad.l} x2={W - pad.r} y1={sy(t)} y2={sy(t)} stroke="var(--rule)" stroke-width="0.6" />
			<text x={pad.l - 6} y={sy(t) + 3} font-size="10" text-anchor="end" fill="var(--muted)">{t}</text>
		{/each}
		{#each [0, 60, 120, 180, 240, 300] as t (t)}
			<text x={sx(t)} y={H - pad.b + 14} font-size="10" text-anchor="middle" fill="var(--muted)">{t}</text>
		{/each}
		<text x={(pad.l + W - pad.r) / 2} y={H - 6} font-size="11" text-anchor="middle" fill="var(--muted)">time (s)</text>
		<text x={pad.l + 4} y={pad.t + 12} font-size="11" fill="var(--muted)">offset error (ms)</text>
		{#each data.naive as v, k (k)}
			<circle cx={sx(data.time[k])} cy={sy(v)} r="1.8" fill="var(--series-1)" fill-opacity="0.6" />
		{/each}
		<path d={data.filtered.map((v, k) => `${k ? 'L' : 'M'}${sx(data.time[k])},${sy(v)}`).join(' ')} fill="none" stroke="var(--series-2)" stroke-width="2" />
		<circle cx={W - pad.r + 21} cy={pad.t + 14} r="3" fill="var(--series-1)" />
		<text x={W - pad.r + 34} y={pad.t + 18} font-size="11" fill="var(--muted)">{runs[0].label}</text>
		<line x1={W - pad.r + 12} x2={W - pad.r + 30} y1={pad.t + 34} y2={pad.t + 34} stroke="var(--series-2)" stroke-width="2" />
		<text x={W - pad.r + 34} y={pad.t + 38} font-size="11" fill="var(--muted)">{runs[1].label}</text>
	</svg>
	{#if children}<div class="caption">{@render children()}</div>{/if}
</div>
