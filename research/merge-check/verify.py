"""Independent model of the fixture. Enumerate all words up to four actions."""
from itertools import product
from pathlib import Path
import json
import sys

rows = [json.loads(x) for x in Path(sys.argv[1] if len(sys.argv) > 1 else 'results.jsonl')
        .read_text('utf-8-sig').splitlines()]
assert sorted((r['action'],r['report']) for r in rows) == sorted(product(
    ['pause','archive','tag'], ['non-open','timestamp','exact']))
checked=0
for row in rows:
    action,report = row['action'], row['report']
    reachable = set()
    failures = {}
    for length in range(5):
        for steps in product(['close', action],repeat=length):
            checked+=1
            status, tagged = 'open', False
            for op in steps:
                if op == 'tag':
                    tagged = True
                else:
                    status = {('open','close'):'closed', ('open','pause'):'paused',
                              ('closed','archive'):'archived'}.get((status,op),status)
            reachable.add((status,tagged))
            selected = {'non-open': {'closed','paused','archived'},
                        'timestamp': {'closed','archived'}, 'exact': {'closed'}}[report]
            if (status in selected) != (status=='closed'):
                failures.setdefault((status,tagged),list(steps))
    assert row['states']==len(reachable)
    assert row['passed']==3
    assert list(failures.values()) == [x['steps'] for x in row['witnesses']]
    assert all(x['expected']==[] and x['actual']==[7] for x in row['witnesses'])
print(f'{checked} paths checked. Reachable states and all shortest counterexamples agree.')
