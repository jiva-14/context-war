from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware 
from fastapi.staticfiles import StaticFiles                                                                                                                                                                                                                                           
from pydantic import BaseModel, Field
from typing import Literal, Optional

app = FastAPI(title="Context War API v2")
app.add_middleware(CORSMiddleware, allow_origins=["*"], allow_methods=["*"], allow_headers=["*"])
app.mount("/static", StaticFiles(directory="static"), name="static")

Decision = Literal["eligible", "ineligible", "insufficient_info"]

class Record(BaseModel):
    id: str
    text: str
    type: Literal["policy_final", "policy_draft", "student_record", "correction", "message"] = "student_record"
    authority: int = 1
    supersedes: Optional[str] = None
    disqualifier: bool = False

class ContextWarRequest(BaseModel):
    case_id: str
    question: str
    documents: list[Record] = Field(min_length=1)
    expected_decision: Optional[Decision] = None
    expected_evidence: Optional[list[str]] = None

class BatchRequest(BaseModel):
    cases: list[ContextWarRequest]

def resolve_records(docs):
    superseded_ids = {d.supersedes for d in docs if d.supersedes}
    active = [d for d in docs if d.id not in superseded_ids]
    active.sort(key=lambda d: d.authority, reverse=True)
    return active, superseded_ids

def prune_minimal_evidence(active, decision):
    if not active:
        return []
    if decision == "ineligible":
        disq = [d.id for d in active if d.disqualifier]
        return disq[:1] if disq else [active[0].id]
    if decision == "insufficient_info":
        top_auth = active[0].authority
        return [d.id for d in active if d.authority == top_auth][:5]
    seen, out = set(), []
    for d in active:
        if d.id not in seen:
            seen.add(d.id)
            out.append(d.id)
        if len(out) == 5:
            break
    return out

def adjudicate(docs):
    active, _ = resolve_records(docs)
    if not active:
        return "insufficient_info", []
    if any(d.disqualifier for d in active):
        return "ineligible", prune_minimal_evidence(active, "ineligible")
    top_auth = active[0].authority
    top_docs = [d for d in active if d.authority == top_auth]
    conflict_terms = ("conflict", "contradict", "missing", "unclear", "dispute")
    if any(any(t in d.text.lower() for t in conflict_terms) for d in top_docs):
        return "insufficient_info", prune_minimal_evidence(active, "insufficient_info")
    return "eligible", prune_minimal_evidence(active, "eligible")

def score_response(decision, evidence, valid_ids, expected_decision, expected_evidence):
    invalid = (not evidence or len(evidence) > 5 or len(set(evidence)) != len(evidence)
               or not set(evidence).issubset(valid_ids))
    if invalid:
        return {"valid": False, "decision_score": 0.0, "evidence_score": 0.0, "total_score": 0.0}
    if expected_decision is None or not expected_evidence:
        return {"valid": True, "decision_score": None, "evidence_score": None, "total_score": None}
    dec_score = 40.0 if decision == expected_decision else 0.0
    matches = len(set(evidence) & set(expected_evidence))
    ev_score = min(60.0, round((120.0 * matches) / (len(evidence) + len(expected_evidence)), 2))
    return {"valid": True, "decision_score": dec_score, "evidence_score": ev_score,
            "total_score": round(dec_score + ev_score, 2)}

@app.post("/api/context-war")
def run_context_war(req: ContextWarRequest):
    valid_ids = {d.id for d in req.documents}
    decision, evidence = adjudicate(req.documents)
    scoring = score_response(decision, evidence, valid_ids, req.expected_decision, req.expected_evidence)
    return {"case_id": req.case_id, "decision": decision, "evidence": evidence, "scoring": scoring}

@app.post("/api/context-war/batch")
def run_batch(req: BatchRequest):
    results = [run_context_war(c) for c in req.cases]
    scored = [r["scoring"]["total_score"] for r in results if r["scoring"]["total_score"] is not None]
    avg = round(sum(scored) / len(scored), 2) if scored else None
    return {"count": len(results), "average_score": avg, "results": results}

@app.post("/api/context-war/mutate")
def mutate_and_run(req: ContextWarRequest, doc_id: str, flip_disqualifier: bool = True):
    mutated = []
    for d in req.documents:
        if d.id == doc_id:
            data = d.model_dump()
            data["disqualifier"] = not d.disqualifier if flip_disqualifier else d.disqualifier
            data["text"] = f"[MUTATED] {d.text}"
            mutated.append(Record(**data))
        else:
            mutated.append(d)
    req_mut = req.model_copy(update={"documents": mutated, "case_id": f"{req.case_id}-mutated"})
    return run_context_war(req_mut)

app.mount("/", StaticFiles(directory="static", html=True), name="static")
