# Which response was faster?

Suppose a sales assistant streams its decision about [the 09:35 demo](README.md). The user sees a word after 90 ms, a suggestion to book Thursday at 290 ms, then a correction at 820 ms. A second assistant stays silent for 330 ms and shows the correct action and source together.

The second assistant took 240 ms longer to start. It gave the user a decision they could check **490 ms sooner**.

I made up the timings to test how a metric behaves. These are six hand-labelled streams for one question. They measure no system’s actual speed.

| Visible stream | First token | First supported decision | First supported decision that sticks |
| --- | ---: | ---: | ---: |
| Fast opening, later correction | 90 ms | 820 ms | 820 ms |
| Direct | 330 ms | 330 ms | 330 ms |
| Right action, citation arrives later | 110 ms | 700 ms | 700 ms |
| Right action, later withdrawn | 170 ms | 170 ms | None |
| Right action, wrong source | 160 ms | None | None |
| Right, wrong, right again | 200 ms | 200 ms | 500 ms |

## How I’d use this on a real trace

1. Record changes to what the user sees, timed from the same request start. Internal retrieval events don’t count as a visible source.
2. Choose one decision and label its acceptable supporting evidence independently. For this example the correct pair is “hold” and message c. The test assumes a single current decision, with each snapshot replacing the last.
3. On the completed trace, find the start of the final uninterrupted run of correct, supported snapshots. A withdrawn answer loses its timestamp. This score is retrospective. It cannot tell you in real time when to stop generating.

Four of the six streams finish with a supported decision. I’d report that fraction beside any latency summary. Dropping the other two silently makes a system that often fails look faster. I’d also track whether a wrong suggestion was ever visible, especially if the user could act before a correction.

## Run the check

```sh
python stream.py
python -m unittest -v replay stream
```

[The scorer](stream.py) checks the action and source together. The tests compare it with a separate check of every possible suffix, across all 511 yes/no sequences of length zero through eight. A system that accepts several equally good citations should label each acceptable pair before scoring.
