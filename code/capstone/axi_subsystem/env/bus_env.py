"""
Verification environment for the Track B interconnect subsystem.

Drives transactions to the DUT, monitors the outputs, and compares
the results against the reference model. Also handles reset and
provides a connection for collecting functional coverage.

Based on the verification environment in the Track B guide.
"""

import cocotb
from cocotb.clock import Clock
from cocotb.triggers import FallingEdge, RisingEdge, Timer

from env.bus_model import BusModel

IDLE = None     # Represents a master that is not requesting access


class BusEnv:
    def __init__(self, dut):
        self.dut = dut
        self.model = BusModel()
        self.watch = None
        self.cycles = 0
        self.clock_task = None

    def drive(self, m, txn):
        """Drive a transaction for the selected master."""

        # Unpack the transaction or drive zeros if the master is idle
        we, addr, wdata = txn if txn else (0, 0, 0)
        d, p = self.dut, f"m{m}_"

        # Use the master prefix to drive the correct DUT signals
        getattr(d, p + "req").value = int(txn is not None)
        getattr(d, p + "we").value = we
        getattr(d, p + "addr").value = addr
        getattr(d, p + "wdata").value = wdata

    async def reset(self):
        """Reset the DUT and reference model."""

        d = self.dut

        # Only start the clock once to support resets during testing
        if self.clock_task is None:
            self.clock_task = cocotb.start_soon(
                Clock(d.clk, 10, units="ns").start()
            )

        # Keep both masters idle during reset
        self.drive(0, IDLE)
        self.drive(1, IDLE)

        # Hold the active-low reset for three rising clock edges
        d.rst_n.value = 0

        for _ in range(3):
            await RisingEdge(d.clk)

        await FallingEdge(d.clk)

        # Release reset and restore the reference model to its initial state
        d.rst_n.value = 1
        self.model.reset()

    async def cycle(self, t0=IDLE, t1=IDLE):
        """Drive both masters and check the results for one cycle."""

        d, m = self.dut, self.model

        # Drive both transactions and allow combinational outputs to settle
        self.drive(0, t0)
        self.drive(1, t1)
        await Timer(1, units="ns")

        # Compare the DUT grants against the expected arbitration result
        want = m.grant(t0 is not None, t1 is not None)
        got = (int(d.m0_gnt.value), int(d.m1_gnt.value))

        assert got == want, (
            f"Cycle {self.cycles}: grants {got}, expected {want}"
        )

        # Only the granted master should receive a valid response
        valid = (int(d.m0_rvalid.value), int(d.m1_rvalid.value))

        assert valid == want, (
            f"Cycle {self.cycles}: rvalid {valid}, expected {want}"
        )

        # Sample coverage before the arbitration priority or FIFO count changes
        if self.watch:
            self.watch((t0, t1), want, m)

        # Only process the transaction belonging to the granted master
        if want != (0, 0):
            master = 0 if want[0] else 1
            we, addr, wdata = t0 if master == 0 else t1

            expect = None if we else m.read(addr)

            # Check read data only when the expected value is defined
            if expect is not None:
                rdata = int(
                    (d.m0_rdata if master == 0 else d.m1_rdata).value
                )

                assert rdata == expect, (
                    f"Cycle {self.cycles}: M{master} read {addr:#06x}, "
                    f"got {rdata:#010x}, expected {expect:#010x}"
                )

            # Update the model after checking the current transaction
            m.commit(master, we, addr, wdata)

        # Complete the transaction and wait for the next falling edge
        await RisingEdge(d.clk)
        await FallingEdge(d.clk)

        self.cycles += 1

    async def one(self, master, txn):
        """Run one transaction with the other master set to idle."""

        if master == 0:
            await self.cycle(txn, IDLE)
        else:
            await self.cycle(IDLE, txn)