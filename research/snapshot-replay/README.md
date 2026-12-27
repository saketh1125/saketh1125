# Two correct lookups gave me a nine-second timeout that never existed

I gave a mock coding agent a simple question. If every attempt times out, how many milliseconds can it spend waiting on requests? Assume one timeout per attempt and no backoff.

Every revision of the example allows **6,000 ms**. Both lookups found the intended file at rank one. In one run the agent read three attempts from the first version, refreshed its table handle, then read 3,000 ms per attempt from the third. It reported **9,000 ms**.

| Table version | Maximum attempts | Timeout per attempt | Total |
|---|---:|---:|---:|
| 1 | 3 | 2,000 ms | 6,000 ms |
| 2 · notes changed | 3 | 2,000 ms | 6,000 ms |
| 3 | 2 | 3,000 ms | 6,000 ms |
| 4 | 4 | 1,500 ms | 6,000 ms |

## What I ran

I took the snapshot idea in Chang She and Prashanth Rao's [When Agents Outgrow RAG](https://bauplanlabs.github.io/SAO-workshop/papers/87.pdf) and tried it on a two-step calculation. I used LanceDB Embedded locally. A writer replaces the complete three-row table in one commit between versions. Each run starts in its own table. The reader asks for the attempt count, the writer advances by zero or more commits, and then the reader asks for the timeout. I enumerated all ten start/end pairs where the end is at least as new as the start.

| Read policy | Impossible totals | What the answer describes |
|---|---:|---|
| Keep the first value and refresh before the second lookup | 5/10 | A mixture of versions |
| Pin the second read to the original version | 0/10 | The state at the first lookup |
| Read the first value again at the second version | 0/10 | The state at the second lookup |

The four runs without a write were controls. Going from version 1 to 2 was another useful control. A version changed, but neither piece of evidence did. A version mismatch alone would flag that harmless case too.

## The check I'd put in a trace

Record the table version with each retrieved value. When an answer combines values, decide which revision the question is about. For “what happened in this run?” keep the earlier snapshot. For “what happens now?” refresh and recheck the earlier dependency at the newer snapshot. The replay checks the individual values as well as the product. All four legitimate pairs have the same product, so a check on the total alone would miss a stale answer.

This is an application-level consistency test of the [documented read behavior](https://docs.lancedb.com/oss/v0-42-0/tables/consistency). I used fixed vectors to isolate version selection, synthetic TypeScript constants and arithmetic in Python. No language model, approximate index, concurrent timing assumptions or production error-rate estimate.

## Run it

With Python 3.12 and LanceDB 0.42.1 installed, run `python replay.py --json local.json`. The script uses a temporary local database. [Source](replay.py) · [Expected rows](results.json) · [Recorded output](run.txt)
