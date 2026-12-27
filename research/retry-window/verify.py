"""Cross-check every outcome by direct counting, without replaying SQLite."""
from itertools import product
from pathlib import Path
import json, sys

rows = [json.loads(x) for x in Path(sys.argv[1] if len(sys.argv)>1 else "results.jsonl").read_text("utf-8-sig").splitlines()]
modes = ("ack","miss","visible","delayed")
policies = ("retry","text","order","keyed")
serial = list(product(modes,repeat=2))
two = list(product(modes[1:],("AABB","ABAB","ABBA","BAAB","BABA","BBAA")))
obs = {(r["group"],r["policy"],tuple(r["initial"]),r["schedule"]):r for r in rows}
assert len(obs)==len(rows)==136
for p in policies:
    for a,b in serial:
        row=obs["two orders",p,(a,b),"AA"]
        if p=="text":
            expected=[1+int(a=="delayed"), int(b!="miss")]
        elif p=="retry":
            expected=[1+int(x in ("visible","delayed")) for x in (a,b)]
        elif p=="order":
            expected=[1+int(x=="delayed") for x in (a,b)]
        else:
            expected=[1,1]
        assert row["deliveries"]==expected
    for failure,order in two:
        row=obs["two workers",p,(failure,),order]
        both_read_first = order[0]!=order[1]
        if p=="keyed":
            n=1
        elif p=="retry":
            n=2+int(failure!="miss")
        elif failure=="visible":
            n=1
        else:
            n=1+int(both_read_first)+int(failure=="delayed")
        assert row["deliveries"]==[n]
for row in rows:
    assert row["correct"]==all(n==1 for n in row["deliveries"])
for group in ("two orders","two workers"):
    print(group)
    for p in policies:
        sample=[r for r in rows if r["group"]==group and r["policy"]==p]
        print(p,sum(r["correct"] for r in sample),"/",len(sample),
              "with missing",sum(0 in r["deliveries"] for r in sample),
              "with duplicates",sum(max(r["deliveries"])>1 for r in sample))
print("136 outcomes agreed.")
