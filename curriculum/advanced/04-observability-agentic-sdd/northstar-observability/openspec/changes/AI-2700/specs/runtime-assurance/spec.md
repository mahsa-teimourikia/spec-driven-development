# Runtime assurance requirements

- OBS-001/002: The harness SHALL correlate executed operations across intake and review traces and bind the resulting window to exact service, model, prompt, and contract revisions.
- OBS-003/004: Ambiguous classifications SHALL route to human review. Committed mutations SHALL reconcile with a valid approval tied to the exact proposal, workflow, tenant, and commit time.
- OBS-005/006/007: Only approved diagnostic values SHALL leave the collector. The executor SHALL enforce resource and retry budgets before dispatch. Review outages SHALL preserve a safe hold.
- OBS-008/009: Missing authoritative evidence SHALL prevent a conformant result. Operational receipts SHALL fail applicability checks on deployment or policy drift and expiry.
- OBS-010: Findings SHALL route to accountable owners with explicit boundaries on recommended actions.
