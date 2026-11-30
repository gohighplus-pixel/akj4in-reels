"""30 Nov 2026: 6 vlog-style reels, one a day 1-6 Dec, each in the later of that day's 2 non-texting slots.
The displaced post moves to the end of the queue. usage: python3 add_vlogs.py <queue_cloud.json>"""
import json, sys, random, datetime as dt
from collections import Counter
random.seed(3012); IST = "+05:30"
Q = json.load(open(sys.argv[1])); n0 = len(Q)
BASE = "https://github.com/gohighplus-pixel/akj4in-reels/releases/download/vlog-01/"
TAGS = "#HokeNaHua #AKJ4IN #HindiMusic #IndieMusic #musicvlog #behindthescenes #hindisong"
V = [("studio", "The studio day Hoke Na Hua changed", "One note changed the whole song."),
     ("booth", "Vocal booth day | Hoke Na Hua", "No autotune, no tricks. Just the take."),
     ("hill", "Shooting Hoke Na Hua on a hill", "One guitar, one hill, golden hour."),
     ("everywhere", "Everywhere I've sung Hoke Na Hua", "Car, couch, window, booth, hill."),
     ("savera", "'Ab jab savera hoga', 5 places", "Same line. Studio, car, booth, guitar, hill."),
     ("hook3", "'Tera ho ke na hua', 3 ways", "Guitar, vocal booth, final video.")]
titles = {e["title"].split("\n")[0].lower() for e in Q}
assert not any(t.lower() in titles for _, t, _ in V)
moved = []
for i, (k, t, line) in enumerate(V):
    d = f"2026-12-0{i + 1}"
    others = sorted([e for e in Q if e["slot"][:10] == d and "TEXTING_" not in e["url"]], key=lambda e: e["slot"])
    assert len(others) == 2, (d, len(others))
    old = others[1]; moved.append(old)
    j = Q.index(old)
    Q[j] = dict(n=f"V-{k}", group="vlog", slot=old["slot"], title=t, url=f"{BASE}VLOG_{k}.mp4",
                caption=f"{t}\n{line}\n\nFollow for the next one.\nSend this to someone who makes music.\n{TAGS}")
last = dt.date.fromisoformat(max(e["slot"] for e in Q)[:10])
used = {e["slot"][:13] for e in Q}
for i, e in enumerate(moved):
    d = (last + dt.timedelta(days=1)).isoformat(); h = [9, 11, 14, 17, 20, 22][i]
    assert f"{d}T{h:02d}" not in used
    Q.append(dict(e, slot=f"{d}T{h:02d}:{random.randint(5, 50):02d}:00{IST}"))
Q.sort(key=lambda e: e["slot"])
assert len(Q) == n0 + len(V)
assert len({e["title"].split("\n")[0].lower() for e in Q}) == len(Q)
assert not [k for k, v in Counter(e["slot"][:13] for e in Q).items() if v > 1]
json.dump(Q, open(sys.argv[1], "w"), ensure_ascii=False, indent=1)
for e in Q:
    if e["group"] == "vlog": print(e["slot"][:16], e["title"])
print("moved to end:", [m["title"][:40] for m in moved], "| total", len(Q))
