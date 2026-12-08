"""
Reference model for the Track B AXI interconnect subsystem.

Models the expected behavior of the arbiter, register banks,
and FIFO based on SPEC.md. Determines which master receives
a grant, predicts read data, and updates the expected state
after each transaction.

Used by the verification environment to compare expected
results against the actual DUT outputs.

Based on the Track B guide and the provided CRAFT FifoModel.
"""

from models.fifo_model import FifoModel

# Address regions
REG0, REG1, FIFO = 0, 1, 2

# FIFO addresses
FIFO_DATA, FIFO_STAT = 0x2000, 0x2004


class BusModel:
    def __init__(self):
        self.reset()

    def reset(self):
        # Master 1 has priority after reset
        self.last = 0

        # Clear both register banks
        self.regs = {REG0: [0] * 4, REG1: [0] * 4}

        # Create an empty 32-bit FIFO with a depth of 8
        self.fifo = FifoModel(32, 8)

    def grant(self, req0, req1):
        """Determine which master receives the grant."""

        if self.last == 0:
            return (int(req0 and not req1), int(req1))

        return (int(req0), int(req1 and not req0))

    def read(self, addr):
        """Return the expected read data."""

        region = (addr >> 12) & 0xF
        word = (addr >> 2) & 3

        # Read from either register bank
        if region in self.regs:
            return self.regs[region][word]

        # Read the FIFO status register
        if region == FIFO and word == 1:
            f = self.fifo
            return (f.count << 2) | (int(f.full) << 1) | int(f.empty)

        # Read the first value in the FIFO
        if region == FIFO and word == 0 and not self.fifo.empty:
            return self.fifo.head

        # The specification does not define the read value
        return None

    def commit(self, master, we, addr, wdata):
        """Update the model after a granted transaction."""

        region = (addr >> 12) & 0xF
        word = (addr >> 2) & 3

        # Write to the selected register
        if we and region in self.regs:
            self.regs[region][word] = wdata & 0xFFFFFFFF

        # Push or pop data from the FIFO
        if region == FIFO and word == 0:
            self.fifo.step(
                wr_en=we,
                wr_data=wdata,
                rd_en=not we
            )

        # Update the arbitration priority
        self.last = master