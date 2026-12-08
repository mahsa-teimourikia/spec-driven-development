"""Build reproducible local deployments and execute verified Git object bytes."""

from dataclasses import dataclass
import hashlib
import json
import os
from pathlib import Path
import subprocess
from types import ModuleType


SERVICES = ("document-service", "ai-service", "review-service", "underwriting-api")
GIT_IDENTITY = {
    "GIT_AUTHOR_NAME": "Northstar fixture", "GIT_COMMITTER_NAME": "Northstar fixture",
    "GIT_AUTHOR_EMAIL": "fixture@northstar.invalid", "GIT_COMMITTER_EMAIL": "fixture@northstar.invalid",
    "GIT_AUTHOR_DATE": "2026-01-01T00:00:00Z", "GIT_COMMITTER_DATE": "2026-01-01T00:00:00Z",
}


def canonical(value):
    return json.dumps(value, sort_keys=True, separators=(",", ":"), allow_nan=False).encode()


def digest(value):
    return "sha256:" + hashlib.sha256(canonical(value)).hexdigest()


def git(path, *args):
    return subprocess.run(
        ["git", *args], cwd=path, env={**os.environ, **GIT_IDENTITY},
        check=True, capture_output=True,
    ).stdout


def read_json(path):
    return json.loads(path.read_text(encoding="utf-8"))


@dataclass(frozen=True)
class Deployment:
    manifest: dict
    repositories: dict

    def resolve(self):
        components, modules = {}, {}
        for name, repo in self.repositories.items():
            head = git(repo, "rev-parse", "HEAD").decode().strip()
            source = git(repo, "show", f"{head}:service.py")
            components[name] = {"commit": head, "artifact": "sha256:" + hashlib.sha256(source).hexdigest()}
            module = ModuleType(name.replace("-", "_"))
            exec(compile(source, f"{name}@{head}:service.py", "exec"), module.__dict__)
            modules[name] = module
        return {**self.manifest, "components": components, "delivery": {
            **self.manifest["delivery"],
            "candidate_revision_set": digest(components),
        }}, modules


def build_deployment(root, workspace):
    definition = read_json(root / "requirements/AI-2700.json")
    repositories = {}
    for service in SERVICES:
        repository = Path(workspace) / service
        repository.mkdir()
        (repository / "service.py").write_bytes((root / "repositories" / service / "service.py").read_bytes())
        git(repository, "init", "-q", "--initial-branch=main", "--object-format=sha1")
        git(repository, "add", "service.py")
        git(repository, "-c", "commit.gpgsign=false", "commit", "-qm", "Northstar runtime fixture")
        repositories[service] = repository
    manifest = {key: definition[key] for key in (
        "change_id", "specification_revision", "environment", "release", "model", "prompt", "contract", "delivery"
    )}
    return Deployment(manifest, repositories)
