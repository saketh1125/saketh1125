# Two ways a plausible answer can fail

I use these as small test cases when thinking about what a coding agent should be able to prove. Both examples run locally. I wrote the programs and selected the inputs. These are checks of expected behavior, with no model calls or product performance claims.

## The same API call on two versions

Try trimming a string, setting a default of `" tea "` and parsing an undefined input. [The JavaScript](versions.mjs) is the same on both versions. Zod 3 gives you `"tea"`. Zod 4 gives you `" tea "`, spaces included.

The [Zod migration guide](https://zod.dev/v4/changelog) explains the difference. In version 4 a default can skip the transformation. The test also checks that `.prefault()` preserves the earlier behavior here.

| Handpicked case | Zod 3.25.76 | Zod 4.1.12 |
| --- | --- | --- |
| Trim a default | `"tea"` | `" tea "` |
| Omit an optional field with a default | `{}` | `{"page":1}` |
| Supply only one key from a two-key enum record | Accepted | Rejected |
| Pass 2⁵³ to an integer validator | Accepted | Rejected |
| Pass 42 to the same validator | Accepted | Accepted |
| Give the trimmer an explicit string | `"milk"` | `"milk"` |

I picked four documented changes and two controls. I’d give an agent the same code and change only the installed version. Can it predict the exact output and show which line of documentation supports it? The controls catch an agent that assumes every upgrade must change the answer.

## The SQL ran and returned two rows. Which two?

In [this synthetic orders table](migration.mjs), orders 1 and 3 are ready to ship. A query using `status` gets them right. Then I rename the field to `shipping_status` and reuse `status` for billing.

| Schema | What the original SQL does |
| --- | --- |
| Initial | Returns 1 and 3 |
| Rename only | Fails with PostgreSQL error 42703, undefined column |
| Reuse the name for billing | Returns 2 and 3 |

On the last schema, both the stale and correct queries run. Both return two rows. One would ship the wrong order. A useful test needs to compare the **identities** of the rows. I’d also ask the agent to point to the migration that changed the meaning of the field.

## Reproduce

I used Node.js 24 and an in-memory PostgreSQL database via [PGlite](https://pglite.dev/). The install downloads the pinned packages. The tests then run offline, without a database account or credentials.

```sh
npm ci --ignore-scripts
npm test
```

## Follow-up · A citation can move without changing the source count

In a [public API example](https://serpapi.com/ai-overview), the opening paragraph and first three visible list items carry nine links to four sources. My first pass through the top-level blocks kept just three links. The rest belonged to the list items.

I then swapped one reference between two list items. Every source still appeared the right number of times. Each item even had the right number of citations. Only comparing each claim with its sources caught the swap.

Run [`python citations.py`](citations.py) with Python 3.10+. The script uses the visible reference indices and a deliberately broken conversion. It makes no API calls and says nothing about the provider’s own conversion.

[All research notes](../)
