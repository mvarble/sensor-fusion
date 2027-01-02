<!--
    Where a point thirty metres ahead of a car lies in the map, when the car's
    heading is uncertain by 2° and by 15°: samples, and the 95% ellipse of the
    first-order covariance. Forward is up and lateral is across, at equal
    scales within each panel. The data come from `code/examples/frames.py`.
-->
<script>
	import data from '$data/frames/banana.json';

	let { children } = $props();

	const panels = [
		{ box: { lat: [-2.6, 2.6], fwd: [29.2, 30.8] }, x0: 10, w: 250 },
		{ box: { lat: [-22, 22], fwd: [21, 32] }, x0: 280, w: 430 },
	];
	const H = 250;
	const top = 30;

	function layout(panel) {
		const s = panel.w / (panel.box.lat[1] - panel.box.lat[0]);
		const h = s * (panel.box.fwd[1] - panel.box.fwd[0]);
		const y0 = top + (H - top - 20 - h) / 2;
		return {
			s,
			h,
			y0,
			px: (lat) => panel.x0 + (lat - panel.box.lat[0]) * s,
			py: (fwd) => y0 + (panel.box.fwd[1] - fwd) * s,
		};
	}

	// The 95% ellipse of a 2x2 covariance over (forward, lateral), as a path.
	function ellipse(cov, centre, L) {
		const [[a, b], [, d]] = cov;
		const tr = a + d;
		const det = a * d - b * b;
		const l1 = tr / 2 + Math.sqrt((tr * tr) / 4 - det);
		const l2 = tr / 2 - Math.sqrt((tr * tr) / 4 - det);
		const angle = Math.abs(b) < 1e-12 ? (a >= d ? 0 : Math.PI / 2) : Math.atan2(l1 - a, b);
		const k = Math.sqrt(5.991);
		const pts = [];
		for (let i = 0; i <= 64; i++) {
			const t = (2 * Math.PI * i) / 64;
			const u = k * Math.sqrt(l1) * Math.cos(t);
			const v = k * Math.sqrt(l2) * Math.sin(t);
			const fwd = centre[0] + u * Math.cos(angle) - v * Math.sin(angle);
			const lat = centre[1] + u * Math.sin(angle) + v * Math.cos(angle);
			pts.push(`${i ? 'L' : 'M'}${L.px(lat)},${L.py(fwd)}`);
		}
		return pts.join(' ');
	}
</script>

<div class="figure">
	<svg viewBox="0 0 720 {H}" role="img" aria-label="Samples of a point's map position and its first-order 95% ellipse, for two heading uncertainties">
		<rect x="0" y="0" width="720" height={H} fill="var(--paper-raised)" />
		{#each data.cases as c, i (i)}
			{@const L = layout(panels[i])}
			<text x={panels[i].x0} y={top - 12} font-size="11" fill="var(--muted)">heading uncertain by {c.heading_deg}°: {Math.round(100 * c.inside)}% inside</text>
			<rect x={panels[i].x0} y={L.y0} width={panels[i].w} height={L.h} fill="none" stroke="var(--rule)" />
			{#each c.points as p, k (k)}
				<circle cx={L.px(p[1])} cy={L.py(p[0])} r="1.6" fill="var(--series-1)" fill-opacity="0.55" />
			{/each}
			<path d={ellipse(c.cov, [data.range, 0], L)} fill="none" stroke="var(--series-2)" stroke-width="2" />
			<text x={panels[i].x0 + panels[i].w} y={L.y0 + L.h + 14} font-size="10" text-anchor="end" fill="var(--muted)">
				{panels[i].box.lat[1] - panels[i].box.lat[0]} m across
			</text>
		{/each}
	</svg>
	{#if children}<div class="caption">{@render children()}</div>{/if}
</div>
