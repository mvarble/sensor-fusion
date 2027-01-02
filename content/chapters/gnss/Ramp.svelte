<!--
    A bias growing on one satellite, with nine in view: the horizontal error
    it causes and the probability that the residual test detects it, for the
    satellite whose bias is hardest to detect and the one whose bias is
    easiest. Dots are simulated detection rates. The data come from
    `code/examples/gnss.py`.
-->
<script>
	import data from '$data/gnss/ramp.json';

	let { children } = $props();

	const names = Object.keys(data.satellites);
	const W = 720;
	const pad = { l: 56, r: 170, t: 14 };
	const top = { y: pad.t, h: 140, max: 60 };
	const bottom = { y: pad.t + 140 + 34, h: 90, max: 1 };
	const H = bottom.y + bottom.h + 34;
	const sx = (b) => pad.l + (b / 60) * (W - pad.l - pad.r);
	const sy = (v, panel) => panel.y + (1 - Math.min(v, panel.max) / panel.max) * panel.h;
	const line = (ys, panel) => data.bias.map((b, k) => `${k ? 'L' : 'M'}${sx(b)},${sy(ys[k], panel)}`).join(' ');
</script>

<div class="figure">
	<svg viewBox="0 0 {W} {H}" role="img" aria-label="Horizontal error and detection probability against a satellite's bias">
		<rect x="0" y="0" width={W} height={H} fill="var(--paper-raised)" />
		{#each [0, 20, 40, 60] as t (t)}
			<line x1={pad.l} x2={W - pad.r} y1={sy(t, top)} y2={sy(t, top)} stroke="var(--rule)" stroke-width="0.6" />
			<text x={pad.l - 6} y={sy(t, top) + 3} font-size="10" text-anchor="end" fill="var(--muted)">{t} m</text>
		{/each}
		{#each [0, 0.5, 1] as t (t)}
			<line x1={pad.l} x2={W - pad.r} y1={sy(t, bottom)} y2={sy(t, bottom)} stroke="var(--rule)" stroke-width="0.6" />
			<text x={pad.l - 6} y={sy(t, bottom) + 3} font-size="10" text-anchor="end" fill="var(--muted)">{t}</text>
		{/each}
		{#each [0, 10, 20, 30, 40, 50, 60] as b (b)}
			<text x={sx(b)} y={H - 20} font-size="10" text-anchor="middle" fill="var(--muted)">{b}</text>
		{/each}
		<text x={(pad.l + W - pad.r) / 2} y={H - 6} font-size="11" text-anchor="middle" fill="var(--muted)">bias on the satellite (m)</text>
		<text x={pad.l + 4} y={top.y + 12} font-size="11" fill="var(--muted)">horizontal error</text>
		<text x={pad.l + 4} y={bottom.y - 6} font-size="11" fill="var(--muted)">probability of detection</text>
		{#each names as name, i (name)}
			{@const s = data.satellites[name]}
			<path d={line(s.error, top)} fill="none" stroke="var(--series-{i + 1})" stroke-width="2" />
			<path d={line(s.detection, bottom)} fill="none" stroke="var(--series-{i + 1})" stroke-width="2" />
			{#each s.simulated as v, k (k)}
				<circle cx={sx(data.bias[10 * k])} cy={sy(v, bottom)} r="3" fill="var(--series-{i + 1})" />
			{/each}
			<line x1={W - pad.r + 12} x2={W - pad.r + 30} y1={top.y + 14 + 20 * i} y2={top.y + 14 + 20 * i} stroke="var(--series-{i + 1})" stroke-width="2" />
			<text x={W - pad.r + 34} y={top.y + 18 + 20 * i} font-size="11" fill="var(--muted)">{name}, at {Math.round(s.elevation)}°</text>
		{/each}
	</svg>
	{#if children}<div class="caption">{@render children()}</div>{/if}
</div>
