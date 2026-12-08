# Verification plan — AXI-Lite subsystem

**Author: Ansley Pennywitt, Chrisitian Reyes ** **Spec version: Track B SPEC.md** **Date: 12/8/26**

## 1. Scope

**In scope:** The goal of this project is to verify that the AXI interconnect subsystem works as described in SPEC.md. This includes the round-robin arbiter, address decoding, register reads and writes, FIFO operations, reset behavior, and isolation between the different regions. We will use directed and constrained-random tests along with a Python reference model to check the behavior of the design.
**Out of scope:** We will not be verifying the full AXI protocol, hardware timing, different parameter configurations, or performing formal verification. The FIFO will be tested through the interconnect rather than by itself.
**Assumptions about the environment:** The data width is 32 bits, the address width is 16 bits, and the FIFO depth is 8. The design uses a single clock and an active-low synchronous reset. Only one master can complete a transaction per clock cycle. Read data is checked before the rising clock edge. Writes and changes to the FIFO occur on the rising clock edge. If a master does not receive a grant, it must request again if it still needs to complete the transaction. Read data will only be checked when the specification defines what the expected value should be.

## 2. Feature list

One row per behavior the spec requires. `Req` cites a line or section of the
spec — if you cannot cite one, that is a spec gap and it belongs in section 5.

| ID | Feature | Req | Priority | How it is verified |
|----|---------|-----|----------|--------------------|
| F1 | Both masters can read and write all registers in REG0 and REG1 | Address map| H | Directed and random register tests |
| F2 | Only one master can receive a grant at a time. Neither master receives a grant when there are no requests | Arbitration | H | Check both grant signals |
| F3 | If only one master requests access, that master receives the grant | Arbitration | H | Test each master requesting on its own |
| F4 | When both masters request access continuously, the grants alternate. Master 1 has priority after reset | Arbitration | H | Test both masters requesting at the same time |
| F5 | A write to one register or region does not incorrectly change another register or region | Address map, Properties worth proving | H | Region isolation tests and reference model checks |
| F6 | Only the master that receives the grant has its rvalid signal asserted | Master interface, Arbitration | H | Check both masters' grant and rvalid signals |
| F7 | FIFO writes add data and FIFO reads return data in the correct order. Writes when full and reads when empty are ignored | FIFO sub-ports, FIFO specification | H | FIFO boundary tests and reference model checks |
| F8 | The FIFO status register correctly reports the count, full flag, and empty flag. Reading the status does not change the FIFO | FIFO sub-ports | H | Compare the FIFO status to the expected values |
| F9 | Reset clears all registers, empties the FIFO, and restores the initial arbitration priority | Reset | H | Test reset at startup and after transactions |

## 3. Coverage model

Coverpoints and their bins. A cross earns its place only if the interaction is
where a bug would hide — say which bug.

| ID | Coverpoint | Bins | Why these bins |
|----|-----------|------|----------------|
| C1 | Master requests | Neither, M0 only, M1 only, both | Makes sure all request combinations are tested |
| C2 | Master priority | M0, M1 | Makes sure both arbitration priority states are tested |
| C3 | Master accessing registers | M0, M1 | Makes sure both masters can access the registers |
| C4 | Register address | All eight register addresses | Makes sure every register is accessed |
| C5 | Register operation | Read, write | Makes sure both reads and writes are tested |
| C6 | FIFO occupancy before a data transaction | Empty (0), partial (1–7), full (8) | Makes sure the FIFO is tested at different levels of occupancy |
| C7 | FIFO data operation | Push, pop | Makes sure data is both added to and removed from the FIFO |
| C8 | FIFO count during status reads | 0 through 8 | Makes sure the status is correct at every possible count |
| C9 | Region isolation | REG0 to REG1, REG0 to FIFO, REG1 to REG0, REG1 to FIFO, FIFO to REG0, FIFO to REG1 | Makes sure transactions in one region do not affect another region |
| C10 | Reset | Initial reset, reset after active transactions with stored register and FIFO data | Makes sure reset works both at startup and after the design has been used |

**Crosses**

| ID | Cross | The interaction it is aimed at |
|----|-------|-------------------------------|
| X1 | Master requests × master priority (C1 × C2) | Makes sure all request combinations are tested with both priority states. There are 8 combinations |
| X2 | FIFO occupancy × FIFO operation (C6 × C7) | Makes sure reads and writes are tested when the FIFO is empty, partially full, and full. There are 6 combinations |
| X3 | Master × register address × operation (C3 × C4 × C5) | Makes sure both masters read and write every register. There are 32 combinations |

**Illegal / ignore bins:** 
All combinations in the three crosses are possible and should be tested.
Writing to a full FIFO and reading from an empty FIFO are included because the specification defines how the design should handle these situations.
Register coverage will only be collected when a register transaction is granted. FIFO operation coverage will only be collected when a FIFO data-port transaction is granted. The FIFO count will be taken before the transaction changes it.
Simultaneous FIFO pushes and pops are excluded because the interconnect only allows one transaction per clock cycle.
Unmapped addresses, unused FIFO offsets, writes to the FIFO status register, and nonstandard addresses will not be included in the required legal coverage. Some of these situations may be tested separately to better understand the design.

## 4. Test matrix

Every feature maps to at least one test; every test traces back to a feature.
An untraceable test is a test nobody can defend.

| Test | Features | Kind | Pass criterion |
|------|----------|------|----------------|
| test_arbitration | F2, F4, F6 | Directed (provided) | Grants alternate correctly, and only the granted master receives a valid response |
| test_registers | F1 | Directed (provided) | The values written to the registers are read back correctly |
| test_fifo | F7, F8 | Directed (provided) | FIFO data is returned in the correct order, and the status is correct |
| test_first_cycles | F1, F2, F3, F4, F6, F7, F8 | Directed | Basic transactions match the expected results from the reference model |
| test_arbitration_corner_cases | F2, F3, F4, F6 | Directed | All request combinations produce the correct grants and rvalid signals. The arbitration priority is maintained correctly between transactions |
| test_reset | F9 | Directed | Reset clears all stored data and restores the initial arbitration priority |
| test_isolation_walk | F1, F5, F6, F7, F8 | Directed | Writes only affect the intended register or FIFO. All other registers and regions remain unchanged. Only the granted master receives a valid response |
| test_random_traffic | F1–F8 | Constrained random | The actual results match the expected results from the reference model throughout the test |
| test_fifo_boundaries | F7, F8 | Directed | The FIFO works correctly when filling, draining, writing while full, reading while empty, and wrapping around its storage locations |
| test_response_visibility | F6 | Directed | Only the granted master receives a valid response. Read-data visibility of the losing master is observed and documented |
| test_address_aliasing | F1, F5, F7, F8 | Directed | Verify address decoding when unused address bits are changed |

## 5. Risk and spec ambiguity

| # | Ambiguity or risk | Where in the spec | How I resolved it | Residual |
|---|-------------------|-------------------|-------------------|----------|
| 1 | The behavior of unmapped address regions is not clearly defined | Address map | Use mapped addresses for the main tests and investigate unmapped addresses separately | The expected behavior of unmapped addresses is not fully known |
| 2 | The FIFO offsets 0x8 and 0xC are not defined | FIFO sub-ports | Use the defined FIFO data and status addresses for the main tests | Behavior at unused FIFO offsets is not guaranteed |
| 3 | The specification does not define the data returned when reading from an empty FIFO | FIFO sub-ports | Check that the FIFO stays empty instead of checking the returned data. Also check that later FIFO operations still work | The returned data from an empty FIFO is not verified |
| 4 | Writing to the FIFO status register is not clearly defined | FIFO sub-ports | Do not include status writes in the main random stimulus. Investigate them separately | The expected behavior of status writes is unclear |
| 5 | Some address bits are not used by the address decoder, which allows different addresses to select the same register | Address map | Use the listed register addresses for the main tests and investigate address aliasing separately | Not every possible address will be tested |
| 6 | Both masters receive the same read-data signal, but only one receives an asserted rvalid signal | Master interface, Arbitration | Check that only the granted master receives a valid response and document what the other master can see | Complete data privacy between masters is not guaranteed |
| 7 | The FIFO supports simultaneous reads and writes, but the interconnect only allows one transaction at a time | Arbitration, FIFO specification | Test FIFO operations through the interconnect | Simultaneous FIFO reads and writes are not verified |
| 8 | Random testing may not reach every FIFO boundary condition | FIFO sub-ports |Use directed tests to fill and empty the FIFO and test full and empty conditions | Random testing alone may miss some situations | 
| 9 | High coverage and mutation scores do not guarantee that the design has no bugs | General verification limitation | Use both directed and random testing and investigate any remaining coverage holes or surviving mutants | There may still be bugs that our tests do not detect |

## 6. Closure criteria

State the numbers *before* you start, so closure is a measurement and not a
negotiation.

- Functional coverage target: **100%** of the model in section 3
- Mutation target: **20/20** on the hidden pool
- Assertions: Python checks will be used to compare the expected and actual behavior. No separate SystemVerilog assertions or formal verification are planned.
- What I will report as **not verified**: This plan does not verify the full AXI protocol, hardware timing, different parameter configurations, simultaneous FIFO reads and writes, or complete data privacy between masters. Any remaining coverage holes or behavior that is not clearly defined in the specification will be documented in the final report.