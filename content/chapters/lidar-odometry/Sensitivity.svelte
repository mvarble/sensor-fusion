<!--
    The shift of the registered pose along the street against the error of the
    deskewing twist along the street, for deskewing to the start of the sweep
    and to its middle. The dashed line has slope -1/2, the boundary of
    stability. The data come from `code/examples/odometry.py`.
-->
<script>
	import data from '$data/odometry/sensitivity.json';

	let { children } = $props();

	const W = 720;
	const H = 300;
	const pad = { l: 56, r: 200, t: 14, b: 38 };
	const sx = (v) => pad.l + ((v + 0.7) / 1.4) * (W - pad.l - pad.r);
	const sy = (v) => pad.t + ((0.45 - v) / 0.9) * (H - pad.t - pad.b);
	const series = [
		{ key: '0.0', label: 'deskewed to the start' },
		{ key: '0.5', label: 'deskewed to the middle' },
	];
	const slope = (s) => {
		const { errors, shifts } = data[s];
		const mx = errors.reduce((a, b) => a + b) / errors.length;
		const my = shifts.reduce((a, b) => a + b) / shifts.length;
		let num = 0;
		let den = 0;
		errors.forEach((e, i) => {
			num += (e - mx) * (shifts[i] - my);
			den += (e - mx) ** 2;
		});
		return num / den;
	};
	const ticks = [-0.6, -0.4, -0.2, 0, 0.2, 0.4, 0.6];
</script>

<div class="figure">
	<svg viewBox="0 0 {W} {H}" role="img" aria-label="Registration shift against deskewing error">
		<rect x="0" y="0" width={W} height={H} fill="var(--paper-raised)" />
		{#each ticks as t (t)}
			<line x1={sx(t)} x2={sx(t)} y1={pad.t} y2={H - pad.b} stroke="var(--rule)" stroke-width="0.6" />
			<text x={sx(t)} y={H - pad.b + 14} font-size="10" text-anchor="middle" fill="var(--muted)">{t}</text>
		{/each}
		{#each [-0.4, -0.2, 0, 0.2, 0.4] as t (t)}
			<line x1={pad.l} x2={W - pad.r} y1={sy(t)} y2={sy(t)} stroke="var(--rule)" stroke-width="0.6" />
			<text x={pad.l - 6} y={sy(t) + 3} font-size="10" text-anchor="end" fill="var(--muted)">{t}</text>
		{/each}
		<line x1={sx(-0.7)} y1={sy(0.35)} x2={sx(0.7)} y2={sy(-0.35)} stroke="var(--ink)" stroke-dasharray="4 3" stroke-width="1" />
		{#each series as s, i (s.key)}
			{@const d = data[s.key]}
			<path d={d.errors.map((e, k) => `${k ? 'L' : 'M'}${sx(e)},${sy(d.shifts[k])}`).join(' ')} fill="none" stroke="var(--series-{i + 1})" stroke-width="2" />
			{#each d.errors as e, k (k)}
				<circle cx={sx(e)} cy={sy(d.shifts[k])} r="3" fill="var(--series-{i + 1})" />
			{/each}
			<line x1={W - pad.r + 14} x2={W - pad.r + 32} y1={pad.t + 14 + 20 * i} y2={pad.t + 14 + 20 * i} stroke="var(--series-{i + 1})" stroke-width="2" />
			<text x={W - pad.r + 36} y={pad.t + 18 + 20 * i} font-size="11" fill="var(--muted)">{s.label}, slope {slope(s.key).toFixed(2)}</text>
		{/each}
		<line x1={W - pad.r + 14} x2={W - pad.r + 32} y1={pad.t + 54} y2={pad.t + 54} stroke="var(--ink)" stroke-dasharray="4 3" />
		<text x={W - pad.r + 36} y={pad.t + 58} font-size="11" fill="var(--muted)">slope −1/2</text>
		<text x={(pad.l + W - pad.r) / 2} y={H - 6} font-size="11" text-anchor="middle" fill="var(--muted)">error of the deskewing twist along the street (m per sweep)</text>
		<text x={pad.l + 4} y={pad.t + 12} font-size="11" fill="var(--muted)">shift of the registered pose (m)</text>
	</svg>
	{#if children}<div class="caption">{@render children()}</div>{/if}
</div>
