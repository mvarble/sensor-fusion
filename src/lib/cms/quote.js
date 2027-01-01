// Quoting the book's code. A fenced block whose whole body is a reference in
// braces is replaced by those lines of a real file, highlighted, under a
// caption that names the file and links to it on GitHub:
//
//     ```python
//     {fusion/registration.py#kabsch}
//     ```
//
// The path is read in one of three ways:
//
// - `fusion/registration.py`: relative to the Python package's sources,
//   `code/src/`, which is what nearly every quotation names;
// - `/code/examples/icp.py`: relative to the repository's root;
// - `./notes.py`, `../x/y.py`: relative to the document.
//
// After the path comes either `#name`, the lines between the markers
//
//     # ANCHOR: name
//     ...
//     # ANCHOR_END: name
//
// (with `//` in place of `#` in other languages), or `:start..end`, lines
// numbered from 1 and inclusive, or nothing, the whole file. Marker lines are
// never quoted, so anchors may nest and overlap. A missing file or anchor fails
// the build: the text cannot quote code that is not there.
//
// The quotations become HTML in the remark phase, before mdsvex's own
// highlighter runs, so mdsvex never sees them as code. The highlighting itself
// is mesearch-markdown's, with its two themes.
import fs from 'node:fs';
import path from 'node:path';

import { highlight } from '@mvarble/mesearch-markdown';

const REFERENCE = /^\{([^{}\s#:]+)(?:#([\w-]+)|:(\d*)\.\.(\d*))?\}$/;
const MARKER = /^\s*(?:#|\/\/)\s*ANCHOR(_END)?:\s*([\w-]+)\s*$/;
const LANGS = { py: 'python', rs: 'rust', js: 'javascript', ts: 'typescript', toml: 'toml', yml: 'yaml' };

export function remarkQuoteCode({ root, codeRoot, repoUrl, branch = 'main' }) {
	return () => async (tree, vfile) => {
		const filename = vfile.filename;
		const quotes = [];
		(function walk(node) {
			for (const child of node.children ?? []) {
				if (child.type == 'code' && REFERENCE.test(child.value.trim())) quotes.push(child);
				else walk(child);
			}
		})(tree);
		await Promise.all(
			quotes.map(async (node) => {
				const ref = resolve(node.value.trim(), filename, root, codeRoot);
				const lang = node.lang || LANGS[path.extname(ref.file).slice(1)] || 'text';
				const html = await highlight(ref.code, lang, null, filename);
				const lines = ref.start == ref.end ? `line ${ref.start}` : `lines ${ref.start}–${ref.end}`;
				const what = `<code>${ref.repoPath}</code> <span class="lines">${lines}</span>`;
				const link = repoUrl
					? `<a href="${repoUrl}/blob/${branch}/${ref.repoPath}#L${ref.start}-L${ref.end}" rel="external">${what}</a>`
					: what;
				node.type = 'html';
				node.value = `<figure class="code-quote"><figcaption>${link}</figcaption>${html}</figure>`;
				delete node.lang;
				delete node.meta;
			}),
		);
	};
}

export function resolve(reference, filename, root, codeRoot) {
	const [, target, anchor, from, to] = REFERENCE.exec(reference);
	const where = filename ?? root;
	const file = target.startsWith('/')
		? path.join(root, target)
		: target.startsWith('.')
			? path.resolve(path.dirname(where), target)
			: path.join(codeRoot, target);
	if (!fs.existsSync(file)) throw new Error(`${where}: ${reference} names no file (${file}).`);
	const lines = fs.readFileSync(file, 'utf8').replace(/\n$/, '').split('\n');

	let start = 1;
	let end = lines.length;
	if (anchor) {
		start = lines.findIndex((line) => MARKER.exec(line)?.[1] === undefined && MARKER.exec(line)?.[2] === anchor) + 2;
		end = lines.findIndex((line, i) => i >= start - 1 && MARKER.exec(line)?.[1] && MARKER.exec(line)?.[2] === anchor);
		if (start < 2 || end < 0) throw new Error(`${where}: ${reference}: no anchor \`${anchor}\` in ${target}.`);
	} else if (from !== undefined) {
		start = from ? Number(from) : 1;
		end = to ? Number(to) : lines.length;
	}
	if (start < 1 || end > lines.length || start > end) {
		throw new Error(`${where}: ${reference}: lines ${start}..${end} are outside ${target}.`);
	}

	const excerpt = lines.slice(start - 1, end).filter((line) => !MARKER.test(line));
	return {
		file,
		repoPath: path.relative(root, file).split(path.sep).join('/'),
		code: dedent(trimBlank(excerpt)).join('\n'),
		start,
		end,
	};
}

function trimBlank(lines) {
	let a = 0;
	let b = lines.length;
	while (a < b && !lines[a].trim()) a += 1;
	while (b > a && !lines[b - 1].trim()) b -= 1;
	return lines.slice(a, b);
}

function dedent(lines) {
	const indents = lines.filter((line) => line.trim()).map((line) => /^ */.exec(line)[0].length);
	const indent = Math.min(...indents);
	return Number.isFinite(indent) && indent > 0 ? lines.map((line) => line.slice(indent)) : lines;
}
