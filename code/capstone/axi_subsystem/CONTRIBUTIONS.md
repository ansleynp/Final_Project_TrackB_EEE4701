# Contributions — Final Project Group 3 · Track B

<!-- Capstone, Milestones 1-4. Lives in your team repo root as CONTRIBUTIONS.md.
     ONE file per team, updated at every milestone — not written at the end.
     Delete every comment block before you submit. -->

> This file and the git history are cross-checked against each other, and
> against every member's confidential peer eval. Where the three disagree, the
> conversation happens *before* the Professionalism row is scored — so make
> them agree. A file written the night of M4 will not survive that check, and
> the way it fails is by being vague.

**Members:** Ansley Pennywitt (an855434) · Christian Reyes (ch784988)
**Repo:** https://github.com/ansleynp/Final_Project_TrackB_EEE4701.git
**Track:** AXI-Lite subsystem
**Last updated:** 12/9/26

---

## How to read this file

Each milestone section lists what each member owned, with the commits, files, or
tags that show it. "Helped with the testbench" is not a contribution record.
"Wrote the constrained-random sequence and its coverage bins — `tb/seq_rw.py`,
commits `a1b2c3d`..`e4f5g6h`" is.

Work that is genuinely shared gets its own row and says how it was shared
(pairing, review, a split you can describe). Do not inflate, and do not
flatten real differences into a polite fiction — an honest record of an uneven
milestone reads far better than a uniform one nobody believes.

---

## Whole-project summary

One row per member, across all four milestones. This is the row a reader checks
first, so it must be consistent with the four sections above.

| Member | Principal contributions (all four milestones) | Overall share |
|--------|-----------------------------------------------|--------------:|
| Ansley Pennywitt | Established the shared GitHub repository, configured the Eustis development environment, and validated the original smoke tests and released mutation pool. Integrated and validated the Track B Python reference model using the provided FIFO reference model and course guide. | TBD |
| Christian Reyes | Implemented constrained-random stimulus in env/stimulus.py and measured the generated traffic using probe.py. Developed the functional coverage model in env/coverage.py, the random test in test_random.py, and the FIFO boundary test in test_fifo_boundaries.py. Connected the existing isolation and reset tests to the coverage model. Generated the coverage results in coverage.yml and curve.csv. Created four custom mutants covering F1, F3, F7, and F8. Ran the combined regression and mutation tests. Completed the coverage analysis in closure.md and Strategy 1 in strategies.md. | 50% |


**The three things this team did that we would each defend in an interview:**

1.
2.
3.

## Non-code contributions

Real work that leaves a thin git trace — and is graded all the same. Cite the
artifact where one exists.

| Member | Contribution | Where it shows |
|--------|--------------|----------------|
| Ansley Pennywitt | Repository organization and development environment setup | Initial repository commit and successful Eustis setup |
| Ansley Pennywitt AND Chrisitan Reyes | Read the design specification and developed the verification plan, test matrix, and coverage goals. | vplan.md |
| Christian Reyes | Analyzed the random traffic distribution and identified areas that needed additional testing. | probe.py and closure.md |
| Christian Reyes | Analyzed functional coverage, identified missing coverage bins, and documented how they were closed. | coverage.yml, curve.csv, and closure.md |
| Christian Reyes | Analyzed the mutation results and documented the improvement in the hidden mutation score. | FINDINGS.md |


## AI assistance

Consistent with the course policy and your `ctm` record: name where an assistant
was used on capstone work, and who verified the output. The verifier is a named
person, always.

| Where | Used for | Verified by | Where the verification shows |
|-------|----------|-------------|------------------------------|
| Initial repository setup | AI assisted with organizing the starter repository, retaining required dependencies, and creating empty deliverable files. | Ansley Pennywitt | Successful compilation, 3/3 smoke tests passed, and 8/8 released mutants detected on Eustis |
| env/stimulus.py and probe.py | Helped adapt the random generator and measure the generated traffic. | Christian Reyes | Successful 2,000-cycle probe. |
| test_fifo_boundaries.py | Helped develop tests for overflow, underflow, data ordering, and pointer wraparound. | Christian Reyes | All 69 FIFO boundary test cycles passed. |



---

## Attestation

- [ ] Every claim above can be traced to the repo history.
- [ ] This file was updated at each milestone, not reconstructed at the end.
- [ ] Every member has read this file and agrees it is accurate.
- [ ] Each member has separately submitted their **confidential individual peer
      eval** — teammates' main contributions, an equity judgment, one sentence
      of evidence each — outside this repo, by the M4 deadline.

