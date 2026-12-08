# Northstar AUDIT-2800 training lab

Run from the repository root:

```bash
python3 curriculum/advanced/05-compliance-audit-evidence/northstar-audit/lab.py
python3 -m unittest tests.test_course_29 -v
```

Use the [notebook](compliance_audit.ipynb) for a guided reconstruction. The default command runs the Course 28 service fixtures and reports 22 labelled cases. It requires Git, Python 3.10+ and the Python standard library.

To inspect an exported packet, choose a new folder path:

```bash
python3 curriculum/advanced/05-compliance-audit-evidence/northstar-audit/lab.py --export-dir ./northstar-training-packet
python3 curriculum/advanced/05-compliance-audit-evidence/northstar-audit/lab.py --replay-dir ./northstar-training-packet
```

The archive contains synthetic underwriting records. Replay independently loads the protected plan and resolves the expected deployment from Git-backed service source. It verifies the archive objects and recomputes the result at the fixture's assessment time. For a missing or changed archive object, replay reports a different decision and exits unsuccessfully. The exported reference packet has no retention hold or exception.

Read the [chapter](../README.md) for the authority model and exercise scope. Use the [workshop starter](workshop/starter.json) to practice defending the evidence chain.
