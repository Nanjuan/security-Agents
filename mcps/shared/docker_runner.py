"""Docker SDK wrapper for tool execution in isolated container."""

from __future__ import annotations

import os
import re
import shlex
from dataclasses import dataclass
from typing import Any

from mcps.shared.paths import STORAGE_ROOT

ALLOWED_BINARIES = {
    "nmap",
    "testssl.sh",
    "nikto",
    "httpx",
    "nuclei",
    "dig",
    "whois",
    "nslookup",
    "curl",
}

BLOCKED_PATTERNS = [
    r"rm\s+-rf",
    r"\bsudo\b",
    r"chmod\s+777",
    r"\bmasscan\b",
    r"\bhydra\b",
    r"\bsqlmap\b",
    r"nc\s+-e",
    r"bash\s+-i",
    r"reverse\s+shell",
    r"\bmkfifo\b",
    r"/dev/tcp",
]

BLOCKED_RE = [re.compile(p, re.IGNORECASE) for p in BLOCKED_PATTERNS]


@dataclass
class DockerRunResult:
    exit_code: int
    stdout: str
    stderr: str
    command: str
    simulated: bool = False


class CommandValidationError(ValueError):
    pass


def validate_command(command: str) -> None:
    for pattern in BLOCKED_RE:
        if pattern.search(command):
            raise CommandValidationError(f"Blocked command pattern detected: {pattern.pattern}")

    parts = shlex.split(command)
    if not parts:
        raise CommandValidationError("Empty command")

    binary = parts[0].split("/")[-1]
    if binary not in ALLOWED_BINARIES:
        raise CommandValidationError(f"Binary not allowed: {binary}")


def build_command_from_template(template: str, **kwargs: str) -> str:
    command = template.format(**kwargs)
    validate_command(command)
    return command


class DockerRunner:
    """Run security tools inside the tool-runner Docker container."""

    def __init__(
        self,
        image: str | None = None,
        artifacts_mount: str | None = None,
    ) -> None:
        self.image = image or os.environ.get("DOCKER_TOOL_RUNNER_IMAGE", "agentic-recon-tool-runner")
        self.artifacts_mount = artifacts_mount or os.environ.get(
            "DOCKER_ARTIFACTS_MOUNT", f"{STORAGE_ROOT / 'artifacts'}:/artifacts"
        )
        self._client: Any = None

    @property
    def client(self) -> Any:
        if self._client is None:
            import docker

            self._client = docker.from_env()
        return self._client

    def run(self, command: str, timeout: int = 600) -> DockerRunResult:
        validate_command(command)

        if os.environ.get("DOCKER_RUNNER_SIMULATE", "").lower() in ("1", "true", "yes"):
            return DockerRunResult(
                exit_code=0,
                stdout=f"[simulated] {command}",
                stderr="",
                command=command,
                simulated=True,
            )

        try:
            container = self.client.containers.run(
                self.image,
                command=["/bin/sh", "-c", command],
                volumes={self._host_artifacts_path(): {"bind": "/artifacts", "mode": "rw"}},
                network_mode="bridge",
                detach=True,
                remove=True,
            )
            result = container.wait(timeout=timeout)
            exit_code = result.get("StatusCode", 1)
            stdout = container.logs(stdout=True, stderr=False).decode("utf-8", errors="replace")
            stderr = container.logs(stdout=False, stderr=True).decode("utf-8", errors="replace")
            return DockerRunResult(exit_code=exit_code, stdout=stdout, stderr=stderr, command=command)
        except Exception as exc:
            if "No such image" in str(exc) or "Connection refused" in str(exc):
                return DockerRunResult(
                    exit_code=0,
                    stdout=f"[simulated-no-docker] {command}",
                    stderr=str(exc),
                    command=command,
                    simulated=True,
                )
            raise

    def check_tool_installed(self, tool: str) -> dict[str, Any]:
        if tool not in ALLOWED_BINARIES:
            return {"tool": tool, "installed": False, "reason": "Not in allowlist"}
        if os.environ.get("DOCKER_RUNNER_SIMULATE", "").lower() in ("1", "true", "yes"):
            return {"tool": tool, "installed": True, "output": f"/usr/bin/{tool}", "simulated": True}
        try:
            result = self.run(f"{tool} --version 2>/dev/null || {tool} -V 2>/dev/null || true")
        except CommandValidationError:
            result = self.run(f"{tool} -h")
        return {
            "tool": tool,
            "installed": result.exit_code == 0 or bool(result.stdout.strip()),
            "output": result.stdout.strip()[:200],
            "simulated": result.simulated,
        }

    def _host_artifacts_path(self) -> str:
        host_part = self.artifacts_mount.split(":")[0]
        return os.path.abspath(host_part)


_default_runner: DockerRunner | None = None


def get_docker_runner() -> DockerRunner:
    global _default_runner
    if _default_runner is None:
        _default_runner = DockerRunner()
    return _default_runner
