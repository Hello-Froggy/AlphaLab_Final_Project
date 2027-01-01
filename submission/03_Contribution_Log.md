# Individual Contribution Log

> Complete every bracketed field with truthful details before submission. The provided repository ZIP did not include Git metadata, so no commit history or GitHub contribution links can be inferred here.

## Student and repository

- Student name: [FULL NAME]
- Student number: [STUDENT NUMBER]
- GitHub repository: [REPOSITORY URL]
- Working branch: [BRANCH]
- Final commit: [COMMIT HASH]
- Pull request: [PULL REQUEST URL, IF USED]

## Work completed

| Area | Individual work performed | Evidence |
|---|---|---|
| Financial objective and methodology | [Describe your own analysis and decisions] | [Report section / commit / notes] |
| Python risk engine | Added BSM European put pricing, whole-contract sizing, costs, seeded GBM outcomes, VaR/CVaR, stress and sensitivity analysis | [Commit hash / file links] |
| Backend integration | Added typed FastAPI protective-put endpoint and input validation | [Commit hash / file links] |
| Frontend integration | Added Protective Put Hedging workbench and result tables | [Commit hash / file links] |
| Testing and validation | [Record tests actually run and outcomes] | [CI run / log link] |
| Documentation and demo | [Describe report, run guide and presentation work] | [File links] |

## Test execution record

| Date/time | Command | Environment | Actual result | Evidence location |
|---|---|---|---|---|
| [DATE] | `python -m pytest tests/risk/test_protective_put.py tests/api/test_hedging_api.py -q` | [OS, Python version] | [PASS/FAIL + count] | [LOG PATH / LINK] |
| [DATE] | `python -m pytest -q` | [OS, Python version] | [PASS/FAIL + count] | [LOG PATH / LINK] |
| [DATE] | `npm --prefix apps/desktop run build:web` | [Node/npm versions] | [PASS/FAIL] | [LOG PATH / LINK] |
| [DATE] | `npm --prefix apps/desktop test` | [Node/npm versions] | [PASS/FAIL + count] | [LOG PATH / LINK] |

## GitHub contributions

- Commits authored: [LINKS]
- Pull requests opened/merged: [LINKS]
- Issues discussed/resolved: [LINKS]
- Code review / peer review contributions: [LINKS]

## Peer review

- Peer reviewed: [NAME / PR URL / DATE / SUBSTANTIVE FEEDBACK]
- Feedback received: [SUMMARY]
- Changes made in response: [SUMMARY + COMMIT]

## AI-use disclosure

AI assistance was used to help draft and review parts of the Python implementation, FastAPI route, React workbench, automated test cases, technical report, and run instructions. The student must personally inspect, understand, run, validate, and take responsibility for all submitted work. Any additional AI tools, prompts, generated code, or edits should be disclosed here in accordance with the instructor's policy: [ADD TOOL NAMES / SCOPE / REQUIRED DETAILS].

## Student verification

I have reviewed the submitted source code and report, verified the recorded results against an actual run, and confirmed that the contribution and AI-use statements above are accurate.

- Student: [NAME]
- Date: [DATE]
- Signature (if required): [SIGNATURE]
