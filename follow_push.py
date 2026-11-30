"""30 Nov 2026: (2) on days that have texting reels, keep only 2 non-texting posts; the rest move to the end of the queue.
(3) number every unposted texting reel as a series: 'Chat #N: texting Hoke Na Hua lyrics to X', CTA 'Chat #N+1 is next'.
Only touches entries with slot >= CUTOFF whose first line is not already on the account (posted.json).
usage: python3 follow_push.py <queue_cloud.json> <posted.json> <cutoff ISO> <posted texting count>"""
import json, sys, random, datetime as dt
from collections import Counter, defaultdict
random.seed(3011)
Q = json.load(open(sys.argv[1])); POSTED = {p["first"].lower() for p in json.load(open(sys.argv[2]))}
CUT, N0 = sys.argv[3], int(sys.argv[4]); IST = "+05:30"
first = lambda e: e["title"].split("\n")[0].strip().lower()
live = lambda e: e["slot"] >= CUT and first(e) not in POSTED
isTX = lambda e: "TEXTING_" in e["url"]
day = lambda e: e["slot"][:10]
n_before = len(Q)
# (2) trim non-texting on texting days
byday = defaultdict(list)
for e in Q:
    if live(e): byday[day(e)].append(e)
moved = []
for d, es in byday.items():
    if sum(map(isTX, es)) < 4: continue
    others = sorted([e for e in es if not isTX(e)], key=lambda e: e["slot"])
    moved += others[2:]
mid = {id(e) for e in moved}
keep = [e for e in Q if id(e) not in mid]
last = dt.date.fromisoformat(max(e["slot"] for e in keep)[:10])
END_H = [8, 10, 11, 12, 13, 15, 16, 17, 19, 20, 21, 22]
slot = lambda d, h: f"{d}T{h:02d}:{random.randint(5, 50):02d}:00{IST}"
tail = [dict(e, slot=slot((last + dt.timedelta(days=1 + i // len(END_H))).isoformat(), END_H[i % len(END_H)]))
        for i, e in enumerate(moved)]
Q2 = sorted(keep + tail, key=lambda e: e["slot"])
# (3) number unposted texting reels in posting order
OLD1, NEW1 = "Texting Hoke Na Hua lyrics to ", "Chat #{n}: texting Hoke Na Hua lyrics to "
OLDCTA = "New chat every day. Follow so you don't miss the next one."
n = N0
for e in Q2:
    if not (live(e) and isTX(e)): continue
    assert e["title"].startswith(OLD1) and e["caption"].startswith(OLD1) and OLDCTA in e["caption"], e["title"]
    n += 1
    e["title"] = NEW1.format(n=n) + e["title"][len(OLD1):]
    e["caption"] = NEW1.format(n=n) + e["caption"][len(OLD1):]
    e["caption"] = e["caption"].replace(OLDCTA, f"Chat #{n + 1} is next. Follow so you don't miss it.")
    assert e["caption"].split("\n")[0] == e["title"].split("\n")[0]
# checks
assert len(Q2) == n_before
assert len({first(e) for e in Q2}) == len(Q2), "duplicate first lines"
assert not [k for k, v in Counter(e["slot"][:13] for e in Q2).items() if v > 1], "two posts in one hour"
assert not any(first(e) in POSTED for e in Q2 if e["slot"] >= CUT), "renamed into a posted title"
json.dump(Q2, open(sys.argv[1], "w"), ensure_ascii=False, indent=1)
c = Counter((day(e), isTX(e)) for e in Q2 if live(e))
for d in sorted({k[0] for k in c})[:16]: print(d, "texting", c[(d, True)], "other", c[(d, False)])
print("moved to end:", len(moved), "| numbered chats", N0 + 1, "to", n, "| last slot", Q2[-1]["slot"][:10])
