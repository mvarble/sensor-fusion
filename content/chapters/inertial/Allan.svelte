<!--
    The Allan deviation of two hours of a simulated gyro axis at rest, on
    logarithmic axes, with the line that white noise alone would give. The data
    come from `code/examples/inertial.py`.
-->
<script>
	import data from '$data/inertial/allan.json';

	let { children } = $props();

	const W = 720;
	const H = 280;
	const pad = { l: 56, r: 170, t: 14, b: 40 };
	const xr = [-2, 3];
	const yr = [0, 3];
	const sx = (t) => pad.l + ((Math.log10(t) - xr[0]) / (xr[1] - xr[0])) * (W - pad.l - pad.r);
	const sy = (v) => pad.t + (1 - (Math.log10(v) - yr[0]) / (yr[1] - yr[0])) * (H - pad.t - pad.b);
	const line = (xs, ys) => xs.map((x, k) => `${k ? 'L' : 'M'}${sx(x)},${sy(ys[k])}`).join(' ');
	const tick = (e) => (e >= 0 ? `${10 ** e}` : `0.${'0'.repeat(-e - 1)}1`);
</script>

<div class="figure">
	<svg viewBox="0 0 {W} {H}" role="img" aria-label="Allan deviation of a gyro against averaging time">
		<rect x="0" y="0" width={W} height={H} fill="var(--paper-raised)" />
		{#each [0, 1, 2, 3] as e (e)}
			<line x1={pad.l} x2={W - pad.r} y1={sy(10 ** e)} y2={sy(10 ** e)} stroke="var(--rule)" stroke-width="0.6" />
			<text x={pad.l - 6} y={sy(10 ** e) + 3} font-size="10" text-anchor="end" fill="var(--muted)">{tick(e)}</text>
		{/each}
		{#each [-2, -1, 0, 1, 2, 3] as e (e)}
			<line x1={sx(10 ** e)} x2={sx(10 ** e)} y1={pad.t} y2={H - pad.b} stroke="var(--rule)" stroke-width="0.6" />
			<text x={sx(10 ** e)} y={H - pad.b + 14} font-size="10" text-anchor="middle" fill="var(--muted)">{tick(e)}</text>
		{/each}
		<text x={(pad.l + W - pad.r) / 2} y={H - 6} font-size="11" text-anchor="middle" fill="var(--muted)">averaging time τ (s)</text>
		<text x={pad.l + 4} y={pad.t + 12} font-size="11" fill="var(--muted)">Allan deviation (°/h)</text>
		<path d={line(data.tau, data.white_line)} fill="none" stroke="var(--series-2)" stroke-width="1.5" stroke-dasharray="5 3" />
		<path d={line(data.tau, data.deviation)} fill="none" stroke="var(--series-1)" stroke-width="2" />
		{#each data.tau as t, k (k)}
			<circle cx={sx(t)} cy={sy(data.deviation[k])} r="2.5" fill="var(--series-1)" />
		{/each}
		<line x1={pad.l} x2={W - pad.r} y1={sy(8)} y2={sy(8)} stroke="var(--ink)" stroke-dasharray="2 3" stroke-width="0.8" />
		<line x1={W - pad.r + 12} x2={W - pad.r + 30} y1={pad.t + 14} y2={pad.t + 14} stroke="var(--series-1)" stroke-width="2" />
		<text x={W - pad.r + 34} y={pad.t + 18} font-size="11" fill="var(--muted)">simulated gyro</text>
		<line x1={W - pad.r + 12} x2={W - pad.r + 30} y1={pad.t + 34} y2={pad.t + 34} stroke="var(--series-2)" stroke-width="1.5" stroke-dasharray="5 3" />
		<text x={W - pad.r + 34} y={pad.t + 38} font-size="11" fill="var(--muted)">white noise alone</text>
		<line x1={W - pad.r + 12} x2={W - pad.r + 30} y1={pad.t + 54} y2={pad.t + 54} stroke="var(--ink)" stroke-dasharray="2 3" />
		<text x={W - pad.r + 34} y={pad.t + 58} font-size="11" fill="var(--muted)">8 °/h</text>
	</svg>
	{#if children}<div class="caption">{@render children()}</div>{/if}
</div>
