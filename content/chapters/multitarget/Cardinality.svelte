<!--
    The number of cars on the road against time, with the mass of the GM-PHD
    filter's intensity and the number of estimates it reports, for one run.
    The data come from `code/examples/multitarget.py`.
-->
<script>
	import data from '$data/multitarget/phd_road.json';

	let { children } = $props();

	const W = 720;
	const H = 260;
	const pad = { l: 46, r: 150, t: 14, b: 40 };
	const tmax = data.time[data.time.length - 1];
	const ymax = 10;
	const sx = (t) => pad.l + (t / tmax) * (W - pad.l - pad.r);
	const sy = (v) => pad.t + (1 - v / ymax) * (H - pad.t - pad.b);
	const steps = (values) =>
		values.map((v, k) => `${k ? 'L' : 'M'}${sx(data.time[k])},${sy(v)}` + (k + 1 < values.length ? ` L${sx(data.time[k + 1])},${sy(v)}` : '')).join(' ');
	const line = (values) => values.map((v, k) => `${k ? 'L' : 'M'}${sx(data.time[k])},${sy(v)}`).join(' ');
	const series = [
		{ name: 'cars on the road', d: steps(data.truth), colour: 'var(--ink)', width: 2.5 },
		{ name: 'mass of the PHD', d: line(data.mass), colour: 'var(--series-1)', width: 1.6 },
		{ name: 'estimates reported', d: steps(data.extracted), colour: 'var(--series-2)', width: 1.6 },
	];
</script>

<div class="figure">
	<svg viewBox="0 0 {W} {H}" role="img" aria-label="Number of cars, PHD mass and number of estimates against time">
		<rect x="0" y="0" width={W} height={H} fill="var(--paper-raised)" />
		{#each [0, 2, 4, 6, 8, 10] as t (t)}
			<line x1={pad.l} x2={W - pad.r} y1={sy(t)} y2={sy(t)} stroke="var(--rule)" stroke-width="0.6" />
			<text x={pad.l - 6} y={sy(t) + 3} font-size="10" text-anchor="end" fill="var(--muted)">{t}</text>
		{/each}
		{#each [0, 5, 10, 15, 20, 25, 30] as t (t)}
			<text x={sx(t)} y={H - pad.b + 14} font-size="10" text-anchor="middle" fill="var(--muted)">{t}</text>
		{/each}
		<text x={(pad.l + W - pad.r) / 2} y={H - 6} font-size="11" text-anchor="middle" fill="var(--muted)">time (s)</text>
		<text x={pad.l + 4} y={pad.t + 12} font-size="11" fill="var(--muted)">number of targets</text>
		{#each series as s, i (s.name)}
			<path d={s.d} fill="none" stroke={s.colour} stroke-width={s.width} />
			<line x1={W - pad.r + 12} x2={W - pad.r + 30} y1={pad.t + 14 + 20 * i} y2={pad.t + 14 + 20 * i} stroke={s.colour} stroke-width={s.width} />
			<text x={W - pad.r + 34} y={pad.t + 18 + 20 * i} font-size="11" fill="var(--muted)">{s.name}</text>
		{/each}
	</svg>
	{#if children}<div class="caption">{@render children()}</div>{/if}
</div>
