"""Regression guards for reviewed fleet release dependencies."""

import re
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]


def test_release_dependencies_use_reviewed_immutable_pins() -> None:
    bases = re.findall(r"^FROM\s+(\S+)", (ROOT / "docker/Dockerfile").read_text(), re.MULTILINE)
    assert all(
        re.fullmatch(r"[^@\s]+@sha256:[0-9a-f]{64}", base) for base in bases if base != "scratch"
    ), f"every Dockerfile base image must be pinned by digest: {bases}"
    python_bases = {base for base in bases if base.startswith("python:")}
    assert len(python_bases) == 1, f"python stages disagree: {sorted(python_bases)}"
    assert python_bases.pop().startswith("python:3.14-slim@sha256:")
    assert (
        "apt-get install -y --only-upgrade --no-install-recommends"
        in (ROOT / "docker/Dockerfile").read_text()
    )
    assert "astral-sh/setup-uv@" in (ROOT / ".github/workflows/ci.yml").read_text()


def test_production_compose_uses_the_approved_restart_policy() -> None:
    compose = (ROOT / "docker/docker-compose.prod.yml").read_text()
    assert "restart: unless-stopped" in compose
    assert "restart: on-failure" not in compose


def test_workflows_pin_actions_to_one_sha_with_version_comment() -> None:
    """Every remote action is SHA-pinned with a version comment, one SHA per action repo.

    Pins live only in the workflows, so a Dependabot bump needs no test edit.
    """
    uses_line = re.compile(r"^\s*(?:-\s*)?uses:\s*(?P<ref>[^\s@#]+)(?P<pin>.*)$")
    pinned = re.compile(r"^@(?P<sha>[0-9a-f]{40})\s+#\s*\S")
    shas: dict[str, set[str]] = {}
    workflows = Path(__file__).resolve().parents[2] / ".github" / "workflows"
    for path in sorted(workflows.glob("*.y*ml")):
        for number, line in enumerate(path.read_text(encoding="utf-8").splitlines(), 1):
            uses = uses_line.match(line)
            if not uses or uses["ref"].startswith("./"):
                continue
            pin = pinned.match(uses["pin"])
            assert pin, (
                f"{path.name}:{number} must pin {uses['ref']} to a 40-hex SHA with a version comment"
            )
            shas.setdefault("/".join(uses["ref"].split("/")[:2]), set()).add(pin["sha"])

    assert shas
    drift = {repo: sorted(found) for repo, found in shas.items() if len(found) > 1}
    assert not drift, f"actions pinned to different SHAs: {drift}"
