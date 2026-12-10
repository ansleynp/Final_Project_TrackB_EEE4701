# Track B - AXI Interconnect Subsystem

## Code Reuse

| File | Status | Description |
|------|--------|-------------|
| env/bus_model.py | Kept | Based on the provided Track B guide. The original functionality was kept, with changes to the comments and description. |
| env/bus_env.py | Changed | Based on the Track B guide. Modified reset handling to prevent multiple clock generators and simplified comments. |
| test_directed.py | Changed | Extended the initial directed test from the Track B guide and added arbitration corner-case and reset tests. |
| Makefile | Changed | Added the new directed test module. |
| test_isolation.py | Changed | Extended the isolation test from Section 8 of the Track B guide to include FIFO isolation and read-data visibility between masters. |
| env/stimulus.py | Kept | Used the random stimulus from the Track B guide with updated comments. |
| probe.py | Changed | Added request counts, FIFO count bins, and a configurable random seed. |
| env/coverage.py | Changed | Added register access, FIFO status, isolation, and reset coverage to the model from the Track B guide. |
| test_random.py | Changed | Used the random test from the guide and added coverage tracking for the new coverpoints. |
| test_fifo_boundaries.py | New | Added directed tests for FIFO full and empty conditions, overflow, underflow, and pointer wraparound. |