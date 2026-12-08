"""Typed, privacy-checked diagnostic records and trace correlation."""

from dataclasses import asdict, dataclass, replace
import hashlib
import re
from .deployment import digest


def opaque(seed, length):
    return hashlib.sha256(seed.encode()).hexdigest()[:length]


@dataclass(frozen=True)
class TraceContext:
    trace_id: str
    span_id: str

    def header(self):
        return f"00-{self.trace_id}-{self.span_id}-01"

    @classmethod
    def parse(cls, header):
        match = re.fullmatch(r"00-([0-9a-f]{32})-([0-9a-f]{16})-([0-9a-f]{2})", header)
        if not match or not int(match[1], 16) or not int(match[2], 16):
            raise ValueError("invalid traceparent v00")
        return cls(match[1], match[2])


@dataclass(frozen=True)
class Span:
    workflow_id: str
    trace_id: str
    span_id: str
    parent_id: str | None
    link_id: str | None
    operation: str
    service: str
    start_ms: int
    duration_ms: int
    outcome: str
    deployment_digest: str


class Collector:
    def __init__(self, policy):
        self.policy = policy
        self.events = []
        self.rejected = 0

    def accept(self, raw, expected):
        # A trusted instrumentation envelope binds opaque IDs and allowed values.
        # A field name or an identifier-shaped value alone cannot make data safe.
        if set(raw) != set(Span.__dataclass_fields__) or raw != asdict(expected):
            self.rejected += 1
            return False
        if (self.policy["operations"].get(expected.operation) != expected.service
                or expected.outcome not in self.policy["outcomes"]
                or type(raw["duration_ms"]) is not int or type(raw["start_ms"]) is not int
                or expected.duration_ms < 0 or expected.start_ms < 0
                or any(raw[name] is not None and type(raw[name]) is not str
                       for name in raw if name not in {"duration_ms", "start_ms"})):
            self.rejected += 1
            return False
        self.events.append(asdict(expected))
        return True


class Recorder:
    def __init__(self, ledger, collector, manifest, workflow, start, *, enabled=True):
        self.ledger, self.collector, self.workflow = ledger, collector, workflow
        self.manifest_digest, self.now, self.enabled = digest(manifest), start, enabled
        self.trace_id = opaque(f"{workflow}:intake", 32)
        self.parent, self.link, self.seq = None, None, 0

    def resume(self, wait):
        self.now += wait
        self.link, self.parent = self.parent, None
        self.trace_id = opaque(f"{self.workflow}:review", 32)

    def call(self, operation, duration, action, *, outcome=lambda _: "OK"):
        try:
            result = action()
        except ConnectionError:
            self.record(operation, duration, "DEPENDENCY_UNAVAILABLE")
            raise
        self.record(operation, duration, outcome(result))
        return result

    def record(self, operation, duration, outcome):
        self.seq += 1
        parent = None
        if self.parent:
            parent = TraceContext.parse(TraceContext(self.trace_id, self.parent).header()).span_id
        span = Span(self.workflow, self.trace_id, opaque(f"{self.workflow}:{self.seq}", 16),
                    parent, self.link, operation, self.collector.policy["operations"][operation],
                    self.now, duration, outcome, self.manifest_digest)
        self.now += duration
        self.parent, self.link = span.span_id, None
        self.ledger.expect(asdict(span))
        if self.enabled:
            self.collector.accept(asdict(span), span)


def reconcile_traces(expected, events):
    census = {row["span_id"]: row for row in expected}
    accepted = {}
    duplicates, conflicts, bad_links = 0, 0, 0
    for event in events:
        span_id = event.get("span_id")
        reference = census.get(span_id)
        if reference is None:
            conflicts += 1
            continue
        if event != reference:
            if any(event.get(key) != reference[key] for key in ("workflow_id", "trace_id", "parent_id", "link_id")):
                bad_links += 1
            else:
                conflicts += 1
            continue
        duplicates += int(span_id in accepted)
        accepted[span_id] = event
    return {"expected": len(census), "observed": len(accepted), "duplicates": duplicates,
            "bad_links": bad_links, "conflicts": conflicts,
            "status": "DEGRADED" if len(accepted) != len(census) or bad_links or conflicts else "COMPLETE"}
