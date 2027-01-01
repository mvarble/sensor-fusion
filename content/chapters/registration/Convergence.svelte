<!--
    The error of each registration method against its iteration count, on a
    logarithmic scale, from the same initial guess on the same pair of scans.
    The data come from `code/examples/registration.py`.
-->
<script>
	import data from '$data/registration/convergence.json';

	let { children } = $props();

	let which = $state('translation');
	const names = Object.keys(data);
	const unit = { translation: 'translation error (m)', rotation: 'rotation error (degrees)' };

	const W = 720;
	const H = 300;
	const pad = { l: 52, r: 120, t: 14, b: 34 };
	let n = $derived(Math.max(...names.map((k) => data[k][which].length)));
	let lo = $derived(Math.floor(Math.log10(Math.max(1e-4, Math.min(...names.flatMap((k) => data[k][which]))))));
	let hi = $derived(Math.ceil(Math.log10(Math.max(...names.flatMap((k) => data[k][which])))));
	let sx = $derived((k) => pad.l + (k / Math.max(1, n - 1)) * (W - pad.l - pad.r));
	let sy = $derived((v) => pad.t + ((hi - Math.log10(Math.max(v, 10 ** lo))) / (hi - lo)) * (H - pad.t - pad.b));
	let decades = $derived(Array.from({ length: hi - lo + 1 }, (_, i) => lo + i));
	const path = (values) => values.map((v, k) => `${k ? 'L' : 'M'}${sx(k)},${sy(v)}`).join(' ');
</script>

<div class="figure">
	<svg viewBox="0 0 {W} {H}" role="img" aria-label="Registration error against iteration for four methods">
		<rect x="0" y="0" width={W} height={H} fill="var(--paper-raised)" />
		{#each decades as d (d)}
			<line x1={pad.l} x2={W - pad.r} y1={sy(10 ** d)} y2={sy(10 ** d)} stroke="var(--rule)" stroke-width="0.6" />
			<text x={pad.l - 6} y={sy(10 ** d) + 3} font-size="10" text-anchor="end" fill="var(--muted)">10{#if d != 1}<tspan dy="-5" font-size="8">{d}</tspan>{/if}</text>
		{/each}
		{#each [0, 10, 20, 30, 40, 50, 60].filter((k) => k < n) as k (k)}
			<text x={sx(k)} y={H - pad.b + 14} font-size="10" text-anchor="middle" fill="var(--muted)">{k}</text>
		{/each}
		<text x={(pad.l + W - pad.r) / 2} y={H - 6} font-size="11" text-anchor="middle" fill="var(--muted)">iteration</text>
		<text x={pad.l + 4} y={pad.t + 12} font-size="11" fill="var(--muted)">{unit[which]}</text>
		{#each names as name, i (name)}
			{@const values = data[name][which]}
			<path d={path(values)} fill="none" stroke="var(--series-{i + 1})" stroke-width="2" />
			<line x1={W - pad.r + 12} x2={W - pad.r + 30} y1={pad.t + 14 + 18 * i} y2={pad.t + 14 + 18 * i} stroke="var(--series-{i + 1})" stroke-width="2" />
			<text x={W - pad.r + 34} y={pad.t + 18 + 18 * i} font-size="11" fill="var(--muted)">{name}</text>
		{/each}
	</svg>
	<div class="controls">
		<label><input type="radio" bind:group={which} value="translation" /> translation</label>
		<label><input type="radio" bind:group={which} value="rotation" /> rotation</label>
	</div>
	{#if children}<div class="caption">{@render children()}</div>{/if}
</div>
