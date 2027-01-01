<!--
    The root-mean-square position error of three trackers against time, over
    fifty runs, with the turn shaded; below, the IMM's average probability of
    its turning mode. The data come from `code/examples/tracking.py`.
-->
<script>
	import data from '$data/tracking/errors.json';

	let { children } = $props();

	const names = Object.keys(data.rmse);
	const W = 720;
	const pad = { l: 46, r: 130, t: 14 };
	const top = { y: pad.t, h: 190 };
	const bottom = { y: pad.t + 190 + 34, h: 70 };
	const H = bottom.y + bottom.h + 34;
	const tmax = data.time[data.time.length - 1];
	const sx = (t) => pad.l + (t / tmax) * (W - pad.l - pad.r);
	const ymax = 1.2;
	const sy = (v) => top.y + ((ymax - Math.min(v, ymax)) / ymax) * top.h;
	const sp = (v) => bottom.y + (1 - v) * bottom.h;
	const path = (values, s) => values.map((v, k) => `${k ? 'L' : 'M'}${sx(data.time[k])},${s(v)}`).join(' ');
</script>

<div class="figure">
	<svg viewBox="0 0 {W} {H}" role="img" aria-label="Tracking error over time for three trackers, and the IMM's turning probability">
		<rect x="0" y="0" width={W} height={H} fill="var(--paper-raised)" />
		<rect x={sx(5)} y={top.y} width={sx(9) - sx(5)} height={bottom.y + bottom.h - top.y} fill="var(--rule)" fill-opacity="0.35" />
		{#each [0, 0.4, 0.8, 1.2] as t (t)}
			<line x1={pad.l} x2={W - pad.r} y1={sy(t)} y2={sy(t)} stroke="var(--rule)" stroke-width="0.6" />
			<text x={pad.l - 6} y={sy(t) + 3} font-size="10" text-anchor="end" fill="var(--muted)">{t}</text>
		{/each}
		{#each [0, 0.5, 1] as t (t)}
			<text x={pad.l - 6} y={sp(t) + 3} font-size="10" text-anchor="end" fill="var(--muted)">{t}</text>
		{/each}
		{#each [0, 2, 4, 6, 8, 10, 12, 14] as t (t)}
			<text x={sx(t)} y={H - 20} font-size="10" text-anchor="middle" fill="var(--muted)">{t}</text>
		{/each}
		<text x={(pad.l + W - pad.r) / 2} y={H - 6} font-size="11" text-anchor="middle" fill="var(--muted)">time (s); the turn is shaded</text>
		<text x={pad.l + 4} y={top.y + 12} font-size="11" fill="var(--muted)">position error (m)</text>
		<text x={pad.l + 4} y={bottom.y - 4} font-size="11" fill="var(--muted)">IMM: probability of the turning mode</text>
		{#each names as name, i (name)}
			<path d={path(data.rmse[name], sy)} fill="none" stroke="var(--series-{i + 1})" stroke-width="2" />
			<line x1={W - pad.r + 12} x2={W - pad.r + 30} y1={top.y + 14 + 20 * i} y2={top.y + 14 + 20 * i} stroke="var(--series-{i + 1})" stroke-width="2" />
			<text x={W - pad.r + 34} y={top.y + 18 + 20 * i} font-size="11" fill="var(--muted)">{name}</text>
		{/each}
		<path d={path(data.turning, sp)} fill="none" stroke="var(--series-3)" stroke-width="2" />
	</svg>
	{#if children}<div class="caption">{@render children()}</div>{/if}
</div>
