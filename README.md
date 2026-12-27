[![Saketh Decharaju · Independent AI researcher and developer](assets/masthead.png)](https://saketh-decharaju.pages.dev/)

[Portfolio](https://saketh-decharaju.pages.dev/) · [Research](https://saketh-decharaju.pages.dev/#research) · [Résumé](https://saketh-decharaju.pages.dev/Saketh_Decharaju_Resume.pdf) · [Email](mailto:saketh1125pu@gmail.com)

I’m Saketh, a final-year computer science student in Hyderabad. I build tools for developers and I’m **open to remote AI internships**.

## How much code does an agent need to read?

A coding agent can find the right file and still miss the test that explains a bug. I built [Weave](https://weave-beta.pages.dev/) to help agents find those lines. It runs on Windows, indexes code locally and works with agents through MCP.

My research spans **307 questions across 41 JavaScript and TypeScript repositories**. Here are two experiments where I checked what the agent got right alongside how many tokens it used.

| What I compared | What changed |
| --- | --- |
| Two versions of Weave on the same 40 TypeScript questions | The agent gave **34 fully correct answers, up from 30**, and used **37.5% fewer tokens** with the revised version. |
| Weave and the agent’s usual tools on 16 questions across four repositories | With Weave the agent answered **all 16 correctly** and used **28.6% fewer tokens**. |

[Research notes](https://github.com/saketh1125/saketh1125/tree/main/research) · [Try Weave](https://github.com/saketh1125/weave-downloads) · [Earlier MCP study](https://saketh-decharaju.pages.dev/Weave_Evidence.pdf)

**[A retrieval experiment you can run](https://github.com/saketh1125/saketh1125/tree/main/research/evidence-windows)** · I found a job listed in Singapore that also allowed remote work from India. I checked how often the snippet you show an agent keeps the sentence that matters. The replay runs offline with Python.

## Open source

**[Qdrant](https://github.com/qdrant/qdrant-client/pull/1811)** · My patch to the local Python client converts just the ten vectors on the requested page. On a synthetic test with 1,000 vectors, median query time fell from 66.00 to 32.03 ms. [A maintainer reproduced the conversion counts.](https://github.com/qdrant/qdrant-client/pull/1811#issuecomment-7892090283)

**[Antfly](https://github.com/antflydb/antfly/pull/2218)** · I removed repeated work from an offline retrieval benchmark. On 408 synthetic queries, the filtered audit produced the same report in 229 ms instead of 615 ms at the median.

**[Mem0](https://github.com/mem0ai/memory-benchmarks/pull/32)** · I found that a saved top-10 score could make the benchmark skip a top-50 check. My patch filled exactly the 250 gaps I created in a replay and matched all 500 recorded scores.

**[pytest-asyncio](https://github.com/pytest-dev/pytest-asyncio/pull/1606)** · Removed the pytest upper bound in a merged change shipped in [v1.4.1.post1](https://github.com/pytest-dev/pytest-asyncio/releases/tag/v1.4.1.post1).

**[SciPy XSF](https://github.com/scipy/xsf/pull/381)** · Proposed a fix for real-valued `lqmn` below −1, with 15 regression inputs.

## Projects you can inspect

- **[Argus](https://github.com/saketh1125/Argus)** · Follow a candidate patch through a seven-stage Go pipeline. The bundled example shows how a proposed fix gets held back when it cannot be verified.
- **[PramanaGST](https://github.com/saketh1125/PramanaGST)** · Trace an invoice mismatch through a graph of tax records and see the transactions behind a vendor risk score.
- **[Unfalter](https://github.com/saketh1125/unfalter)** · Compare CPU performance against a machine’s own history. I shipped desktop packages for Windows and Linux.
- **[LexCite](https://github.com/saketh1125/LexCite)** · See how a retrieval API handles a question when the documents support a related claim but leave the actual question unanswered.
