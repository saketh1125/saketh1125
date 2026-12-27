"""Regenerate positions only when the underlying descriptions still match.
Usage: python extract.py [directory of saved board JSON files]
The default reads four public Ashby boards. No credentials or model calls.
"""
import hashlib
import json
from pathlib import Path
import re
import sys
import subprocess

BASE = Path(__file__).resolve().parent
BOARDS = ["exa", "clickhouse", "elevenlabs", "certa"]
# Human annotations, zero-based, half-open. Two passages independently
# answer the question in the first Exa listing. Never used for ranking.
LABELS = {
    "8dc40d41-c1f3-4796-aed7-b614bcef1d72": [[182, 187], [684, 696]],
    "89efced9-7799-459b-997c-a8a3df5780c4": [[648, 655]],
    "c3a55a5b-479c-409c-b5c5-8e0eec6b25f2": [[499, 505]],
    "6b5a902d-49ea-4fa9-ab67-d6e88c361695": [[903, 916]],
    "3abf96ca-2937-4290-9d23-5208aece08b2": [[646, 673]],
    "7045409d-3a8f-493f-b76f-113b849db8a4": [[561, 573]],
}


def get_board(name):
    if len(sys.argv) == 2:
        data = json.loads((Path(sys.argv[1]) / f"{name}.json").read_text(encoding="utf-8"))
    else:
        url = f"https://api.ashbyhq.com/posting-api/job-board/{name}"
        reply = subprocess.run(["curl", "-fsSL", "--max-time", "25", url],
                               check=True, stdout=subprocess.PIPE)
        data = json.loads(reply.stdout)
    return data["jobs"] if isinstance(data, dict) else data


def extract(board, job):
    words = job["descriptionPlain"].split()
    india = [i for i, w in enumerate(words) if re.search(r"\bindia\b", w, re.I)]
    remote = [i for i, w in enumerate(words) if re.search(r"\bremote(?:ly)?\b", w, re.I)]
    if not (india and remote):
        return None
    return dict(board=board, role=job["title"], url=job["jobUrl"], location=job["location"],
                words=len(words), india=india, remote=remote,
                sha256=hashlib.sha256(" ".join(words).encode()).hexdigest())


if __name__ == "__main__":
    frozen = json.loads((BASE / "positions.json").read_text(encoding="utf-8"))
    known = {r["url"]: r for r in frozen}
    seen = set()
    for board in BOARDS:
        listings = get_board(board)
        print(board, len(listings))
        for listing in listings:
            row = extract(board, listing)
            if row is None:
                continue
            url = row["url"]
            if url not in known or known[url]["sha256"] != row["sha256"]:
                print("New or edited, needs fresh annotation", url)
                continue
            row["evidence"] = LABELS.get(url.rsplit("/", 1)[-1], [])
            if row != known[url]:
                print("Metadata or position mismatch", url)
                continue
            seen.add(url)
    print(f"Reproduced {len(seen)}/{len(known)} original candidate rows.")
    for url in sorted(set(known) - seen):
        print("Original no longer verified", url)
