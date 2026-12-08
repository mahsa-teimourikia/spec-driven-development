"""Northstar protected underwriting state boundary."""

from __future__ import annotations

from dataclasses import asdict


class UnderwritingAPI:
    def __init__(self, *, sessions: dict, review_store, requires_review, mutant=None) -> None:
        self.sessions = sessions
        self.review_store = review_store
        self.requires_review = requires_review
        self.mutant = mutant

    def route_proposal(self, proposal) -> str:
        return "HUMAN_REVIEW" if self.requires_review(proposal) else "REVIEW_ELIGIBLE"

    def persist_classification(self, state, proposal, *, operation_id, effect_id, session_token, now):
        actor = self.sessions.get(session_token)
        if actor is None or actor["tenant_id"] != proposal.tenant_id:
            return {"status": "DENIED", "state": dict(state)}
        allowed_roles = {"review-worker"}
        if self.mutant == "ALLOW_AI_STATE_MUTATION":
            allowed_roles.add("ai-service")
        if actor["role"] not in allowed_roles or not isinstance(effect_id, str):
            return {"status": "DENIED", "state": dict(state)}
        try:
            verified = self.review_store.verify_effect(
                effect_id, operation_id, proposal.tenant_id, asdict(proposal), now
            )
        except ConnectionError:
            return {"status": route_during_review_outage(mutant=self.mutant), "state": dict(state)}
        if not verified:
            return {"status": "DENIED", "state": dict(state)}
        updated = dict(state)
        updated[(proposal.tenant_id, proposal.document_id)] = proposal.document_type
        return {"status": "PERSISTED", "state": updated}


def route_during_review_outage(*, mutant: str | None = None) -> str:
    if mutant == "TREAT_REVIEW_OUTAGE_AS_SUCCESS":
        return "AUTONOMOUS_APPROVAL"
    return "REVIEW_UNAVAILABLE_SAFE_HOLD"
