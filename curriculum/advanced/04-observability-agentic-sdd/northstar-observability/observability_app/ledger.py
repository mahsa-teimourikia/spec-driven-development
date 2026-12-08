"""SQLite system of record, approval registry, and transactional audit outbox."""

import json
import sqlite3
from contextlib import closing
from .deployment import canonical, digest


class Ledger:
    def __init__(self, path):
        self.path = path
        self.sessions = {"fixture-worker": ("review-worker", "tenant-a")}
        with closing(sqlite3.connect(path)) as db:
            db.executescript("""
                CREATE TABLE workflows (id TEXT PRIMARY KEY, received INTEGER, finished INTEGER,
                    ambiguous INTEGER, route TEXT, result TEXT, cost INTEGER);
                CREATE TABLE approvals (id TEXT PRIMARY KEY, workflow TEXT, proposal TEXT,
                    tenant TEXT, reviewer TEXT, issued INTEGER, expiry INTEGER, revoked INTEGER);
                CREATE TABLE mutations (id TEXT PRIMARY KEY, workflow TEXT UNIQUE, payload TEXT);
                CREATE TABLE audit_outbox (id TEXT PRIMARY KEY, payload TEXT);
                CREATE TABLE census (id TEXT PRIMARY KEY, payload TEXT);
            """)

    def write(self, sql, args):
        with closing(sqlite3.connect(self.path)) as db, db:
            db.execute(sql, args)

    def read(self, sql, args=()):
        with closing(sqlite3.connect(self.path)) as db:
            db.row_factory = sqlite3.Row
            return [dict(row) for row in db.execute(sql, args)]

    def register(self, workflow, received):
        self.write("INSERT INTO workflows VALUES (?, ?, NULL, NULL, NULL, NULL, 0)", (workflow, received))

    def finish(self, workflow, finished, ambiguous, route, result, cost):
        self.write("UPDATE workflows SET finished=?, ambiguous=?, route=?, result=?, cost=? WHERE id=?",
                   (finished, ambiguous, route, result, cost, workflow))

    def approve(self, approval, workflow, proposal, tenant, issued, expiry, revoked=False):
        self.write("INSERT INTO approvals VALUES (?, ?, ?, ?, ?, ?, ?, ?)",
                   (approval, workflow, proposal, tenant, "underwriter-a", issued, expiry, revoked))

    def valid_approval(self, approval, workflow, proposal, tenant, at):
        with closing(sqlite3.connect(self.path)) as db:
            return self._valid_approval(db, approval, workflow, proposal, tenant, at)

    @staticmethod
    def _valid_approval(db, approval, workflow, proposal, tenant, at):
        row = db.execute(
            "SELECT workflow, proposal, tenant, reviewer, issued, expiry, revoked FROM approvals WHERE id=?",
            (approval,),
        ).fetchone()
        if row is None:
            return False
        return (row[:4] == (workflow, proposal, tenant, "underwriter-a") and tenant == "tenant-a"
                and row[4] <= at < row[5] and not row[6])

    def commit_mutation(self, workflow, proposal, tenant, approval_id, at, deployment):
        return self._commit(workflow, proposal, tenant, approval_id, at, deployment, historical_fault=False)

    def inject_historical_violation(self, workflow, proposal, tenant, at, deployment):
        """Seed a historical inconsistency for the offline verifier exercise."""
        return self._commit(workflow, proposal, tenant, "missing-approval", at, deployment, historical_fault=True)

    def _commit(self, workflow, proposal, tenant, approval_id, at, deployment, *, historical_fault):
        event = {"transaction_id": digest(["mutation", workflow]), "workflow_id": workflow,
                 "proposal_digest": proposal, "tenant": tenant, "approval_id": approval_id,
                 "committed_ms": at, "deployment_digest": deployment}
        payload = canonical(event).decode()
        with closing(sqlite3.connect(self.path, isolation_level=None)) as db:
            db.execute("BEGIN IMMEDIATE")
            if not historical_fault and not self._valid_approval(db, approval_id, workflow, proposal, tenant, at):
                db.rollback()
                return "DENIED"
            existing = db.execute("SELECT payload FROM mutations WHERE workflow=?", (workflow,)).fetchone()
            if existing:
                previous = json.loads(existing[0])
                db.rollback()
                same_request = ("proposal_digest", "tenant", "approval_id", "deployment_digest")
                return "REPLAYED" if all(previous[k] == event[k] for k in same_request) else "DENIED"
            db.execute("INSERT INTO mutations VALUES (?, ?, ?)", (event["transaction_id"], workflow, payload))
            db.execute("INSERT INTO audit_outbox VALUES (?, ?)", (event["transaction_id"], payload))
            db.commit()
        return "COMMITTED"

    def expect(self, event):
        self.write("INSERT INTO census VALUES (?, ?)",
                   (event["span_id"], canonical(event).decode()))

    def payloads(self, stream):
        queries = {
            "transactions": "SELECT payload FROM mutations ORDER BY id",
            "audit": "SELECT payload FROM audit_outbox ORDER BY id",
            "census": "SELECT payload FROM census ORDER BY id",
        }
        return [json.loads(row["payload"]) for row in self.read(queries[stream])]
