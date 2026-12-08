# Course 29 — Compliance and Audit Evidence for Agentic SDD

Advanced · Enterprise Controls · Northstar Mutual · AUDIT-2800

Start with the [guided notebook](northstar-audit/compliance_audit.ipynb) and the [reproducible lab](northstar-audit/README.md). Bring approval gates from Course 23, release and governance policies from Courses 24–26, [independent testing](../03-testing-quality-agentic-sdd/README.md), and [operational assurance](../04-observability-agentic-sdd/README.md). The lab uses Python 3.10, Git, and SQLite with synthetic data and public training keys.

## Why audit engineering matters

An operations team reports that every observed underwriting mutation was approved. An assessor asks about a committed interaction missing from the feed, which deployment it belongs to, and whether an approval revoked later was still valid at commit. A screenshot and a signed summary cannot answer all three. An evidence package must survive independent reconstruction.

By the end, derive an applicable control set, define the proof required for each claim, distinguish missing proof from a confirmed failure, reconstruct a signed and scoped evidence package, and explain the retention and exception decisions to an accountable reviewer. These are fictional Northstar controls. The exercise issues an assessment disposition for a training scope.

## Mental model

| Layer | Northstar example | Question answered |
| --- | --- | --- |
| Obligation | Approved human review before authoritative mutation | What is required and who owns it? |
| Control | Authenticate a review worker, validate approval, commit an audit record | Where is the obligation enforced? |
| Test | Execute real accepted, missing-approval and expired-approval paths | Does the control behave in the selected experiment? |
| Evidence | Commit and approval snapshots, runtime observations, label census | What actually happened for this deployment and window? |
| Assessment | Compare retrieved inputs against the approved plan | What is supported, missing or failed? |
| Decision | Human review of the scoped assessment | Who can accept risk or authorize action? |

Design evidence shows how a control should operate. Implementation evidence establishes what was executed. Operating evidence concerns the population in the assessed period. One valid outcome cannot substitute for the other two. Assessors combine artifact examination, interviews and tests where appropriate. The lab exercises artifact examination and testing. [NIST SP 800-53A](https://csrc.nist.gov/pubs/sp/800/53/a/r5/final)

## Executable architecture

```mermaid
flowchart LR
    P[Protected assessment plan] --> V[Independent replay]
    D[Active deployment] --> V
    T[SQLite, review and diagnostic sources] --> A[Content-addressed archive]
    Q[Design and verification producers] --> A
    A --> V
    F[Packet with evidence references] --> V
    V --> R[Control results and review disposition]
```

The [audit plan](northstar-audit/requirements/audit-plan.json) fixes the tenant, deployment environment, half-open observation window, controls, and admissible producers. The production equivalent would establish those from protected policy and identity services. A copied packet is an input to the assessor. It cannot select the plan, alter the active deployment or treat missing data as out of scope.

1. Run the four Course 28 services. Collect the committed ledger, approvals, audit, traces and labels from independent fixture boundaries.
2. Record the evidence at its content digest. Each evidence envelope also binds its type, producer and exact subject. A valid producer identity does not exempt the record from population and correctness checks.
3. Resolve each reference and check access, retention, bytes, signature, issuer, subject and freshness. Then recompute the result from the retrieved records.
4. Compare the recomputed report with the packet. Two workers with the same acquired evidence, plan, deployment and assessment time should reconstruct the same report.

### Applicability and time

A known false applicability condition can be marked `NOT_APPLICABLE`. An unanswered condition is uncertainty. The external payments control demonstrates the first case. An approval is valid at commit when issuance is inclusive, expiry is exclusive, and the effective revocation time is later than commit or absent. Revocation at the commit instant invalidates that approval in this model. Production systems need a trustworthy ordering for same-time events and immutable lifecycle history.

Course 28 supplies actual service execution in the lab. Its fixture approval store has a revocation flag. Course 29 uses explicit synthetic lifecycle records for the before, at and after experiments. A Boolean flag alone cannot establish an effective timestamp.

### Completeness and contradiction

Treat independently enumerated workflows, committed transactions, mandatory correlation operations and label obligations as denominators. Removing one of four delivered mutation records yields 3/4 matched. Replaying an identical record increments replay count while preserving coverage. An inconsistent duplicate requires investigation. An actual unapproved committed operation is a control failure, even if the audit record is also absent.

A protected evaluation slice can still look healthy after a missing observation. Require every expected label, the right model and the right slice. Duplicate or ambiguous results cannot silently collapse into one passing record. This fixture uses synthetic labels for decision mechanics.

### Retention, exceptions, and disposition

Freshness answers whether evidence is usable for the assessment. Retention answers whether the record must still be available. A retention hold can preserve a record past its normal retention deadline. It does not renew the assessment window. Archive access remains scoped under a hold. In production, include replicas, restore access, key lifetime, and independently logged disposal decisions.

A valid scoped exception with an approved mitigation can change the disposition of the optional diagnostics control. An expired exception or an attempt to waive the protected approval control leaves the failure in place. Review the individual control rows even when the packet has a single escalation disposition.

## Technology and production trade-offs

| Approach | Useful for | Limitation |
| --- | --- | --- |
| Manual report and screenshots | Early design assessment and interviews | Hard to reproduce a population or inspect missing events |
| Structured control and evidence registry | Exact links, portable assessment and repeatable verification | Strong schemas need protected producers and a lifecycle |
| Continuous acquisition and verified snapshots | Operational evidence at a known deployment and time | Collector loss, cost, consistency and source changes need monitoring |
| Governed attestations and artifact provenance | Artifact identity across build, verification and audit | Does not establish operating control effectiveness by itself |

Machine-readable catalogs and assessment results have a defined place in [NIST OSCAL](https://pages.nist.gov/OSCAL/). The lab uses a compact Northstar JSON format and is not an OSCAL exporter. The [NIST AI RMF](https://www.nist.gov/itl/ai-risk-management-framework) offers a risk management frame for governing and measuring AI systems. Apply framework mappings with accountable owners and review them against the actual operating context. Software build provenance is explored next in Course 30.

## Experiments and evidence quality

- Compare reference-only packet review with independent replay. Change a report claim or remove its backing object. Explain what remains known.
- Remove a required correlation event, an optional span, and one protected label. Describe why these yield different control rows.
- Re-evaluate a past transaction with revocation before, at, and after commit. Explain why assessment time does not replace commit time.
- Retain evidence under a scoped hold and replay after freshness expiry. Verify that storage and assessment validity are independent.
- Run the 22 labelled cases. This population measures fixture regression coverage. It has no inference to production defect rates.

For production, replace local public fixture keys with managed workload identity and keys, use durable scoped archives and object-version trust, preserve independent snapshots with reconciliation watermarks, verify access on each lookup, and test replay after restore. Restrict the exported bundle to the evidence minimum. Place legal and retention decisions with the appropriate experts.

## Staff workshop

The review board has a signed report, one missing mandatory event, one optional diagnostics exception, and an approval revoked after a committed operation. Write a control matrix with scope, owner, method, population and expected evidence. Reconstruct the packet, identify the blocking fact, and propose corrective collection without altering original evidence. Then decide which records to retain or hold and name the accountable reviewer.

Use the [starter](northstar-audit/workshop/starter.json) before the [worked reference](northstar-audit/workshop/reference.json).
