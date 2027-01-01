[![Saketh Decharaju · Independent AI researcher and developer](assets/masthead.png)](https://saketh-decharaju.pages.dev/)

[Portfolio](https://saketh-decharaju.pages.dev/) · [Research](https://saketh-decharaju.pages.dev/#research) · [Résumé](https://saketh-decharaju.pages.dev/Saketh_Decharaju_Resume.pdf) · [Email](mailto:saketh1125pu@gmail.com)

I’m Saketh, an **independent AI researcher** in Hyderabad. I study code retrieval and language model evaluation. I built [Weave](https://weave-beta.pages.dev/) to test how much code an agent needs to read before it can answer correctly.

## Weave · Blind evaluations

On **36 questions across 12 unfamiliar TypeScript repositories**, the primary model answered **36/36 correctly with 69.3% fewer tokens**. The same model using native tools got 35/36 right.

| What I measured | What I found |
| --- | --- |
| Source coverage across four repositories | Weave supplied **all 64 required lines**. The model answered all 12 questions correctly in 12 requests, down from 40, with **71.2% fewer primary-model tokens**. |
| Transfer to 16 other repositories | The primary model used **66.9% fewer tokens** and answered **46/48** correctly, including every cross-file and test question. |
| Indexing six repositories | Full indexing fell from **2,502 to 14.6 seconds**. In a separate cache test, rebuilding 1,301 unchanged files took **19.4 seconds**, down from 841. |

Token reductions compare the answering model with native tools. I track supporting models separately. [Read the comparisons and combined counts](research/weave-evaluations.md) · [Download Weave](https://github.com/saketh1125/weave-downloads)

**[SWE-bench Verified](research/patch-overlap/)** · I compared all 124,750 pairs of reference fixes. Of the 500 fixes, 320 touched a file shared with another fix. I tested how grouping related fixes changes a holdout.

**[A retrieval experiment you can run](https://github.com/saketh1125/saketh1125/tree/main/research/evidence-windows)** · I found a job listed in Singapore that also allowed remote work from India. I checked how often the snippet you show an agent keeps the sentence that matters. The replay runs offline with Python.

## Open source

**Merged** · [e2e #4345](https://github.com/e2e-inc/e2e/pull/4345) fixed language detection when a form field hides a browser method. I verified the fix in six paired Chromium runs. [Reemoat #23](https://github.com/rends-east/reemoat/pull/23) fixed Windows paths and line endings. [pytest-asyncio #1606](https://github.com/pytest-dev/pytest-asyncio/pull/1606) removed the pytest version ceiling and shipped in [v1.4.1.post1](https://github.com/pytest-dev/pytest-asyncio/releases/tag/v1.4.1.post1).

**[GitNexus #4842](https://github.com/abhigyanpatwari/GitNexus/pull/4842)** · I restored missing caller links for imported identifiers exported as defaults. The maintainer verified the fix and included it in a development branch.

### Selected proposals

**[Openbenchmarks](https://github.com/openbenchmarks-labs/OB-Code-WebSearch/pull/100)** · I isolated a no-search baseline from provider rankings and checked all 4,096 outcomes on a synthetic two-provider leaderboard.

**[Qdrant](https://github.com/qdrant/qdrant-client/pull/1811)** · My patch to the local Python client converts just the ten vectors on the requested page. On a synthetic test with 1,000 vectors, median query time fell from 66.00 to 32.03 ms. [A maintainer reproduced the conversion counts.](https://github.com/qdrant/qdrant-client/pull/1811#issuecomment-7892090283)

**[Antfly](https://github.com/antflydb/antfly/pull/2218)** · I removed repeated work from an offline retrieval benchmark. On 408 synthetic queries, the filtered audit produced the same report in 229 ms instead of 615 ms at the median.

**[Mem0](https://github.com/mem0ai/memory-benchmarks/pull/32)** · I found that a saved top-10 score could make the benchmark skip a top-50 check. My patch filled exactly the 250 gaps I created in a replay and matched all 500 recorded scores.

## Projects you can inspect

- **[Argus](https://github.com/saketh1125/Argus)** · Follow a candidate patch through a seven-stage Go pipeline. The bundled example shows how a proposed fix gets held back when it cannot be verified.
- **[PramanaGST](https://github.com/saketh1125/PramanaGST)** · Trace an invoice mismatch through a graph of tax records and see the transactions behind a vendor risk score.
- **[Unfalter](https://github.com/saketh1125/unfalter)** · Compare CPU performance against a machine’s own history. I shipped desktop packages for Windows and Linux.
- **[LexCite](https://github.com/saketh1125/LexCite)** · See how a retrieval API handles a question when the documents support a related claim but leave the actual question unanswered.

I’m open to remote AI research and engineering internships. [Email me](mailto:saketh1125pu@gmail.com).
