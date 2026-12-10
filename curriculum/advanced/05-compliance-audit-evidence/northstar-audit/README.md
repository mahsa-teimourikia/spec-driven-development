# Northstar AUDIT-2800 training lab

Run from the repository root:

```bash
python3 curriculum/advanced/05-compliance-audit-evidence/northstar-audit/lab.py
python3 -m unittest tests.test_course_29 -v
```

Use the [notebook](compliance_audit.ipynb) for a guided reconstruction. The lab runs Course 28 service fixtures and evaluates 20 golden scenarios and 60 distinct adversarial cases, alongside the original 22 examples. It requires Git, Python 3.10+ and the Python standard library.

To inspect an exported packet, choose a new folder path:

```bash
python3 curriculum/advanced/05-compliance-audit-evidence/northstar-audit/lab.py --export-dir ./northstar-training-packet
python3 curriculum/advanced/05-compliance-audit-evidence/northstar-audit/lab.py --replay-dir ./northstar-training-packet
```

The signed manifest identifies the packet and archive, approved plan, deployment, evaluator, and time. Replay reports file integrity, assessment reconstruction, and a fresh rerun of registered fixture tests separately. The top-level result is `FULLY_REPRODUCED` only when all three checks pass. The trusted checkout supplies a fixture registry that pins the plan, test obligations, and source lock. Production verifiers obtain authenticated approvals from a protected governance registry outside the candidate repository. Replay executes the pinned local Git object bytes and assesses historical runtime observations from retained evidence.

The standalone archive contains synthetic records and uses public training keys. Every exported evidence type follows a closed field and value schema or exact approved record. Short free-text values in permitted telemetry fields are rejected. Opaque identifiers and digests can still be linkable and need access controls in production. The exported reference packet has no retention hold or exception.

## Optional OSCAL projection

Install `jsonschema` and `regex` in a separate virtual environment. Download `oscal_assessment-results_schema.json` from the pinned [NIST release](https://github.com/usnistgov/OSCAL/releases/tag/v1.1.3), then run:

```bash
python3 curriculum/advanced/05-compliance-audit-evidence/northstar-audit/lab.py --oscal-schema /path/to/oscal_assessment-results_schema.json
```

The command checks the [pinned schema digest](requirements/oscal-schema.json) before validation. The projection is structurally validated and uses logical fixture timestamps. Its plan and objective references need resolution when importing into a complete OSCAL environment.

Read the [chapter](../README.md) for the authority model and exercise scope. Use the [workshop starter](workshop/starter.json) to practice defending the evidence chain.
