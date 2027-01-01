# Run and Submission Instructions

## 1. Prerequisites

Use the versions specified by the AlphaLab repository:

- Git
- Python 3.12 recommended (the project declares Python >=3.10)
- Node.js 22.18 or later (see `apps/desktop/.node-version` / root `.node-version`)
- npm

## 2. Install the project

From the repository root, open Windows PowerShell:

```powershell
python -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install --upgrade pip
python -m pip install -e ".[app,dev,rq]"
npm --prefix apps/desktop ci
```

If PowerShell blocks activation, run the venv interpreter directly in the commands below instead of activating it.

## 3. Run the automated tests

```powershell
python -m pytest tests/risk/test_protective_put.py tests/api/test_hedging_api.py -q
```

Then run the repository-wide Python suite:

```powershell
python -m pytest -q
```

Build the React application and run the frontend tests:

```powershell
npm --prefix apps/desktop run build:web
npm --prefix apps/desktop test
```

Record the actual date, commands, exit codes and test counts in the contribution log. Do not claim a test passed if it was not run successfully.

## 4. Reproduce the numerical experiment

```powershell
python scripts/run_protective_put_demo.py --paths 50000 --seed 20270101 --output outputs/protective_put_demo.json
```

The script writes the full JSON result. The same inputs and seed should reproduce the same output. A holdout sample uses seed 20270102.

## 5. Launch AlphaLab

Build the web client and start the backend:

```powershell
npm --prefix apps/desktop run build:web
python -m alphalab.cli dev serve
```

Open `http://127.0.0.1:8000/app/`. The new **Protective Put Hedging** workbench is available in the Trading category. The API endpoint is `POST http://127.0.0.1:8000/api/hedging/protective-put`; interactive API documentation is at `http://127.0.0.1:8000/docs`.

No broker connection or RQData credentials are required to run the protective-put simulation. The feature uses entered assumptions and a local seeded simulation.

## 6. Demonstration sequence

1. Open the Protective Put Hedging workbench.
2. Keep the default baseline inputs and click **Run hedge evaluation**.
3. Explain that the option premium is BSM-priced and the return distribution is generated using GBM.
4. Compare unhedged and hedged VaR/CVaR and mean return.
5. Show the deterministic -30% and -20% stress rows.
6. Change the hedge ratio from 50% to 100%, rerun, and explain the protection/cost trade-off.
7. Change volatility from 25% to 30%, rerun, and show that the put premium rises.
8. Explain the independent-seed holdout and the limitations: synthetic data, constant volatility, terminal-only payoff, no live quotes or execution.

## 7. Before uploading

- Run the Python and frontend tests on the machine used for the final build.
- Save actual test logs or terminal output under `evidence/`.
- Confirm the final report's numerical tables match the generated JSON.
- Fill in the real student name, GitHub repository URL, branch, commit hashes, pull request links, peer-review links and actual individual contributions in `CONTRIBUTION_LOG.md`.
- Keep the AI disclosure accurate and consistent with the course policy.
- Include any required progress-presentation evidence and the final demo recording if requested by the instructor.
- Create one ZIP containing the report, source changes, tests, run guide, contribution log, and evidence.
- Upload the ZIP to `submission.acetoken.net` by the deadline posted by the instructor.
- Reopen/download the uploaded submission if the portal allows it and verify that the ZIP is not corrupt and contains the expected files.

## 8. GitHub workflow

The supplied ZIP does not include `.git` metadata. Use your existing GitHub clone to apply these source changes if you have one. Otherwise clone the correct course repository, copy the changed files into it, review the diff, and commit/push through your normal course workflow. Do not invent commit hashes or GitHub contribution links.
