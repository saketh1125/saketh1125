# Both retry policies scored 9/16. One left customers waiting.

Two customers need the same reply, “Your replacement is on its way.” An agent sends a message and times out. Should it try again?

I compared two ways of checking the channel before retrying. One looked for the message text. The other looked for a confirmation tied to that particular order. Both passed nine of 16 cases. **The text check left a customer without a confirmation in four cases. The order check never did.** Its seven failures were duplicates.

The easiest failure to miss happened when the first message arrived twice and the second never arrived. Counting total messages gives the expected two. Checking each order gives the real result, two and zero.

## What I ran

[Run the model](run.py) · [Independent counts](verify.py) · [All 136 outcomes](results.jsonl)

I used a local SQLite table as the destination, with a separate connection for each worker. No external service received any messages. The question came from reading about [Rystic’s Slack simulator](https://www.rystic.ai/docs/simulators/slack). I designed the faults myself. These numbers describe this model only.

### Two orders, one worker

The worker handles the two orders in sequence. For each initial request, there are four possible outcomes. Acknowledged writes succeed. A timeout can happen before a write, after a visible write, or after a write that remains invisible to reads until recovery ends. A retry always completes. Four possibilities for each order give 16 pairs.

| Policy | Exactly one per order | Cases with a missing reply | Cases with duplicates |
| --- | ---: | ---: | ---: |
| Always retry on timeout | 4/16 | 0 | 12 |
| Check message text | 9/16 | 4 | 4 |
| Check the order and action | 9/16 | 0 | 7 |
| Destination enforces a unique key for the order and action | 16/16 | 0 | 0 |

An initial delayed write on the first order and a missed write on the second give the two-and-zero case above. It counts in both error columns.

### One order, two workers

After a timeout, both workers try to recover the same action. Each takes a read step and a decision step. I ran every ordering of those four steps that respects each worker’s own order. That gives six schedules for each of three timeout types.

| Policy | Exactly one confirmation |
| --- | ---: |
| Always retry | 0/18 |
| Check text | 8/18 |
| Check the order and action | 8/18 |
| Destination enforces a unique key | 18/18 |

When both workers read an empty history before either one writes, both can decide to send. The unique index works here because the destination itself enforces it atomically. A separate local record cannot guarantee that an external message was delivered. The model assumes one valid shipping confirmation per order, successful retries and no crashes during recovery.

### Reproduce

Use Python 3.10+ with SQLite. No third-party packages are required.

```sh
python run.py > fresh.jsonl
python verify.py fresh.jsonl
```

The verifier computes expected counts directly for every outcome, without calling the simulator. All cases have equal weight for coverage. The fractions are not estimates of real-world failure rates.
