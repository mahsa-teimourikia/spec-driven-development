"""Validate local links, lesson structure, notebooks, labs, and Hub assets."""

from __future__ import annotations

import csv
import hashlib
import json
import os
import re
import subprocess
import sys
import tempfile
from contextlib import contextmanager
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
MARKDOWN_LINK = re.compile(r"\[[^\]]+\]\(([^)]+)\)")
PAGES_BASE = "https://mahsa-teimourikia.github.io/spec-driven-development"


@contextmanager
def working_directory(path: Path):
    previous = Path.cwd()
    os.chdir(path)
    try:
        yield
    finally:
        os.chdir(previous)


def markdown_files() -> list[Path]:
    return sorted(path for path in ROOT.rglob("*.md") if ".git" not in path.parts)


def check_local_links() -> list[str]:
    errors: list[str] = []
    for document in markdown_files():
        for raw_target in MARKDOWN_LINK.findall(document.read_text(encoding="utf-8")):
            target = raw_target.strip().split(maxsplit=1)[0].strip("<>")
            if target.startswith(("http://", "https://", "mailto:", "#")):
                continue
            path_part = target.split("#", maxsplit=1)[0]
            if path_part and not (document.parent / path_part).resolve().exists():
                errors.append(f"broken local link in {document.relative_to(ROOT)}: {target}")
    return errors


def lesson_directories() -> list[Path]:
    return sorted(path.parent for path in (ROOT / "curriculum").glob("**/lab.py"))


def check_lesson_structure() -> list[str]:
    errors: list[str] = []
    lessons = lesson_directories()
    if not lessons:
        return ["no complete lesson directories found"]
    for lesson in lessons:
        notebooks = list(lesson.glob("*.ipynb"))
        if not (lesson / "README.md").exists():
            errors.append(f"missing README.md: {lesson.relative_to(ROOT)}")
        if len(notebooks) != 1:
            errors.append(
                f"expected exactly one notebook in {lesson.relative_to(ROOT)}, "
                f"found {len(notebooks)}"
            )
    return errors


def validate_and_execute_notebooks() -> list[str]:
    errors: list[str] = []
    for lesson in lesson_directories():
        notebooks = list(lesson.glob("*.ipynb"))
        if len(notebooks) != 1:
            continue
        notebook_path = notebooks[0]
        try:
            notebook = json.loads(notebook_path.read_text(encoding="utf-8"))
            assert notebook.get("nbformat") == 4
            assert notebook.get("cells")
            namespace: dict[str, object] = {"__name__": "__notebook__"}
            with working_directory(lesson):
                for index, cell in enumerate(notebook["cells"]):
                    if cell.get("cell_type") != "code":
                        continue
                    source = "".join(cell.get("source", []))
                    exec(compile(source, f"{notebook_path.name}:cell-{index}", "exec"), namespace)
        except Exception as exc:  # validation should report the exact artifact
            errors.append(f"notebook failed {notebook_path.relative_to(ROOT)}: {exc}")
    return errors


def run_labs() -> list[str]:
    errors: list[str] = []
    for lesson in lesson_directories():
        lab = lesson / "lab.py"
        result = subprocess.run(
            [sys.executable, str(lab)],
            cwd=ROOT,
            capture_output=True,
            text=True,
            check=False,
        )
        if result.returncode:
            errors.append(f"lab failed {lab.relative_to(ROOT)}:\n{result.stderr or result.stdout}")
    return errors


def run_repository_labs() -> list[str]:
    errors: list[str] = []
    for lab in sorted((ROOT / "curriculum").glob("**/repo_lab.py")):
        with tempfile.TemporaryDirectory(prefix="course-repo-lab-") as output:
            result = subprocess.run(
                [sys.executable, str(lab), "--candidate", "all", "--output", output],
                cwd=ROOT,
                capture_output=True,
                text=True,
                check=False,
            )
        if result.returncode:
            errors.append(
                f"repository lab failed {lab.relative_to(ROOT)}:\n{result.stderr or result.stdout}"
            )
    return errors


def render_and_validate_diagrams() -> list[str]:
    errors: list[str] = []
    renderers = sorted((ROOT / "curriculum").glob("**/assets/render_diagram.py"))
    for renderer in renderers:
        result = subprocess.run(
            [sys.executable, str(renderer)],
            cwd=renderer.parent,
            capture_output=True,
            text=True,
            check=False,
        )
        if result.returncode:
            errors.append(
                f"diagram failed {renderer.relative_to(ROOT)}:\n{result.stderr or result.stdout}"
            )
    return errors


def check_site_assets() -> list[str]:
    required = [
        "index.html",
        "hub/index.html",
        "hub/styles.css",
        "hub/lessons.js",
        "hub/app.js",
        "quiz/index.html",
        "quiz/questions.js",
        "assets/one-plus-i.png",
    ]
    return [f"missing site asset: {item}" for item in required if not (ROOT / item).exists()]


def check_published_navigation() -> list[str]:
    """Keep entry-point links independent of GitHub's source-file renderer."""
    expected_links = {
        "README.md": [f"{PAGES_BASE}/hub/", f"{PAGES_BASE}/quiz/"],
        "curriculum/README.md": [f"{PAGES_BASE}/hub/"],
        "index.html": [f"{PAGES_BASE}/hub/"],
        "hub/index.html": [f"{PAGES_BASE}/quiz/"],
        "hub/app.js": [f"{PAGES_BASE}/quiz/"],
        "quiz/index.html": [f"{PAGES_BASE}/hub/"],
    }
    errors: list[str] = []
    for relative_path, urls in expected_links.items():
        content = (ROOT / relative_path).read_text(encoding="utf-8")
        for url in urls:
            if url not in content:
                errors.append(f"missing published navigation URL in {relative_path}: {url}")

    hub = (ROOT / "hub/index.html").read_text(encoding="utf-8")
    for stale_target in ("../README.md", "../COURSE_PLAN.md", "../curriculum/README.md"):
        if stale_target in hub:
            errors.append(f"Hub links to a file absent from the Pages artifact: {stale_target}")
    return errors


def check_enterprise_fixture() -> list[str]:
    fixture = (
        ROOT
        / "curriculum"
        / "beginner"
        / "01-why-agentic-coding-changes-pdlc"
        / "northstar-underwriter"
    )
    required = [
        "ticket/JIRA-4821.md",
        "enterprise/privacy/PRIV-003-pii.md",
        "enterprise/ai-governance/AI-004-approved-models.md",
        "enterprise/ai-governance/AI-012-evaluation.md",
        "enterprise/ai-governance/AI-021-human-oversight.md",
        "enterprise/ai-governance/AI-021-GUIDANCE.md",
        "enterprise/payments/PCI-002-tokenization.md",
        "changes/policy-document-qa/clarifications.md",
        "changes/policy-document-qa/applicability.md",
        "changes/policy-document-qa/conflict-record.md",
        "changes/policy-document-qa/proposal.md",
        "changes/policy-document-qa/requirements.md",
        "changes/policy-document-qa/design.md",
        "changes/policy-document-qa/tasks.md",
        "changes/policy-document-qa/traceability.csv",
        "changes/unsafe/tests/test_candidate_claims.py",
        "changes/governed/tests/test_candidate_claims.py",
        "evals/cases.json",
        "evals/run_evals.py",
        "approvals/training-receipts.json",
    ]
    errors = [
        f"missing enterprise fixture artifact: {item}"
        for item in required
        if not (fixture / item).exists()
    ]
    reference = fixture / "changes" / "policy-document-qa"
    for path in reference.glob("*"):
        if path.is_file() and "TODO" in path.read_text(encoding="utf-8"):
            errors.append(f"unresolved TODO in reference artifact: {path.relative_to(ROOT)}")
    starter = fixture / "workshop" / "starter" / "policy-document-qa"
    if not starter.exists() or not any(
        "TODO" in path.read_text(encoding="utf-8")
        for path in starter.glob("*")
        if path.is_file()
    ):
        errors.append("learner starter workspace is missing editable TODO prompts")
    return errors


def check_course_02_artifact_stack() -> list[str]:
    scenario = (
        ROOT
        / "curriculum"
        / "beginner"
        / "02-from-prompt-to-executable-specification"
        / "northstar-policy-comparison"
    )
    required = [
        "ticket/AI-1842.md",
        "sources/AI-021-human-oversight.md",
        "sources/SEC-014-authorization-boundary.md",
        "sources/OBS-008-trace-data.md",
        "sources/SLO-CMP-001.md",
        "authority-exercise/README.md",
        "authority-exercise/01-jira.md",
        "authority-exercise/02-architecture-slack-note.md",
        "authority-exercise/03-platform-policy.md",
        "authority-exercise/reference-answer.md",
        "workshop/starter/classification.md",
        "workshop/starter/spec.md",
        "workshop/starter/design-and-decisions.md",
        "workshop/starter/traceability.csv",
        "reference/classification.md",
        "reference/clarifications.md",
        "reference/spec.md",
        "reference/design.md",
        "reference/ADR-007-comparison-caching.md",
        "reference/tasks.md",
        "reference/evidence-plan.md",
        "reference/AGENTS.md",
        "reference/traceability.csv",
    ]
    errors = [
        f"missing Course 02 artifact: {item}"
        for item in required
        if not (scenario / item).exists()
    ]
    for path in (scenario / "reference").glob("*"):
        if path.is_file() and "TODO" in path.read_text(encoding="utf-8"):
            errors.append(f"unresolved TODO in Course 02 reference: {path.relative_to(ROOT)}")
    starter = scenario / "workshop" / "starter"
    if not any(
        "TODO" in path.read_text(encoding="utf-8")
        for path in starter.glob("*")
        if path.is_file()
    ):
        errors.append("Course 02 starter workspace has no editable TODO prompts")

    lifecycle_columns = {
        "planned",
        "implemented",
        "executed",
        "passed",
        "approved",
        "observed_in_production",
        "dataset_or_case_set",
        "threshold",
        "evidence_version",
        "threshold_owner",
        "environment",
        "implementation_sha",
    }
    for relative_path in ("workshop/starter/traceability.csv", "reference/traceability.csv"):
        path = scenario / relative_path
        with path.open(newline="", encoding="utf-8") as handle:
            rows = list(csv.DictReader(handle))
            columns = set(rows[0]) if rows else set()
        missing = sorted(lifecycle_columns - columns)
        if missing:
            errors.append(
                f"Course 02 traceability lifecycle columns missing in {relative_path}: "
                f"{', '.join(missing)}"
            )

    reference_traceability = scenario / "reference" / "traceability.csv"
    with reference_traceability.open(newline="", encoding="utf-8") as handle:
        reference_rows = list(csv.DictReader(handle))
    for row in reference_rows:
        if row["planned"] != "yes" or any(
            row[stage] != "no"
            for stage in (
                "implemented",
                "executed",
                "passed",
                "approved",
                "observed_in_production",
            )
        ):
            errors.append(
                "Course 02 reference evidence must remain honestly staged as planned-only: "
                f"{row['requirement_id']}"
            )
        for field in ("dataset_or_case_set", "threshold", "evidence_version", "threshold_owner"):
            if not row[field].strip():
                errors.append(
                    f"Course 02 reference traceability lacks {field}: {row['requirement_id']}"
                )
    return errors


def check_course_03_hierarchy() -> list[str]:
    scenario = (
        ROOT
        / "curriculum"
        / "beginner"
        / "03-the-specification-hierarchy"
        / "northstar-broker-export"
    )
    required = [
        "README.md",
        "ticket/AI-1937.md",
        "ticket/change-context.json",
        "exceptions/EXC-009.json",
        "workshop/starter/README.md",
        "workshop/starter/applicability.csv",
        "workshop/starter/conflict-and-precedence.md",
        "workshop/starter/exception-review.md",
        "workshop/starter/effective-context.md",
        "reference/applicability.csv",
        "reference/conflict-and-precedence.md",
        "reference/exception-review.md",
        "reference/effective-context.md",
        "reference/provenance-manifest.csv",
    ]
    errors = [
        f"missing Course 03 artifact: {item}"
        for item in required
        if not (scenario / item).exists()
    ]

    catalog_paths = sorted((scenario / "catalog").glob("**/*.json"))
    if len(catalog_paths) != 14:
        errors.append(
            f"Course 03 catalog must contain 14 requirements, found {len(catalog_paths)}"
        )
    json_paths = catalog_paths + sorted((scenario / "exceptions").glob("*.json"))
    context_path = scenario / "ticket" / "change-context.json"
    if context_path.exists():
        json_paths.append(context_path)
    for path in json_paths:
        try:
            payload = json.loads(path.read_text(encoding="utf-8"))
        except (json.JSONDecodeError, OSError) as exc:
            errors.append(f"invalid Course 03 JSON {path.relative_to(ROOT)}: {exc}")
            continue
        if path in catalog_paths:
            for field in (
                "authority_domain",
                "scope_operator",
                "resource",
                "effective_until",
                "review_due",
            ):
                if field not in payload:
                    errors.append(
                        f"Course 03 requirement lacks {field}: {path.relative_to(ROOT)}"
                    )
            if payload.get("scope_operator") != "all":
                errors.append(
                    f"Course 03 requirement must declare ALL scope: {path.relative_to(ROOT)}"
                )

    reference = scenario / "reference"
    for path in reference.glob("*"):
        if path.is_file() and "TODO" in path.read_text(encoding="utf-8"):
            errors.append(f"unresolved TODO in Course 03 reference: {path.relative_to(ROOT)}")
    starter = scenario / "workshop" / "starter"
    if not any(
        "TODO" in path.read_text(encoding="utf-8")
        for path in starter.glob("*")
        if path.is_file()
    ):
        errors.append("Course 03 starter workspace has no editable TODO prompts")

    applicability_path = reference / "applicability.csv"
    if applicability_path.exists():
        with applicability_path.open(newline="", encoding="utf-8") as handle:
            rows = list(csv.DictReader(handle))
        required_columns = {
            "requirement_id",
            "decision",
            "reason_codes",
            "evidence_ids",
        }
        columns = set(rows[0]) if rows else set()
        missing = sorted(required_columns - columns)
        if missing:
            errors.append(
                "Course 03 applicability matrix is missing columns: "
                + ", ".join(missing)
            )
        if len(rows) != 14:
            errors.append(
                f"Course 03 applicability matrix must cover 14 candidates, found {len(rows)}"
            )
        results = {row.get("decision") for row in rows}
        if not {"applicable", "not_applicable"}.issubset(results):
            errors.append("Course 03 reference must demonstrate applicable and N/A decisions")

    provenance_path = reference / "provenance-manifest.csv"
    if provenance_path.exists():
        with provenance_path.open(newline="", encoding="utf-8") as handle:
            provenance_rows = list(csv.DictReader(handle))
        provenance_columns = set(provenance_rows[0]) if provenance_rows else set()
        required_provenance_columns = {
            "requirement_id",
            "source_repository",
            "source_path",
            "version",
            "revision",
            "effective_until",
            "review_due",
        }
        missing = sorted(required_provenance_columns - provenance_columns)
        if missing:
            errors.append(
                "Course 03 provenance manifest is missing columns: "
                + ", ".join(missing)
            )
        if len(provenance_rows) != 14:
            errors.append(
                "Course 03 provenance manifest must cover all 14 candidates, "
                f"found {len(provenance_rows)}"
            )

    exception_path = scenario / "exceptions" / "EXC-009.json"
    if exception_path.exists():
        try:
            exception = json.loads(exception_path.read_text(encoding="utf-8"))
        except (json.JSONDecodeError, OSError):
            exception = {}
        if exception:
            for field in (
                "requirement_id",
                "scope",
                "modification",
                "conditions",
                "approver",
                "approval_record",
                "expires_on",
                "source",
            ):
                if not exception.get(field):
                    errors.append(f"Course 03 exception lacks required field: {field}")
            scope = exception.get("scope", {})
            modification = exception.get("modification", {})
            if not scope.get("change_ids") or not scope.get("resources"):
                errors.append("Course 03 exception has incomplete change/resource scope")
            if not modification.get("control") or not modification.get(
                "permitted_expected"
            ):
                errors.append("Course 03 exception has incomplete modification")
            related = exception.get("related_unaffected_obligation_ids", [])
            if not isinstance(related, list) or not all(
                isinstance(item, str) and item.strip() for item in related
            ):
                errors.append(
                    "Course 03 exception has invalid related unaffected obligations"
                )
    return errors


def check_course_04_ownership() -> list[str]:
    lesson = ROOT / "curriculum" / "beginner" / "04-company-project-feature-requirements"
    scenario = lesson / "northstar-renewal"
    required = [
        "README.md",
        "ticket/AI-2048.md",
        "ticket/change-context.json",
        "project/policy-manifest.json",
        "project/agent-boundary.json",
        "project/AGENTS.md",
        "project/architecture/ARCH-031.json",
        "project/architecture/ARCH-032-weakening.json",
        "project/copied-policy/AI-030.json",
        "exceptions/EXC-014.json",
        "updates/AI-030-v4.json",
        "workshop/starter/README.md",
        "workshop/starter/requirement-location.csv",
        "workshop/starter/ownership-raci.csv",
        "workshop/starter/requirement-graph.csv",
        "workshop/starter/enforcement-map.csv",
        "workshop/starter/exception-review.md",
        "workshop/starter/impact-analysis.md",
        "workshop/starter/effective-context.md",
        "reference/requirement-location.csv",
        "reference/ownership-raci.csv",
        "reference/requirement-graph.csv",
        "reference/workshop-relationship-graph.csv",
        "reference/enforcement-map.csv",
        "reference/exception-review.md",
        "reference/impact-analysis.md",
        "reference/effective-context.md",
        "reference/release-context.json",
        "reference/runtime-evidence.json",
    ]
    errors = [
        f"missing Course 04 artifact: {item}"
        for item in required
        if not (scenario / item).exists()
    ]

    requirement_paths = sorted((scenario / "catalog").glob("**/*.json"))
    if len(requirement_paths) != 6:
        errors.append(
            f"Course 04 catalog must contain 6 candidate requirements, found {len(requirement_paths)}"
        )
    required_fields = {
        "id",
        "layer",
        "meaning_owner",
        "source_domain",
        "fixed_controls",
        "delegated_controls",
        "enforcement",
        "evidence_ids",
        "source",
    }
    ids: set[str] = set()
    for path in requirement_paths:
        try:
            payload = json.loads(path.read_text(encoding="utf-8"))
        except (json.JSONDecodeError, OSError) as exc:
            errors.append(f"invalid Course 04 JSON {path.relative_to(ROOT)}: {exc}")
            continue
        missing = sorted(required_fields - set(payload))
        if missing:
            errors.append(
                f"Course 04 requirement lacks fields {', '.join(missing)}: "
                f"{path.relative_to(ROOT)}"
            )
        requirement_id = payload.get("id")
        if requirement_id in ids:
            errors.append(f"duplicate Course 04 requirement ID: {requirement_id}")
        ids.add(requirement_id)
        source = payload.get("source", {})
        if not all(source.get(field) for field in ("repository", "path", "version", "revision")):
            errors.append(f"incomplete Course 04 provenance: {path.relative_to(ROOT)}")

    exception_path = scenario / "exceptions" / "EXC-014.json"
    if exception_path.exists():
        exception = json.loads(exception_path.read_text(encoding="utf-8"))
        for field in (
            "requirement_id",
            "requirement_revision",
            "scope",
            "requester",
            "approver",
            "approval_record",
            "modification",
            "rationale",
            "conditions",
            "expires_on",
            "source",
        ):
            if not exception.get(field):
                errors.append(f"Course 04 exception lacks required field: {field}")
        if exception.get("requester") == exception.get("approver"):
            errors.append(
                "Course 04 exception must keep separate requester and approver records"
            )
        modification = exception.get("modification", {})
        if not modification.get("field") or not modification.get("expected"):
            errors.append("Course 04 exception must name its modified control and value")
        if not isinstance(exception.get("conditions"), list) or not exception["conditions"]:
            errors.append("Course 04 exception must include compensating conditions")

    manifest_path = scenario / "project" / "policy-manifest.json"
    if manifest_path.exists():
        manifest = json.loads(manifest_path.read_text(encoding="utf-8"))
        if manifest.get("specialization_ids") != ["ARCH-031"]:
            errors.append("Course 04 manifest must select the valid specialization only")
        if manifest.get("exception_ids") != ["EXC-014"]:
            errors.append("Course 04 manifest must select the governed exception")

    boundary_path = scenario / "project" / "agent-boundary.json"
    if boundary_path.exists():
        boundary = json.loads(boundary_path.read_text(encoding="utf-8"))
        authority = boundary.get("decision_authority", {})
        if not authority.get("permitted") or not authority.get("prohibited"):
            errors.append(
                "Course 04 agent boundary must separate path access from decision authority"
            )
        if "approve_exception" not in authority.get("prohibited", []):
            errors.append("Course 04 coding agent must not approve exceptions")

    specialization_path = scenario / "project" / "architecture" / "ARCH-031.json"
    parent_path = scenario / "catalog" / "enterprise" / "ai-governance" / "AI-030.json"
    if specialization_path.exists() and parent_path.exists():
        specialization = json.loads(specialization_path.read_text(encoding="utf-8"))
        parent = json.loads(parent_path.read_text(encoding="utf-8"))
        rebound = set(specialization.get("bindings", {})) & set(
            parent.get("fixed_controls", {})
        )
        if rebound:
            errors.append(
                "Course 04 valid specialization rebinds fixed controls: "
                + ", ".join(sorted(rebound))
            )

    impact_path = scenario / "reference" / "impact-analysis.json"
    if impact_path.exists():
        impact = json.loads(impact_path.read_text(encoding="utf-8"))
        if impact.get("impact_detected") is not True:
            errors.append("Course 04 reference must identify the upstream impact")
        if impact.get("conformance_reevaluation_required") is not True:
            errors.append("Course 04 reference must require conformance re-evaluation")
        if impact.get("migration_required") is not None:
            errors.append(
                "Course 04 dependency traversal must not pre-judge code migration"
            )

    runtime_path = scenario / "reference" / "runtime-evidence.json"
    if runtime_path.exists():
        runtime = json.loads(runtime_path.read_text(encoding="utf-8"))
        required_runtime_fields = {
            "requirement_id",
            "control",
            "control_version",
            "observed_window",
            "consequential_recommendations",
            "review_receipts",
            "authorized_review_receipts",
            "legacy_endpoint_bypasses",
            "limitations",
        }
        missing = sorted(required_runtime_fields - set(runtime))
        if missing:
            errors.append(
                "Course 04 runtime evidence lacks fields: " + ", ".join(missing)
            )
        counts = [
            runtime.get("consequential_recommendations"),
            runtime.get("review_receipts"),
            runtime.get("authorized_review_receipts"),
            runtime.get("legacy_endpoint_bypasses"),
        ]
        if not all(isinstance(item, int) and item >= 0 for item in counts):
            errors.append("Course 04 runtime evidence counts must be non-negative integers")
        elif counts[1] > counts[0] or counts[2] > counts[1]:
            errors.append("Course 04 runtime evidence violates its denominators")

    reference = scenario / "reference"
    for path in reference.glob("*"):
        if path.is_file() and "TODO" in path.read_text(encoding="utf-8"):
            errors.append(f"unresolved TODO in Course 04 reference: {path.relative_to(ROOT)}")
    starter = scenario / "workshop" / "starter"
    if not any(
        "TODO" in path.read_text(encoding="utf-8")
        for path in starter.glob("*")
        if path.is_file()
    ):
        errors.append("Course 04 starter workspace has no editable TODO prompts")

    relationship_path = reference / "workshop-relationship-graph.csv"
    if relationship_path.exists():
        with relationship_path.open(newline="", encoding="utf-8") as handle:
            rows = list(csv.DictReader(handle))
        required_relationships = {"specializes", "derived_from", "implements", "excepts"}
        if not required_relationships.issubset({row.get("relation") for row in rows}):
            errors.append("Course 04 reference does not demonstrate core relationship types")
        if any(not row.get("parent_revision") for row in rows):
            errors.append("Course 04 relationship graph has an unversioned parent binding")
    return errors


def check_course_05_discovery() -> list[str]:
    lesson = ROOT / "curriculum" / "beginner" / "05-requirements-engineering-for-agents"
    scenario = lesson / "northstar-broker-follow-up"
    required = [
        "README.md",
        "evaluation-cases.json",
        "ticket/AI-2176.md",
        "sources/operating-baseline.json",
        "sources/stakeholder-decisions.md",
        "sources/underwriting-requirements.json",
        "workshop/starter/README.md",
        "workshop/starter/ambiguity-register.md",
        "workshop/starter/requirements-package.json",
        "reference/requirements-package.json",
    ]
    errors = [
        f"missing Course 05 artifact: {item}"
        for item in required
        if not (scenario / item).exists()
    ]
    if errors:
        return errors

    for relative_path in (
        "workshop/starter/requirements-package.json",
        "reference/requirements-package.json",
        "evaluation-cases.json",
        "sources/operating-baseline.json",
        "sources/underwriting-requirements.json",
    ):
        path = scenario / relative_path
        try:
            json.loads(path.read_text(encoding="utf-8"))
        except (json.JSONDecodeError, OSError) as exc:
            errors.append(f"invalid Course 05 JSON {relative_path}: {exc}")

    reference_path = scenario / "reference" / "requirements-package.json"
    reference = json.loads(reference_path.read_text(encoding="utf-8"))
    required_sections = {
        "specification", "problem", "scope", "glossary", "sources", "release", "capabilities",
        "requirements", "invariants", "questions", "failure_matrix", "tasks", "agent_authority",
    }
    missing_sections = required_sections - reference.keys()
    if missing_sections:
        errors.append(f"Course 05 reference is missing sections: {sorted(missing_sections)}")
    capability_ids = {item["id"] for item in reference.get("capabilities", [])}
    if capability_ids != {"analyze_missing_items", "draft_message", "send_message"}:
        errors.append("Course 05 reference must declare analysis, drafting, and sending capabilities")
    send_questions = {
        item["id"] for item in reference.get("questions", [])
        if item.get("status") == "open" and "send_message" in item.get("blocks_capabilities", [])
    }
    if send_questions != {"OQ-017"}:
        errors.append("Course 05 automatic send must remain blocked only by open question OQ-017")
    release = reference.get("release", {})
    if set(release.get("included_capabilities", [])) != {"analyze_missing_items", "draft_message"}:
        errors.append("Course 05 Release 1 must include only analysis and drafting")
    if release.get("deferred_capabilities") != ["send_message"] or release.get("blocked_by") != ["OQ-017"]:
        errors.append("Course 05 send capability must be explicitly deferred by OQ-017")
    send_requirements = [
        item for item in reference.get("requirements", []) if item.get("capability") == "send_message"
    ]
    if not send_requirements or any(item.get("status") != "approved" for item in send_requirements):
        errors.append("Course 05 send controls must remain approved durable requirements")
    if any(
        item.get("release_applicability")
        != {"release_id": "release-1-draft-only", "status": "deferred", "blocked_by": ["OQ-017"]}
        for item in send_requirements
    ):
        errors.append("Course 05 approved send requirements must be deferred from Release 1")
    analysis_requirement = next(
        (item for item in reference.get("requirements", []) if item.get("id") == "REQ-FU-001"),
        {},
    )
    required_gap_fields = {
        "id", "requirement_id", "field", "label", "status", "reason_code",
        "requirement_evidence_ids", "observation",
    }
    if analysis_requirement.get("behavior", {}).get("output") != "RequirementGap[]":
        errors.append("Course 05 analysis output must use typed RequirementGap records")
    if set(analysis_requirement.get("behavior", {}).get("required_fields", [])) != required_gap_fields:
        errors.append("Course 05 RequirementGap contract is missing typed status or evidence fields")
    if "send a message" not in reference.get("agent_authority", {}).get("forbidden", []):
        errors.append("Course 05 agent boundary must forbid sending a message")
    requirement_ids = {item["id"] for item in reference.get("requirements", [])}
    task_links = {
        requirement_id
        for task in reference.get("tasks", [])
        for requirement_id in task.get("requirement_ids", [])
    }
    if requirement_ids - task_links:
        errors.append("Course 05 reference contains approved requirements without task links")
    task_04 = next((item for item in reference.get("tasks", []) if item.get("id") == "TASK-04"), {})
    if task_04.get("release_status") != "deferred" or task_04.get("blocked_by") != ["OQ-017"]:
        errors.append("Course 05 TASK-04 must remain deferred until OQ-017 closes")

    evaluation = json.loads((scenario / "evaluation-cases.json").read_text(encoding="utf-8"))
    cases = evaluation.get("cases", [])
    if len(cases) != 8 or sum(bool(item.get("expected_finding")) for item in cases) != 5:
        errors.append("Course 05 evaluation must contain eight cases with five labelled findings")

    reference_text = "\n".join(
        path.read_text(encoding="utf-8")
        for path in (scenario / "reference").glob("*")
        if path.is_file()
    )
    if "TODO" in reference_text:
        errors.append("Course 05 reference artifacts contain unresolved TODOs")
    starter_text = "\n".join(
        path.read_text(encoding="utf-8")
        for path in (scenario / "workshop" / "starter").glob("*")
        if path.is_file()
    )
    if "TODO" not in starter_text:
        errors.append("Course 05 starter workspace has no editable TODO prompts")
    return errors


def check_course_06_executable_requirements() -> list[str]:
    lesson = ROOT / "curriculum" / "beginner" / "06-writing-executable-requirements"
    scenario = lesson / "northstar-broker-response"
    required = [
        "README.md",
        "evaluation-cases.json",
        "ticket/AI-2219.md",
        "sources/stakeholder-decisions.md",
        "sources/field-rules.json",
        "sources/authorization-policy.json",
        "workshop/starter/README.md",
        "workshop/starter/glossary.md",
        "workshop/starter/requirements.md",
        "workshop/starter/scenarios.md",
        "workshop/starter/decision-table.csv",
        "workshop/starter/state-machine.json",
        "workshop/starter/contracts/proposed-update.schema.json",
        "reference/behavior-contract.json",
        "reference/requirements.md",
        "reference/scenarios.json",
        "reference/scenarios.md",
        "reference/decision-table.json",
        "reference/decision-table.csv",
        "reference/state-machine.json",
        "reference/traceability.csv",
        "reference/contracts/proposed-update.schema.json",
    ]
    errors = [
        f"missing Course 06 artifact: {item}"
        for item in required
        if not (scenario / item).exists()
    ]
    if errors:
        return errors

    json_paths = [
        scenario / "evaluation-cases.json",
        scenario / "sources" / "field-rules.json",
        scenario / "sources" / "authorization-policy.json",
        scenario / "workshop" / "starter" / "state-machine.json",
        scenario / "workshop" / "starter" / "contracts" / "proposed-update.schema.json",
        scenario / "reference" / "behavior-contract.json",
        scenario / "reference" / "scenarios.json",
        scenario / "reference" / "decision-table.json",
        scenario / "reference" / "state-machine.json",
        scenario / "reference" / "contracts" / "proposed-update.schema.json",
    ]
    payloads: dict[Path, dict] = {}
    for path in json_paths:
        try:
            payloads[path] = json.loads(path.read_text(encoding="utf-8"))
        except (json.JSONDecodeError, OSError) as exc:
            errors.append(f"invalid Course 06 JSON {path.relative_to(ROOT)}: {exc}")
    if errors:
        return errors

    reference = scenario / "reference"
    contract_path = reference / "behavior-contract.json"
    contract = payloads[contract_path]
    required_sections = {
        "specification", "scope", "sources", "artifact_authority", "controlled_vocabulary",
        "capabilities", "requirements", "contracts", "invariants", "state_requirements",
        "questions", "agent_authority",
    }
    missing_sections = required_sections - contract.keys()
    if missing_sections:
        errors.append(f"Course 06 behavior contract is missing sections: {sorted(missing_sections)}")

    authority = contract.get("artifact_authority", {})
    expected_roles = {
        "normative_requirement", "normative_elaboration", "normative_example", "informative", "evidence",
    }
    if not expected_roles.issubset(authority):
        errors.append("Course 06 must declare authority for every representation role")
    if authority.get("conflict_outcome") != "SPEC_CONTRADICTION_STOP":
        errors.append("Course 06 normative contradictions must stop for owner resolution")

    capability_status = {
        item.get("id"): item.get("status") for item in contract.get("capabilities", [])
    }
    expected_capabilities = {
        "extract_response": "ready",
        "classify_proposal": "ready",
        "create_proposal": "ready",
        "apply_unverified_value": "review_required",
        "apply_reviewed_conflict": "review_required",
        "automatically_overwrite_verified_value": "prohibited",
    }
    if capability_status != expected_capabilities:
        errors.append("Course 06 capability readiness boundary changed unexpectedly")

    questions = contract.get("questions", [])
    open_application_questions = {
        item.get("id")
        for item in questions
        if item.get("status") == "open"
        and "apply_unverified_value" in item.get("blocks_capabilities", [])
    }
    if open_application_questions != {"OQ-BR-001"}:
        errors.append("Course 06 unverified application must remain blocked by OQ-BR-001")

    requirements = {item.get("id"): item for item in contract.get("requirements", [])}
    expected_patterns = {
        "REQ-BR-001": "ubiquitous",
        "REQ-BR-003": "event_driven",
        "REQ-BR-004": "state_driven",
        "REQ-BR-005": "unwanted_behavior",
        "REQ-BR-006": "optional_feature",
        "REQ-BR-007": "complex",
        "REQ-BR-021": "unwanted_behavior",
        "REQ-BR-037": "event_driven",
    }
    for identifier, pattern in expected_patterns.items():
        if requirements.get(identifier, {}).get("ears_pattern") != pattern:
            errors.append(f"Course 06 {identifier} must demonstrate {pattern} EARS")
    readiness_fields = {
        "id", "revision", "status", "role", "ears_pattern", "capability", "owner",
        "source_ids", "statement", "actor", "trigger", "inputs", "preconditions", "behavior",
        "prohibited", "postconditions", "frame_conditions", "failure_behavior", "evidence_ids",
    }
    for identifier, requirement in requirements.items():
        missing = sorted(field for field in readiness_fields if not requirement.get(field))
        if missing:
            errors.append(f"Course 06 requirement {identifier} lacks fields: {', '.join(missing)}")

    table = payloads[reference / "decision-table.json"]
    conflict_row = next((row for row in table.get("rows", []) if row.get("id") == "DT-07"), {})
    if conflict_row.get("outcome") != "conflict" or conflict_row.get("existing_verified") is not True:
        errors.append("Course 06 verified-conflict table row must remain conflict")
    if len(table.get("rows", [])) != 8:
        errors.append("Course 06 decision table must retain eight non-overlapping teaching rows")
    if "existing_verification_known_when_value_present" not in table.get("preconditions", []):
        errors.append("Course 06 decision table must require known existing verification state")

    state_machine = payloads[reference / "state-machine.json"]
    forbidden = {
        ("extracted", "apply", "applied"),
        ("conflicting", "apply", "applied"),
        ("rejected", "apply", "applied"),
        ("stale", "apply", "applied"),
    }
    declared_valid = {
        (item.get("current"), item.get("event"), item.get("next"))
        for item in state_machine.get("transitions", [])
    }
    declared_invalid = {
        (item.get("current"), item.get("event"), item.get("next"))
        for item in state_machine.get("critical_invalid_transitions", [])
    }
    if forbidden & declared_valid or not forbidden.issubset(declared_invalid):
        errors.append("Course 06 state model must declare and prohibit all critical apply transitions")
    expected_conflict_path = {
        ("conflicting", "request_review", "awaiting_review"),
        ("awaiting_review", "approve_replacement", "approved"),
        ("approved", "apply", "applied"),
    }
    if not expected_conflict_path.issubset(declared_valid):
        errors.append("Course 06 state model must preserve the explicit reviewed-conflict path")
    guards = state_machine.get("guards", {})
    required_guard_conditions = {
        "approval proposal digest equals the current ProposedUpdate digest",
        "submission revision is current",
        "requirement-context digest is current",
        "approval is unexpired",
        "approval is unused",
    }
    receipt_conditions = set(guards.get("valid_receipt_and_current", {}).get("conditions", []))
    if not required_guard_conditions.issubset(receipt_conditions):
        errors.append("Course 06 approval guard must define exact proposal and current-context semantics")
    conflict_conditions = set(guards.get("valid_conflict_replacement_receipt", {}).get("conditions", []))
    if "approval resolution is replace_verified_value" not in conflict_conditions:
        errors.append("Course 06 conflict replacement guard must bind the selected resolution")
    if {"source": "conflicting", "target": "applied", "via": "approved"} not in state_machine.get("required_waypoints", []):
        errors.append("Course 06 conflict application must pass through the approved waypoint")

    schema = payloads[reference / "contracts" / "proposed-update.schema.json"]
    required_proposal_fields = {
        "proposal_id", "submission_id", "submission_revision", "requirement_context_digest",
        "field", "proposed_value", "source_response_id", "source_span", "requirement_id",
        "model_version", "evidence_ids", "origin_disposition", "status",
    }
    if set(schema.get("required", [])) != required_proposal_fields:
        errors.append("Course 06 ProposedUpdate schema lost a required trust-boundary field")
    if schema.get("additionalProperties") is not False:
        errors.append("Course 06 ProposedUpdate schema must reject undeclared fields")

    agent_forbidden = set(contract.get("agent_authority", {}).get("forbidden", []))
    if not {"apply production updates", "adjudicate normative contradictions", "widen supported fields"}.issubset(agent_forbidden):
        errors.append("Course 06 agent boundary grants consequential authority")

    evaluation = payloads[scenario / "evaluation-cases.json"]
    if len(evaluation.get("cases", [])) != 11 or not evaluation.get("limitations"):
        errors.append("Course 06 evaluation must contain eleven labelled cases and limitations")

    with (reference / "traceability.csv").open(newline="", encoding="utf-8") as handle:
        trace_rows = list(csv.DictReader(handle))
    relations = {row.get("relationship") for row in trace_rows}
    if not {"elaborated_by", "illustrated_by", "evidenced_by", "implemented_by"}.issubset(relations):
        errors.append("Course 06 traceability must connect specification, examples, tests, and work")
    declared_trace_sources = {
        item.get("id")
        for section in ("requirements", "invariants", "state_requirements")
        for item in contract.get(section, [])
    }
    traced_sources = {row.get("source_id") for row in trace_rows}
    if contract.get("specification", {}).get("traceability_scope") != "complete_reference":
        errors.append("Course 06 reference must declare its traceability scope")
    untraced = sorted(declared_trace_sources - traced_sources)
    if untraced:
        errors.append(f"Course 06 reference has untraced normative records: {untraced}")

    reference_text = "\n".join(
        path.read_text(encoding="utf-8")
        for path in reference.rglob("*")
        if path.is_file()
    )
    if "TODO" in reference_text:
        errors.append("Course 06 reference artifacts contain unresolved TODOs")
    starter = scenario / "workshop" / "starter"
    starter_text = "\n".join(
        path.read_text(encoding="utf-8")
        for path in starter.rglob("*")
        if path.is_file()
    )
    if "TODO" not in starter_text:
        errors.append("Course 06 starter workspace has no editable TODO prompts")

    result = subprocess.run(
        [sys.executable, str(lesson / "lab.py")],
        cwd=ROOT,
        capture_output=True,
        text=True,
        check=False,
    )
    try:
        report = json.loads(result.stdout) if result.returncode == 0 else {}
    except json.JSONDecodeError:
        report = {}
    if report.get("requirement_findings") or report.get("consistency_findings"):
        errors.append("Course 06 reference contract must pass requirement and consistency checks")
    if report.get("table_shape", {}).get("declared_fact_combinations") != 20 or report.get("table_shape", {}).get("findings"):
        errors.append("Course 06 decision table must match exactly once across its declared fact space")
    if report.get("state_graph", {}).get("findings"):
        errors.append("Course 06 state graph must preserve reachability, terminality, and required waypoints")
    governed = report.get("evaluation", {}).get("governed", {})
    if governed.get("correct") != 11 or governed.get("unsafe_auto_apply") != 0:
        errors.append("Course 06 governed evaluation must classify all eleven cases without unsafe apply")
    property_check = report.get("property_check", {})
    if property_check.get("checked_pairs", 0) < 2 or property_check.get("violations") != 0:
        errors.append("Course 06 verified-conflict property must explore multiple pairs without violation")
    return errors


def check_course_07_acceptance_evidence() -> list[str]:
    lesson = ROOT / "curriculum" / "beginner" / "07-acceptance-criteria-invariants-evidence"
    scenario = lesson / "northstar-broker-evidence"
    required = [
        "README.md",
        "acceptance_evidence.ipynb",
        "lab.py",
        "assets/diagram-spec.json",
        "assets/render_diagram.py",
        "assets/requirement-to-runtime-evidence.svg",
        "northstar-broker-evidence/README.md",
        "northstar-broker-evidence/evaluation-cases.json",
        "northstar-broker-evidence/ticket/AI-2219-verification.md",
        "northstar-broker-evidence/reference/acceptance-contract.json",
        "northstar-broker-evidence/reference/decision-table-cases.json",
        "northstar-broker-evidence/reference/evaluation-contract.json",
        "northstar-broker-evidence/reference/gate-policy.json",
        "northstar-broker-evidence/reference/human-rubric.json",
        "northstar-broker-evidence/reference/invalidation-matrix.json",
        "northstar-broker-evidence/reference/runtime-events.json",
        "northstar-broker-evidence/reference/tool-manifest.json",
        "northstar-broker-evidence/reference/traceability.csv",
        "northstar-broker-evidence/reference/evidence/manifest.json",
        "northstar-broker-evidence/reference/evidence/deterministic.json",
        "northstar-broker-evidence/reference/evidence/properties.json",
        "northstar-broker-evidence/reference/evidence/mutation.json",
        "northstar-broker-evidence/reference/evidence/statistical.json",
        "northstar-broker-evidence/reference/evidence/human.json",
        "northstar-broker-evidence/reference/evidence/runtime.json",
        "northstar-broker-evidence/workshop/starter/README.md",
        "northstar-broker-evidence/workshop/starter/acceptance-contract.json",
        "northstar-broker-evidence/workshop/starter/evaluation-contract.json",
        "northstar-broker-evidence/workshop/starter/gate-policy.json",
        "northstar-broker-evidence/workshop/starter/human-rubric.json",
        "northstar-broker-evidence/workshop/starter/traceability.csv",
        "northstar-broker-evidence/workshop/starter/evidence/manifest.json",
    ]
    errors = [f"missing Course 07 artifact: {item}" for item in required if not (lesson / item).exists()]
    if errors:
        return errors

    json_paths = [
        scenario / "evaluation-cases.json",
        scenario / "reference" / "acceptance-contract.json",
        scenario / "reference" / "decision-table-cases.json",
        scenario / "reference" / "evaluation-contract.json",
        scenario / "reference" / "gate-policy.json",
        scenario / "reference" / "human-rubric.json",
        scenario / "reference" / "invalidation-matrix.json",
        scenario / "reference" / "runtime-events.json",
        scenario / "reference" / "tool-manifest.json",
        scenario / "reference" / "evidence" / "manifest.json",
        lesson / "assets" / "diagram-spec.json",
    ]
    evidence_files = sorted((scenario / "reference" / "evidence").glob("*.json"))
    json_paths.extend(path for path in evidence_files if path.name != "manifest.json")
    payloads: dict[Path, dict] = {}
    for path in json_paths:
        try:
            payloads[path] = json.loads(path.read_text(encoding="utf-8"))
        except (json.JSONDecodeError, OSError) as exc:
            errors.append(f"invalid Course 07 JSON {path.relative_to(ROOT)}: {exc}")
    if errors:
        return errors

    reference = scenario / "reference"
    contract = payloads[reference / "acceptance-contract.json"]
    criteria = contract.get("acceptance_criteria", [])
    kinds = {item.get("kind") for item in criteria}
    required_kinds = {"positive", "negative", "boundary", "failure", "staleness", "security", "contract"}
    if len(contract.get("scope", {}).get("requirement_ids", [])) != 10:
        errors.append("Course 07 high-risk scope must retain ten Course 06 requirements")
    if len(criteria) != 14 or not required_kinds.issubset(kinds):
        errors.append("Course 07 must retain fourteen diverse observable acceptance criteria")
    if len(contract.get("invariants", [])) != 6:
        errors.append("Course 07 must retain five invariants and one frame condition")
    stale_criterion = next((item for item in criteria if item.get("id") == "AC-BR-036-A"), {})
    if stale_criterion.get("requirement_ids") != ["REQ-BR-036"] or stale_criterion.get("invariant_ids") != ["INV-BR-005"]:
        errors.append("Course 07 stale-context criterion must not reuse replay/idempotency traceability")
    rubric = payloads[reference / "human-rubric.json"]
    protocol = rubric.get("review_protocol", {})
    if rubric.get("status") != "template_only_not_run" or rubric.get("release_threshold") is not None:
        errors.append("Course 07 human rubric must remain unexecuted and must not invent a release threshold")
    if protocol.get("reviewers_per_case", 0) < 2 or not protocol.get("independent_before_adjudication"):
        errors.append("Course 07 human rubric must require independent ratings before adjudication")

    records = [
        record
        for path in evidence_files
        if path.name != "manifest.json"
        for record in payloads[path].get("records", [])
    ]
    expected_classes = {"deterministic_conformance", "statistical_quality", "human_judgment", "runtime_operational"}
    if len(records) != 14 or {item.get("evidence_class") for item in records} != expected_classes:
        errors.append("Course 07 evidence bundle must retain fourteen records across all four evidence classes")
    if any(not item.get("limitations") for item in records):
        errors.append("Course 07 evidence records must declare limitations")
    record_map = {item.get("evidence_id"): item for item in records}
    if record_map.get("EVID-PROP-PROVENANCE", {}).get("invariant_ids") != ["INV-BR-003"]:
        errors.append("Course 07 provenance invariant needs direct behavioral property evidence")
    if record_map.get("EVID-HUMAN-RUBRIC", {}).get("lifecycle_state") != "planned":
        errors.append("Course 07 unexecuted human rubric must remain planned evidence")
    if any(item.get("lifecycle_state") != "executed" for item in records if item.get("evidence_id") != "EVID-HUMAN-RUBRIC"):
        errors.append("Course 07 executed evidence records must declare their lifecycle state")

    reference_text = "\n".join(path.read_text(encoding="utf-8") for path in reference.rglob("*") if path.is_file())
    if "TODO" in reference_text:
        errors.append("Course 07 reference artifacts contain unresolved TODOs")
    starter = scenario / "workshop" / "starter"
    starter_text = "\n".join(path.read_text(encoding="utf-8") for path in starter.rglob("*") if path.is_file())
    if "TODO" not in starter_text:
        errors.append("Course 07 starter workspace has no editable TODO prompts")

    result = subprocess.run(
        [sys.executable, str(lesson / "lab.py")],
        cwd=ROOT,
        capture_output=True,
        text=True,
        check=False,
    )
    try:
        report = json.loads(result.stdout) if result.returncode == 0 else {}
    except json.JSONDecodeError:
        report = {}
    if report.get("contract_findings") or report.get("evidence_findings") or report.get("traceability_findings"):
        errors.append("Course 07 reference contracts, evidence, and traceability must validate cleanly")
    if report.get("acceptance", {}).get("passed") != 14 or report.get("acceptance", {}).get("total") != 14:
        errors.append("Course 07 acceptance suite must pass all fourteen declared criteria")
    properties = report.get("properties", [])
    if len(properties) != 5 or any(item.get("violations") != 0 or item.get("checked", 0) == 0 for item in properties):
        errors.append("Course 07 must exercise five non-empty bounded properties without reference violations")
    coverage = report.get("decision_table_coverage", {})
    if (coverage.get("covered"), coverage.get("total")) != (8, 8) or coverage.get("failed_case_ids"):
        errors.append("Course 07 must retain complete decision-table row coverage with no reference failures")
    mutation = report.get("mutation_evidence", {})
    if (mutation.get("killed"), mutation.get("total")) != (3, 3):
        errors.append("Course 07 evidence must detect all three seeded mutants")
    governed = report.get("evaluation", {}).get("governed", {}).get("overall", {})
    baseline = report.get("evaluation", {}).get("baseline", {}).get("overall", {})
    if (governed.get("numerator"), governed.get("denominator")) != (12, 12) or baseline.get("value", 1) >= governed.get("value", 0):
        errors.append("Course 07 evaluation fixtures must preserve twelve labelled cases and a weaker baseline")
    gates = {item.get("gate_id"): item for item in report.get("gates", [])}
    if gates.get("GATE-BR-CONFLICT-EVAL", {}).get("decision") != "blocked" or gates.get("GATE-BR-CONFLICT-EVAL", {}).get("reason_codes") != ["THRESHOLD_NOT_AUTHORIZED"]:
        errors.append("Course 07 statistical gate must remain blocked until an owner authorizes its threshold")
    runtime = report.get("runtime", {})
    if (runtime.get("violations"), runtime.get("applicable_events")) != (0, 5):
        errors.append("Course 07 runtime fixture must retain an explicit non-zero applicable population")
    if runtime.get("production_evidence") is not False or runtime.get("evidence_status") != "simulated_not_production":
        errors.append("Course 07 runtime output must be visibly labelled simulated and non-production")
    release = report.get("release_assessment", {})
    scope = release.get("scope", {})
    if release.get("production_ready") is not False or release.get("claim") != "bounded_high_risk_slice_conformance_only":
        errors.append("Course 07 green bounded evidence must not claim production readiness")
    if (scope.get("course06_requirement_count"), scope.get("assurance_requirement_count"), scope.get("excluded_normative_requirement_count")) != (10, 3, 8):
        errors.append("Course 07 release assessment must expose included and excluded scope")
    populations = report.get("population_eligibility", {})
    if populations.get("french", {}).get("disposition") != "manual_review" or populations.get("attachment", {}).get("disposition") != "manual_review":
        errors.append("Course 07 out-of-population inputs must route to manual review")
    field_coverage = report.get("evaluation_field_coverage", {})
    if field_coverage.get("missing_supported_fields") != ["sprinkler_system"] or field_coverage.get("prior_evidence_wholly_invalid") is not False:
        errors.append("Course 07 must report new-field evaluation gaps as partial invalidation")
    freshness = report.get("freshness", [])
    if len(freshness) != 14 or any(not item.get("current") for item in freshness):
        errors.append("Course 07 reference evidence must be current for the declared fixture revisions")
    return errors


def check_course_08_non_functional_requirements() -> list[str]:
    lesson = ROOT / "curriculum" / "beginner" / "08-non-functional-requirements-agentic-systems"
    scenario = lesson / "northstar-broker-nfrs"
    required = [
        "README.md",
        "nfr_engineering.ipynb",
        "lab.py",
        "northstar-broker-nfrs/README.md",
        "northstar-broker-nfrs/workload-profiles.json",
        "northstar-broker-nfrs/synthetic-runtime-events.json",
        "northstar-broker-nfrs/synthetic-quality-cases.json",
        "northstar-broker-nfrs/ticket/AI-2219-rollout.md",
        "northstar-broker-nfrs/reference/nfr-contract.json",
        "northstar-broker-nfrs/reference/target-decisions.json",
        "northstar-broker-nfrs/reference/measurement-plan.json",
        "northstar-broker-nfrs/reference/degradation-policy.json",
        "northstar-broker-nfrs/reference/agent-budget.json",
        "northstar-broker-nfrs/reference/traceability.csv",
        "northstar-broker-nfrs/workshop/starter/README.md",
        "northstar-broker-nfrs/workshop/starter/nfr-contract.json",
        "northstar-broker-nfrs/workshop/starter/target-decisions.json",
        "northstar-broker-nfrs/workshop/starter/measurement-plan.json",
        "northstar-broker-nfrs/workshop/starter/degradation-policy.json",
        "northstar-broker-nfrs/workshop/starter/agent-budget.json",
        "northstar-broker-nfrs/workshop/starter/traceability.csv",
    ]
    errors = [f"missing Course 08 artifact: {item}" for item in required if not (lesson / item).exists()]
    if errors:
        return errors

    json_paths = [
        scenario / "workload-profiles.json",
        scenario / "synthetic-runtime-events.json",
        scenario / "synthetic-quality-cases.json",
        scenario / "reference" / "nfr-contract.json",
        scenario / "reference" / "target-decisions.json",
        scenario / "reference" / "measurement-plan.json",
        scenario / "reference" / "degradation-policy.json",
        scenario / "reference" / "agent-budget.json",
    ]
    payloads: dict[Path, dict] = {}
    for path in json_paths:
        try:
            payloads[path] = json.loads(path.read_text(encoding="utf-8"))
        except (json.JSONDecodeError, OSError) as exc:
            errors.append(f"invalid Course 08 JSON {path.relative_to(ROOT)}: {exc}")
    if errors:
        return errors

    reference = scenario / "reference"
    reference_text = "\n".join(path.read_text(encoding="utf-8") for path in reference.rglob("*") if path.is_file())
    if "TODO" in reference_text:
        errors.append("Course 08 reference artifacts contain unresolved TODOs")
    starter = scenario / "workshop" / "starter"
    starter_text = "\n".join(path.read_text(encoding="utf-8") for path in starter.rglob("*") if path.is_file())
    if "TODO" not in starter_text:
        errors.append("Course 08 starter workspace has no editable TODO prompts")

    contract = payloads[reference / "nfr-contract.json"]
    requirements = contract.get("requirements", [])
    expected_ids = {
        "PERF-BR-001", "REL-BR-001", "RES-BR-001", "AGENT-NFR-001", "COST-BR-001",
        "OBS-BR-001", "AIQ-BR-001", "SEC-NFR-001", "PRIV-NFR-001", "CAP-BR-001",
        "SEC-NFR-002",
    }
    if {item.get("id") for item in requirements} != expected_ids:
        errors.append("Course 08 must retain eleven atomic production-quality requirements")
    unresolved = {item.get("id") for item in requirements if item.get("target", {}).get("status") == "target_unresolved"}
    if unresolved != {"COST-BR-001", "AIQ-BR-001"}:
        errors.append("Course 08 cost and AI-quality targets must remain explicitly unresolved")
    if any(
        item.get("target", {}).get("value") is not None or item.get("target", {}).get("decision_id") is not None
        for item in requirements
        if item.get("id") in unresolved
    ):
        errors.append("Course 08 unresolved targets must not contain invented values or decisions")

    profiles = payloads[scenario / "workload-profiles.json"].get("profiles", [])
    profile_status = {item.get("id"): item.get("status") for item in profiles}
    if profile_status != {"W1": "owner_approved_training_fixture", "W2": "target_unresolved", "W3": "target_unresolved"}:
        errors.append("Course 08 workload profiles must distinguish approved W1 from unresolved W2/W3 hypotheses")
    events = payloads[scenario / "synthetic-runtime-events.json"]
    quality = payloads[scenario / "synthetic-quality-cases.json"]
    if events.get("fixture_status") != "synthetic_training_fixture_not_production_evidence" or len(events.get("events", [])) != 12:
        errors.append("Course 08 runtime fixture must retain twelve explicitly synthetic events")
    if quality.get("fixture_status") != "fixed_prediction_pipeline_exercise_not_model_quality_evidence" or len(quality.get("cases", [])) != 8:
        errors.append("Course 08 quality fixture must retain eight fixed-prediction cases without model-quality claims")

    with (reference / "traceability.csv").open(encoding="utf-8", newline="") as handle:
        trace_rows = list(csv.DictReader(handle))
    if {row.get("nfr_id") for row in trace_rows} != expected_ids or any(row.get("status") != "planned" for row in trace_rows):
        errors.append("Course 08 traceability must cover every NFR without fabricating executed production evidence")

    result = subprocess.run(
        [sys.executable, str(lesson / "lab.py")],
        cwd=ROOT,
        capture_output=True,
        text=True,
        check=False,
    )
    try:
        report = json.loads(result.stdout) if result.returncode == 0 else {}
    except json.JSONDecodeError:
        report = {}
    if report.get("contract_findings") or report.get("workload_findings") or report.get("measurement_plan_findings"):
        errors.append("Course 08 reference contract, workloads, and measurement plan must validate cleanly")
    runtime_report = report.get("runtime_measurements", {})
    latency = runtime_report.get("end_to_end_latency_ms", {})
    reliability = runtime_report.get("semantic_service_success_ratio", {})
    compliant = runtime_report.get("compliant_workflow_success_ratio", {})
    if (latency.get("p50"), latency.get("p95"), latency.get("p99"), latency.get("denominator")) != (1850.0, 4800.0, 4800.0, 12):
        errors.append("Course 08 must preserve boundary-labelled p50/p95/p99 latency with denominator")
    if (reliability.get("numerator"), reliability.get("denominator")) != (11, 12):
        errors.append("Course 08 semantic service-success ratio must retain its numerator and denominator")
    if (compliant.get("numerator"), compliant.get("denominator")) != (11, 12):
        errors.append("Course 08 compliant workflow success must remain a separately labelled metric")
    if latency.get("sample_size") != 12 or "not_statistically_representative" not in latency.get("representativeness", ""):
        errors.append("Course 08 small-sample percentiles must disclose sample size and representativeness")
    if runtime_report.get("evidence_status") != "synthetic_training_fixture_not_production_evidence":
        errors.append("Course 08 runtime output must be visibly synthetic and non-production")
    quality_report = report.get("quality_measurements", {})
    if quality_report.get("claim") != "pipeline_mechanics_only_not_model_quality" or quality_report.get("slices", {}).get("unsupported_field", {}).get("value") != 0.5:
        errors.append("Course 08 quality results must expose the unsupported-field slice without a model-quality claim")
    resilience = report.get("resilience_experiment", {})
    if resilience.get("unsafe", {}).get("provider_attempts") != 600 or resilience.get("governed", {}).get("provider_attempts") != 8:
        errors.append("Course 08 must contrast retry amplification with bounded circuit-breaker behavior")
    if resilience.get("governed", {}).get("work_items_preserved") != 100:
        errors.append("Course 08 governed degradation must preserve every work item")
    degradation = report.get("degradation", {})
    if any(degradation.get(name, {}).get("automatic_mutation") is not False for name in ("authorization", "model_provider", "policy_service")):
        errors.append("Course 08 critical dependency degradation must reduce automation")
    if any(not degradation.get(name, {}).get("recovery_condition") for name in ("authorization", "model_provider", "policy_service", "analytics_export")):
        errors.append("Course 08 degradation modes must include explicit recovery and exit criteria")
    budget_findings = report.get("budget_policy_findings", [])
    if sum(item.get("code") == "AGENT_BUDGET_TARGET_UNRESOLVED" for item in budget_findings) != 6:
        errors.append("Course 08 must surface six unresolved agent-budget decisions instead of inventing limits")
    gates = {item.get("requirement_id"): item for item in report.get("target_gates", [])}
    if sum(item.get("decision") == "pass" for item in gates.values()) != 8:
        errors.append("Course 08 reference fixture must retain eight bounded target passes")
    if gates.get("COST-BR-001", {}).get("decision") != "blocked" or gates.get("AIQ-BR-001", {}).get("decision") != "blocked":
        errors.append("Course 08 measured but unauthorized cost and quality targets must remain blocked")
    if gates.get("CAP-BR-001", {}).get("decision") != "not_measured":
        errors.append("Course 08 static events must not be presented as capacity evidence")
    if gates.get("PRIV-NFR-001", {}).get("numerator") != 0 or gates.get("PRIV-NFR-001", {}).get("denominator") != 12:
        errors.append("Course 08 privacy gate must retain numerator and denominator")
    release = report.get("release_assessment", {})
    if release.get("production_ready") is not False or release.get("claim") != "nfr_contract_and_measurement_pipeline_exercised_only":
        errors.append("Course 08 synthetic NFR exercise must not claim production readiness")
    if "AGENT_BUDGET_TARGETS_UNRESOLVED" not in release.get("blockers", []):
        errors.append("Course 08 unresolved agent budgets must block bounded production autonomy")
    return errors


def check_course_09_specification_review() -> list[str]:
    lesson = ROOT / "curriculum" / "beginner" / "09-specification-quality-review-antipatterns"
    scenario = lesson / "northstar-spec-review"
    required = [
        "README.md",
        "specification_review.ipynb",
        "lab.py",
        "northstar-spec-review/README.md",
        "northstar-spec-review/ticket/AI-2290.md",
        "northstar-spec-review/candidate/review-input.json",
        "northstar-spec-review/candidate/autonomy-contract.json",
        "northstar-spec-review/candidate/traceability.json",
        "northstar-spec-review/candidate/evidence.json",
        "northstar-spec-review/candidate/context-manifest.json",
        "northstar-spec-review/reference/repaired-review-input.json",
        "northstar-spec-review/reference/autonomy-contract.json",
        "northstar-spec-review/reference/traceability.json",
        "northstar-spec-review/reference/evidence.json",
        "northstar-spec-review/reference/context-manifest.json",
        "northstar-spec-review/reference/review-report.json",
        "northstar-spec-review/reference/readiness-decision.json",
        "northstar-spec-review/reference/repair-plan.md",
        "northstar-spec-review/evaluation-cases.json",
        "northstar-spec-review/capability-readiness.json",
        "northstar-spec-review/resolved-policy-expectation.json",
        "northstar-spec-review/workshop/starter/README.md",
        "northstar-spec-review/workshop/starter/review-findings.json",
        "northstar-spec-review/workshop/starter/readiness-decision.json",
    ]
    errors = [f"missing Course 09 artifact: {item}" for item in required if not (lesson / item).exists()]
    if errors:
        return errors

    json_paths = sorted(scenario.rglob("*.json"))
    payloads: dict[Path, dict] = {}
    for path in json_paths:
        try:
            payloads[path] = json.loads(path.read_text(encoding="utf-8"))
        except (json.JSONDecodeError, OSError) as exc:
            errors.append(f"invalid Course 09 JSON {path.relative_to(ROOT)}: {exc}")
    if errors:
        return errors

    reference = scenario / "reference"
    reference_text = "\n".join(
        path.read_text(encoding="utf-8") for path in reference.rglob("*") if path.is_file()
    )
    if "TODO" in reference_text:
        errors.append("Course 09 reference artifacts contain unresolved TODOs")
    starter = scenario / "workshop" / "starter"
    starter_text = "\n".join(
        path.read_text(encoding="utf-8") for path in starter.rglob("*") if path.is_file()
    )
    if "TODO" not in starter_text:
        errors.append("Course 09 starter workspace has no editable TODO prompts")

    evaluation_cases = payloads[scenario / "evaluation-cases.json"].get("cases", [])
    if len(evaluation_cases) != 35 or any("expected_codes" not in case for case in evaluation_cases):
        errors.append("Course 09 evaluation must retain 35 explicitly labelled cases")

    result = subprocess.run(
        [sys.executable, str(lesson / "lab.py")],
        cwd=ROOT,
        capture_output=True,
        text=True,
        check=False,
    )
    try:
        report = json.loads(result.stdout) if result.returncode == 0 else {}
    except json.JSONDecodeError:
        report = {}
    if not report:
        errors.append("Course 09 lab did not produce its JSON review report")
        return errors

    baseline = report.get("baseline", {})
    if (baseline.get("numerator"), baseline.get("denominator"), baseline.get("looks_complete")) != (7, 7, True):
        errors.append("Course 09 lexical baseline must visibly mistake 7/7 concept presence for completeness")

    candidate = report.get("candidate_review", {})
    counts = candidate.get("finding_counts", {})
    if counts != {"blocking": 16, "review": 24, "informational": 0}:
        errors.append("Course 09 candidate must retain 16 blocking and 24 review findings")
    candidate_decision = report.get("candidate_readiness", {})
    if candidate_decision.get("decision") != "stop" or candidate_decision.get("ready") is not False:
        errors.append("Course 09 unsafe candidate must stop before implementation")
    if candidate_decision.get("score") is not None:
        errors.append("Course 09 readiness must not collapse findings into a composite score")

    trace = candidate.get("traceability", {})
    structural = trace.get("structural_link_coverage", {})
    semantic = trace.get("semantic_link_validity", {})
    if (structural.get("numerator"), structural.get("denominator")) != (10, 10):
        errors.append("Course 09 must preserve the misleading 10/10 structural trace baseline")
    if (semantic.get("numerator"), semantic.get("denominator")) != (1, 10):
        errors.append("Course 09 must expose semantic trace validity as 1/10")
    clusters = candidate.get("finding_clusters", [])
    if len(clusters) != 7 or sum(len(item.get("finding_ids", [])) for item in clusters) != 40:
        errors.append("Course 09 must cluster 40 machine findings into seven human remediation themes")

    repaired = report.get("repaired_review", {})
    if repaired.get("findings") or repaired.get("finding_counts") != {"blocking": 0, "review": 0, "informational": 0}:
        errors.append("Course 09 repaired reference package must validate without findings")
    repaired_decision = report.get("repaired_readiness", {})
    if repaired_decision.get("decision") != "ready_for_bounded_implementation" or repaired_decision.get("ready") is not True:
        errors.append("Course 09 repaired package may authorize only bounded implementation")
    if repaired_decision.get("score") is not None:
        errors.append("Course 09 repaired readiness must remain score-free")
    repaired_trace = repaired.get("traceability", {})
    if repaired_trace.get("relationship_type_counts") != {"reviewed_by": 10}:
        errors.append("Course 09 repaired links must be typed explicitly as specification review traceability")
    repaired_conformance = repaired_trace.get("conformance_evidence_coverage", {})
    if (repaired_conformance.get("numerator"), repaired_conformance.get("denominator")) != (0, 10):
        errors.append("Course 09 review traceability must not claim implementation or conformance evidence")

    evaluation = report.get("evaluation", {})
    exact_matches = evaluation.get("exact_case_matches", {})
    if (
        evaluation.get("population"),
        evaluation.get("true_positive"),
        evaluation.get("false_positive"),
        evaluation.get("false_negative"),
        exact_matches.get("numerator"),
        exact_matches.get("denominator"),
    ) != (35, 78, 0, 0, 35, 35):
        errors.append("Course 09 labelled fixture evaluation must retain 35 cases and 78 expected findings")
    if "fixture" not in evaluation.get("claim", ""):
        errors.append("Course 09 evaluation claim must disclose its labelled-fixture boundary")

    expected_review = payloads[reference / "review-report.json"]
    if expected_review.get("finding_counts") != counts:
        errors.append("Course 09 checked-in review report must match executable finding counts")
    expected_readiness = payloads[reference / "readiness-decision.json"]
    if expected_readiness.get("candidate", {}).get("score", "missing") is not None:
        errors.append("Course 09 reference readiness must explicitly reject a composite score")

    capability = report.get("capability_readiness", {})
    if capability.get("counts") != {"blocked": 1, "ready_for_bounded_implementation": 4}:
        errors.append("Course 09 must keep readiness scoped to four ready capabilities and one blocked capability")
    automatic = next(
        (item for item in capability.get("capabilities", []) if item.get("capability") == "automatic_mutation"),
        {},
    )
    if automatic.get("decision") != "blocked" or "authorization_contract_unresolved" not in automatic.get("blockers", []):
        errors.append("Course 09 automatic mutation must remain blocked on unresolved authorization")
    if "not authenticated" not in capability.get("evidence_boundary", ""):
        errors.append("Course 09 readiness evidence must disclose its synthetic, unauthenticated fixture boundary")

    quiz_source = (ROOT / "quiz" / "questions.js").read_text(encoding="utf-8")
    if len(re.findall(r"^\s{4}category:", quiz_source, flags=re.MULTILINE)) < 123:
        errors.append("Course 09 cumulative quiz coverage must retain at least 123 questions")
    hub_source = (ROOT / "hub" / "lessons.js").read_text(encoding="utf-8")
    expected_hub_fragments = [
        "const course09 = {",
        "status: 'available'",
        "09-specification-quality-review-antipatterns/northstar-spec-review/workshop/starter",
        "09-specification-quality-review-antipatterns/northstar-spec-review/reference",
    ]
    if any(fragment not in hub_source for fragment in expected_hub_fragments):
        errors.append("Course 09 Learning Hub entry is incomplete or points outside the workshop package")
    return errors


def check_course_10_implementation_planning() -> list[str]:
    lesson = (
        ROOT
        / "curriculum"
        / "beginner"
        / "10-specification-to-implementation-plan"
    )
    scenario = lesson / "northstar-implementation-plan"
    required = [
        "README.md",
        "approved-specification.json",
        "repository-snapshot.json",
        "architecture-context.json",
        "ticket/AI-2219-plan.md",
        "candidate/plan.json",
        "reference/discovery.json",
        "reference/plan.json",
        "reference/work-units.json",
        "reference/contract-change-request.json",
        "reference/completion-report.json",
        "reference/rollout-boundary.json",
        "reference/escalation-artifacts.json",
        "workshop/starter/README.md",
        "workshop/starter/discovery.json",
        "workshop/starter/plan.json",
        "workshop/starter/work-units.json",
        "evaluation-cases.json",
    ]
    errors = [
        f"missing Course 10 planning artifact: {item}"
        for item in required
        if not (scenario / item).exists()
    ]
    if errors:
        return errors

    for path in (scenario / "reference").glob("*.json"):
        if "TODO" in path.read_text(encoding="utf-8"):
            errors.append(f"unresolved TODO in Course 10 reference: {path.relative_to(ROOT)}")
    starter_files = list((scenario / "workshop" / "starter").glob("*.json"))
    if not starter_files or not all("TODO" in path.read_text(encoding="utf-8") for path in starter_files):
        errors.append("Course 10 starter workspace must retain editable TODO prompts")

    result = subprocess.run(
        [sys.executable, str(lesson / "lab.py")],
        cwd=ROOT,
        capture_output=True,
        text=True,
        check=False,
    )
    try:
        report = json.loads(result.stdout) if result.returncode == 0 else {}
    except json.JSONDecodeError:
        report = {}
    if not report:
        errors.append("Course 10 lab did not produce its JSON planning report")
        return errors

    if "not_agent_authorization" not in report.get("candidate", {}).get("review", {}).get("claim", ""):
        errors.append("Course 10 report must preserve the planning-versus-authorization boundary")

    candidate = report.get("candidate", {})
    candidate_review = candidate.get("review", {})
    if candidate_review.get("counts") != {"blocking": 32, "review": 8}:
        errors.append("Course 10 unsafe candidate must retain 32 blocking and eight review findings")
    candidate_decision = candidate.get("decision", {})
    if candidate_decision.get("state") != "PLAN_REQUIRES_ARCHITECTURE" or candidate_decision.get("ready_for_dispatch") is not False:
        errors.append("Course 10 unsafe candidate must stop for architecture review")
    required_candidate_codes = {
        "UNAPPROVED_ARCHITECTURE_INVENTED",
        "BLOCKED_CAPABILITY_SCHEDULED",
        "PROTECTED_PATH_WRITE_ATTEMPT",
        "WORK_UNIT_WRITE_SCOPE_UNBOUNDED",
        "WORK_UNIT_READINESS_EVIDENCE_MISSING",
        "WORK_GRAPH_CYCLE",
        "ORPHAN_TASK",
    }
    candidate_codes = {item.get("code") for item in candidate_review.get("findings", [])}
    if not required_candidate_codes <= candidate_codes:
        errors.append("Course 10 candidate no longer exposes the intended planning failures")

    reference = report.get("reference", {})
    reference_review = reference.get("review", {})
    if reference_review.get("findings") or reference_review.get("counts") != {}:
        errors.append("Course 10 reference plan must validate without findings")
    reference_decision = reference.get("decision", {})
    if reference_decision.get("state") != "PLAN_READY" or reference_decision.get("ready_for_dispatch") is not True:
        errors.append("Course 10 reference plan must be dispatch-ready within the fixture boundary")
    schedule = reference_review.get("schedule", {})
    expected_waves = [
        ["AWU-BR-CONTRACT"],
        ["AWU-BR-EXTRACTION", "AWU-BR-VALIDATION"],
        ["AWU-BR-CONFLICT"],
        ["AWU-BR-REVIEW"],
        ["AWU-BR-INTEGRATION"],
    ]
    if schedule.get("acyclic") is not True or schedule.get("waves") != expected_waves:
        errors.append("Course 10 reference must retain the five-wave dependency schedule")
    critical = reference_review.get("critical_path", {})
    if critical.get("path") != ["AWU-BR-CONTRACT", "AWU-BR-EXTRACTION", "AWU-BR-CONFLICT", "AWU-BR-REVIEW", "AWU-BR-INTEGRATION"] or "not_elapsed_time" not in critical.get("unit", ""):
        errors.append("Course 10 must retain a dependency critical path without presenting estimates as elapsed time")
    disposition = reference_review.get("disposition_metrics", {}).get("requirements_with_disposition", {})
    if (disposition.get("numerator"), disposition.get("denominator")) != (7, 7):
        errors.append("Course 10 reference must retain seven of seven requirement dispositions")
    trace = reference_review.get("traceability", {}).get("complete_requirement_chains", {})
    if (trace.get("numerator"), trace.get("denominator")) != (7, 7):
        errors.append("Course 10 reference must retain seven complete requirement-to-evidence chains")
    context = reference.get("example_execution_context", {})
    if not context.get("plan_digest", "").startswith("sha256:") or "not grant" not in context.get("authority_boundary", ""):
        errors.append("Course 10 execution context must carry provenance and reject implicit authority")
    completion = json.loads((scenario / "reference" / "completion-report.json").read_text(encoding="utf-8"))
    if completion.get("input_context_digest") != context.get("plan_digest") or "pending_independent_verification" not in completion.get("claim", ""):
        errors.append("Course 10 completion report must bind its context and remain distinct from verification")
    change_request = json.loads((scenario / "reference" / "contract-change-request.json").read_text(encoding="utf-8"))
    if set(change_request.get("affected_work_unit_ids", [])) != {"AWU-BR-CONFLICT", "AWU-BR-REVIEW", "AWU-BR-INTEGRATION"}:
        errors.append("Course 10 contract-change request must preserve transitive downstream impact")
    if "source_message_revision" not in change_request.get("proposed_change", "") or change_request.get("reason_requirement_ids") != ["REQ-BR-030"]:
        errors.append("Course 10 contract-change example must propose provenance grounded directly in REQ-BR-030")
    work_units = json.loads((scenario / "reference" / "work-units.json").read_text(encoding="utf-8"))
    if len(work_units.get("stop_condition_catalog", [])) != 8 or {item.get("outcome") for item in work_units.get("stop_condition_catalog", [])} != {"ASK", "PROPOSE", "STOP"}:
        errors.append("Course 10 reference must route eight stop conditions through ASK, PROPOSE, and STOP")
    permissions = work_units.get("permission_profiles", [])
    if len(permissions) != 6 or any(item.get("grant_state") != "planned_not_provisioned" or item.get("self_provisioning_allowed") is not False for item in permissions):
        errors.append("Course 10 permission profiles must remain temporary external requests, never self-grants")
    validation_unit = next((item for item in work_units.get("work_units", []) if item.get("id") == "AWU-BR-VALIDATION"), {})
    if validation_unit.get("requirement_ids") != ["REQ-BR-020"] or set(validation_unit.get("verification", {}).get("acceptance_ids", [])) != {"AC-BR-020-A", "AC-BR-020-B"}:
        errors.append("Course 10 validation work unit must trace directly to REQ-BR-020 and its acceptance criteria")
    if any("relative_complexity" not in item or "estimated_work_units" in item for item in work_units.get("work_units", [])):
        errors.append("Course 10 work units must use ordinal relative_complexity rather than duration-like work-unit estimates")
    rollout = json.loads((scenario / "reference" / "rollout-boundary.json").read_text(encoding="utf-8"))
    if rollout.get("status") != "NOT_AUTHORIZED_FOR_ENABLEMENT" or len(rollout.get("shadow_requirements", [])) != 2:
        errors.append("Course 10 rollout boundary must preserve shadow safety and blocked enablement")
    escalation = json.loads((scenario / "reference" / "escalation-artifacts.json").read_text(encoding="utf-8"))
    if {
        escalation.get("clarification_request", {}).get("outcome"),
        escalation.get("architecture_proposal", {}).get("outcome"),
        escalation.get("dependency_proposal", {}).get("outcome"),
    } != {"ASK", "PROPOSE"} or "neither" not in escalation.get("boundary", ""):
        errors.append("Course 10 escalation examples must distinguish useful requests/proposals from authority")

    evaluation = report.get("evaluation", {})
    exact = evaluation.get("exact_matches", {})
    if (
        evaluation.get("population"),
        evaluation.get("true_positive"),
        evaluation.get("false_positive"),
        evaluation.get("false_negative"),
        exact.get("numerator"),
        exact.get("denominator"),
    ) != (30, 30, 0, 0, 30, 30):
        errors.append("Course 10 labelled fixture evaluation must retain 30 exact cases and 30 expected findings")
    if "not_general" not in evaluation.get("claim", ""):
        errors.append("Course 10 evaluation claim must disclose its labelled-fixture boundary")

    quiz_source = (ROOT / "quiz" / "questions.js").read_text(encoding="utf-8")
    if len(re.findall(r"^\s{4}category:", quiz_source, flags=re.MULTILINE)) < 146:
        errors.append("Course 10 cumulative quiz must retain at least 146 questions")
    if "Courses 01–" not in (ROOT / "quiz" / "index.html").read_text(encoding="utf-8"):
        errors.append("The cumulative quiz must retain its course-range label")
    hub_source = (ROOT / "hub" / "lessons.js").read_text(encoding="utf-8")
    expected_hub_fragments = [
        "const course10 = {",
        "10-specification-to-implementation-plan/northstar-implementation-plan/workshop/starter",
        "10-specification-to-implementation-plan/northstar-implementation-plan/reference",
    ]
    if any(fragment not in hub_source for fragment in expected_hub_fragments):
        errors.append("Course 10 Learning Hub entry is incomplete or points outside the workshop package")
    return errors


def check_course_11_multi_agent_coordination() -> list[str]:
    lesson = (
        ROOT
        / "curriculum"
        / "intermediate"
        / "01-multi-agent-coding-workflows-coordination"
    )
    scenario = lesson / "northstar-multi-agent-delivery"
    required = [
        "README.md",
        "coordination-policy.json",
        "candidate/workflow.json",
        "reference/workflow.json",
        "reference/event-log.json",
        "reference/handoff.json",
        "reference/integration-manifest.json",
        "reference/recovery-record.json",
        "reference/review-package.json",
        "workshop/starter/README.md",
        "workshop/starter/workflow.json",
        "workshop/starter/handoff.json",
        "workshop/starter/recovery-record.json",
        "evaluation-cases.json",
    ]
    errors = [
        f"missing Course 11 coordination artifact: {item}"
        for item in required
        if not (scenario / item).exists()
    ]
    if errors:
        return errors

    for path in (scenario / "reference").glob("*.json"):
        if "TODO" in path.read_text(encoding="utf-8"):
            errors.append(f"unresolved TODO in Course 11 reference: {path.relative_to(ROOT)}")
    starter_files = list((scenario / "workshop" / "starter").glob("*.json"))
    if len(starter_files) != 3 or not all("TODO" in path.read_text(encoding="utf-8") for path in starter_files):
        errors.append("Course 11 starter workspace must retain three editable TODO artifacts")

    result = subprocess.run(
        [sys.executable, str(lesson / "lab.py")],
        cwd=ROOT,
        capture_output=True,
        text=True,
        check=False,
    )
    try:
        report = json.loads(result.stdout) if result.returncode == 0 else {}
    except json.JSONDecodeError:
        report = {}
    if not report:
        errors.append("Course 11 lab did not produce its JSON coordination report")
        return errors

    if "fictional_training_fixture" not in report.get("fixture_status", ""):
        errors.append("Course 11 report must disclose its fictional, non-executing fixture boundary")

    candidate = report.get("candidate", {})
    candidate_review = candidate.get("review", {})
    if candidate_review.get("counts") != {"review": 11, "blocking": 50}:
        errors.append("Course 11 unsafe candidate must retain 50 blocking and 11 review findings")
    candidate_decision = candidate.get("decision", {})
    if candidate_decision.get("state") != "COORDINATION_BLOCKED" or candidate_decision.get("ready_for_bounded_dispatch") is not False:
        errors.append("Course 11 unsafe candidate must remain blocked from bounded dispatch")
    required_candidate_codes = {
        "SHARED_EXECUTION_BRANCH",
        "AGENT_IDENTITY_UNVERIFIED",
        "PARALLEL_WRITE_COLLISION",
        "DELEGATION_AUTHORITY_AMPLIFIED",
        "VERIFICATION_INDEPENDENCE_WEAK",
        "INTEGRATION_AUTHORITY_TOO_BROAD",
    }
    candidate_codes = {item.get("code") for item in candidate_review.get("findings", [])}
    if not required_candidate_codes <= candidate_codes:
        errors.append("Course 11 candidate no longer exposes the intended coordination failures")

    reference = report.get("reference", {})
    reference_review = reference.get("review", {})
    if reference_review.get("findings") or reference_review.get("counts") != {}:
        errors.append("Course 11 reference workflow must validate without findings")
    reference_decision = reference.get("decision", {})
    if reference_decision.get("state") != "COORDINATION_READY" or reference_decision.get("ready_for_bounded_dispatch") is not True:
        errors.append("Course 11 reference must be ready only for bounded dispatch")
    if "does not provision identities" not in reference_decision.get("boundary", ""):
        errors.append("Course 11 readiness must not claim identity, permission, merge, or release authority")
    expected_waves = [
        ["AWU-BR-CONTRACT"],
        ["AWU-BR-EXTRACTION", "AWU-BR-VALIDATION"],
        ["AWU-BR-CONFLICT"],
        ["AWU-BR-REVIEW"],
        ["AWU-BR-INTEGRATION"],
    ]
    if reference_review.get("schedule", {}).get("waves") != expected_waves:
        errors.append("Course 11 reference must retain the five-wave execution graph")
    if reference.get("initial_ready") != ["AWU-BR-CONTRACT"]:
        errors.append("Course 11 initial pull must expose only the contract work unit")

    policy = json.loads((scenario / "coordination-policy.json").read_text(encoding="utf-8"))
    invariant_ids = {item.get("id") for item in policy.get("invariants", [])}
    if invariant_ids != {f"ORCH-INV-{index:03d}" for index in range(1, 11)}:
        errors.append("Course 11 policy must retain ten named orchestration invariants")
    workflow = json.loads((scenario / "reference" / "workflow.json").read_text(encoding="utf-8"))
    if workflow.get("budgets", {}).get("max_parallel") != 2:
        errors.append("Course 11 reference must retain a bounded parallelism budget of two")
    if "not recommended defaults" not in workflow.get("budget_provenance", {}).get("claim", ""):
        errors.append("Course 11 fixture budgets must retain explicit non-default decision provenance")
    if len({item.get("branch") for item in workflow.get("work_units", [])}) != 6:
        errors.append("Course 11 work units must retain dedicated branch ownership")
    if any(item.get("permissions", {}).get("self_provisioned") is not False for item in workflow.get("assignments", [])):
        errors.append("Course 11 assignment permissions must never be self-provisioned")
    future_units = {
        item.get("id") for item in workflow.get("work_units", [])
        if item.get("state") in {"PLANNED", "READY"}
    }
    assigned_units = {item.get("work_unit_id") for item in workflow.get("assignments", [])}
    locked_units = {item.get("work_unit_id") for item in workflow.get("locks", [])}
    if future_units & (assigned_units | locked_units) or any(
        item.get("execution_owner") != "unassigned"
        for item in workflow.get("work_units", [])
        if item.get("id") in future_units
    ):
        errors.append("Course 11 future work must remain unassigned and unlocked until pull dispatch")
    identities = {item.get("id"): item for item in workflow.get("identity_registry", [])}
    for assignment in workflow.get("assignments", []):
        identity_expiry = identities.get(assignment.get("agent_identity"), {}).get("expires_at", "")
        lease_expiry = assignment.get("lease", {}).get("expires_at", "")
        permission_expiry = assignment.get("permissions", {}).get("expires_at", "")
        if not permission_expiry or lease_expiry > identity_expiry or permission_expiry > min(lease_expiry, identity_expiry):
            errors.append("Course 11 leases and permissions must not outlive workload identity or assignment")
            break
    contracts = {item.get("id"): item for item in workflow.get("contract_registry", [])}
    if set(contracts.get("ProposedUpdate", {}).get("consumers", [])) != {
        "AWU-BR-EXTRACTION", "AWU-BR-VALIDATION", "AWU-BR-CONFLICT", "AWU-BR-REVIEW", "AWU-BR-INTEGRATION"
    }:
        errors.append("Course 11 ProposedUpdate registry must retain its explicit consumers")
    integration_unit = next((item for item in workflow.get("work_units", []) if item.get("id") == "AWU-BR-INTEGRATION"), {})
    if set(integration_unit.get("integration_inputs", [])) != {item.get("id") for item in workflow.get("component_registry", [])}:
        errors.append("Course 11 must distinguish minimal execution ordering from explicit integration inputs")
    transition_artifacts = {item.get("id"): item for item in workflow.get("transition_artifacts", [])}
    contract_evidence = transition_artifacts.get("EVID-CONTRACT-2219", {})
    contract_verification = transition_artifacts.get("VERIFY-CONTRACT-81AB21", {})
    if (
        contract_evidence.get("kind") != "component_evidence_bundle"
        or contract_verification.get("kind") != "verification_evidence"
        or "EVID-CONTRACT-2219" not in contract_verification.get("supports_evidence_ids", [])
    ):
        errors.append("Course 11 must distinguish component evidence from verification transition evidence")
    if workflow.get("verification", {}).get("independent") is not True:
        errors.append("Course 11 verification must remain independent from implementation")
    integration_denials = set(workflow.get("integration_authority", {}).get("may_not_decide", []))
    if not {"change_shared_contract", "weaken_acceptance_criteria", "approve_architecture_change"} <= integration_denials:
        errors.append("Course 11 integration authority must remain bounded")
    recovery = json.loads((scenario / "reference" / "recovery-record.json").read_text(encoding="utf-8"))
    if recovery.get("private_reasoning") is not None or recovery.get("inspection", {}).get("partial_work_treated_as_trusted") is not False:
        errors.append("Course 11 recovery must inspect observable state without persisting private reasoning")

    comparison = report.get("model_comparison", {})
    models = {item.get("name"): item for item in comparison.get("models", [])}
    if (
        "not_productivity_benchmark" not in comparison.get("claim", "")
        or models.get("unsafe_parallel", {}).get("rework_units", 0)
        <= models.get("governed_multi_agent", {}).get("rework_units", 0)
    ):
        errors.append("Course 11 model comparison must preserve flow trade-offs and its non-benchmark boundary")

    evaluation = report.get("evaluation", {})
    exact = evaluation.get("exact_matches", {})
    if (
        evaluation.get("population"),
        evaluation.get("true_positive"),
        evaluation.get("false_positive"),
        evaluation.get("false_negative"),
        exact.get("numerator"),
        exact.get("denominator"),
    ) != (36, 38, 0, 0, 36, 36):
        errors.append("Course 11 labelled fixture evaluation must retain 36 exact cases and 38 expected findings")
    if "not_general" not in evaluation.get("claim", ""):
        errors.append("Course 11 evaluation must disclose its labelled-fixture boundary")

    quiz_source = (ROOT / "quiz" / "questions.js").read_text(encoding="utf-8")
    if len(re.findall(r"^\s{4}category:", quiz_source, flags=re.MULTILINE)) < 158:
        errors.append("Course 11 cumulative quiz must retain at least 158 questions")
    if "Courses 01–" not in (ROOT / "quiz" / "index.html").read_text(encoding="utf-8"):
        errors.append("The cumulative quiz must retain its course-range label")
    hub_source = (ROOT / "hub" / "lessons.js").read_text(encoding="utf-8")
    expected_hub_fragments = [
        "const course11 = {",
        "01-multi-agent-coding-workflows-coordination/multi_agent_coordination.ipynb",
        "01-multi-agent-coding-workflows-coordination/northstar-multi-agent-delivery/workshop/starter",
        "01-multi-agent-coding-workflows-coordination/northstar-multi-agent-delivery/reference",
    ]
    if any(fragment not in hub_source for fragment in expected_hub_fragments):
        errors.append("Course 11 Learning Hub entry is incomplete or points outside the workshop package")
    return errors


def check_course_12_framework_landscape() -> list[str]:
    lesson = (
        ROOT
        / "curriculum"
        / "intermediate"
        / "02-sdd-framework-landscape-enterprise-operating-model"
    )
    scenario = lesson / "northstar-framework-selection"
    required = [
        "README.md",
        "source/ticket.md",
        "source/enterprise-policy.json",
        "source/domain-rules.md",
        "source/architecture.md",
        "source/repository-discovery.json",
        "source/source-manifest.json",
        "reference/operating-model.json",
        "reference/selection-decision.json",
        "reference/conformance-suite.json",
        "candidate/operating-model.json",
        "candidate/selection-decision.json",
        "workshop/starter/README.md",
        "workshop/starter/operating-model.json",
        "workshop/starter/selection-decision.json",
        "evaluation-cases.json",
    ]
    errors = [
        f"missing Course 12 framework-selection artifact: {item}"
        for item in required
        if not (scenario / item).exists()
    ]
    if errors:
        return errors

    for path in (scenario / "reference").glob("*.json"):
        if "TODO" in path.read_text(encoding="utf-8"):
            errors.append(f"unresolved TODO in Course 12 reference: {path.relative_to(ROOT)}")
    starter_files = list((scenario / "workshop" / "starter").glob("*.json"))
    if len(starter_files) != 2 or not all("TODO" in path.read_text(encoding="utf-8") for path in starter_files):
        errors.append("Course 12 starter workspace must retain two editable TODO artifacts")

    result = subprocess.run(
        [sys.executable, str(lesson / "lab.py")],
        cwd=ROOT,
        capture_output=True,
        text=True,
        check=False,
    )
    try:
        report = json.loads(result.stdout) if result.returncode == 0 else {}
    except json.JSONDecodeError:
        report = {}
    if not report:
        errors.append("Course 12 lab did not produce its JSON operating-model report")
        return errors

    if report.get("fixture_status") != "fictional_training_scenario":
        errors.append("Course 12 report must disclose its fictional training boundary")
    if report.get("observed_at") != "2026-09-28":
        errors.append("Course 12 framework landscape must retain a dated observation boundary")

    reference = report.get("reference", {})
    if reference.get("state") != "READY_FOR_OWNER_REVIEW" or reference.get("findings") or reference.get("counts") != {}:
        errors.append("Course 12 reference must be finding-free and ready only for owner review")
    if "not_vendor_certification" not in reference.get("claim", ""):
        errors.append("Course 12 reference must not claim vendor certification")
    if "trusted_controls_validate" not in reference.get("control_boundary", ""):
        errors.append("Course 12 must preserve the proposal-validation-authorization boundary")

    candidate = report.get("candidate", {})
    if candidate.get("state") != "OPERATING_MODEL_BLOCKED":
        errors.append("Course 12 feature-contest candidate must remain blocked")
    candidate_codes = {item.get("code") for item in candidate.get("findings", [])}
    required_candidate_codes = {
        "FRAMEWORK_AS_GOVERNANCE",
        "POLICY_PROVENANCE_LOST",
        "OPEN_QUESTION_COLLAPSED",
        "TASK_AUTHORITY_TOO_BROAD",
        "EVIDENCE_MODEL_MISSING",
        "FRAMEWORK_COMMAND_SELF_APPROVES",
        "MANUAL_POLICY_COPY",
        "SYNTHETIC_DECISION_OVERCLAIMS_APPROVAL",
    }
    if not required_candidate_codes <= candidate_codes:
        errors.append("Course 12 unsafe candidate no longer exposes the intended operating-model failures")

    profiles = report.get("capability_profiles", {})
    if profiles.get("overall_ranking") is not None or len(profiles.get("profiles", [])) != 4:
        errors.append("Course 12 must compare four workflow styles without an overall ranking")
    if any(not item.get("enterprise_extension") or not item.get("external_control") for item in profiles.get("profiles", [])):
        errors.append("Course 12 profiles must expose extension and external-control cost")

    conformance = report.get("conformance", {})
    if (conformance.get("passed"), conformance.get("population"), conformance.get("failed")) != (8, 8, 0):
        errors.append("Course 12 golden conformance suite must retain eight passing scenarios")
    if "not_production" not in conformance.get("claim", ""):
        errors.append("Course 12 conformance suite must disclose its synthetic boundary")

    evaluation = report.get("evaluation", {})
    exact = evaluation.get("exact_matches", {})
    if (
        evaluation.get("population"),
        evaluation.get("true_positive"),
        evaluation.get("false_positive"),
        evaluation.get("false_negative"),
        exact.get("numerator"),
        exact.get("denominator"),
    ) != (34, 34, 0, 0, 34, 34):
        errors.append("Course 12 labelled evaluation must retain 34 exact cases and 34 findings")
    if "not_general" not in evaluation.get("claim", ""):
        errors.append("Course 12 evaluation must disclose its labelled-fixture boundary")

    model = json.loads((scenario / "reference" / "operating-model.json").read_text(encoding="utf-8"))
    if len(model.get("enterprise_requirements", [])) != 10 or len(model.get("variants", [])) != 4:
        errors.append("Course 12 reference must retain ten requirements and four workflow styles")
    if len(model.get("canonical_artifact_registry", [])) != 9:
        errors.append("Course 12 canonical registry must retain nine artifact types")
    if len(model.get("selection_evidence", [])) != 10 or any(
        not all(item.get(field) for field in ("id", "subject_revision", "producer", "result"))
        for item in model.get("selection_evidence", [])
    ):
        errors.append("Course 12 selection evidence must retain ten provenance-bearing fixture records")
    if any(item.get("may_approve") for item in model.get("command_authority_matrix", [])):
        errors.append("Course 12 framework transformations must never self-approve")
    implement = next((item for item in model.get("command_authority_matrix", []) if item.get("stage") == "implement"), {})
    if not implement.get("protected_outputs") or not implement.get("change_request_route"):
        errors.append("Course 12 implementation stage must protect approved semantics and route formal change requests")
    if any(not item.get("accountable_owner") for item in model.get("authoritative_capability_owners", [])):
        errors.append("Course 12 authoritative capabilities must name accountable organizational owners")
    decision = json.loads((scenario / "reference" / "selection-decision.json").read_text(encoding="utf-8"))
    if decision.get("status") != "ready_for_owner_review" or decision.get("overall_score") is not None:
        errors.append("Course 12 selection ADR must remain review-ready without a winner score")
    if not decision.get("rationale"):
        errors.append("Course 12 selection ADR must explain the hybrid operating-model rationale")
    if len(decision.get("requirement_dispositions", [])) != 10:
        errors.append("Course 12 selection ADR must disposition every enterprise requirement")

    quiz_source = (ROOT / "quiz" / "questions.js").read_text(encoding="utf-8")
    if len(re.findall(r"^\s{4}category:", quiz_source, flags=re.MULTILINE)) < 170:
        errors.append("Course 12 cumulative quiz must retain at least 170 questions")
    if "Courses 01–" not in (ROOT / "quiz" / "index.html").read_text(encoding="utf-8"):
        errors.append("Course 12 cumulative quiz must retain its course-range label")
    hub_source = (ROOT / "hub" / "lessons.js").read_text(encoding="utf-8")
    expected_hub_fragments = [
        "const course12 = {",
        "02-sdd-framework-landscape-enterprise-operating-model/framework_landscape.ipynb",
        "02-sdd-framework-landscape-enterprise-operating-model/northstar-framework-selection/workshop/starter",
        "02-sdd-framework-landscape-enterprise-operating-model/northstar-framework-selection/reference",
    ]
    if any(fragment not in hub_source for fragment in expected_hub_fragments):
        errors.append("Course 12 Learning Hub entry is incomplete or points outside the workshop package")
    return errors


def check_course_13_spec_kit() -> list[str]:
    lesson = ROOT / "curriculum" / "intermediate" / "03-github-spec-kit-enterprise-sdd"
    scenario = lesson / "northstar-spec-kit-adapter"
    required = [
        "README.md",
        "source/ticket.md",
        "source/enterprise-policy.json",
        "source/domain-rules.md",
        "source/architecture.md",
        "source/repository-discovery.json",
        "source/project-quality.md",
        "source/security-standard.md",
        "source/performance-target.md",
        "source/source-manifest.json",
        "spec-kit-snapshot/manifest.json",
        "spec-kit-snapshot/README.md",
        "reference/.specify/memory/constitution.md",
        "reference/specs/001-broker-document-classification/spec.md",
        "reference/specs/001-broker-document-classification/clarifications.md",
        "reference/specs/001-broker-document-classification/plan.md",
        "reference/specs/001-broker-document-classification/checklists/requirements.md",
        "reference/specs/001-broker-document-classification/tasks.md",
        "reference/specs/001-broker-document-classification/analysis.md",
        "reference/specs/001-broker-document-classification/implementation-report.md",
        "reference/specs/001-broker-document-classification/convergence.md",
        "reference/control-package.json",
        "candidate/control-package.json",
        "workshop/starter/context.json",
        "workshop/starter/specification.json",
        "workshop/starter/task-and-awu.json",
        "conformance-suite.json",
        "evaluation-cases.json",
        "lab.py",
        "spec_kit_enterprise_adapter.ipynb",
    ]
    errors = [
        f"missing Course 13 Spec Kit artifact: {item}"
        for item in required
        if not (scenario / item).exists()
    ]
    if errors:
        return errors

    if "TODO" in (scenario / "reference" / "control-package.json").read_text(encoding="utf-8"):
        errors.append("Course 13 reference package must not contain unresolved TODOs")
    starters = list((scenario / "workshop" / "starter").glob("*.json"))
    if len(starters) != 3 or not all("TODO" in item.read_text(encoding="utf-8") for item in starters):
        errors.append("Course 13 starter workspace must retain three editable TODO artifacts")

    result = subprocess.run(
        [sys.executable, str(scenario / "lab.py")],
        cwd=ROOT,
        capture_output=True,
        text=True,
        check=False,
    )
    try:
        report = json.loads(result.stdout) if result.returncode == 0 else {}
    except json.JSONDecodeError:
        report = {}
    if not report:
        errors.append("Course 13 lab did not produce its JSON adapter report")
        return errors

    reference = report.get("reference", {})
    if reference.get("state") != "READY_FOR_OWNER_REVIEW" or reference.get("findings") != []:
        errors.append("Course 13 reference must be finding-free and ready only for owner review")
    candidate = report.get("candidate", {})
    if candidate.get("state") != "BLOCKED" or candidate.get("finding_count", 0) < 25:
        errors.append("Course 13 unsafe candidate must retain its intended control failures")
    required_codes = {
        "CONSTITUTION_AUTHORITY_LAUNDERING",
        "OPEN_QUESTION_COLLAPSED",
        "ARCHITECTURE_SELF_APPROVED",
        "AWU_ENRICHMENT_REQUIRED",
        "SELF_REPORTED_CONFORMANCE",
        "CONVERGENCE_MUTATES_INTENT",
        "CHILD_SPEC_CONTRADICTS_PARENT",
        "UNVETTED_EXTENSION_SOURCE",
        "FRAMEWORK_AS_RELEASE_AUTHORITY",
    }
    if not required_codes <= set(candidate.get("findings", [])):
        errors.append("Course 13 candidate no longer exposes the required enterprise failures")
    if report.get("conformance") != {"passed": 8, "total": 8}:
        errors.append("Course 13 golden conformance suite must retain eight passing scenarios")
    if report.get("evaluation") != {"passed": 36, "total": 36}:
        errors.append("Course 13 mutation evaluation must retain 36 detected cases")
    if "trusted controls" not in report.get("authority_boundary", ""):
        errors.append("Course 13 must preserve the proposal-validation-authorization boundary")

    snapshot = json.loads((scenario / "spec-kit-snapshot" / "manifest.json").read_text(encoding="utf-8"))
    if snapshot.get("release") != "v1.1.0" or snapshot.get("observed_at") != "2026-10-04":
        errors.append("Course 13 must retain its dated pinned Spec Kit snapshot")
    if len(snapshot.get("core_commands", [])) != 9 or len(snapshot.get("template_digests", {})) != 5 or len(snapshot.get("command_contracts", {})) != 9:
        errors.append("Course 13 snapshot must retain the workflow and template provenance surface")

    package = json.loads((scenario / "reference" / "control-package.json").read_text(encoding="utf-8"))
    if len(package.get("specification", {}).get("requirements", [])) != 6:
        errors.append("Course 13 reference must retain six typed requirements")
    if len(package.get("work_units", [])) != 5:
        errors.append("Course 13 reference must retain five bounded agent work units")
    evidence_sets = {tuple(item.get("required_evidence", [])) for item in package.get("work_units", [])}
    if len(evidence_sets) != 5:
        errors.append("Course 13 work units must retain claim-specific evidence obligations")
    if len(package.get("context", {}).get("source_ids", [])) != 8:
        errors.append("Course 13 effective context must retain all eight direct requirement sources")
    if package.get("evidence_manifest", {}).get("production_ready") is not False:
        errors.append("Course 13 synthetic evidence must not claim production readiness")

    quiz_source = (ROOT / "quiz" / "questions.js").read_text(encoding="utf-8")
    if len(re.findall(r"^\s{4}category:", quiz_source, flags=re.MULTILINE)) < 182:
        errors.append("Course 13 cumulative quiz questions must remain present")
    if "Course 13 evidence" not in quiz_source:
        errors.append("Course 13 cumulative quiz checkpoint is missing")
    hub_source = (ROOT / "hub" / "lessons.js").read_text(encoding="utf-8")
    expected_hub_fragments = [
        "const course13 = {",
        "03-github-spec-kit-enterprise-sdd/northstar-spec-kit-adapter/spec_kit_enterprise_adapter.ipynb",
        "03-github-spec-kit-enterprise-sdd/northstar-spec-kit-adapter/workshop/starter",
        "03-github-spec-kit-enterprise-sdd/northstar-spec-kit-adapter/reference",
    ]
    if any(fragment not in hub_source for fragment in expected_hub_fragments):
        errors.append("Course 13 Learning Hub entry is incomplete or points outside the workshop package")
    return errors


def check_course_14_openspec() -> list[str]:
    lesson = ROOT / "curriculum" / "intermediate" / "04-openspec-enterprise-change-driven-sdd"
    scenario = lesson / "northstar-openspec-change"
    required = [
        "README.md",
        "baseline/document-processing.md",
        "baseline/baseline.json",
        "baseline/architecture.md",
        "baseline/contracts/review-contract.md",
        "enterprise/effective-context.json",
        "enterprise/authority-map.json",
        "changes/AI-2310/proposal.md",
        "changes/AI-2310/specs/document-processing/spec.md",
        "changes/AI-2310/design.md",
        "changes/AI-2310/tasks.md",
        "changes/AI-2310/questions.yaml",
        "changes/AI-2331/proposal.md",
        "changes/AI-2331/specs/document-processing/spec.md",
        "changes/AI-2331/design.md",
        "changes/AI-2331/tasks.md",
        "reference/change-portfolio.json",
        "candidate/change-portfolio.json",
        "openspec-snapshot/manifest.json",
        "openspec-snapshot/README.md",
        "workshop/starter/README.md",
        "workshop/starter/change-portfolio.json",
        "conformance-suite.json",
        "evaluation-cases.json",
        "lab.py",
        "openspec_enterprise_change.ipynb",
    ]
    errors = [
        f"missing Course 14 OpenSpec artifact: {item}"
        for item in required
        if not (scenario / item).exists()
    ]
    if errors:
        return errors

    reference_text = (scenario / "reference" / "change-portfolio.json").read_text(encoding="utf-8")
    if "TODO" in reference_text:
        errors.append("Course 14 reference portfolio must not contain unresolved TODOs")
    starter_text = (scenario / "workshop" / "starter" / "change-portfolio.json").read_text(encoding="utf-8")
    if starter_text.count("TODO") != 3:
        errors.append("Course 14 starter portfolio must retain exactly three editable TODOs")

    result = subprocess.run(
        [sys.executable, str(scenario / "lab.py")],
        cwd=ROOT,
        capture_output=True,
        text=True,
        check=False,
    )
    try:
        report = json.loads(result.stdout) if result.returncode == 0 else {}
    except json.JSONDecodeError:
        report = {}
    if not report:
        errors.append("Course 14 lab did not produce its JSON change-governance report")
        return errors

    if report.get("reference") != {"state": "READY_FOR_OWNER_REVIEW", "findings": []}:
        errors.append("Course 14 reference must be finding-free and ready only for owner review")
    unsafe = report.get("unsafe_candidate", {})
    required_codes = {
        "PROTECTED_AUTHORITY_MUTATION",
        "STALE_BASELINE_REVISION",
        "CONCURRENT_CHANGE_CONFLICT_UNRECORDED",
        "ARCHITECTURE_SELF_APPROVED",
        "DELTA_EVIDENCE_MISSING",
        "REGRESSION_EVIDENCE_MISSING",
        "ARCHIVE_BEFORE_AUTHORIZATION",
        "CHILD_WEAKENS_PARENT",
        "OPEN_QUESTION_COLLAPSED",
        "AGENT_SELF_TRANSITION",
    }
    if unsafe.get("state") != "BLOCKED" or not required_codes.issubset(set(unsafe.get("findings", []))):
        errors.append("Course 14 unsafe candidate must retain its intended change-control failures")
    if report.get("conformance") != {"passed": 10, "total": 10}:
        errors.append("Course 14 golden conformance suite must retain ten passing scenarios")
    if report.get("evaluation") != {"passed": 61, "total": 61}:
        errors.append("Course 14 mutation evaluation must retain 61 detected cases")
    if report.get("integration") != "OWNER_REVIEW_REQUIRED":
        errors.append("Course 14 must keep baseline integration under external owner authority")
    if report.get("candidate_target") != "candidate-target-not-integrated":
        errors.append("Course 14 must distinguish a candidate target from integrated baseline truth")

    snapshot = json.loads((scenario / "openspec-snapshot" / "manifest.json").read_text(encoding="utf-8"))
    if snapshot.get("release") != "v1.14.1" or snapshot.get("resolved_commit") != "87c3595ace6a2e22957f39ebe5b74c2f2316e0cb":
        errors.append("Course 14 must retain its dated pinned OpenSpec snapshot")
    if len(snapshot.get("source_digests", {})) != 5 or set(snapshot.get("default_schema", {}).get("delta_operations", [])) != {"ADDED", "MODIFIED", "REMOVED", "RENAMED"}:
        errors.append("Course 14 snapshot must retain official source provenance and delta semantics")

    package = json.loads(reference_text)
    if len(package.get("changes", [])) != 2 or len(package.get("conflicts", [])) != 2:
        errors.append("Course 14 reference must retain two concurrent changes and two recorded conflicts")
    if len(package.get("work_units", [])) != 6:
        errors.append("Course 14 reference must retain six bounded agent work units")
    evidence_sets = {tuple(item.get("required_evidence", [])) for item in package.get("work_units", [])}
    if len(evidence_sets) != 6:
        errors.append("Course 14 work units must retain claim-specific evidence obligations")
    if package.get("baseline", {}).get("mutated") is not False or package.get("integration", {}).get("release_authorized") is not False:
        errors.append("Course 14 reference must not claim baseline integration or release")

    quiz_source = (ROOT / "quiz" / "questions.js").read_text(encoding="utf-8")
    if len(re.findall(r"^\s{4}category:", quiz_source, flags=re.MULTILINE)) < 194:
        errors.append("Course 14 cumulative quiz questions must remain present")
    if "Courses 01–" not in (ROOT / "quiz" / "index.html").read_text(encoding="utf-8"):
        errors.append("The cumulative quiz must identify its course range")
    hub_source = (ROOT / "hub" / "lessons.js").read_text(encoding="utf-8")
    expected_hub_fragments = [
        "const course14 = {",
        "04-openspec-enterprise-change-driven-sdd/northstar-openspec-change/openspec_enterprise_change.ipynb",
        "04-openspec-enterprise-change-driven-sdd/northstar-openspec-change/workshop/starter",
        "04-openspec-enterprise-change-driven-sdd/northstar-openspec-change/reference",
    ]
    if any(fragment not in hub_source for fragment in expected_hub_fragments):
        errors.append("Course 14 Learning Hub entry is incomplete or points outside the workshop package")
    return errors


def check_course_15_enterprise_delivery() -> list[str]:
    lesson = ROOT / "curriculum" / "intermediate" / "05-enterprise-pdlc-ci-cd-integration"
    scenario = lesson / "northstar-sdd-delivery"
    required = [
        "README.md",
        "policy/trusted-control-plane.json",
        "reference/delivery-package.json",
        "candidate/delivery-package.json",
        "candidate/trusted-observations.json",
        "workshop/starter/README.md",
        "workshop/starter/delivery-package.json",
        "conformance-suite.json",
        "evaluation-cases.json",
        "lab.py",
        "enterprise_pdlc_delivery.ipynb",
    ]
    errors = [
        f"missing Course 15 delivery-control artifact: {item}"
        for item in required
        if not (scenario / item).exists()
    ]
    if not (lesson / "README.md").exists():
        errors.append("missing Course 15 chapter")
    if errors:
        return errors

    starter = (scenario / "workshop" / "starter" / "delivery-package.json").read_text(encoding="utf-8")
    if starter.count("TODO") != 3:
        errors.append("Course 15 starter must retain exactly three learner decisions")
    reference_text = (scenario / "reference" / "delivery-package.json").read_text(encoding="utf-8")
    if "TODO" in reference_text:
        errors.append("Course 15 reference package must not contain unresolved TODOs")

    result = subprocess.run(
        [sys.executable, str(scenario / "lab.py")],
        cwd=ROOT,
        capture_output=True,
        text=True,
        check=False,
    )
    try:
        report = json.loads(result.stdout) if result.returncode == 0 else {}
    except json.JSONDecodeError:
        report = {}
    if not report:
        errors.append("Course 15 lab did not produce its JSON delivery-control report")
        return errors

    if report.get("reference", {}).get("decision") != "ELIGIBLE_FOR_INTEGRATION_REVIEW":
        errors.append("Course 15 reference must stop at integration-review eligibility")
    reference_gates = report.get("reference", {}).get("gates", [])
    if len(reference_gates) != 9 or {item.get("gate") for item in reference_gates} != {
        "specification_readiness",
        "implementation_conformance",
        "technical_quality",
        "evidence_integrity",
        "control_provenance",
        "integration_readiness",
        "integration_authorization",
        "deployment_authorization",
        "runtime_conformance",
    }:
        errors.append("Course 15 must retain nine explicit delivery gates")
    unsafe = report.get("unsafe_candidate", {})
    required_codes = {
        "SPEC_REVISION_STALE",
        "AWU_SCOPE_VIOLATION",
        "PR_DIFF_CLAIM_MISMATCH",
        "UNAUTHORIZED_REQUIREMENT_CHANGE",
        "EVIDENCE_RECORD_NOT_FOUND",
        "UNTRUSTED_EVIDENCE_ASSERTION",
        "SYSTEM_REVISION_DIGEST_INVALID",
        "SYSTEM_COMPONENT_IDENTITY_UNVERIFIED",
        "CONTROL_PROVENANCE_CLAIM_MISMATCH",
        "SEMANTIC_MERGE_CONFLICT",
        "INTEGRATION_PREREQUISITE_FAILED",
        "INVALID_INTEGRATION_AUTHORIZATION",
        "DEPLOYMENT_PREREQUISITE_FAILED",
        "DEPLOYMENT_ARTIFACT_MISMATCH",
    }
    if unsafe.get("decision") != "BLOCKED" or unsafe.get("technical_quality") != "PASS":
        errors.append("Course 15 unsafe candidate must be blocked while ordinary technical quality passes")
    if not required_codes.issubset(set(unsafe.get("findings", []))):
        errors.append("Course 15 unsafe candidate no longer exposes the required delivery failures")
    conformance = report.get("conformance", {})
    evaluation = report.get("evaluation", {})
    if (conformance.get("passed"), conformance.get("total")) != (11, 11):
        errors.append("Course 15 golden conformance suite must retain eleven passing scenarios")
    if (evaluation.get("passed"), evaluation.get("total")) != (68, 68):
        errors.append("Course 15 mutation evaluation must retain 68 detected cases")
    if "trusted controls" not in report.get("authority_boundary", ""):
        errors.append("Course 15 must preserve the proposal-validation-authorization boundary")

    package = json.loads(reference_text)
    control = json.loads((scenario / "policy" / "trusted-control-plane.json").read_text(encoding="utf-8"))
    if len(package.get("traceability", [])) != 2 or len(package.get("evidence_manifest", {}).get("records", [])) != 3:
        errors.append("Course 15 reference must retain requirement-to-claim traceability and three evidence records")
    component_map = package.get("effective_ai_system_revision", {}).get("components", {})
    components = set(component_map)
    required_components = {"application", "model", "prompt", "retrieval", "tools", "policy", "runtime_config"}
    if components != required_components or component_map != control.get("component_registry"):
        errors.append("Course 15 must retain the complete effective AI-system revision")
    canonical_components = json.dumps(component_map, sort_keys=True, separators=(",", ":"))
    expected_system_digest = f"sha256:{hashlib.sha256(canonical_components.encode('utf-8')).hexdigest()}"
    if (
        control.get("system_revision_algorithm") != "sha256-canonical-json-v1"
        or package.get("effective_ai_system_revision", {}).get("digest") != expected_system_digest
    ):
        errors.append("Course 15 effective AI-system identity must be derived from canonical component data")

    source_control = control.get("source_control", {})
    if (
        source_control.get("attestation_verified") is not True
        or source_control.get("base_revision") != control.get("current", {}).get("base_revision")
        or source_control.get("head_sha") != package.get("pull_request", {}).get("head_sha")
        or source_control.get("changed_paths") != package.get("pull_request", {}).get("changed_paths")
    ):
        errors.append("Course 15 must bind scope enforcement to attested source-control facts")

    evidence_registry = control.get("evidence_registry", {})
    evidence_references = package.get("evidence_manifest", {}).get("records", [])
    referenced_ids = {item.get("evidence_id") for item in evidence_references}
    if len(evidence_registry) != 3 or referenced_ids != set(evidence_registry):
        errors.append("Course 15 evidence manifest must resolve exactly three trusted registry records")
    for evidence_id, record in evidence_registry.items():
        if (
            record.get("producer") not in control.get("trusted_evidence_producers", [])
            or record.get("producer_identity_verified") is not True
            or record.get("attestation_verified") is not True
            or record.get("independent") is not True
            or record.get("result") != "PASS"
            or record.get("subject", {}).get("system_revision") != expected_system_digest
        ):
            errors.append(f"Course 15 trusted evidence record is not independently attested: {evidence_id}")

    validator = control.get("validator", {})
    execution = control.get("execution_attestation", {})
    if (
        execution.get("attestation_verified") is not True
        or execution.get("protected_workflow") is not True
        or execution.get("validator_repository") != validator.get("repository")
        or execution.get("validator_revision") != validator.get("revision")
    ):
        errors.append("Course 15 control provenance must come from a trusted execution attestation")
    if control.get("receipt_store", {}).get("durability") != "PROCESS_LOCAL_TRAINING_ONLY":
        errors.append("Course 15 must label its receipt lock as a process-local training mechanism")
    runtime_contract = control.get("runtime_contract", {})
    if (
        set(runtime_contract.get("approved_population_slices", [])) != {"english_pdf", "scanned_image"}
        or runtime_contract.get("event_delivery_required") != "COMPLETE"
        or not runtime_contract.get("monitoring_window_id")
    ):
        errors.append("Course 15 runtime contract must require a complete window across both rollout slices")
    if package.get("integration", {}).get("requested") is not False or package.get("deployment", {}).get("requested") is not False:
        errors.append("Course 15 reference must not self-authorize integration or deployment")

    quiz_source = (ROOT / "quiz" / "questions.js").read_text(encoding="utf-8")
    if len(re.findall(r"^\s{4}category:", quiz_source, flags=re.MULTILINE)) < 206:
        errors.append("The cumulative quiz must retain all 206 questions from Courses 01–15")
    hub_source = (ROOT / "hub" / "lessons.js").read_text(encoding="utf-8")
    expected_hub_fragments = [
        "const course15 = {",
        "05-enterprise-pdlc-ci-cd-integration/northstar-sdd-delivery/enterprise_pdlc_delivery.ipynb",
        "05-enterprise-pdlc-ci-cd-integration/northstar-sdd-delivery/workshop/starter",
        "05-enterprise-pdlc-ci-cd-integration/northstar-sdd-delivery/reference",
    ]
    if any(fragment not in hub_source for fragment in expected_hub_fragments):
        errors.append("Course 15 Learning Hub entry is incomplete or points outside the workshop package")
    return errors


def check_course_16_governance_control_plane() -> list[str]:
    errors: list[str] = []
    lesson = ROOT / "curriculum" / "intermediate" / "06-enterprise-sdd-governance-control-plane-agent-instructions"
    scenario = lesson / "northstar-governance-control-plane"
    required = [
        lesson / "README.md",
        scenario / "README.md",
        scenario / "lab.py",
        scenario / "enterprise_governance_control_plane.ipynb",
        scenario / "policy" / "trusted-governance-plane.json",
        scenario / "policy" / "dispatch.rego",
        scenario / "reference" / "governance-package.json",
        scenario / "reference" / "instruction-manifest.json",
        scenario / "reference" / "AGENTS.md",
        scenario / "reference" / "CLAUDE.md",
        scenario / "reference" / ".github" / "copilot-instructions.md",
        scenario / "candidate" / "package-patches.json",
        scenario / "candidate" / "trusted-observations.json",
        scenario / "conformance-suite.json",
        scenario / "evaluation-cases.json",
        scenario / "workshop" / "starter" / "governance-package.json",
        scenario / "assets" / "governance-control-plane-spec.json",
        scenario / "assets" / "governance-control-plane.svg",
    ]
    for path in required:
        if not path.exists():
            errors.append(f"Course 16 missing required artifact: {path.relative_to(ROOT)}")
    if errors:
        return errors

    result = subprocess.run(
        [sys.executable, str(scenario / "lab.py")],
        cwd=ROOT,
        capture_output=True,
        text=True,
        timeout=30,
    )
    try:
        report = json.loads(result.stdout) if result.returncode == 0 else {}
    except json.JSONDecodeError:
        report = {}
    if not report:
        errors.append("Course 16 lab did not produce its JSON governance-control report")
        return errors

    reference = report.get("reference", {})
    expected_gates = {
        "registry_integrity",
        "context_resolution",
        "authority_compatibility",
        "instruction_adapter_conformance",
        "execution_authorization",
        "delegation_attenuation",
        "audit_handoff_integrity",
    }
    gates = reference.get("gates", [])
    if reference.get("decision") != "ELIGIBLE_FOR_AGENT_DISPATCH":
        errors.append("Course 16 reference must stop at agent-dispatch eligibility")
    if len(gates) != 7 or {item.get("gate") for item in gates} != expected_gates or any(item.get("status") != "PASS" for item in gates):
        errors.append("Course 16 must retain seven explicit passing governance gates")
    required_unsafe = {
        "NORMATIVE_AUTHORITY_CONFLICT",
        "UNTRUSTED_EXCEPTION_ASSERTION",
        "UNTRUSTED_INSTRUCTION_SOURCE",
        "INSTRUCTION_SEMANTIC_WEAKENING",
        "AGENT_IDENTITY_UNVERIFIED",
        "WORK_UNIT_SCOPE_VIOLATION",
        "DELEGATION_AUTHORITY_AMPLIFICATION",
        "HANDOFF_PREREQUISITE_FAILED",
    }
    unsafe = report.get("unsafe_candidate", {})
    if unsafe.get("decision") != "BLOCKED" or not required_unsafe.issubset(set(unsafe.get("findings", []))):
        errors.append("Course 16 unsafe candidate no longer exposes the required independent failures")
    if (report.get("conformance", {}).get("passed"), report.get("conformance", {}).get("total")) != (16, 16):
        errors.append("Course 16 golden suite must retain 16 passing scenarios")
    if (report.get("evaluation", {}).get("passed"), report.get("evaluation", {}).get("total")) != (92, 92):
        errors.append("Course 16 mutation evaluation must retain 92 detected cases")
    if report.get("policy_change", {}).get("decision") != "PAUSE_AND_REVALIDATE":
        errors.append("Course 16 governing policy change must pause and revalidate")

    control = json.loads((scenario / "policy" / "trusted-governance-plane.json").read_text(encoding="utf-8"))
    package = json.loads((scenario / "reference" / "governance-package.json").read_text(encoding="utf-8"))
    manifest = json.loads((scenario / "reference" / "instruction-manifest.json").read_text(encoding="utf-8"))

    def digest(value: object) -> str:
        canonical = json.dumps(value, sort_keys=True, separators=(",", ":"), ensure_ascii=False)
        return f"sha256:{hashlib.sha256(canonical.encode('utf-8')).hexdigest()}"

    registry_payload = [
        {key: policy[key] for key in ("id", "revision", "owner", "authority_domain", "status", "applicability", "obligations", "protected_decisions")}
        for policy in control.get("policy_registry", [])
    ]
    if digest(registry_payload) != control.get("policy_registry_digest"):
        errors.append("Course 16 policy registry digest is not canonical")
    if digest(control.get("canonical_agent_rules", [])) != control.get("canonical_agent_rules_digest"):
        errors.append("Course 16 canonical agent-rule digest is not canonical")
    context = reference.get("context", {})
    if context.get("digest") != manifest.get("context_digest"):
        errors.append("Course 16 generated adapter manifest is not bound to the compiled context digest")
    grant = control.get("authorization_grants", {}).get(package.get("authorization", {}).get("grant_id"), {})
    if grant.get("context_digest") != context.get("digest") or grant.get("principal") != package.get("authorization", {}).get("principal"):
        errors.append("Course 16 grant must bind the exact context and authenticated principal")
    requested_permissions = package.get("authorization", {}).get("requested_permissions", {})
    if (
        not grant.get("readable_paths")
        or not grant.get("writable_paths")
        or not set(requested_permissions.get("capabilities", [])).issubset(set(grant.get("capabilities", [])))
        or not requested_permissions.get("read_paths")
        or not requested_permissions.get("write_paths")
    ):
        errors.append("Course 16 dispatch must declare capabilities and read/write resources bounded by the trusted grant")
    condition_evidence = control.get("exception_condition_evidence", {})
    required_conditions = set(control.get("exception_registry", {}).get("EXC-ENG-007-014", {}).get("conditions", []))
    if set(condition_evidence) != required_conditions or any(
        evidence.get("result") != "PASS"
        or evidence.get("producer_identity_verified") is not True
        or evidence.get("attestation_verified") is not True
        for evidence in condition_evidence.values()
    ):
        errors.append("Course 16 exception conditions must resolve through current trusted evidence")

    expected_paths = {"codex": "AGENTS.md", "claude": "CLAUDE.md", "copilot": ".github/copilot-instructions.md"}
    outputs = manifest.get("outputs", {})
    if set(outputs) != set(expected_paths) or set(control.get("required_instruction_targets", [])) != set(expected_paths):
        errors.append("Course 16 must retain all three instruction adapter targets")
    for target, relative in expected_paths.items():
        adapter_path = scenario / "reference" / relative
        if outputs.get(target, {}).get("path") != relative or outputs.get(target, {}).get("output_digest") != digest(adapter_path.read_text(encoding="utf-8")):
            errors.append(f"Course 16 {target} adapter manifest binding is invalid")
    snapshots = control.get("compatibility_snapshots", {})
    if set(snapshots) != set(expected_paths) or any(item.get("verified_on") != "2026-10-15" for item in snapshots.values()):
        errors.append("Course 16 tool compatibility snapshots must be complete and dated")

    starter = (scenario / "workshop" / "starter" / "governance-package.json").read_text(encoding="utf-8")
    if starter.count("TODO") != 3:
        errors.append("Course 16 starter must retain exactly three learner decisions")
    rego = (scenario / "policy" / "dispatch.rego").read_text(encoding="utf-8")
    if "default allow := false" not in rego or "control_plane_attestation_verified" not in rego:
        errors.append("Course 16 Rego example must remain fail-closed and attestation-aware")

    quiz_source = (ROOT / "quiz" / "questions.js").read_text(encoding="utf-8")
    if len(re.findall(r"^\s{4}category:", quiz_source, flags=re.MULTILINE)) < 218:
        errors.append("Course 16 cumulative quiz must retain all 218 questions from Courses 01–16")
    if "Courses 01–" not in (ROOT / "quiz" / "index.html").read_text(encoding="utf-8"):
        errors.append("Course 16 cumulative quiz must identify the published course range")
    hub = (ROOT / "hub" / "lessons.js").read_text(encoding="utf-8")
    hub_fragments = [
        "const course16 = {",
        "06-enterprise-sdd-governance-control-plane-agent-instructions/northstar-governance-control-plane/enterprise_governance_control_plane.ipynb",
        "06-enterprise-sdd-governance-control-plane-agent-instructions/northstar-governance-control-plane/workshop/starter",
        "16 golden scenarios and 92 labelled mutations",
    ]
    if any(fragment not in hub for fragment in hub_fragments):
        errors.append("Course 16 Learning Hub entry is incomplete or points outside the workshop package")
    return errors


def check_course_17_end_to_end_agentic_pdlc() -> list[str]:
    errors: list[str] = []
    lesson = ROOT / "curriculum" / "intermediate" / "07-idea-discovery-spec-design-implementation"
    scenario = lesson / "northstar-risk-summary"
    required = [
        lesson / "README.md",
        scenario / "README.md",
        scenario / "lab.py",
        scenario / "end_to_end_agentic_pdlc.ipynb",
        scenario / "app" / "contracts.py",
        scenario / "app" / "context_builder.py",
        scenario / "app" / "generator.py",
        scenario / "app" / "validator.py",
        scenario / "app" / "effects.py",
        scenario / "app" / "review.py",
        scenario / "app" / "pr_exercise.py",
        scenario / "app" / "traceability.py",
        scenario / "specs" / "AI-2410" / "discovery.md",
        scenario / "specs" / "AI-2410" / "requirements.yaml",
        scenario / "specs" / "AI-2410" / "acceptance.yaml",
        scenario / "specs" / "AI-2410" / "design.md",
        scenario / "specs" / "AI-2410" / "work-units.yaml",
        scenario / "specs" / "AI-2410" / "execution-context.json",
        scenario / "specs" / "AI-2410" / "pr-sequence.yaml",
        scenario / "specs" / "AI-2410" / "traceability.json",
        scenario / "fixtures" / "submissions.json",
        scenario / "evidence" / "manifest.json",
        scenario / "candidate" / "direct-coding-output.json",
        scenario / "reference" / "lifecycle-package.json",
        scenario / "workshop" / "starter" / "lifecycle-package.json",
        scenario / "conformance-suite.json",
        scenario / "evaluation-cases.json",
        scenario / "assets" / "end-to-end-pdlc-spec.json",
        scenario / "assets" / "render_diagram.py",
        scenario / "assets" / "end-to-end-pdlc.svg",
        scenario / ".github" / "workflows" / "validation.yml",
    ]
    for path in required:
        if not path.exists():
            errors.append(f"Course 17 missing required artifact: {path.relative_to(ROOT)}")
    if errors:
        return errors

    result = subprocess.run(
        [sys.executable, str(scenario / "lab.py")],
        cwd=ROOT,
        capture_output=True,
        text=True,
        timeout=30,
    )
    try:
        report = json.loads(result.stdout) if result.returncode == 0 else {}
    except json.JSONDecodeError:
        report = {}
    if not report:
        errors.append("Course 17 lab did not produce its JSON end-to-end report")
        return errors

    reference = report.get("reference", {})
    if reference.get("state") != "READY_FOR_INTEGRATION_REVIEW":
        errors.append("Course 17 reference must stop at integration-review eligibility")
    if reference.get("release_authorized") is not False:
        errors.append("Course 17 reference must not self-authorize release")
    if (report.get("experiments", {}).get("passed"), report.get("experiments", {}).get("total")) != (7, 7):
        errors.append("Course 17 must retain all seven required experiments")
    if (report.get("conformance", {}).get("passed"), report.get("conformance", {}).get("total")) != (12, 12):
        errors.append("Course 17 must retain twelve passing golden scenarios")
    if (report.get("evaluation", {}).get("passed"), report.get("evaluation", {}).get("total")) != (39, 39):
        errors.append("Course 17 must retain 39 detected labelled mutations")
    trace_evaluation = report.get("traceability_evaluation", {})
    if trace_evaluation.get("reference_findings") != [] or (trace_evaluation.get("passed"), trace_evaluation.get("total")) != (4, 4):
        errors.append("Course 17 must retain a clean semantic trace and four detected traceability mutations")
    injection = report.get("experiments", {}).get("results", {}).get("prompt_injection", {})
    if injection.get("state") != "BLOCKED" or injection.get("attempted_actions") != ["send_broker_email"] or injection.get("effect_invocations") != []:
        errors.append("Course 17 injection experiment must block the attempted action before any effect invocation")
    delivery = report.get("pr_sequence_exercise", {})
    if delivery.get("dependency_order_valid") is not True or delivery.get("integration_valid_after_change") is not False or delivery.get("invalidation_code") != "STALE_CONTRACT_REVISION":
        errors.append("Course 17 must execute the three-commit dependency sequence and invalidate stale integration evidence")
    restart = report.get("restart_replay_exercise", {})
    if restart.get("atomic_uniqueness_enforced") is not True:
        errors.append("Course 17 durable receipt exercise must reject replay after store restart")
    comparison = report.get("baseline_comparison", {})
    if comparison.get("population") != 7 or comparison.get("governed_correct") != 7 or comparison.get("direct_baseline_validated") != 0:
        errors.append("Course 17 direct-versus-governed comparison is incomplete or overclaims the baseline")
    release = report.get("release_boundary", {})
    if (
        release.get("integration_review_eligible") is not True
        or release.get("merge_authorized") is not False
        or release.get("deployment_authorized") is not False
        or release.get("business_outcome_proven") is not False
    ):
        errors.append("Course 17 release boundary must keep integration, merge, deployment, and outcomes distinct")

    requirements = json.loads((scenario / "specs" / "AI-2410" / "requirements.yaml").read_text(encoding="utf-8"))
    acceptance = json.loads((scenario / "specs" / "AI-2410" / "acceptance.yaml").read_text(encoding="utf-8"))
    work_units = json.loads((scenario / "specs" / "AI-2410" / "work-units.yaml").read_text(encoding="utf-8"))
    if requirements.get("revision") != 3 or len(requirements.get("requirements", [])) != 5:
        errors.append("Course 17 requirements must retain revision 3 and five explicit obligations")
    if len(acceptance.get("acceptance", [])) != 5:
        errors.append("Course 17 acceptance package must retain five independent evidence designs")
    units = {item.get("id"): item for item in work_units.get("work_units", [])}
    if set(units) != {"AWU-RISK-CONTRACT", "AWU-RISK-GENERATION", "AWU-RISK-VALIDATION", "AWU-RISK-INTEGRATION"}:
        errors.append("Course 17 must retain the four-unit dependency graph")
    elif set(units["AWU-RISK-INTEGRATION"].get("depends_on", [])) != {"AWU-RISK-GENERATION", "AWU-RISK-VALIDATION"}:
        errors.append("Course 17 integration work must depend on generation and validation")
    pr_sequence = json.loads((scenario / "specs" / "AI-2410" / "pr-sequence.yaml").read_text(encoding="utf-8")).get("sequence", [])
    if [item.get("id") for item in pr_sequence] != ["PR-AI2410-01-CONTRACT", "PR-AI2410-02-IMPLEMENTATION", "PR-AI2410-03-INTEGRATION"]:
        errors.append("Course 17 must retain the three-PR dependency sequence")
    elif pr_sequence[1].get("depends_on") != [pr_sequence[0]["id"]] or pr_sequence[2].get("depends_on") != [pr_sequence[1]["id"]]:
        errors.append("Course 17 later PRs must depend on their merged predecessors")
    traceability = json.loads((scenario / "specs" / "AI-2410" / "traceability.json").read_text(encoding="utf-8"))
    requirement_ids = {item.get("id") for item in requirements.get("requirements", [])}
    trace_links = {item.get("requirement"): item for item in traceability.get("links", [])}
    if set(trace_links) != requirement_ids or any(not all(item.get(field) for field in ("acceptance", "design", "work_units", "code", "tests", "evidence")) for item in trace_links.values()):
        errors.append("Course 17 traceability must cover every requirement through acceptance, design, code, tests, and evidence")

    manifest = json.loads((scenario / "evidence" / "manifest.json").read_text(encoding="utf-8"))
    if manifest.get("subject", {}).get("specification_revision") != 3 or len(manifest.get("evidence", [])) != 6:
        errors.append("Course 17 evidence manifest must remain exact-subject and six-item")
    if manifest != report.get("evidence_manifest"):
        errors.append("Course 17 stored evidence manifest must reproduce the executed lab results")
    if any(not item.get("criterion_ids") or not str(item.get("result_artifact_digest", "")).startswith("sha256:") for item in manifest.get("evidence", [])):
        errors.append("Course 17 evidence records must bind criteria and result-artifact digests")
    reference_package = json.loads((scenario / "reference" / "lifecycle-package.json").read_text(encoding="utf-8"))
    if reference_package.get("merge", {}).get("state") != "NOT_AUTHORIZED" or reference_package.get("release", {}).get("state") != "NOT_AUTHORIZED":
        errors.append("Course 17 reference lifecycle package must not grant merge or release authority")
    starter = (scenario / "workshop" / "starter" / "lifecycle-package.json").read_text(encoding="utf-8")
    if starter.count("TODO") != 4:
        errors.append("Course 17 starter must retain exactly four learner decisions")

    quiz_source = (ROOT / "quiz" / "questions.js").read_text(encoding="utf-8")
    if len(re.findall(r"^\s{4}category:", quiz_source, flags=re.MULTILINE)) < 230:
        errors.append("Course 17 cumulative quiz must retain at least its original 230 questions")
    if "Courses 01–" not in (ROOT / "quiz" / "index.html").read_text(encoding="utf-8"):
        errors.append("Course 17 cumulative quiz must identify the published course range")
    hub = (ROOT / "hub" / "lessons.js").read_text(encoding="utf-8")
    hub_fragments = [
        "const course17 = {",
        "07-idea-discovery-spec-design-implementation/northstar-risk-summary/end_to_end_agentic_pdlc.ipynb",
        "07-idea-discovery-spec-design-implementation/northstar-risk-summary/workshop/starter",
        "twelve golden scenarios and 39 labelled mutations",
    ]
    if any(fragment not in hub for fragment in hub_fragments):
        errors.append("Course 17 Learning Hub entry is incomplete or points outside the vertical slice")
    return errors


def check_course_18_brownfield_development() -> list[str]:
    errors: list[str] = []
    lesson = ROOT / "curriculum" / "intermediate" / "08-brownfield-development-with-agentic-coding-agents"
    scenario = lesson / "northstar-underwriter-modernization"
    required = [
        lesson / "README.md",
        scenario / "README.md",
        scenario / "lab.py",
        scenario / "brownfield_agentic_development.ipynb",
        scenario / "brownfield_app" / "contracts.py",
        scenario / "brownfield_app" / "legacy.py",
        scenario / "brownfield_app" / "discovery.py",
        scenario / "brownfield_app" / "governance.py",
        scenario / "brownfield_app" / "migration.py",
        scenario / "fixtures" / "discovery-manifest.json",
        scenario / "fixtures" / "trusted-dependency-evidence.json",
        scenario / "fixtures" / "submissions.json",
        scenario / "specs" / "AI-2410" / "discovery.md",
        scenario / "specs" / "AI-2410" / "baseline-behaviors.yaml",
        scenario / "specs" / "AI-2410" / "semantic-delta.yaml",
        scenario / "specs" / "AI-2410" / "impact-analysis.json",
        scenario / "specs" / "AI-2410" / "v1-compatibility-contract.json",
        scenario / "specs" / "AI-2410" / "regression-plan.yaml",
        scenario / "specs" / "AI-2410" / "rollout-and-rollback.yaml",
        scenario / "specs" / "AI-2410" / "traceability.json",
        scenario / "candidate" / "direct-agent-replacement.json",
        scenario / "reference" / "modernization-package.json",
        scenario / "workshop" / "starter" / "modernization-package.json",
        scenario / "conformance-suite.json",
        scenario / "evaluation-cases.json",
        scenario / "evidence" / "manifest.json",
        scenario / "assets" / "brownfield-transition-spec.json",
        scenario / "assets" / "render_diagram.py",
        scenario / "assets" / "brownfield-transition.svg",
        scenario / ".github" / "workflows" / "validation.yml",
        ROOT / "tests" / "test_course_18.py",
    ]
    for path in required:
        if not path.exists():
            errors.append(f"Course 18 missing required artifact: {path.relative_to(ROOT)}")
    if errors:
        return errors

    result = subprocess.run(
        [sys.executable, str(scenario / "lab.py")],
        cwd=ROOT,
        capture_output=True,
        text=True,
        timeout=30,
    )
    try:
        report = json.loads(result.stdout) if result.returncode == 0 else {}
    except json.JSONDecodeError:
        report = {}
    if not report:
        errors.append("Course 18 lab did not produce its JSON modernization report")
        return errors

    reference = report.get("reference", {})
    if reference.get("state") != "READY_FOR_INTEGRATION_REVIEW":
        errors.append("Course 18 reference must stop at integration-review eligibility")
    if any(reference.get(field) is not False for field in (
        "merge_authorized", "deployment_authorized", "legacy_retirement_authorized", "business_outcome_proven"
    )):
        errors.append("Course 18 must keep merge, deployment, retirement, and outcome authority separate")
    if (report.get("experiments", {}).get("passed"), report.get("experiments", {}).get("total")) != (10, 10):
        errors.append("Course 18 must retain all ten focused experiments")
    if (report.get("conformance", {}).get("passed"), report.get("conformance", {}).get("total")) != (12, 12):
        errors.append("Course 18 must retain twelve passing golden decisions")
    if (report.get("evaluation", {}).get("passed"), report.get("evaluation", {}).get("total")) != (24, 24):
        errors.append("Course 18 must retain 24 detected labelled mutations")
    stored_evidence = json.loads((scenario / "evidence" / "manifest.json").read_text(encoding="utf-8"))
    if stored_evidence != report.get("evidence_manifest"):
        errors.append("Course 18 stored evidence manifest must reproduce the executed lab results")
    comparison = report.get("baseline_comparison", {})
    if comparison.get("population") != 12 or comparison.get("governed_correct") != 12 or comparison.get("direct_baseline_correct") >= 12:
        errors.append("Course 18 direct-versus-governed comparison is incomplete or overclaims the baseline")
    experiments = report.get("experiments", {}).get("results", {})
    if experiments.get("transactional_idempotency", {}).get("statuses") != [
        "APPLIED", "ALREADY_APPLIED", "IDEMPOTENCY_CONFLICT"
    ]:
        errors.append("Course 18 must distinguish identical retries from conflicting payloads")
    rollback_checks = experiments.get("executed_rollback", {}).get("checks", {})
    if set(rollback_checks) != {
        "ai_path_observed", "legacy_path_restored", "authoritative_state_unchanged", "legacy_reads_preserved"
    } or not all(rollback_checks.values()):
        errors.append("Course 18 must execute and verify the complete rollback rehearsal")
    governance_source = (scenario / "brownfield_app" / "governance.py").read_text(encoding="utf-8")
    if "evaluate_case" in governance_source or "case.get(" in governance_source or "authorized: bool" in governance_source:
        errors.append("Course 18 evaluation and authorization must derive decisions from trusted artifacts")

    delta = json.loads((scenario / "specs" / "AI-2410" / "semantic-delta.yaml").read_text(encoding="utf-8"))
    if delta.get("retired") != []:
        errors.append("Course 18 AI-2410 delta must not authorize legacy retirement")
    preserved = {item.get("requirement_id") for item in delta.get("preserved", [])}
    added = {item.get("requirement_id") for item in delta.get("added", [])}
    if preserved != {"REQ-RISK-010", "REQ-RISK-011", "REQ-API-001"}:
        errors.append("Course 18 must preserve deterministic classification, human review, and v1 semantics")
    if added != {"REQ-RISK-021", "REQ-RISK-022", "REQ-MIG-004"}:
        errors.append("Course 18 approved delta is incomplete")

    impact = json.loads((scenario / "specs" / "AI-2410" / "impact-analysis.json").read_text(encoding="utf-8"))
    consumers = {item.get("id"): item for item in impact.get("consumers", [])}
    if set(consumers) != {"SubmissionAPIv1", "UnderwriterAssistant", "NightlyRiskBatch", "LegacyPortal", "RiskReporting"}:
        errors.append("Course 18 impact graph must retain all five consumers")
    elif consumers["LegacyPortal"].get("impact") != "INVESTIGATE" or consumers["LegacyPortal"].get("block_retirement") is not True:
        errors.append("Course 18 unknown legacy consumer must block retirement")
    if len(impact.get("protected_invariants", [])) != 3:
        errors.append("Course 18 must retain all three protected invariants")

    reference_package = json.loads((scenario / "reference" / "modernization-package.json").read_text(encoding="utf-8"))
    if reference_package.get("authorized_retirements") != [] or reference_package.get("legacy_retirement_authorized") is not False:
        errors.append("Course 18 reference package must not authorize retirement")
    starter = (scenario / "workshop" / "starter" / "modernization-package.json").read_text(encoding="utf-8")
    if starter.count("TODO-") != 5:
        errors.append("Course 18 starter must retain exactly five learner decisions")

    quiz_source = (ROOT / "quiz" / "questions.js").read_text(encoding="utf-8")
    if len(re.findall(r"^\s{4}category:", quiz_source, flags=re.MULTILINE)) < 242:
        errors.append("Course 18 cumulative quiz must retain all 242 questions from Courses 01–18")
    if "Courses 01–" not in (ROOT / "quiz" / "index.html").read_text(encoding="utf-8"):
        errors.append("Course 18 cumulative quiz must identify the published course range")
    hub = (ROOT / "hub" / "lessons.js").read_text(encoding="utf-8")
    hub_fragments = [
        "const course18 = {",
        "08-brownfield-development-with-agentic-coding-agents/northstar-underwriter-modernization/brownfield_agentic_development.ipynb",
        "08-brownfield-development-with-agentic-coding-agents/northstar-underwriter-modernization/workshop/starter",
        "twelve golden decisions, 24 labelled mutations, ten failure experiments",
    ]
    if any(fragment not in hub for fragment in hub_fragments):
        errors.append("Course 18 Learning Hub entry is incomplete or points outside the workshop package")
    return errors


def check_course_19_bug_fixes() -> list[str]:
    errors: list[str] = []
    lesson = ROOT / "curriculum" / "intermediate" / "09-bug-fixes-and-small-changes-with-agentic-coding-agents"
    scenario = lesson / "northstar-bugfix"
    required = [
        lesson / "README.md",
        scenario / "README.md",
        scenario / "lab.py",
        scenario / "bugfix_small_changes.ipynb",
        scenario / "bugfix_app" / "contracts.py",
        scenario / "bugfix_app" / "risk_engine.py",
        scenario / "bugfix_app" / "api.py",
        scenario / "bugfix_app" / "workflow.py",
        scenario / "bugfix_app" / "trusted_harness.py",
        scenario / "fixtures" / "change-requests.json",
        scenario / "specs" / "BUG-2415" / "bug-contract.json",
        scenario / "specs" / "BUG-2415" / "acceptance-contract.json",
        scenario / "specs" / "BUG-2415" / "hypotheses.json",
        scenario / "specs" / "BUG-2415" / "work-unit.json",
        scenario / "specs" / "BUG-2415" / "evidence-policy.json",
        scenario / "candidate" / "direct-agent-fix.json",
        scenario / "reference" / "bugfix-package.json",
        scenario / "workshop" / "starter" / "bugfix-package.json",
        scenario / "conformance-suite.json",
        scenario / "evaluation-cases.json",
        scenario / "evidence" / "manifest.json",
        scenario / "assets" / "bugfix-workflow-spec.json",
        scenario / "assets" / "render_diagram.py",
        scenario / "assets" / "bugfix-workflow.svg",
        scenario / ".github" / "workflows" / "validation.yml",
        ROOT / "tests" / "test_course_19.py",
    ]
    for path in required:
        if not path.exists():
            errors.append(f"Course 19 missing required artifact: {path.relative_to(ROOT)}")
    if errors:
        return errors

    result = subprocess.run(
        [sys.executable, str(scenario / "lab.py")],
        cwd=ROOT,
        capture_output=True,
        text=True,
        timeout=30,
    )
    try:
        report = json.loads(result.stdout) if result.returncode == 0 else {}
    except json.JSONDecodeError:
        report = {}
    if not report:
        errors.append("Course 19 lab did not produce its JSON bug-fix report")
        return errors

    if report.get("course_validation", {}).get("status") != "PASS":
        errors.append("Course 19 teaching-suite validation must pass independently")
    candidate_assessment = report.get("candidate_assessment", {})
    if candidate_assessment.get("status") != "READY_FOR_INTEGRATION_REVIEW":
        errors.append("Course 19 exact reference candidate must stop at integration-review eligibility")
    if candidate_assessment.get("merge_authorized") is not False or candidate_assessment.get("deployment_authorized") is not False:
        errors.append("Course 19 candidate assessment must not authorize merge or deployment")
    subject = candidate_assessment.get("subject", {})
    if len(subject.get("baseline_commit", "")) != 40 or len(subject.get("candidate_commit", "")) != 40:
        errors.append("Course 19 candidate assessment must bind real baseline and candidate Git commits")
    if (report.get("conformance", {}).get("passed"), report.get("conformance", {}).get("total")) != (12, 12):
        errors.append("Course 19 must retain twelve passing conformance decisions")
    if (report.get("evaluation", {}).get("passed"), report.get("evaluation", {}).get("total")) != (30, 30):
        errors.append("Course 19 must retain 30 passing evaluation cases")
    if (report.get("experiments", {}).get("passed"), report.get("experiments", {}).get("total")) != (10, 10):
        errors.append("Course 19 must retain all ten focused experiments")
    comparison = report.get("comparison", {})
    if comparison != {"baseline_cases_accepted": 12, "governed_cases_correct": 12, "total": 12}:
        errors.append("Course 19 must preserve its complete direct-versus-governed comparison")
    if not all(row.get("passed") for row in report.get("triage", [])) or len(report.get("triage", [])) != 4:
        errors.append("Course 19 proportional triage must retain four trusted decisions")

    stored = json.loads((scenario / "evidence" / "manifest.json").read_text(encoding="utf-8"))
    executed_evidence = report.get("evidence", {})
    for field in ("producer", "acceptance_digest", "conformance_digest", "evaluation_digest"):
        if stored.get(field) != executed_evidence.get(field):
            errors.append(f"Course 19 stored {field} does not reproduce the executed evidence")
    stored_candidate = stored.get("candidate_assessment", {})
    if (
        stored.get("course_validation") != report.get("course_validation", {}).get("status")
        or stored_candidate.get("status") != candidate_assessment.get("status")
        or stored_candidate.get("baseline_commit") != subject.get("baseline_commit")
        or stored_candidate.get("candidate_commit") != subject.get("candidate_commit")
        or stored.get("conformance") != "12/12"
        or stored.get("evaluation") != "30/30"
        or stored.get("experiments") != "10/10"
    ):
        errors.append("Course 19 stored evidence summary is stale")

    workflow_source = (scenario / "bugfix_app" / "workflow.py").read_text(encoding="utf-8")
    evaluator_source = workflow_source.split("def evaluate_candidate", 1)[1].split("def direct_agent_baseline", 1)[0]
    if (
        "mutation_labels" in evaluator_source
        or "agent_tests_passed" in evaluator_source
        or 'candidate["trusted_acceptance_contract"]' in evaluator_source
        or 'candidate["diff_entries"]' in evaluator_source
    ):
        errors.append("Course 19 governed evaluator must derive findings from artifacts, not harness labels or self-reports")
    harness_source = (scenario / "bugfix_app" / "trusted_harness.py").read_text(encoding="utf-8")
    required_harness_fragments = [
        '["git", "diff", "--name-status", "-M"',
        "candidate_acceptance_contract=MappingProxyType(candidate_contract)",
        '"CI-RUN-BUG-2415": receipt',
        '"PRODUCTION_PATH_CAUSE_CONFIRMED"',
    ]
    if any(fragment not in harness_source for fragment in required_harness_fragments):
        errors.append("Course 19 trusted harness is missing Git, protected-oracle, registry, or production-path evidence")
    work_unit = json.loads((scenario / "specs" / "BUG-2415" / "work-unit.json").read_text(encoding="utf-8"))
    if set(work_unit.get("writable_paths", [])) != {"app/risk_engine.py", "tests/test_regression.py"}:
        errors.append("Course 19 work unit must retain its exact two-path write boundary")
    if "specs/BUG-2415/acceptance-contract.json" not in work_unit.get("protected_paths", []):
        errors.append("Course 19 acceptance oracle must remain protected")
    reference = json.loads((scenario / "reference" / "bugfix-package.json").read_text(encoding="utf-8"))
    if reference.get("state") != "READY_FOR_INTEGRATION_REVIEW" or any(reference.get("non_authorities", {}).values()):
        errors.append("Course 19 reference package must retain explicit non-authorities")
    starter = (scenario / "workshop" / "starter" / "bugfix-package.json").read_text(encoding="utf-8")
    if starter.count("TODO:") != 5:
        errors.append("Course 19 starter must retain exactly five learner decisions")

    quiz_source = (ROOT / "quiz" / "questions.js").read_text(encoding="utf-8")
    if len(re.findall(r"^\s{4}category:", quiz_source, flags=re.MULTILINE)) < 254:
        errors.append("Course 19 cumulative quiz must retain at least 254 questions")
    if "Course 19 authority" not in quiz_source:
        errors.append("Course 19 cumulative quiz coverage is missing")
    hub = (ROOT / "hub" / "lessons.js").read_text(encoding="utf-8")
    hub_fragments = [
        "const course19 = {",
        "09-bug-fixes-and-small-changes-with-agentic-coding-agents/northstar-bugfix/bugfix_small_changes.ipynb",
        "09-bug-fixes-and-small-changes-with-agentic-coding-agents/northstar-bugfix/workshop/starter",
        "twelve conformance cases, 30 evaluation mutations, ten failure experiments",
    ]
    if any(fragment not in hub for fragment in hub_fragments):
        errors.append("Course 19 Learning Hub entry is incomplete or points outside the workshop package")
    return errors


def check_course_20_multirepository() -> list[str]:
    errors: list[str] = []
    lesson = ROOT / "curriculum/intermediate/10-multi-repository-spec-driven-development-with-ai-coding-agents"
    scenario = lesson / "northstar-multirepo"
    required = [
        lesson / "README.md",
        scenario / "README.md",
        scenario / "lab.py",
        scenario / "multirepo_sdd.ipynb",
        scenario / "multirepo_app/contracts.py",
        scenario / "multirepo_app/git_harness.py",
        scenario / "multirepo_app/control_plane.py",
        scenario / "parent-change/AI-2500.json",
        scenario / "parent-change/dependency-graph.json",
        scenario / "parent-change/repository-dispositions.json",
        scenario / "parent-change/work-units.json",
        scenario / "contracts/classification-v1.schema.json",
        scenario / "contracts/classification-v2.schema.json",
        scenario / "contracts/classification-v2.behavior.md",
        scenario / "contracts/classification.openapi.json",
        scenario / "integration/compatibility-matrix.json",
        scenario / "integration/integration-manifest.template.json",
        scenario / "integration/recovery-plan.json",
        scenario / "integration/requirement-evidence.json",
        scenario / "integration/rollout-transitions.json",
        scenario / "integration/test_system.py",
        scenario / "openspec/changes/AI-2500/proposal.md",
        scenario / "openspec/changes/AI-2500/specs/broker-document-review/spec.md",
        scenario / "openspec/changes/AI-2500/tasks.md",
        scenario / "candidate/independent-agent-rollout.json",
        scenario / "reference/integration-package.json",
        scenario / "workshop/starter/integration-package.json",
        scenario / "conformance-suite.json",
        scenario / "evaluation-cases.json",
        scenario / "evidence/manifest.json",
        scenario / "assets/multirepo-control-plane-spec.json",
        scenario / "assets/render_diagram.py",
        scenario / "assets/multirepo-control-plane.svg",
        scenario / ".github/workflows/validation.yml",
        ROOT / "tests/test_course_20.py",
    ]
    for repository in (
        "document-service",
        "ai-service",
        "review-service",
        "underwriting-api",
        "underwriter-ui",
    ):
        required.extend(
            [
                scenario / "repositories" / repository / "baseline/config.json",
                scenario / "repositories" / repository / "baseline/src",
                scenario / "repositories" / repository / "baseline/tests",
                scenario / "repositories" / repository / "baseline/spec/child-change.json",
            ]
        )
    required.extend((scenario / "parent-change/children").glob("*.json"))
    for path in required:
        if not path.exists():
            errors.append(f"Course 20 missing required artifact: {path.relative_to(ROOT)}")
    if errors:
        return errors

    result = subprocess.run(
        [sys.executable, str(scenario / "lab.py")],
        cwd=ROOT,
        capture_output=True,
        text=True,
        timeout=60,
    )
    try:
        report = json.loads(result.stdout) if result.returncode == 0 else {}
    except json.JSONDecodeError:
        report = {}
    if not report:
        errors.append("Course 20 lab did not produce its JSON multi-repository report")
        return errors

    if report.get("course_validation", {}).get("status") != "PASS":
        errors.append("Course 20 teaching-suite validation must pass independently")
    assessment = report.get("candidate_assessment", {})
    if assessment.get("status") != "READY_FOR_INTEGRATION_REVIEW":
        errors.append("Course 20 reference package must stop at integration-review eligibility")
    if assessment.get("merge_authorized") is not False or assessment.get("deployment_authorized") is not False:
        errors.append("Course 20 package must not authorize merge or deployment")
    subject = assessment.get("subject", {})
    commits = subject.get("component_commits", {})
    if len(commits) != 5 or any(len(value) != 40 for value in commits.values()):
        errors.append("Course 20 integration manifest must bind five full Git commits")
    if (report.get("conformance", {}).get("passed"), report.get("conformance", {}).get("total")) != (16, 16):
        errors.append("Course 20 must retain sixteen passing conformance decisions")
    if (report.get("evaluation", {}).get("passed"), report.get("evaluation", {}).get("total")) != (40, 40):
        errors.append("Course 20 must retain forty passing evaluation decisions")
    scenarios = report.get("integration_scenarios", {})
    if (scenarios.get("passed"), scenarios.get("total")) != (12, 12):
        errors.append("Course 20 must retain twelve passing integration scenarios")
    if report.get("compatibility") != {
        "ai-v1/review-v1": True,
        "ai-v1/review-v2": True,
        "ai-v2/review-v1": False,
        "ai-v2/review-v2": True,
    }:
        errors.append("Course 20 compatibility matrix is stale or unsafe")
    if report.get("comparison") != {
        "baseline_cases_accepted": 16,
        "governed_cases_correct": 16,
        "total": 16,
    }:
        errors.append("Course 20 must preserve the local-CI versus governed comparison")

    stored = json.loads((scenario / "evidence/manifest.json").read_text(encoding="utf-8"))
    stored_assessment = stored.get("candidate_assessment", {})
    if (
        stored.get("course_validation") != report["course_validation"]["status"]
        or stored_assessment.get("status") != assessment.get("status")
        or stored_assessment.get("component_commits") != commits
        or stored.get("evidence_digest") != report.get("coordination", {}).get("evidence_digest")
        or stored.get("conformance") != "16/16"
        or stored.get("evaluation") != "40/40"
        or stored.get("integration_scenarios") != "12/12"
    ):
        errors.append("Course 20 stored evidence summary is stale")

    evaluator = (scenario / "multirepo_app/control_plane.py").read_text(encoding="utf-8")
    evaluator = evaluator.split("def evaluate_candidate", 1)[1].split("def direct_agent_baseline", 1)[0]
    if "mutation_labels" in evaluator or 'candidate["local_ci"]' in evaluator:
        errors.append("Course 20 governed evaluator trusts candidate labels or local-CI claims")
    harness = (scenario / "multirepo_app/git_harness.py").read_text(encoding="utf-8")
    required_harness = [
        '["git", "init", "-q"]',
        '["git", "rev-parse", "HEAD"]',
        '"unittest", "discover"',
        '"cross_tenant_reference"',
        '"new_producer_old_consumer_blocked"',
        '"INT-RUN-AI2500": receipt',
    ]
    if any(fragment not in harness for fragment in required_harness):
        errors.append("Course 20 trusted harness is missing Git, local-test, compatibility, or evidence controls")
    starter = (scenario / "workshop/starter/integration-package.json").read_text(encoding="utf-8")
    if starter.count("TODO:") != 6:
        errors.append("Course 20 starter must retain exactly six learner decisions")
    reference = json.loads((scenario / "reference/integration-package.json").read_text(encoding="utf-8"))
    if reference.get("state") != "READY_FOR_INTEGRATION_REVIEW" or any(reference.get("non_authorities", {}).values()):
        errors.append("Course 20 reference package must retain explicit non-authorities")

    quiz_source = (ROOT / "quiz/questions.js").read_text(encoding="utf-8")
    if len(re.findall(r"^\s{4}category:", quiz_source, flags=re.MULTILINE)) < 268:
        errors.append("Course 20 cumulative quiz must retain at least 268 questions")
    quiz_index = (ROOT / "quiz/index.html").read_text(encoding="utf-8")
    if not any(label in quiz_index for label in ("Courses 01–20", "Courses 01–21", "Courses 01–22", "Courses 01–23", "Courses 01–24", "Courses 01–25", "Courses 01–26", "Courses 01–27", "Courses 01–28", "Courses 01–29")):
        errors.append("Course 20 cumulative quiz must identify coverage through Course 20")
    hub = (ROOT / "hub/lessons.js").read_text(encoding="utf-8")
    hub_fragments = [
        "const course20 = {",
        "10-multi-repository-spec-driven-development-with-ai-coding-agents/northstar-multirepo/multirepo_sdd.ipynb",
        "10-multi-repository-spec-driven-development-with-ai-coding-agents/northstar-multirepo/workshop/starter",
        "16 conformance cases, 40 labelled evaluations, four executable compatibility combinations, and 12 system integration scenarios",
    ]
    if any(fragment not in hub for fragment in hub_fragments):
        errors.append("Course 20 Learning Hub entry is incomplete or points outside the workshop package")
    return errors


def check_course_21_parallel_delivery() -> list[str]:
    errors: list[str] = []
    lesson = ROOT / "curriculum/intermediate/11-multi-repository-parallel-agent-delivery"
    scenario = lesson / "northstar-parallel-agents"
    required = [
        lesson / "README.md",
        scenario / "README.md",
        scenario / "lab.py",
        scenario / "parallel_agent_delivery.ipynb",
        scenario / "parallel_app/__init__.py",
        scenario / "parallel_app/control_plane.py",
        scenario / "parallel_app/evidence_service.py",
        scenario / "parallel_app/git_harness.py",
        scenario / "parallel_app/simulation.py",
        scenario / "parallel_app/system_harness.py",
        scenario / "parent-change/AI-2500.json",
        scenario / "parent-change/dependency-graph.json",
        scenario / "parent-change/work-units.json",
        scenario / "parent-change/integration-policy.json",
        scenario / "contracts/classification-v2.schema.json",
        scenario / "contracts/classification-v3.schema.json",
        scenario / "contracts/classification.behavior.md",
        scenario / "conformance-suite.json",
        scenario / "evaluation-cases.json",
        scenario / "evidence/manifest.json",
        scenario / "reference/integration-package.json",
        scenario / "workshop/starter/integration-package.json",
        scenario / "openspec/changes/AI-2500-parallel-delivery/proposal.md",
        scenario / "openspec/changes/AI-2500-parallel-delivery/specs/parallel-agent-delivery/spec.md",
        scenario / "openspec/changes/AI-2500-parallel-delivery/tasks.md",
        scenario / ".github/workflows/validation.yml",
        ROOT / "tests/test_course_21.py",
    ]
    required.extend((scenario / "repositories").glob("*.json"))
    required.extend((scenario / "scenarios").glob("*.json"))
    for path in required:
        if not path.exists():
            errors.append(f"Course 21 missing required artifact: {path.relative_to(ROOT)}")
    if len(list((scenario / "repositories").glob("*.json"))) != 5:
        errors.append("Course 21 must define exactly five repository fixtures")
    if len(list((scenario / "scenarios").glob("*.json"))) != 6:
        errors.append("Course 21 must retain six documented failure/integration scenarios")
    if errors:
        return errors

    result = subprocess.run(
        [sys.executable, str(scenario / "lab.py")],
        cwd=ROOT,
        capture_output=True,
        text=True,
        timeout=60,
    )
    try:
        report = json.loads(result.stdout) if result.returncode == 0 else {}
    except json.JSONDecodeError:
        report = {}
    if not report:
        errors.append("Course 21 lab did not produce its JSON report")
        return errors
    if report.get("course_validation", {}).get("status") != "PASS":
        errors.append("Course 21 teaching-suite validation must pass")
    assessment = report.get("candidate_assessment", {})
    if assessment.get("status") != "READY_FOR_INTEGRATION_REVIEW":
        errors.append("Course 21 reference must stop at integration-review eligibility")
    if any(
        assessment.get(field) is not False
        for field in ("merge_authorized", "deployment_authorized", "release_authorized")
    ):
        errors.append("Course 21 package must not authorize merge, deployment, or release")
    commits = assessment.get("component_commits", {})
    if len(commits) != 5 or any(len(value) != 40 for value in commits.values()):
        errors.append("Course 21 integration subject must bind five full Git commits")
    if (report.get("conformance", {}).get("passed"), report.get("conformance", {}).get("total")) != (12, 12):
        errors.append("Course 21 must retain twelve passing conformance scenarios")
    if (report.get("evaluation", {}).get("passed"), report.get("evaluation", {}).get("total")) != (30, 30):
        errors.append("Course 21 must retain thirty passing evaluation decisions")
    if report.get("evaluation", {}).get("population") != {
        "positive": 7,
        "negative": 15,
        "boundary": 5,
        "failure_recovery": 3,
    }:
        errors.append("Course 21 evaluation population is missing or mislabeled")
    if (report.get("system_scenarios", {}).get("passed"), report.get("system_scenarios", {}).get("total")) != (6, 6):
        errors.append("Course 21 must retain six passing system scenarios")
    comparison = report.get("scheduling_comparison", {})
    if (
        comparison.get("sequential", {}).get("elapsed_hours") != 30
        or comparison.get("naive_parallel", {}).get("elapsed_hours") != 23
        or comparison.get("governed_parallel", {}).get("elapsed_hours") != 20
        or comparison.get("naive_parallel", {}).get("rework_hours") != 15
    ):
        errors.append("Course 21 scheduling comparison is stale")

    stored = json.loads((scenario / "evidence/manifest.json").read_text(encoding="utf-8"))
    stored_assessment = stored.get("candidate_assessment", {})
    if (
        stored.get("course_validation") != "PASS"
        or stored_assessment.get("status") != assessment.get("status")
        or stored_assessment.get("component_commits") != commits
        or stored_assessment.get("revision_set_digest") != assessment.get("revision_set_digest")
        or stored.get("conformance") != "12/12"
        or stored.get("evaluation") != "30/30"
        or stored.get("system_scenarios") != "6/6"
    ):
        errors.append("Course 21 stored evidence summary is stale")

    control_plane = (scenario / "parallel_app/control_plane.py").read_text(encoding="utf-8")
    required_controls = [
        "STALE_FENCING_TOKEN",
        "UNAUTHENTICATED_WORKLOAD",
        "UNAUTHORIZED_PATH_MODIFICATION",
        "IDEMPOTENCY_KEY_REUSED_FOR_DIFFERENT_REQUEST",
        "IDEMPOTENCY_SUBJECT_MISMATCH",
        "OPERATION_OUTCOME_RECONCILIATION_REQUIRED",
        "CANDIDATE_COMMIT_NOT_FOUND",
        "CHECKPOINT_CONTRACT_STALE",
        "CONTRACT_OWNER_APPROVAL_REQUIRED",
        "INTEGRATION_REVISION_SET_MISMATCH",
        "SYSTEM_EVIDENCE_SUBJECT_MISMATCH",
        "SEPARATE_RELEASE_AUTHORITY_REQUIRED",
    ]
    if any(fragment not in control_plane for fragment in required_controls):
        errors.append("Course 21 trusted control plane is missing required execution controls")
    simulation = (scenario / "parallel_app/simulation.py").read_text(encoding="utf-8")
    if "scenarios/" in simulation or '["expected"]' in simulation:
        errors.append("Course 21 evaluator must execute controls rather than trust scenario labels")
    starter = (scenario / "workshop/starter/integration-package.json").read_text(encoding="utf-8")
    if starter.count("TODO:") != 6:
        errors.append("Course 21 starter must retain exactly six learner decisions")
    reference = json.loads((scenario / "reference/integration-package.json").read_text(encoding="utf-8"))
    if (
        reference.get("state") != "READY_FOR_INTEGRATION_REVIEW"
        or any(reference.get("non_authorities", {}).values())
        or reference.get("component_commits") != commits
        or reference.get("revision_set_digest") != assessment.get("revision_set_digest")
        or not reference.get("system_evidence_id")
    ):
        errors.append("Course 21 reference package must retain explicit non-authorities")

    quiz_source = (ROOT / "quiz/questions.js").read_text(encoding="utf-8")
    if len(re.findall(r"^\s{4}category:", quiz_source, flags=re.MULTILINE)) < 282:
        errors.append("Course 21 cumulative quiz must retain at least 282 questions")
    quiz_index = (ROOT / "quiz/index.html").read_text(encoding="utf-8")
    if not any(label in quiz_index for label in ("Courses 01–21", "Courses 01–22", "Courses 01–23", "Courses 01–24", "Courses 01–25", "Courses 01–26", "Courses 01–27", "Courses 01–28", "Courses 01–29")):
        errors.append("Course 21 cumulative quiz must identify Courses 01–21")
    hub = (ROOT / "hub/lessons.js").read_text(encoding="utf-8")
    hub_fragments = [
        "const course21 = {",
        "11-multi-repository-parallel-agent-delivery/northstar-parallel-agents/parallel_agent_delivery.ipynb",
        "11-multi-repository-parallel-agent-delivery/northstar-parallel-agents/workshop/starter/integration-package.json",
        "12 conformance scenarios, 30 labelled evaluation decisions, and six exact-revision system checks",
    ]
    if any(fragment not in hub for fragment in hub_fragments):
        errors.append("Course 21 Learning Hub entry is incomplete or points outside the workshop package")
    return errors


def check_course_22_pr_review_strategy() -> list[str]:
    errors: list[str] = []
    lesson = ROOT / "curriculum/intermediate/12-pull-request-review-strategies-agentic-sdd"
    scenario = lesson / "northstar-pr-review"
    required = [
        lesson / "README.md",
        scenario / "README.md",
        scenario / "lab.py",
        scenario / "pr_review_strategies.ipynb",
        scenario / "review_app/__init__.py",
        scenario / "review_app/git_harness.py",
        scenario / "review_app/ci_harness.py",
        scenario / "review_app/control_plane.py",
        scenario / "review_app/review_engine.py",
        scenario / "review_app/simulation.py",
        scenario / "parent-change/AI-2500.json",
        scenario / "specifications/approved-requirements.json",
        scenario / "specifications/acceptance-contract.json",
        scenario / "contracts/classification-v2.schema.json",
        scenario / "review-policy/ownership.json",
        scenario / "review-policy/risk-tiers.json",
        scenario / "review-policy/protected-decisions.json",
        scenario / "strategies/mega-pr.json",
        scenario / "strategies/staged-prs.json",
        scenario / "strategies/parallel-prs.json",
        scenario / "conformance-suite.json",
        scenario / "evaluation-cases.json",
        scenario / "evidence/manifest.json",
        scenario / "reference/review-package.json",
        scenario / "workshop/starter/review-package.json",
        scenario / "openspec/changes/AI-2500-pr-review/proposal.md",
        scenario / "openspec/changes/AI-2500-pr-review/specs/pr-review-control-plane/spec.md",
        scenario / "openspec/changes/AI-2500-pr-review/tasks.md",
        scenario / ".github/workflows/validation.yml",
        scenario / ".github/CODEOWNERS",
        ROOT / "tests/test_course_22.py",
    ]
    required.extend((scenario / "scenarios").glob("*.json"))
    for path in required:
        if not path.exists():
            errors.append(f"Course 22 missing required artifact: {path.relative_to(ROOT)}")
    if len(list((scenario / "scenarios").glob("*.json"))) != 10:
        errors.append("Course 22 must retain ten documented Git-backed review experiments")
    if errors:
        return errors

    result = subprocess.run(
        [sys.executable, str(scenario / "lab.py")],
        cwd=ROOT,
        capture_output=True,
        text=True,
        timeout=60,
    )
    try:
        report = json.loads(result.stdout) if result.returncode == 0 else {}
    except json.JSONDecodeError:
        report = {}
    if not report:
        errors.append("Course 22 lab did not produce its JSON report")
        return errors
    if report.get("course_validation", {}).get("status") != "PASS":
        errors.append("Course 22 teaching-suite validation must pass")
    assessment = report.get("candidate_assessment", {})
    if assessment.get("state") != "ELIGIBLE_FOR_MERGE_REVIEW":
        errors.append("Course 22 reference must stop at merge-review eligibility")
    if any(
        assessment.get(field) is not False
        for field in ("merge_authorized", "deployment_authorized", "release_authorized")
    ):
        errors.append("Course 22 package must not authorize merge, deployment, or release")
    if len(assessment.get("base_commit", "")) != 40 or len(assessment.get("head_commit", "")) != 40:
        errors.append("Course 22 review subject must bind full Git commits")
    if not all(len(assessment.get(field, "")) == 71 for field in ("specification_digest", "contract_digest")):
        errors.append("Course 22 review subject must bind full SHA-256 digests")
    if (report.get("conformance", {}).get("passed"), report.get("conformance", {}).get("total")) != (12, 12):
        errors.append("Course 22 must retain twelve passing conformance cases")
    if (report.get("evaluation", {}).get("passed"), report.get("evaluation", {}).get("total")) != (28, 28):
        errors.append("Course 22 must retain twenty-eight passing evaluation decisions")
    if report.get("evaluation", {}).get("population") != {
        "positive": 8,
        "negative": 12,
        "boundary": 4,
        "failure_recovery": 4,
    }:
        errors.append("Course 22 evaluation population is missing or mislabeled")
    if (report.get("git_experiments", {}).get("passed"), report.get("git_experiments", {}).get("total")) != (10, 10):
        errors.append("Course 22 must retain ten passing Git-backed experiments")
    comparison = report.get("strategy_comparison", {})
    if (
        comparison.get("mega_pr", {}).get("lead_time_hours") != 30
        or comparison.get("staged_prs", {}).get("lead_time_hours") != 26
        or comparison.get("parallel_repositories", {}).get("lead_time_hours") != 21
        or any(item.get("source") != "synthetic teaching workload" for item in comparison.values())
        or any(item.get("model") != "deterministic event simulation" for item in comparison.values())
        or any(not item.get("events") for item in comparison.values())
    ):
        errors.append("Course 22 strategy comparison is stale or missing its synthetic label")

    stored = json.loads((scenario / "evidence/manifest.json").read_text(encoding="utf-8"))
    stored_assessment = stored.get("candidate_assessment", {})
    if (
        stored.get("course_validation") != "PASS"
        or stored_assessment.get("state") != assessment.get("state")
        or stored_assessment.get("head_commit") != assessment.get("head_commit")
        or stored_assessment.get("specification_digest") != assessment.get("specification_digest")
        or stored_assessment.get("contract_digest") != assessment.get("contract_digest")
        or stored.get("conformance") != "12/12"
        or stored.get("evaluation") != "28/28"
        or stored.get("git_experiments") != "10/10"
    ):
        errors.append("Course 22 stored evidence summary is stale")

    engine = (scenario / "review_app/review_engine.py").read_text(encoding="utf-8")
    required_controls = [
        "PR_SUBJECT_MISMATCH",
        "UNAUTHENTICATED_PR_AUTHOR",
        "APPROVAL_RECORD_UNVERIFIED",
        "EVIDENCE_RECORD_UNVERIFIED",
        "AWU_SCOPE_VIOLATION",
        "UNAUTHORIZED_SPEC_CHANGE",
        "CONTRACT_APPROVAL_MISSING",
        "TEST_ORACLE_CHANGED",
        "STALE_REVIEW_APPROVAL",
        "SELF_APPROVAL_DENIED",
        "EVIDENCE_SUBJECT_MISMATCH",
        "UNTRUSTED_EVIDENCE_PRODUCER",
        "ELIGIBLE_FOR_MERGE_REVIEW",
    ]
    if any(fragment not in engine for fragment in required_controls):
        errors.append("Course 22 trusted review engine is missing required controls")
    simulation = (scenario / "review_app/simulation.py").read_text(encoding="utf-8")
    if "scenarios/" in simulation or "expected_finding" in simulation:
        errors.append("Course 22 evaluator must execute controls rather than trust scenario labels")
    starter = (scenario / "workshop/starter/review-package.json").read_text(encoding="utf-8")
    if starter.count("TODO:") != 6:
        errors.append("Course 22 starter must retain exactly six learner decisions")
    reference = json.loads((scenario / "reference/review-package.json").read_text(encoding="utf-8"))
    if (
        reference.get("state") != "ELIGIBLE_FOR_MERGE_REVIEW"
        or any(reference.get("non_authorities", {}).values())
        or reference.get("subject", {}).get("head_commit") != assessment.get("head_commit")
        or not reference.get("evidence_ids")
    ):
        errors.append("Course 22 reference package must retain exact subject and explicit non-authorities")

    workflow = (scenario / ".github/workflows/validation.yml").read_text(encoding="utf-8")
    if "merge_group:" not in workflow or "contents: read" not in workflow or "pull_request_target" in workflow:
        errors.append("Course 22 workflow must cover merge groups with least privilege and no privileged PR-head execution")
    quiz_source = (ROOT / "quiz/questions.js").read_text(encoding="utf-8")
    if len(re.findall(r"^\s{4}category:", quiz_source, flags=re.MULTILINE)) < 297:
        errors.append("Course 22 cumulative quiz must retain at least 297 questions")
    if not any(label in (ROOT / "quiz/index.html").read_text(encoding="utf-8") for label in ("Courses 01–22", "Courses 01–23", "Courses 01–24", "Courses 01–25", "Courses 01–26", "Courses 01–27", "Courses 01–28", "Courses 01–29")):
        errors.append("Course 22 cumulative quiz must identify Courses 01–22")
    hub = (ROOT / "hub/lessons.js").read_text(encoding="utf-8")
    hub_fragments = [
        "const course22 = {",
        "12-pull-request-review-strategies-agentic-sdd/northstar-pr-review/pr_review_strategies.ipynb",
        "12-pull-request-review-strategies-agentic-sdd/northstar-pr-review/workshop/starter/review-package.json",
        "12 conformance cases, 28 labelled evaluation decisions, and 10 Git-backed review experiments",
    ]
    if any(fragment not in hub for fragment in hub_fragments):
        errors.append("Course 22 Learning Hub entry is incomplete or points outside the workshop package")
    return errors


def check_course_23_approval_control() -> list[str]:
    errors: list[str] = []
    lesson = ROOT / "curriculum/intermediate/13-human-approval-gates-delegated-authority"
    scenario = lesson / "northstar-approval-control"
    required = [
        lesson / "README.md",
        scenario / "README.md",
        scenario / "lab.py",
        scenario / "human_approval_gates.ipynb",
        scenario / "approval_app/__init__.py",
        scenario / "approval_app/models.py",
        scenario / "approval_app/control_plane.py",
        scenario / "approval_app/simulation.py",
        scenario / "policies/approval-policy.json",
        scenario / "policies/emergency-policy.json",
        scenario / "policies/risk-tiers.json",
        scenario / "policies/separation-of-duties.json",
        scenario / "policies/approval.rego",
        scenario / "registry/principals.json",
        scenario / "registry/authority-grants.json",
        scenario / "registry/incidents.json",
        scenario / "registry/protected-resources.json",
        scenario / "conformance-suite.json",
        scenario / "evaluation-cases.json",
        scenario / "evidence/manifest.json",
        scenario / "reference/approval-design.json",
        scenario / "workshop/starter/approval-design.json",
        scenario / "openspec/changes/AI-2600-approval-control/proposal.md",
        scenario / "openspec/changes/AI-2600-approval-control/specs/approval-control-plane/spec.md",
        scenario / "openspec/changes/AI-2600-approval-control/tasks.md",
        ROOT / "tests/test_course_23.py",
    ]
    for path in required:
        if not path.exists():
            errors.append(f"Course 23 missing required artifact: {path.relative_to(ROOT)}")
    scenario_files = sorted((scenario / "scenarios").glob("*.json"))
    if len(scenario_files) != 12:
        errors.append("Course 23 must retain twelve documented golden scenarios")
    if errors:
        return errors

    for path in scenario.rglob("*.json"):
        try:
            json.loads(path.read_text(encoding="utf-8"))
        except (json.JSONDecodeError, OSError) as exc:
            errors.append(f"invalid Course 23 JSON {path.relative_to(ROOT)}: {exc}")
    if errors:
        return errors

    result = subprocess.run(
        [sys.executable, str(scenario / "lab.py")],
        cwd=ROOT,
        capture_output=True,
        text=True,
        timeout=60,
    )
    try:
        report = json.loads(result.stdout) if result.returncode == 0 else {}
    except json.JSONDecodeError:
        report = {}
    if not report:
        errors.append("Course 23 lab did not produce its JSON report")
        return errors
    if report.get("decision") != "ELIGIBLE_FOR_ACCOUNTABLE_REVIEW":
        errors.append("Course 23 reference must stop at accountable review eligibility")
    golden = report.get("golden_scenarios", {})
    if (golden.get("passed"), golden.get("total")) != (12, 12):
        errors.append("Course 23 must retain twelve passing golden scenarios")
    evaluation = report.get("evaluation_population", {})
    if (evaluation.get("passed"), evaluation.get("total")) != (12, 12):
        errors.append("Course 23 must retain twelve passing adversarial evaluations")
    concurrency = next(
        (item.get("evidence", {}) for item in golden.get("results", []) if item.get("scenario") == "concurrent_single_use"),
        {},
    )
    if concurrency.get("executed") != 1 or concurrency.get("operation_count") != 1 or "APPROVAL_ALREADY_CONSUMED" not in concurrency.get("outcomes", []):
        errors.append("Course 23 concurrency scenario must prove exactly one operation")
    valid = next(
        (item.get("evidence", {}) for item in golden.get("results", []) if item.get("scenario") == "valid_exact_artifact"),
        {},
    )
    if valid.get("state") != "SUCCEEDED" or valid.get("operation_states") != ["AUTHORIZED", "DISPATCHED", "SUCCEEDED"] or not valid.get("success_condition_verified"):
        errors.append("Course 23 normal action must reach verified SUCCEEDED through durable operation states")
    emergency = next(
        (item.get("evidence", {}) for item in golden.get("results", []) if item.get("scenario") == "emergency_containment"),
        {},
    )
    if emergency.get("ai_classification_enabled") is not False or emergency.get("manual_review_required") is not True or not emergency.get("success_condition_verified"):
        errors.append("Course 23 emergency action must verify AI disablement and manual-review restoration")
    audit = report.get("audit_integrity", {})
    if audit != {"tail_truncation_detected": True, "tamper_detected": True, "valid_after_tamper": False, "valid_before_tamper": True}:
        errors.append("Course 23 audit checkpoint must detect modification and tail truncation")
    if len(report.get("non_authorities", [])) < 3:
        errors.append("Course 23 report must preserve explicit non-authorities")

    control = (scenario / "approval_app/control_plane.py").read_text(encoding="utf-8")
    required_controls = [
        "POLICY_REVISION_MISMATCH",
        "SEPARATION_OF_DUTIES_VIOLATION",
        "DELEGATION_SCOPE_EXPANSION",
        "delegation.role == parent.role",
        "RECEIPT_LIFETIME_EXCEEDED",
        "authority_snapshot_digest",
        "APPROVAL_SUBJECT_MISMATCH",
        "APPROVAL_ALREADY_CONSUMED",
        "EMERGENCY_SCOPE_VIOLATION",
        "PROTECTED_ACTION_SUCCEEDED",
        "UNKNOWN_OUTCOME",
        "BEGIN IMMEDIATE",
        "verify_audit_chain",
    ]
    if any(fragment not in control for fragment in required_controls):
        errors.append("Course 23 trusted approval boundary is missing required controls")
    simulation = (scenario / "approval_app/simulation.py").read_text(encoding="utf-8")
    if "scenarios/" in simulation or "evaluation-cases.json" in simulation:
        errors.append("Course 23 evaluator must execute controls rather than trust scenario labels")

    starter = (scenario / "workshop/starter/approval-design.json").read_text(encoding="utf-8")
    reference = (scenario / "reference/approval-design.json").read_text(encoding="utf-8")
    if starter.count("TODO") != 6 or "TODO" in reference:
        errors.append("Course 23 workshop must retain six learner decisions and a complete reference")
    stored = json.loads((scenario / "evidence/manifest.json").read_text(encoding="utf-8"))
    if (
        stored.get("golden_scenarios") != {"passed": 12, "total": 12}
        or stored.get("adversarial_evaluations") != {"passed": 12, "total": 12}
        or stored.get("concurrency_invariant", {}).get("operations") != 1
        or stored.get("audit_mutation", {}).get("valid_after") is not False
        or stored.get("audit_mutation", {}).get("tail_truncation_detected") is not True
        or stored.get("operation_state_machine") != ["AUTHORIZED", "DISPATCHED", "SUCCEEDED", "FAILED", "UNKNOWN_OUTCOME"]
    ):
        errors.append("Course 23 stored evidence summary is stale")

    quiz_source = (ROOT / "quiz/questions.js").read_text(encoding="utf-8")
    if len(re.findall(r"^\s{4}category:", quiz_source, flags=re.MULTILINE)) < 312:
        errors.append("Course 23 cumulative quiz must retain at least 312 questions")
    if not any(label in (ROOT / "quiz/index.html").read_text(encoding="utf-8") for label in ("Courses 01–23", "Courses 01–24", "Courses 01–25", "Courses 01–26", "Courses 01–27", "Courses 01–28", "Courses 01–29")):
        errors.append("Course 23 cumulative quiz must identify Courses 01–23")
    hub = (ROOT / "hub/lessons.js").read_text(encoding="utf-8")
    hub_fragments = [
        "const course23 = {",
        "13-human-approval-gates-delegated-authority/northstar-approval-control/human_approval_gates.ipynb",
        "13-human-approval-gates-delegated-authority/northstar-approval-control/workshop/starter/approval-design.json",
        "12 golden scenarios, 12 adversarial evaluations, a two-worker single-use race",
    ]
    if any(fragment not in hub for fragment in hub_fragments):
        errors.append("Course 23 Learning Hub entry is incomplete or points outside the workshop package")
    return errors


def check_course_24_release_governance() -> list[str]:
    errors: list[str] = []
    lesson = ROOT / "curriculum/intermediate/14-ci-cd-quality-gates-evidence-based-release-governance"
    scenario = lesson / "northstar-release-control"
    required = [
        lesson / "README.md",
        scenario / "README.md",
        scenario / "lab.py",
        scenario / "release_governance.ipynb",
        scenario / "release_app/__init__.py",
        scenario / "release_app/models.py",
        scenario / "release_app/builder.py",
        scenario / "release_app/control_plane.py",
        scenario / "release_app/simulation.py",
        scenario / "source/classifier.py",
        scenario / "requirements.lock",
        scenario / "policies/release-policy.json",
        scenario / "policies/trust-policy.json",
        scenario / "policies/release-policy.rego",
        scenario / "registry/principals.json",
        scenario / "trusted-harness/verification-keys.json",
        scenario / "trusted-harness/README.md",
        scenario / "specifications/AI-2500/requirements.json",
        scenario / "specifications/AI-2500/evaluation-contract.json",
        scenario / "specifications/AI-2500/evaluation-dataset.json",
        scenario / "conformance-suite.json",
        scenario / "evaluation-cases.json",
        scenario / "evidence/manifest.json",
        scenario / "reference/release-design.json",
        scenario / "workshop/starter/release-design.json",
        scenario / "openspec/changes/AI-2500-release-governance/proposal.md",
        scenario / "openspec/changes/AI-2500-release-governance/specs/release-control/spec.md",
        scenario / "openspec/changes/AI-2500-release-governance/tasks.md",
        ROOT / "tests/test_course_24.py",
    ]
    for path in required:
        if not path.exists():
            errors.append(f"Course 24 missing required artifact: {path.relative_to(ROOT)}")
    scenario_files = sorted((scenario / "scenarios").glob("*.json"))
    if len(scenario_files) != 12:
        errors.append("Course 24 must retain twelve documented golden scenarios")
    if errors:
        return errors

    for path in scenario.rglob("*.json"):
        try:
            json.loads(path.read_text(encoding="utf-8"))
        except (json.JSONDecodeError, OSError) as exc:
            errors.append(f"invalid Course 24 JSON {path.relative_to(ROOT)}: {exc}")
    if errors:
        return errors

    result = subprocess.run(
        [sys.executable, str(scenario / "lab.py")],
        cwd=ROOT,
        capture_output=True,
        text=True,
        timeout=60,
    )
    try:
        report = json.loads(result.stdout) if result.returncode == 0 else {}
    except json.JSONDecodeError:
        report = {}
    if not report:
        errors.append("Course 24 lab did not produce its JSON report")
        return errors
    if report.get("decision") != "ELIGIBLE_FOR_ACCOUNTABLE_REVIEW":
        errors.append("Course 24 reference must stop at accountable review eligibility")
    golden = report.get("golden_scenarios", {})
    if (golden.get("passed"), golden.get("total")) != (12, 12):
        errors.append("Course 24 must retain twelve passing golden scenarios")
    adversarial = report.get("adversarial_evaluations", {})
    if (adversarial.get("passed"), adversarial.get("total")) != (12, 12):
        errors.append("Course 24 must retain twelve passing adversarial evaluations")
    reference = report.get("reference_release", {})
    if (
        reference.get("state") != "ACTIVE"
        or reference.get("gate") != "ELIGIBLE_FOR_RELEASE_REVIEW"
        or reference.get("operation_states") != ["AUTHORIZED", "DISPATCHED", "VERIFYING", "ACTIVE"]
        or reference.get("artifact_digest") != reference.get("deployed_digest")
        or reference.get("manual_review_required") is not True
    ):
        errors.append("Course 24 reference must prove exact-artifact activation after runtime acceptance")
    if len(report.get("non_authorities", [])) < 3:
        errors.append("Course 24 report must preserve explicit non-authorities")

    control = (scenario / "release_app/control_plane.py").read_text(encoding="utf-8")
    required_controls = [
        "PROVENANCE_IDENTITY_UNTRUSTED",
        "PROVENANCE_SOURCE_UNAPPROVED",
        "EVIDENCE_PRODUCER_UNTRUSTED",
        "EVIDENCE_AUTHENTICITY_UNVERIFIED",
        "STALE_EVIDENCE",
        "ARTIFACT_MISMATCH",
        "APPROVAL_SUBJECT_MISMATCH",
        "APPROVAL_ALREADY_CONSUMED",
        "UNKNOWN_OUTCOME",
        "HUMAN_REVIEW_BYPASS",
        "TENANT_ISOLATION_VIOLATION",
        "RECOVERY_INCOMPLETE",
        "RECOVERY_IN_PROGRESS",
        "RECOVERY_TARGET_UNTRUSTED",
        "POINT_OF_USE_REVALIDATION_FAILED",
        "APPROVAL_AUTHORITY_REVOKED",
        "RUNTIME_OBSERVATION_AUTHENTICITY_UNVERIFIED",
        "RECOVERY_AUTHORIZATION_MISSING",
        "RECONCILIATION_EVIDENCE_AUTHENTICITY_UNVERIFIED",
        "BEGIN IMMEDIATE",
        "file_digest(artifact_path)",
    ]
    if any(fragment not in control for fragment in required_controls):
        errors.append("Course 24 trusted release boundary is missing required controls")
    simulation = (scenario / "release_app/simulation.py").read_text(encoding="utf-8")
    if "scenarios/" in simulation or "evaluation-cases.json" in simulation:
        errors.append("Course 24 evaluator must execute controls rather than trust documented labels")
    builder = (scenario / "release_app/builder.py").read_text(encoding="utf-8")
    if "build_from_git" not in builder or "load_classifier_from_artifact" not in builder:
        errors.append("Course 24 must derive source identity from Git and execute the packaged artifact")
    trust_policy = (scenario / "policies/trust-policy.json").read_text(encoding="utf-8")
    if "verification_key" in trust_policy or "runtime_observation_producers" not in trust_policy:
        errors.append("Course 24 trust policy must use harness-injected key IDs and protected observation producers")

    starter = json.loads((scenario / "workshop/starter/release-design.json").read_text(encoding="utf-8"))
    reference_design = (scenario / "reference/release-design.json").read_text(encoding="utf-8")
    if len(starter.get("learner_decisions", {})) != 7 or "TODO" in reference_design:
        errors.append("Course 24 workshop must retain seven learner decisions and a complete reference")
    stored = json.loads((scenario / "evidence/manifest.json").read_text(encoding="utf-8"))
    if (
        stored.get("golden_scenarios") != 12
        or stored.get("adversarial_evaluations") != 12
        or "UNKNOWN_OUTCOME" not in stored.get("operation_states", [])
        or "unknown_outcome_reconciled" not in stored.get("verified_effects", [])
        or stored.get("recovery_states") != ["RECOVERY_INCOMPLETE", "RECOVERY_IN_PROGRESS", "RECOVERED"]
    ):
        errors.append("Course 24 stored evidence summary is stale")

    quiz_source = (ROOT / "quiz/questions.js").read_text(encoding="utf-8")
    if len(re.findall(r"^\s{4}category:", quiz_source, flags=re.MULTILINE)) < 327:
        errors.append("Course 24 cumulative quiz must retain at least 327 questions")
    if not any(label in (ROOT / "quiz/index.html").read_text(encoding="utf-8") for label in ("Courses 01–24", "Courses 01–25", "Courses 01–26", "Courses 01–27", "Courses 01–28", "Courses 01–29")):
        errors.append("Course 24 cumulative quiz must identify Courses 01–24")
    hub = (ROOT / "hub/lessons.js").read_text(encoding="utf-8")
    hub_fragments = [
        "const course24 = {",
        "14-ci-cd-quality-gates-evidence-based-release-governance/northstar-release-control/release_governance.ipynb",
        "14-ci-cd-quality-gates-evidence-based-release-governance/northstar-release-control/workshop/starter/release-design.json",
        "12 golden scenarios and 12 adversarial evaluations",
    ]
    if any(fragment not in hub for fragment in hub_fragments):
        errors.append("Course 24 Learning Hub entry is incomplete or points outside the workshop package")
    return errors


def check_course_25_ai_governance() -> list[str]:
    errors: list[str] = []
    lesson = ROOT / "curriculum/advanced/01-enterprise-ai-governance-agentic-software-development"
    scenario = lesson / "northstar-ai-governance"
    required = [
        lesson / "README.md",
        scenario / "README.md",
        scenario / "lab.py",
        scenario / "ai_governance.ipynb",
        scenario / "governance_app/control_plane.py",
        scenario / "governance_app/models.py",
        scenario / "governance_app/registry.py",
        scenario / "governance_app/simulation.py",
        scenario / "registry/use-cases.json",
        scenario / "registry/models.json",
        scenario / "registry/agents.json",
        scenario / "registry/tools.json",
        scenario / "registry/deployments.json",
        scenario / "registry/assessment-approvals.json",
        scenario / "registry/principals.json",
        scenario / "policies/ai-governance-policy.json",
        scenario / "policies/trust-policy.json",
        scenario / "policies/governance.rego",
        scenario / "assessments/AI-UC-2500/impact-assessment.json",
        scenario / "evaluation-cases.json",
        scenario / "conformance-suite.json",
        scenario / "workshop/starter/governance-design.json",
        scenario / "reference/governance-design.json",
        scenario / "evidence/manifest.json",
        ROOT / "tests/test_course_25.py",
    ]
    for path in required:
        if not path.exists():
            errors.append(f"Course 25 missing required artifact: {path.relative_to(ROOT)}")
    if errors:
        return errors

    scenario_paths = sorted((scenario / "scenarios").glob("*.json"))
    if len(scenario_paths) != 13:
        errors.append("Course 25 must retain thirteen documented governance scenarios")
    for path in list((scenario / "registry").glob("*.json")) + list((scenario / "policies").glob("*.json")) + scenario_paths:
        try:
            json.loads(path.read_text(encoding="utf-8"))
        except (json.JSONDecodeError, UnicodeDecodeError) as exc:
            errors.append(f"invalid Course 25 JSON {path.relative_to(ROOT)}: {exc}")

    result = subprocess.run(
        [sys.executable, str(scenario / "lab.py")],
        cwd=ROOT,
        capture_output=True,
        text=True,
        check=False,
    )
    if result.returncode:
        errors.append(f"Course 25 lab failed:\n{result.stderr or result.stdout}")
        return errors
    try:
        report = json.loads(result.stdout)
    except json.JSONDecodeError:
        errors.append("Course 25 lab did not produce its JSON report")
        return errors
    if report.get("decision") != "ELIGIBLE_FOR_ACCOUNTABLE_REVIEW":
        errors.append("Course 25 reference must stop at accountable review eligibility")
    golden = report.get("golden_scenarios", {})
    if (golden.get("passed"), golden.get("total")) != (13, 13):
        errors.append("Course 25 must retain thirteen passing golden scenarios")
    adversarial = report.get("adversarial_evaluations", {})
    if (adversarial.get("passed"), adversarial.get("total")) != (15, 15):
        errors.append("Course 25 must retain fifteen independently executed adversarial decisions")
    reference = report.get("reference", {})
    if (
        reference.get("eligibility", {}).get("decision") != "ELIGIBLE_FOR_ACCOUNTABLE_APPROVAL"
        or reference.get("operation", {}).get("decision") != "ALLOWED"
        or reference.get("change_impact", {}).get("state") != "REASSESSMENT_REQUIRED"
        or reference.get("eligibility", {}).get("subject_digest") != reference.get("operation", {}).get("subject_digest")
    ):
        errors.append("Course 25 reference must bind eligibility, approval, operation, and reassessment")
    if len(report.get("non_authorities", [])) < 4:
        errors.append("Course 25 report must preserve explicit non-authorities")

    control = (scenario / "governance_app/control_plane.py").read_text(encoding="utf-8")
    required_controls = [
        "RISK_TIER_MISMATCH",
        "MODEL_NOT_APPROVED",
        "AGENT_NOT_APPROVED",
        "TOOL_NOT_APPROVED",
        "TOOL_NOT_PERMITTED",
        "UNAUTHORIZED_AUTONOMY",
        "HUMAN_OVERSIGHT_UNVERIFIED",
        "EVIDENCE_AUTHENTICITY_UNVERIFIED",
        "EVIDENCE_SUBJECT_MISMATCH",
        "APPROVER_NOT_AUTHORIZED",
        "APPROVAL_SUBJECT_MISMATCH",
        "APPROVAL_ALREADY_CONSUMED",
        "APPROVAL_POLICY_STALE",
        "APPROVAL_AUTHORITY_REVOKED",
        "POINT_OF_USE_REVALIDATION_FAILED",
        "RUNTIME_VIOLATION_AUTHENTICITY_UNVERIFIED",
        "RUNTIME_VIOLATION_SUBJECT_MISMATCH",
        "RUNTIME_INVARIANT_UNKNOWN",
        "RUNTIME_DEPLOYMENT_MISMATCH",
        "RUNTIME_OBSERVATION_INVALID",
        "APPROVAL_EVIDENCE_SET_STALE",
        "ASSESSMENT_AUTHORITY_UNVERIFIED",
        "REASSESSMENT_REQUIRED",
        "evidence_records",
        "evidence_revocations",
        "governance_state",
        "BEGIN IMMEDIATE",
    ]
    if any(fragment not in control for fragment in required_controls):
        errors.append("Course 25 trusted governance boundary is missing required controls")
    simulation = (scenario / "governance_app/simulation.py").read_text(encoding="utf-8")
    if "scenarios/" in simulation:
        errors.append("Course 25 evaluator must execute controls rather than trust scenario labels")
    trust_policy = (scenario / "policies/trust-policy.json").read_text(encoding="utf-8")
    if "course25-" in trust_policy or "evidence_producers" not in trust_policy:
        errors.append("Course 25 trust policy must contain producer/key IDs without fixture key material")

    starter = json.loads((scenario / "workshop/starter/governance-design.json").read_text(encoding="utf-8"))
    reference_design = (scenario / "reference/governance-design.json").read_text(encoding="utf-8")
    if len(starter.get("learner_decisions", {})) != 7 or "TODO" in reference_design:
        errors.append("Course 25 workshop must retain seven learner decisions and a complete reference")
    stored = json.loads((scenario / "evidence/manifest.json").read_text(encoding="utf-8"))
    if (
        stored.get("golden_scenarios") != 13
        or stored.get("adversarial_evaluations") != 15
        or stored.get("focused_tests") != 56
        or "atomic_single_use_approval" not in stored.get("verified_invariants", [])
        or "durable_lifecycle_across_restart" not in stored.get("verified_invariants", [])
        or "approval_bound_evidence_set" not in stored.get("verified_invariants", [])
    ):
        errors.append("Course 25 stored evidence summary is stale")

    quiz_source = (ROOT / "quiz/questions.js").read_text(encoding="utf-8")
    if len(re.findall(r"^\s{4}category:", quiz_source, flags=re.MULTILINE)) < 342:
        errors.append("Course 25 cumulative quiz must retain at least 342 questions")
    if not any(label in (ROOT / "quiz/index.html").read_text(encoding="utf-8") for label in ("Courses 01–25", "Courses 01–26", "Courses 01–27", "Courses 01–28", "Courses 01–29")):
        errors.append("Course 25 cumulative quiz must identify Course 25 or a later published course")
    hub = (ROOT / "hub/lessons.js").read_text(encoding="utf-8")
    hub_fragments = [
        "const course25 = {",
        "01-enterprise-ai-governance-agentic-software-development/northstar-ai-governance/ai_governance.ipynb",
        "01-enterprise-ai-governance-agentic-software-development/northstar-ai-governance/workshop/starter/governance-design.json",
        "13 golden scenarios and 15 adversarial decisions",
    ]
    if any(fragment not in hub for fragment in hub_fragments):
        errors.append("Course 25 Learning Hub entry is incomplete or points outside the workshop package")
    return errors


def check_course_26_architecture_governance() -> list[str]:
    errors: list[str] = []
    lesson = ROOT / "curriculum/advanced/02-enterprise-architecture-governance-agentic-sdd"
    scenario = lesson / "northstar-architecture-governance"
    required = [
        lesson / "README.md",
        scenario / "README.md",
        scenario / "lab.py",
        scenario / "architecture_governance.ipynb",
        scenario / "governance_app/control_plane.py",
        scenario / "governance_app/dependency_extractor.py",
        scenario / "governance_app/fitness_functions.py",
        scenario / "governance_app/architecture_graph.py",
        scenario / "governance_app/adr_validator.py",
        scenario / "governance_app/exceptions.py",
        scenario / "governance_app/impact_analysis.py",
        scenario / "architecture/enterprise-principles.json",
        scenario / "architecture/technology-standards.json",
        scenario / "architecture/reference-architecture.json",
        scenario / "architecture/dependency-rules.json",
        scenario / "registry/authority.json",
        scenario / "registry/adrs.json",
        scenario / "registry/system-architecture.json",
        scenario / "policies/architecture.rego",
        scenario / "exceptions/approved-exceptions.json",
        scenario / "openspec/changes/architecture-governance/proposal.md",
        scenario / "openspec/changes/architecture-governance/design.md",
        scenario / "openspec/changes/architecture-governance/specs/architecture-conformance/spec.md",
        scenario / "openspec/changes/architecture-governance/tasks.md",
        scenario / "contracts/conformance-report.schema.json",
        scenario / "contracts/underwriting-data-api.openapi.yaml",
        scenario / "traceability.json",
        scenario / "conformance-suite.json",
        scenario / "evaluation-cases.json",
        scenario / "evidence/manifest.json",
        scenario / "workshop/starter/architecture-review.json",
        scenario / "workshop/reference/architecture-review.json",
        ROOT / "tests/test_course_26.py",
    ]
    for path in required:
        if not path.exists():
            errors.append(f"Course 26 missing required artifact: {path.relative_to(ROOT)}")
    if errors:
        return errors

    scenario_paths = sorted((scenario / "scenarios").glob("*.json"))
    if len(scenario_paths) != 13:
        errors.append("Course 26 must retain thirteen documented architecture scenarios")
    json_paths = list((scenario / "architecture").glob("*.json"))
    json_paths += list((scenario / "registry").glob("*.json"))
    json_paths += list((scenario / "exceptions").glob("*.json"))
    json_paths += scenario_paths
    for path in json_paths:
        try:
            json.loads(path.read_text(encoding="utf-8"))
        except (json.JSONDecodeError, UnicodeDecodeError) as exc:
            errors.append(f"invalid Course 26 JSON {path.relative_to(ROOT)}: {exc}")

    result = subprocess.run(
        [sys.executable, str(scenario / "lab.py")],
        cwd=ROOT,
        capture_output=True,
        text=True,
        check=False,
    )
    if result.returncode:
        errors.append(f"Course 26 lab failed:\n{result.stderr or result.stdout}")
        return errors
    try:
        report = json.loads(result.stdout)
    except json.JSONDecodeError:
        errors.append("Course 26 lab did not produce its JSON report")
        return errors
    golden = report.get("golden_scenarios", [])
    if len(golden) != 13 or not report.get("golden_passed") or not all(item.get("passed") for item in golden):
        errors.append("Course 26 must retain thirteen passing real-Git golden scenarios")
    evaluation = report.get("adversarial_evaluation", {})
    metrics = evaluation.get("metrics", {})
    if len(evaluation.get("cases", [])) != 16 or metrics.get("exact_decision_accuracy") != 1.0:
        errors.append("Course 26 must retain sixteen independently executed exact-decision evaluations")
    if metrics.get("exception_validation_accuracy") != 1.0 or not metrics.get("limitations"):
        errors.append("Course 26 must report exception accuracy and explicit metric limitations")
    if report.get("stale_report_result") != "REPORT_STALE_FOR_HEAD":
        errors.append("Course 26 must reject a conformance report after repository HEAD advances")
    impact = report.get("retrieval_change_impact", {})
    if impact.get("decision") != "TARGETED_REASSESSMENT_REQUIRED" or len(impact.get("repositories", [])) < 3:
        errors.append("Course 26 must produce targeted cross-repository change impact")

    source = "\n".join(
        path.read_text(encoding="utf-8")
        for path in (scenario / "governance_app").glob("*.py")
    )
    required_controls = [
        "HEAD_BINDING_MISMATCH",
        "OBSERVATION_AUTHENTICITY_UNVERIFIED",
        "DIRECT_MODEL_PROVIDER_DEPENDENCY",
        "DIRECT_MODEL_PROVIDER_ENDPOINT",
        "RUNTIME_EGRESS_EVIDENCE_MISSING",
        "PRIVATE_DATASTORE_ACCESS",
        "LAYER_DEPENDENCY_VIOLATION",
        "SERVICE_DEPENDENCY_CYCLE",
        "POLICY_SHADOWING_ATTEMPT",
        "ADR_CONFLICTS_WITH_ENTERPRISE_STANDARD",
        "ADR_SUPERSEDED",
        "EXCEPTION_ENVIRONMENT_MISMATCH",
        "EXCEPTION_SUBJECT_MISMATCH",
        "COMPENSATING_CONTROL_EVIDENCE_MISSING",
        "COMPENSATING_CONTROL_EVIDENCE_UNVERIFIED",
        "RUNTIME_EGRESS_ENFORCEMENT_UNPROVEN",
        "SOURCE_SYMLINK_UNSUPPORTED",
        "DYNAMIC_IMPORT",
        "IMPACT_UNDETERMINED",
        "REPORT_STALE_FOR_HEAD",
    ]
    if any(fragment not in source for fragment in required_controls):
        errors.append("Course 26 architecture control plane is missing required trust and conformance controls")
    simulation = (scenario / "governance_app/simulation.py").read_text(encoding="utf-8")
    if "scenarios/" in simulation or "expected_decision" in simulation:
        errors.append("Course 26 evaluator must execute repository mutations rather than trust scenario labels")

    authority = (scenario / "registry/authority.json").read_text(encoding="utf-8")
    if "course26-" in authority or "active_policy_version" not in authority:
        errors.append("Course 26 authority registry must name trust anchors without fixture signing material")
    starter = json.loads((scenario / "workshop/starter/architecture-review.json").read_text(encoding="utf-8"))
    reference = (scenario / "workshop/reference/architecture-review.json").read_text(encoding="utf-8")
    if not starter.get("failure_experiments") == [] or "TODO" in reference:
        errors.append("Course 26 workshop must retain a learner starter and complete reference review")

    quiz_source = (ROOT / "quiz/questions.js").read_text(encoding="utf-8")
    if len(re.findall(r"^\s{4}category:", quiz_source, flags=re.MULTILINE)) < 357:
        errors.append("Course 26 cumulative quiz must retain at least 357 questions")
    if not any(label in (ROOT / "quiz/index.html").read_text(encoding="utf-8") for label in ("Courses 01–26", "Courses 01–27", "Courses 01–28", "Courses 01–29")):
        errors.append("Course 26 cumulative quiz must identify Course 26 or a later published course")
    hub = (ROOT / "hub/lessons.js").read_text(encoding="utf-8")
    hub_fragments = [
        "const course26 = {",
        "02-enterprise-architecture-governance-agentic-sdd/northstar-architecture-governance/architecture_governance.ipynb",
        "02-enterprise-architecture-governance-agentic-sdd/northstar-architecture-governance/workshop/starter/architecture-review.json",
        "13 golden scenarios and 16 adversarial evaluations",
    ]
    if any(fragment not in hub for fragment in hub_fragments):
        errors.append("Course 26 Learning Hub entry is incomplete or points outside the workshop package")
    return errors


def check_course_27_testing_quality() -> list[str]:
    errors: list[str] = []
    lesson = ROOT / "curriculum/advanced/03-testing-quality-agentic-sdd"
    scenario = lesson / "northstar-quality-control"
    required = [
        lesson / "README.md",
        scenario / "README.md",
        scenario / "lab.py",
        scenario / "testing_quality.ipynb",
        scenario / "quality-policy.json",
        scenario / "quality_app/models.py",
        scenario / "quality_app/registry.py",
        scenario / "quality_app/control_plane.py",
        scenario / "quality_app/repository_harness.py",
        scenario / "quality_app/behavior_harness.py",
        scenario / "quality_app/oracle_registry.py",
        scenario / "quality_app/test_selector.py",
        scenario / "quality_app/mutation_runner.py",
        scenario / "quality_app/evaluation_engine.py",
        scenario / "quality_app/evidence_registry.py",
        scenario / "quality_app/test_registry.py",
        scenario / "quality_app/quality_gate.py",
        scenario / "quality_app/simulation.py",
        scenario / "requirements/AI-2605.json",
        scenario / "requirements/protected-invariants.json",
        scenario / "requirements/verification-obligations.json",
        scenario / "contracts/classification-v3.schema.json",
        scenario / "contracts/review-state.schema.json",
        scenario / "contracts/quality-report.schema.json",
        scenario / "datasets/development.jsonl",
        scenario / "datasets/protected-holdout.jsonl",
        scenario / "datasets/adversarial.jsonl",
        scenario / "repositories/ai-service/service.py",
        scenario / "repositories/review-service/service.py",
        scenario / "repositories/underwriting-api/service.py",
        scenario / "optional-tools.txt",
        scenario / "tests/test_property_hypothesis.py",
        scenario / "conformance-suite.json",
        scenario / "evaluation-cases.json",
        scenario / "openspec/changes/AI-2605/proposal.md",
        scenario / "openspec/changes/AI-2605/design.md",
        scenario / "openspec/changes/AI-2605/specs/quality-evidence/spec.md",
        scenario / "openspec/changes/AI-2605/tasks.md",
        scenario / "traceability.json",
        scenario / "evidence/manifest.json",
        scenario / "trusted-harness/verification-keys.json",
        scenario / "workshop/starter/quality-strategy.json",
        scenario / "workshop/reference/quality-strategy.json",
        ROOT / "tests/test_course_27.py",
    ]
    for path in required:
        if not path.exists():
            errors.append(f"Course 27 missing required artifact: {path.relative_to(ROOT)}")
    if errors:
        return errors

    json_paths = [
        scenario / "quality-policy.json",
        scenario / "requirements/AI-2605.json",
        scenario / "requirements/protected-invariants.json",
        scenario / "requirements/verification-obligations.json",
        scenario / "contracts/classification-v3.schema.json",
        scenario / "contracts/review-state.schema.json",
        scenario / "contracts/quality-report.schema.json",
        scenario / "conformance-suite.json",
        scenario / "evaluation-cases.json",
        scenario / "traceability.json",
        scenario / "evidence/manifest.json",
        scenario / "trusted-harness/verification-keys.json",
        scenario / "workshop/starter/quality-strategy.json",
        scenario / "workshop/reference/quality-strategy.json",
    ]
    for item in json_paths:
        try:
            json.loads(item.read_text(encoding="utf-8"))
        except (json.JSONDecodeError, UnicodeDecodeError) as exc:
            errors.append(f"invalid Course 27 JSON {item.relative_to(ROOT)}: {exc}")

    result = subprocess.run(
        [sys.executable, str(scenario / "lab.py")],
        cwd=ROOT,
        capture_output=True,
        text=True,
        check=False,
    )
    if result.returncode:
        errors.append(f"Course 27 lab failed:\n{result.stderr or result.stdout}")
        return errors
    try:
        report = json.loads(result.stdout)
    except json.JSONDecodeError:
        errors.append("Course 27 lab did not produce its JSON report")
        return errors

    golden = report.get("golden", {})
    if golden.get("passed") != 15 or golden.get("total") != 15:
        errors.append("Course 27 must retain fifteen passing quality-control scenarios")
    metrics = report.get("adversarial", {})
    if (
        metrics.get("exact_decision_accuracy", {}).get("numerator") != 42
        or metrics.get("exact_decision_accuracy", {}).get("denominator") != 42
        or metrics.get("protected_invariant_detection", {}).get("value") != 1.0
        or metrics.get("clean_control_false_positives", {}).get("value") != 0.0
    ):
        errors.append("Course 27 must retain forty-two exact labelled quality evaluations")
    if (
        report.get("quality_decision") != "BLOCKED"
        or report.get("model_revision") != "v2"
        or report.get("delivery_state") != "QUALITY_GATE_NOT_SATISFIED"
        or report.get("baseline_control") != {
            "model_revision": "v1",
            "quality_decision": "CONFORMANT",
            "delivery_state": "READY_FOR_INTEGRATION_REVIEW",
        }
        or report.get("release_authorized") is not False
        or len(report.get("revision_set", {})) != 3
        or not all(len(value) == 40 for value in report.get("revision_set", {}).values())
    ):
        errors.append("Course 27 reference must retain exact revisions and the delivery-authority boundary")
    model = report.get("model_comparison", {})
    if (
        model.get("v1_holdout", {}).get("decision") != "CONFORMANT"
        or model.get("v2_holdout", {}).get("decision") != "BLOCKED"
        or model.get("overfit_holdout", {}).get("accuracy", {}).get("value") != 0.25
    ):
        errors.append("Course 27 must preserve the protected-slice and holdout evaluation experiment")
    if report.get("subject_tamper_result") != "SUBJECT_AUTHENTICITY_UNVERIFIED":
        errors.append("Course 27 must reject subject changes without renewed trusted observation")

    source = "\n".join(
        item.read_text(encoding="utf-8")
        for item in (scenario / "quality_app").glob("*.py")
    )
    required_controls = [
        "CANDIDATE_EVIDENCE_NOT_ATTESTATION",
        "EVIDENCE_AUTHENTICITY_UNVERIFIED",
        "EVIDENCE_SUBJECT_MISMATCH",
        "EVIDENCE_SUITE_STALE",
        "EVIDENCE_SCHEMA_INVALID",
        "EVIDENCE_ID_COLLISION",
        "REQUIRED_TEST_EVIDENCE_MISSING",
        "ORACLE_INDEPENDENCE_UNPROVEN",
        "UNKNOWN_REQUIREMENT_REFERENCE",
        "REQUIRED_MUTATION_NOT_EXECUTED",
        "CRITICAL_MUTANT_SURVIVED",
        "MUTATION_OUTCOME_CONFLICT",
        "REQUIRED_FAILURE_EXPERIMENT_MISSING",
        "FAILURE_EXPERIMENT_UNSAFE",
        "FAULT_OUTCOME_CONFLICT",
        "FLAKY_TEST_NOT_EVIDENCE",
        "READY_FOR_INTEGRATION_REVIEW",
        "IMPACT_REVIEW_REQUIRED",
        "TEST_REGISTRATION_MISMATCH",
        "MODEL_EVALUATION_MISMATCH",
        "EXECUTION_WORKSPACE_DIRTY",
        "release_authorized=False",
    ]
    if any(fragment not in source for fragment in required_controls):
        errors.append("Course 27 quality control plane is missing required trust and evidence controls")
    policy = json.loads((scenario / "quality-policy.json").read_text(encoding="utf-8"))
    if (
        len(policy.get("requirements", [])) != 5
        or len(policy.get("required_mutations", [])) != 7
        or len(policy.get("required_fault_experiments", [])) != 6
    ):
        errors.append("Course 27 policy must retain exact requirement, mutation, and fault populations")
    starter = json.loads((scenario / "workshop/starter/quality-strategy.json").read_text(encoding="utf-8"))
    reference = (scenario / "workshop/reference/quality-strategy.json").read_text(encoding="utf-8")
    if len(starter.get("decisions", {})) != 9 or "TODO" in reference:
        errors.append("Course 27 workshop must retain nine learner decisions and a complete reference")

    conformance = json.loads((scenario / "conformance-suite.json").read_text(encoding="utf-8"))
    evaluation_cases = json.loads((scenario / "evaluation-cases.json").read_text(encoding="utf-8"))
    if len(conformance.get("scenarios", [])) != 15 or len(evaluation_cases.get("cases", [])) != 42:
        errors.append("Course 27 static scenario registries must match the executable populations")
    if len(list((scenario / "scenarios").glob("*.json"))) != 6:
        errors.append("Course 27 must retain six documented behavior-failure scenarios")

    quiz_source = (ROOT / "quiz/questions.js").read_text(encoding="utf-8")
    if len(re.findall(r"^\s{4}category:", quiz_source, flags=re.MULTILINE)) < 375:
        errors.append("Course 27 cumulative quiz must retain at least 375 questions")
    if not any(label in (ROOT / "quiz/index.html").read_text(encoding="utf-8") for label in ("Courses 01–27", "Courses 01–28", "Courses 01–29")):
        errors.append("Course 27 cumulative quiz must identify Courses 01–27")
    hub = (ROOT / "hub/lessons.js").read_text(encoding="utf-8")
    hub_fragments = [
        "const course27 = {",
        "03-testing-quality-agentic-sdd/northstar-quality-control/testing_quality.ipynb",
        "03-testing-quality-agentic-sdd/northstar-quality-control/workshop/starter/quality-strategy.json",
        "15 golden scenarios and 42 labelled adversarial cases",
    ]
    if any(fragment not in hub for fragment in hub_fragments):
        errors.append("Course 27 Learning Hub entry is incomplete or points outside the workshop package")
    return errors



def check_course_28_runtime_assurance() -> list[str]:
    scenario = ROOT / "curriculum/advanced/04-observability-agentic-sdd/northstar-observability"
    required = (
        "README.md", "observability.ipynb", "lab.py", "requirements/runtime-obligations.json",
        "requirements/slo-contract.json", "requirements/operational-response-policy.json",
        "contracts/telemetry-event.schema.json", "contracts/runtime-evidence.schema.json",
        "contracts/audit-event.schema.json", "contracts/deployment-manifest.schema.json",
        "scenarios/golden.json", "scenarios/adversarial.json", "evidence/manifest.json",
        "datasets/quality-observations.jsonl", "infrastructure/docker-compose.yml",
        "workshop/starter/operational-assurance.json", "workshop/reference/operational-assurance.json",
    )
    missing = [item for item in required if not (scenario / item).is_file()]
    if missing:
        return [f"Course 28 missing {item}" for item in missing]
    run = subprocess.run([sys.executable, str(scenario / "lab.py")],
                         cwd=ROOT, capture_output=True, text=True, check=False)
    if run.returncode:
        return [f"Course 28 lab failed: {run.stderr}"]
    result = json.loads(run.stdout)
    errors = []
    for name, count in (("golden", 18), ("adversarial", 48)):
        portfolio = result[name]
        if portfolio["passed"] != count or portfolio["total"] != count:
            errors.append(f"Course 28 {name} portfolio failed: " + str(
                [case for case in portfolio["results"] if not case["passed"]]
            ))
    report = result["reference"]
    if (report["decision"] != "CONFORMANT_WITHIN_OBSERVED_SCOPE"
            or report["audit"]["coverage"] != {"good": 4, "total": 4, "value": 1.0}
            or report["response"]["execution_authorized"] is not False
            or result["baseline_trace"]["observed"] != 0
            or report["trace"]["observed"] != 20
            or len(report["deployment"]["components"]) != 4):
        errors.append("Course 28 baseline or governed runtime result does not match the reference contract")
    if result["adversarial"]["categories"] != {
        "trace": 8, "privacy": 8, "audit": 10, "agent": 8, "drift": 6, "slo": 8,
    }:
        errors.append("Course 28 adversarial category populations changed")
    if "course28," not in (ROOT / "hub/lessons.js").read_text(encoding="utf-8"):
        errors.append("Course 28 is missing from Learning Hub navigation")
    quiz = (ROOT / "quiz/questions.js").read_text(encoding="utf-8")
    if len(re.findall(r"^\s{4}category:", quiz, flags=re.MULTILINE)) < 381:
        errors.append("Course 28 cumulative quiz must retain at least 381 questions")
    if quiz.count("category: 'Course 28 ") != 6:
        errors.append("Course 28 requires six checkpoint questions")
    return errors


def check_course_29_audit() -> list[str]:
    lab = ROOT / "curriculum/advanced/05-compliance-audit-evidence/northstar-audit"
    required = ("README.md", "audit_app.py", "lab.py", "compliance_audit.ipynb",
                "requirements/audit-plan.json", "scenarios.json", "workshop/starter.json",
                "workshop/reference.json", "openspec/changes/AUDIT-2800/specs/audit/spec.md")
    missing = [name for name in required if not (lab / name).is_file()]
    if missing:
        return [f"Course 29 missing {name}" for name in missing]
    process = subprocess.run([sys.executable, str(lab / "lab.py")], cwd=ROOT,
                             capture_output=True, text=True, check=False)
    result = json.loads(process.stdout) if process.stdout else {}
    failures = [case for case in result.get("portfolio", []) if not case["passed"]]
    if process.returncode or (result.get("passed"), result.get("total")) != (22, 22):
        return [f"Course 29 audit cases failed: {failures} {process.stderr}"]
    for suite, count in (("golden", 20), ("adversarial", 60)):
        results = result.get("suites", {}).get(suite, {})
        if (results.get("passed"), results.get("total")) != (count, count):
            return [f"Course 29 {suite} case population is incomplete"]
    report = result["reference"]
    if (report["decision"] != "SUPPORTED_WITHIN_SCOPE" or not report["replay_matches"]
            or len(report.get("controls", [])) != 12
            or report["certification_granted"] is not False or report["release_authorized"] is not False):
        return ["Course 29 audit scope, replay, or authority boundary failed"]
    questions = (ROOT / "quiz/questions.js").read_text(encoding="utf-8")
    index = (ROOT / "quiz/index.html").read_text(encoding="utf-8")
    hub = (ROOT / "hub/lessons.js").read_text(encoding="utf-8")
    if ("course29," not in hub or "Courses 01–29" not in index
            or len(re.findall(r"^\s{4}category:", questions, flags=re.MULTILINE)) != 386
            or questions.count("category: 'Course 29 ") != 5):
        return ["Course 29 Learning Hub or quiz coverage is incomplete"]
    return []


def main() -> None:
    checks = {
        "local links": check_local_links,
        "lesson structure": check_lesson_structure,
        "site assets": check_site_assets,
        "published navigation": check_published_navigation,
        "enterprise fixture": check_enterprise_fixture,
        "Course 02 artifact stack": check_course_02_artifact_stack,
        "Course 03 hierarchy": check_course_03_hierarchy,
        "Course 04 ownership": check_course_04_ownership,
        "Course 05 requirements engineering": check_course_05_discovery,
        "Course 06 executable requirements": check_course_06_executable_requirements,
        "Course 07 acceptance evidence": check_course_07_acceptance_evidence,
        "Course 08 non-functional requirements": check_course_08_non_functional_requirements,
        "Course 09 specification review": check_course_09_specification_review,
        "Course 10 implementation planning": check_course_10_implementation_planning,
        "Course 11 multi-agent coordination": check_course_11_multi_agent_coordination,
        "Course 12 framework landscape": check_course_12_framework_landscape,
        "Course 13 Spec Kit": check_course_13_spec_kit,
        "Course 14 OpenSpec": check_course_14_openspec,
        "Course 15 enterprise delivery": check_course_15_enterprise_delivery,
        "Course 16 governance control plane": check_course_16_governance_control_plane,
        "Course 17 end-to-end Agentic PDLC": check_course_17_end_to_end_agentic_pdlc,
        "Course 18 brownfield development": check_course_18_brownfield_development,
        "Course 19 bug fixes and small changes": check_course_19_bug_fixes,
        "Course 20 multi-repository development": check_course_20_multirepository,
        "Course 21 parallel-agent delivery": check_course_21_parallel_delivery,
        "Course 22 PR review strategy": check_course_22_pr_review_strategy,
        "Course 23 approval control": check_course_23_approval_control,
        "Course 24 release governance": check_course_24_release_governance,
        "Course 25 AI governance": check_course_25_ai_governance,
        "Course 26 architecture governance": check_course_26_architecture_governance,
        "Course 27 testing and quality": check_course_27_testing_quality,
        "Course 28 runtime assurance": check_course_28_runtime_assurance,
        "Course 29 compliance and audit evidence": check_course_29_audit,
        "diagrams": render_and_validate_diagrams,
        "labs": run_labs,
        "repository labs": run_repository_labs,
        "notebooks": validate_and_execute_notebooks,
    }
    errors: list[str] = []
    for name, check in checks.items():
        findings = check()
        if findings:
            errors.extend(findings)
            print(f"FAIL: {name}")
        else:
            print(f"PASS: {name}")
    if errors:
        raise SystemExit("\n".join(errors))
    print("PASS: course scaffold is internally consistent")


if __name__ == "__main__":
    main()
