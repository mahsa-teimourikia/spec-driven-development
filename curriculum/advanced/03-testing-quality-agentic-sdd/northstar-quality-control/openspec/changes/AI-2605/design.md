# Design

The course creates reproducible commits for `ai-service`, `review-service`, and `underwriting-api`, imports code from those exact revisions, and executes protected behavior. SQLite supplies a real unique-key and transaction boundary for concurrent idempotency. Versioned JSONL data compares v1, v2, and an intentionally overfit classifier across development and holdout populations.

The trusted harness owns oracle and dataset digests, runs 17 verification obligations, seven critical mutations, and six failure experiments, and signs the resulting receipt. The quality gate validates the producer, exact subject, time, policy, suite, traceability, oracle source, flake state, mutation population, and safe-state experiments.

The v2 candidate and v1 positive control use distinct subject bindings. The gate reconciles the current Git state and verifies registered test and oracle identities. The v2 candidate returns `BLOCKED` and `QUALITY_GATE_NOT_SATISFIED`. The v1 control reaches `READY_FOR_INTEGRATION_REVIEW`. All delivery authorization fields remain false.
