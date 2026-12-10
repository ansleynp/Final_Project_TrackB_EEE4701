"""
Measures the random traffic generated for the interconnect.

Runs transactions through the reference model to count request
combinations, FIFO occupancy, and FIFO boundary operations.

Based on Section 4 of the Track B guide.
"""

import os
import random
import sys
from collections import Counter

sys.path.insert(0, "../../lib")

from env.bus_model import BusModel, FIFO_DATA
from env.stimulus import traffic


SEED = int(os.environ.get("SEED", "0xC0FFEE"), 0)
CYCLES = 2000

random.seed(SEED)

model = BusModel()
seen = Counter()

# Initialize all FIFO count bins
for count in range(9):
    seen[f"FIFO holds {count}"] = 0

# Generate transactions without running a simulation
for t0, t1 in traffic(CYCLES):

    g0, g1 = model.grant(t0 is not None, t1 is not None)

    # Count the different request combinations
    seen["both ask"] += t0 is not None and t1 is not None
    seen["nobody asks"] += t0 is None and t1 is None
    seen["M0 only"] += t0 is not None and t1 is None
    seen["M1 only"] += t0 is None and t1 is not None

    # Record the FIFO count before the transaction
    seen[f"FIFO holds {model.fifo.count}"] += 1

    if g0 or g1:
        we, addr, wdata = t0 if g0 else t1

        # Count operations that occur at the FIFO boundaries
        seen["push while full"] += (
            addr == FIFO_DATA and we and model.fifo.full
        )

        seen["pop while empty"] += (
            addr == FIFO_DATA and not we and model.fifo.empty
        )

        # Update the reference model after the transaction
        model.commit(0 if g0 else 1, we, addr, wdata)


# Display the results
print(f"Seed: {SEED:#x}")
print(f"Cycles: {CYCLES}")

for name in sorted(seen):
    print(f"{name:18s} {seen[name]:5d} of {CYCLES}")