# Final Project Track B

EEE 4701 / EEE 5703 - Interconnect verification. This is a trimmed copy of the course CRAFT student packet, preserving the original Track B directory and shared library paths. The provided RTL, smoke tests, Makefile, released mutation pool and retained course libraries are unchanged. See the course's updated final-project packet and Track B guide for requirements.

## Getting started (Eustis)

From the repository root:

```bash
source /opt/course/cocotb-env/bin/activate
mkdir -p "$HOME/.vvtemp"
export TMPDIR="$HOME/.vvtemp"
cd code
export PYTHONPATH="$PWD/lib"
make -s -C capstone/axi_subsystem SIM=icarus
```

The course guide reports three passing smoke tests. Run the released mutation pool from `code/`:

```bash
python -m craft_mutate.mutate --tb capstone/axi_subsystem --sim icarus \
    --pool capstone/axi_subsystem/mutants_released.yaml \
    --dut-dir capstone/axi_subsystem
```

For local Linux/WSL development, use the manual installation path in `INSTALL.md` and the original `code/requirements.txt`. Install Icarus Verilog, Verilator, Make and the pinned Python environment. Use the same commands above after activating your local environment instead of the Eustis environment. The original `INSTALL.md` and `CONVENTIONS.md` are retained for reference, but full-course Nix, `just`, ALU checks and unrelated examples are deliberately omitted. Use the direct Track B commands above instead. Eustis is the canonical environment for comparing results.

## Team work

All verification and deliverables belong in `code/capstone/axi_subsystem/`. The new Python files and strategy/project README are empty placeholders; the Markdown deliverable starters are not completed. The blank REPORT.pdf must be replaced with the actual report. The original Makefile runs only `test_smoke` until the new tests are implemented; add their module names to `MODULE` at that time.

## Gradescope submission (when complete)

From `code/`:

```bash
cd capstone/axi_subsystem
zip -r ../track-b-upload.zip . -x 'sim_build*' '*__pycache__*' 'results.xml' '*.vcd' '*.fst'
```

Submit the generated ZIP, not the full GitHub repository. Ensure all required evidence and completed deliverables are included at the ZIP top level. Generated coverage and lint files are not present in this starter and must be collected later. See the updated final-project packet for the authoritative submission requirements.
