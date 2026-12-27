# Should the assistant still book Thursday?

A customer asks to move a demo to Thursday at 09:10. Ten minutes later they say “let’s hold off.” The second message syncs first. At 09:28 the older request arrives.

What should an assistant do at 09:35?

I gave three SQLite queries the same six synthetic events. **Each query picked a different answer.** You can [inspect every row](replay.py) or [read the full replay](results.txt).

| Rule | At 09:35 | What went wrong |
| --- | --- | --- |
| Most recently synced message | Thursday · b | A delayed sync brought back an old request. |
| Most recent message by send time | Tuesday · f | A 09:30 message appears in our export, but the assistant only received it at 09:40. |
| Latest message visible at decision time, ordered by send time | Hold · c | This is the last instruction the assistant could act on at 09:35. |

The second error is easy to introduce when you test an agent on a completed conversation. A historical replay needs to reconstruct what was visible at the time. Otherwise a system can get credit for reading the future.

```sql
SELECT action, id
FROM events
WHERE deal = 7 AND topic = 'demo'
  AND available <= :decision_time
  AND happened <= :decision_time
ORDER BY happened DESC
LIMIT 1;
```

I checked the proposed action **and which message justified it**. At 09:01 and 09:40 the answer is Tuesday both times. The original message would be a stale citation the second time around.

## Reproduce with Python 3.10+

```sh
python replay.py
python -m unittest -v replay
```

The queries match 6, 5 and 8 of the 8 hand-labelled decisions respectively. The tests also check the third query across all 720 insertion orders of the six rows. Those are permutations of one fixture. Counting them as 720 customer conversations would be misleading.

I supplied the message meaning, deal, topic and both timestamps. Every message in scope is a full replacement from the same authority, timestamps are distinct, and “hold” stays in the history. Partial edits, conflicting authors and clock ties need explicit rules. No model, production CRM or Weave benchmark is involved.

**Follow-up.** [Which response was faster?](streaming.md) A streaming assistant can show the first token sooner and still take longer to give the user a supported answer.
