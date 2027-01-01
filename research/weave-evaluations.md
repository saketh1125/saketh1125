# Weave · How much code does an agent need to read?

I tested whether a coding agent could answer questions about unfamiliar TypeScript repositories with less context. I compared the same primary model using its native tools and using Weave on matching repository revisions. These are my own evaluations of research builds. The Windows beta ships separately.

| Study | Repositories | Questions | Correct with native tools | Correct with Weave | Fewer primary-model tokens |
| --- | ---: | ---: | ---: | ---: | ---: |
| RC40 · three panels | 12 | 36 | 35 | **36** | **69.3%** |
| RC41 · two panels | 8 | 24 | 23 | **24** | **67.9%** |
| RC42 · first panel | 4 | 12 | 12 | **12** | **71.2%** |
| RC42 · expanded panel | 16 | 48 | 48 | **46** | **66.9%** |

I fixed the questions and reference facts before running each blind panel. Automated grading used anonymized answers. A correct answer needed both facts. Some builds share questions, so the rows should be read separately.

## Did the agent see the right lines?

In the first RC42 study, Weave supplied **64 of 64 reference lines**. The model answered all 12 questions in one request each. Native tools took 40 requests for the same 12 correct answers.

I repeated the comparison on 16 different repositories. Weave supplied every required line on 44 of 48 questions and the answers contained 94 of 96 correct facts. On the 16 questions about how tests behave, the model got **16/16 correct with 69.4% fewer tokens**, with all required lines available.

## What the token counts measure

| Expanded study · 48 questions | Native tools | Weave |
| --- | ---: | ---: |
| Primary-model tokens including cache hits | 2,728,138 | 902,715 |
| Uncached input plus output for that model | 121,863 | 29,031 |
| Primary-model requests | 154 | 52 |
| Tokens across all models | 2,728,138 | 3,398,615 |

The primary model used fewer tokens on every repository. A supporting model also processed evidence, so combined usage rose in this experiment. The percentages above measure the reduction for the model answering the question. Model prices and cache rates determine the bill.

[Weave](https://weave-beta.pages.dev/) · [More experiments](README.md) · [Portfolio](https://saketh-decharaju.pages.dev/#research)
