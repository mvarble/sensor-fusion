<!--
    The horizontal position error of dead reckoning with a simulated unit at
    rest, over two hundred runs, against time on logarithmic axes, with the
    first-order prediction of each error source alone and together. The data
    come from `code/examples/inertial.py`.
-->
<script>
	import data from '$data/inertial/drift.json';

	let { children } = $props();

	const names = Object.keys(data.terms);
	const W = 720;
	const H = 300;
	const pad = { l: 56, r: 190, t: 14, b: 40 };
	const xr = [Math.log10(data.time[0]), Math.log10(60)];
	const yr = [-3, 2];
	const sx = (t) => pad.l + ((Math.log10(t) - xr[0]) / (xr[1] - xr[0])) * (W - pad.l - pad.r);
	const sy = (v) => pad.t + (1 - (Math.log10(Math.max(v, 1e-3)) - yr[0]) / (yr[1] - yr[0])) * (H - pad.t - pad.b);
	const line = (ys) => data.time.map((x, k) => `${k ? 'L' : 'M'}${sx(x)},${sy(ys[k])}`).join(' ');
	const labels = { '-3': '1 mm', '-2': '1 cm', '-1': '10 cm', '0': '1 m', '1': '10 m', '2': '100 m' };
</script>

<div class="figure">
	<svg viewBox="0 0 {W} {H}" role="img" aria-label="Dead-reckoning position error against time, with the contribution of each error source">
		<rect x="0" y="0" width={W} height={H} fill="var(--paper-raised)" />
		{#each [-3, -2, -1, 0, 1, 2] as e (e)}
			<line x1={pad.l} x2={W - pad.r} y1={sy(10 ** e)} y2={sy(10 ** e)} stroke="var(--rule)" stroke-width="0.6" />
			<text x={pad.l - 6} y={sy(10 ** e) + 3} font-size="10" text-anchor="end" fill="var(--muted)">{labels[e]}</text>
		{/each}
		{#each [1, 2, 5, 10, 20, 60] as t (t)}
			{#if t >= data.time[0]}
				<line x1={sx(t)} x2={sx(t)} y1={pad.t} y2={H - pad.b} stroke="var(--rule)" stroke-width="0.6" />
				<text x={sx(t)} y={H - pad.b + 14} font-size="10" text-anchor="middle" fill="var(--muted)">{t}</text>
			{/if}
		{/each}
		<text x={(pad.l + W - pad.r) / 2} y={H - 6} font-size="11" text-anchor="middle" fill="var(--muted)">time (s)</text>
		<text x={pad.l + 4} y={pad.t + 12} font-size="11" fill="var(--muted)">horizontal position error</text>
		{#each names as name, i (name)}
			<path d={line(data.terms[name])} fill="none" stroke="var(--series-{i + 2})" stroke-width="1.5" stroke-dasharray="5 3" />
			<line x1={W - pad.r + 12} x2={W - pad.r + 30} y1={pad.t + 54 + 20 * i} y2={pad.t + 54 + 20 * i} stroke="var(--series-{i + 2})" stroke-width="1.5" stroke-dasharray="5 3" />
			<text x={W - pad.r + 34} y={pad.t + 58 + 20 * i} font-size="11" fill="var(--muted)">{name}</text>
		{/each}
		<path d={line(data.total)} fill="none" stroke="var(--ink)" stroke-width="1.2" />
		<path d={line(data.rms)} fill="none" stroke="var(--series-1)" stroke-width="2.5" stroke-opacity="0.8" />
		<line x1={W - pad.r + 12} x2={W - pad.r + 30} y1={pad.t + 14} y2={pad.t + 14} stroke="var(--series-1)" stroke-width="2.5" />
		<text x={W - pad.r + 34} y={pad.t + 18} font-size="11" fill="var(--muted)">simulation (RMS)</text>
		<line x1={W - pad.r + 12} x2={W - pad.r + 30} y1={pad.t + 34} y2={pad.t + 34} stroke="var(--ink)" stroke-width="1.2" />
		<text x={W - pad.r + 34} y={pad.t + 38} font-size="11" fill="var(--muted)">prediction, all sources</text>
	</svg>
	{#if children}<div class="caption">{@render children()}</div>{/if}
</div>
