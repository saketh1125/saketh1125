# Three callers behind a zero

I added one unit to a price. The cart total went from 70 to 71. A daily report went from 40 to 41. A weekly report went from 280 to 287. Shipping stayed at 20.

In this small example, GitNexus reported **zero callers** of the function I had just changed. Changing one line in the middle file made all three show up.

```js
import { total as price } from './total.js'
export default price
```

For the comparison I replaced the last line with `export { price as default }`. The two forms give the same results here because the function binding stays fixed. The first exports a value when the statement runs. The second exports a live binding. They can differ if the original binding changes.

## What I measured

I ran each program in Node before and after the one-unit edit. I checked GitNexus's prediction on the original code against the callers I knew from the fixture. Each match needed the right file, function, relationship and depth.

| Import path | Original | With my patch |
| --- | ---: | ---: |
| JavaScript, default expression | 0/3 | 3/3 |
| JavaScript, explicit clause | 3/3 | 3/3 |
| Native ESM with arrow functions, default expression | 0/3 | 3/3 |
| Native ESM with arrow functions, explicit clause | 3/3 | 3/3 |
| TypeScript, default expression | 0/3 | 3/3 |
| TypeScript, explicit clause | 3/3 | 3/3 |

The cart and daily report call the pricing function directly. The weekly report calls the daily one. Shipping uses a different function also named `total`. It never appeared in the results.

GitNexus already recorded the local name of a default export. When the name came from an import, there was no local function declaration to mark. [My change](https://github.com/abhigyanpatwari/GitNexus/pull/4842) gives the existing import resolver the public name too.

## Reproduce

Use Node 24 with Git available. The first command checks the outputs only. The second also builds six temporary indexes with a local GitNexus CLI. Pass an absolute path to a built CLI, and run once for each revision.

```sh
node check.mjs
node check.mjs /absolute/path/to/gitnexus/dist/cli/index.js
```

The script prints one JSON object per case. It exits with status 1 on any mismatch, so that is the expected status for the original revision. It creates disposable Git repositories and isolates the registry under the temporary directory.

- [Original source](https://github.com/abhigyanpatwari/GitNexus/commit/05f677d5bf9b8f4f60e5853ef3497102d583e08f) · [original observations](before.jsonl)
- [Patch revision](https://github.com/saketh1125/GitNexus/commit/b284e4fd80b996b4e04951e98728b1f45bb0ab17) · [patched observations](after.jsonl)

I ran this on Windows with Node 24.11.0. The TypeScript fixture uses JavaScript-compatible syntax. These are six variations on one constructed example. Changed outputs establish an effect for these inputs only. A caller can still depend on a function when its output stays the same.

The question came from the [limits section of Akon Labs’ DeepSWE write-up](https://www.akonlabs.com/benchmarks). This is an independent regression test. It does not measure performance on DeepSWE or on production repositories.
