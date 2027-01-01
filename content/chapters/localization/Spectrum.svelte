<!--
    The eigenvalues of the point-to-plane information at one pose on the
    street and one in the tunnel, relative to the largest, on a logarithmic
    scale, with rotations measured in units of 10 m. The data come from
    `code/examples/localization.py`.
-->
<script>
	import data from '$data/localization/spectrum.json';

	let { children } = $props();

	const names = ['street', 'tunnel'];
	const W = 720;
	const H = 260;
	const pad = { l: 52, r: 16, t: 16, b: 40 };
	const lo = -5;
	const sy = (v) => pad.t + ((0 - Math.log10(Math.max(v, 10 ** lo))) / -lo) * (H - pad.t - pad.b);
	const group = (W - pad.l - pad.r) / 6;
	const bar = group / 3;
	const sx = (k, i) => pad.l + k * group + group / 2 + (i - 1) * bar;
</script>

<div class="figure">
	<svg viewBox="0 0 {W} {H}" role="img" aria-label="Eigenvalues of the registration information on a street and in a tunnel">
		<rect x="0" y="0" width={W} height={H} fill="var(--paper-raised)" />
		{#each [0, -1, -2, -3, -4, -5] as d (d)}
			<line x1={pad.l} x2={W - pad.r} y1={sy(10 ** d)} y2={sy(10 ** d)} stroke="var(--rule)" stroke-width="0.6" />
			<text x={pad.l - 6} y={sy(10 ** d) + 3} font-size="10" text-anchor="end" fill="var(--muted)">10{#if d != 1}<tspan dy="-5" font-size="8">{d}</tspan>{/if}</text>
		{/each}
		{#each names as name, i (name)}
			{#each data[name].eigenvalues as v, k (k)}
				<rect x={sx(k, i)} y={sy(v)} width={bar - 2} height={H - pad.b - sy(v)} fill="var(--series-{i + 1})" />
			{/each}
			<rect x={W - pad.r - 160 + 80 * i} y={H - 16} width="10" height="10" fill="var(--series-{i + 1})" />
			<text x={W - pad.r - 146 + 80 * i} y={H - 7} font-size="11" fill="var(--muted)">{name}</text>
		{/each}
		<text x={pad.l} y={H - 7} font-size="11" fill="var(--muted)">eigenvalues, smallest first, relative to the largest</text>
	</svg>
	{#if children}<div class="caption">{@render children()}</div>{/if}
</div>
