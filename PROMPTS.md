# AI-usage log

Tool: Claude (chat). I used it as a reviewer and pair-programmer for the Context War agent. This log summarizes my prompts in order, what Claude found, and what I changed. Prompts are paraphrased; I can attach the full chat export on request.

## Session log

| # | What I gave Claude | What came back | What I did with it |
|---|---|---|---|
| 1 | The build-instructions `.md`, with "overview it" | A summary of the decision rules, evidence rules and scoring | Used it as the reference for everything after |
| 2 | First FastAPI backend (flag-and-keyword `adjudicate`) | Review: it never reads document text, fails the demo case, evidence is not minimal, `ineligible` omits the policy | Kept as a baseline and iterated |
| 3 | Four fixtures (`demo-nexa`, `correction-override`, `equal-conflict`, `single-fact-flip`) | Hand-traced all four: each scores 100, but only because `supersedes` and `disqualifier` are hand-set. Flagged that my expected evidence may conflict with the spec (policy not cited) | Noted the spec mismatch as an open question |
| 4 | `index.html` workbench | CORS would block the fetch, `file://` can't load `cases.json`, errors swallowed, `innerHTML` injection risk | Fixed in the final UI |
| 5 | Backend v2 (CORS, batch, mutate, `prune_minimal_evidence`) | Review with break tests: a higher-authority policy hides a conflict, a message can supersede a policy, mutate flips a flag instead of a fact | Documented as known limitations |
| 6 | README draft (cut off) | Completed README with run steps, API, case format, scoring, limitations | Used |
| 7 | Batch and Mutate button markup, then their handlers | Wiring advice: shared `post()` helper, `try/catch`, disabled-while-loading, one `renderResult`, batch table, document picker | Implemented in `index.html` |
| 8 | "Give me zip", then git and localhost commands | Packaged project, git push commands, run instructions | Pushed to GitHub, ran locally |
| 9 | PowerShell errors (`uvicorn` not found, `requirements.txt` not found) | Cause: two Python versions installed and a nested folder. Fix: `python -m pip` and `python -m uvicorn` from the folder containing `main.py` | API now starts on :8000, UI on :5500 |

## How I tested

- Hand-traced the four fixtures through `adjudicate`. All four score 100 against the expected values in `cases.json`.
- Ran the API locally (`python -m uvicorn main:app --reload`) and served the UI with `python -m http.server 5500`.
- Used the Batch and Mutate buttons to check that results change when a flag is flipped.
- Claude's sandbox could not run FastAPI, so it only syntax-checked `main.py`. The runtime checks above were done on my machine.

## What I revised because of the review

- Added CORS middleware, a batch endpoint and a mutate endpoint (v2 backend).
- UI: one shared request helper, error handling, loading state, batch results table, document picker for mutate, HTML escaping, expected-vs-actual display.
- README: completed, with an honest status note and limitations.

## Known gaps (found during review, not yet fixed)

- Decisions come from hand-set `supersedes`, `authority` and `disqualifier` fields plus keyword matching, not from parsing document text.
- Eligible evidence can include unrelated records. Ineligible and insufficient-info answers can omit the controlling policy.
- Conflicts are detected per authority tier, not per fact.
- Mutate flips a flag. It does not change a fact value (for example 7.2 to 6.4), so it does not cover the spec's single-fact reversal test.
- The eight required tests from the spec are not all covered by fixtures yet.

## Planned next step

An extract-then-evaluate version: parse rules and facts from text, evaluate each requirement as true, false or unknown, then pick the minimal evidence set. Tests for all eight required cases would come with it.
