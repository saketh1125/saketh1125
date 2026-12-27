# Six perfectly valid top tens

I made a synthetic search problem with 12 points on a line. The first eight are at distances 1 through 8 from the query. The other four are all at distance 9.

There are two spots left on the page. Any two of those four points fill them equally well if the only ranking criterion is distance. That gives six valid answers.

| Last two IDs | Recall against one fixed top ten | Best overlap with any valid top ten |
| --- | ---: | ---: |
| 9, 10 | 100% | 100% |
| 9, 11 or 9, 12 or 10, 11 or 10, 12 | 90% | 100% |
| 11, 12 | 80% | 100% |

The IDs in the fixed reference break ties in ascending order. If an API promises that order, the first score is useful. If the contract is just nearest by distance, the second score tells me whether I actually missed a closer point.

One trap is to give full credit for every item at or inside the cutoff. Drop the closest point and return a third tied item. All ten results are still within the cutoff, but one of the eight required IDs is gone. The best possible overlap is now **90%**.

## Run the check

Run `python check.py` with Python 3.10 or later. It prints all six results and tests the calculation against all 66 possible ten-item subsets. It also checks duplicate IDs, a filter that removes two tied points, and a case without ties.

The arithmetic uses exact integer distances. This is a scoring example I designed, with no measurements of a production database. It says nothing about the frequency of ties in real workloads.

[Research notes](../)
