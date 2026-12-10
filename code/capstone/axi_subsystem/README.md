# Track B - AXI Interconnect Subsystem

## Running the Tests

On Eustis, activate the course environment:

```bash
source /opt/course/cocotb-env/bin/activate
```

From the code directory, set the Python library path:

```bash
export PYTHONPATH="$PWD/lib"
```

Run the complete test suite:

```bash
make -s -C capstone/axi_subsystem SIM=icarus
```

This runs all 11 tests and generates the functional coverage results in `coverage.yml` and the coverage progression in `curve.csv`.

## Random Seed

The default random seed is `0xC0FFEE`. The random test runs for 2,000 cycles.

A different seed can be used by running:

```bash
SEED=1 make -s -C capstone/axi_subsystem SIM=icarus
```

## Code Reuse

| File | Status | Description |
|------|--------|-------------|
| axi_subsystem.sv | Kept | The original design was not modified. |
| fifo.sv | Kept | The original FIFO design was not modified. |
| test_smoke.py | Kept | Used the original smoke tests without changes. |
| mutants_released.yaml | Kept | Used the original released mutation pool without changes. |
| env/__init__.py | Kept | Used the empty file from the guide to make env a Python package. |
| env/bus_model.py | Kept | Based on the Track B guide. The original functionality was kept, with changes to the comments and description. |
| env/bus_env.py | Changed | Modified reset handling to prevent multiple clock generators and simplified the comments. |
| env/stimulus.py | Kept | Used the random stimulus from the Track B guide with updated comments. |
| env/coverage.py | Changed | Added register access, FIFO status, isolation, and reset coverage to the original coverage model. |
| probe.py | Changed | Added individual master request counts, FIFO count bins, and a configurable seed. |
| test_final.py | Replaced | Separated the tests from the guide into directed, random, isolation, and FIFO boundary test files. |
| test_directed.py | Changed | Extended the directed tests from the guide and added arbitration, reset, and address aliasing tests. |
| test_random.py | Changed | Used the random test from the guide and added coverage tracking for the additional coverpoints and cross. |
| test_isolation.py | Changed | Extended the isolation test to include the FIFO, read-data visibility between masters, and isolation coverage. |
| test_fifo_boundaries.py | New | Added tests for FIFO overflow, underflow, data ordering, pointer wraparound, and recovery. |
| mutants_mine.yaml | Replaced | Created nine custom mutants, one for each feature in the verification plan. |
| lint_waivers.vlt | Changed | Added waivers for the two warnings found during linting, with a reason for each waiver. |
| Makefile | Changed | Added all four new test modules to the simulation. |