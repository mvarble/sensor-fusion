<!--
    As the elevation mask rises, as the buildings of a street mask the sky:
    the dilutions of precision, with the number of satellites left, and the
    horizontal protection level. The data come from `code/examples/gnss.py`.
-->
<script>
	import data from '$data/gnss/masking.json';

	let { children } = $props();

	const W = 720;
	const pad = { l: 56, r: 150, t: 24 };
	const top = { y: pad.t, h: 140, max: 4 };
	const bottom = { y: pad.t + 140 + 40, h: 90, max: 80 };
	const H = bottom.y + bottom.h + 34;
	const xr = [5, 40];
	const sx = (m) => pad.l + ((m - xr[0]) / (xr[1] - xr[0])) * (W - pad.l - pad.r);
	const sy = (v, panel) => panel.y + (1 - v / panel.max) * panel.h;
	const line = (ys, panel) => data.mask.map((m, k) => `${k ? 'L' : 'M'}${sx(m)},${sy(ys[k], panel)}`).join(' ');
</script>

<div class="figure">
	<svg viewBox="0 0 {W} {H}" role="img" aria-label="Dilution of precision and protection level against elevation mask">
		<rect x="0" y="0" width={W} height={H} fill="var(--paper-raised)" />
		{#each [0, 1, 2, 3, 4] as t (t)}
			<line x1={pad.l} x2={W - pad.r} y1={sy(t, top)} y2={sy(t, top)} stroke="var(--rule)" stroke-width="0.6" />
			<text x={pad.l - 6} y={sy(t, top) + 3} font-size="10" text-anchor="end" fill="var(--muted)">{t}</text>
		{/each}
		{#each [0, 40, 80] as t (t)}
			<line x1={pad.l} x2={W - pad.r} y1={sy(t, bottom)} y2={sy(t, bottom)} stroke="var(--rule)" stroke-width="0.6" />
			<text x={pad.l - 6} y={sy(t, bottom) + 3} font-size="10" text-anchor="end" fill="var(--muted)">{t} m</text>
		{/each}
		{#each data.mask as m, k (m)}
			<text x={sx(m)} y={H - 20} font-size="10" text-anchor="middle" fill="var(--muted)">{m}°</text>
			<text x={sx(m)} y={top.y - 8} font-size="10" text-anchor="middle" fill="var(--muted)">{data.count[k]}</text>
		{/each}
		<text x={W - pad.r + 12} y={top.y - 8} font-size="10" fill="var(--muted)">satellites in view</text>
		<text x={(pad.l + W - pad.r) / 2} y={H - 6} font-size="11" text-anchor="middle" fill="var(--muted)">elevation mask</text>
		<text x={pad.l + 4} y={top.y + 12} font-size="11" fill="var(--muted)">dilution of precision</text>
		<text x={pad.l + 4} y={bottom.y - 6} font-size="11" fill="var(--muted)">horizontal protection level</text>
		{#each [['hdop', 'horizontal'], ['vdop', 'vertical']] as [key, name], i (key)}
			<path d={line(data[key], top)} fill="none" stroke="var(--series-{i + 1})" stroke-width="2" />
			<line x1={W - pad.r + 12} x2={W - pad.r + 30} y1={top.y + 20 + 20 * i} y2={top.y + 20 + 20 * i} stroke="var(--series-{i + 1})" stroke-width="2" />
			<text x={W - pad.r + 34} y={top.y + 24 + 20 * i} font-size="11" fill="var(--muted)">{name}</text>
		{/each}
		<path d={line(data.hpl, bottom)} fill="none" stroke="var(--series-3)" stroke-width="2" />
	</svg>
	{#if children}<div class="caption">{@render children()}</div>{/if}
</div>
