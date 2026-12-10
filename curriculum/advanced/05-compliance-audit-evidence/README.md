# Course 29 — Compliance Engineering and Reproducible Audit Evidence for Agentic SDD

Advanced · Enterprise Controls · Northstar Mutual · AI-2800 / AUDIT-2800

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

Governance assigns the owner and decision rights. Policy as code can prevent a prohibited operation. Compliance engineering establishes which obligations apply and whether the prevention, detection, or correction controls actually operated. The [12-control catalog](northstar-audit/requirements/audit-plan.json) and [crosswalk](northstar-audit/requirements/obligation-crosswalk.json) link each local obligation to an accountable owner and a procedure. AC-12 depends on an accountable human assessment record. Without it, the result is `NOT_ASSESSED`.

An external framework crosswalk records the relevant objective, jurisdiction, version, effective date, and interpretation owner. Different obligations may reuse a control or evidence object while requiring distinct assessment judgments. Start with the authoritative source and the system's actual context. The lab models internal Northstar policy. [EU AI Act official text](https://eur-lex.europa.eu/eli/reg/2024/1689/oj) · [ISO/IEC 42001](https://www.iso.org/standard/42001) · [NIST AI RMF](https://www.nist.gov/itl/ai-risk-management-framework)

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

The [audit plan](northstar-audit/requirements/audit-plan.json) fixes the tenant, deployment environment, half-open observation window, controls, and admissible producers. An [approval record](northstar-audit/requirements/profile-approval.json) outside the exported bundle binds the catalog, history, tests, and source lock. The verifier checks the selected profile against those inputs. In production, authenticate the registry and independent runtime sources using separate identities.

1. Run the four Course 28 services. Collect the committed ledger, approvals, audit, traces and labels from independent fixture boundaries. An AST scan of the exact Git object checks the small underwriting module's import boundary alongside the denied-write and safe-hold experiments. The scan covers static imports in the training module.
2. Record the evidence at its content digest. Each evidence envelope also binds its type, producer and exact subject. A valid producer identity does not exempt the record from population and correctness checks.
3. Resolve each reference and check access, retention, bytes, signature, issuer, subject and freshness. Then recompute the result from the retrieved records.
4. Build a signed export manifest that binds the packet and archive hashes to the plan, deployment, evaluator and assessment time. Reproduce the packet from a fresh workspace with the expected trust material supplied outside it.

| Replay check | Evidence established |
| --- | --- |
| Bundle integrity | Signature, approved subject and file digests match |
| Assessment reproduced | Retrieved evidence recalculates the same scoped control matrix |
| Source execution verified | Registered deterministic tests rerun against the locked Git objects and reproduce their archived results |

The last check covers the fixture test executions. Historical operating records remain observations acquired in their original window. The AC-06 specification control requires an approved revision, runtime binding, and executed [implementation obligations](northstar-audit/requirements/verification-obligations.json). Its conclusion is limited to the named obligations.

The verifier reports `FULLY_REPRODUCED` only when all three checks pass. If the assessment reconstructs but the fresh execution cannot be verified, it reports `SOURCE_EXECUTION_UNVERIFIED`. A fully reproduced assessment can still contain control failures.

Registered test results carry the test identity, approved assertion, deployment binding, observed outcome, effect count, and artifact digest. A failing independent rerun establishes a control failure even if the corresponding submitted evidence is missing. Authenticated submissions with the same execution identity and contradictory outcomes require investigation. When both occur, the report records both findings. A missing or unverifiable submission leaves the obligation unsupported when there is no confirmed failure or conflict.

Each test-backed control reports its requirement, tested boundary, negative cases, and unverified areas under `measurements.coverage`. For example, AC-08 exercises one cross-tenant fixture call with a mismatched proposal and observes no ledger change. AC-09 checks static imports in the underwriting module. The report makes the limits of both checks visible.

### Applicability and time

A known false applicability condition can be marked `NOT_APPLICABLE`. An unanswered condition is uncertainty. The external payments control demonstrates the first case. An approval is valid at commit when issuance is inclusive, expiry is exclusive, and the effective revocation time is later than commit or absent. Revocation at the commit instant invalidates that approval in this model. Production systems need a trustworthy ordering for same-time events and immutable lifecycle history.

Course 28 supplies actual service execution in the lab. Its fixture approval store has a revocation flag. Course 29 uses explicit synthetic lifecycle records for the before, at and after experiments. A Boolean flag alone cannot establish an effective timestamp.

For a period, resolve both valid time and knowledge time. The [historical case](northstar-audit/requirements/deployment-history.json) divides a logical window into two deployments. The first segment uses policy v1 and retains a valid approval later revoked. The second uses policy v2, a new reviewer allowlist and the second classifier revision. It includes incomplete audit delivery and a protected-slice regression. The verifier reports each segment separately. A missing capture, late-known policy or overlapping authority interval leaves an explicit gap.

### Completeness and contradiction

Treat independently enumerated workflows, committed transactions, mandatory correlation operations and label obligations as denominators. Removing one of four delivered mutation records yields 3/4 matched. Replaying an identical record increments replay count while preserving coverage. An inconsistent duplicate requires investigation. An actual unapproved committed operation is a control failure, even if the audit record is also absent.

A protected evaluation slice can still look healthy after a missing observation. Require every expected label, the right model and the right slice. Duplicate or ambiguous results cannot silently collapse into one passing record. This fixture uses synthetic labels for decision mechanics.

### Retention, exceptions, and disposition

Freshness answers whether evidence is usable for the assessment. Retention answers whether the record must still be available. A retention hold can preserve a record past its normal retention deadline. It does not renew the assessment window. Archive access remains scoped under a hold. In production, include replicas, restore access, key lifetime, and independently logged disposal decisions.

A valid scoped exception can change the disposition of optional diagnostics after the evaluator retrieves and checks the independently produced compensating evidence. An expired, revoked, or incorrectly scoped exception leaves the finding visible.

Historical evidence reconciliation returns `HISTORICAL_EVIDENCE_RECONCILED` after the original subject, deployment, and period can be reassessed with recovered evidence. Corrective implementation remediation returns `VERIFIED_REMEDIATION` when the same control and procedure are supported for an approved corrective deployment in a later, non-overlapping period. Both workflows bind an approved action and independent verification to the original finding and the reassessment. The notebook traces the original quality failure through a rollback to the approved classifier in the following operating interval.

## Technology and production trade-offs

| Approach | Useful for | Limitation |
| --- | --- | --- |
| Manual report and screenshots | Early design assessment and interviews | Hard to reproduce a population or inspect missing events |
| Structured control and evidence registry | Exact links, portable assessment and repeatable verification | Strong schemas need protected producers and a lifecycle |
| Continuous acquisition and verified snapshots | Operational evidence at a known deployment and time | Collector loss, cost, consistency and source changes need monitoring |
| Governed attestations and artifact provenance | Artifact identity across build, verification and audit | Does not establish operating control effectiveness by itself |

Machine-readable catalogs and assessment results have a defined place in [NIST OSCAL](https://pages.nist.gov/OSCAL/). The optional lab projection validates against the pinned official [OSCAL 1.1.3 assessment-results schema](https://github.com/usnistgov/OSCAL/releases/tag/v1.1.3). It links evidence digests and retains the richer Northstar disposition as a property. A receiving environment still needs the corresponding assessment plan and objective definitions. Schema validation verifies structure. Software build provenance is explored next in Course 30.

## Experiments and evidence quality

- Compare reference-only packet review with independent replay. Change a report claim or remove its backing object. Explain what remains known.
- Remove a required correlation event, an optional span, and one protected label. Describe why these yield different control rows.
- Re-evaluate a past transaction with revocation before, at, and after commit. Explain why assessment time does not replace commit time.
- Retain evidence under a scoped hold and replay after freshness expiry. Verify that storage and assessment validity are independent.
- Run the 20 golden and 60 adversarial cases. Compare decision and supporting reasons in the golden suite. Use bounded populations and distinguish tested, effective, excepted, failed, and unknown controls. A mix of passing controls cannot override a critical failure.

Use full-population reconciliation where committed effects can be enumerated. If an independent review requires sampling, record the sampling frame, interval, selection rule, coverage and uncertainty. Even zero observed exceptions in 300 independent random observations gives a one-sided 95% binomial upper bound near 1% under its assumptions. That calculation does not establish that a protected authorization invariant had no production violations.

For production, replace local public fixture keys with managed workload identity and keys, use durable scoped archives and object-version trust, preserve independent snapshots with reconciliation watermarks, verify access on each lookup, and test replay after restore. Restrict the exported bundle to the evidence minimum. Place legal and retention decisions with the appropriate experts.

The lab trusts the checked-out approval registry as an operator-supplied fixture. Its authority labels and pinned digests check the fixture against that local trust anchor. Production needs a protected governance registry outside the candidate repository, with authenticated approval records and independently managed trust material.

## Staff workshop

The review board has a signed report, one missing mandatory event, one optional diagnostics exception, and an approval revoked after a committed operation. Write a control matrix with scope, owner, method, population and expected evidence. Reconstruct the packet, identify the blocking fact, and propose corrective collection without altering original evidence. Then decide which records to retain or hold and name the accountable reviewer.

Use the [starter](northstar-audit/workshop/starter.json) before the [worked reference](northstar-audit/workshop/reference.json).
