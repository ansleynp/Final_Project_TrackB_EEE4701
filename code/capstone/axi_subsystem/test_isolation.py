"""
Isolation tests for the Track B interconnect subsystem.

Checks that transactions to one register or region do not
incorrectly change the state of another region. Also checks
response validity and observes read-data visibility between masters.

Based on the isolation test in Section 8 of the Track B guide.
"""

import cocotb

from env.bus_env import BusEnv
from env.bus_model import FIFO_DATA, FIFO_STAT
from env.coverage import sample_isolation


# Generate an address table containing all four registers
# from REG0 and all four registers from REG1.
# Bits [15:12] select the region and bits [3:2] select the register.
TABLE = [
    (f"REG{r}[{w}]", (r << 12) | (w << 2))
    for r in (0, 1)
    for w in range(4)
]

# Known data values used to check that the FIFO contents
# remain unchanged during register transactions.
FIFO_VALUES = [0x11111111, 0x22222222, 0x33333333]


async def check_registers(env, master):
    """Read every register and compare it against the model."""

    for _, addr in TABLE:
        await env.one(master, (0, addr, 0))


@cocotb.test()
async def test_isolation_walk(dut):
    """Check isolation between REG0, REG1, and the FIFO."""

    env = BusEnv(dut)
    await env.reset()

    # The isolation test is performed using the following steps:
    #   1. Initialize all registers and the FIFO with known values.
    #   2. Write a new value to one register.
    #   3. Read all registers to check for unintended changes.
    #   4. Check the FIFO count and contents.
    #   5. Restore the FIFO while checking register isolation.
    #   6. Repeat for every register using both masters.
    #
    # This allows us to check isolation within each register bank
    # as well as isolation between all three peripheral regions.

    # Initialize every register with a different nonzero value
    # so unintended changes or clearing of registers can be detected.
    for i, (_, addr) in enumerate(TABLE):
        await env.one(0, (1, addr, 0xABCD0000 + i))

    await check_registers(env, 1)

    # Initialize the FIFO and verify that each push does not
    # incorrectly change any of the register values.
    for data in FIFO_VALUES:
        await env.one(0, (1, FIFO_DATA, data))
        await check_registers(env, 1)

    await env.one(1, (0, FIFO_STAT, 0))

    # Repeat the isolation walk for both masters so that every
    # register is tested through both master interfaces.
    for master in (0, 1):
        other = 1 - master

        for i, (name, addr) in enumerate(TABLE):

            # Generate a different write value based on the
            # master performing the write and the register index.
            data = 0xA5000000 | (master << 16) | i

            # Write to one register and use the other master
            # to verify that all register values are correct.
            await env.one(master, (1, addr, data))
            await check_registers(env, other)

            # Verify that the register write did not change
            # the number of entries stored in the FIFO.
            await env.one(other, (0, FIFO_STAT, 0))

            # Checking the count alone is not enough because
            # the FIFO data could change without affecting its count.
            # Read every entry and check register isolation after each pop.
            for _ in FIFO_VALUES:
                await env.one(other, (0, FIFO_DATA, 0))
                await check_registers(env, master)

            # Verify that the FIFO is empty after reading all entries.
            await env.one(other, (0, FIFO_STAT, 0))

            # Restore the original FIFO contents before testing
            # the next register. Check that each push leaves
            # both register banks unchanged.
            for value in FIFO_VALUES:
                await env.one(other, (1, FIFO_DATA, value))
                await check_registers(env, master)

            await env.one(other, (0, FIFO_STAT, 0))

            # Determine which register region was tested
            source = f"REG{addr >> 12}"
            target = f"REG{1 - (addr >> 12)}"

            # Record the completed region isolation checks
            sample_isolation(source, target)
            sample_isolation(source, "FIFO")
            sample_isolation("FIFO", "REG0")
            sample_isolation("FIFO", "REG1")

            dut._log.info(
                f"M{master} isolation check passed for {name}"
            )

    dut._log.info(
        f"Region isolation passed: {env.cycles} cycles checked"
    )


@cocotb.test()
async def test_response_visibility(dut):
    """Check response validity and observe the losing master's data."""

    env = BusEnv(dut)
    await env.reset()

    # Store different values in REG0 and REG1 so that we can
    # determine which register's data appears on each master.
    await env.one(0, (1, 0x0000, 0x12345678))
    await env.one(1, (1, 0x1000, 0xABCDEF01))

    # The specification requires that only the granted master
    # receives an asserted rvalid signal. However, it does not
    # require the losing master's read-data signal to be masked.
    #
    # The scoreboard checks response validity, while the function
    # below records both masters' read-data outputs to investigate
    # whether the losing master can also see the returned data.

    def observe_response(txns, grants, model):
        """Record both masters' read data before the rising edge."""

        winner = 0 if grants[0] else 1

        dut._log.info(
            f"M{winner} granted: "
            f"M0 rvalid={dut.m0_rvalid.value}, "
            f"M0 rdata={dut.m0_rdata.value}, "
            f"M1 rvalid={dut.m1_rvalid.value}, "
            f"M1 rdata={dut.m1_rdata.value}"
        )

    # Use the environment's watch function to observe the outputs
    # before the transaction completes and the priority changes.
    env.watch = observe_response

    # Both masters request different registers at the same time.
    # Run two cycles so that each master receives a grant.
    await env.cycle((0, 0x0000, 0), (0, 0x1000, 0))
    await env.cycle((0, 0x0000, 0), (0, 0x1000, 0))

    # Remove the observation function after both responses are checked.
    env.watch = None

    dut._log.info("Response validity checks passed")