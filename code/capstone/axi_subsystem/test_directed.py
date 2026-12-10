"""
Directed tests for the Track B interconnect subsystem.

Checks specific design behaviors using the shared verification
environment and reference model.
"""

import cocotb

from env.bus_env import BusEnv, IDLE
from env.bus_model import FIFO_DATA, FIFO_STAT
from env.coverage import sample_reset


@cocotb.test()
async def test_first_cycles(dut):
    """Check basic register, arbitration, and FIFO operations."""

    env = BusEnv(dut)
    await env.reset()

    # Master 0 writes to REG0[1]
    await env.cycle((1, 0x0004, 0xCAFE0001), IDLE)

    # Master 1 reads the same register
    await env.cycle(IDLE, (0, 0x0004, 0))

    # Both masters request a FIFO write
    await env.cycle((1, FIFO_DATA, 0x11), (1, FIFO_DATA, 0x22))

    # The other master receives the next grant
    await env.cycle((1, FIFO_DATA, 0x11), (1, FIFO_DATA, 0x22))

    # Check FIFO status
    await env.cycle((0, FIFO_STAT, 0), IDLE)

    # Read both FIFO entries
    await env.cycle(IDLE, (0, FIFO_DATA, 0))
    await env.cycle(IDLE, (0, FIFO_DATA, 0))

    # Check that the FIFO is empty
    await env.cycle((0, FIFO_STAT, 0), IDLE)

    dut._log.info(f"Checked {env.cycles} cycles against the model")


@cocotb.test()
async def test_arbitration_corner_cases(dut):
    """Check arbitration priority, idle cycles, fairness, and retries."""

    env = BusEnv(dut)
    await env.reset()

    t0 = (0, 0x0000, 0)
    t1 = (0, 0x1000, 0)

    # Test every request combination with both priority states
    for last in (0, 1):
        for req0, req1 in ((0, 0), (1, 0), (0, 1), (1, 1)):

            # Set the last granted master to establish the priority
            await env.one(last, t0 if last == 0 else t1)

            await env.cycle(
                t0 if req0 else IDLE,
                t1 if req1 else IDLE
            )

    # Check that idle cycles do not change the arbitration priority
    for last in (0, 1):
        await env.one(last, t0 if last == 0 else t1)

        for _ in range(5):
            await env.cycle(IDLE, IDLE)

        await env.cycle(t0, t1)

    # Check fairness during continuous contention
    for _ in range(32):
        await env.cycle(t0, t1)

    # Give master 0 priority before testing a retry
    await env.one(1, t1)

    write1 = (1, 0x100C, 0x12345678)

    # Master 0 wins, so master 1's write should not take effect
    await env.cycle(t0, write1)

    # Check that the losing master's register is still unchanged
    await env.one(0, (0, 0x100C, 0))

    # Master 1 retries and now receives the grant
    await env.cycle(t0, write1)

    # Check that the retried write completed correctly
    await env.one(0, (0, 0x100C, 0))

    dut._log.info(f"Checked {env.cycles} arbitration test cycles")


@cocotb.test()
async def test_reset(dut):
    """Check reset after the registers and FIFO have been used."""

    env = BusEnv(dut)
    await env.reset()

    reg_addrs = [
        0x0000, 0x0004, 0x0008, 0x000C,
        0x1000, 0x1004, 0x1008, 0x100C
    ]

    # Check the initial arbitration priority
    await env.cycle((0, 0x0000, 0), (0, 0x1000, 0))

    # Verify the initial register and FIFO values
    for addr in reg_addrs:
        await env.one(0, (0, addr, 0))

    await env.one(1, (0, FIFO_STAT, 0))

    sample_reset("initial")

    # Write a nonzero value to every register
    for i, addr in enumerate(reg_addrs):
        await env.one(i % 2, (1, addr, 0xABCD0000 + i))

    # Verify the register values before resetting
    for addr in reg_addrs:
        await env.one(0, (0, addr, 0))

    # Add data to the FIFO and remove one entry
    for data in (0x11, 0x22, 0x33):
        await env.one(0, (1, FIFO_DATA, data))

    await env.one(1, (0, FIFO_DATA, 0))
    await env.one(1, (0, FIFO_STAT, 0))

    # Reset with stored data and master 0 currently preferred
    await env.reset()

    # Master 1 should have priority again immediately after reset
    await env.cycle((0, 0x0000, 0), (0, 0x1000, 0))

    # Verify that all eight registers were cleared
    for addr in reg_addrs:
        await env.one(0, (0, addr, 0))

    # Verify that the FIFO is empty
    await env.one(1, (0, FIFO_STAT, 0))

    # Check that the FIFO still works correctly after reset
    await env.one(0, (1, FIFO_DATA, 0xDEADBEEF))
    await env.one(1, (0, FIFO_DATA, 0))
    await env.one(0, (0, FIFO_STAT, 0))

    # Record coverage after checking reset following active traffic
    sample_reset("after_traffic")

    dut._log.info("Reset test completed")


@cocotb.test()
async def test_address_aliasing(dut):
    """Check address behavior when unused address bits are changed."""

    env = BusEnv(dut)
    await env.reset()

    # Test both masters
    for master in (0, 1):
        other = 1 - master

        # Loop through all eight registers
        for region in (0, 1):
            for word in range(4):

                # Calculate the original register address
                addr = (region << 12) | (word << 2)

                await env.one(master, (1, addr, 0x12345678))

                # Change each unused address bit individually
                for bit in (0, 1, *range(4, 12)):
                    alias = addr | (1 << bit)

                    # Verify that the alias returns the same data
                    await env.one(other, (0, alias, 0))

                # Write to an alias and read from the original address
                alias = addr | 0x0010
                await env.one(master, (1, alias, 0xABCDEF01))
                await env.one(other, (0, addr, 0))

    # Push data using an alias of the FIFO data address
    await env.one(0, (1, FIFO_DATA | 0x0010, 0x11223344))

    # Read the FIFO status using an alias address
    await env.one(1, (0, FIFO_STAT | 0x0010, 0))

    # Pop the data using the original FIFO address
    await env.one(1, (0, FIFO_DATA, 0))

    # Verify that the FIFO is empty
    await env.one(0, (0, FIFO_STAT, 0))

    dut._log.info(
        f"Address aliasing checks passed: {env.cycles} cycles"
    )