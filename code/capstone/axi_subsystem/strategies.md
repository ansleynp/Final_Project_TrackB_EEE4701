# Strategies: Track B, Final Project Group 3

> Two strategies your team used on this design. A strategy is a way to find
> bugs, or a way to show that a kind of bug is not there. One that is part of
> your core counts. The two must be different, and the work behind both must be
> in your upload.

## Strategy 1: <its name>
**What it is, and why here.** <the strategy in one sentence, and the plan row that called for it>
**What we did.** <the files and tests in this upload where it lives>
**What it showed.** <a measured result: a bug, a score, a coverage change, a verdict>
```text
<paste the lines from your log that show it>
```
**What it cannot show.** <its limit on this design, in plain words>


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
<two or three sentences that compare the two, with a number on each side>