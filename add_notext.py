"""30 Nov 2026: 10 no-text reels (slowed / sped-up / one-take hooks / studio listening / golden hour), one a day 1-10 Dec
in the remaining non-texting, non-vlog slot. The displaced post moves to the end. usage: python3 add_notext.py <queue_cloud.json>"""
import json, sys, random, datetime as dt
from collections import Counter
random.seed(3014); IST = "+05:30"
Q = json.load(open(sys.argv[1])); n0 = len(Q)
first = lambda e: e["title"].split("\n")[0].strip().lower()
B = "https://github.com/gohighplus-pixel/akj4in-reels/releases/download/notext-01/"
TAGS = "#HokeNaHua #AKJ4IN #HindiMusic #IndieMusic #hindisong #sadsong #heartbreaksong"
ASK = "Which version hits harder? 👇"; SEND = "Send this to the one it reminds you of."
NT = [("hook_booth", "Tera ho ke na hua, booth take", SEND), ("slowed_hook", "Hoke Na Hua, slowed + reverb on a hill", ASK),
      ("hook_guitar", "Tera ho ke na hua, guitar take", SEND), ("spedup_hook", "Hoke Na Hua (sped up)", ASK),
      ("listening", "Hoke Na Hua demo, studio playback", SEND), ("slowed_savera", "Ab jab savera hoga (slowed + reverb)", ASK),
      ("hook_hill", "Tera ho ke na hua, on a hill", SEND), ("spedup_v1", "Hoke Na Hua verse 1 (sped up)", ASK),
      ("golden", "Har sapna jo mera, golden hour", SEND), ("slowed_ch1", "Hoke Na Hua chorus (slowed + reverb)", ASK)]
have = {first(e) for e in Q}
assert not any(t.lower() in have for _, t, _ in NT)
moved = []
for i, (k, t, line) in enumerate(NT):
    d = (dt.date(2026, 12, 1) + dt.timedelta(days=i)).isoformat()
    others = [e for e in Q if e["slot"][:10] == d and "TEXTING_" not in e["url"] and e["group"] != "vlog"]
    assert len(others) == 1, (d, len(others))
    old = others[0]; moved.append(old)
    Q[Q.index(old)] = dict(n=f"NT-{k}", group="notext", slot=old["slot"], title=t, url=f"{B}NT_{k}.mp4",
                           caption=f"{t}\n{line}\n\nFollow for more.\n{TAGS}")
last = dt.date.fromisoformat(max(e["slot"] for e in Q)[:10])
for i, e in enumerate(moved):
    Q.append(dict(e, slot=f"{(last + dt.timedelta(days=1)).isoformat()}T{[8, 10, 11, 12, 13, 15, 16, 17, 19, 20][i]:02d}:{random.randint(5, 50):02d}:00{IST}"))
Q.sort(key=lambda e: e["slot"])
assert len(Q) == n0 + len(NT)
assert len({first(e) for e in Q}) == len(Q)
assert not [k for k, v in Counter(e["slot"][:13] for e in Q).items() if v > 1]
json.dump(Q, open(sys.argv[1], "w"), ensure_ascii=False, indent=1)
for e in Q:
    if e["group"] == "notext": print(e["slot"][:16], e["title"])
print("moved:", len(moved), "| total", len(Q))
