"""Figures used in the December 2026 stock-footage reels (paper folds, Monty Hall, saving early).

    python3 analysis/reels_maths_2026_12.py

Facts quoted alongside these figures (not computed here):
- Single-sheet paper-folding record: 12 folds, Britney Gallivan, 27 Jan 2002 (Guinness World Records).
- Elizabeth Tower (Big Ben): 96 m (UK Parliament). Moon: about 384,400 km on average. Sun: about 149.6 million km.
- "Edge of space": the Karman line, 100 km.
"""
import random

# Paper folding: 0.1 mm sheet, thickness doubles with every fold
for n in (10, 20, 30, 42, 51):
    mm = 0.1 * 2 ** n
    print(f"{n} folds: {mm / 1000:,.1f} m = {mm / 1e6:,.1f} km")

# Monty Hall: 10,000 simulated games, fixed seed
random.seed(2026)
N, stick, switch = 10_000, 0, 0
for _ in range(N):
    car, pick = random.randrange(3), random.randrange(3)
    opened = random.choice([d for d in range(3) if d not in (pick, car)])
    other = next(d for d in range(3) if d not in (pick, opened))
    stick += pick == car
    switch += other == car
print(f"Monty Hall, {N:,} games: stick {100 * stick / N:.1f}%, switch {100 * switch / N:.1f}%")

# Saving £100 a month to 65 at an assumed 5% a year, compounded monthly
r = 0.05 / 12
fv = lambda months: 100 * ((1 + r) ** months - 1) / r
early, late = fv(40 * 12), fv(30 * 12)
print(f"Start at 25: paid in £48,000, worth £{early:,.0f} ({early / 48000:.1f}x)")
print(f"Start at 35: paid in £36,000, worth £{late:,.0f} ({late / 36000:.1f}x)")
print(f"Difference: £{early - late:,.0f}")
