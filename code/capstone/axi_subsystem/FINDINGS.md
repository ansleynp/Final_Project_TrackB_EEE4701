# FINDINGS — Final Project Track B · Ansley Pennywitt, Christian Reyes

> The number is the start of the argument, not the end of it. This file is
> where you say what the number means and what it does not cover.

## Score

| Pool | found | total | % |
|------|------:|------:|--:|
| released (practice) | 8 | 8 | 100% |
| Custom (Ansley) | 5 | 5 | 100% |
| Hidden (before random testing) | 15 | 20 | 75% |

**Command run:**

Released mutation pool:
```bash
python -m craft_mutate.mutate \
    --tb capstone/axi_subsystem \
    --sim icarus \
    --pool capstone/axi_subsystem/mutants_released.yaml \
    --dut-dir capstone/axi_subsystem
```

Custom mutation pool:
```bash
python -m craft_mutate.mutate \
    --tb capstone/axi_subsystem \
    --sim icarus \
    --pool capstone/axi_subsystem/mutants_mine.yaml \
    --dut-dir capstone/axi_subsystem
```

## Survivors

One row per mutant your suite did not find. `Reachable?` is the important
column: a survivor you never reached is a *stimulus* problem, a survivor you
reached but did not notice is a *checking* problem, and they have different
fixes.

| Mutant | What it changes | Reachable by my stimulus? | Observable by my checks? | Why it survived |
|--------|-----------------|---------------------------|--------------------------|-----------------|
| Hard survivor 1 | Unknown | Unknown | Unknown | Reachability or observability gap |
| Hard survivor 2 | Unknown | Unknown | Unknown | Reachability or observability gap |
| Very hard survivor 1 | Unknown | Unknown | Unknown | Reachability or observability gap |
| Very hard survivor 2 | Unknown | Unknown | Unknown | Reachability or observability gap |
| Very hard survivor 3 | Unknown | Unknown | Unknown | Reachability or observability gap |

There were no surviving mutants in the released or custom pools. The five surviving mutants were all from the hidden pool.

Gradescope provides the number of surviving mutants by difficulty but does not identify the individual mutants in the results available to us. Because of this, we cannot determine what each mutant changes or whether it survived because of a reachability or observability problem. The names used in the table are labels for the five unknown survivors.

## What I changed, and what it bought

| Change | Score before | Score after | Which survivors it caught |
|--------|-------------:|------------:|---------------------------|
| Added constrained-random testing, FIFO boundary testing, and coverage integration | 12/20 (60%) | 15/20 (75%) | Three additional hard mutants overall |

The additional tests increased the hidden mutation score by 15 percentage points. The random test checked 2,000 cycles of different transactions, and the FIFO boundary test checked 69 cycles focused on full and empty conditions, data ordering, and pointer wraparound. Since these changes were submitted together, we cannot determine which individual test was responsible for finding each additional mutant.

## Residual risk

What this suite still cannot catch, stated plainly. Name a fault class, not a
mutant id — the pool is a sample, not the population.

1. **Reachability:** Some problems may require a specific sequence of master requests, register accesses, or FIFO operations that was not generated during our tests.

2. **Reachability:** The random tests do not include unmapped address regions, unused FIFO offsets, or writes to the FIFO status register because their behavior is not clearly defined in the specification.

3. **Observability:** The environment checks signals at specific points during each transaction. Brief incorrect changes between these checks may not be detected.

4. **Observability:** The tests check that only the granted master receives a valid response, but both masters can see the returned read data. Complete data privacy between masters is not verified.

**If I had another day:** I would add assertions to continuously check the arbitration and response signals. Our current tests check these signals at specific points during each transaction, so additional monitoring could help detect incorrect signal changes that the existing checks miss.