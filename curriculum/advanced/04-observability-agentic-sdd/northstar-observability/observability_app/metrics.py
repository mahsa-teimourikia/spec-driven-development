"""Workflow SLIs with explicit denominators and exact SLO arithmetic."""

from decimal import Decimal, ROUND_CEILING
from math import ceil


def ratio(good, total):
    return {"good": good, "total": total, "value": good / total if total else None}


def quality(rows, model, contract):
    scoped = [row for row in rows if row["model"] == model]
    protected = [row for row in scoped if row["slice"] == contract["protected_slice"]]
    population = ratio(sum(row["correct"] for row in scoped), len(scoped))
    critical = ratio(sum(row["correct"] for row in protected), len(protected))
    rates = [(population, "quality_target"), (critical, "protected_slice_target")]
    degraded = any(item["total"] and Decimal(item["good"]) / item["total"] < Decimal(contract[key])
                   for item, key in rates)
    return {"overall": population, "protected": critical, "degraded": degraded,
            "sufficient": bool(protected), "excluded_model_rows": len(rows) - len(scoped)}


def objective(good, total, target):
    target = Decimal(target)
    allowed = total - int((target * total).to_integral_value(rounding=ROUND_CEILING))
    bad = total - good
    return {**ratio(good, total), "allowed_bad": allowed, "remaining_bad": allowed - bad,
            "met": bad <= allowed if total else None}


def dashboard(workflows, transactions, verified_ids, labels, model, contract):
    complete = [row for row in workflows if row["finished"] is not None]
    durations = sorted(row["finished"] - row["received"] for row in complete)
    technical = {row["id"] for row in complete if row["result"] == "COMMITTED"}
    reference = {row["workflow"]: row["correct"] for row in labels if row["model"] == model}
    evaluated = technical & reference.keys()
    semantic = {key for key in evaluated if reference[key]}
    evidenced = {row["workflow_id"] for row in transactions if row["transaction_id"] in verified_ids}
    compliant = semantic & evidenced
    costs = sum(row["cost"] for row in workflows)
    return {
        "availability": objective(len(technical), len(workflows), contract["availability_target"]),
        "latency": objective(sum(d <= contract["latency_limit_ms"] for d in durations),
                             len(durations), contract["latency_target"]),
        "p95_ms": durations[ceil(0.95 * len(durations)) - 1] if durations else None,
        "incomplete": len(workflows) - len(complete),
        "semantic_success": ratio(len(semantic), len(evaluated)),
        "compliant_success": ratio(len(compliant), len(workflows)),
        "cost_microdollars": costs,
        "cost_per_compliant_success": costs / len(compliant) if compliant else None,
    }
