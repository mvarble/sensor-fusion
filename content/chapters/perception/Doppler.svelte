<!--
    One radar scan: the range rate of each detection against its azimuth,
    static detections and those of moving cars, with the curve of the true
    ego-velocity and the curves fitted by least squares and by RANSAC. The data
    come from `code/examples/perception.py`.
-->
<script>
	import data from '$data/perception/doppler.json';

	let { children } = $props();

	const W = 720;
	const H = 280;
	const pad = { l: 56, r: 190, t: 14, b: 40 };
	const ar = [-1.1, 1.1];
	const rr = [-22, 10];
	const sx = (a) => pad.l + ((a - ar[0]) / (ar[1] - ar[0])) * (W - pad.l - pad.r);
	const sy = (v) => pad.t + (1 - (v - rr[0]) / (rr[1] - rr[0])) * (H - pad.t - pad.b);
	const curve = (v) => {
		const pts = [];
		for (let i = 0; i <= 60; i++) {
			const a = ar[0] + ((ar[1] - ar[0]) * i) / 60;
			pts.push(`${i ? 'L' : 'M'}${sx(a)},${sy(-(v[0] * Math.cos(a) + v[1] * Math.sin(a)))}`);
		}
		return pts.join(' ');
	};
	const fits = [
		{ name: 'true ego-velocity', v: data.truth, colour: 'var(--ink)', dash: '2 3' },
		{ name: 'least squares', v: data.ls, colour: 'var(--series-3)', dash: undefined },
		{ name: 'RANSAC', v: data.ransac, colour: 'var(--series-1)', dash: undefined },
	];
	const deg = (a) => Math.round((a * 180) / Math.PI);
</script>

<div class="figure">
	<svg viewBox="0 0 {W} {H}" role="img" aria-label="Range rate against azimuth for one radar scan, with fitted ego-velocity curves">
		<rect x="0" y="0" width={W} height={H} fill="var(--paper-raised)" />
		{#each [-20, -10, 0, 10] as t (t)}
			<line x1={pad.l} x2={W - pad.r} y1={sy(t)} y2={sy(t)} stroke="var(--rule)" stroke-width="0.6" />
			<text x={pad.l - 6} y={sy(t) + 3} font-size="10" text-anchor="end" fill="var(--muted)">{t}</text>
		{/each}
		{#each [-1, -0.5, 0, 0.5, 1] as a (a)}
			<text x={sx(a)} y={H - pad.b + 14} font-size="10" text-anchor="middle" fill="var(--muted)">{deg(a)}°</text>
		{/each}
		<text x={(pad.l + W - pad.r) / 2} y={H - 6} font-size="11" text-anchor="middle" fill="var(--muted)">azimuth</text>
		<text x={pad.l + 4} y={pad.t + 12} font-size="11" fill="var(--muted)">range rate (m/s)</text>
		{#each fits as f, i (f.name)}
			<path d={curve(f.v)} fill="none" stroke={f.colour} stroke-width="1.8" stroke-dasharray={f.dash} />
			<line x1={W - pad.r + 12} x2={W - pad.r + 30} y1={pad.t + 54 + 20 * i} y2={pad.t + 54 + 20 * i} stroke={f.colour} stroke-width="1.8" stroke-dasharray={f.dash} />
			<text x={W - pad.r + 34} y={pad.t + 58 + 20 * i} font-size="11" fill="var(--muted)">{f.name}</text>
		{/each}
		{#each data.azimuth as a, k (k)}
			<circle cx={sx(a)} cy={sy(data.rate[k])} r="3" fill={data.moving[k] ? 'var(--series-2)' : 'var(--muted)'} fill-opacity="0.8" />
		{/each}
		<circle cx={W - pad.r + 21} cy={pad.t + 14} r="3" fill="var(--muted)" />
		<text x={W - pad.r + 34} y={pad.t + 18} font-size="11" fill="var(--muted)">static detection</text>
		<circle cx={W - pad.r + 21} cy={pad.t + 34} r="3" fill="var(--series-2)" />
		<text x={W - pad.r + 34} y={pad.t + 38} font-size="11" fill="var(--muted)">moving car</text>
	</svg>
	{#if children}<div class="caption">{@render children()}</div>{/if}
</div>
