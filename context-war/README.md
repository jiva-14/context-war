# Context War

Placement eligibility adjudicator: resolves records using pre-labeled
`supersedes`, `authority` and `disqualifier` fields, cites 1–5 evidence IDs,
and scores the response out of 100.

> **Status:** works on pre-labeled cases. It does not yet parse raw document text.

## Run

Use two terminals, both from this folder.

```bash
c
uvicorn main:app --reload        # API on http://127.0.0.1:8000
```

```bash
python -m http.server 5500       # UI on http://localhost:5500
```

Open http://localhost:5500 and pick a case. The UI loads Tailwind from a CDN, so it needs internet.

## API

- `POST /api/context-war` – run one case
- `POST /api/context-war/batch` – body `{ "cases": [...] }`, returns results and average score
- `POST /api/context-war/mutate?doc_id=D1` – flips `disqualifier` on one document and re-runs

```bash
curl -X POST http://127.0.0.1:8000/api/context-war -H "Content-Type: application/json" -d @one_case.json
```

## Case format

| Field | Meaning |
|---|---|
| `type` | `policy_final`, `policy_draft`, `student_record`, `correction`, `message` |
| `authority` | Higher wins when records compete |
| `supersedes` | ID of the record this one replaces |
| `disqualifier` | Marks a record that proves ineligibility |

## Scoring

Decision: 40 points. Evidence: `min(60, 120 × matches ÷ (submitted + expected))`.
Invalid evidence (empty, duplicate, unknown ID, or more than 5) scores 0.

## Known limitations

- Decisions rely on hand-set flags and keyword matching, not document text.
- Evidence is not always minimal (it can include unrelated records).
- Ineligible and insufficient-info answers may omit the controlling policy.
- Mutate flips a flag; it does not change a fact value.
