# AlphaLab Individual Final Project Submission

This folder contains the full AlphaLab source tree with the protective-put risk-control extension, project documentation, tests, reproducible numerical output, final report and demo materials.

## Start here

1. Read `submission/01_Project_Report.pdf`.
2. Follow `submission/04_Run_Instructions.md` to install, test and launch AlphaLab.
3. Use `submission/02_Final_Demo_Slides.pptx` and `submission/05_Demo_Script.md` for the final demonstration and defence.
4. Complete `submission/03_Contribution_Log.md` with your real student details, GitHub links, commit hashes, peer-review details and truthful AI disclosure.
5. Re-run the full Python test suite and frontend build on your machine. The build environment used to prepare this package did not have `pyarrow` or frontend `node_modules`; 12 isolated numerical tests and an isolated API-router smoke test did pass. See `submission/07_Test_Evidence/` and the report for exact scope.
6. Upload the completed single ZIP to `submission.acetoken.net` by the deadline posted by your instructor.

## Package map

- `alphalab/risk/protective_put.py`: numerical engine.
- `apps/api/routers/hedging.py`: API route.
- `apps/desktop/src/widgets/risk/ProtectivePutWorkbench.tsx`: React UI.
- `tests/risk/` and `tests/api/test_hedging_api.py`: tests.
- `scripts/run_protective_put_demo.py`: reproducible JSON generator.
- `docs/final-project/`: full report source, architecture, run guide and defence script.
- `submission/`: clean, numbered hand-in materials.

**Important:** the uploaded repository ZIP did not contain `.git` metadata. Do not claim GitHub commits or contributions until you apply these changes in your actual Git clone and record the real links.
