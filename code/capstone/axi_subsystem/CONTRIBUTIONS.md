# Contributions — Final Project Group 3 · Track B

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
| Ansley Pennywitt | Established the GitHub repository and configured the Eustis development environment. Validated the original smoke tests and released mutants. Implemented the shared reference model and verification environment in env/bus_model.py and env/bus_env.py. Developed directed tests for arbitration, reset, and address aliasing in test_directed.py. Developed region isolation and response visibility tests in test_isolation.py. Completed linting and documented two lint waivers. Created five custom mutants covering F2, F4, F5, F6, and F9. Completed Strategy 2 in strategies.md. | 50% |
| Christian Reyes | Implemented constrained-random stimulus in env/stimulus.py and measured the generated traffic using probe.py. Developed the functional coverage model in env/coverage.py, the random test in test_random.py, and the FIFO boundary test in test_fifo_boundaries.py. Connected the existing isolation and reset tests to the coverage model. Generated the coverage results in coverage.yml and curve.csv. Created four custom mutants covering F1, F3, F7, and F8. Ran the combined regression and mutation tests. Completed the coverage analysis in closure.md and Strategy 1 in strategies.md. | 50% |

**The three things this team did that we would each defend in an interview:**

1. Developed a shared verification environment that checks the behavior of the design against a Python reference model.

2. Reached 100% functional coverage by combining constrained-random testing with directed testing.

3. Detected all eight released mutants, all nine custom mutants, and 15 out of 20 hidden mutants while identifying the remaining limitations of our tests.

## Non-code contributions

Real work that leaves a thin git trace — and is graded all the same. Cite the
artifact where one exists.

| Member | Contribution | Where it shows |
|--------|--------------|----------------|
| Ansley Pennywitt | Organized the repository and configured the development environment. | Repository history and README.md |
| Ansley Pennywitt and Christian Reyes | Reviewed the design specification and developed the verification plan, test matrix, and coverage goals. | vplan.md |
| Ansley Pennywitt | Reviewed lint warnings and documented the isolation and security findings. | lint_waivers.vlt and strategies.md |
| Christian Reyes | Analyzed the random traffic distribution and identified areas that needed additional testing. | probe.py and closure.md |
| Christian Reyes | Analyzed functional coverage, identified missing coverage bins, and documented how they were closed. | coverage.yml, curve.csv, and closure.md |
| Christian Reyes | Analyzed the mutation results and documented the improvement in the hidden mutation score. | FINDINGS.md |
| Ansley Pennywitt and Christian Reyes | Reviewed the design specification and developed the verification plan, test matrix, and coverage goals. | vplan.md |
| Ansley Pennywitt and Christian Reyes | Worked together to prepare the final report, summarize the verification results, and identify remaining risks. | REPORT.pdf |

## AI assistance

Consistent with the course policy and your `ctm` record: name where an assistant
was used on capstone work, and who verified the output. The verifier is a named
person, always.

| Where | Used for | Verified by | Where the verification shows |
|-------|----------|-------------|------------------------------|
| Initial repository setup | AI assisted with organizing the starter repository, retaining required dependencies, and creating empty deliverable files. | Ansley Pennywitt | Successful compilation, 3/3 smoke tests passed, and 8/8 released mutants detected on Eustis |
| env/stimulus.py and probe.py | Helped adapt the random generator and measure the generated traffic. | Christian Reyes | Successful 2,000-cycle probe. |
| test_fifo_boundaries.py | Helped develop tests for overflow, underflow, data ordering, and pointer wraparound. | Christian Reyes | All 69 FIFO boundary test cycles passed. |
| README.md, closure.md, FINDINGS.md, strategies.md, and CONTRIBUTIONS.md | Helped to organize our thoughts and better explain the documentation. | Ansley Pennywitt and Christian Reyes | Simulation logs, coverage files, mutation results, and Gradescope results. |

---

## Attestation

- [x] Every claim above can be traced to the repo history.
- [x] This file was updated at each milestone, not reconstructed at the end.
- [x] Every member has read this file and agrees it is accurate.
- [ ] Each member has separately submitted their **confidential individual peer
      eval** — teammates' main contributions, an equity judgment, one sentence
      of evidence each — outside this repo, by the M4 deadline.

