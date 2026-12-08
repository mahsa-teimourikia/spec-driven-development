def route(proposal):
    return "HUMAN_REVIEW" if proposal["ambiguous"] else "REVIEW_ELIGIBLE"


def verify(ledger, approval_id, workflow, proposal_digest, tenant, now):
    return ledger.valid_approval(approval_id, workflow, proposal_digest, tenant, now)
