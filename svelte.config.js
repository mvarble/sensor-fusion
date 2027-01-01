import path from 'node:path';
import { fileURLToPath } from 'node:url';
import adapter from '@sveltejs/adapter-static';
import { markdownPreprocessors } from '@mvarble/mesearch-markdown';

import { getCms } from './src/lib/cms/instance.js';
import { rehypeDemoteHeadings, remarkSectionNumbers } from './src/lib/cms/remark.js';
import { remarkQuoteCode } from './src/lib/cms/quote.js';
import site from './site.config.js';

const cms = getCms();
const root = path.dirname(fileURLToPath(import.meta.url));
const quoteCode = remarkQuoteCode({ root, codeRoot: path.join(root, 'code/src'), repoUrl: site.repo });

export default {
	extensions: ['.svelte', '.svx', '.md'],
	preprocess: markdownPreprocessors({
		remarkPlugins: [quoteCode, cms.remark, remarkSectionNumbers(getCms)],
		rehypePlugins: [rehypeDemoteHeadings],
		katex: { macros: cms.macrosFor, label: 'book' },
		mathBox: { liftTags: true },
	}),
	kit: {
		adapter: adapter({ pages: 'build', assets: 'build', strict: true }),
		paths: { base: site.base },
		// `$data` holds what the programs in `code/examples` return (`npm run data`).
		alias: { $content: 'content', $site: 'site.config.js', $data: '.data' },
		prerender: {
			entries: ['*'],
			handleHttpError: 'warn',
			handleMissingId: 'warn',
		},
	},
};
