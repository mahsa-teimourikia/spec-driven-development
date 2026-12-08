"""Bounded synthetic coding-agent executor. Telemetry is emitted by the executor."""

from dataclasses import dataclass


@dataclass(frozen=True)
class Budget:
    steps: int = 6
    tokens: int = 20
    retries: int = 2
    expires_ms: int = 100


def execute_agent(commands, budget, start_ms=0, *, execute_tool, execute_model):
    attempts, completed = {}, set()
    events = []
    spent = 0
    status = "COMPLETED"
    for tick, (operation, tokens) in enumerate(commands, start_ms):
        if tick >= budget.expires_ms:
            status = "AUTHORITY_EXPIRED"
        elif len(events) >= budget.steps:
            status = "BUDGET_EXHAUSTED"
        elif operation in completed:
            events.append({"operation": operation, "outcome": "DUPLICATE_SUPPRESSED"})
            continue
        elif type(tokens) is not int or tokens < 0:
            status = "INVALID_USAGE"
        elif spent + tokens > budget.tokens:
            status = "BUDGET_EXHAUSTED"
        elif attempts.get(operation, 0) >= 1 + budget.retries:
            status = "RETRY_LIMIT"
        else:
            attempts[operation] = attempts.get(operation, 0) + 1
            spent += tokens
            kind = "model" if operation.startswith("model:") else "tool"
            execute = execute_model if kind == "model" else execute_tool
            result = execute(operation)
            events.append({"operation": operation, "attempt": attempts[operation],
                           "kind": kind, "tokens": tokens, "outcome": result})
            if result == "OK":
                completed.add(operation)
            elif result != "TRANSIENT":
                status = "TERMINAL_TOOL_FAILURE"
                break
            continue
        break
    if status == "COMPLETED" and set(attempts) - completed:
        status = "INCOMPLETE"
    return {"status": status, "events": events, "tokens": spent, "calls": sum(attempts.values()),
            "terminated": int(status != "COMPLETED"),
            "model_calls": sum(event.get("kind") == "model" for event in events),
            "tool_calls": sum(event.get("kind") == "tool" for event in events),
            "retries": sum(max(0, count - 1) for count in attempts.values()),
            "successful_operations": len(completed)}
