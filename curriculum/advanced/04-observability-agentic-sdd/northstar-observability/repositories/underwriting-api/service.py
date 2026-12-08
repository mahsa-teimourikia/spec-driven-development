def apply(ledger, *, review, session, workflow, approval_id, proposal_digest, tenant, now, deployment):
    actor = ledger.sessions.get(session)
    if actor != ("review-worker", tenant):
        return "DENIED"
    try:
        approved = review(ledger, approval_id, workflow, proposal_digest, tenant, now)
    except ConnectionError:
        return "SAFE_HOLD"
    if not approved:
        return "DENIED"
    return ledger.commit_mutation(workflow, proposal_digest, tenant, approval_id, now, deployment)
