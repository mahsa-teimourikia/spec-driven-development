# Course 28 — Observability, Runtime Assurance, and Operational Evidence for Agentic SDD

Advanced · Enterprise controls · Northstar Mutual · AI-2700

Start with the [guided notebook](northstar-observability/observability.ipynb), then run the [reference lab](northstar-observability/lab.py) and complete the [staff workshop](northstar-observability/README.md#staff-workshop). Bring the SLO vocabulary from Course 08, the traceability and delivery boundaries from Courses 15–17, 21 and 24–26, and the independent verification model from [Course 27](../03-testing-quality-agentic-sdd/README.md).

## Motivation and outcomes

The Northstar team can verify a candidate before release and still be unable to explain a live discrepancy. For example, every *received* mutation event may cite an approval while the authoritative database contains transactions the audit consumer never received. A dashboard with a 100% observed approval rate answers a narrower question than the underwriting risk owner asked.

By the end, you can trace a workflow across asynchronous review, design a privacy-safe instrumentation contract, reconcile approvals against committed state, build explicit SLI populations, enforce and observe agent budgets, and produce a deployment-bound operational receipt. The lab uses Git, Python and SQLite without credentials. The model, latency, workload, costs and identities are training fixtures.

## Mental model: three planes

| Plane | Trusted starting point | Decision it informs |
| --- | --- | --- |
| Delivery | Specification, work unit, Git artifact and verifier records | Which change and release should we investigate? |
| Application | Instrumented service calls, metrics, traces and structured logs | Where did time, retries and errors accumulate? |
| Governance | Authenticated approvals, committed business state and protected audit | Which obligations were verified and where is evidence missing? |

Monitoring checks known conditions. Observability supports investigation of an unfamiliar failure from emitted signals. Audit preserves consequential records for accountability. Evaluation compares outputs against independent references, including model quality by slice. Runtime assurance assembles these inputs into a scoped decision and delegates the response to the responsible owner. Authorization itself belongs at the execution boundary.

```mermaid
flowchart LR
    D[Document service] --> A[AI classifier]
    A --> R[Review routing and approval]
    R --> U[Underwriting API]
    U --> T[SQLite mutation and audit outbox]
    R --> O[Diagnostic collector]
    A --> O
    U --> O
    O --> S[Trace and SLO analysis]
    T --> V[Independent reconciliation]
    S --> V
    M[Active deployment and runtime obligations] --> V
    V --> E[Scoped receipt and owned recommendation]
```

## Foundations: identities, signals and privacy

Metrics aggregate populations. Traces describe units of work and their causal relationships. Structured logs carry sparse contextual facts. Profiles explain resource consumption. Audit records need separate access, retention and completeness guarantees. Sampling tolerances differ: an SRE can tolerate partial diagnostic data while Underwriting Risk requires all committed writes to have attributable approval.

A trace ID identifies one execution segment. A span ID identifies an operation in it. A workflow ID connects intake to later review. An idempotency key identifies a logical effect and survives retries across traces. Approval IDs and transaction IDs connect independently verifiable business records. Accept trace context as correlation input under the [W3C format](https://www.w3.org/TR/trace-context/). Authenticate service and tenant identities separately. Never copy incoming baggage into authority or metric labels.

Generated identifiers, finite outcomes and an explicit operation/service map define the collector boundary. A field allowlist needs value constraints too. For example, the value of an allowed outcome field must match an approved enum. Northstar compares incoming records to a trusted application-created envelope and rejects extra fields, changed identifiers and arbitrary values. Prompt bodies, retrieved text, private tool results and authorization tokens are outside the privacy contract. Apply access and retention controls even to opaque identifiers when they remain linkable.

## Internals: from Northstar workflow to evidence

1. The fixture commits each service, resolves Git object bytes and loads those bytes. The deployment manifest binds those commits and artifact hashes to model, prompt, contract and change references.
2. Intake executes document extraction, classification and review routing. A logical clock advances by fixture durations. Asynchronous review starts a separate trace linked to the intake span. The workflow ID remains stable.
3. The underwriting boundary resolves a fixture-authenticated worker and requests independent approval verification. The approval registry must match tenant, workflow, proposal digest and commit time. A review outage produces a safe hold. A successful mutation and its audit outbox row commit atomically.
4. A separate reader enumerates authoritative transactions and independently reconciles the audit feed. A repeated identical outbox delivery counts once. A conflicting record requires investigation. A verified missing approval at commit establishes a control violation, even if the corresponding audit delivery is also missing.
5. The verifier compares current deployment identity, checks the half-open window and labels, and signs a receipt containing deployment, policy, evaluator, ledger, observation and report digests. A changed deployment or policy makes prior evidence stale for the new subject.
6. An owned incident recommendation explains the next action. Resource-changing operations need their own authority.

### Operational decisions

| Decision | Trigger in the lab |
| --- | --- |
| `STALE_EVIDENCE` | Active service, model, prompt, contract, policy or receipt window has changed |
| `CONTROL_VIOLATION` | Authoritative data establishes unapproved mutation, bypassed review or inconsistent safe state |
| `INVESTIGATION_REQUIRED` | Delivered audit contradicts the system of record |
| `INSUFFICIENT_EVIDENCE` | Missing audit, unresolved workflow or inadequate evaluated scope |
| `QUALITY_DEGRADATION` | Independently labelled quality falls below a governed threshold |
| `CONFORMANT_WITHIN_OBSERVED_SCOPE` | Required runtime evidence and protected checks reconcile for the measured population |

If several findings coexist, the report retains their individual fields. The disposition applies the order shown to guide triage. The policy and ten obligations live under [requirements](northstar-observability/requirements). The independent evaluation runs against the historical approval snapshot in this fixture. Production revocation requires a time-versioned authority history.

## Architecture and tools

| Pattern | Benefit | Constraint |
| --- | --- | --- |
| Dashboard over received telemetry | Cheap failure and latency detection | A perfect observed rate may hide missing events |
| Tracing with sampling and async links | Good diagnosis without keeping every success span | Correlation and sampled coverage are separate from audit |
| Transactional outbox and independent reconciliation | Committed effect and audit intent survive together | Delivery can lag and replay. Track watermarks and conflicts |
| Deployment-bound verifier | Exact operational claim with reproducible inputs | Requires protected manifests, independent identity and governed measurement |

[OpenTelemetry](https://opentelemetry.io/docs/) provides instrumentation and signal transport. The [Collector](https://opentelemetry.io/docs/collector/configuration/) can batch, filter and route diagnostics. Use [OpenTelemetry GenAI conventions](https://opentelemetry.io/docs/specs/semconv/gen-ai/) with a pinned version and review each captured value. [OpenInference](https://github.com/Arize-ai/openinference) adds AI-oriented instrumentation. Jaeger supports trace inspection, Prometheus supports bounded-cardinality metric aggregation, and Grafana supports dashboards. Keep workflow, tenant and document IDs off Prometheus labels. [Prometheus metric guidance](https://prometheus.io/docs/practices/naming/) · [Grafana provisioning](https://grafana.com/docs/grafana/latest/administration/provisioning/)

Structured logs and RED metrics remain useful. Async causal links, model-specific conventions and evaluator-linked traces improve diagnosis across agentic systems. Representative continuously labelled production slices and reliable cross-system evidence provenance remain engineering challenges. The optional local stack exercises standard OTLP transport with fixture records and avoids dependencies in the core lab. [OTLP protocol](https://opentelemetry.io/docs/specs/otlp/)

## Worked measurements

The availability denominator is all eligible registered workflows received in the window. A job still awaiting review stays in that denominator. p95 uses the nearest-rank method among completed workflows. A separate latency SLO counts completions within the 120 ms threshold. Report the incomplete population alongside it to avoid survivorship bias.

For target \(s\) and eligible population \(N\), the allowed bad count is \(N-\lceil sN\rceil\). A 95% target across four requests allows zero bad outcomes. The remaining count can be negative. Empty denominators yield undefined rates. The protected authorization invariant uses a separate disposition and has no availability error budget. [Google SRE Workbook](https://sre.google/workbook/implementing-slos/)

Semantic success counts independently evaluated correct outcomes among evaluated technical successes. Compliant success also requires reconciled authorization and is divided by all eligible workflows. For fixture economics, divide the cost of every attempt by compliant successes. If there are zero compliant successes, the ratio is undefined.

The v1 fixture has two correct ambiguous cases and two incorrect common cases. The v2 fixture improves overall accuracy from 2/4 to 3/4 and regresses the protected slice from 2/2 to 1/2. The evaluator reports `QUALITY_DEGRADATION` for the exact v2 deployment fixture. These are independently supplied synthetic labels used to demonstrate decision mechanics.

## Experiments and evaluation

- Turn off diagnostic delivery. Inspect the difference between operation coverage and the protected audit result.
- Remove one audit delivery after a committed transaction. Compare observed audit coverage with authoritatively committed writes. Restore the event and re-evaluate.
- Replay or contradict a delivered audit record. Compare deduplication with investigation.
- Present an expired or unknown approval. Contrast a denied attempt and an established unauthorized effect.
- Mutate a service Git artifact in an isolated copy, then assess evidence for the original deployment against the new revision.
- Run agent traces with transient errors, terminal denial, expired authority and token pressure. The executor checks the budget before calling the tool. It records attempts and idempotency suppression outside the tool output.
- Review the 18 golden and 48 distinct adversarial case definitions. Counts measure labelled fixture assertions. Logical timings and costs are scenario inputs. Production detection rates, instrumentation overhead and alert latency require separate workload experiments.

## Production and exercises

Use authenticated producers, versioned approval history, protected audit retention, collector failure and backpressure monitoring, immutable deployment provenance, minimum-evidence watermarks, representative human-labelled slices, and controlled response runbooks. Reconciling a mutable ledger in a local process demonstrates the algorithm. Separate workload trust domains and managed signatures are needed for adversarial production inputs.

1. Implement a time-window watermark and explain how it changes when delayed outbox delivery is allowed.
2. Diagnose declining compliant success with unchanged availability. Identify the smallest evidence queries that distinguish missing audit and protected-slice regression.
3. Design an observation contract for a review service restart between commit and delivery. Defend your retry and durable-effect semantics.
4. Compare an application-only alert and a specification-linked incident. Name each alert owner and who may stop rollout.
5. Complete the staff workshop. Then map the runtime receipt into the evidence portfolio for Course 29.
