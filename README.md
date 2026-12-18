[![Saketh Decharaju · Applied AI engineer working on developer tools and coding agent research](assets/masthead.png)](https://saketh-decharaju.pages.dev/)

[Portfolio](https://saketh-decharaju.pages.dev/) · [Research](https://saketh-decharaju.pages.dev/#research) · [Résumé](https://saketh-decharaju.pages.dev/Saketh_Decharaju_Resume.pdf) · [Email](mailto:saketh1125pu@gmail.com)

I build tools that help developers and AI agents understand unfamiliar code. I’m finishing my B.Tech in Computer Science and Engineering (AI & ML) in Hyderabad, India, and I’m **open to remote AI internships**.

## How much code does an agent need to read?

I built [Weave](https://weave-beta.pages.dev/) for Windows. It indexes a repository locally, answers questions with file and line references, and lets coding agents request source context through MCP.

A search can find the right file and still miss the line that changes the answer. I measure both the tokens an agent spends and the evidence it brings back.

| What I tested | What I measured |
| --- | --- |
| Three targeted lookups in one repository, each repeated three times | My prototype used **63.27% fewer total tokens** than native tools. All nine answers passed fact and citation checks. |
| Eight questions in two rounds with the tool order reversed | Weave covered **48 of 48 expected facts** and used **20.9% fewer uncached input and output tokens combined** across all 16 pairs. |
| Two historical retrieval sets of 12 questions each | Weave returned every required source reference for **12 of 12 questions on each set**. |

[Try the Windows beta](https://github.com/saketh1125/weave-downloads) · [Compare both rounds](https://saketh-decharaju.pages.dev/#research) · [Download the study](https://saketh-decharaju.pages.dev/Weave_Evidence.pdf)

## Projects you can inspect

- **[Argus](https://github.com/saketh1125/Argus)** · Follow a candidate patch through a seven-stage Go pipeline. The bundled example shows how a proposed fix gets held back when it cannot be verified.
- **[PramanaGST](https://github.com/saketh1125/PramanaGST)** · Trace an invoice mismatch through a graph of tax records and see the transactions behind a vendor risk score.
- **[Unfalter](https://github.com/saketh1125/unfalter)** · Compare CPU performance against a machine’s own history. I shipped desktop packages for Windows and Linux.
- **[LexCite](https://github.com/saketh1125/LexCite)** · See how a retrieval API handles a question when the documents support a related claim but leave the actual question unanswered.

## Open source

**[pytest-asyncio](https://github.com/pytest-dev/pytest-asyncio/pull/1606)** · Removed the pytest upper bound in a merged change shipped in [v1.4.1.post1](https://github.com/pytest-dev/pytest-asyncio/releases/tag/v1.4.1.post1).

**[SciPy XSF](https://github.com/scipy/xsf/pull/381)** · Proposed a fix for real-valued `lqmn` below −1, with 15 regression inputs.
