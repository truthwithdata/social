"""Figures used in the third batch of December 2026 stock-footage reels.

    python3 analysis/reels_maths_2026_12c.py   (run next to ../webstie for the Benford data)

1. The 37% rule (the "secretary problem"): look at the first 37% of options without committing,
   then take the first one better than all of those.
2. Benford's law: first digits of country populations (UN World Population Prospects 2024,
   population in 2024, 237 countries and areas; file from the website's data folder).
3. The other queue: with equally fast queues, how often is yours the quickest?
"""
import csv, math, os, random

random.seed(2026)

# 1. 37% rule, 100 candidates in random order, 100,000 simulated searches
def search(n, look):
    ranks = list(range(n)); random.shuffle(ranks)        # 0 = the best one
    best_seen = min(ranks[:look]) if look else n
    for r in ranks[look:]:
        if r < best_seen:
            return r == 0
    return ranks[-1] == 0                                # forced to take the last one
SIMS = 100_000
for n in (100, 20):
    look = round(n / math.e)
    wins = sum(search(n, look) for _ in range(SIMS))
    print(f"37% rule, {n} options: look at the first {look}, best one chosen {100 * wins / SIMS:.1f}% of the time "
          f"(picking at random: {100 / n:.0f}%)")
# exact best cut-off for 20 options
def p_exact(n, r):
    return 1 / n if r == 0 else (r / n) * sum(1 / (i - 1) for i in range(r + 1, n + 1))
best_r = max(range(n), key=lambda r: p_exact(20, r))
print(f"20 options: best cut-off is to skip {best_r}, success {100 * p_exact(20, best_r):.1f}%; limit 1/e = {100 / math.e:.1f}%")

# 2. Benford's law
benford = {d: math.log10(1 + 1 / d) for d in range(1, 10)}
path = os.path.join(os.path.dirname(__file__), "..", "..", "webstie", "data", "fertility-wpp-other-indicators.csv")
pops = [float(r["population_thousands"]) * 1000 for r in csv.DictReader(open(path)) if r["year"] == "2024" and r["population_thousands"]]
first = [int(str(int(p))[0]) for p in pops if p >= 1]
print(f"Benford: {len(first)} country populations (UN WPP 2024, year 2024)")
for d in range(1, 10):
    print(f"  starts with {d}: {100 * first.count(d) / len(first):.1f}%  (Benford {100 * benford[d]:.1f}%)")
print(f"  smallest {min(pops):,.0f}, largest {max(pops):,.0f}")

# 3. The other queue: k queues with the same random service (5 customers each, exponential times)
for k in (2, 3, 4):
    mine = sum(min(range(k), key=lambda q: sum(random.expovariate(1) for _ in range(5))) == 0 for _ in range(SIMS))
    print(f"{k} queues: yours is the fastest {100 * mine / SIMS:.1f}% of the time, another beats you {100 - 100 * mine / SIMS:.1f}%")
