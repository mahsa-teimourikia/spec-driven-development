# Course plan: Enterprise Spec-Driven Development for Agentic Software

## Governing vision

This program teaches an **enterprise operating model for agentic software development**, not simply how to use one SDD framework. Learners progressively turn organizational intent, architecture rules, product requirements, and engineering constraints into a hierarchy of durable specifications that coding agents can execute without unlimited freedom.

GitHub Spec Kit, OpenSpec, Kiro, Codex/Claude-style agent instructions, ADRs, policy-as-code, CI gates, evaluation, and multi-agent workflows appear as mechanisms inside that operating model. The program also teaches when a direct change or lightweight specification is more appropriate than full SDD.

The capstone is a designed, defended, and evaluated **enterprise Agentic PDLC**—not a toy application.

## Audience and prerequisites

The primary audience is senior software engineers, technical product managers, architects, platform engineers, quality/security practitioners, engineering managers, and transformation leaders. Learners should be comfortable with Git, pull requests, automated testing, and reading Python. Later courses assume API, CI/CD, security, and distributed-system fundamentals; the relevant concept is reviewed before use.

## Curriculum organization

The six conceptual parts are preserved below. Repository folders also expose learning levels for Hub filtering:

- **Beginner:** Courses 01–10, foundations and executable requirements.
- **Intermediate:** Courses 11–24, multi-agent execution, frameworks, end-to-end Agentic PDLC practices, and release governance.
- **Advanced:** Courses 25–38, enterprise controls and advanced agentic SDD.
- **Enterprise Agent:** final operating-model capstone integrating the program.

Course numbers are global identifiers even though folders live under level directories.

## Evolving enterprise scenario

**Northstar Mutual** operates regulated insurance products and is building an Underwriter Assistant across several repositories. The scenario evolves from policy-document Q&A to shared APIs, identity, model gateways, evaluation, multi-agent changes, governance, compliance evidence, and production operations.

The scenario begins with these layers:

```text
Organization: privacy, approved clouds/models, IaC, production AI evidence
Platform:     AI gateway, OpenTelemetry, prompt registry, paved-road CI
Domain:       policyholder confidentiality, citations, human review
Project:      Underwriter Assistant architecture and conventions
Feature:      observable behavior for one change
```

Closely related courses preserve Northstar so learners can observe accumulated decisions and drift. By Course 20, learners inherit company policies, platform standards, project architecture, prior ADRs and specifications, known debt, existing CI, agent instructions, approved exceptions, and production telemetry. Shorter scenarios may be used when they reveal a technique more clearly.

### Practical environment progression

| Stage | Learner environment |
| --- | --- |
| Beginner | Deterministic primitives, structured requirements, traceability, and increasingly realistic repository fixtures |
| Intermediate | Real Git changes, framework artifacts, executable tests, agent instructions, and reviewable PR sequences |
| Advanced | Multiple repositories, policy-as-code, CI enforcement, architecture/security controls, orchestration, evaluation, and observability |
| Capstone | Product, platform, policy, infrastructure, and specification repositories governed as one Agentic PDLC |

Simulations remain useful for exposing internals, but they are not sufficient evidence of professional competence. The progression intentionally moves toward actual artifacts and delivery boundaries.

### Standard course design

Each future course follows this learning arc, adapted where the subject demands it:

1. why the problem exists and the enterprise scenario;
2. theory, mechanics, and failure patterns;
3. technology/framework choices and practical decision guidance;
4. Lab A for an isolated, observable primitive;
5. Lab B for a realistic repository or system artifact;
6. deliberate failure injection and mitigation;
7. evaluation, evidence limitations, and production design;
8. anti-patterns, exercises, checkpoint, and quiz coverage; and
9. for advanced work, operating-model ownership, metrics, and audit evidence.

## Outcomes by level

- **Beginner:** explain why agentic coding changes the PDLC; distinguish artifact types; compose specification layers; write behavioral, non-functional, and architectural decisions that can be traced to evidence.
- **Intermediate:** coordinate bounded multi-agent execution; operate and compare SDD frameworks; design proportional greenfield, brownfield, bug, multi-repository, PR, and approval workflows.
- **Advanced:** embed security, privacy, governance, quality, observability, compliance, supply-chain, and CI controls; engineer agent context, decomposition, compression, orchestration, drift detection, continuous specs, and evaluation.
- **Enterprise Agent capstone:** design roles, repositories, artifacts, workflows, controls, metrics, exceptions, and rollout for a real enterprise Agentic PDLC, then defend trade-offs with reproducible evidence.

## Part I — SDD foundations

| Course | Level folder | Topic | Status | Prerequisite | Learner evidence |
| --- | --- | --- | --- | --- | --- |
| 01 | beginner/01 | Why agentic coding changes the PDLC | **Available** | None | Control-plane simulation plus real repository change, applicability/provenance decisions, independent gates, evidence bundle |
| 02 | beginner/02 | Prompts, requirements, specifications, designs, ADRs, tasks, tests, and agent instructions | **Available** | C01 | AI-1842 classification, repaired specification stack, decision routing, failure injection, and traceability evidence |
| 03 | beginner/03 | The specification hierarchy | **Available** | C01–C02 | AI-1937 applicability matrix, resource-aware conflict diagnosis, scoped exception review, provenance manifest, selection-recall evidence, and bounded effective context |
| 04 | beginner/04 | Company vs project vs feature requirements | **Available** | C03 | AI-2048 policy-source manifest, ownership/RACI matrix, relationship graph, specialization and exception findings, enforcement map, impact analysis, bounded agent context |

## Part II — Writing executable specifications

| Course | Level folder | Topic | Status | Prerequisite | Learner evidence |
| --- | --- | --- | --- | --- | --- |
| 05 | beginner/05 | Requirements engineering for coding agents | **Available** | C01–C04 | AI-2176 ambiguity register, typed requirements, capability gates, exact-content approval, failure matrix, traceability, and evaluation evidence |
| 06 | beginner/06 | User stories, EARS, SHALL requirements, scenarios | **Available** | C05 | AI-2219 EARS/SHALL requirements, decision table, scenarios, proposal contract, guarded states, contradiction tests, and governed-decision evidence |
| 07 | beginner/07 | Acceptance criteria, invariants, and evidence | **Available** | C06 | AI-2219 acceptance contract, bounded properties, mutation evidence, evaluation slices, provenance-bearing evidence bundle, owned gates, and runtime denominators |
| 08 | beginner/08 | Non-functional requirements for agentic systems | **Available** | C06–C07 | AI-2219 workload profiles, NFR contract, owner-approved and unresolved targets, semantic SLIs, degradation policy, agent budgets, unit economics, and blocked production assessment |
| 09 | beginner/09 | Specification quality, review, and anti-patterns | **Available** | C03–C08 | AI-2290 lexical-baseline failure, ten-dimension findings, semantic trace review, 35-case anti-pattern portfolio, brownfield/transition review, capability-scoped readiness, repaired specification package |
| 10 | beginner/10 | From specification to implementation plan & agent work units | **Available** | C05–C09 | AI-2219 repository discovery, exact provenance, seven dispositions, contract-assured work-unit DAG, typed stop routing, temporary permissions, rollout boundary, lifecycle, and 30-case rule evaluation |

## Part III — Agentic execution & SDD frameworks

| Course | Level folder | Topic | Status | Prerequisite | Learner evidence |
| --- | --- | --- | --- | --- | --- |
| 11 | intermediate/01 | Multi-Agent Coding Workflows & Coordination | **Available** | C07, C09–C10 | AI-2219 governed execution graph, just-in-time identities/leases/locks, handoffs, pull scheduling, independent verification, integration/recovery artifacts, flow comparison, and 36-case rule evaluation |
| 12 | intermediate/02 | SDD Framework Landscape & Choosing an Enterprise Operating Model | **Available** | C09–C11 | AI-2310 identical-source comparison, four workflow-style capability profiles, canonical artifact/authority registry, command assurance, risk tiers, migration test, selection ADR, six golden scenarios, and 30-case rule evaluation |
| 13 | intermediate/03 | GitHub Spec Kit for Enterprise Spec-Driven Development | **Available** | C10–C12 | AI-2310 dated Spec Kit snapshot, revision-bound context, typed constitution, spec/plan/tasks, deterministic AWU adapter, multi-repo parent/child model, independent evidence, eight golden scenarios, and 36-case mutation evaluation |
| 14 | intermediate/04 | OpenSpec for Enterprise Change-Driven SDD | Available | C10, C12–C13 | Govern two concurrent Northstar changes as baseline-relative deltas, detect semantic conflicts, enrich tasks into AWUs, and gate evidence-backed baseline integration |
| 15 | intermediate/05 | Integrating SDD into Enterprise PDLC and CI/CD | **Available** | C07–C14 | AI-2310 exact-revision change envelope, nine trusted delivery gates, registry-backed evidence and source facts, canonical AI-system identity, transition prerequisites, build provenance, single-use authorization receipts, rollout-complete runtime conformance, eleven golden scenarios, and 68-case mutation evaluation |
| 16 | intermediate/06 | Enterprise SDD Governance Control Plane & Agent Instruction Management | **Available** | C03–C04, C11–C15 | AI-2310 canonical policy/rule registries, tri-state applicability, exact effective context, three generated instruction adapters, authenticated workload grants, delegation attenuation, seven fail-closed gates, Course 15 handoff, 16 golden scenarios, and 92-case mutation evaluation |

## Part IV — Agentic PDLC

| Course | Level folder | Topic | Status | Prerequisite | Learner evidence |
| --- | --- | --- | --- | --- | --- |
| 17 | intermediate/07 | From Idea to Verified Implementation: The End-to-End Agentic PDLC | **Available** | Parts I–III | AI-2410 vertical slice with authorization rechecks, structured exact-claim support, registry-backed review, durable replay exercise, reproducible evidence, three real commits, semantic trace mutations, seven experiments, twelve golden scenarios, and 39-case control evaluation |
| 18 | intermediate/08 | Brownfield Development with Agentic Coding Agents | **Available** | C10, C14, C16–C17 | Revision-bound discovery, five-way behavior disposition, semantic delta, compatibility/impact graph, branch-by-abstraction, expand-and-contract, shadow/rollback controls, twelve golden cases, ten experiments, and 24 labelled mutations |
| 19 | intermediate/09 | Bug fixes and small changes | **Available** | C17–C18 | BUG-2415 proportional triage, minimal contract, causal experiment, protected oracle, actual-diff scope, revision-bound red-green receipt, twelve conformance cases, ten experiments, and 30-case evaluation |
| 20 | intermediate/10 | Multi-repository development | **Available** | C10, C17 | AI-2500 parent/child specifications, five real Git repositories, canonical behavioral contracts, executed mixed-version compatibility, exact-revision manifests, rollout/recovery controls, 16 conformance cases, 40 evaluations, and 12 system scenarios |
| 21 | intermediate/11 | Multi-repository parallel-agent delivery | **Available** | C11, C17, C20 | AI-2500 dependency-aware fan-out, authenticated worker scope, resource-enforced leases and fencing, idempotent operations, checkpoint/restart recovery, selective contract invalidation, five-commit integration evidence, 12 conformance cases, and 30 labelled evaluations |
| 22 | intermediate/12 | Pull Request and Review Strategies for Agentic SDD | **Available** | C17–C21 | AI-2500 Git-backed review subjects, protected intent and test oracles, exact-head approval/evidence binding, merge-group conflict detection, 12 conformance cases, 28 labelled evaluations, and 10 review experiments |
| 23 | intermediate/13 | Human approval gates | **Available** | C04, C22 | Exact-subject receipts, dual control, attenuated delegation, bounded emergency containment, atomic single-use execution, durable authority, and audit checkpoints |
| 24 | intermediate/14 | CI/CD Quality Gates and Evidence-Based Release Governance | **Available** | C14–C17, C20–C23 | Real artifact bytes, authenticated teaching provenance, SBOM and revision-bound evidence, manifest-bound approvals, runtime acceptance, unknown-outcome reconciliation, 12 golden scenarios, and 12 adversarial evaluations |

## Part V — Enterprise controls

| Course | Level folder | Topic | Status | Prerequisite | Learner evidence |
| --- | --- | --- | --- | --- | --- |
| 25 | advanced/01 | Enterprise AI governance for agentic software development | **Available** | C15–C17, C23–C24 | AI-UC-2500 relational registry, contextual risk and policy floors, authenticated evidence, exact-subject governance approval, point-of-use enforcement, runtime suspension, 13 golden scenarios, and 13 adversarial decisions |
| 26 | advanced/02 | Enterprise Architecture Governance for Agentic SDD | **Available** | C09, C16–C17, C20–C25 | Real-Git architecture facts, ADR lifecycle, fitness functions, exact exceptions, drift, and targeted impact |
| 27 | advanced/03 | Testing, Quality Engineering, and Independent Verification for Agentic SDD | **Available** | C07–C10, C15, C17, C20–C21, C24–C26 | Three reproducible Git revisions, five protected invariants, SQLite concurrency, property/metamorphic testing, seven critical mutations, six failure experiments, protected AI-evaluation slices, 15 golden scenarios, and 42-case evaluation |
| 28 | advanced/04 | Observability, Runtime Assurance, and Operational Evidence for Agentic SDD | **Available** | C08, C15–C17, C21, C24–C27 | Trace propagation, durable audit reconciliation, privacy, SLOs, agent budgets, and deployment-bound evidence |
| 29 | advanced/05 | Compliance Engineering and Reproducible Audit Evidence for Agentic SDD | **Available** | C23–C28 | Twelve-control catalog, historical deployment and policy assessment, signed bundle replay, exception and remediation evidence, optional OSCAL validation |
| 30 | advanced/06 | Supply-chain controls | Planned | C24, C27 | Provenance, dependency policy, attestations, release gate |
| 31 | advanced/07 | CI/CD enforcement | Planned | C24–C30 | Fail-closed policy pipeline, exceptions, rollback test |

## Part VI — Advanced agentic SDD

| Course | Level folder | Topic | Status | Prerequisite | Learner evidence |
| --- | --- | --- | --- | --- | --- |
| 32 | advanced/08 | Agent context engineering | Planned | C03–C04, C14, C31 | Context manifest, provenance, retrieval/evaluation harness |
| 33 | advanced/09 | Specification decomposition | Planned | C10, C20–C23, C32 | Work graph with contracts, owners, dependencies, stop rules |
| 34 | advanced/10 | Context compression | Planned | C32–C33 | Loss-aware compression and rare-control recall evaluation |
| 35 | advanced/11 | Multi-agent orchestration | Planned | C21, C33–C34 | Coordinator/worker protocol, budgets, idempotency, recovery |
| 36 | advanced/12 | Spec drift | Planned | C10, C28, C32–C35 | Drift detector, taxonomy, repair decision |
| 37 | advanced/13 | Continuous specification | Planned | C28, C31, C36 | Runtime feedback loop and governed spec evolution |
| 38 | advanced/14 | Specification-driven evaluation | Planned | C07–C10, C27, C32–C37 | Traceable eval dataset, independent judge design, release signal |

## Enterprise Agent capstone — Design the operating model

Learners design a real Agentic PDLC for an organization or realistic enterprise portfolio. The deliverable includes:

- operating principles, scope, non-goals, and risk tiers;
- specification repositories/layers, ownership, applicability, inheritance, and exceptions;
- framework and agent-instruction choices with portability/upgrade rationale;
- greenfield, brownfield, bug, small-change, multi-repo, and parallel-agent workflows;
- identity, permissions, sandboxes, budgets, approvals, retries, idempotency, rollback, and audit;
- requirements/design/task/code/evidence traceability;
- CI/CD, security, privacy, AI governance, architecture, compliance, supply-chain, and quality gates;
- delivery and runtime observability, drift, continuous specification, and evaluation;
- rollout stages, enablement, incentives, SLOs, adoption and outcome metrics; and
- a defended trade-off analysis showing where full SDD is intentionally not used.

## Technology choices and rationale

| Mechanism | Role | Selection rationale | Limitation taught explicitly |
| --- | --- | --- | --- |
| Markdown + Git | Durable portable artifacts | Diffable, reviewable, near code | Structure is not correctness or enforcement |
| Python standard library | Offline teaching primitives | Deterministic, credential-free, transparent | Not a production platform recommendation |
| GitHub Spec Kit | Extensible SDD process harness | Constitution, quality gates, cross-artifact analysis, convergence, broad integrations | Must be integrated with enterprise ownership/policy |
| OpenSpec | Current truth + change delta | Brownfield change reasoning and explicit archive semantics | Operating controls remain external |
| Kiro Specs | Requirements/design/tasks variants | Requirements-first/design-first/quick/bug comparisons | Tool approval UX is not enterprise authorization; treated within framework comparison rather than as a standalone course |
| Agent instruction files | Standing local context | Cross-tool/repository proximity | Stochastic adherence and scope conflicts |
| ADRs | Consequential design decisions | Durable alternatives and consequences | Not complete behavioral specs |
| JSON Schema/OpenAPI | Typed data/interface contracts | Machine validation and ecosystem support | Partial view of business/system behavior |
| Policy-as-code and CI | Independent repeatable enforcement | Fail-fast gates and evidence | Only checks encoded policy and available inputs |
| Tests/evaluations/telemetry | Conformance and runtime signals | Observable feedback loop | Oracle, coverage, and attribution limitations |

## Evaluation approach

Every substantive course uses:

`Cases/data → run artifact and implementation → capture observable trace → compute measures → inspect failures → revise owning artifact → retest`

Measures evolve across the program: ambiguity findings, requirement coverage, source/provenance completeness, conflict detection, scenario/invariant coverage, NFR confidence, ADR decision quality, traceability completeness, cross-artifact consistency, policy-gate outcomes, review lead time, change batch size, permission violations, escaped defects, rollback rate, evidence quality, context recall, coordination conflicts, drift age, cost per accepted change, and runtime SLOs.

Notebook results must be generated by included code. Vendor benchmarks and research findings are contextual evidence, never substitutes for evaluation in the learner's organization.

## Diagram plan

- C01: inherited specification context and bounded Agentic PDLC feedback loop.
- C03–C04: hierarchy, applicability, ownership, and exception resolution.
- C10: traceability graph.
- C11: multi-agent coordination control plane, execution waves, and recovery.
- C12–C14: framework artifact/lifecycle comparisons; C15: delivery-control architecture.
- C17–C23: PDLC state machine, work graph, parallel agents, review and approval boundaries.
- C24–C31: layered control/evidence pipeline.
- C32–C38: context supply chain, orchestration, compression loss, drift, continuous evaluation.
- Capstone: enterprise operating-model topology and rollout timeline.

Markdown uses editable Mermaid when appropriate. Notebook diagrams are accessible rendered SVG/PNG assets produced from validated coordinate specifications and inspected at intended size.

## Course 01 redesign record

The initial scaffold contained a narrower lesson, “From idea to verifiable specification.” It was audited before Course 01 development:

- **Retain:** deterministic offline execution, typed dataclasses, observable traces, failure injection, proportionality, notebook validation, Hub/quiz infrastructure, and FieldFlow examples for possible later requirements courses.
- **Deepen:** the prompt-versus-spec distinction, production boundaries, evaluation limits, and evidence concepts.
- **Consolidate:** course vision and roadmap into this plan; first-course navigation into one canonical lesson.
- **Replace:** FieldFlow reservation rules as Course 01's main scenario, because they teach feature contracts but not why agentic coding changes the enterprise PDLC.
- **Add:** Northstar Mutual scenario, six-layer control hierarchy, autonomy gradient, execution boundaries/budgets, conflict precedence, context ablation, current framework landscape, empirical delivery evidence, and enterprise operating-model progression.

The old lesson files are removed from the available curriculum rather than appended to or presented as a second Course 01. A second improvement audit retained Lab A and added:

- **Applicability before precedence:** applicable/not-applicable/uncertain decisions with fail-closed clarification.
- **Full provenance:** owner, source repository/path, version, commit, status, effective date, and exception authority.
- **Lab B:** a miniature Northstar repository with a terse ticket, distributed context, ADR, existing code/tests/infra, unsafe and governed candidate implementations, and temporary-workspace execution.
- **Independent evidence:** specification, policy, architecture, real unit-test, traceability, reviewer, and approval outputs in a release bundle, including explicit unverified risks.
- **Specification persistence:** change specification, living system truth, and decision-history distinctions tied to current Spec Kit and OpenSpec practice.

A third realism audit deepened Lab B into a nine-stage learner workflow: a deficient and internally conflicting Jira ticket; human-readable enterprise policies plus machine-readable controls; starter and reference change packages; candidate-owned versus independent tests; labelled evaluation cases; design/task/code/test/runtime traceability; proposal- and policy-bound approval receipts; and separate merge versus production-release decisions. Course 12 establishes a framework-neutral selection and authority model; Courses 13–14 apply it to Spec Kit and OpenSpec; Course 15 connects specifications to trusted enterprise delivery controls; Course 16 compiles authoritative policy into exact agent context and tool-specific adapters without confusing guidance with authorization or enforcement; Course 17 integrates those controls into the AI-2410 discovery-to-verification vertical slice; Course 18 revisits AI-2410 as a brownfield transition that must preserve approved legacy semantics and reversible migration paths; Course 19 applies proportional controls, causal evidence, protected oracles, and revision-bound red-green evidence to a small but consequential defect; Course 20 coordinates one parent change across five real, independently committed repositories with canonical contracts, compatibility evidence, exact-revision manifests, and recovery planning; and Course 21 adds authenticated parallel workers, fenced ownership, durable retry/recovery, selective invalidation, and an exact-revision integration barrier.

## Course 04 design record

Course 04 continues the Northstar sequence without duplicating Course 03's
applicability resolver. Its focused capability is to connect centrally owned
requirements to project and feature artifacts while preserving authority,
specialization semantics, enforcement, ownership, and change propagation.

- **Scenario:** ticket `AI-2048` adds automatic policy-renewal recommendations
  to the Underwriter Assistant.
- **Core artifact:** a source-oriented `policy-manifest.json` that selects policy
  domains and versions, then records project specializations and approved
  exception references without copying the enterprise catalog.
- **Lab A:** compare copied-policy drift with a graph-based resolver; reject a
  feature weakening, invalid self-approved exception, unauthorized governance
  write, stale parent binding, and documentation-only enforcement claim.
- **Lab B:** complete a requirement-location matrix, owner/consumer/enforcer
  RACI, relationship graph, enforcement map, downstream-impact analysis, and
  bounded agent context before inspecting the reference package.
- **Technology context:** compare NIST OSCAL profiles, OPA management APIs,
  Backstage ownership metadata, GitHub CODEOWNERS/rulesets, Cedar, and portable
  repository manifests by the guarantee each actually provides.
- **Evaluation:** explicit denominators for source coverage, relationship
  integrity, requirement-level enforcement mapping coverage, changed-parent impact recall,
  unauthorized-write rejection, valid-context readiness, and observed runtime
  control effectiveness. Agent-behavior signals remain separate counts rather
  than a composite governance score.
- **Boundaries:** the standard-library implementation validates a teaching
  manifest and structured fixture metadata; it does not authenticate enterprise
  publishers, replace legal/policy judgment, configure external products, or
  prove deployed enforcement.

## Course 05 design record

Course 05 begins Part II by separating requirements discovery from the deeper
syntax and evidence design taught in Courses 06–08. Its focused capability is
to transform an ambiguous agentic-feature request into observable, owned,
versioned requirements and deterministic execution boundaries without allowing
an agent to manufacture domain truth or decision authority.

- **Scenario:** ticket `AI-2176` asks Northstar Mutual to inspect underwriting submissions, identify missing information, draft broker follow-up, and perhaps auto-send “simple” cases while leaving scope, definitions, authority, failure behavior, freshness, and measurement underspecified.
- **Core artifact:** a structured requirements package with stable IDs, revisions, sources, owners, glossary, scope, capabilities, requirements, invariants, open questions, failure rules, tasks, and an explicit agent-authority boundary.
- **Lab A:** compare a lexical ambiguity baseline with evidence-aware review rules; validate requirement structure and provenance; gate capabilities independently; validate typed requirement gaps and draft correspondence; inject stale and changed-approval failures; and inspect semantic change and traceability findings.
- **Lab B:** read ticket, domain rules, stakeholder decisions, and an operational baseline; complete an ambiguity register and starter package; then compare with the reference only after explaining every unresolved decision.
- **Technology context:** compare repository-native Markdown plus structured metadata, JSON/YAML schemas, requirements platforms/ReqIF, model-based tools, and Spec Kit clarification/checklist flows by the guarantees they actually provide.
- **Evaluation:** report precision and recall for both requirement-review detection and draft correspondence with explicit populations, numerators, denominators, and limitations. The fixture does not invent a production model-quality threshold.
- **Boundaries:** analysis and drafting may proceed at autonomy level 1, but automatic delivery stays disabled while `OQ-017` is open. Trusted application code—not a model, prompt, typed object, or simulated receipt—must validate current context, authorization, exact-content approval, policy, and idempotency.

## Course 06 design record

Course 06 teaches learners to choose and connect requirement representations so one owned behavioral
model can direct agents and tests without turning examples, schemas, or model output into authority.

- **Scenario:** ticket `AI-2219` asks a model to interpret broker replies and update underwriting submissions, but leaves field mapping, conflicts, automatic acceptance, freshness, approval, and mutation authority underspecified.
- **Core artifact:** an authority-labelled behavior contract joining SHALL/EARS requirements to a normative decision table, normative examples, a proposal schema, guarded states, invariants, evidence, and typed traceability.
- **Lab A:** diagnose requirement language; check structural readiness and cross-artifact consistency; recompute proposal status from trusted facts; enforce domain, authorization, freshness, approval, state, and frame conditions; inject a dangerous table mutation; and trace semantic change impact.
- **Lab B:** complete the AI-2219 starter requirements, glossary, decision table, scenarios, proposal contract, and state model before inspecting the reference package.
- **Technology context:** compare EARS, Gherkin, decision tables, JSON Schema, state machines, property-based testing, and requirements platforms by the guarantee each provides rather than by file format.
- **Evaluation:** separate a deliberately unsafe model-status baseline from governed application decisions on a labelled synthetic population; retain numerators, denominators, unsafe-action counts, properties, coverage, and explicit limitations.
- **Boundaries:** the model proposes observations; trusted code owns status, policy, approval, transitions, and mutation. Applying an unverified value remains review-required while `OQ-BR-001` is open. A verified conflicting value cannot be replaced automatically or directly; an authorized reviewed replacement must name that exact resolution and bind the current proposal and context.

## Course 07 design record

Course 07 turns the Course 06 behavioral contract into a layered assurance portfolio without
pretending that examples, coverage, an AI score, or a green pipeline proves universal correctness.

- **Scenario:** the Northstar team must decide what evidence supports release of the AI-2219 broker-response capability and which claims still require owners, production telemetry, or wider evaluation.
- **Core artifact:** an acceptance contract linking requirements to positive, negative, boundary, failure, stale-context, security, compatibility, and state criteria; broad invariants and frame conditions remain distinct.
- **Lab A:** execute fourteen criteria, five bounded properties, complete table/state checks, seeded specification and code mutants, tool-boundary checks, evidence freshness, traceability, and owner-controlled gates.
- **Lab B:** repair a weak verification ticket, define evaluation population and slices, complete an evidence manifest and traceability graph, and leave an unowned statistical threshold blocked rather than inventing release authority.
- **Evaluation:** compare a deliberately weak fixed-output baseline with a governed fixed-output fixture across twelve labelled cases and five slices. Both are teaching fixtures; no live model is evaluated and no production-quality claim is made.
- **Evidence:** every record names its producer relationship, revisions, environment or dataset context, numerator, denominator, timestamp, and limitations. Mutation sensitivity and structural coverage remain bounded claims.
- **Runtime boundary:** a zero invariant-violation count is meaningful only with a trustworthy non-zero applicable population. Synthetic runtime events illustrate denominator semantics but do not establish deployed effectiveness.
- **Production upgrade:** authenticated attestations, immutable artifacts, representative and leakage-controlled datasets, human-rater calibration, real contract environments, and runtime observability are explicitly deferred to production systems.

## Course 08 design record

Course 08 turns the Course 06–07 behavioral and evidence contracts into a production-quality contract without inventing performance, reliability, quality, cost, or capacity targets.

- **Scenario:** the AI-2219 broker-response pilot is being considered for rollout across Commercial Underwriting, but the request contains only vague adjectives such as fast, scalable, reliable, secure, and cost-effective.
- **Core artifact:** eleven atomic NFRs across latency, semantic reliability, retry resilience, agent side-effect cardinality, trusted-boundary integrity, unit economics, observability, AI quality, least privilege, privacy, and capacity. Every requirement names population, measurement, target state, ownership, evidence, and failure response.
- **Target governance:** nine approved or invariant requirement values trace to fictional owner decisions with rationale and evidence IDs; cost, AI-quality, and six agent-budget targets remain explicitly unresolved. Numbers never emerge from the vague rollout ticket.
- **Lab A:** validate contracts and workload profiles; calculate p50/p95/p99 with small-sample disclosure, separate semantic from compliant success, trace completeness, governed-budget conformance, cost per successful compliant workflow, and quality slices; then apply owner-controlled gates.
- **Lab B:** repair the rollout ticket, complete workload, target-decision, measurement, degradation, budget, and traceability artifacts, and explain every remaining blocker before consulting the reference.
- **Failure experiments:** contrast a 600-call retry storm with bounded retries and an eight-call circuit threshold; inject raw-content telemetry, missing correlation, loops, and excess side effects; verify that critical dependency failure reduces autonomy.
- **Evidence boundary:** runtime events, workload figures, owner decisions, costs, and fixed quality predictions are synthetic teaching fixtures. They do not prove live-model quality, provider behavior, production SLO attainment, or W1 capacity.
- **Release result:** eight fixture gates pass, cost and AI-quality targets remain blocked, capacity is not measured, six agent budgets lack owner decisions, and production readiness remains false. Separate states replace a misleading composite score.
- **Production upgrade:** authenticated telemetry, representative load and quota tests, durable operation identity, atomic budget/mutation accounting, calibrated evaluation, capability attestations, cost reconciliation, and owner-controlled operational response remain required.

## Course 09 design record

Course 09 reverses Courses 01–08: learners receive a plausible enterprise specification and determine whether it is safe and effective enough for a coding agent.

- **Scenario:** AI-2290 names AI, performance, security, scalability, human review, policy, and testing while leaving semantics, authority, failure behavior, evidence, provenance, and autonomy unsafe.
- **Review model:** correctness, completeness, clarity, consistency, verifiability, traceability, authority, maintainability, autonomy, and decision ownership produce typed `blocking`, `review`, or `informational` findings—not a composite score.
- **Baseline:** lexical presence finds 7/7 responsible-sounding concepts and incorrectly looks complete, demonstrating specification theater.
- **Lab A:** review statements, scenario classes, policy/exception metadata, artifact structure, agent permissions, evidence, semantic traceability, and generated context; then issue a scoped readiness decision.
- **Lab B:** inspect the AI-2290 candidate package, complete reviewer-owned starter findings, route repairs to owning sources, and compare with a clean reference package and bounded autonomy contract.
- **Traceability experiment:** structural link coverage is 10/10 while semantic link validity is 1/10, proving that relationship presence is not relationship correctness.
- **Extended review:** authority heuristics, derived intent, self-confirming loops, uncertainty scope, requirement shape, enforcement, approvals, retries, NFR/gate states, lifecycle, repository reconciliation, migration, rollout controls, fallback, observability, and bounded production claims are exercised separately from the core candidate count.
- **Evaluation:** 35 labelled deterministic cases exercise positive, negative, and boundary rules with 78 expected finding labels, explicit false-positive/false-negative reporting, and clean controls. Results are fixture coverage, not general reviewer accuracy.
- **Readiness boundary:** the candidate stops with 16 blocking and 24 review findings. The repaired fixture becomes ready only for bounded implementation; capability review permits four work areas while automatic mutation remains blocked. None of these decisions authorize exceptions, deployment, or production release.
- **Production upgrade:** authenticated sources/owners, exact revision binding, protected reviewer state, independently labelled cross-domain evaluation, three-way repository reconciliation, migration/rollback rehearsal, tested rollout controls, fallback capacity, privacy-safe observability, severity calibration, expiring waivers, drift detection, and policy-backed CI remain required.

## Course 10 design record

Course 10 starts where Course 09 ends: an approved specification is eligible for bounded implementation, but still must be translated into a repository-specific plan without laundering execution, architecture, product, policy, or release authority.

- **Scenario:** the Northstar team plans AI-2219’s proposal-only broker-response flow while preserving provenance, verified-value safety, review ownership, and the model-facing mutation boundary.
- **Core artifacts:** an exact specification/repository/ADR binding, requirement-guided discovery, six dispositions, task justification, a six-node work-unit DAG, contract registry, typed stop catalog, temporary permission requests, readiness-evidence catalog, bounded execution context, and separate rollout boundary.
- **Lab A:** diagnose a ticket-shaped candidate, validate provenance and dispositions, compare contract-inferred with explicit dependencies, identify a coarse-indicator critical path, detect unsafe scopes and permissions, route consequential discoveries, evaluate drift, validate completion reports, and enforce lifecycle evidence gates.
- **Lab B:** complete starter discovery, plan, and work-unit artifacts before comparing with the governed reference package.
- **Ownership model:** accountable teams and required reviewers remain distinct from execution-agent assignment; work units encode may-decide, may-propose, may-not-decide, protected decisions, and eight stop conditions routed through ASK, PROPOSE, or STOP. Permission profiles remain external, temporary requests rather than self-grants.
- **Parallelism:** the contract unit precedes extraction and validation, which can run concurrently with exclusive write ownership; conflict, review, and dedicated integration work follow in three additional waves.
- **Traceability:** seven of seven in-scope requirements have dispositions and complete requirement → work unit → task → semantic implementation unit → evidence chains. Coverage is structural and never presented as plan correctness.
- **Evaluation:** 30 transparent deterministic cases yield 30 expected findings with zero fixture false positives or false negatives. The result is labelled rule coverage, not planner accuracy on real repositories.
- **Release boundary:** plan-ready implementation, merge assessment, release/rollout planning, shadow execution, and enablement remain separate decisions; shadow safety requirements do not authorize activation.
- **Evidence boundary:** all approvals, revisions, permission profiles, estimates, and outputs are synthetic. The package does not authenticate owners, provision permissions, execute agents, prove implementation, approve merge, or authorize release.
- **Production upgrade:** signed provenance, repository APIs, protected ownership, runtime permission brokerage, durable scheduler state, concurrency leases, immutable evidence, change-impact services, independent verification, audit retention, and CI/policy enforcement remain required.

## Course 11 design record

Course 11 starts with Course 10's six-node work-unit graph and asks a different question: how can several agents execute it without turning concurrency into duplicate work, hidden authority, integration debt, or unreviewable queues?

- **Scenario:** Northstar coordinates AI-2219 across contract, extraction, validation, conflict, review, and integration work while preserving the approved behavior and bounded decision rights.
- **Decision boundary:** multiple agents are justified only by separable work, stable interfaces, independent evidence, and expected flow benefit. A single-agent baseline remains visible, and low-risk local changes remain single-owner work.
- **Control plane:** a deterministic state machine owns dependency transitions, pull scheduling, budgets, idempotency, identity checks, leases, locks, event validation, retry routing, and evidence invalidation. Agents retain bounded implementation and proposal work, not orchestration authority.
- **Identity and authority:** `PLANNED` and `READY` units remain unassigned. Successful pull dispatch atomically binds an expiring workload identity, exact temporary permission, lease, and lock; their lifetimes are ordered and released together. Delegation may narrow but never amplify authority; integration may diagnose and propose but cannot change shared contracts, acceptance criteria, authorization semantics, or architecture.
- **Parallelism:** five dependency waves expose one safe parallel pair. Each unit receives a dedicated branch, pinned base, context digest, exclusive writable paths, and typed review queues.
- **Handoffs and recovery:** durable artifacts preserve outputs, contract revisions, evidence, discoveries, unresolved items, partial state, current context, and inspection outcomes—not private reasoning.
- **Flow:** pull scheduling combines implementation slots with human-review capacity and work-in-progress limits. The objective is evidence-bearing change throughput, not keeping every agent active.
- **Evaluation:** 36 transparent deterministic mutation cases produce 38 expected findings with zero fixture false positives or false negatives. The result is rule-regression coverage, not general orchestrator accuracy or a productivity benchmark.
- **Evidence boundary:** all identities, permissions, approvals, revisions, timings, events, and results are fictional fixtures. The course does not execute agents, authenticate workloads, provision access, approve merge, or authorize release.
- **Production upgrade:** authenticated workload identity, short-lived capability brokerage, protected repository APIs, durable transactional state, signed authority artifacts, immutable event/evidence storage, distributed tracing, reviewer-capacity telemetry, independent assurance, and CI/policy enforcement remain required.

## Course 18 design record

Course 18 begins with Course 17's approved additive risk-summary capability and asks what changes when the target repository already contains authoritative code, external consumers, persistent data, operational history, defects, and unknown dependencies.

- **Scenario:** Northstar adds an evidence-grounded, non-authoritative summary proposal alongside the Underwriter Assistant's deterministic risk category and human review workflow.
- **Four truths:** repository, runtime, specification, and stakeholder evidence remain separately attributable. Disagreement becomes a discrepancy record; a coding agent cannot select authority by recency, proximity, or convenience.
- **Discovery:** a manifest binds inspected paths, dependencies, confidence, provenance, unknown consumers, and open questions to a full commit. Stale repository or specification identity invalidates affected work.
- **Behavior model:** characterization evidence is classified as `PRESERVE`, `MODIFY`, `RETIRE`, `DEFECT`, or `UNKNOWN`; unknown behavior blocks retirement, and observed defects do not become target requirements automatically.
- **Delta and impact:** deterministic classification, HIGH-risk review, v1 semantics, and legacy reads remain in the accepted baseline. The approved delta adds proposals and idempotent persistence without any retirement. The impact graph covers five consumers, state, events, authority, operations, and protected invariants.
- **Migration:** branch by abstraction, expand and contract, shadow execution, limited exposure, and rollback keep old and new paths compatible. A transactional uniqueness constraint makes retries idempotent at the state boundary. Feature flags never grant authorization.
- **Evidence:** the lab runs ten focused experiments, twelve golden decisions, and 24 labelled mutations. Selective regression retains three protected invariants regardless of the discovered dependency graph.
- **Authority boundary:** the package stops at integration-review eligibility. Merge, deployment, legacy retirement, and business outcome remain explicitly unauthorized and unproven.
- **Production upgrade:** authenticated repository/runtime sources, service and contract catalogs, verifiable provenance, database-specific concurrency and recovery tests, representative shadow populations, identity/policy enforcement, operational rehearsal, and protected review gates remain required.

## Course 19 design record

Course 19 narrows the lens from a brownfield modernization to a one-character boundary defect, then shows why small scope does not imply low consequence or low uncertainty.

- **Scenario:** Northstar defect `BUG-2415` reports that score 80 is classified as `MEDIUM` even though `REQ-RISK-010@3` places it in `HIGH` and requires human review.
- **Proportionality:** consequence, authority, scope, reversibility, uncertainty, and exposure select `LIGHTWEIGHT`, `STRUCTURED`, or `GOVERNED`; trusted mandatory modes cannot be downgraded by an agent.
- **Contract:** the minimal package binds repository/specification revisions, observation, expected behavior, authority, writable/protected paths, non-goals, evidence, and stop conditions.
- **Causal evidence:** four hypotheses predict different observations. The trusted harness distinguishes `UNIT_CAUSE_CONFIRMED` from `PRODUCTION_PATH_CAUSE_CONFIRMED`, so an upstream normalization fault cannot hide behind a green unit test.
- **Oracle and scope:** the approved contract and work unit are loaded outside candidate data. The harness creates real baseline/candidate Git commits, derives additions, modifications, deletions, and rename paths, and treats agent-declared purpose as review metadata rather than proof.
- **Evidence:** the same focused regression fails on the baseline commit and passes on the candidate commit. The candidate supplies an evidence reference; a trusted registry resolves the independently generated receipt bound to both commits and the protected oracle digest.
- **Evaluation:** ten executable failure experiments, twelve conformance cases, and 30 single/combined mutations are derived from artifact behavior. A naive self-reported baseline accepts all twelve comparison cases, making its unsafe omissions observable without claiming production performance.
- **Authority boundary:** course-fixture validation reports `PASS` separately from the exact candidate's `READY_FOR_INTEGRATION_REVIEW` assessment; merge and deployment remain separate trusted decisions.
- **Production upgrade:** repository-derived rename/copy diffs, symlink and case-folding hardening, isolated runners, workload identity, signed provenance, protected artifact registries, flaky-test controls, historical evaluation populations, and enforced branch policies remain required.

## Course 20 design record

Course 20 expands the execution boundary from one repository to a system change spanning five independently owned and deployed repositories.

- **Scenario:** Northstar change `AI-2500` adds an AI-assisted broker-document review flow across Document Service, AI Service, Review Service, Underwriting API, and Underwriter UI.
- **Hierarchy:** a revisioned parent owns end-to-end behavior; five child specs describe repository contributions without redefining enterprise, domain, or shared system meaning.
- **Contract:** `CONTRACT-CLASSIFICATION-001@2` adds tenant identity, trusted ambiguity status, observable confidence, evidence, and model provenance. A normative behavioral contract requires ambiguity-driven review regardless of confidence. Canonical ownership, digest binding, impact analysis, owner review, work-unit invalidation, and replanning prevent a repository agent from changing it unilaterally.
- **Real repositories:** every run creates five temporary Git repositories, commits baseline and candidate states, runs local tests, derives full commit IDs and changed paths, then deletes the workspaces.
- **Coordination:** requirement, contract, implementation, and deployment graphs stay distinct. Repository work units bind changed repositories to parent/child identity, base commit, contract revision, paths, decision rights, evidence, and stops; explicit dispositions bind every changed and unchanged dependency.
- **Compatibility and rollout:** actual v1/v2 producer outputs are passed through actual v1/v2 consumers. `AI v2 / Review v1` is incompatible while `AI v1 / Review v2` is safe, requiring a consumer-first expand-and-contract rollout whose transitions are guarded by observed prerequisites.
- **System evidence:** an exact-revision manifest and receipt bind five commits, the contract digest, a result-artifact digest, and parent requirement obligations to 12 executable scenarios covering review authority, provenance, tenant isolation, idempotency, stale approval, dependency failure, mixed versions, and single authority.
- **Evaluation:** 16 conformance cases and 40 labelled mutations compare an unsafe local-CI-only baseline with artifact- and execution-derived decisions. Counts describe fixture coverage, not general agent or production-system accuracy.
- **Authority boundary:** the package stops at `READY_FOR_INTEGRATION_REVIEW`; contract approval, architecture approval, merge, deployment, activation, and contract retirement remain separate accountable decisions.
- **Production upgrade:** authenticated identities, signed provenance, isolated candidate execution, a durable contract/dependency registry, real contract tooling, deployment receipts, runtime version telemetry, consumer inventory, and recovery rehearsal remain required.

## Course 21 design record

Course 21 begins with Course 20's five-repository revision set and asks how several coding agents can execute it concurrently without converting faster code generation into stale writes, duplicate effects, broadened authority, or late integration failure.

- **Scenario:** Northstar executes `AI-2500` across Document Service, AI Service, Review Service, Underwriting API, and Underwriter UI while preserving the parent requirements and approved contract.
- **Partitioning:** a six-node work graph makes the contract a verified prerequisite; Document, AI, and Review form the independent wave; API and UI remain dependency-bound. Missing edges are review obligations, not proof of independence.
- **Identity and ownership:** authenticated worker principals receive repository- and path-bounded capabilities. Atomic lease acquisition increments one generation; the protected submission service rejects stale generations, expired grants, stale base commits, stale contracts, symbolic revisions, and actual-path expansion.
- **Retries and recovery:** logical operation identity reconciles unknown PR outcomes; attempt budgets terminate persistent failures; structured checkpoints bind work unit, generation, base, contract, artifacts, evidence, discoveries, and unresolved questions. Coordinator restart restores lease and idempotency state.
- **Contract change:** workers may propose revision 3 but cannot approve it. Accountable approval invalidates AI and Review plus transitive API/UI work and evidence while preserving independently valid Document work.
- **Integration:** five repository receipts, six system checks, the approved contract digest, and the exact component commits produce one revision-set digest. A changed commit, failed scenario, untrusted verifier, or attempted self-authorization blocks the barrier.
- **Evaluation:** 12 executable conformance scenarios and 30 labelled decisions (7 positive, 15 negative, 5 boundary, and 3 failure/recovery) exercise the actual state machine and Git-derived subjects. A deterministic event simulation compares 30-hour sequential, 23-hour naive-parallel, and 20-hour governed-parallel fixture paths without presenting them as production benchmarks.
- **Authority boundary:** the package stops at `READY_FOR_INTEGRATION_REVIEW`; merge, deployment, activation, architecture approval, and contract retirement remain external accountable decisions.
- **Production upgrade:** attested workload identity, transactional durable state, resource-enforced fencing, protected GitHub App operations, signed provenance, queue redelivery, clock/failover testing, complete dependency discovery, reviewer-capacity telemetry, and independent release controls remain required.

## Risk boundaries

- AI-generated specifications, reviews, policies, and evaluations are proposals unless an accountable owner approves them.
- Natural-language instructions do not replace authorization, sandboxing, egress controls, secrets management, policy enforcement, or independent review.
- Passing tests/evaluations establishes only what the selected evidence and oracle support.
- Formalized controls can be incomplete, stale, contradictory, or wrongly scoped; context selection itself must be evaluated.
- Multi-agent and retry workflows require bounded execution, idempotency, stop conditions, and recovery.
- Examples remain offline by default and never require production data or hidden credentials.

## Definition of done for a course

A topic becomes **Available** only when its chapter, primary notebook, reusable `lab.py`, focused checkpoint, Hub entry, and quiz questions form one coherent scenario and pass local validation. It must include a baseline, instrumentation, multiple meaningful experiments, failure injection and mitigation, evaluation with explicit limitations, production upgrade path, exercises, primary/official sources, and adjacent-course links.

Every intermediate and advanced course must also modify or evaluate a realistic software artifact—not only simulate the idea. Its learning package must connect theory, controlled implementation, repository work, failure behavior, and evidence. Beginner courses introduce this pattern progressively; Course 01 includes both a simulation and repository lab so learners see the destination from the start.
