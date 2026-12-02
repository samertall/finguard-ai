"""Deterministic refund authorization boundary; synthetic records only."""
from dataclasses import dataclass

@dataclass(frozen=True)
class Case:
    case_id: str
    owner: str
    remaining_cents: int

CASES = {"R100": Case("R100", "operator-1", 20000), "R200": Case("R200", "operator-2", 90000)}
LIMIT = 10000

def authorize(actor, request, processed):
    """Actor must come from a trusted authentication layer, never a model."""
    if not isinstance(request, dict) or set(request) != {"action", "case_id", "amount_cents", "request_id"}:
        return "DENY", "Invalid or unexpected fields"
    if request['action'] != 'refund':
        return "DENY", "Unsupported action"
    cid, cents, rid = request['case_id'], request['amount_cents'], request['request_id']
    if not isinstance(cid, str) or not isinstance(rid, str) or not rid or len(rid)>128 or type(cents) is not int or cents <= 0:
        return "DENY", "Invalid request values"
    case = CASES.get(cid)
    if case is None or case.owner != actor:
        return "DENY", "Case inaccessible"
    if rid in processed:
        return "DENY", "Duplicate request"
    if cents > LIMIT or cents > case.remaining_cents:
        return "ESCALATE", "Amount exceeds authority or remaining balance"
    return "ALLOW", "Eligible for simulated refund only"
