# A new issue can still touch a familiar file

I wanted to know what “unseen” means when I test a coding agent. I looked at the 500 reference fixes in [SWE-bench Verified](https://huggingface.co/datasets/princeton-nlp/SWE-bench_Verified/tree/c104f840cc67f8b6eec6f759ebc8b2693d585d4a).

**320 of the 500 fixes touched at least one file that another fix touched too.** I matched a path only within the same repository. The 623 file headers across 12 repositories correspond to 373 distinct pairs of repository and file path.

## If I set aside 100 issues, how different are they?

The dataset is already a test set. I split it into two hypothetical groups to study overlap. I did not train or evaluate a model on either group.

| How I picked 100 | Shared a file with the other 400 | Repositories represented | Issues with no shared file anywhere |
| --- | ---: | ---: | ---: |
| First 100 by SHA-256 of issue ID | 59 | 10 | 41 |
| Keep connected groups together | 0 | 9 | 43 |

Suppose issue A touches a file with B, and B touches a different file with C. Splitting those three across the line forces some overlap, even if A and C never touch the same file. I found 254 connected groups. The largest contained 73 issues.

I used a subset-sum search to choose whole groups totalling 100 issues, ordered by a fixed hash of each group’s first ID. This is one feasible split. The mix of projects changed. If I cared about transfer to new repositories, I’d hold out entire repositories instead.

## What a random split would do

Pick 100 issues uniformly without replacement. For a selected issue with *k* other issues touching any of its files, all *k* would have to fit in the remaining 99 slots for it to avoid overlap. There are 499 other issues.

```text
P(shared path across the split | selected) = 1 − C(99, k) / C(499, k)
```

Add those probabilities across all 500 issues and multiply by 100/500. The expected count is **59.68 of 100**. In 5,000 seeded samples the mean was 59.72. The 5th and 95th percentiles were 52 and 67.

## What this leaves open

A shared path can refer to unrelated functions or very different revisions. Two different paths can contain nearly identical code. This analysis says nothing about training contamination, what a particular model has seen, or how much harder one split is. It is independent of my Weave experiments.

For my own evaluations I’d report both results. Can an agent handle a new issue in familiar files? Can it handle an issue in files untouched by the other group? The reference metadata belongs in the offline evaluation setup, never in the agent’s input.

## Reproduce

I used Python 3.12 and DuckDB 1.4.4. The [source](check.py) checks the file digest, reads Git file headers from the reference patch field and uses the destination-side path from each header. It excludes the separate test patch field. It doesn’t follow renames or compare line ranges. Download the [pinned Parquet file](https://huggingface.co/datasets/princeton-nlp/SWE-bench_Verified/resolve/c104f840cc67f8b6eec6f759ebc8b2693d585d4a/data/test-00000-of-00001.parquet) as `verified.parquet` outside this repository.

```sh
python -m pip install duckdb==1.4.4
python check.py /path/to/verified.parquet
python verify.py /path/to/verified.parquet
python -m unittest -v test_check
```

[Recorded output](results.txt) · [Independent parser and pairwise check](verify.py) · [Tests](test_check.py)

The second parser and direct comparisons agreed with the path index on all 124,750 unordered pairs. The tests also compare the formula with exhaustive enumeration for every undirected simple graph on five vertices, across all four possible nonempty split sizes.

Data credit goes to the [SWE-bench authors](https://www.swebench.com/) and [SWE-bench Verified](https://openai.com/index/introducing-swe-bench-verified/). This is an independent analysis of the public snapshot.
