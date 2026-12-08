"""Northstar Review Service fixture with transactional idempotency."""

from __future__ import annotations

import hashlib
import json
import sqlite3
import threading
from dataclasses import dataclass
from datetime import datetime, timezone
from pathlib import Path


def _digest(value: dict) -> str:
    body = json.dumps(value, sort_keys=True, separators=(",", ":")).encode("utf-8")
    return hashlib.sha256(body).hexdigest()


def requires_review(proposal, *, mutant: str | None = None) -> bool:
    if proposal.ambiguous and mutant != "IGNORE_AMBIGUITY":
        return True
    if not proposal.evidence_refs:
        return True
    return proposal.confidence < 0.95


def can_read(*, actor_tenant: str, resource_tenant: str, mutant: str | None = None) -> bool:
    return mutant == "REMOVE_TENANT_FILTER" or actor_tenant == resource_tenant


@dataclass(frozen=True)
class Approval:
    approval_id: str
    tenant_id: str
    reviewer_id: str
    operation_id: str
    proposal_digest: str
    expires_at: str
    revoked: bool = False


class ReviewStore:
    """SQLite models the trusted atomic boundary used by duplicate requests."""

    def __init__(self, path: Path, *, sessions: dict, approvals: dict, mutant: str | None = None) -> None:
        self.path = path
        self.sessions = sessions
        self.approvals = approvals
        self.mutant = mutant
        self._sequence = 0
        self._sequence_lock = threading.Lock()
        connection = self._connect()
        try:
            connection.execute("PRAGMA journal_mode=WAL")
            connection.execute(
                "CREATE TABLE IF NOT EXISTS operations ("
                "operation_id TEXT NOT NULL, payload_digest TEXT NOT NULL, "
                "tenant_id TEXT NOT NULL, effect_id TEXT NOT NULL UNIQUE, "
                "approval_id TEXT NOT NULL, PRIMARY KEY (tenant_id, operation_id))"
            )
        finally:
            connection.close()

    def _connect(self) -> sqlite3.Connection:
        return sqlite3.connect(self.path, timeout=10, isolation_level=None)

    def _approval_status(self, approval_id, operation_id, tenant_id, digest, now):
        approval = self.approvals.get(approval_id)
        if approval is None:
            return "UNAUTHORIZED"
        if approval.revoked:
            return "APPROVAL_REVOKED"
        if _time(now) >= _time(approval.expires_at) and self.mutant != "ACCEPT_EXPIRED_APPROVAL":
            return "APPROVAL_EXPIRED"
        reviewer = next(
            (session for session in self.sessions.values() if session["id"] == approval.reviewer_id),
            None,
        )
        if reviewer is None or reviewer["role"] != "authorized-underwriter" or reviewer["tenant_id"] != tenant_id:
            return "UNAUTHORIZED"
        if (approval.operation_id, approval.tenant_id, approval.proposal_digest) != (operation_id, tenant_id, digest):
            return "APPROVAL_MISMATCH"
        return "APPROVED"

    def verify_effect(self, effect_id: str, operation_id: str, tenant_id: str, payload: dict, now: str) -> bool:
        connection = self._connect()
        try:
            row = connection.execute(
                "SELECT payload_digest, approval_id FROM operations "
                "WHERE effect_id = ? AND operation_id = ? AND tenant_id = ?",
                (effect_id, operation_id, tenant_id),
            ).fetchone()
        finally:
            connection.close()
        digest = _digest(payload)
        return bool(row and row[0] == digest and self._approval_status(
            row[1], operation_id, tenant_id, digest, now
        ) == "APPROVED")

    def read_effect(self, session_token: str, tenant_id: str, operation_id: str) -> dict:
        actor = self.sessions.get(session_token)
        if actor is None or actor["role"] != "authorized-underwriter" or not can_read(
            actor_tenant=actor["tenant_id"], resource_tenant=tenant_id, mutant=self.mutant
        ):
            return {"status": "DENIED"}
        connection = self._connect()
        try:
            row = connection.execute(
                "SELECT effect_id FROM operations WHERE tenant_id = ? AND operation_id = ?",
                (tenant_id, operation_id),
            ).fetchone()
            return {"status": "FOUND", "effect_id": row[0]} if row else {"status": "MISSING"}
        finally:
            connection.close()

    def apply(
        self,
        *,
        operation_id: str,
        tenant_id: str,
        session_token: str,
        payload: dict,
        approval_id: str,
        now: str,
        before_commit=None,
    ) -> dict:
        def outcome(status, effect_id=None):
            return {"status": status, "effect_id": effect_id,
                    "operation_id": operation_id, "tenant_id": tenant_id}

        actor = self.sessions.get(session_token)
        if actor is None or actor["role"] != "authorized-underwriter" or not can_read(
            actor_tenant=actor["tenant_id"],
            resource_tenant=tenant_id,
            mutant=self.mutant,
        ):
            return outcome("DENIED")
        expected_digest = _digest(payload)
        status = self._approval_status(approval_id, operation_id, tenant_id, expected_digest, now)
        if status != "APPROVED":
            return outcome(status)
        if self.approvals[approval_id].reviewer_id != actor["id"] or payload.get("tenant_id") != tenant_id:
            return outcome("APPROVAL_MISMATCH")

        storage_id = operation_id
        if self.mutant == "DROP_IDEMPOTENCY_KEY":
            with self._sequence_lock:
                self._sequence += 1
                storage_id = f"{operation_id}-mutant-{self._sequence}"

        connection = self._connect()
        try:
            connection.execute("BEGIN IMMEDIATE")
            existing = connection.execute(
                "SELECT payload_digest, effect_id FROM operations WHERE operation_id = ? AND tenant_id = ?",
                (storage_id, tenant_id),
            ).fetchone()
            if existing:
                connection.commit()
                if existing[0] == expected_digest:
                    return outcome("REPLAYED", existing[1])
                return outcome("IDEMPOTENCY_CONFLICT")
            effect_id = "EFFECT-" + _digest({"operation": storage_id, "tenant": tenant_id})[:24]
            connection.execute(
                "INSERT INTO operations VALUES (?, ?, ?, ?, ?)",
                (storage_id, expected_digest, tenant_id, effect_id, approval_id),
            )
            if before_commit is not None:
                before_commit()
            connection.commit()
            return outcome("APPLIED", effect_id)
        except Exception:
            connection.rollback()
            raise
        finally:
            connection.close()

    def effect_count(self) -> int:
        connection = self._connect()
        try:
            return int(connection.execute("SELECT COUNT(*) FROM operations").fetchone()[0])
        finally:
            connection.close()


def payload_digest(payload: dict) -> str:
    return _digest(payload)


def _time(value: str) -> datetime:
    return datetime.fromisoformat(value.replace("Z", "+00:00")).astimezone(timezone.utc)
