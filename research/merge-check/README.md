# Nine clean merges. Three wrong reports.

A ticket can be open or closed. One developer adds a way to pause it. Another writes a report that selects every ticket that isn't open.

Each change works on its own branch. Git merges them cleanly. All three tests pass. Then a paused ticket appears in the closed report.

I built a small experiment around that interaction. I created six branches off the same commit and paired each of three ticket changes with each of three reporting rules. Each trial uses a fresh two-parent Git merge. All nine passed the original tests.

## What the checker found

The contract is simple. Only tickets **currently closed** belong in the report. The checker starts with a new ticket, tries each action exposed by the merged module and checks the report after every distinct state. It keeps the shortest sequence that reaches each state.

| Ticket change | Anything except open | Has a close timestamp | Current status is closed |
| --- | --- | --- | --- |
| Pause an open ticket | Wrong after pause | Pass | Pass |
| Archive a closed ticket | Wrong after close → archive | Wrong after close → archive | Pass |
| Add a tag | Pass | Pass | Pass |

The timestamp rule looked fine until I archived a ticket. Archiving preserves when the ticket was closed, but changes its current status. Testing each new action just once on a fresh ticket would catch only one of the three failures.

[Checker](check.mjs) · [Branches and merge runner](replay.py) · [Observed inputs and outputs](results.jsonl) · [Separate model](verify.py)

## Reproduce locally

Use Python 3.10+, Git 2.38+ and Node 22+. No network access or third-party packages are required. On Windows, use Python's UTF-8 mode for redirected output if needed.

```sh
python replay.py > run.jsonl
python verify.py run.jsonl
```

The runner creates a disposable repository, runs the parent tests, checks both merge parents and runs the combined tests. It then calls the checker without giving it the expected failures. A separate Python model enumerates every sequence of zero to four actions across all nine pairs, 279 paths in total. It agrees on the reachable states and the shortest failing sequences.

These are deliberately constructed examples. The checker relies on a supplied business rule and pure transitions on a small finite state space. It checks single-ticket inputs and stops with an error after 64 distinct states. This gives no estimate of how often real coding agents make these mistakes.

I built this after reading about [Acyclic Labs' parallel agents](https://acyclic.dev/agents). I ran the examples locally with Git and Node. I haven't evaluated Acyclic's product.
