# Northstar AI-2700 observability lab

Requires Python 3.10+ and Git. Run the [notebook](observability.ipynb) from this folder or the repository root. The [chapter](../README.md) explains the evidence model.

```bash
python3 curriculum/advanced/04-observability-agentic-sdd/northstar-observability/lab.py
python3 -m unittest tests.test_course_28 -v
```

Use `--reference-only` to inspect one run. The default command compares diagnostic delivery on/off, evaluates 18 golden scenarios and 48 distinct adversarial cases, and outputs each assertion and decision. Four temporary service repositories, fixture identities and a temporary SQLite ledger are cleaned up automatically. The hmac key and synthetic data are public course fixtures.

- [Requirements](requirements) define obligations, privacy, SLOs and response ownership.
- [Contracts](contracts) describe diagnostic, audit, deployment and receipt records.
- [Scenarios](scenarios) keep labelled inputs apart from the evaluator.
- [OpenSpec change](openspec/changes/AI-2700/proposal.md) records scope and authority.
- [Evidence manifest](evidence/manifest.json) describes what is bound and what is outside the claim.

## Optional local telemetry stack

In this folder, run:

```bash
docker compose -f infrastructure/docker-compose.yml up -d
python3 lab.py --reference-only --export-otel
```

Wait for services to listen before exporting. Inspect linked intake and review traces in Jaeger at `http://localhost:16686`, query derived metrics in Prometheus at `http://localhost:9090`, and open the Northstar dashboard in Grafana at `http://localhost:3000`. Stop it with `docker compose -f infrastructure/docker-compose.yml down`. The exporter sends only the reference fixture's sanitized spans and bounded metrics. The Collector is a loopback development demo and must not receive sensitive or production inputs. Repeat export for updated samples. The default lab and CI need no containers.

## Staff workshop

Availability and aggregate classification accuracy rise. Underwriting Risk finds authoritative mutations without corresponding approval evidence. Platform points to trace sampling. Product wants to expand rollout.

Complete the [starter](workshop/starter/operational-assurance.json) before opening the [worked reference](workshop/reference/operational-assurance.json). Draw the three evidence planes and assign an owner to each boundary. Specify the authoritative denominator, privacy and retention controls, SLO catalog, AI and agent observability requirements, and an incident route. Defend a rollout recommendation with what is known, missing, and prohibited. Reproduce the missing-audit and historical-violation scenarios to establish which records change the disposition.
