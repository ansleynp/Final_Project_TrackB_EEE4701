# Strategies: Track B, Final Project Group 3

> Two strategies your team used on this design. A strategy is a way to find
> bugs, or a way to show that a kind of bug is not there. One that is part of
> your core counts. The two must be different, and the work behind both must be
> in your upload.

## Strategy 1: Constrained-random testing
**What it is, and why here.** Constrained-random testing generates different combinations of valid transactions to check the behavior of both masters, the registers, and the FIFO (F1–F8).
**What we did.** In env/stimulus.py, we created a random transaction generator and used probe.py to measure the generated traffic. In test_random.py, we ran 2,000 random cycles and compared the results to the reference model. We used env/coverage.py to measure which situations were tested and added test_fifo_boundaries.py to test the FIFO boundary conditions more thoroughly.
**What it showed.** All 2,000 random cycles passed, and the random test alone covered 78 out of 86 coverage bins. All three crosses reached 100% coverage by cycle 600. The random test included 46 writes to a full FIFO and 7 reads from an empty FIFO.

```text
20025.00ns INFO     cocotb.axi_subsystem               Checked 2000 random cycles
20025.00ns INFO     cocotb.axi_subsystem                  bus.asks_x_next_up : <cocotb_coverage.coverage.CoverCross object at 0x793f69a02f60>, coverage=8, size=8
20025.00ns INFO     cocotb.axi_subsystem                  bus.fifo_occ_x_op : <cocotb_coverage.coverage.CoverCross object at 0x793f68898080>, coverage=6, size=6
20025.00ns INFO     cocotb.axi_subsystem                  bus.master_x_addr_x_op : <cocotb_coverage.coverage.CoverCross object at 0x793f688982f0>, coverage=32, size=32
20025.00ns INFO     cocotb.regression                  test_random_traffic passed
```

**What it cannot show.** Random testing does not guarantee that every possible sequence of transactions or combination of data values is tested, even when all coverage bins are reached.

## Strategy 2: Table driven isolation testing

**What it is, and why here.** Table-driven isolation testing uses a list of addresses to check that transactions in one region do not affect another region and that only the granted master receives a valid response (F5 and F6).

**What we did.** In test_isolation.py, we extended test_isolation_walk to include the FIFO and added test_response_visibility to check the response signals of both masters.

**What it showed.** All 16 register write combinations passed, with a total of 1,100 cycles checked during the isolation walk. Only the granted master received an asserted rvalid signal, but both masters could see the returned read data.
```text
14835.01ns INFO cocotb.axi_subsystem Region isolation passed: 1100 cycles checked
14835.01ns INFO cocotb.regression    test_isolation_walk passed
14900.01ns INFO cocotb.axi_subsystem Response validity checks passed
14900.01ns INFO cocotb.regression    test_response_visibility passed
```
**What it cannot show.** These tests do not cover every possible combination of addresses and data values or guarantee that data is private between masters.

## What each one found that the other could not
Constrained-random testing checked 2,000 cycles of different transactions and covered all 46 bins across the three crosses. Table-driven isolation testing specifically checked all 16 register write combinations over 1,100 cycles and showed that both masters could see the same read data, which the random test did not specifically check. Using both strategies allowed us to test a wide range of transactions while also checking specific behavior that random testing alone could miss.