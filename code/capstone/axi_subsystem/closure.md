# Coverage closure - Final Project Track B · Ansley Pennywitt, Chrisitan Reyes

> Coverage is a measure of what you *looked at*, never of what is *correct*.
> A closed model with a weak checker reports 100% and proves nothing. This file
> is the argument that your number means something — and the honest list of
> what it still cannot mean.

## 1. The number

| | |
|---|---|
| Coverpoints closed | 10/10 |
| Cross X1: Master requests × priority | 8/8 bins |
| Cross X2: FIFO occupancy × operation | 6/6 bins |
| Cross X3: Master × register address × operation | 32/32 bins |
| Target declared in my vplan | 100% |
| Reached | 100% (86/86 bins) |
| Vectors to closure | All random coverage bins closed by 600 cycles |
| Vectors soaked past closure | 1,400 additional random cycles |

**How the report was produced:**

```bash
make -C capstone/axi_subsystem SIM=icarus
```
The simulation used the default seed of `0xC0FFEE`. All 11 tests passed. The coverage results were exported to `coverage.yml`, and the coverage progress was recorded every 100 random cycles in `curve.csv`.

## 2. The convergence argument

**Shape of the curve:** The coverage increased quickly during the first few hundred random cycles. The arbitration cross reached 100% by cycle 100, and the register access cross reached 100% by cycle 200. The FIFO cross and FIFO status count took longer to close because they depended on reaching different FIFO occupancy levels. By cycle 600, all three crosses and the FIFO status count had reached 100%. The coverage remained at 100% for the rest of the random test.


**The last bins to close, and what it took:**

| Bin | Why it was rare | What I changed to hit it |
|-----|-----------------|--------------------------|
| FIFO operations at different occupancy levels | Random traffic spent more time with the FIFO near full than empty | Added a directed FIFO boundary test to deliberately fill and empty the FIFO |
| FIFO status reads at every count | The FIFO had to reach each count while a master requested a status read | Added status reads after FIFO pushes and pops in the boundary test |
| Region isolation | The random test did not specifically record completed isolation checks | Added coverage sampling to the directed isolation test |
| Reset conditions | The random test did not record the two reset conditions | Added coverage sampling to the directed reset test and checks for the initial reset state |

**Why I stopped where I stopped:**
We ran 2,000 random cycles even though the random coverage bins were closed by cycle 600. The additional 1,400 cycles allowed us to test more combinations of data and transaction sequences. This is important because some problems may not become visible until several transactions after the original error occurs. The complete regression passed all 11 tests, reached 100% functional coverage, and took 36.47 seconds to run locally.

## 3. Bin justification

Every `illegal` and `ignore` bin is a claim about the design. Each one needs an
authority — a line of `dut/specs/fifo.md`, or an argument you would defend.

| Bin | illegal / ignore | The claim | Authority (spec line, or the argument) |
|-----|------------------|-----------|----------------------------------------|
| None | N/A | All combinations in our three crosses are possible and should be covered. | SPEC.md - Arbitration, Address map, and FIFO sub-ports |

**Corner bins that are legal and must be covered, not excluded:**
Writing to a full FIFO and reading from an empty FIFO are both legal. According to SPEC.md, writes to a full FIFO are dropped and reads from an empty FIFO are ignored. Both conditions were included in our FIFO cross. The final coverage report recorded 50 writes while full and 11 reads while empty. All six bins in the FIFO cross were covered.

## 4. What the cross is aimed at

A cross earns its place only if the interaction is where a bug would hide.

**The bug our crosses is aimed at:**
| Cross | Bug it is aimed at |
|---|---|
| X1 - Master requests × priority | The wrong master receives a grant depending on the current priority and which masters are requesting access |
| X2 - FIFO occupancy × operation | The FIFO incorrectly accepts a write when full or changes its state when read while empty |
| X3 - Master × register address × operation | A master cannot correctly read or write a particular register |


**A bug it would *not* see, even fully closed:**
The arbitration cross does not guarantee that the masters will continue alternating correctly over a long period of time.

The FIFO cross does not guarantee that data is returned in the correct order.

The register cross does not guarantee that the correct data is stored or returned.

The coverage model only records that these situations occurred. The reference model and test checks are needed to determine whether the design behaved correctly.

## 5. Coverage vs. correctness — the blind spots

My model is closed and my suite is green. That still establishes nothing about:

1. **Unmapped addresses and unused FIFO offsets** — Reachability: These addresses are not included in the random stimulus because their expected behavior is not defined. Problems involving these addresses may not be detected.

2. **Data visibility between masters** — Observability: The tests verify that only the granted master receives an asserted rvalid signal. However, the isolation test showed that both masters can see the same read-data value. Complete data privacy between masters is not guaranteed.

3. **Specific transaction sequences** — Reachability: Every coverage bin was reached, but not every possible combination of consecutive transactions was tested. A problem that requires a particular sequence of reads, writes, or master requests may still go undetected.


**Transients in particular:** 
Our environment checks the grant signals, response signals, and read data at a specific point during each transaction. A brief incorrect signal change between these checks could go undetected if the signal returns to the correct value before it is checked. Additional signal monitoring or SystemVerilog assertions could help detect these problems.

## 6. Correlation with mutation

Cross-reference `FINDINGS.md`. The interesting case is divergence.

| | found / total |
|---|---|
| Before closing holes | 12/20 (60%) |
| After closing holes | 15/20 (75%) |

**Did closing holes raise the score?**

Yes. After adding constrained-random testing and FIFO boundary testing, three additional hard mutants were found. The hidden mutation score increased from 60% to 75%. Because the hidden mutants are not individually identified, we cannot determine which specific coverage bin or test caused each additional mutant to be found. Although we reached 100% functional coverage, five hidden mutants survived. This means that there may still be situations we did not test (reachability) or problems that our checks did not detect (observability).

---

- [x] Every `illegal` and `ignore` bin in section 3 cites an authority.
- [x] Section 5 names blind spots of this design, not of coverage in general.
- [x] The numbers here agree with `coverage.yml` and `FINDINGS.md`.
