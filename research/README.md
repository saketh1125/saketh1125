# Research notes

[Saketh Decharaju](https://saketh-decharaju.pages.dev/) · [GitHub](https://github.com/saketh1125) · [Weave](https://weave-beta.pages.dev/)

I study how much of a codebase an AI agent needs to see to answer a question correctly. I keep two scores separate. Did the agent see the right lines? Did it use them to get the answer right?

## 1 January 2027 · [Weave on unfamiliar TypeScript repositories](weave-evaluations.md)

The primary model answered 36 of 36 questions correctly with 69.3% fewer tokens. I also measured source coverage, answer quality and combined model usage on a separate 48-question panel.

## 28 December 2026 · [Two correct lookups gave me a nine-second timeout that never existed](snapshot-replay/)

Every version allowed six seconds. Combining values from different versions produced an impossible total in five of ten synthetic schedules. I tried two ways to keep the answer consistent in LanceDB. [Run the replay](snapshot-replay/replay.py) or [read all ten results](snapshot-replay/run.txt).

## 27 December 2026 · [Two messages sent. One customer still waiting.](retry-window/)

Two orders needed the same confirmation. I tried two ways to decide when to retry a message. Both passed 9 of 16 cases. Checking the text alone left a customer waiting in four cases. Checking the order ID never missed a customer, though some got duplicates. [Replay the cases](retry-window/run.py) or [check the counts](retry-window/verify.py).

## 27 December 2026 · [Nine clean merges. Three wrong reports.](merge-check/)

I built six branches of a ticketing app and tried all nine pairs of ticket changes and reporting rules. Git merged them cleanly. The existing tests passed. A small checker found three failures, two of which needed a sequence of actions to reproduce. [Replay the experiment](merge-check/#reproduce-locally).

## 27 December 2026 · [Three callers behind a zero](caller-coverage/)

I changed a pricing function. Three outputs moved, but GitNexus reported zero callers. I traced it to a default export and [opened a fix](https://github.com/abhigyanpatwari/GitNexus/pull/4842). The [six-case replay](caller-coverage/check.mjs) checks which callers appear, how many calls away they are and whether an unrelated function with the same name gets pulled in.

## 27 December 2026 · [A new issue can still touch a familiar file](patch-overlap/)

I compared the file paths in 500 SWE-bench Verified reference fixes. **320 touched a file that another fix touched too.** I tried two ways to set aside 100 issues. One shared paths with the other group on 59 issues. The other shared none, but the repository mix changed. [Check the numbers](patch-overlap/results.txt) or [reproduce the analysis](patch-overlap/#reproduce).

## 27 December 2026 · [Should the assistant still book Thursday?](as-of/)

At 09:35, three queries on the same six messages suggest Tuesday, Thursday and “hold.” One query reads a message from the future. Another revives a cancelled plan. [Replay eight decisions in SQLite](as-of/replay.py) and check which message supports each answer.

## 27 December 2026 · [Six perfectly valid top tens](recall-ties/)

Four documents tied for two spots in a synthetic search. Six equally valid pages scored between 80% and 100% against one reference set. [Run the exhaustive check](recall-ties/check.py) to see why an extra tied document must never hide a missing closer one.

## 27 December 2026 · [Two ways a plausible answer can fail](answer-checks/)

I ran the same six inputs on two versions of Zod. Four changed behavior, including a default value that suddenly kept its spaces. In a separate PostgreSQL example, a stale query returned the right number of rows and the wrong order IDs. [Run both checks](answer-checks/#reproduce).

## 27 December 2026 · [The right page, the wrong 128 words](evidence-windows/)

I took six job descriptions where a passage allowed remote work from India. Showing the first 128 words preserved that passage in none of the six. A 64-word excerpt around the first mention of “remote” kept it in all six.

This is a small, independent test of how much evidence survives in a snippet. I used word positions and manual labels. No model or Weave runs went into this result. [Run the replay](evidence-windows/#run-locally) or [see every comparison](evidence-windows/results.txt).

## 27 December 2026 · Weave and coding agents

Across my studies I’ve tested **323 distinct questions across 41 JavaScript and TypeScript repositories**. The first count covered 307 questions. Two more sets of eight brought the total to 323. The two comparisons below use different baselines, so each percentage belongs to its own set of questions.

| Test | Setup | Fully correct answers | Total client tokens |
| --- | --- | ---: | ---: |
| 40 TypeScript questions | Earlier Weave | 30/40 | 2,067,216 |
| Same 40 questions | Revised Weave | **34/40** | **1,291,926 (37.5% fewer)** |
| 16 questions across four TypeScript repositories | Agent’s usual tools, recorded run | 15/16 | 587,964 |
| Same 16 questions | Revised Weave | **16/16** | **419,559 (28.6% fewer)** |

I counted an answer as fully correct when it included all three expected facts. On the 40 questions the agent made 49 model requests with the revised version, down from 77. Total client tokens include cached input, uncached input and output. They measure how much text the client processed. The dollar cost depends on how a provider charges for each kind of token.

### Did one repository account for the whole improvement?

Total token use fell in all four repositories. On neverthrow, the agent got every question right and used 58.2% fewer tokens. The biggest gain in correct answers came on fast-glob, where token use changed the least.

| Repository | Fully correct out of 10 | Model requests | Total client tokens | Reduction |
| --- | ---: | ---: | ---: | ---: |
| neverthrow | 9 → 10 | 23 → 10 | 600,556 → 251,070 | 58.2% |
| superstruct | 7 → 8 | 21 → 10 | 575,613 → 260,759 | 54.7% |
| typedi | 9 → 9 | 15 → 12 | 414,640 → 323,397 | 22.0% |
| fast-glob | 5 → 7 | 18 → 17 | 476,407 → 456,700 | 4.1% |

Each row compares the earlier and revised versions of Weave on the same ten questions. The model and settings stayed fixed. The build and run order changed. Across the 20 turns of two questions each, 18 used fewer tokens. This was a development replay.

I also divided total tokens across all attempts by the number of fully correct answers. That went from about 68,907 to 37,998 tokens per correct answer, a **44.9% reduction**. Cached input accounts for the drop in total tokens. The change in a bill depends on the provider’s rates. [Check the aggregate counts](Weave-40.csv).

### How long does it take to index the same code again?

The first build across six repositories took 841.15 seconds for 1,301 files. Reusing cached data brought the rebuild to 19.39 seconds, **97.7% less time**. A second rebuild took 20.02 seconds.

### Does the index still find the right code after a fix?

Tinyspy changed a helper. Five calls to it lived in a file that hadn’t changed at all. I wanted to see which version of the helper Weave would find from those calls.

I updated an existing index across one real change in each of three TypeScript projects. I also built a fresh index at each new revision. **All 19 calls I checked led to the updated code.** The indexed text and vectors matched the fresh builds across all 1,112 active code chunks.

| Change | Distinct embedding inputs reused | Calls pointing to current code | Matching chunks |
| --- | ---: | ---: | ---: |
| [Colord · color mixing](https://github.com/omgovich/colord/commit/77e6640c7ced97792838ca9d522cf69f4d6bfc18) | 689 of 700 (98.4%) | 1 of 1 | 704 |
| [Tinyspy · property definition](https://github.com/tinylibs/tinyspy/commit/0372bfb952fe761742f1b96165c3b6a25d499588) | 205 of 213 (96.2%) | 9 of 9 | 236 |
| [Pathe · path normalization](https://github.com/unjs/pathe/commit/a8b484075fed602ac68080e93f253cf0bf30e239) | 162 of 168 (96.4%) | 9 of 9 | 172 |

The percentages count how often Weave could reuse an existing embedding for a distinct input. I picked calls that kept their destinations while the underlying functions changed. This checks index freshness on those three revisions. Answer quality, token use and elapsed time need separate tests.

[More experiments](https://saketh-decharaju.pages.dev/#research) · [Earlier eight-question study (PDF)](https://saketh-decharaju.pages.dev/Weave_Evidence.pdf)
