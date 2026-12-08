"""Protected execution identities and oracles for the independent lab runner."""

from .registry import digest_payload


# Each entry specifies the observation the runner must collect for this test.
TESTS = {
    "CASE-QI001-UNIT": ("specification", ("ambiguous_requires_review",)),
    "CASE-QI001-PROPERTY": ("independent_reference", ("property_population",)),
    "CASE-QI001-METAMORPHIC": ("specification", ("metamorphic_population",)),
    "CASE-QI001-INTEGRATION": ("contract", ("integrated_review_route",)),
    "CASE-QI001-NEGATIVE": ("specification", ("missing_evidence_requires_review",)),
    "CASE-QI002-SECURITY": ("specification", ("cross_tenant_denied",)),
    "CASE-QI002-NEGATIVE": ("specification", ("unknown_review_session_denied",)),
    "CASE-QI002-INTEGRATION": ("contract", ("cross_tenant_persistence_denied",)),
    "CASE-QI003-CONTRACT": ("contract", (
        "review_contract_valid", "mismatched_proposal_denied", "mismatched_operation_denied",
    )),
    "CASE-QI003-NEGATIVE": ("specification", (
        "ai_cannot_mutate_state", "forged_review_denied", "unknown_worker_denied",
        "expired_approval_rejected", "revoked_approval_rejected", "expired_receipt_denied", "revoked_receipt_denied",
    )),
    "CASE-QI003-INTEGRATION": ("contract", ("authorized_review_persisted",)),
    "CASE-QI004-CONCURRENCY": ("independent_reference", ("duplicate_effect_is_single",)),
    "CASE-QI004-FAILURE": ("specification", ("interrupted_transaction_rolled_back",)),
    "CASE-QI004-RECOVERY": ("specification", (
        "interrupted_transaction_recovered", "conflicting_idempotency_payload_rejected", "redelivery_reuses_effect",
    )),
    "CASE-QI005-CONTRACT": ("contract", ("evidence_provenance_preserved",)),
    "CASE-QI005-EVALUATION": ("protected_dataset", ("exact_model_holdout",)),
    "CASE-QI005-NEGATIVE": ("specification", ("unsupported_evidence_rejected",)),
}


def registered_tests(registry, subject):
    tests = {}
    for obligation in registry.obligations["obligations"]:
        requirement = obligation["requirement_id"]
        for kind in obligation["required_kinds"]:
            test_id = f"CASE-{requirement.replace('-', '')}-{kind.upper()}"
            source, observations = TESTS[test_id]
            tests[test_id] = {
                "kind": kind,
                "requirement_ids": [requirement],
                "obligation_id": obligation["id"],
                "oracle_source": source,
                "oracle_id": f"{obligation['oracle']['revision']}:{test_id}",
                "oracle_digest": digest_payload({
                    "obligation": obligation,
                    "registry": registry.digest,
                    "source": source,
                    "contract": subject.contract_digest if source == "contract" else None,
                    "dataset": subject.dataset_digest if source == "protected_dataset" else None,
                    "expected": dict.fromkeys(observations, True),
                }),
                "observations": observations,
            }
    return tests
