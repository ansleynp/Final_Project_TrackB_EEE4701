"""
Constrained-random stimulus for the Track B interconnect subsystem.

Generates random transactions for both masters while following
the address map in SPEC.md. Changes how often each master
requests access to test different traffic conditions.

Based on Section 4 of the Track B guide.
"""

import vsc

from env.bus_env import IDLE
from env.bus_model import FIFO

# Request percentages for master 0 and master 1
SHAPES = [
    (50, 50),
    (100, 100),
    (100, 0),
    (0, 100)
]


@vsc.randobj
class Req:
    """Generate a random transaction for one master."""

    def __init__(self):
        self.req = vsc.rand_bit_t(1)
        self.we = vsc.rand_bit_t(1)
        self.region = vsc.rand_bit_t(4)
        self.word = vsc.rand_bit_t(2)
        self.wdata = vsc.rand_bit_t(32)
        self.roll = vsc.rand_uint8_t()

        # Request percentage set by the test
        self.busy = vsc.uint8_t(50)

    @vsc.constraint
    def legal_c(self):
        # Only allow REG0, REG1, and FIFO accesses
        self.region < 3

        with vsc.implies(self.region == FIFO):

            # Only allow the FIFO data and status ports
            self.word < 2

            # The FIFO status register is read only
            with vsc.implies(self.word == 1):
                self.we == 0

    @vsc.constraint
    def shape_c(self):
        # Generate a value between 0 and 99
        self.roll < 100

        # Randomize the roll before determining the request
        vsc.solve_order(self.roll, self.req)
        self.req == (self.roll < self.busy)

    def txn(self):
        """Convert the random values into a bus transaction."""

        if not int(self.req):
            return IDLE

        # Build the address using the region and word index
        addr = (int(self.region) << 12) | (int(self.word) << 2)

        return (int(self.we), addr, int(self.wdata))


def traffic(cycles, every=50):
    """Generate transactions for both masters."""

    r0, r1 = Req(), Req()

    for c in range(cycles):

        # Change the request percentages every 50 cycles
        if c % every == 0:
            r0.busy, r1.busy = SHAPES[(c // every) % len(SHAPES)]

        # Generate independent transactions for both masters
        r0.randomize()
        r1.randomize()

        yield r0.txn(), r1.txn()