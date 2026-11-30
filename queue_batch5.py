"""30 Nov 2026: batch 5 = 56 texting chats on 13-19 Dec (8/day, Chat #155-#210) + 10 more vlogs, one a day 7-16 Dec.
Texting days keep 2 non-texting posts; a vlog takes the later of the two; everything displaced moves to the end.
usage: python3 queue_batch5.py <queue_cloud.json> <_work dir>"""
import json, sys, random, re, datetime as dt
from collections import Counter
sys.path.insert(0, sys.argv[2]); import chats5
random.seed(3013); IST = "+05:30"
Q = json.load(open(sys.argv[1])); n0 = len(Q)
first = lambda e: e["title"].split("\n")[0].strip().lower()
day = lambda e: e["slot"][:10]
isTX = lambda e: "TEXTING_" in e["url"]
slot = lambda d, h: f"{d}T{h:02d}:{random.randint(5, 50):02d}:00{IST}"
TXB = "https://github.com/gohighplus-pixel/akj4in-reels/releases/download/texting-02/"
VB = "https://github.com/gohighplus-pixel/akj4in-reels/releases/download/vlog-01/"
TAGS_T = "#HokeNaHua #AKJ4IN #HindiMusic #IndieMusic #hindisong #sadsong #heartbreaksong"
TAGS_V = "#HokeNaHua #AKJ4IN #HindiMusic #IndieMusic #musicvlog #behindthescenes #hindisong"
nums = [int(m.group(1)) for e in Q for m in [re.match(r"Chat #(\d+):", e["title"])] if m]
N = max(nums); assert N == 154, N
# texting entries
new_tx = []
for k in chats5.ORDER:
    N += 1; who = chats5.NEW[k][0]; t = f"Chat #{N}: texting Hoke Na Hua lyrics to {who}"
    cap = (f"{t}\nNo autotune, no tricks. Just the take.\n\nChat #{N + 1} is next. Follow so you don't miss it.\n"
           f"Send this to the one it reminds you of.\nComment who I should text next 👇\n{TAGS_T}")
    new_tx.append(dict(n=f"T-{k}", group="texting_lyrics_memes", title=t, caption=cap, url=f"{TXB}TEXTING_{k}_v4.mp4"))
VL = [("night", "Late night, one take | Hoke Na Hua", "Phone camera, no cuts."),
      ("window", "Just me and Hoke Na Hua", "Window, couch, car."),
      ("notes", "Studio notes on Hoke Na Hua", "Slow at the start, faster before the rap."),
      ("guitartake", "One guitar take, 7 minutes long", "This is the Hoke Na Hua part."),
      ("pairs", "Same lines, different takes | Hoke Na Hua", "Booth, late night, guitar."),
      ("demofinal", "Studio demo vs final video | Hoke Na Hua", "'Ab jab savera hoga', demo and final."),
      ("hillv1", "Verse 1 of Hoke Na Hua, on a hill", "One guitar, blue sky."),
      ("hilltop", "Top of the hill | Hoke Na Hua", "Rocks, guitar, golden light."),
      ("boothtake", "One booth take, no cuts | Hoke Na Hua", "No autotune, no tricks."),
      ("listen", "Hearing the Hoke Na Hua demo in the studio", "Just listening.")]
new_v = [dict(n=f"V-{k}", group="vlog", title=t, url=f"{VB}VLOG_{k}.mp4",
              caption=f"{t}\n{line}\n\nFollow for the next one.\nSend this to someone who makes music.\n{TAGS_V}") for k, t, line in VL]
have = {first(e) for e in Q}
assert not any(first(e) in have for e in new_tx + new_v)
moved = []
# 13-19 Dec: 2 others + 8 texting
TXH, OTH = [13, 14, 16, 17, 19, 20, 22, 23], [9, 11]
it = iter(new_tx)
for i in range(7):
    d = (dt.date(2026, 12, 13) + dt.timedelta(days=i)).isoformat()
    es = sorted([e for e in Q if day(e) == d], key=lambda e: e["slot"])
    assert not any(isTX(e) for e in es), d
    keep = [e for e in es if not e.get("song_part")][:2]
    moved += [e for e in es if e not in keep]
    for e in es: Q.remove(e)
    Q += [dict(e, slot=slot(d, h)) for e, h in zip(keep, OTH)]
    Q += [dict(next(it), slot=slot(d, h)) for h in TXH]
assert next(it, None) is None
# vlogs 7-16 Dec: replace the later non-texting slot
for i, v in enumerate(new_v):
    d = (dt.date(2026, 12, 7) + dt.timedelta(days=i)).isoformat()
    others = sorted([e for e in Q if day(e) == d and not isTX(e)], key=lambda e: e["slot"])
    assert len(others) == 2 and all(e["group"] != "vlog" for e in others), (d, [e["title"][:30] for e in others])
    old = others[1]; moved.append(old); Q[Q.index(old)] = dict(v, slot=old["slot"])
# displaced posts to the end, 12 a day
last = dt.date.fromisoformat(max(e["slot"] for e in Q)[:10])
END_H = [8, 10, 11, 12, 13, 15, 16, 17, 19, 20, 21, 22]
for i, e in enumerate(moved):
    Q.append(dict(e, slot=slot((last + dt.timedelta(days=1 + i // 12)).isoformat(), END_H[i % 12])))
Q.sort(key=lambda e: e["slot"])
assert len(Q) == n0 + len(new_tx) + len(new_v)
assert len({first(e) for e in Q}) == len(Q), "duplicate first line"
assert not [k for k, v in Counter(e["slot"][:13] for e in Q).items() if v > 1], "two posts in one hour"
json.dump(Q, open(sys.argv[1], "w"), ensure_ascii=False, indent=1)
c = Counter((day(e), "TX" if isTX(e) else ("V" if e["group"] == "vlog" else "o")) for e in Q)
for i in range(0, 21):
    d = (dt.date(2026, 11, 30) + dt.timedelta(days=i)).isoformat()
    print(d, "texting", c[(d, "TX")], "vlog", c[(d, "V")], "other", c[(d, "o")])
print("moved to end:", len(moved), "| last slot", Q[-1]["slot"][:10], "| total", len(Q))
