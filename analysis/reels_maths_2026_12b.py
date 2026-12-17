"""Figures used in the second batch of December 2026 stock-footage reels.

    python3 analysis/reels_maths_2026_12b.py

Facts quoted alongside these figures (not computed here):
- People ever born: about 117 billion (Population Reference Bureau, "How Many People Have Ever
  Lived on Earth?", 2022 update: 117,020,448,575 ever born; mid-2022 world population 7.963 billion).
  PRB notes that no demographic data exist for more than 99% of the span of human existence.
- Age of the universe: about 13.8 billion years (Planck 2018).
"""
import math
import random

# 1. A million, a billion, a trillion seconds
DAY, YEAR = 86_400, 365.25 * 86_400
print(f"1 million seconds = {1e6 / DAY:.1f} days")
print(f"1 billion seconds = {1e9 / YEAR:.1f} years")
print(f"1 trillion seconds = {1e12 / YEAR:,.0f} years")

# 2. Shuffling a deck of 52 cards
orders = math.factorial(52)
print(f"52! = {orders:.3e} possible orders ({len(str(orders))} digits)")
universe_s = 13.8e9 * YEAR
shuffles = 1e9 * universe_s  # a billion shuffles every second since the Big Bang
print(f"A billion shuffles a second since the Big Bang: {shuffles:.2e} shuffles, "
      f"{shuffles / orders:.1e} of all possible orders")

# 3. A 99% accurate test for a condition 1 in 1,000 people have
N, prev, sens, spec = 100_000, 1 / 1000, 0.99, 0.99
ill = N * prev
true_pos = ill * sens
false_pos = (N - ill) * (1 - spec)
print(f"Test {N:,} people: {ill:.0f} have it, {true_pos:.0f} true positives, {false_pos:.0f} false positives; "
      f"a positive result is right {100 * true_pos / (true_pos + false_pos):.1f}% of the time")

# 4. People ever lived (PRB 2022)
ever, alive = 117_020_448_575, 7_963_000_000
print(f"Alive in mid-2022 as a share of everyone ever born: {100 * alive / ever:.1f}%")
print(f"People ever born per person alive: {ever / alive:.1f}")

# 5. Streaks in 100 coin flips (100,000 simulated sequences, fixed seed)
random.seed(2026)
SIMS, FLIPS = 100_000, 100
hits6 = hits7 = 0
after5 = heads_after5 = 0
for _ in range(SIMS):
    seq = [random.random() < 0.5 for _ in range(FLIPS)]
    run = best = 1
    for i in range(1, FLIPS):
        run = run + 1 if seq[i] == seq[i - 1] else 1
        best = max(best, run)
        if i >= 5 and all(seq[i - k] for k in range(1, 6)):  # five heads just happened
            after5 += 1
            heads_after5 += seq[i]
    hits6 += best >= 6
    hits7 += best >= 7
print(f"100 flips: a run of 6+ of the same side in {100 * hits6 / SIMS:.1f}% of sequences, "
      f"7+ in {100 * hits7 / SIMS:.1f}%")
print(f"After five heads in a row, the next flip was heads {100 * heads_after5 / after5:.1f}% of the time "
      f"({after5:,} cases)")
