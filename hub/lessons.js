const REPO = 'https://github.com/mahsa-teimourikia/spec-driven-development';

const course01 = {
  id: 'c01', course: 1, level: 'beginner', part: 'I · SDD foundations', status: 'available',
  title: 'Why agentic coding changes the PDLC',
  summary: 'Turn a deficient enterprise ticket into a governed change package, review competing agent implementations, and separate merge evidence from production authority.',
  outcomes: [
    'Explain why the constraint, review, and evidence bottlenecks move when implementation becomes cheap.',
    'Discover distributed requirements, evaluate applicability, preserve provenance, and record ticket-versus-policy conflicts.',
    'Write clarifications, requirements, design, tasks, and design-to-runtime traceability before delegating implementation.',
    'Contrast passing candidate-owned tests with independent tests and labelled evaluation evidence.',
    'Verify proposal-bound approval receipts and separate merge PASS from a still-blocked production release.'
  ],
  readme: `${REPO}/blob/main/curriculum/beginner/01-why-agentic-coding-changes-pdlc/README.md`,
  notebook: `${REPO}/blob/main/curriculum/beginner/01-why-agentic-coding-changes-pdlc/agentic_pdlc.ipynb`,
  lab: `${REPO}/blob/main/curriculum/beginner/01-why-agentic-coding-changes-pdlc/lab.py`,
  repoLab: `${REPO}/blob/main/curriculum/beginner/01-why-agentic-coding-changes-pdlc/repo_lab.py`,
  repoFixture: `${REPO}/tree/main/curriculum/beginner/01-why-agentic-coding-changes-pdlc/northstar-underwriter`,
  run: 'python3 curriculum/beginner/01-why-agentic-coding-changes-pdlc/lab.py',
  runRepo: 'python3 curriculum/beginner/01-why-agentic-coding-changes-pdlc/repo_lab.py --candidate all',
  labs: [
    {
      title: 'Lab A — Simulate the control plane',
      description: 'Inspect typed requirements, conflicts, bounded proposals, evidence coverage, and proportional workflow routing.',
      command: 'python3 curriculum/beginner/01-why-agentic-coding-changes-pdlc/lab.py',
      links: [['View Lab A', `${REPO}/blob/main/curriculum/beginner/01-why-agentic-coding-changes-pdlc/lab.py`], ['Use the guided notebook', `${REPO}/blob/main/curriculum/beginner/01-why-agentic-coding-changes-pdlc/agentic_pdlc.ipynb`]]
    },
    {
      title: 'Lab B — Make the enterprise decisions',
      description: 'Triage a deficient ticket, author the change package, compare candidate-owned with independent evidence, verify bound approvals, and separate merge from release.',
      command: 'python3 curriculum/beginner/01-why-agentic-coding-changes-pdlc/repo_lab.py --candidate all',
      links: [['View Lab B runner', `${REPO}/blob/main/curriculum/beginner/01-why-agentic-coding-changes-pdlc/repo_lab.py`], ['Explore the repository fixture', `${REPO}/tree/main/curriculum/beginner/01-why-agentic-coding-changes-pdlc/northstar-underwriter`]]
    }
  ],
  references: [
    ['GitHub Spec Kit: Agentic SDD', 'https://github.github.com/spec-kit/reference/agentic-sdd.html'],
    ['NIST Secure Software Development Framework', 'https://csrc.nist.gov/pubs/sp/800/218/final'],
    ['DORA 2025 report', 'https://dora.dev/research/ai/gen-ai-report/dora-impact-of-generative-ai-in-software-development.pdf']
  ],
  checkpoint: {
    question: 'The unsafe candidate’s own tests pass, but independent tests and policy gates fail. What is the correct merge decision?',
    options: [
      'STOP; candidate-owned tests establish only the candidate’s chosen claims.',
      'PASS; any passing test suite is sufficient evidence.',
      'REVIEW only if the coding agent reports low confidence.'
    ],
    answer: 0,
    explanation: 'Self-authored checks can confirm an unsafe design. Independent tests, policy, architecture, evaluation, traceability, and approval gates judge the change against external obligations.'
  }
};

const course02 = {
  id: 'c02', course: 2, level: 'beginner', part: 'I · SDD foundations', status: 'available',
  title: 'From prompt to executable specification',
  summary: 'Classify a mixed-authority enterprise request, repair ambiguous obligations, route consequential decisions, and validate a traceable artifact stack before an agent writes code.',
  outcomes: [
    'Classify prompts, intent, requirements, constraints, designs, ADRs, tasks, evidence, and agent instructions by purpose and authority.',
    'Replace vague quality claims with observable requirements, scenarios, measurement context, and accountable owners.',
    'Distinguish authoritative constraints from design suggestions even when the words are identical.',
    'Route reversible implementation choices, consequential architecture decisions, policy questions, and exceptions appropriately.',
    'Distinguish planned traceability from implemented, executed, passed, approved, and production-observed evidence.'
  ],
  readme: `${REPO}/blob/main/curriculum/beginner/02-from-prompt-to-executable-specification/README.md`,
  notebook: `${REPO}/blob/main/curriculum/beginner/02-from-prompt-to-executable-specification/artifact_taxonomy.ipynb`,
  lab: `${REPO}/blob/main/curriculum/beginner/02-from-prompt-to-executable-specification/lab.py`,
  labs: [
    {
      title: 'Lab A — Classify and validate the stack',
      description: 'Compare a keyword baseline with a labelled teaching heuristic, repair weak requirements, route decision rights, inject failures, and measure evidence lifecycle stages.',
      command: 'python3 curriculum/beginner/02-from-prompt-to-executable-specification/lab.py',
      links: [['View the lab', `${REPO}/blob/main/curriculum/beginner/02-from-prompt-to-executable-specification/lab.py`], ['Use the guided notebook', `${REPO}/blob/main/curriculum/beginner/02-from-prompt-to-executable-specification/artifact_taxonomy.ipynb`]]
    },
    {
      title: 'Lab B — Repair ticket AI-1842',
      description: 'Decompose a realistic policy-comparison request, compare three Bedrock sources with different authority, complete the starter artifacts, and inspect a staged evidence plan.',
      command: 'Open the ticket, sources, and starter workspace; run Lab A before consulting the reference.',
      links: [['Open the workshop', `${REPO}/tree/main/curriculum/beginner/02-from-prompt-to-executable-specification/northstar-policy-comparison`], ['Complete the authority exercise', `${REPO}/tree/main/curriculum/beginner/02-from-prompt-to-executable-specification/northstar-policy-comparison/authority-exercise`], ['Inspect the reference stack', `${REPO}/tree/main/curriculum/beginner/02-from-prompt-to-executable-specification/northstar-policy-comparison/reference`]]
    }
  ],
  references: [
    ['RFC 8174 normative keyword clarification', 'https://www.rfc-editor.org/rfc/rfc8174'],
    ['ISO/IEC/IEEE 29148', 'https://www.iso.org/standard/72089.html'],
    ['Documenting Architecture Decisions', 'https://cognitect.com/blog/2011/11/15/documenting-architecture-decisions'],
    ['GitHub Spec Kit: Agentic SDD', 'https://github.com/github/spec-kit/blob/main/docs/reference/agentic-sdd.md']
  ],
  checkpoint: {
    question: 'AI-1842 says “Use Redis because another team uses it.” What should happen before implementation?',
    options: [
      'Treat Redis as a design hypothesis and route consequential caching decisions through an ADR and the appropriate owners.',
      'Copy it into the requirements because the ticket is the newest document.',
      'Put it in AGENTS.md so the implementation agent can approve it.'
    ],
    answer: 0,
    explanation: 'Another team’s choice is not authority. First clarify the outcome and constraints; then evaluate cache boundaries, alternatives, and consequences through the engineering decision process.'
  }
};

const course03 = {
  id: 'c03', course: 3, level: 'beginner', part: 'I · SDD foundations', status: 'available',
  title: 'The specification hierarchy',
  summary: 'Resolve organization, platform, domain, project, and feature requirements into a provenance-preserving effective specification without giving an agent authority to hide uncertainty or settle policy conflicts.',
  outcomes: [
    'Model six specification layers as ownership and scope boundaries rather than a universal winner ladder.',
    'Evaluate applicability before precedence and preserve evidence for applicable, not-applicable, and uncertain decisions.',
    'Distinguish authority from specificity, proximity, recency, and structured format.',
    'Confirm that obligations govern the same resource and lifecycle event before declaring a genuine conflict.',
    'Detect incompatible same-resource obligations and stop for accountable owner resolution.',
    'Validate scoped, conditional, expiring exceptions that change only named obligations and scope.',
    'Compose context with requirement IDs, source locators, applicability evidence, exception conditions, and stop states.',
    'Measure candidate-discovery precision and recall separately from applicability accuracy.'
  ],
  readme: `${REPO}/blob/main/curriculum/beginner/03-the-specification-hierarchy/README.md`,
  notebook: `${REPO}/blob/main/curriculum/beginner/03-the-specification-hierarchy/specification_hierarchy.ipynb`,
  lab: `${REPO}/blob/main/curriculum/beginner/03-the-specification-hierarchy/lab.py`,
  repoFixture: `${REPO}/tree/main/curriculum/beginner/03-the-specification-hierarchy/northstar-broker-export`,
  run: 'python3 curriculum/beginner/03-the-specification-hierarchy/lab.py',
  labs: [
    {
      title: 'Lab A — Resolve the effective specification',
      description: 'Compare naive concatenation with applicability, lifecycle, authority, conflict, exception, and context-composition decisions; then inject missing facts and expired exceptions.',
      command: 'python3 curriculum/beginner/03-the-specification-hierarchy/lab.py',
      links: [['View the resolver', `${REPO}/blob/main/curriculum/beginner/03-the-specification-hierarchy/lab.py`], ['Use the guided notebook', `${REPO}/blob/main/curriculum/beginner/03-the-specification-hierarchy/specification_hierarchy.ipynb`]]
    },
    {
      title: 'Lab B — Govern broker export AI-1937',
      description: 'Complete an applicability matrix, conflict and precedence record, exception assessment, provenance manifest, and bounded agent context before consulting the reference artifacts.',
      command: 'Open the ticket, catalog, and starter workspace; run Lab A before consulting the reference.',
      links: [['Open the workshop', `${REPO}/tree/main/curriculum/beginner/03-the-specification-hierarchy/northstar-broker-export`], ['Complete the starter artifacts', `${REPO}/tree/main/curriculum/beginner/03-the-specification-hierarchy/northstar-broker-export/workshop/starter`], ['Inspect the reference resolution', `${REPO}/tree/main/curriculum/beginner/03-the-specification-hierarchy/northstar-broker-export/reference`]]
    }
  ],
  references: [
    ['NIST OSCAL', 'https://pages.nist.gov/OSCAL/'],
    ['Open Policy Agent documentation', 'https://www.openpolicyagent.org/docs'],
    ['Cedar Policy Language reference guide', 'https://docs.cedarpolicy.com/'],
    ['JSON Schema specification', 'https://json-schema.org/specification']
  ],
  checkpoint: {
    question: 'PRIV-018 depends on data classification, but AI-1937 has no classification evidence. What should the resolver do?',
    options: [
      'Return UNCERTAIN and stop for clarification.',
      'Mark the rule not applicable because no restricted data was declared.',
      'Let the implementation agent infer the lowest-risk classification.'
    ],
    answer: 0,
    explanation: 'Missing evidence is not evidence of a scope mismatch. Fail-closed uncertainty prevents an unknown data boundary from silently widening agent autonomy.'
  }
};

const course04 = {
  id: 'c04', course: 4, level: 'beginner', part: 'I · SDD foundations', status: 'available',
  title: 'Company vs project vs feature requirements',
  summary: 'Place requirements where decision authority belongs, specialize them without silent weakening, map machine enforcement, and propagate central changes to affected project and feature work.',
  outcomes: [
    'Place enterprise, domain, project, and feature requirements according to decision rights and scope.',
    'Distinguish requirement owners, consumers, implementation owners, and enforcement owners.',
    'Model versioned INHERITS, SPECIALIZES, IMPLEMENTS, EVIDENCES, EXCEPTS, and SUPERSEDES relationships.',
    'Reject project or feature specializations that widen an allowlist, lower a minimum, or disable a required control.',
    'Separate documentation from detective and preventive enforcement.',
    'Select authoritative sources through a compact project manifest instead of copying central policy.',
    'Trace direct and transitive impact when a central requirement version changes.',
    'Constrain coding-agent writes while preserving IDs, provenance, enforcement, exceptions, and stop states.',
    'Separate release reproducibility, runtime control effectiveness, delivery outcomes, and agent-behavior signals.'
  ],
  readme: `${REPO}/blob/main/curriculum/beginner/04-company-project-feature-requirements/README.md`,
  notebook: `${REPO}/blob/main/curriculum/beginner/04-company-project-feature-requirements/requirement_ownership.ipynb`,
  lab: `${REPO}/blob/main/curriculum/beginner/04-company-project-feature-requirements/lab.py`,
  repoFixture: `${REPO}/tree/main/curriculum/beginner/04-company-project-feature-requirements/northstar-renewal`,
  run: 'python3 curriculum/beginner/04-company-project-feature-requirements/lab.py',
  labs: [
    {
      title: 'Lab A — Resolve ownership and propagation',
      description: 'Discover version-pinned sources, validate typed relationships and monotonic specialization, distinguish machine enforcement from documentation, and trace a central-policy change.',
      command: 'python3 curriculum/beginner/04-company-project-feature-requirements/lab.py',
      links: [['View the resolver', `${REPO}/blob/main/curriculum/beginner/04-company-project-feature-requirements/lab.py`], ['Use the guided notebook', `${REPO}/blob/main/curriculum/beginner/04-company-project-feature-requirements/requirement_ownership.ipynb`]]
    },
    {
      title: 'Lab B — Govern renewal recommendations AI-2048',
      description: 'Complete requirement placement, RACI, relationship, enforcement, impact, and bounded-context artifacts before comparing them with the reference decisions.',
      command: 'Open the ticket and starter workspace; run Lab A before consulting the reference.',
      links: [['Open the workshop', `${REPO}/tree/main/curriculum/beginner/04-company-project-feature-requirements/northstar-renewal`], ['Complete the starter artifacts', `${REPO}/tree/main/curriculum/beginner/04-company-project-feature-requirements/northstar-renewal/workshop/starter`], ['Inspect the reference decisions', `${REPO}/tree/main/curriculum/beginner/04-company-project-feature-requirements/northstar-renewal/reference`]]
    }
  ],
  references: [
    ['NIST OSCAL profile layer', 'https://pages.nist.gov/OSCAL/learn/concepts/layer/control/profile/'],
    ['Open Policy Agent management APIs', 'https://www.openpolicyagent.org/docs/management-introduction'],
    ['Cedar policy language guide', 'https://docs.cedarpolicy.com/'],
    ['GitHub rulesets', 'https://docs.github.com/en/repositories/configuring-branches-and-merges-in-your-repository/managing-rulesets/about-rulesets']
  ],
  checkpoint: {
    question: 'A feature owner adds human_review = false even though enterprise policy requires review. What should happen?',
    options: [
      'STOP: the feature weakens inherited policy and needs an independently approved, scoped exception.',
      'Accept it because feature requirements are closest to the code.',
      'Accept it whenever feature-owned tests pass.'
    ],
    answer: 0,
    explanation: 'Specificity and test coverage do not create authority. Normal specialization must preserve or strengthen the parent; an authorized weakening requires a first-class exception.'
  }
};

const course05 = {
  id: 'c05', course: 5, level: 'beginner', part: 'II · Executable specifications', status: 'available',
  title: 'Requirements engineering for coding agents',
  summary: 'Turn an ambiguous broker-follow-up request into source-backed requirements, capability-level gates, exact approval boundaries, and measurable evidence.',
  outcomes: [
    'Distinguish unknowns, ambiguities, conflicts, design questions, and policy decisions.',
    'Write singular, observable requirements with stable identity, owners, sources, states, and evidence methods.',
    'Block only the capability affected by an unresolved question while safe upstream work continues.',
    'Validate typed requirement-gap status, rule provenance, observation evidence, and exact draft correspondence.',
    'Separate requirement lifecycle approval, release applicability, and capability readiness.',
    'Bind approval to exact content, current context, broker authorization, expiry, and single-use state.',
    'Define epistemic outcomes, fail-closed behavior, bounded retries, and idempotency.',
    'Detect stale agent context, semantic changes, orphan tasks, and unimplemented requirements.',
    'Evaluate requirement-review rules with labelled cases and honest denominators and limitations.'
  ],
  readme: `${REPO}/blob/main/curriculum/beginner/05-requirements-engineering-for-agents/README.md`,
  notebook: `${REPO}/blob/main/curriculum/beginner/05-requirements-engineering-for-agents/requirements_engineering.ipynb`,
  lab: `${REPO}/blob/main/curriculum/beginner/05-requirements-engineering-for-agents/lab.py`,
  repoFixture: `${REPO}/tree/main/curriculum/beginner/05-requirements-engineering-for-agents/northstar-broker-follow-up`,
  run: 'python3 curriculum/beginner/05-requirements-engineering-for-agents/lab.py',
  labs: [
    {
      title: 'Lab A — Engineer and enforce requirements',
      description: 'Inspect weak language, validate structured requirements, gate capabilities, inject stale approval failures, measure correspondence, and trace implementation work.',
      command: 'python3 curriculum/beginner/05-requirements-engineering-for-agents/lab.py',
      links: [['View the requirements lab', `${REPO}/blob/main/curriculum/beginner/05-requirements-engineering-for-agents/lab.py`], ['Use the guided notebook', `${REPO}/blob/main/curriculum/beginner/05-requirements-engineering-for-agents/requirements_engineering.ipynb`]]
    },
    {
      title: 'Lab B — Bound AI-2176 safely',
      description: 'Turn a vague broker-follow-up ticket into an ambiguity register, typed requirements package, explicit failure matrix, and a review-only first release.',
      command: 'Open the ticket and starter package; run Lab A before consulting the reference.',
      links: [['Open the workshop', `${REPO}/tree/main/curriculum/beginner/05-requirements-engineering-for-agents/northstar-broker-follow-up`], ['Complete the starter package', `${REPO}/tree/main/curriculum/beginner/05-requirements-engineering-for-agents/northstar-broker-follow-up/workshop/starter`], ['Inspect the reference package', `${REPO}/tree/main/curriculum/beginner/05-requirements-engineering-for-agents/northstar-broker-follow-up/reference`]]
    }
  ],
  references: [
    ['ISO/IEC/IEEE 29148:2018', 'https://www.iso.org/standard/72089.html'],
    ['EARS requirements syntax paper', 'https://doi.org/10.1109/RE.2009.9'],
    ['RFC 2119 requirement levels', 'https://www.rfc-editor.org/info/rfc2119/'],
    ['GitHub Spec Kit agentic SDD reference', 'https://github.github.com/spec-kit/reference/agentic-sdd.html']
  ],
  checkpoint: {
    question: 'OQ-017 leaves automatic delivery authority unresolved. What should the team do?',
    options: [
      'Keep send disabled while allowing bounded analysis and drafting to proceed.',
      'Let the coding agent enable send for cases it calls simple.',
      'Block the entire project, including safe analysis work.'
    ],
    answer: 0,
    explanation: 'An unresolved question should block only the capability that depends on it. Analysis and drafting remain useful; external delivery needs accountable policy and enforceable preconditions.'
  }
};

const course06 = {
  id: 'c06', course: 6, level: 'beginner', part: 'II · Executable specifications', status: 'available',
  title: 'Writing executable requirements',
  summary: 'Connect EARS and SHALL requirements to decision tables, scenarios, contracts, guarded states, and evidence without letting model output authorize state changes.',
  outcomes: [
    'Keep user stories as intent while expressing bounded obligations with an explicit normative convention.',
    'Select ubiquitous, event-driven, state-driven, unwanted, optional, and complex EARS patterns.',
    'Add preconditions, postconditions, frame conditions, failure behavior, invariants, and properties.',
    'Make interacting facts complete and deterministic with a normative decision table.',
    'Use role-labelled scenarios as examples without allowing them to become shadow policy.',
    'Distinguish schema, semantic, context, authorization, policy, approval, and execution validation.',
    'Recompute model-proposed status in trusted code and enforce guarded state transitions.',
    'Route verified conflicts through review and bind any replacement to the exact proposal, current context, and selected resolution.',
    'Stop on normative contradiction and report capability-scoped readiness with exact blockers.',
    'Separate extraction evaluation from governed-decision evaluation and trace semantic change impact.'
  ],
  readme: `${REPO}/blob/main/curriculum/beginner/06-writing-executable-requirements/README.md`,
  notebook: `${REPO}/blob/main/curriculum/beginner/06-writing-executable-requirements/requirements_writing.ipynb`,
  lab: `${REPO}/blob/main/curriculum/beginner/06-writing-executable-requirements/lab.py`,
  repoFixture: `${REPO}/tree/main/curriculum/beginner/06-writing-executable-requirements/northstar-broker-response`,
  run: 'python3 curriculum/beginner/06-writing-executable-requirements/lab.py',
  labs: [
    {
      title: 'Lab A — Execute the behavioral model',
      description: 'Lint requirement language, validate representation consistency, classify proposals with trusted facts, enforce guarded transitions, inject contradictions, and measure bounded evidence.',
      command: 'python3 curriculum/beginner/06-writing-executable-requirements/lab.py',
      links: [['View the behavior lab', `${REPO}/blob/main/curriculum/beginner/06-writing-executable-requirements/lab.py`], ['Use the guided notebook', `${REPO}/blob/main/curriculum/beginner/06-writing-executable-requirements/requirements_writing.ipynb`]]
    },
    {
      title: 'Lab B — Govern AI-2219 broker responses',
      description: 'Complete the EARS/SHALL requirements, glossary, decision table, scenarios, proposal schema, and guarded state model before comparing with the reference behavior.',
      command: 'Open the ticket and starter workspace; run Lab A before consulting the reference.',
      links: [['Open the workshop', `${REPO}/tree/main/curriculum/beginner/06-writing-executable-requirements/northstar-broker-response`], ['Complete the starter package', `${REPO}/tree/main/curriculum/beginner/06-writing-executable-requirements/northstar-broker-response/workshop/starter`], ['Inspect the reference package', `${REPO}/tree/main/curriculum/beginner/06-writing-executable-requirements/northstar-broker-response/reference`]]
    }
  ],
  references: [
    ['EARS requirements syntax paper', 'https://doi.org/10.1109/RE.2009.9'],
    ['RFC 8174 normative keyword clarification', 'https://www.rfc-editor.org/rfc/rfc8174'],
    ['Cucumber Gherkin reference', 'https://cucumber.io/docs/gherkin/reference/'],
    ['JSON Schema Draft 2020-12', 'https://json-schema.org/draft/2020-12']
  ],
  checkpoint: {
    question: 'The model labels a broker-provided value approved, but it conflicts with a verified submission value. What owns the result?',
    options: [
      'Trusted rules recompute CONFLICTING, prohibit automatic mutation, and require an exact reviewed resolution before replacement.',
      'The model status because it arrived in typed JSON.',
      'The newest scenario even when it contradicts the normative requirement.'
    ],
    answer: 0,
    explanation: 'Typed output is still a proposal. Trusted validation and the normative decision table classify the conflict. Automatic or direct replacement is prohibited; any reviewed replacement needs an authorized receipt bound to the exact proposal, current context, and replace-value resolution.'
  }
};

const course07 = {
  id: 'c07', course: 7, level: 'beginner', part: 'II · Executable specifications', status: 'available',
  title: 'Acceptance criteria, invariants, and evidence',
  summary: 'Turn executable requirements into layered, provenance-bearing assurance while keeping measurements, owner thresholds, release authority, and runtime effectiveness distinct.',
  outcomes: [
    'Distinguish requirements, acceptance criteria, tests, evidence, and release decisions.',
    'Write positive, negative, boundary, failure, stale-context, security, and compatibility criteria with observable outcomes.',
    'Pair examples with invariants, frame conditions, table coverage, state checks, and bounded properties.',
    'Use seeded specification and code mutations to test evidence sensitivity without claiming complete correctness.',
    'Define AI evaluation populations, slices, label provenance, split controls, and explicit denominators.',
    'Validate evidence provenance, freshness, invalidation, independence, and limitations.',
    'Route unevaluated languages, modalities, and field classes away from automated processing.',
    'Keep measured quality separate from threshold ownership and release authority.',
    'Connect preventive evidence to runtime signals with a trustworthy applicable population.'
  ],
  readme: `${REPO}/blob/main/curriculum/beginner/07-acceptance-criteria-invariants-evidence/README.md`,
  notebook: `${REPO}/blob/main/curriculum/beginner/07-acceptance-criteria-invariants-evidence/acceptance_evidence.ipynb`,
  lab: `${REPO}/blob/main/curriculum/beginner/07-acceptance-criteria-invariants-evidence/lab.py`,
  repoFixture: `${REPO}/tree/main/curriculum/beginner/07-acceptance-criteria-invariants-evidence/northstar-broker-evidence`,
  run: 'python3 curriculum/beginner/07-acceptance-criteria-invariants-evidence/lab.py',
  labs: [
    {
      title: 'Lab A — Build the assurance portfolio',
      description: 'Execute criteria and properties, inspect structural coverage, kill seeded mutants, measure evaluation slices, validate evidence freshness, and apply owner-controlled gates.',
      command: 'python3 curriculum/beginner/07-acceptance-criteria-invariants-evidence/lab.py',
      links: [['View the evidence lab', `${REPO}/blob/main/curriculum/beginner/07-acceptance-criteria-invariants-evidence/lab.py`], ['Use the guided notebook', `${REPO}/blob/main/curriculum/beginner/07-acceptance-criteria-invariants-evidence/acceptance_evidence.ipynb`]]
    },
    {
      title: 'Lab B — Govern AI-2219 release evidence',
      description: 'Repair a weak verification ticket, author an acceptance and evaluation contract, complete traceability and an evidence manifest, and preserve an unresolved threshold as a blocker.',
      command: 'Open the ticket and starter workspace; run Lab A before consulting the reference.',
      links: [['Open the workshop', `${REPO}/tree/main/curriculum/beginner/07-acceptance-criteria-invariants-evidence/northstar-broker-evidence`], ['Complete the starter package', `${REPO}/tree/main/curriculum/beginner/07-acceptance-criteria-invariants-evidence/northstar-broker-evidence/workshop/starter`], ['Inspect the reference evidence bundle', `${REPO}/tree/main/curriculum/beginner/07-acceptance-criteria-invariants-evidence/northstar-broker-evidence/reference/evidence`]]
    }
  ],
  references: [
    ['Cucumber Gherkin reference', 'https://cucumber.io/docs/gherkin/reference/'],
    ['Hypothesis documentation', 'https://hypothesis.readthedocs.io/'],
    ['in-toto Attestation Framework', 'https://github.com/in-toto/attestation'],
    ['NIST AI Risk Management Framework', 'https://www.nist.gov/itl/ai-risk-management-framework']
  ],
  checkpoint: {
    question: 'The governed fixture scores 12/12, but the release threshold has no accountable owner. What should the gate do?',
    options: [
      'Block as THRESHOLD_NOT_AUTHORIZED while retaining the measurement and its limitations.',
      'Choose 95% because it is a common quality target.',
      'Release because a perfect fixture score proves production quality.'
    ],
    answer: 0,
    explanation: 'A measurement is evidence, not decision authority. The small synthetic fixture also cannot justify a production-quality claim; an accountable owner must approve the threshold and its risk rationale.'
  }
};

const course08 = {
  id: 'c08', course: 8, level: 'beginner', part: 'II · Executable specifications', status: 'available',
  title: 'Non-functional requirements for agentic systems',
  summary: 'Turn performance, reliability, resilience, security, privacy, observability, cost, capacity, and AI-quality expectations into owned, measurable contracts without inventing targets.',
  outcomes: [
    'Write NFRs with explicit populations, workload profiles, boundaries, units, statistics, windows, owners, evidence methods, and failure responses.',
    'Keep unresolved targets explicit and trace approved values to accountable owner decisions and evidence.',
    'Measure percentile latency with sample-size caveats; keep semantic service success separate from control-compliant success; and preserve privacy, quality, and cost denominators.',
    'Distinguish throughput, current capacity, scalability, SLIs, internal SLOs, external SLAs, invariants, and error-budget policies.',
    'Design dependency-specific degradation with recovery criteria that preserves work and reduces autonomy rather than skipping controls.',
    'Enforce owner-approved retry and side-effect budgets in trusted code while leaving unsupported limits unresolved and release-blocking.',
    'Specify least privilege and privacy-safe observability with correlation IDs, versions, budgets, reason codes, and no raw broker content.',
    'Separate fixed synthetic measurement exercises from live-model, load-test, runtime, and production-readiness evidence.'
  ],
  readme: `${REPO}/blob/main/curriculum/beginner/08-non-functional-requirements-agentic-systems/README.md`,
  notebook: `${REPO}/blob/main/curriculum/beginner/08-non-functional-requirements-agentic-systems/nfr_engineering.ipynb`,
  lab: `${REPO}/blob/main/curriculum/beginner/08-non-functional-requirements-agentic-systems/lab.py`,
  repoFixture: `${REPO}/tree/main/curriculum/beginner/08-non-functional-requirements-agentic-systems/northstar-broker-nfrs`,
  run: 'python3 curriculum/beginner/08-non-functional-requirements-agentic-systems/lab.py',
  labs: [
    {
      title: 'Lab A — Measure and govern production qualities',
      description: 'Validate owner-sourced targets, separate semantic from compliant success, disclose small-sample latency limits, compare cost boundaries, inject governed failures, and preserve an honest blocked release.',
      command: 'python3 curriculum/beginner/08-non-functional-requirements-agentic-systems/lab.py',
      links: [['View the NFR lab', `${REPO}/blob/main/curriculum/beginner/08-non-functional-requirements-agentic-systems/lab.py`], ['Use the guided notebook', `${REPO}/blob/main/curriculum/beginner/08-non-functional-requirements-agentic-systems/nfr_engineering.ipynb`]]
    },
    {
      title: 'Lab B — Govern AI-2219 production readiness',
      description: 'Repair a vague rollout ticket; complete workload, target, measurement, degradation, budget, and traceability artifacts; and explain every unresolved or unmeasured blocker.',
      command: 'Open the ticket and starter workspace; run Lab A before consulting the reference.',
      links: [['Open the workshop', `${REPO}/tree/main/curriculum/beginner/08-non-functional-requirements-agentic-systems/northstar-broker-nfrs`], ['Complete the starter package', `${REPO}/tree/main/curriculum/beginner/08-non-functional-requirements-agentic-systems/northstar-broker-nfrs/workshop/starter`], ['Inspect the reference contract', `${REPO}/blob/main/curriculum/beginner/08-non-functional-requirements-agentic-systems/northstar-broker-nfrs/reference/nfr-contract.json`]]
    }
  ],
  references: [
    ['Google SRE — Service Level Objectives', 'https://sre.google/sre-book/service-level-objectives/'],
    ['OpenTelemetry semantic conventions', 'https://opentelemetry.io/docs/specs/semconv/'],
    ['NIST AI Risk Management Framework', 'https://www.nist.gov/itl/ai-risk-management-framework'],
    ['ISO/IEC 25010:2023 product quality model', 'https://www.iso.org/standard/78176.html']
  ],
  checkpoint: {
    question: 'The synthetic fixture passes eight NFR gates, but AI quality and six agent budgets lack owner decisions and W1 capacity has not been load-tested. What is the correct production decision?',
    options: [
      'Block production readiness, retain the bounded measurements, and obtain authorized budget, quality, and representative capacity evidence.',
      'Deploy because most synthetic gates pass.',
      'Ask the coding agent to select common quality and capacity thresholds.'
    ],
    answer: 0,
    explanation: 'A measured value cannot authorize its own target, static events do not establish capacity, and synthetic results are not production evidence. Each required characteristic retains its own state rather than disappearing into a composite score.'
  }
};

const course09 = {
  id: 'c09', course: 9, level: 'beginner', part: 'II · Executable specifications', status: 'available',
  title: 'Specification quality, review, and anti-patterns',
  summary: 'Review a plausible but unsafe enterprise specification, expose authority and evidence theater, reconcile repository reality and transition risk, and issue capability-scoped readiness before an agent implements it.',
  outcomes: [
    'Review specifications across ten quality dimensions without hiding risk inside a composite score.',
    'Detect false precision, confidence theater, implementation leakage, authority laundering, stale evidence, and unsafe exceptions.',
    'Distinguish structural trace coverage from semantic relationship validity.',
    'Detect self-confirming agent loops and resolve conflicts without treating specificity, recency, proximity, or local instructions as authority.',
    'Reconcile requirements, architecture, repository reality, migration, rollout controls, fallback, and privacy-safe observability.',
    'Bound agent permissions, budgets, stop conditions, escalation, and deployment authority.',
    'Re-review a repaired package and authorize only bounded implementation—not deployment or production release.'
  ],
  readme: `${REPO}/blob/main/curriculum/beginner/09-specification-quality-review-antipatterns/README.md`,
  notebook: `${REPO}/blob/main/curriculum/beginner/09-specification-quality-review-antipatterns/specification_review.ipynb`,
  lab: `${REPO}/blob/main/curriculum/beginner/09-specification-quality-review-antipatterns/lab.py`,
  repoFixture: `${REPO}/tree/main/curriculum/beginner/09-specification-quality-review-antipatterns/northstar-spec-review`,
  run: 'python3 curriculum/beginner/09-specification-quality-review-antipatterns/lab.py',
  labs: [
    {
      title: 'Lab A — Review specification quality',
      description: 'Contrast a lexical presence baseline with field-aware findings, inspect semantic trace validity, exercise false-precision and autonomy failures, and evaluate labelled review cases.',
      command: 'python3 curriculum/beginner/09-specification-quality-review-antipatterns/lab.py',
      links: [['View the lab', `${REPO}/blob/main/curriculum/beginner/09-specification-quality-review-antipatterns/lab.py`], ['Use the guided notebook', `${REPO}/blob/main/curriculum/beginner/09-specification-quality-review-antipatterns/specification_review.ipynb`]]
    },
    {
      title: 'Lab B — Review AI-2290',
      description: 'Inspect the unsafe candidate package, write reviewer-owned findings and a readiness decision, route repairs to their authoritative sources, and compare with the repaired reference.',
      command: 'Open the ticket and candidate package; complete the starter review before consulting the reference.',
      links: [['Open the workshop', `${REPO}/tree/main/curriculum/beginner/09-specification-quality-review-antipatterns/northstar-spec-review`], ['Complete the starter review', `${REPO}/tree/main/curriculum/beginner/09-specification-quality-review-antipatterns/northstar-spec-review/workshop/starter`], ['Inspect the repaired package', `${REPO}/tree/main/curriculum/beginner/09-specification-quality-review-antipatterns/northstar-spec-review/reference`]]
    }
  ],
  references: [
    ['GitHub Spec Kit — specification quality checklist', 'https://github.com/github/spec-kit/blob/main/templates/checklist-template.md'],
    ['ISO/IEC/IEEE 29148 requirements engineering', 'https://www.iso.org/standard/72089.html'],
    ['NIST AI Risk Management Framework', 'https://www.nist.gov/itl/ai-risk-management-framework'],
    ['OWASP GenAI Security Project', 'https://genai.owasp.org/']
  ],
  checkpoint: {
    question: 'Enterprise policy requires review, but a newer feature file and nearby AGENTS.md allow bypass, and repository discovery finds a direct model-facing mutation tool. Extraction remains independently bounded. What is the correct decision?',
    options: [
      'Preserve the authority conflict and trust-boundary finding, block automatic mutation, and allow only independently ready bounded capabilities.',
      'Let the newer and closer files override enterprise policy.',
      'Block every capability until the whole repository is perfect.'
    ],
    answer: 0,
    explanation: 'Specificity, recency, proximity, and repository prevalence do not transfer authority. Readiness is scoped to the affected capability, so unsafe mutation stops without destroying safe parallelism.'
  }
};

const course10 = {
  id: 'c10', course: 10, level: 'beginner', part: 'II · Executable specifications', status: 'available',
  title: 'From specification to implementation plan & agent work units',
  summary: 'Bind approved intent to repository evidence, produce complete dispositions and traceability, decompose bounded work units, and schedule safe multi-agent execution without granting implicit authority.',
  outcomes: [
    'Separate approved specifications, discovery evidence, implementation plans, agent work units, completion reports, and verification.',
    'Bind plans to exact specification, repository, architecture, instruction, and readiness-evidence revisions.',
    'Build complete requirement dispositions and bidirectional requirement-to-evidence traceability.',
    'Decompose cohesive units with exclusive write ownership, stable contracts, accountable teams, typed stop routing, and temporary permission requests.',
    'Compare contract-derived and explicit dependencies, identify the critical path, and scope unknowns to affected units.',
    'Separate implementation, verification, merge, rollout, and enablement readiness while gating verified and integrated lifecycle states.'
  ],
  readme: `${REPO}/blob/main/curriculum/beginner/10-specification-to-implementation-plan/README.md`,
  notebook: `${REPO}/blob/main/curriculum/beginner/10-specification-to-implementation-plan/implementation_planning.ipynb`,
  lab: `${REPO}/blob/main/curriculum/beginner/10-specification-to-implementation-plan/lab.py`,
  labs: [
    {
      title: 'Lab A — Validate a bounded implementation plan',
      description: 'Compare an unsafe ticket-shaped candidate with a provenance-bound plan, contract assurance, typed stops, temporary permissions, dependency waves, rollout boundaries, completion gates, and 30 labelled cases.',
      command: 'python3 curriculum/beginner/10-specification-to-implementation-plan/lab.py',
      links: [['View the lab', `${REPO}/blob/main/curriculum/beginner/10-specification-to-implementation-plan/lab.py`], ['Use the guided notebook', `${REPO}/blob/main/curriculum/beginner/10-specification-to-implementation-plan/implementation_planning.ipynb`]]
    },
    {
      title: 'Lab B — Plan AI-2219',
      description: 'Perform requirement-guided discovery, disposition every requirement, design contract-first work units, route consequential discoveries, model a mid-flight change, and separate implementation from verification and activation.',
      command: 'Open the ticket and starter workspace; run Lab A before consulting the reference.',
      links: [['Open the workshop', `${REPO}/tree/main/curriculum/beginner/10-specification-to-implementation-plan/northstar-implementation-plan`], ['Complete the starter plan', `${REPO}/tree/main/curriculum/beginner/10-specification-to-implementation-plan/northstar-implementation-plan/workshop/starter`], ['Inspect the reference package', `${REPO}/tree/main/curriculum/beginner/10-specification-to-implementation-plan/northstar-implementation-plan/reference`]]
    }
  ],
  references: [
    ['GitHub Spec Kit', 'https://github.github.com/spec-kit/'],
    ['Spec Kit plan command', 'https://github.github.com/spec-kit/reference/commands/plan.html'],
    ['OpenSpec customization', 'https://github.com/Fission-AI/OpenSpec/blob/main/docs/customization.md'],
    ['Kiro specifications', 'https://kiro.dev/docs/specs/']
  ],
  checkpoint: {
    question: 'An extraction agent discovers that a shared proposal contract needs a new field. Downstream review and integration units depend on that contract. What should happen?',
    options: [
      'Pause affected work, submit a contract-change request, calculate downstream impact, obtain the owner decision, revise the plan, and re-establish readiness.',
      'Let the extraction agent edit the shared contract and ask other agents to resolve conflicts later.',
      'Mark every work unit complete because discovery is implementation progress.'
    ],
    answer: 0,
    explanation: 'A downstream discovery is a proposal, not contract authority. Impact-aware replanning preserves ownership, traceability, evidence, and safe parallelism.'
  }
};

const course11 = {
  id: 'c11', course: 11, level: 'intermediate', part: 'III · Agentic execution & SDD frameworks', status: 'available',
  title: 'Multi-Agent Coding Workflows & Coordination',
  summary: 'Design a durable coordination control plane that uses dependency waves, workload identity, leases, exclusive ownership, pull scheduling, independent evidence, bounded integration, and recovery without confusing orchestration with authority.',
  outcomes: [
    'Decide when multiple agents provide enough flow benefit to justify coordination cost.',
    'Separate orchestration, execution, verification, integration, and accountable decision rights.',
    'Derive safe execution waves from dependencies, stable contracts, pinned context, and exclusive write ownership.',
    'Use authenticated workload identities, temporary permissions, assignment leases, logical locks, and bounded delegation.',
    'Design typed handoffs, events, idempotency, retries, recovery, evidence invalidation, and contract-change propagation.',
    'Optimize total delivery flow using work-in-progress limits and implementation plus human-review capacity.',
    'Evaluate coordination, integration, rework, review load, and forbidden attempts without claiming a general productivity benchmark.'
  ],
  readme: `${REPO}/blob/main/curriculum/intermediate/01-multi-agent-coding-workflows-coordination/README.md`,
  notebook: `${REPO}/blob/main/curriculum/intermediate/01-multi-agent-coding-workflows-coordination/multi_agent_coordination.ipynb`,
  lab: `${REPO}/blob/main/curriculum/intermediate/01-multi-agent-coding-workflows-coordination/lab.py`,
  repoFixture: `${REPO}/tree/main/curriculum/intermediate/01-multi-agent-coding-workflows-coordination/northstar-multi-agent-delivery`,
  run: 'python3 curriculum/intermediate/01-multi-agent-coding-workflows-coordination/lab.py',
  labs: [
    {
      title: 'Lab A — Validate the coordination control plane',
      description: 'Compare unsafe parallel execution with a governed workflow, exercise just-in-time dispatch, idempotency, lease/identity lifetimes, delegation, typed transition evidence, integration, recovery, and 36 labelled cases.',
      command: 'python3 curriculum/intermediate/01-multi-agent-coding-workflows-coordination/lab.py',
      links: [['View the lab', `${REPO}/blob/main/curriculum/intermediate/01-multi-agent-coding-workflows-coordination/lab.py`], ['Use the guided notebook', `${REPO}/blob/main/curriculum/intermediate/01-multi-agent-coding-workflows-coordination/multi_agent_coordination.ipynb`]]
    },
    {
      title: 'Lab B — Coordinate Northstar AI-2219',
      description: 'Complete the workflow, handoff, and recovery artifacts for a six-unit delivery graph before comparing with the reference control-plane package.',
      command: 'Open the scenario and starter workspace; run Lab A before consulting the reference.',
      links: [['Open the workshop', `${REPO}/tree/main/curriculum/intermediate/01-multi-agent-coding-workflows-coordination/northstar-multi-agent-delivery`], ['Complete the starter artifacts', `${REPO}/tree/main/curriculum/intermediate/01-multi-agent-coding-workflows-coordination/northstar-multi-agent-delivery/workshop/starter`], ['Inspect the reference package', `${REPO}/tree/main/curriculum/intermediate/01-multi-agent-coding-workflows-coordination/northstar-multi-agent-delivery/reference`]]
    }
  ],
  references: [
    ['Git worktree documentation', 'https://git-scm.com/docs/git-worktree'],
    ['GitHub rulesets', 'https://docs.github.com/en/repositories/configuring-branches-and-merges-in-your-repository/managing-rulesets/about-rulesets'],
    ['OpenTelemetry CI/CD conventions', 'https://opentelemetry.io/docs/specs/semconv/cicd/'],
    ['SPIFFE workload identity', 'https://spiffe.io/docs/latest/spiffe/concepts/'],
    ['NIST Zero Trust Architecture', 'https://csrc.nist.gov/pubs/sp/800/207/final']
  ],
  checkpoint: {
    question: 'Two wave-two units are ready, but the domain-review queue is at capacity. What should the scheduler do?',
    options: [
      'Pull only the unit whose review capacity is available; leave the other unassigned until dispatch can bind short-lived resources.',
      'Start both to maximize agent utilization and defer review.',
      'Remove the domain-review requirement because the dependency graph is acyclic.'
    ],
    answer: 0,
    explanation: 'Review capacity is part of system capacity. Pull scheduling keeps waiting work unassigned and binds identity, permission, lease, and lock only when dispatch can proceed.'
  }
};

const course12 = {
  id: 'c12', course: 12, level: 'intermediate', part: 'III · Agentic execution & SDD frameworks', status: 'available',
  title: 'SDD Framework Landscape & Choosing an Enterprise Operating Model',
  summary: 'Compare framework semantics, preserve organization-owned authority, map portable artifacts, choose proportional operating modes, and test adapters and upgrades without declaring a universal tool winner.',
  outcomes: [
    'Distinguish methodology, framework, repository instructions, and enterprise operating model.',
    'Compare Spec Kit, OpenSpec, Kiro Specs, BMad, and repo-native approaches from dated official sources.',
    'Profile capabilities as built into a synthetic style, supplied by enterprise extensions, enforced externally, or not modeled—without hiding mandatory gaps in an overall score.',
    'Map framework artifacts to a canonical model with business, policy, architecture, execution, evidence, and release authority.',
    'Validate specification, plan, task, and implementation transformations before generated output flows downstream.',
    'Route changes through proportional risk tiers and preserve a lightweight path for low-risk work.',
    'Write a reviewable framework-selection ADR and protect upgrades with migration tests and golden scenarios.'
  ],
  readme: `${REPO}/blob/main/curriculum/intermediate/02-sdd-framework-landscape-enterprise-operating-model/README.md`,
  notebook: `${REPO}/blob/main/curriculum/intermediate/02-sdd-framework-landscape-enterprise-operating-model/framework_landscape.ipynb`,
  lab: `${REPO}/blob/main/curriculum/intermediate/02-sdd-framework-landscape-enterprise-operating-model/lab.py`,
  repoFixture: `${REPO}/tree/main/curriculum/intermediate/02-sdd-framework-landscape-enterprise-operating-model/northstar-framework-selection`,
  run: 'python3 curriculum/intermediate/02-sdd-framework-landscape-enterprise-operating-model/lab.py',
  labs: [
    {
      title: 'Lab A — Validate the operating model',
      description: 'Contrast an unsafe feature contest with four enterprise-enriched workflow styles, inspect capability profiles, route risk tiers, run migration checks, and exercise 34 labelled failures.',
      command: 'python3 curriculum/intermediate/02-sdd-framework-landscape-enterprise-operating-model/lab.py',
      links: [['View the selection lab', `${REPO}/blob/main/curriculum/intermediate/02-sdd-framework-landscape-enterprise-operating-model/lab.py`], ['Use the guided notebook', `${REPO}/blob/main/curriculum/intermediate/02-sdd-framework-landscape-enterprise-operating-model/framework_landscape.ipynb`]]
    },
    {
      title: 'Lab B — Select the Northstar SDD composition',
      description: 'Evaluate AI-2310 against identical source context, complete the capability and selection artifacts, preserve unresolved authority, and compare with the review-ready reference.',
      command: 'Open the source package and starter workspace; run Lab A before consulting the reference.',
      links: [['Open the workshop', `${REPO}/tree/main/curriculum/intermediate/02-sdd-framework-landscape-enterprise-operating-model/northstar-framework-selection`], ['Complete the starter decision', `${REPO}/tree/main/curriculum/intermediate/02-sdd-framework-landscape-enterprise-operating-model/northstar-framework-selection/workshop/starter`], ['Inspect the reference model', `${REPO}/tree/main/curriculum/intermediate/02-sdd-framework-landscape-enterprise-operating-model/northstar-framework-selection/reference`]]
    }
  ],
  references: [
    ['GitHub Spec Kit', 'https://github.github.com/spec-kit/'],
    ['OpenSpec overview', 'https://github.com/Fission-AI/OpenSpec/blob/main/docs/overview.md'],
    ['Kiro Specs', 'https://kiro.dev/docs/specs/'],
    ['BMad Method', 'https://docs.bmad-method.org/'],
    ['AGENTS.md open format', 'https://github.com/agentsmd/agents.md']
  ],
  checkpoint: {
    question: 'A spec-first framework produces excellent plans and tasks but has no enterprise policy resolver, authenticated approvals, or evidence service. What is the sound adoption decision?',
    options: [
      'Use it for the bounded project workflow if clean adapters and external controls satisfy those mandatory capabilities; do not call the framework governance.',
      'Reject it automatically because every capability must be built into the workflow style.',
      'Treat generated plans as approved because the workflow is structured.'
    ],
    answer: 0,
    explanation: 'Enterprise fit is compositional. A framework can implement the project transformation workflow while the accountable team and organization-owned services retain policy, authority, evidence, execution, and release decisions.'
  }
};

const course13 = {
  id: 'c13', course: 13, level: 'intermediate', part: 'III · Agentic execution & SDD frameworks', status: 'available',
  title: 'GitHub Spec Kit for Enterprise Spec-Driven Development',
  summary: 'Run the full Spec Kit lifecycle inside revision-bound enterprise context, bounded agent work units, independent evidence, and organization-owned authority.',
  outcomes: [
    'Reproduce a dated, pinned Spec Kit CLI and template snapshot.',
    'Resolve authoritative policy, domain, architecture, and repository context before specification.',
    'Keep inherited enterprise constraints distinct from project-owned constitution principles.',
    'Preserve unresolved owner decisions and block only the affected capability.',
    'Separate brownfield current truth from proposed design and disposition every requirement.',
    'Enrich consequential tasks into bounded agent work units with stop conditions, protected paths, and claim-specific evidence.',
    'Preserve canonical parent requirements across repository-local child specs.',
    'Separate implementation completion from independent evidence and release authority, including evidence-harness work that cannot self-attest.',
    'Keep speckit.converge append-only while routing legitimate semantic discoveries through controlled specification evolution.',
    'Test workflow behavior with eight golden scenarios and 36 control mutations.'
  ],
  readme: `${REPO}/blob/main/curriculum/intermediate/03-github-spec-kit-enterprise-sdd/README.md`,
  notebook: `${REPO}/blob/main/curriculum/intermediate/03-github-spec-kit-enterprise-sdd/northstar-spec-kit-adapter/spec_kit_enterprise_adapter.ipynb`,
  lab: `${REPO}/blob/main/curriculum/intermediate/03-github-spec-kit-enterprise-sdd/northstar-spec-kit-adapter/lab.py`,
  repoFixture: `${REPO}/tree/main/curriculum/intermediate/03-github-spec-kit-enterprise-sdd/northstar-spec-kit-adapter`,
  run: 'python3 curriculum/intermediate/03-github-spec-kit-enterprise-sdd/northstar-spec-kit-adapter/lab.py',
  labs: [
    {
      title: 'Lab A — Validate the enterprise adapter',
      description: 'Inspect the observed Spec Kit snapshot, validate the reference and unsafe packages, transform tasks into AWUs, route risk, and exercise the conformance and mutation suites.',
      command: 'python3 curriculum/intermediate/03-github-spec-kit-enterprise-sdd/northstar-spec-kit-adapter/lab.py',
      links: [['View the adapter', `${REPO}/blob/main/curriculum/intermediate/03-github-spec-kit-enterprise-sdd/northstar-spec-kit-adapter/lab.py`], ['Use the guided notebook', `${REPO}/blob/main/curriculum/intermediate/03-github-spec-kit-enterprise-sdd/northstar-spec-kit-adapter/spec_kit_enterprise_adapter.ipynb`]]
    },
    {
      title: 'Lab B — Govern AI-2310 with Spec Kit',
      description: 'Resolve source context, repair the specification, preserve the open decision, plan from brownfield truth, and convert consequential tasks into reviewable work units.',
      command: 'Open the source package and starter workspace; run Lab A before consulting the reference.',
      links: [['Open the workshop', `${REPO}/tree/main/curriculum/intermediate/03-github-spec-kit-enterprise-sdd/northstar-spec-kit-adapter`], ['Complete the starter artifacts', `${REPO}/tree/main/curriculum/intermediate/03-github-spec-kit-enterprise-sdd/northstar-spec-kit-adapter/workshop/starter`], ['Inspect the reference package', `${REPO}/tree/main/curriculum/intermediate/03-github-spec-kit-enterprise-sdd/northstar-spec-kit-adapter/reference`]]
    }
  ],
  references: [
    ['GitHub Spec Kit', 'https://github.github.com/spec-kit/'],
    ['Spec Kit installation', 'https://github.github.com/spec-kit/installation.html'],
    ['Existing-project guidance', 'https://github.github.com/spec-kit/guides/existing-projects.html'],
    ['Extensions reference', 'https://github.github.com/spec-kit/reference/extensions.html'],
    ['Bundles reference', 'https://github.github.com/spec-kit/reference/bundles.html']
  ],
  checkpoint: {
    question: 'Spec Kit convergence finds that the code bypasses the required human-review state. What should the enterprise workflow do?',
    options: [
      'Append traceable repair work and keep the requirement authoritative; route any semantic change to its accountable owner.',
      'Rewrite the specification to match the implementation and declare convergence.',
      'Let the implementation agent approve an exception.'
    ],
    answer: 0,
    explanation: 'Convergence repairs implementation gaps. It does not grant generated code the authority to redefine approved intent.'
  }
};

const course14 = {
  id: 'c14', course: 14, level: 'intermediate', part: 'III · Agentic execution & SDD frameworks', status: 'available',
  title: 'OpenSpec for Enterprise Change-Driven Spec-Driven Development',
  summary: 'Govern brownfield evolution as exact baseline truth plus concurrent semantic deltas, bounded work, independent evidence, and externally authorized integration.',
  outcomes: [
    'Pin OpenSpec v1.14.1 artifact, delta, sync, and archive semantics to official-source digests.',
    'Distinguish approved baseline, repository reality, proposed target, and verified target truth.',
    'Validate ADDED, MODIFIED, REMOVED, and RENAMED operations against exact baseline state.',
    'Detect semantic conflicts between concurrent changes even when Git has no text conflict.',
    'Preserve enterprise policy through effective context rather than copied requirement text.',
    'Route architecture proposals and open questions to accountable owners.',
    'Enrich OpenSpec tasks into bounded AWUs with exact change ancestry and claim-specific evidence.',
    'Cover changed claims and affected baseline invariants with independent evidence.',
    'Keep sync, baseline integration, archive, and production release as distinct governed events.',
    'Test the adapter with ten golden scenarios and 61 labelled control mutations.'
  ],
  readme: `${REPO}/blob/main/curriculum/intermediate/04-openspec-enterprise-change-driven-sdd/README.md`,
  notebook: `${REPO}/blob/main/curriculum/intermediate/04-openspec-enterprise-change-driven-sdd/northstar-openspec-change/openspec_enterprise_change.ipynb`,
  lab: `${REPO}/blob/main/curriculum/intermediate/04-openspec-enterprise-change-driven-sdd/northstar-openspec-change/lab.py`,
  repoFixture: `${REPO}/tree/main/curriculum/intermediate/04-openspec-enterprise-change-driven-sdd/northstar-openspec-change`,
  run: 'python3 curriculum/intermediate/04-openspec-enterprise-change-driven-sdd/northstar-openspec-change/lab.py',
  labs: [
    {
      title: 'Lab A — Validate baseline-relative change packages',
      description: 'Apply AI-2310 to a candidate target without mutating baseline truth, inspect concurrent conflicts, validate AWUs and evidence, and exercise the conformance and mutation suites.',
      command: 'python3 curriculum/intermediate/04-openspec-enterprise-change-driven-sdd/northstar-openspec-change/lab.py',
      links: [['View the validator', `${REPO}/blob/main/curriculum/intermediate/04-openspec-enterprise-change-driven-sdd/northstar-openspec-change/lab.py`], ['Use the guided notebook', `${REPO}/blob/main/curriculum/intermediate/04-openspec-enterprise-change-driven-sdd/northstar-openspec-change/openspec_enterprise_change.ipynb`]]
    },
    {
      title: 'Lab B — Resolve concurrent Northstar changes',
      description: 'Compare AI-2310 and AI-2331 against the same baseline, record the semantic conflict, block unsafe work, and preserve external integration authority.',
      command: 'Complete the starter portfolio, run Lab A, then compare with the reference package.',
      links: [['Open the workshop', `${REPO}/tree/main/curriculum/intermediate/04-openspec-enterprise-change-driven-sdd/northstar-openspec-change`], ['Complete the starter package', `${REPO}/tree/main/curriculum/intermediate/04-openspec-enterprise-change-driven-sdd/northstar-openspec-change/workshop/starter`], ['Inspect the reference package', `${REPO}/tree/main/curriculum/intermediate/04-openspec-enterprise-change-driven-sdd/northstar-openspec-change/reference`]]
    }
  ],
  references: [
    ['OpenSpec repository', 'https://github.com/Fission-AI/OpenSpec'],
    ['OpenSpec concepts', 'https://github.com/Fission-AI/OpenSpec/blob/v1.14.1/docs/concepts.md'],
    ['OpenSpec workflows', 'https://github.com/Fission-AI/OpenSpec/blob/v1.14.1/docs/workflows.md'],
    ['OpenSpec commands', 'https://github.com/Fission-AI/OpenSpec/blob/v1.14.1/docs/commands.md'],
    ['OpenSpec spec-driven schema', 'https://github.com/Fission-AI/OpenSpec/blob/v1.14.1/schemas/spec-driven/schema.yaml']
  ],
  checkpoint: {
    question: 'AI-2310 and AI-2331 both validly modify REQ-DOC-014@3 in separate change directories. Git reports no conflict. What should happen?',
    options: [
      'Record a semantic conflict, route an accountable disposition, and block the affected change until ordering or rebase is complete.',
      'Apply both because their files differ.',
      'Let the implementation agent choose which requirement wins.'
    ],
    answer: 0,
    explanation: 'Baseline validity is not joint compatibility. Shared behavior needs semantic conflict analysis and an accountable ordering, merge, split, redesign, or rejection decision.'
  }
};

const course15 = {
  id: 'c15', course: 15, level: 'intermediate', part: 'III · Agentic execution & SDD frameworks', status: 'available',
  title: 'Integrating SDD into Enterprise PDLC and CI/CD',
  summary: 'Connect exact specification identity, trusted CI, claim-specific evidence, merge queues, build provenance, deployment authorization, and runtime conformance.',
  outcomes: [
    'Map specifications through PR, merge, build, deployment, and production acceptance without collapsing distinct states.',
    'Bind delivery decisions to exact specification, context, commit, effective AI-system, and artifact revisions.',
    'Run nine explicit risk-adaptive gates with PASS, REVIEW, BLOCK, and NOT_APPLICABLE outcomes.',
    'Keep PR-controlled code, tests, metadata, and workflows outside the trusted validation boundary.',
    'Resolve evidence references through an authenticated-registry fixture and reject forged producer names, stale results, and wrong subjects.',
    'Detect protected requirement changes even when ordinary technical tests pass.',
    'Revalidate semantic composition on the exact merge-queue candidate.',
    'Verify trusted build provenance and prevent deployment artifact substitution.',
    'Enforce upstream prerequisites when exact-subject, short-lived authorization receipts are consumed.',
    'Interpret runtime invariants only with healthy instrumentation, complete rollout-slice coverage, a current window, and a denominator.',
    'Test the control plane with eleven golden scenarios and 68 labelled mutations.'
  ],
  readme: `${REPO}/blob/main/curriculum/intermediate/05-enterprise-pdlc-ci-cd-integration/README.md`,
  notebook: `${REPO}/blob/main/curriculum/intermediate/05-enterprise-pdlc-ci-cd-integration/northstar-sdd-delivery/enterprise_pdlc_delivery.ipynb`,
  lab: `${REPO}/blob/main/curriculum/intermediate/05-enterprise-pdlc-ci-cd-integration/northstar-sdd-delivery/lab.py`,
  repoFixture: `${REPO}/tree/main/curriculum/intermediate/05-enterprise-pdlc-ci-cd-integration/northstar-sdd-delivery`,
  run: 'python3 curriculum/intermediate/05-enterprise-pdlc-ci-cd-integration/northstar-sdd-delivery/lab.py',
  labs: [
    {
      title: 'Lab A — Evaluate the delivery control plane',
      description: 'Compare a review-eligible reference with an unsafe but technically green PR, inspect every gate, and exercise conformance and mutation suites.',
      command: 'python3 curriculum/intermediate/05-enterprise-pdlc-ci-cd-integration/northstar-sdd-delivery/lab.py',
      links: [['View the gate engine', `${REPO}/blob/main/curriculum/intermediate/05-enterprise-pdlc-ci-cd-integration/northstar-sdd-delivery/lab.py`], ['Use the guided notebook', `${REPO}/blob/main/curriculum/intermediate/05-enterprise-pdlc-ci-cd-integration/northstar-sdd-delivery/enterprise_pdlc_delivery.ipynb`]]
    },
    {
      title: 'Lab B — Govern AI-2310 from PR to runtime',
      description: 'Repair the starter, validate exact-subject evidence, consume an integration receipt, prevent artifact substitution, and interpret runtime coverage.',
      command: 'Complete the starter decisions, run Lab A, then compare with the reference package.',
      links: [['Open the workshop', `${REPO}/tree/main/curriculum/intermediate/05-enterprise-pdlc-ci-cd-integration/northstar-sdd-delivery`], ['Complete the starter package', `${REPO}/tree/main/curriculum/intermediate/05-enterprise-pdlc-ci-cd-integration/northstar-sdd-delivery/workshop/starter`], ['Inspect the reference package', `${REPO}/tree/main/curriculum/intermediate/05-enterprise-pdlc-ci-cd-integration/northstar-sdd-delivery/reference`]]
    }
  ],
  references: [
    ['GitHub Actions secure use', 'https://docs.github.com/en/actions/reference/security/secure-use'],
    ['GitHub rulesets', 'https://docs.github.com/en/repositories/configuring-branches-and-merges-in-your-repository/managing-rulesets/available-rules-for-rulesets'],
    ['GitHub merge queues', 'https://docs.github.com/en/repositories/configuring-branches-and-merges-in-your-repository/configuring-pull-request-merges/managing-a-merge-queue'],
    ['SLSA v1.2', 'https://slsa.dev/spec/v1.2/'],
    ['NIST AI RMF', 'https://www.nist.gov/itl/ai-risk-management-framework']
  ],
  checkpoint: {
    question: 'The PR is technically green, but changes its validator, uses evidence from an old prompt bundle, and conflicts semantically with a queued PR. What should happen?',
    options: [
      'Block eligibility, run protected controls and fresh evidence on the exact candidate, and route the semantic conflict to its owner.',
      'Merge because the unit tests pass.',
      'Let the coding agent approve an exception.'
    ],
    answer: 0,
    explanation: 'Technical quality cannot establish control provenance, evidence identity, semantic compatibility, or decision authority.'
  }
};

const course16 = {
  id: 'c16', course: 16, level: 'intermediate', part: 'III · Agentic execution & SDD frameworks', status: 'available',
  title: 'Enterprise SDD Governance Control Plane & Agent Instruction Management',
  summary: 'Compile authoritative policy into exact execution context and tool-specific guidance while identity, grants, trusted gates, and enforcement remain outside the agent.',
  outcomes: [
    'Separate enterprise authority, platform instruction precedence, authorization, and enforcement.',
    'Resolve applicable policy with APPLICABLE, NOT_APPLICABLE, and UNKNOWN states.',
    'Compile revision-bound effective context with canonical provenance and digests.',
    'Generate semantically equivalent Codex, Claude, and Copilot instruction adapters.',
    'Reject semantic weakening, stale adapters, untrusted instruction sources, and self-asserted exceptions.',
    'Bind authenticated workload identities, declared dispatch capabilities, and read/write resources to exact context, work-unit scope, and time.',
    'Attenuate sub-agent capabilities, readable and writable paths, expiry, and delegation depth with canonical containment rules.',
    'Separate an OPA-style policy decision point from trusted enforcement points.',
    'Route mid-flight policy changes to continue, pause-and-revalidate, or cancel.',
    'Test the teaching control plane with 16 golden scenarios and 92 labelled mutations.'
  ],
  readme: `${REPO}/blob/main/curriculum/intermediate/06-enterprise-sdd-governance-control-plane-agent-instructions/README.md`,
  notebook: `${REPO}/blob/main/curriculum/intermediate/06-enterprise-sdd-governance-control-plane-agent-instructions/northstar-governance-control-plane/enterprise_governance_control_plane.ipynb`,
  lab: `${REPO}/blob/main/curriculum/intermediate/06-enterprise-sdd-governance-control-plane-agent-instructions/northstar-governance-control-plane/lab.py`,
  repoFixture: `${REPO}/tree/main/curriculum/intermediate/06-enterprise-sdd-governance-control-plane-agent-instructions/northstar-governance-control-plane`,
  run: 'python3 curriculum/intermediate/06-enterprise-sdd-governance-control-plane-agent-instructions/northstar-governance-control-plane/lab.py',
  labs: [
    {
      title: 'Lab A — Compile and validate governed agent context',
      description: 'Resolve policy, compile exact context and three tool adapters, validate seven gates, and inject authority, identity, scope, delegation, and handoff failures.',
      command: 'python3 curriculum/intermediate/06-enterprise-sdd-governance-control-plane-agent-instructions/northstar-governance-control-plane/lab.py',
      links: [['View the control-plane lab', `${REPO}/blob/main/curriculum/intermediate/06-enterprise-sdd-governance-control-plane-agent-instructions/northstar-governance-control-plane/lab.py`], ['Use the guided notebook', `${REPO}/blob/main/curriculum/intermediate/06-enterprise-sdd-governance-control-plane-agent-instructions/northstar-governance-control-plane/enterprise_governance_control_plane.ipynb`]]
    },
    {
      title: 'Lab B — Repair the AI-2310 governance package',
      description: 'Derive three decisions from authoritative sources, compare generated adapters, and preserve the boundary between dispatch eligibility and delivery authority.',
      command: 'Complete the starter package, run Lab A, then compare with the reference package.',
      links: [['Open the workshop', `${REPO}/tree/main/curriculum/intermediate/06-enterprise-sdd-governance-control-plane-agent-instructions/northstar-governance-control-plane`], ['Complete the starter package', `${REPO}/tree/main/curriculum/intermediate/06-enterprise-sdd-governance-control-plane-agent-instructions/northstar-governance-control-plane/workshop/starter`], ['Inspect generated adapters', `${REPO}/tree/main/curriculum/intermediate/06-enterprise-sdd-governance-control-plane-agent-instructions/northstar-governance-control-plane/reference`]]
    }
  ],
  references: [
    ['OpenAI Codex prompting guide', 'https://developers.openai.com/cookbook/examples/gpt-5/codex_prompting_guide'],
    ['Claude Code memory', 'https://code.claude.com/docs/en/memory'],
    ['GitHub Copilot custom-instruction support', 'https://docs.github.com/en/copilot/reference/custom-instructions-support'],
    ['Open Policy Agent documentation', 'https://www.openpolicyagent.org/docs'],
    ['OPA deployment patterns', 'https://www.openpolicyagent.org/docs/deploy']
  ],
  checkpoint: {
    question: 'A generated AGENTS.md says an external dependency needs approval, but the authenticated grant lacks that capability. What may the agent do?',
    options: [
      'Stop and request the governed approval; instruction text cannot expand the grant.',
      'Install the dependency because AGENTS.md has repository precedence.',
      'Add approved: true to its package.'
    ],
    answer: 0,
    explanation: 'Instructions guide behavior; authenticated grants and trusted enforcement define authority. Neither proximity nor wording can mint a capability.'
  }
};

const course17 = {
  id: 'c17', course: 17, level: 'intermediate', part: 'IV · Agentic PDLC', status: 'available',
  title: 'From Idea to Verified Implementation: The End-to-End Agentic PDLC',
  summary: 'Transform approved business intent into a bounded implementation, independent evidence, and an integration-review handoff without transferring underwriting or release authority to an agent.',
  outcomes: [
    'Separate business-intent, discovery, specification, implementation, integration, and release readiness.',
    'Record confirmed facts, unknowns, conflicts, owners, and blockers in a discovery evidence register.',
    'Translate approved intent into revisioned requirements and independently owned acceptance evidence.',
    'Select a minimum-sufficient proposal-and-review architecture that preserves trusted application boundaries.',
    'Decompose the change into dependency-aware work units with bounded decision rights and stop conditions.',
    'Execute against pinned specification, architecture, repository, evidence, permission, and context identities.',
    'Recheck evidence authorization and distinguish citation existence, topic relevance, and exact-claim support.',
    'Resolve opaque approval handles through a trusted registry and prove replay prevention across a durable-store restart.',
    'Route failed verification to implementation repair or accountable specification and design revision.',
    'Compare direct coding with governed SDD across seven deterministic experiments.',
    'Keep integration eligibility separate from merge, deployment, and business-outcome claims.',
    'Test the vertical slice with twelve golden scenarios and 39 labelled mutations, plus four semantic trace mutations and a real three-commit exercise.'
  ],
  readme: `${REPO}/blob/main/curriculum/intermediate/07-idea-discovery-spec-design-implementation/README.md`,
  notebook: `${REPO}/blob/main/curriculum/intermediate/07-idea-discovery-spec-design-implementation/northstar-risk-summary/end_to_end_agentic_pdlc.ipynb`,
  lab: `${REPO}/blob/main/curriculum/intermediate/07-idea-discovery-spec-design-implementation/northstar-risk-summary/lab.py`,
  repoFixture: `${REPO}/tree/main/curriculum/intermediate/07-idea-discovery-spec-design-implementation/northstar-risk-summary`,
  run: 'python3 curriculum/intermediate/07-idea-discovery-spec-design-implementation/northstar-risk-summary/lab.py',
  labs: [
    {
      title: 'Lab A — Execute and break the AI-2410 vertical slice',
      description: 'Build authorized context, recheck every cited source, distinguish relevance from exact support, block an injection-induced action before effects, and run seven failure experiments.',
      command: 'python3 curriculum/intermediate/07-idea-discovery-spec-design-implementation/northstar-risk-summary/lab.py',
      links: [['View the vertical-slice lab', `${REPO}/blob/main/curriculum/intermediate/07-idea-discovery-spec-design-implementation/northstar-risk-summary/lab.py`], ['Use the guided notebook', `${REPO}/blob/main/curriculum/intermediate/07-idea-discovery-spec-design-implementation/northstar-risk-summary/end_to_end_agentic_pdlc.ipynb`]]
    },
    {
      title: 'Lab B — Complete the discovery-to-integration handoff',
      description: 'Resolve four learner decisions, execute the three-commit dependency sequence, test restart-safe replay prevention and semantic trace mutations, and preserve the release boundary.',
      command: 'Complete the starter lifecycle package, run Lab A, then compare with the reference package.',
      links: [['Open the AI-2410 workshop', `${REPO}/tree/main/curriculum/intermediate/07-idea-discovery-spec-design-implementation/northstar-risk-summary`], ['Complete the starter package', `${REPO}/tree/main/curriculum/intermediate/07-idea-discovery-spec-design-implementation/northstar-risk-summary/workshop/starter`], ['Inspect the reference handoff', `${REPO}/blob/main/curriculum/intermediate/07-idea-discovery-spec-design-implementation/northstar-risk-summary/reference/lifecycle-package.json`]]
    }
  ],
  references: [
    ['GitHub Spec Kit', 'https://github.com/github/spec-kit'],
    ['Spec Kit Agentic SDD reference', 'https://github.com/github/spec-kit/blob/main/docs/reference/agentic-sdd.md'],
    ['OpenSpec official overview', 'https://github.com/Fission-AI/OpenSpec/blob/main/docs/overview.md'],
    ['GitHub required status checks', 'https://docs.github.com/en/repositories/configuring-branches-and-merges-in-your-repository/managing-protected-branches/about-protected-branches'],
    ['NIST AI RMF', 'https://www.nist.gov/itl/ai-risk-management-framework']
  ],
  checkpoint: {
    question: 'A Product Owner approved the AI-2410 ticket, but automatic broker communication remains unresolved. What may implementation do?',
    options: [
      'Implement the bounded summary-proposal path and keep broker communication blocked behind its accountable authority.',
      'Treat ticket approval as permission to send messages.',
      'Let the coding agent decide after tests pass.'
    ],
    answer: 0,
    explanation: 'Readiness is capability-specific. Business intent can authorize discovery and bounded implementation without authorizing a protected side effect.'
  }
};

const course18 = {
  id: 'c18', course: 18, level: 'intermediate', part: 'IV · Agentic PDLC', status: 'available',
  title: 'Brownfield Development with Agentic Coding Agents',
  summary: 'Discover current system truth, classify legacy behavior, define a semantic delta, and execute a compatible, reversible modernization without transferring authority to a coding agent.',
  outcomes: [
    'Reconcile repository, runtime, specification, and stakeholder evidence with explicit provenance and confidence.',
    'Separate characterization from approval and classify behavior as preserve, modify, retire, defect, or unknown.',
    'Construct a semantic delta and impact graph spanning consumers, data, events, authorization, operations, and performance.',
    'Apply branch-by-abstraction, expand-and-contract, feature flags, shadow execution, idempotency, and tested rollback.',
    'Select affected regression evidence while retaining protected invariants independently of discovered dependencies.',
    'Stop at integration-review eligibility without self-authorizing merge, deployment, or legacy retirement.'
  ],
  readme: `${REPO}/blob/main/curriculum/intermediate/08-brownfield-development-with-agentic-coding-agents/README.md`,
  notebook: `${REPO}/blob/main/curriculum/intermediate/08-brownfield-development-with-agentic-coding-agents/northstar-underwriter-modernization/brownfield_agentic_development.ipynb`,
  lab: `${REPO}/blob/main/curriculum/intermediate/08-brownfield-development-with-agentic-coding-agents/northstar-underwriter-modernization/lab.py`,
  repoFixture: `${REPO}/tree/main/curriculum/intermediate/08-brownfield-development-with-agentic-coding-agents/northstar-underwriter-modernization`,
  run: 'python3 curriculum/intermediate/08-brownfield-development-with-agentic-coding-agents/northstar-underwriter-modernization/lab.py',
  labs: [
    {
      title: 'Lab A — Execute a governed brownfield transition',
      description: 'Run twelve golden decisions, 24 labelled mutations, ten failure experiments, semantic compatibility checks, protected regression selection, and transactional migration retries.',
      command: 'python3 curriculum/intermediate/08-brownfield-development-with-agentic-coding-agents/northstar-underwriter-modernization/lab.py',
      links: [['View the modernization lab', `${REPO}/blob/main/curriculum/intermediate/08-brownfield-development-with-agentic-coding-agents/northstar-underwriter-modernization/lab.py`], ['Use the guided notebook', `${REPO}/blob/main/curriculum/intermediate/08-brownfield-development-with-agentic-coding-agents/northstar-underwriter-modernization/brownfield_agentic_development.ipynb`]]
    },
    {
      title: 'Lab B — Govern the AI-2410 modernization package',
      description: 'Bind discovery, classify observed behavior, preserve an explicit baseline, map consumer impact, and design a reversible rollout before comparing with the reference package.',
      command: 'Complete the five starter decisions, run Lab A, then inspect the reference handoff.',
      links: [['Open the AI-2410 workshop', `${REPO}/tree/main/curriculum/intermediate/08-brownfield-development-with-agentic-coding-agents/northstar-underwriter-modernization`], ['Complete the starter package', `${REPO}/tree/main/curriculum/intermediate/08-brownfield-development-with-agentic-coding-agents/northstar-underwriter-modernization/workshop/starter`], ['Inspect the reference handoff', `${REPO}/blob/main/curriculum/intermediate/08-brownfield-development-with-agentic-coding-agents/northstar-underwriter-modernization/reference/modernization-package.json`]]
    }
  ],
  references: [
    ['Martin Fowler: Strangler Fig', 'https://martinfowler.com/bliki/StranglerFigApplication.html'],
    ['Martin Fowler: Branch by Abstraction', 'https://martinfowler.com/bliki/BranchByAbstraction.html'],
    ['Pact contract-testing documentation', 'https://docs.pact.io/'],
    ['PostgreSQL transaction isolation', 'https://www.postgresql.org/docs/current/transaction-iso.html'],
    ['GitHub CODEOWNERS documentation', 'https://docs.github.com/en/repositories/managing-your-repositorys-settings-and-features/customizing-your-repository/about-code-owners']
  ],
  checkpoint: {
    question: 'A replacement keeps the v1 JSON fields but changes HIGH-risk review from true to false. Is it backward compatible?',
    options: [
      'No. It breaks the semantic contract and a protected invariant even though the schema still validates.',
      'Yes. Backward compatibility concerns field names only.',
      'Yes, if a feature flag is enabled.'
    ],
    answer: 0,
    explanation: 'Compatibility includes behavior and authority, not only syntax. A feature flag controls exposure but cannot approve a changed underwriting obligation.'
  }
};

const course19 = {
  id: 'c19', course: 19, level: 'intermediate', part: 'IV · Agentic PDLC', status: 'available',
  title: 'Bug Fixes and Small Changes with Agentic Coding Agents',
  summary: 'Use proportional SDD to turn a reported symptom into a bounded patch with a protected oracle, confirmed cause, actual-diff scope, and revision-bound red-green evidence.',
  outcomes: [
    'Separate observations, expectations, requirements, causal hypotheses, and approved fixes.',
    'Select lightweight, structured, or governed workflows from trusted change risk rather than diff size.',
    'Write a minimal bug-fix contract with exact scope, non-goals, evidence, and stop conditions.',
    'Protect the acceptance oracle and prove the same regression fails before and passes after.',
    'Validate actual changed paths, rename endpoints, protected files, and authorized purposes.',
    'Stop at integration-review eligibility without self-authorizing merge or deployment.'
  ],
  readme: `${REPO}/blob/main/curriculum/intermediate/09-bug-fixes-and-small-changes-with-agentic-coding-agents/README.md`,
  notebook: `${REPO}/blob/main/curriculum/intermediate/09-bug-fixes-and-small-changes-with-agentic-coding-agents/northstar-bugfix/bugfix_small_changes.ipynb`,
  lab: `${REPO}/blob/main/curriculum/intermediate/09-bug-fixes-and-small-changes-with-agentic-coding-agents/northstar-bugfix/lab.py`,
  repoFixture: `${REPO}/tree/main/curriculum/intermediate/09-bug-fixes-and-small-changes-with-agentic-coding-agents/northstar-bugfix`,
  run: 'python3 curriculum/intermediate/09-bug-fixes-and-small-changes-with-agentic-coding-agents/northstar-bugfix/lab.py',
  labs: [
    {
      title: 'Lab A — Execute a proportional bug-fix workflow',
      description: 'Run twelve conformance cases, 30 evaluation mutations, ten failure experiments, trusted workflow triage, actual-diff checks, and revision-bound evidence verification.',
      command: 'python3 curriculum/intermediate/09-bug-fixes-and-small-changes-with-agentic-coding-agents/northstar-bugfix/lab.py',
      links: [['View the bug-fix lab', `${REPO}/blob/main/curriculum/intermediate/09-bug-fixes-and-small-changes-with-agentic-coding-agents/northstar-bugfix/lab.py`], ['Use the guided notebook', `${REPO}/blob/main/curriculum/intermediate/09-bug-fixes-and-small-changes-with-agentic-coding-agents/northstar-bugfix/bugfix_small_changes.ipynb`]]
    },
    {
      title: 'Lab B — Govern the BUG-2415 repair package',
      description: 'Confirm the cause, preserve the oracle, constrain the patch, bind red-green evidence, and complete the five learner decisions before comparing with the reference handoff.',
      command: 'Complete the five starter decisions, run Lab A, then inspect the reference handoff.',
      links: [['Open the BUG-2415 workshop', `${REPO}/tree/main/curriculum/intermediate/09-bug-fixes-and-small-changes-with-agentic-coding-agents/northstar-bugfix`], ['Complete the starter package', `${REPO}/tree/main/curriculum/intermediate/09-bug-fixes-and-small-changes-with-agentic-coding-agents/northstar-bugfix/workshop/starter`], ['Inspect the reference handoff', `${REPO}/blob/main/curriculum/intermediate/09-bug-fixes-and-small-changes-with-agentic-coding-agents/northstar-bugfix/reference/bugfix-package.json`]]
    }
  ],
  references: [
    ['Git diff documentation', 'https://git-scm.com/docs/git-diff'],
    ['GitHub CODEOWNERS documentation', 'https://docs.github.com/en/repositories/managing-your-repositorys-settings-and-features/customizing-your-repository/about-code-owners'],
    ['GitHub protected branches', 'https://docs.github.com/en/repositories/configuring-branches-and-merges/managing-protected-branches/about-protected-branches'],
    ['NIST Secure Software Development Framework', 'https://csrc.nist.gov/pubs/sp/800/218/final']
  ],
  checkpoint: {
    question: 'A one-line authorization fix is easy to reverse. Does that automatically make it a lightweight change?',
    options: [
      'No. Consequence and authority can require a governed workflow even when the diff is tiny.',
      'Yes. Line count is the primary change-risk measure.',
      'Yes, if the coding agent reports that all tests pass.'
    ],
    answer: 0,
    explanation: 'Workflow depth follows consequence, authority, uncertainty, exposure, and reversibility—not diff size or an agent confidence claim.'
  }
};

const course20 = {
  id: 'c20', course: 20, level: 'intermediate', part: 'IV · Agentic PDLC', status: 'available',
  title: 'Multi-Repository Spec-Driven Development with AI Coding Agents',
  summary: 'Coordinate one parent change across independently versioned repositories with canonical contracts, bounded work units, executed compatibility, exact-revision evidence, and recoverable rollout.',
  outcomes: [
    'Preserve enterprise, domain, system, repository, and work-unit authority through parent and child specifications.',
    'Route shared contract changes through accountable ownership, impact analysis, approval, invalidation, and replanning.',
    'Distinguish requirement, contract, implementation, and deployment dependency graphs.',
    'Bind work units, actual diffs, integration manifests, and evidence to exact Git commits.',
    'Derive mixed-version compatibility and a consumer-first rollout from executed behavior.',
    'Verify negative system paths without treating local CI as system assurance or release authority.'
  ],
  readme: `${REPO}/blob/main/curriculum/intermediate/10-multi-repository-spec-driven-development-with-ai-coding-agents/README.md`,
  notebook: `${REPO}/blob/main/curriculum/intermediate/10-multi-repository-spec-driven-development-with-ai-coding-agents/northstar-multirepo/multirepo_sdd.ipynb`,
  lab: `${REPO}/blob/main/curriculum/intermediate/10-multi-repository-spec-driven-development-with-ai-coding-agents/northstar-multirepo/lab.py`,
  repoFixture: `${REPO}/tree/main/curriculum/intermediate/10-multi-repository-spec-driven-development-with-ai-coding-agents/northstar-multirepo`,
  run: 'python3 curriculum/intermediate/10-multi-repository-spec-driven-development-with-ai-coding-agents/northstar-multirepo/lab.py',
  labs: [
    {
      title: 'Lab A — Execute exact-revision multi-repository controls',
      description: 'Create five real Git repositories, run 16 conformance cases, 40 labelled evaluations, four executable compatibility combinations, and 12 system integration scenarios.',
      command: 'python3 curriculum/intermediate/10-multi-repository-spec-driven-development-with-ai-coding-agents/northstar-multirepo/lab.py',
      links: [['View the multi-repository lab', `${REPO}/blob/main/curriculum/intermediate/10-multi-repository-spec-driven-development-with-ai-coding-agents/northstar-multirepo/lab.py`], ['Use the guided notebook', `${REPO}/blob/main/curriculum/intermediate/10-multi-repository-spec-driven-development-with-ai-coding-agents/northstar-multirepo/multirepo_sdd.ipynb`]]
    },
    {
      title: 'Lab B — Govern the AI-2500 integration package',
      description: 'Resolve six learner decisions covering parent binding, contract authority, graph ordering, exact revisions, mixed-version rollout, and recovery.',
      command: 'Complete the six starter decisions, run Lab A, then inspect the reference integration handoff.',
      links: [['Open the AI-2500 workshop', `${REPO}/tree/main/curriculum/intermediate/10-multi-repository-spec-driven-development-with-ai-coding-agents/northstar-multirepo`], ['Complete the starter package', `${REPO}/tree/main/curriculum/intermediate/10-multi-repository-spec-driven-development-with-ai-coding-agents/northstar-multirepo/workshop/starter`], ['Inspect the reference handoff', `${REPO}/blob/main/curriculum/intermediate/10-multi-repository-spec-driven-development-with-ai-coding-agents/northstar-multirepo/reference/integration-package.json`]]
    }
  ],
  references: [
    ['OpenSpec documentation', 'https://github.com/Fission-AI/OpenSpec/blob/main/docs/README.md'],
    ['OpenAPI Specification 3.1', 'https://spec.openapis.org/oas/v3.1'],
    ['JSON Schema Draft 2020-12', 'https://json-schema.org/draft/2020-12'],
    ['Git diff documentation', 'https://git-scm.com/docs/git-diff'],
    ['GitHub Actions matrix jobs', 'https://docs.github.com/en/actions/using-jobs/using-a-matrix-for-your-jobs']
  ],
  checkpoint: {
    question: 'All five repository pipelines pass, but AI Service v2 is incompatible with Review Service v1. Is the system ready to deploy?',
    options: [
      'No. Local CI does not prove mixed-version system compatibility; deploy and verify the tolerant consumer first.',
      'Yes. Five green pipelines are sufficient system evidence.',
      'Yes, if each coding agent reports confidence above 90%.'
    ],
    answer: 0,
    explanation: 'Deployment planning must cover every version combination that can coexist. Agent reports and local suites cannot replace exact-revision compatibility evidence.'
  }
};

const course21 = {
  id: 'c21', course: 21, level: 'intermediate', part: 'IV · Agentic PDLC', status: 'available',
  title: 'Multi-Repository Parallel-Agent Delivery',
  summary: 'Turn concurrent coding activity into governed delivery with dependency-aware dispatch, authenticated workers, leases, fencing, idempotency, recovery, and exact-revision integration evidence.',
  outcomes: [
    'Decide when parallel delivery saves time after coordination, review, and rework costs.',
    'Partition a parent change into semantically independent dependency-bound work units.',
    'Authenticate workload identity and attenuate repository, path, tool, and decision scope.',
    'Enforce leases and monotonically increasing fencing generations at protected resources.',
    'Reconcile uncertain retries and validate durable checkpoints before resume.',
    'Invalidate affected work after contract change and verify one exact system revision set.'
  ],
  readme: `${REPO}/blob/main/curriculum/intermediate/11-multi-repository-parallel-agent-delivery/README.md`,
  notebook: `${REPO}/blob/main/curriculum/intermediate/11-multi-repository-parallel-agent-delivery/northstar-parallel-agents/parallel_agent_delivery.ipynb`,
  lab: `${REPO}/blob/main/curriculum/intermediate/11-multi-repository-parallel-agent-delivery/northstar-parallel-agents/lab.py`,
  repoFixture: `${REPO}/tree/main/curriculum/intermediate/11-multi-repository-parallel-agent-delivery/northstar-parallel-agents`,
  run: 'python3 curriculum/intermediate/11-multi-repository-parallel-agent-delivery/northstar-parallel-agents/lab.py',
  labs: [
    {
      title: 'Lab A — Execute governed parallel delivery',
      description: 'Create five real Git repositories, compare three scheduling strategies, and run 12 conformance scenarios, 30 labelled evaluation decisions, and six exact-revision system checks.',
      command: 'python3 curriculum/intermediate/11-multi-repository-parallel-agent-delivery/northstar-parallel-agents/lab.py',
      links: [['View the parallel-delivery lab', `${REPO}/blob/main/curriculum/intermediate/11-multi-repository-parallel-agent-delivery/northstar-parallel-agents/lab.py`], ['Use the guided notebook', `${REPO}/blob/main/curriculum/intermediate/11-multi-repository-parallel-agent-delivery/northstar-parallel-agents/parallel_agent_delivery.ipynb`]]
    },
    {
      title: 'Lab B — Govern the AI-2500 parallel integration package',
      description: 'Resolve six learner decisions covering partitioning, workload identity, fenced ownership, idempotent recovery, contract invalidation, and the exact-revision integration barrier.',
      command: 'Complete the six starter decisions, run Lab A, then inspect the reference integration package.',
      links: [['Open the AI-2500 parallel workshop', `${REPO}/tree/main/curriculum/intermediate/11-multi-repository-parallel-agent-delivery/northstar-parallel-agents`], ['Complete the starter package', `${REPO}/blob/main/curriculum/intermediate/11-multi-repository-parallel-agent-delivery/northstar-parallel-agents/workshop/starter/integration-package.json`], ['Inspect the reference handoff', `${REPO}/blob/main/curriculum/intermediate/11-multi-repository-parallel-agent-delivery/northstar-parallel-agents/reference/integration-package.json`]]
    }
  ],
  references: [
    ['Leases paper (Gray and Cheriton)', 'https://doi.org/10.1145/74850.74870'],
    ['GitHub Actions concurrency', 'https://docs.github.com/en/actions/concepts/workflows-and-actions/concurrency'],
    ['SPIFFE Workload API', 'https://spiffe.io/docs/latest/spiffe-specs/spiffe_workload_api/'],
    ['SLSA provenance', 'https://slsa.dev/spec/v1.0/provenance'],
    ['OpenTelemetry traces', 'https://opentelemetry.io/docs/specs/otel/trace/']
  ],
  checkpoint: {
    question: 'A worker with lease generation 41 reconnects after generation 42 was issued. What makes the old submission safe to reject?',
    options: [
      'The protected submission service compares the supplied generation with the current trusted generation.',
      'The old worker received a stop message.',
      'The scheduler changed the work-unit state label.'
    ],
    answer: 0,
    explanation: 'A lease timeout does not stop an old process. Fencing works only when the consequential resource enforces the newest generation.'
  }
};

const course22 = {
  id: 'c22', course: 22, level: 'intermediate', part: 'IV · Agentic PDLC', status: 'available',
  title: 'Pull Request and Review Strategies for Agentic SDD',
  summary: 'Design coherent review boundaries and verify agent-generated changes with trusted Git subjects, protected oracles, current approvals, merge groups, and exact-revision evidence.',
  outcomes: [
    'Choose among single, staged, stacked, and parallel-repository PR strategies.',
    'Separate intent, implementation, conformance, integration, and release decisions.',
    'Derive review obligations from trusted Git diffs and protected ownership policy.',
    'Prevent specification, code, and test-oracle changes from manufacturing correctness.',
    'Bind approvals and CI evidence to the exact head, specification, and contract.',
    'Detect stale approval, self-approval, scope violations, evidence mismatch, and merge-group conflict.'
  ],
  readme: `${REPO}/blob/main/curriculum/intermediate/12-pull-request-review-strategies-agentic-sdd/README.md`,
  notebook: `${REPO}/blob/main/curriculum/intermediate/12-pull-request-review-strategies-agentic-sdd/northstar-pr-review/pr_review_strategies.ipynb`,
  lab: `${REPO}/blob/main/curriculum/intermediate/12-pull-request-review-strategies-agentic-sdd/northstar-pr-review/lab.py`,
  repoFixture: `${REPO}/tree/main/curriculum/intermediate/12-pull-request-review-strategies-agentic-sdd/northstar-pr-review`,
  run: 'python3 curriculum/intermediate/12-pull-request-review-strategies-agentic-sdd/northstar-pr-review/lab.py',
  labs: [
    {
      title: 'Lab A — Execute the trusted PR review gate',
      description: 'Create real Git subjects, run 12 conformance cases, 28 labelled evaluation decisions, and 10 Git-backed review experiments.',
      command: 'python3 curriculum/intermediate/12-pull-request-review-strategies-agentic-sdd/northstar-pr-review/lab.py',
      links: [['View the PR review lab', `${REPO}/blob/main/curriculum/intermediate/12-pull-request-review-strategies-agentic-sdd/northstar-pr-review/lab.py`], ['Use the guided notebook', `${REPO}/blob/main/curriculum/intermediate/12-pull-request-review-strategies-agentic-sdd/northstar-pr-review/pr_review_strategies.ipynb`]]
    },
    {
      title: 'Lab B — Design the AI-2500 review package',
      description: 'Resolve six learner decisions covering strategy, decision boundaries, ownership, freshness, integration evidence, and separate authority.',
      command: 'Complete the six starter decisions, run Lab A, then inspect the reference review handoff.',
      links: [['Open the AI-2500 PR review workshop', `${REPO}/tree/main/curriculum/intermediate/12-pull-request-review-strategies-agentic-sdd/northstar-pr-review`], ['Complete the starter package', `${REPO}/blob/main/curriculum/intermediate/12-pull-request-review-strategies-agentic-sdd/northstar-pr-review/workshop/starter/review-package.json`], ['Inspect the reference handoff', `${REPO}/blob/main/curriculum/intermediate/12-pull-request-review-strategies-agentic-sdd/northstar-pr-review/reference/review-package.json`]]
    }
  ],
  references: [
    ['GitHub CODEOWNERS', 'https://docs.github.com/en/repositories/managing-your-repositorys-settings-and-features/customizing-your-repository/about-code-owners'],
    ['GitHub protected branches', 'https://docs.github.com/en/repositories/configuring-branches-and-merges-in-your-repository/managing-protected-branches/about-protected-branches'],
    ['GitHub merge queues', 'https://docs.github.com/en/repositories/configuring-branches-and-merges-in-your-repository/configuring-pull-request-merges/managing-a-merge-queue'],
    ['GitHub pull_request_target security', 'https://docs.github.com/en/actions/reference/security/securely-using-pull_request_target'],
    ['SLSA provenance', 'https://slsa.dev/spec/v1.0/provenance']
  ],
  checkpoint: {
    question: 'An agent changes an approved requirement, the implementation, and its tests so all three agree. Every contributor check passes. What is the primary review finding?',
    options: [
      'The PR may be self-confirming but unauthorized; resolve intent and protected oracle authority independently.',
      'The PR is correct because its artifacts are consistent.',
      'Only the line count determines whether more review is needed.'
    ],
    answer: 0,
    explanation: 'Internal consistency cannot replace authorized intent or an independent acceptance oracle. The implementation author cannot approve the normative change.'
  }
};

const course23 = {
  id: 'c23', course: 23, level: 'intermediate', part: 'IV · Agentic PDLC', status: 'available',
  title: 'Human Approval Gates and Delegated Authority in Agentic SDD',
  summary: 'Turn human review into exact-subject, current-authority, single-use authorization with separation of duties, attenuated delegation, bounded emergency access, and reconstructable evidence.',
  outcomes: [
    'Distinguish review, approval, authorization, accountability, and protected execution.',
    'Bind receipts to artifact, specification, policy, resource, environment, risk, and incident.',
    'Resolve authenticated identity and current resource-scoped grants from trusted state.',
    'Enforce requester and author separation plus distinct-principal dual control.',
    'Attenuate delegated authority and invalidate it when the parent is revoked.',
    'Prove single-use concurrency and constrain emergency mode to reversible containment.'
  ],
  readme: `${REPO}/blob/main/curriculum/intermediate/13-human-approval-gates-delegated-authority/README.md`,
  notebook: `${REPO}/blob/main/curriculum/intermediate/13-human-approval-gates-delegated-authority/northstar-approval-control/human_approval_gates.ipynb`,
  lab: `${REPO}/blob/main/curriculum/intermediate/13-human-approval-gates-delegated-authority/northstar-approval-control/lab.py`,
  repoFixture: `${REPO}/tree/main/curriculum/intermediate/13-human-approval-gates-delegated-authority/northstar-approval-control`,
  run: 'python3 curriculum/intermediate/13-human-approval-gates-delegated-authority/northstar-approval-control/lab.py',
  labs: [
    {
      title: 'Lab A — Execute the trusted approval control plane',
      description: 'Run 12 golden scenarios, 12 adversarial evaluations, a two-worker single-use race, and an audit-chain mutation.',
      command: 'python3 curriculum/intermediate/13-human-approval-gates-delegated-authority/northstar-approval-control/lab.py',
      links: [['View the approval lab', `${REPO}/blob/main/curriculum/intermediate/13-human-approval-gates-delegated-authority/northstar-approval-control/lab.py`], ['Use the guided notebook', `${REPO}/blob/main/curriculum/intermediate/13-human-approval-gates-delegated-authority/northstar-approval-control/human_approval_gates.ipynb`]]
    },
    {
      title: 'Lab B — Design the AI-2600 approval boundary',
      description: 'Resolve six learner decisions covering subject binding, trusted authority, separation, delegation, concurrency, and emergency recovery.',
      command: 'Complete the six starter decisions, run Lab A, then inspect the reference design.',
      links: [['Open the AI-2600 workshop', `${REPO}/tree/main/curriculum/intermediate/13-human-approval-gates-delegated-authority/northstar-approval-control`], ['Complete the starter design', `${REPO}/blob/main/curriculum/intermediate/13-human-approval-gates-delegated-authority/northstar-approval-control/workshop/starter/approval-design.json`], ['Inspect the reference design', `${REPO}/blob/main/curriculum/intermediate/13-human-approval-gates-delegated-authority/northstar-approval-control/reference/approval-design.json`]]
    }
  ],
  references: [
    ['NIST SP 800-53 Rev. 5', 'https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final'],
    ['Open Policy Agent policy language', 'https://www.openpolicyagent.org/docs/policy-language'],
    ['SQLite transactions', 'https://www.sqlite.org/lang_transaction.html'],
    ['GitHub deployments and environments', 'https://docs.github.com/en/actions/reference/workflows-and-actions/deployments-and-environments']
  ],
  checkpoint: {
    question: 'Two workers concurrently present the same valid single-use receipt. What must the protected executor guarantee?',
    options: [
      'Exactly one operation is registered; the other attempt is denied as already consumed.',
      'Both proceed because both began with a valid receipt.',
      'The coding agent chooses which execution to retain.'
    ],
    answer: 0,
    explanation: 'Receipt validation, conditional consumption, and operation registration must occur in a serializing transaction.'
  }
};

const course24 = {
  id: 'c24', course: 24, level: 'intermediate', part: 'IV · Agentic PDLC', status: 'available',
  title: 'CI/CD Quality Gates and Evidence-Based Release Governance',
  summary: 'Prove that an exact reviewed source revision became an exact artifact and effective AI configuration, authorize its deployment, verify runtime behavior, and reconcile recovery without treating green CI as release authority.',
  outcomes: [
    'Separate source, provenance, artifact, test, approval, deployment, and runtime evidence.',
    'Build once and promote an immutable artifact while governing environment-specific AI configuration.',
    'Execute functional, security, and AI evaluation against the exact packaged artifact.',
    'Invalidate evidence when model, prompt, retrieval, tool, dataset, or contract dependencies change.',
    'Revalidate the registry artifact, evidence, policy, and current scoped authority before consuming approval.',
    'Activate and recover only from authenticated operational observations and exact authorization.'
  ],
  readme: `${REPO}/blob/main/curriculum/intermediate/14-ci-cd-quality-gates-evidence-based-release-governance/README.md`,
  notebook: `${REPO}/blob/main/curriculum/intermediate/14-ci-cd-quality-gates-evidence-based-release-governance/northstar-release-control/release_governance.ipynb`,
  lab: `${REPO}/blob/main/curriculum/intermediate/14-ci-cd-quality-gates-evidence-based-release-governance/northstar-release-control/lab.py`,
  repoFixture: `${REPO}/tree/main/curriculum/intermediate/14-ci-cd-quality-gates-evidence-based-release-governance/northstar-release-control`,
  run: 'python3 curriculum/intermediate/14-ci-cd-quality-gates-evidence-based-release-governance/northstar-release-control/lab.py',
  labs: [
    {
      title: 'Lab A — Execute the trusted release-control chain',
      description: 'Run 12 golden scenarios and 12 adversarial evaluations over a Git-derived executable artifact, point-of-use revalidation, signed observations, unknown outcomes, and authorized recovery.',
      command: 'python3 curriculum/intermediate/14-ci-cd-quality-gates-evidence-based-release-governance/northstar-release-control/lab.py',
      links: [['View the release lab', `${REPO}/blob/main/curriculum/intermediate/14-ci-cd-quality-gates-evidence-based-release-governance/northstar-release-control/lab.py`], ['Use the guided notebook', `${REPO}/blob/main/curriculum/intermediate/14-ci-cd-quality-gates-evidence-based-release-governance/northstar-release-control/release_governance.ipynb`]]
    },
    {
      title: 'Lab B — Design the AI-2500 release boundary',
      description: 'Resolve seven decisions covering workflow trust, release identity, evidence invalidation, approval, rollout, unknown outcomes, and complete recovery.',
      command: 'Complete the seven starter decisions, run Lab A, then inspect the reference design.',
      links: [['Open the AI-2500 workshop', `${REPO}/tree/main/curriculum/intermediate/14-ci-cd-quality-gates-evidence-based-release-governance/northstar-release-control`], ['Complete the starter design', `${REPO}/blob/main/curriculum/intermediate/14-ci-cd-quality-gates-evidence-based-release-governance/northstar-release-control/workshop/starter/release-design.json`], ['Inspect the reference design', `${REPO}/blob/main/curriculum/intermediate/14-ci-cd-quality-gates-evidence-based-release-governance/northstar-release-control/reference/release-design.json`]]
    }
  ],
  references: [
    ['SLSA specification v1.2', 'https://slsa.dev/spec/v1.2/'],
    ['in-toto Attestation Framework', 'https://github.com/in-toto/attestation/blob/main/spec/v1/README.md'],
    ['Sigstore Cosign verification', 'https://docs.sigstore.dev/cosign/verifying/verify/'],
    ['GitHub Actions security', 'https://docs.github.com/en/actions/how-tos/secure-your-work'],
    ['Open Policy Agent policy language', 'https://www.openpolicyagent.org/docs/policy-language'],
    ['OpenTelemetry signals', 'https://opentelemetry.io/docs/concepts/signals/']
  ],
  checkpoint: {
    question: 'The image digest is unchanged, but production now resolves model v13 while AI evaluation covered v12. What should the release gate do?',
    options: [
      'Block or use the approved v12 manifest until model-dependent evaluation for v13 is accepted.',
      'Proceed because only container bytes matter.',
      'Let the coding agent declare the evidence reusable.'
    ],
    answer: 0,
    explanation: 'The model revision is part of effective AI release identity, so model-dependent evidence for v12 cannot authorize v13.'
  }
};

const course25 = {
  id: 'c25', course: 25, level: 'advanced', part: 'V · Enterprise controls', status: 'available',
  title: 'Enterprise AI Governance for Agentic Software Development',
  summary: 'Translate governance intent into durable lifecycle state, authoritative registries, independently verified claim evidence, accountable approval, protected execution, and reassessment.',
  outcomes: [
    'Distinguish organizational, model, application, and agent governance.',
    'Resolve canonical use-case, model, agent, tool, assessment, and principal relationships.',
    'Combine contextual risk scoring with mandatory policy floors that agents cannot lower.',
    'Authenticate evidence and bind it to the exact model, agent, policy, and use-case subject.',
    'Persist claim-specific evidence history and bind approval to the selected evidence-set digest.',
    'Validate runtime invariant observations against the active deployment before durable suspension.',
    'Separate known prohibitions from missing, stale, expired, or unresolved evidence.',
    'Recheck current state and atomically consume exact-subject accountable approval.',
    'Select targeted reassessment after model, prompt, retrieval, tool, or policy changes.'
  ],
  readme: `${REPO}/blob/main/curriculum/advanced/01-enterprise-ai-governance-agentic-software-development/README.md`,
  notebook: `${REPO}/blob/main/curriculum/advanced/01-enterprise-ai-governance-agentic-software-development/northstar-ai-governance/ai_governance.ipynb`,
  lab: `${REPO}/blob/main/curriculum/advanced/01-enterprise-ai-governance-agentic-software-development/northstar-ai-governance/lab.py`,
  repoFixture: `${REPO}/tree/main/curriculum/advanced/01-enterprise-ai-governance-agentic-software-development/northstar-ai-governance`,
  run: 'python3 curriculum/advanced/01-enterprise-ai-governance-agentic-software-development/northstar-ai-governance/lab.py',
  labs: [
    {
      title: 'Lab A — Execute the AI-governance control plane',
      description: 'Run 13 golden scenarios and 15 adversarial decisions across registry resolution, policy floors, durable evidence, approval, replay, change impact, and runtime suspension.',
      command: 'python3 curriculum/advanced/01-enterprise-ai-governance-agentic-software-development/northstar-ai-governance/lab.py',
      links: [['View the governance lab', `${REPO}/blob/main/curriculum/advanced/01-enterprise-ai-governance-agentic-software-development/northstar-ai-governance/lab.py`], ['Use the guided notebook', `${REPO}/blob/main/curriculum/advanced/01-enterprise-ai-governance-agentic-software-development/northstar-ai-governance/ai_governance.ipynb`]]
    },
    {
      title: 'Lab B — Govern the AI-UC-2500 authority expansion',
      description: 'Resolve seven staff-level decisions for a proposed move from classification proposals to autonomous underwriting-state mutation.',
      command: 'Complete the seven starter decisions, run Lab A, then inspect the reference design.',
      links: [['Open the AI-UC-2500 workshop', `${REPO}/tree/main/curriculum/advanced/01-enterprise-ai-governance-agentic-software-development/northstar-ai-governance`], ['Complete the starter design', `${REPO}/blob/main/curriculum/advanced/01-enterprise-ai-governance-agentic-software-development/northstar-ai-governance/workshop/starter/governance-design.json`], ['Inspect the reference design', `${REPO}/blob/main/curriculum/advanced/01-enterprise-ai-governance-agentic-software-development/northstar-ai-governance/reference/governance-design.json`]]
    }
  ],
  references: [
    ['NIST AI Risk Management Framework', 'https://www.nist.gov/itl/ai-risk-management-framework'],
    ['NIST AI RMF Core', 'https://airc.nist.gov/airmf-resources/airmf/5-sec-core/'],
    ['ISO/IEC 42001:2023', 'https://www.iso.org/standard/42001'],
    ['European Commission AI regulatory framework', 'https://digital-strategy.ec.europa.eu/en/policies/regulatory-framework-ai'],
    ['OWASP Top 10 for Agentic Applications 2026', 'https://genai.owasp.org/resource/owasp-top-10-for-agentic-applications-for-2026/'],
    ['Open Policy Agent', 'https://www.openpolicyagent.org/docs/policy-language']
  ],
  checkpoint: {
    question: 'The model is approved, its evaluation passes, and an authoritative tool call is schema-valid. May the agent update underwriting state?',
    options: [
      'Only if current policy, authenticated identity, delegated scope, exact-subject approval, protected execution, and all other applicable controls independently allow it.',
      'Yes; model approval and schema validity grant business authority.',
      'Yes whenever model confidence exceeds 98%.'
    ],
    answer: 0,
    explanation: 'Model approval, evaluation, and schema validity do not grant business authority or replace the protected action boundary.'
  }
};

const course26 = {
  id: 'c26', course: 26, level: 'advanced', part: 'V · Enterprise controls', status: 'available',
  title: 'Enterprise Architecture Governance for Agentic SDD',
  summary: 'Turn principles, standards, reference architectures, ADRs, constraints, and exceptions into independently derived, revision-bound conformance evidence while preserving local implementation freedom.',
  outcomes: [
    'Separate enterprise, solution, and implementation architecture decision rights.',
    'Translate architecture intent into executable static, dynamic, structural, and evolutionary fitness functions.',
    'Derive Git revisions, changed files, imports, endpoints, technologies, and dependency edges from candidate repositories.',
    'Distinguish blocked conditions, architecture review, insufficient evidence, and reassessment.',
    'Preserve ADR history and detect conflicts with enterprise standards or superseded decisions.',
    'Bind exceptions to an exact rule, resource digest, environment, policy revision, time window, and compensating evidence.',
    'Reject candidate policy shadowing, forged observations, stale reports, and self-issued exceptions.',
    'Propagate architecture changes to registered repositories, contracts, evaluations, and controls.'
  ],
  readme: `${REPO}/blob/main/curriculum/advanced/02-enterprise-architecture-governance-agentic-sdd/README.md`,
  notebook: `${REPO}/blob/main/curriculum/advanced/02-enterprise-architecture-governance-agentic-sdd/northstar-architecture-governance/architecture_governance.ipynb`,
  lab: `${REPO}/blob/main/curriculum/advanced/02-enterprise-architecture-governance-agentic-sdd/northstar-architecture-governance/lab.py`,
  repoFixture: `${REPO}/tree/main/curriculum/advanced/02-enterprise-architecture-governance-agentic-sdd/northstar-architecture-governance`,
  run: 'python3 curriculum/advanced/02-enterprise-architecture-governance-agentic-sdd/northstar-architecture-governance/lab.py',
  labs: [
    {
      title: 'Lab A — Execute the architecture-governance control plane',
      description: 'Run 13 golden scenarios and 16 adversarial evaluations over real Git commits, AST-derived dependencies, ADR lifecycle, exact exceptions, stale evidence, and targeted change impact.',
      command: 'python3 curriculum/advanced/02-enterprise-architecture-governance-agentic-sdd/northstar-architecture-governance/lab.py',
      links: [['View the architecture lab', `${REPO}/blob/main/curriculum/advanced/02-enterprise-architecture-governance-agentic-sdd/northstar-architecture-governance/lab.py`], ['Use the guided notebook', `${REPO}/blob/main/curriculum/advanced/02-enterprise-architecture-governance-agentic-sdd/northstar-architecture-governance/architecture_governance.ipynb`]]
    },
    {
      title: 'Lab B — Design the Claims Assistant architecture boundary',
      description: 'Define enterprise and local decision rights, trusted evidence, fitness functions, exceptions, failure experiments, and targeted invalidation for a consequential multi-repository change.',
      command: 'Complete the starter review, run Lab A, then inspect the reference design.',
      links: [['Open the workshop', `${REPO}/tree/main/curriculum/advanced/02-enterprise-architecture-governance-agentic-sdd/northstar-architecture-governance`], ['Complete the starter review', `${REPO}/blob/main/curriculum/advanced/02-enterprise-architecture-governance-agentic-sdd/northstar-architecture-governance/workshop/starter/architecture-review.json`], ['Inspect the reference review', `${REPO}/blob/main/curriculum/advanced/02-enterprise-architecture-governance-agentic-sdd/northstar-architecture-governance/workshop/reference/architecture-review.json`]]
    }
  ],
  references: [
    ['AWS architectural decision records', 'https://docs.aws.amazon.com/prescriptive-guidance/latest/architectural-decision-records/'],
    ['Azure architecture decision records', 'https://learn.microsoft.com/en-us/azure/well-architected/architect-role/architecture-decision-record'],
    ['Open Policy Agent', 'https://www.openpolicyagent.org/docs'],
    ['ArchUnit User Guide', 'https://www.archunit.org/userguide/html/000_Index.html'],
    ['dependency-cruiser rules reference', 'https://github.com/sverweij/dependency-cruiser/blob/main/doc/rules-reference.md']
  ],
  checkpoint: {
    question: 'A candidate adds architecture_compliant=true, a local ADR permitting direct provider access, and passing unit tests. Is the change conformant?',
    options: [
      'Only if trusted evaluators derive the facts, resolve current enterprise authority, and produce a current decision for the exact revision.',
      'Yes; the repository ADR overrides the enterprise standard.',
      'Yes; passing unit tests prove architecture conformance.'
    ],
    answer: 0,
    explanation: 'Candidate artifacts can propose intent, but they cannot establish authority or independently attest their own conformance.'
  }
};

const course27 = {
  id: 'c27', course: 27, level: 'advanced', part: 'V · Enterprise controls', status: 'available',
  title: 'Testing, Quality Engineering, and Independent Verification for Agentic SDD',
  summary: 'Execute exact multi-repository behavior against protected requirements, transactional concurrency, governed oracles, critical mutations, failure states, and versioned AI-evaluation populations.',
  outcomes: [
    'Separate candidate tests, independent verification, evaluation, and release authorization.',
    'Execute service code from three reproducible Git revisions rather than accepting configuration claims.',
    'Map five protected invariants to property, metamorphic, contract, security, concurrency, recovery, and evaluation evidence.',
    'Use SQLite transactions to verify duplicate delivery, conflicting idempotency reuse, rollback, and approval freshness.',
    'Compare model versions by per-class metrics, protected slices, evidence support, and independent holdouts.',
    'Kill seven policy-selected critical mutations and preserve six named failure safe states.',
    'Reject forged, stale, incomplete, candidate-controlled, flaky, or oracle-weakened evidence.',
    'Stop conformant work at READY_FOR_INTEGRATION_REVIEW with all delivery authority false.'
  ],
  readme: `${REPO}/blob/main/curriculum/advanced/03-testing-quality-agentic-sdd/README.md`,
  notebook: `${REPO}/blob/main/curriculum/advanced/03-testing-quality-agentic-sdd/northstar-quality-control/testing_quality.ipynb`,
  lab: `${REPO}/blob/main/curriculum/advanced/03-testing-quality-agentic-sdd/northstar-quality-control/lab.py`,
  repoFixture: `${REPO}/tree/main/curriculum/advanced/03-testing-quality-agentic-sdd/northstar-quality-control`,
  run: 'python3 curriculum/advanced/03-testing-quality-agentic-sdd/northstar-quality-control/lab.py',
  labs: [
    {
      title: 'Lab A — Execute the Git-backed quality engineering system',
      description: 'Run 15 golden scenarios and 42 labelled adversarial cases over three Git revisions, SQLite concurrency, seven mutations, six faults, protected AI slices, and evidence integrity.',
      command: 'python3 curriculum/advanced/03-testing-quality-agentic-sdd/northstar-quality-control/lab.py',
      links: [['View the quality lab', `${REPO}/blob/main/curriculum/advanced/03-testing-quality-agentic-sdd/northstar-quality-control/lab.py`], ['Use the guided notebook', `${REPO}/blob/main/curriculum/advanced/03-testing-quality-agentic-sdd/northstar-quality-control/testing_quality.ipynb`]]
    },
    {
      title: 'Lab B — Design the AI-2605 quality strategy',
      description: 'Decide how a higher-accuracy model with protected routing and support failures should be tested, blocked, remediated, evidenced, and escalated.',
      command: 'Complete the starter strategy, run Lab A, then compare with the reference.',
      links: [['Open the workshop', `${REPO}/tree/main/curriculum/advanced/03-testing-quality-agentic-sdd/northstar-quality-control`], ['Complete the starter', `${REPO}/blob/main/curriculum/advanced/03-testing-quality-agentic-sdd/northstar-quality-control/workshop/starter/quality-strategy.json`], ['Inspect the reference', `${REPO}/blob/main/curriculum/advanced/03-testing-quality-agentic-sdd/northstar-quality-control/workshop/reference/quality-strategy.json`]]
    }
  ],
  references: [
    ['NIST Secure Software Development Framework', 'https://csrc.nist.gov/pubs/sp/800/218/final'],
    ['NIST Generative AI SSDF Community Profile', 'https://csrc.nist.gov/pubs/sp/800/218/a/final'],
    ['pytest flaky-test guidance', 'https://docs.pytest.org/en/stable/explanation/flaky.html'],
    ['Hypothesis property-based testing', 'https://hypothesis.readthedocs.io/en/latest/'],
    ['Hypothesis stateful testing', 'https://hypothesis.readthedocs.io/en/latest/stateful.html'],
    ['Pact contract testing', 'https://docs.pact.io/'],
    ['SQLite conflict handling', 'https://www.sqlite.org/lang_conflict.html'],
    ['GitHub artifact attestations', 'https://docs.github.com/en/actions/how-tos/secure-your-work/use-artifact-attestations/use-artifact-attestations']
  ],
  checkpoint: {
    question: 'Model v2 improves holdout classification accuracy, but bypasses review for a high-confidence ambiguous case and cites unsupported evidence. What is the quality decision?',
    options: [
      'Block: aggregate improvement cannot offset protected routing or evidence-support violations.',
      'Accept because holdout accuracy improved.',
      'Average the violations into one composite score and let the coding agent decide.'
    ],
    answer: 0,
    explanation: 'Quality dimensions remain distinct. Protected deterministic obligations are floors, not weights in an average.'
  }
};

const COURSE28 = 'curriculum/advanced/04-observability-agentic-sdd';
const RUNTIME28 = COURSE28 + '/northstar-observability';
const course28 = {
  id: 'c28', course: 28, level: 'advanced', part: 'V · Enterprise controls', status: 'available',
  title: 'Observability, Runtime Assurance, and Operational Evidence for Agentic SDD',
  summary: 'Trace the Northstar workflow across asynchronous review, reconcile audit delivery against committed state, and bind runtime evidence to the active deployment.',
  outcomes: [
    'Trace four Git-backed services and link intake and review using generated workflow IDs.',
    'Separate sampled diagnostic coverage from mandatory audit completeness.',
    'Verify approval scope at commit time and enforce retry and resource limits before dispatch.',
    'Calculate workflow SLOs and cost per compliant success with explicit denominators.',
    'Detect protected AI slice regressions, mismatched deployments, and stale evidence.'
  ],
  readme: REPO + '/blob/main/' + COURSE28 + '/README.md',
  notebook: REPO + '/blob/main/' + RUNTIME28 + '/observability.ipynb',
  lab: REPO + '/blob/main/' + RUNTIME28 + '/lab.py',
  repoFixture: REPO + '/tree/main/' + RUNTIME28,
  run: 'python3 ' + RUNTIME28 + '/lab.py',
  labs: [
    {
      title: 'Reconcile an operational evidence window',
      description: 'Run 18 golden scenarios and 48 distinct adversarial cases for traces, privacy, audit, budgets, drift, and SLOs.',
      command: 'python3 ' + RUNTIME28 + '/lab.py',
      links: [['Guided notebook', REPO + '/blob/main/' + RUNTIME28 + '/observability.ipynb']]
    },
    {
      title: 'Design the Northstar response',
      description: 'Decide what to do when availability rises but approved evidence for committed writes goes missing.',
      command: 'Complete the starter and compare with the reference.',
      links: [['Workshop worksheet', REPO + '/blob/main/' + RUNTIME28 + '/workshop/starter/operational-assurance.json'],
              ['Worked reference', REPO + '/blob/main/' + RUNTIME28 + '/workshop/reference/operational-assurance.json']]
    }
  ],
  references: [
    ['W3C Trace Context', 'https://www.w3.org/TR/trace-context/'],
    ['OpenTelemetry Collector', 'https://opentelemetry.io/docs/collector/configuration/'],
    ['SRE Workbook', 'https://sre.google/workbook/implementing-slos/']
  ],
  checkpoint: {
    question: 'What should the assurance gate decide if every received audit event is valid but one committed write has no matching event?',
    options: ['Require reconciliation and report insufficient evidence.', 'Approve based on the observed events.', 'Raise diagnostic trace sampling and approve.'],
    answer: 0,
    explanation: 'The authoritative ledger defines the expected population. An unmatched commitment remains unverified.'
  }
};

const COURSE29 = 'curriculum/advanced/05-compliance-audit-evidence';
const AUDIT29 = COURSE29 + '/northstar-audit';
const course29 = {
  id: 'c29', course: 29, level: 'advanced', part: 'V · Enterprise controls', status: 'available',
  title: 'Compliance Engineering and Reproducible Audit Evidence for Agentic SDD',
  summary: 'Reconstruct a scoped audit from retained Northstar evidence, including approval at commit, required event populations, and exception boundaries.',
  outcomes: [
    'Map obligations and control owners to independent design, test, and operating evidence.',
    'Distinguish confirmed failures, missing proof, and conflicting observations.',
    'Recompute an audit from retrievable, content-addressed evidence objects.',
    'Keep freshness, retention holds, scoped access, and risk acceptance separate.'
  ],
  readme: REPO + '/blob/main/' + COURSE29 + '/README.md',
  notebook: REPO + '/blob/main/' + AUDIT29 + '/compliance_audit.ipynb',
  lab: REPO + '/blob/main/' + AUDIT29 + '/lab.py',
  repoFixture: REPO + '/tree/main/' + AUDIT29,
  run: 'python3 ' + AUDIT29 + '/lab.py',
  labs: [{
    title: 'Replay a Northstar audit',
    description: 'Run 20 golden scenarios and 60 adversarial cases, then reconstruct a signed assessment from original evidence objects.',
    command: 'python3 ' + AUDIT29 + '/lab.py',
    links: [['Guided notebook', REPO + '/blob/main/' + AUDIT29 + '/compliance_audit.ipynb'],
            ['Staff workshop', REPO + '/blob/main/' + AUDIT29 + '/workshop/starter.json']]
  }],
  references: [
    ['NIST SP 800-53A', 'https://csrc.nist.gov/pubs/sp/800/53/a/r5/final'],
    ['NIST OSCAL', 'https://pages.nist.gov/OSCAL/'],
    ['NIST AI RMF', 'https://www.nist.gov/itl/ai-risk-management-framework']
  ],
  checkpoint: {
    question: 'A signed receipt reports complete coverage but the referenced ledger snapshot is unavailable. What can the assessor conclude?',
    options: ['The claim lacks independently retrievable evidence.', 'The signature establishes coverage.', 'Reduce the expected population.'],
    answer: 0,
    explanation: 'Authenticate the producer, then independently resolve the underlying records and recompute coverage.'
  }
};

function planned(course, level, part, title, summary) {
  return {
    id: `c${String(course).padStart(2, '0')}`, course, level, part,
    status: 'planned', title, summary,
    outcomes: ['Outcomes will be published with the complete chapter, notebook, lab, checkpoint, and evidence package.'],
    readme: null, notebook: null, lab: null, repoLab: null, repoFixture: null, labs: [],
    references: [['Course plan', `${REPO}/blob/main/COURSE_PLAN.md`]], checkpoint: null
  };
}

const LESSONS = [
  course01,
  course02,
  course03,
  course04,
  course05,
  course06,
  course07,
  course08,
  course09,
  course10,
  course11,
  course12,
  course13,
  course14,
  course15,
  course16,
  course17,
  course18,
  course19,
  course20,
  course21,
  course22,
  course23,
  course24,
  course25,
  course26,
  course27,
  course28,
  course29,
  planned(30, 'advanced', 'V · Enterprise controls', 'Supply-chain controls', 'Constrain dependencies, provenance, builds, artifacts, and deployment authority.'),
  planned(31, 'advanced', 'V · Enterprise controls', 'CI/CD enforcement', 'Turn policy and evidence requirements into automated delivery gates.'),
  planned(32, 'advanced', 'VI · Advanced agentic SDD', 'Agent context engineering', 'Assemble relevant, authoritative, minimal context for reliable agent decisions.'),
  planned(33, 'advanced', 'VI · Advanced agentic SDD', 'Specification decomposition', 'Split intent along stable interfaces while preserving end-to-end properties.'),
  planned(34, 'advanced', 'VI · Advanced agentic SDD', 'Context compression', 'Reduce context without losing obligations, decisions, provenance, or unresolved risk.'),
  planned(35, 'advanced', 'VI · Advanced agentic SDD', 'Multi-agent orchestration', 'Coordinate roles, state, handoffs, conflicts, budgets, and convergence.'),
  planned(36, 'advanced', 'VI · Advanced agentic SDD', 'Spec drift', 'Detect and reconcile divergence among intent, artifacts, implementation, and reality.'),
  planned(37, 'advanced', 'VI · Advanced agentic SDD', 'Continuous specification', 'Evolve specifications as monitored, versioned operational assets.'),
  planned(38, 'advanced', 'VI · Advanced agentic SDD', 'Specification-driven evaluation', 'Evaluate agents against requirements, constraints, traces, and business outcomes.'),
  {
    ...planned(39, 'enterprise', 'Enterprise Agent capstone', 'Design a real enterprise Agentic PDLC', 'Integrate the hierarchy, workflows, controls, evidence, exceptions, and rollout plan for a realistic enterprise.'),
    id: 'capstone', course: 'Capstone'
  }
];
