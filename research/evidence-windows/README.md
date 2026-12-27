# The right page, the wrong 128 words

Saketh Decharaju · 27 December 2026 · [GitHub](https://github.com/saketh1125)

I found an [Exa engineering role](https://jobs.ashbyhq.com/exa/8dc40d41-c1f3-4796-aed7-b614bcef1d72) with Singapore in its location field. The description also allows remote work from India and Australia. The first mention of that exception starts at word 183.

That gave me a concrete retrieval question. **Once an agent has the right page, which words does it need to see?**

## What I measured

I checked the public descriptions of 374 jobs on four Ashby boards on 27 December 2026. The counts were [Exa](https://jobs.ashbyhq.com/exa) 68, [ClickHouse](https://jobs.ashbyhq.com/clickhouse) 228, [ElevenLabs](https://jobs.ashbyhq.com/ElevenLabs) 66 and [Certa](https://jobs.ashbyhq.com/certa) 12.

Eleven descriptions contained both “India” and a form of “remote.” I marked six where a passage explicitly allows remote work from India or a region including it. The other five had no annotated passage. For example, a company can describe its culture as remote-friendly and mention India in another context. Those five are outside the retention score. They are not evidence that a position excludes India.

I then tried five ways of selecting a single excerpt. The score counts a hit if one entire marked passage fits. If two passages qualify on the same page, the page still counts once.

| Words shown per page | Opening | Ending | First “India” | First “remote” | Closest pair of terms |
|---:|---:|---:|---:|---:|---:|
| 32 | 0/6 | 0/6 | 3/6 | 4/6 | 5/6 |
| 64 | 0/6 | 0/6 | 4/6 | 6/6 | 6/6 |
| 128 | 0/6 | 4/6 | 4/6 | 6/6 | 6/6 |
| 256 | 1/6 | 4/6 | 4/6 | 6/6 | 6/6 |
| 512 | 2/6 | 6/6 | 5/6 | 6/6 | 6/6 |

**A 64-word excerpt centered on the first mention of “remote” preserved the relevant clause in all six examples. The opening 128 words missed it in all six.** At 64 words the simpler keyword rule tied the closest-pair rule. I would use the simpler one here.

## Inspect the six examples

The ranges below use ordinary one-based word numbers. The JSON uses zero-based positions with the end excluded. A clause can establish location eligibility while omitting another requirement such as travel. Always check the whole posting before applying.

| Posting | Where the evidence sits | What to check |
|---|---:|---|
| [Exa · Forward Deployed Engineer, APJ](https://jobs.ashbyhq.com/exa/8dc40d41-c1f3-4796-aed7-b614bcef1d72) | 183–187 or 685–696 | Singapore in metadata, India and Australia in the description |
| [Exa · Solutions Architect](https://jobs.ashbyhq.com/exa/89efced9-7799-459b-997c-a8a3df5780c4) | 649–655 | Eligibility appears near the end |
| [ClickHouse · Senior Forward-Deployed Engineer](https://jobs.ashbyhq.com/clickhouse/c3a55a5b-479c-409c-b5c5-8e0eec6b25f2) | 500–505 | The first India mention describes customers |
| [ElevenLabs · Deployment Strategist Lead](https://jobs.ashbyhq.com/ElevenLabs/6b5a902d-49ea-4fa9-ab67-d6e88c361695) | 904–916 | Country eligibility and a city preference coexist |
| [ElevenLabs · Full-Stack Engineer](https://jobs.ashbyhq.com/ElevenLabs/3abf96ca-2937-4290-9d23-5208aece08b2) | 647–673 | The annotation includes required European hours |
| [Certa · Backend Engineer](https://jobs.ashbyhq.com/certa/7045409d-3a8f-493f-b76f-113b849db8a4) | 562–573 | The first remote mention concerns equipment. Preserve the US hours requirement. |

## Run locally

Python 3.10 or later. No account, model, network or extra packages are needed for the replay.

```sh
python measure.py
python -m unittest -v
```

[positions.json](positions.json) records word counts, term positions, manual labels, source links and hashes of whitespace-normalized descriptions. The replay uses positions only. The boards change over time. To check positions against the live public feeds, run `python extract.py` with curl installed. Changed pages are reported separately to keep old labels from being applied to new wording. The check also accepts a folder of original Ashby JSON exports. See [results.txt](results.txt) for the saved output.

## What this establishes

This is a small, exploratory example selected after noticing a mismatch. The score measures passage retention on six selected positives. It cannot tell us how often an agent answers correctly, whether it rejects unsupported claims, or whether a search product performs well overall. Window length is measured in whitespace-separated words. The selector reads positions from the full document. I made no model calls and measured no model token savings.

The next test I’d run is on library upgrades. Keep the page and API name fixed, change the version constraint, and check whether the code the agent writes still passes the correct version’s tests. That would connect passage selection to a working outcome.
