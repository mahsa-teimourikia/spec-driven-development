"""Create and load exact Git-backed Northstar service revisions."""

from __future__ import annotations

import hashlib
import os
import platform
import re
import sqlite3
import subprocess
import sys
from dataclasses import dataclass
from pathlib import Path
from types import ModuleType

from .models import QualityError
from .registry import digest_payload


SERVICES = ("ai-service", "review-service", "underwriting-api")
FIXED_GIT_ENV = {
    "GIT_AUTHOR_NAME": "Northstar Quality Fixture",
    "GIT_AUTHOR_EMAIL": "quality-fixture@northstar.invalid",
    "GIT_COMMITTER_NAME": "Northstar Quality Fixture",
    "GIT_COMMITTER_EMAIL": "quality-fixture@northstar.invalid",
    "GIT_AUTHOR_DATE": "2026-11-08T00:00:00+00:00",
    "GIT_COMMITTER_DATE": "2026-11-08T00:00:00+00:00",
}


@dataclass(frozen=True)
class RevisionFixture:
    root: Path
    repositories: dict[str, Path]
    commits: dict[str, str]
    modules: dict[str, ModuleType]
    artifact: dict

    def resolve(self) -> dict:
        """Read current Git and execution inputs through the trusted repository map."""
        components = {}
        for service in SERVICES:
            repository = self.repositories[service]
            if not repository_is_clean(self, service):
                raise QualityError("EXECUTION_WORKSPACE_DIRTY", service)
            revision = _git(repository, "rev-parse", "--verify", "HEAD^{commit}")
            if revision != self.commits[service]:
                raise QualityError("EXECUTION_REVISION_CHANGED", service)
            blob = _git(repository, "rev-parse", f"{revision}:service.py")
            source = (repository / "service.py").read_bytes()
            git_blob = hashlib.sha1(f"blob {len(source)}\0".encode() + source).hexdigest()
            if blob != git_blob:
                raise QualityError("EXECUTION_BYTES_MISMATCH", service)
            components[service] = {
                "commit": revision,
                "source_digest": hashlib.sha256(source).hexdigest(),
            }
        return {
            "components": components,
            "environment_digest": digest_payload({
                "python": sys.version,
                "sqlite": sqlite3.sqlite_version,
                "os": platform.system(),
            }),
        }


def _git(repository: Path, *arguments: str) -> str:
    environment = os.environ.copy()
    environment.update(FIXED_GIT_ENV)
    try:
        result = subprocess.run(
            ["git", *arguments],
            cwd=repository,
            env=environment,
            check=True,
            capture_output=True,
            text=True,
        )
    except (OSError, subprocess.CalledProcessError) as exc:
        raise QualityError("GIT_FIXTURE_FAILED", str(exc)) from exc
    return result.stdout.strip()


def _load_module(name: str, path: Path, source_digest: str) -> ModuleType:
    source = path.read_bytes()
    if hashlib.sha256(source).hexdigest() != source_digest:
        raise QualityError("EXECUTION_BYTES_MISMATCH", name)
    module_name = "course27_" + name.replace("-", "_") + "_" + source_digest[:12]
    module = ModuleType(module_name)
    module.__file__ = str(path)
    sys.modules[module_name] = module
    exec(compile(source, str(path), "exec"), module.__dict__)
    return module


def create_revision_fixture(course_root: Path, workspace: Path) -> RevisionFixture:
    """Copy service sources, commit them reproducibly, and load those exact files."""

    source_root = course_root / "repositories"
    repositories: dict[str, Path] = {}
    commits: dict[str, str] = {}
    modules: dict[str, ModuleType] = {}
    for service in SERVICES:
        source = source_root / service
        target = workspace / service
        target.mkdir()
        (target / "service.py").write_bytes((source / "service.py").read_bytes())
        _git(target, "init", "--quiet", "--object-format=sha1", "--initial-branch=main")
        _git(target, "add", "service.py")
        _git(target, "-c", "commit.gpgsign=false", "commit", "--quiet", "-m", "Northstar AI-2605 fixture")
        revision = _git(target, "rev-parse", "HEAD")
        if not re.fullmatch(r"[0-9a-f]{40}", revision):
            raise QualityError("GIT_REVISION_INVALID", service)
        _git(target, "checkout", "--quiet", "--detach", revision)
        repositories[service] = target
        commits[service] = revision
    fixture = RevisionFixture(
        root=workspace,
        repositories=repositories,
        commits=commits,
        modules=modules,
        artifact={},
    )
    fixture.artifact.update(fixture.resolve())
    for service, target in repositories.items():
        modules[service] = _load_module(
            service, target / "service.py", fixture.artifact["components"][service]["source_digest"]
        )
    return fixture


def dirty_repository(fixture: RevisionFixture, service: str) -> None:
    """Change a tracked service after evidence collection without committing it."""

    path = fixture.repositories[service] / "service.py"
    path.write_text(path.read_text(encoding="utf-8") + "\n# post-evidence change\n", encoding="utf-8")


def repository_is_clean(fixture: RevisionFixture, service: str) -> bool:
    return _git(fixture.repositories[service], "status", "--porcelain") == ""
