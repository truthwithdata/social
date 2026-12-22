"""Figures used in the January-February 2027 stock-footage reels (batch of 10).

    python3 analysis/reels_maths_2027_01.py

Facts quoted alongside these figures (not computed here):
- UK household disposable income, FYE 2025 (ONS, "Average household income, UK: financial year ending 2025",
  2 October 2026): median £39,200; mean (equivalised) £45,600, as reported from the same release.
- Highway Code Rule 126 typical stopping distances: 30 mph 23 m, 40 mph 36 m, 70 mph 96 m.
- Kidney stone treatments: Charig et al., BMJ 1986 (293:879-882), success rates by stone size.
- Survivorship bias: Abraham Wald, Statistical Research Group (Columbia), WWII aircraft damage analysis.
"""
import math, random
random.seed(2027)

print("1. Rule of 72")
for r in (2, 3, 4, 7, 10):
    print(f"  {r}%: rule of 72 says {72 / r:.1f} years, exact {math.log(2) / math.log(1 + r / 100):.1f} years")

print("2. Losses need bigger gains")
for loss in (10, 20, 30, 50, 75, 90):
    print(f"  lose {loss}% -> need +{100 * (1 / (1 - loss / 100) - 1):.1f}% to get back")
print(f"  +50% then -50%: {100 * (1.5 * 0.5 - 1):.0f}%")

print("3. 1% a day")
print(f"  1.01^365 = {1.01 ** 365:.1f}, 0.99^365 = {0.99 ** 365:.3f}")

print("4. Speed and time (minutes per 10 miles)")
for a, b in ((20, 30), (30, 40), (60, 70), (70, 80)):
    print(f"  {a}->{b} mph over 10 miles saves {600 / a - 600 / b:.1f} min")

print("5. Sticker album, 600 stickers")
n = 600
H = lambda k: sum(1 / i for i in range(1, k + 1))
print(f"  expected stickers to complete: {n * H(n):,.0f}; for the first half: {n * (H(n) - H(n // 2)):,.0f}; "
      f"last sticker alone: {n} on average")
sims = []
for _ in range(2000):
    got, c = set(), 0
    while len(got) < n:
        got.add(random.randrange(n)); c += 1
    sims.append(c)
sims.sort()
print(f"  simulated (2,000 albums): mean {sum(sims) / len(sims):,.0f}, median {sims[1000]:,}, packs of 5: {sum(sims) / len(sims) / 5:,.0f}")

print("6. Friendship paradox (preferential-attachment network, 20,000 people)")
N, M = 20_000, 3
adj = [set() for _ in range(N)]
targets = list(range(M)); repeated = []
for v in range(M, N):
    for t in set(targets):
        adj[v].add(t); adj[t].add(v)
    repeated += targets + [v] * M
    targets = random.sample(repeated, M)
deg = [len(a) for a in adj]
fewer = sum(1 for v in range(N) if deg[v] < sum(deg[u] for u in adj[v]) / deg[v])
print(f"  average friends: {sum(deg) / N:.1f}; average friends of a friend: {sum(d * d for d in deg) / sum(deg):.1f}; "
      f"people with fewer friends than their friends average: {100 * fewer / N:.0f}%")

print("7. Regression to the mean (score = skill + luck, equal spread)")
P = 100_000
skill = [random.gauss(0, 1) for _ in range(P)]
t1 = [s + random.gauss(0, 1) for s in skill]
t2 = [s + random.gauss(0, 1) for s in skill]
cut = sorted(t1)[int(0.9 * P)]
top = [i for i in range(P) if t1[i] >= cut]
m1 = sum(t1[i] for i in top) / len(top); m2 = sum(t2[i] for i in top) / len(top)
sd = (sum(x * x for x in t1) / P) ** 0.5
print(f"  top 10% on test 1: {m1 / sd * 15 + 100:.0f} (IQ-style scale), same people on test 2: {m2 / sd * 15 + 100:.0f}; "
      f"kept {100 * m2 / m1:.0f}% of their lead")
low = sorted(t1)[int(0.1 * P)]
bottom = [i for i in range(P) if t1[i] <= low]
b1 = sum(t1[i] for i in bottom) / len(bottom); b2 = sum(t2[i] for i in bottom) / len(bottom)
print(f"  bottom 10%: {b1 / sd * 15 + 100:.0f} -> {b2 / sd * 15 + 100:.0f}")

print("8. Simpson's paradox: kidney stones (Charig et al. 1986)")
A = {"small": (81, 87), "large": (192, 263)}; B = {"small": (234, 270), "large": (55, 80)}
for k in ("small", "large"):
    print(f"  {k}: A {100 * A[k][0] / A[k][1]:.0f}%  B {100 * B[k][0] / B[k][1]:.0f}%")
ta = [sum(x) for x in zip(*A.values())]; tb = [sum(x) for x in zip(*B.values())]
print(f"  all: A {100 * ta[0] / ta[1]:.0f}% ({ta[0]}/{ta[1]})  B {100 * tb[0] / tb[1]:.0f}% ({tb[0]}/{tb[1]})")

print("10. Mean vs median (ONS FYE 2025)")
print(f"  mean £45,600 is {100 * (45600 / 39200 - 1):.0f}% above the median £39,200")
