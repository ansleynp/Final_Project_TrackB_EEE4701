"""
Functional coverage for the Track B interconnect subsystem.

Tracks arbitration, register accesses, FIFO operations, isolation,
and reset behavior based on the coverage model in vplan.md.

Based on Section 5 of the Track B guide.
"""

from cocotb_coverage.coverage import CoverCross, CoverPoint, coverage_db

from env.bus_model import FIFO_DATA, FIFO_STAT


# Request combinations for both masters
ASKS = {
    (0, 0): "nobody",
    (1, 0): "m0 only",
    (0, 1): "m1 only",
    (1, 1): "both"
}

# All eight register addresses
REG_ADDRS = [
    0x0000, 0x0004, 0x0008, 0x000C,
    0x1000, 0x1004, 0x1008, 0x100C
]

# Isolation checks between the three regions
REGIONS = [
    "REG0->REG1",
    "REG0->FIFO",
    "REG1->REG0",
    "REG1->FIFO",
    "FIFO->REG0",
    "FIFO->REG1"
]


# C1, C2, X1: Request combinations and arbitration priority
@CoverPoint("bus.asks",
            xf=lambda asks, next_up: ASKS[asks],
            bins=list(ASKS.values()))
@CoverPoint("bus.next_up",
            xf=lambda asks, next_up: next_up,
            bins=[0, 1])
@CoverCross("bus.asks_x_next_up",
            items=["bus.asks", "bus.next_up"])
def sample_arbiter(asks, next_up):
    """Sample the requests and current master priority."""


# C6, C7, X2: FIFO occupancy and operation
@CoverPoint("bus.fifo_occ",
            xf=lambda count, we: "empty" if count == 0 else
            "full" if count == 8 else "partial",
            bins=["empty", "partial", "full"])
@CoverPoint("bus.fifo_op",
            xf=lambda count, we: we,
            bins=[1, 0],
            bins_labels=["push", "pop"])
@CoverCross("bus.fifo_occ_x_op",
            items=["bus.fifo_occ", "bus.fifo_op"])
def sample_fifo(count, we):
    """Sample FIFO occupancy before a push or pop."""


# C3, C4, C5, X3: Master, register address, and operation
@CoverPoint("bus.reg_master",
            xf=lambda master, addr, we: master,
            bins=[0, 1])
@CoverPoint("bus.reg_addr",
            xf=lambda master, addr, we: addr,
            bins=REG_ADDRS)
@CoverPoint("bus.reg_op",
            xf=lambda master, addr, we: we,
            bins=[0, 1],
            bins_labels=["read", "write"])
@CoverCross("bus.master_x_addr_x_op",
            items=["bus.reg_master", "bus.reg_addr", "bus.reg_op"])
def sample_register(master, addr, we):
    """Sample granted register reads and writes."""


# C8: FIFO count during status reads
@CoverPoint("bus.status_count",
            xf=lambda count: count,
            bins=list(range(9)))
def sample_status(count):
    """Sample the FIFO count when reading its status."""


# C9: Isolation between different peripheral regions
@CoverPoint("bus.isolation",
            xf=lambda source, target: f"{source}->{target}",
            bins=REGIONS)
def sample_isolation(source, target):
    """Record a completed region isolation check."""


# C10: Reset conditions
@CoverPoint("bus.reset",
            xf=lambda context: context,
            bins=["initial", "after_traffic"])
def sample_reset(context):
    """Record the reset condition being tested."""


def sample(reqs, grants, model):
    """Collect coverage for the current transaction cycle."""

    # Sample arbitration even when neither master requests access
    asks = (
        int(reqs[0] is not None),
        int(reqs[1] is not None)
    )

    sample_arbiter(asks, 1 - model.last)

    # Only collect transaction coverage for the granted master
    if grants != (0, 0):
        master = 0 if grants[0] else 1
        we, addr, wdata = reqs[master]

        # Sample register accesses
        if addr in REG_ADDRS:
            sample_register(master, addr, we)

        # Sample FIFO occupancy before the transaction completes
        elif addr == FIFO_DATA:
            sample_fifo(model.fifo.count, we)

        # Sample the count during FIFO status reads
        elif addr == FIFO_STAT and not we:
            sample_status(model.fifo.count)


def pct(name):
    """Return the coverage percentage for a coverpoint or cross."""

    return coverage_db[name].cover_percentage