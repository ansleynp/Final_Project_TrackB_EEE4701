"""
FIFO boundary tests for the Track B interconnect subsystem.

Checks FIFO ordering, full and empty conditions, overflow,
underflow, pointer wraparound, and normal operation after
attempting invalid pushes and pops.
"""

import cocotb
import os

from cocotb_coverage.coverage import coverage_db
from env.bus_env import BusEnv
from env.bus_model import FIFO_DATA, FIFO_STAT
from env.coverage import sample


@cocotb.test()
async def test_fifo_boundaries(dut):
    """Check FIFO behavior at its full and empty boundaries."""

    env = BusEnv(dut)
    env.watch = sample
    await env.reset()

    # Check the initial empty status
    await env.one(0, (0, FIFO_STAT, 0))

    # Fill all eight FIFO entries using both masters
    for i in range(8):
        master = i % 2
        await env.one(master, (1, FIFO_DATA, 0x1000 + i))
        await env.one(1 - master, (0, FIFO_STAT, 0))

    # Attempt additional writes while the FIFO is full.
    # These values should not replace any stored data.
    for i in range(4):
        master = i % 2
        await env.one(master, (1, FIFO_DATA, 0xDEAD0000 + i))
        await env.one(1 - master, (0, FIFO_STAT, 0))

    # Remove four entries and check the count after each read
    for i in range(4):
        master = i % 2
        await env.one(master, (0, FIFO_DATA, 0))
        await env.one(1 - master, (0, FIFO_STAT, 0))

    # Refill the FIFO to check that the write pointer wraps around
    for i in range(4):
        master = i % 2
        await env.one(master, (1, FIFO_DATA, 0x2000 + i))
        await env.one(1 - master, (0, FIFO_STAT, 0))

    # Drain the FIFO and verify that all data is returned in order
    for i in range(8):
        master = i % 2
        await env.one(master, (0, FIFO_DATA, 0))
        await env.one(1 - master, (0, FIFO_STAT, 0))

    # Attempt additional reads while the FIFO is empty.
    # The FIFO count should remain zero.
    for i in range(4):
        master = i % 2
        await env.one(master, (0, FIFO_DATA, 0))
        await env.one(1 - master, (0, FIFO_STAT, 0))

    # Check that normal FIFO operations still work
    await env.one(0, (1, FIFO_DATA, 0xABCDEF01))
    await env.one(1, (0, FIFO_STAT, 0))
    await env.one(1, (0, FIFO_DATA, 0))
    await env.one(0, (0, FIFO_STAT, 0))

    dut._log.info(
        f"FIFO boundary checks passed: {env.cycles} cycles"
    )

    # Report and save the combined coverage results
    coverage_db.report_coverage(dut._log.info, bins=True)

    coverage_db.export_to_yaml(
        filename=os.path.join(
            os.path.dirname(os.path.abspath(__file__)),
            "coverage.yml"
        )
    )