"""
Constrained-random testing for the Track B interconnect subsystem.

Generates random transactions, checks the DUT against the
reference model, and records functional coverage throughout
the simulation.

Based on Section 5 of the Track B guide.
"""

import os
import random

import cocotb
from cocotb_coverage.coverage import coverage_db

from env.bus_env import BusEnv
from env.coverage import pct, sample
from env.stimulus import traffic


HERE = os.path.dirname(os.path.abspath(__file__))

# Default seed can be changed using the SEED environment variable
SEED = int(os.environ.get("SEED", "0xC0FFEE"), 0)
CYCLES = 2000


@cocotb.test()
async def test_random_traffic(dut):
    """Check random transactions from both masters."""

    random.seed(SEED)

    env = BusEnv(dut)
    curve = []

    # Connect the coverage model to the verification environment
    env.watch = sample

    await env.reset()

    dut._log.info(f"Random seed: {SEED:#x}")

    # Generate and check 2000 random transaction cycles
    for t0, t1 in traffic(CYCLES):
        await env.cycle(t0, t1)

        # Record the coverage percentages every 100 cycles
        if env.cycles % 100 == 0:
            curve.append(
                f"{env.cycles},"
                f"{pct('bus.asks_x_next_up'):.1f},"
                f"{pct('bus.fifo_occ_x_op'):.1f},"
                f"{pct('bus.master_x_addr_x_op'):.1f},"
                f"{pct('bus.status_count'):.1f}"
            )

    dut._log.info(f"Checked {env.cycles} random cycles")

    # Save the coverage progression to a CSV file
    with open(os.path.join(HERE, "curve.csv"), "w") as fh:
        fh.write(
            "cycles,asks_x_next_up,fifo_occ_x_op,"
            "master_x_addr_x_op,status_count\n"
        )
        fh.write("\n".join(curve) + "\n")

    # Display and export the functional coverage results
    coverage_db.report_coverage(dut._log.info, bins=True)

    coverage_db.export_to_yaml(
        filename=os.path.join(HERE, "coverage.yml")
    )