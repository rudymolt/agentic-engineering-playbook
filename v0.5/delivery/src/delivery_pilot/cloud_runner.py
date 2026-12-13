"""Non-interactive CR1-CR10 runner for a project Cloud readiness profile."""

from __future__ import annotations

import hashlib
import os
import platform
import re
import secrets
import signal
import threading
import stat
import sys
import subprocess
import time
import urllib.request
from contextlib import ExitStack
from datetime import datetime, timedelta, timezone
from pathlib import Path
from typing import Any

from .canonical import canonical_bytes, digest, load_strict
from .cloud import CR_IDS, read_guard, validate_readiness_profile
from .contracts import ContractError, ContractRegistry, SHA256


def _now() -> datetime:
    return datetime.now(timezone.utc)


def _stamp(value: datetime) -> str:
    return value.isoformat(timespec="milliseconds").replace("+00:00", "Z")


def _sha(raw: bytes) -> str:
    return "sha256:" + hashlib.sha256(raw).hexdigest()


def _version_matches(actual: tuple[int, int, int], constraint: str) -> bool:
    comparison = r"(>=|<=|>|<|==)\s*(\d+)(?:\.(\d+))?(?:\.(\d+))?"
    if not re.fullmatch(rf"{comparison}(?:\s+{comparison})*", constraint.strip()):
        return False
    for operator, major, minor, patch in re.findall(comparison, constraint):
        expected = (int(major), int(minor or 0), int(patch or 0))
        if not {">=": actual >= expected, "<=": actual <= expected, ">": actual > expected, "<": actual < expected, "==": actual == expected}[operator]:
            return False
    return True


def _version_ok(output: str, constraint: str) -> bool:
    candidates = [
        tuple(int(item or 0) for item in found.groups())
        for found in re.finditer(r"(?<![\w/])[vV]?(\d+)\.(\d+)(?:\.(\d+))?(?![\w/])", output)
    ]
    return bool(candidates) and _version_matches(candidates[-1], constraint)


def _environment_presence(environ: dict[str, str], required: list[dict[str, Any]]) -> dict[str, bool]:
    return {item["name"]: bool(environ.get(item["name"])) for item in required}


class CloudReadinessRunner:
    def __init__(self, project: Path, profile: dict[str, Any], evidence_dir: Path, registry: ContractRegistry, environ: dict[str, str] | None = None):
        self.project = project.resolve()
        self.profile = profile
        self.evidence_root = evidence_dir.resolve()
        self.evidence_dir: Path | None = None
        self.registry = registry
        self.environ = dict(os.environ if environ is None else environ)
        self.runtime_started = False
        self._launching = False
        self._cancelled = False
        self.readiness_id: str | None = None
        self.run_id = secrets.token_hex(32)
        self.environ["PLAYBOOK_CLOUD_RUN_ID"] = self.run_id
        self.locators: list[str] = []
        self.conditions = {item: {"outcome": "not-run", "evidence_locators": []} for item in CR_IDS}
        self.expected_evidence: dict[str, str] = {}
        self.evidence_root_fd: int | None = None
        self.evidence_dir_fd: int | None = None
        self.evidence_root_identity: tuple[int, int] | None = None
        self.evidence_dir_identity: tuple[int, int] | None = None
        self.evidence_dir_name: str | None = None
        self.evidence_root.mkdir(parents=True, exist_ok=True)

    def __del__(self) -> None:
        for attribute in ("evidence_dir_fd", "evidence_root_fd"):
            descriptor = getattr(self, attribute, None)
            if descriptor is not None:
                try:
                    os.close(descriptor)
                except OSError:
                    pass
                setattr(self, attribute, None)

    @staticmethod
    def _readiness_component(readiness_id: Any) -> str:
        if not isinstance(readiness_id, str) or not re.fullmatch(r"[A-Za-z0-9][A-Za-z0-9._-]{0,127}", readiness_id):
            raise ContractError("readiness_id must be a safe single path component")
        if readiness_id in {".", ".."}:
            raise ContractError("readiness_id must be a safe single path component")
        return readiness_id

    def _prepare_evidence_dir(self, readiness_id: Any) -> None:
        component = self._readiness_component(readiness_id)
        name = f"{component}-evidence"
        root_fd = os.open(self.evidence_root, os.O_RDONLY | os.O_DIRECTORY | os.O_NOFOLLOW)
        try:
            os.mkdir(name, mode=0o700, dir_fd=root_fd)
            directory_fd = os.open(name, os.O_RDONLY | os.O_DIRECTORY | os.O_NOFOLLOW, dir_fd=root_fd)
        except FileExistsError as exc:
            os.close(root_fd)
            raise ContractError("readiness evidence directory already exists") from exc
        except OSError:
            os.close(root_fd)
            raise
        root_stat = os.fstat(root_fd)
        directory_stat = os.fstat(directory_fd)
        self.evidence_root_fd = root_fd
        self.evidence_dir_fd = directory_fd
        self.evidence_root_identity = (root_stat.st_dev, root_stat.st_ino)
        self.evidence_dir_identity = (directory_stat.st_dev, directory_stat.st_ino)
        self.evidence_dir_name = name
        target = self.evidence_root / name
        self.evidence_dir = target

    def _evidence_path(self, condition: str, label: str) -> Path:
        if self.evidence_dir is None:
            raise ContractError("readiness evidence directory is not initialized")
        filename = f"{condition.lower()}-{label}.log"
        if not re.fullmatch(r"[a-z0-9][A-Za-z0-9._-]*\.log", filename):
            raise ContractError("readiness evidence label is not a safe path component")
        return self.evidence_dir / filename

    def _evidence_inventory_retained(self) -> bool:
        if None in (
            self.evidence_dir_fd, self.evidence_root_fd, self.evidence_root_identity,
            self.evidence_dir_identity, self.evidence_dir_name,
        ):
            return False
        try:
            root_path_stat = os.stat(self.evidence_root, follow_symlinks=False)
            root_fd_stat = os.fstat(self.evidence_root_fd)
            directory_path_stat = os.stat(self.evidence_dir_name, dir_fd=self.evidence_root_fd, follow_symlinks=False)
            directory_fd_stat = os.fstat(self.evidence_dir_fd)
        except OSError:
            return False
        if not stat.S_ISDIR(root_path_stat.st_mode) or not stat.S_ISDIR(directory_path_stat.st_mode):
            return False
        if (root_path_stat.st_dev, root_path_stat.st_ino) != self.evidence_root_identity:
            return False
        if (root_fd_stat.st_dev, root_fd_stat.st_ino) != self.evidence_root_identity:
            return False
        if (directory_path_stat.st_dev, directory_path_stat.st_ino) != self.evidence_dir_identity:
            return False
        if (directory_fd_stat.st_dev, directory_fd_stat.st_ino) != self.evidence_dir_identity:
            return False
        try:
            actual = set(os.listdir(self.evidence_dir_fd))
        except OSError:
            return False
        if actual != set(self.expected_evidence):
            return False
        verified_entries: dict[str, tuple[int, int, int, int, int]] = {}
        for name, expected_digest in self.expected_evidence.items():
            try:
                entry_stat = os.stat(name, dir_fd=self.evidence_dir_fd, follow_symlinks=False)
                if not stat.S_ISREG(entry_stat.st_mode):
                    return False
                descriptor = os.open(name, os.O_RDONLY | os.O_NOFOLLOW, dir_fd=self.evidence_dir_fd)
                with os.fdopen(descriptor, "rb") as handle:
                    opened_stat = os.fstat(handle.fileno())
                    if not stat.S_ISREG(opened_stat.st_mode):
                        return False
                    if (opened_stat.st_dev, opened_stat.st_ino) != (entry_stat.st_dev, entry_stat.st_ino):
                        return False
                    actual_digest = _sha(handle.read())
                    final_opened_stat = os.fstat(handle.fileno())
            except OSError:
                return False
            try:
                final_entry_stat = os.stat(name, dir_fd=self.evidence_dir_fd, follow_symlinks=False)
            except OSError:
                return False
            opened_identity = (opened_stat.st_dev, opened_stat.st_ino)
            if (final_opened_stat.st_dev, final_opened_stat.st_ino) != opened_identity:
                return False
            if (final_entry_stat.st_dev, final_entry_stat.st_ino) != opened_identity:
                return False
            if (
                final_opened_stat.st_size != opened_stat.st_size
                or final_opened_stat.st_mtime_ns != opened_stat.st_mtime_ns
                or final_opened_stat.st_ctime_ns != opened_stat.st_ctime_ns
            ):
                return False
            if actual_digest != expected_digest:
                return False
            verified_entries[name] = (
                opened_stat.st_dev, opened_stat.st_ino, opened_stat.st_size,
                opened_stat.st_mtime_ns, opened_stat.st_ctime_ns,
            )
        try:
            final_root_stat = os.stat(self.evidence_root, follow_symlinks=False)
            final_directory_stat = os.stat(self.evidence_dir_name, dir_fd=self.evidence_root_fd, follow_symlinks=False)
            final_actual = set(os.listdir(self.evidence_dir_fd))
        except OSError:
            return False
        if (final_root_stat.st_dev, final_root_stat.st_ino) != self.evidence_root_identity:
            return False
        if (final_directory_stat.st_dev, final_directory_stat.st_ino) != self.evidence_dir_identity:
            return False
        if final_actual != set(self.expected_evidence):
            return False
        # Revalidate every directory entry only after every digest has been
        # read. This makes the accepted inventory one coherent final snapshot
        # rather than allowing an already-checked entry to be exchanged while
        # a later entry is being hashed.
        for name, identity in verified_entries.items():
            try:
                final_entry_stat = os.stat(name, dir_fd=self.evidence_dir_fd, follow_symlinks=False)
            except OSError:
                return False
            if not stat.S_ISREG(final_entry_stat.st_mode):
                return False
            final_identity = (
                final_entry_stat.st_dev, final_entry_stat.st_ino, final_entry_stat.st_size,
                final_entry_stat.st_mtime_ns, final_entry_stat.st_ctime_ns,
            )
            if final_identity != identity:
                return False
        return True

    def _record(self, condition: str, label: str, raw: bytes) -> str:
        # Never persist an environment value named as a secret. This is a
        # last-resort guard in addition to presence-only CR4 probing.
        for item in self.profile["cloud"]["required_environment"]:
            if item["kind"] == "secret":
                secret = self.environ.get(item["name"])
                if secret:
                    raw = raw.replace(secret.encode(), b"[REDACTED]")
        path = self._evidence_path(condition, label)
        if self.evidence_dir_fd is None:
            raise ContractError("readiness evidence directory is not initialized")
        try:
            descriptor = os.open(path.name, os.O_WRONLY | os.O_CREAT | os.O_EXCL | os.O_NOFOLLOW, 0o600, dir_fd=self.evidence_dir_fd)
            with os.fdopen(descriptor, "wb") as handle:
                handle.write(raw)
        except FileExistsError as exc:
            raise ContractError("readiness evidence entry already exists") from exc
        fingerprint = _sha(raw)
        self.expected_evidence[path.name] = fingerprint
        locator = (
            "artifact:" + path.relative_to(self.project).as_posix()
            if path.is_relative_to(self.project)
            else "artifact:external/" + path.relative_to(self.evidence_root).as_posix()
        )
        self.locators.append(locator)
        self.conditions[condition]["evidence_locators"].append(locator)
        return fingerprint

    def _command(self, condition: str, label: str, command: str, timeout: int = 900) -> tuple[bool, str]:
        try:
            completed = subprocess.run(
                command, cwd=self.project, env=self.environ, shell=True, executable="/bin/bash",
                stdout=subprocess.PIPE, stderr=subprocess.STDOUT, timeout=timeout, check=False,
            )
            return completed.returncode == 0, self._record(condition, label, completed.stdout + f"\nexit={completed.returncode}\n".encode())
        except subprocess.TimeoutExpired as exc:
            output = (exc.stdout or b"") + (exc.stderr or b"") + b"\ntimeout=true\n"
            return False, self._record(condition, label, output)

    def _fingerprint_paths(self, paths: list[str]) -> str:
        items = []
        for relative in sorted(paths):
            path = self.project / relative
            if path.is_file():
                items.append({"path": relative, "digest": _sha(path.read_bytes())})
            elif path.is_dir():
                for child in sorted(item for item in path.rglob("*") if item.is_file()):
                    items.append({"path": child.relative_to(self.project).as_posix(), "digest": _sha(child.read_bytes())})
            else:
                items.append({"path": relative, "missing": True})
        return digest(items)

    @staticmethod
    def _healthy(url: str, attempts: int = 20) -> bool:
        for _ in range(attempts):
            try:
                with urllib.request.urlopen(url, timeout=2) as response:
                    if 200 <= response.status < 400:
                        return True
            except OSError:
                time.sleep(0.25)
        return False

    @staticmethod
    def _reap_service(process: subprocess.Popen[bytes]) -> None:
        if process.poll() is None:
            process.terminate()
            try:
                process.wait(timeout=5)
            except subprocess.TimeoutExpired:
                process.kill()
                process.wait(timeout=5)

    def _service_log(self, relative: str):
        # Open each component relative to a held directory. Never append to
        # linked files, pipes or evidence retained by another run.
        path = Path(relative)
        if (not path.name or path.is_absolute() or ".." in path.parts
                or (self.project / path).is_relative_to(self.evidence_root)):
            raise ContractError("Unsafe Cloud service log destination")
        try:
            with ExitStack() as stack:
                flags = os.O_RDONLY | os.O_DIRECTORY | os.O_NOFOLLOW
                parent = os.open(self.project, flags)
                stack.callback(os.close, parent)
                for part in path.parent.parts:
                    try:
                        os.mkdir(part, mode=0o700, dir_fd=parent)
                    except FileExistsError:
                        pass
                    parent = os.open(part, flags, dir_fd=parent)
                    stack.callback(os.close, parent)
                fd = os.open(path.name, os.O_APPEND | os.O_CREAT | os.O_WRONLY | os.O_NOFOLLOW | os.O_NONBLOCK,
                             0o600, dir_fd=parent)
                try:
                    info = os.fstat(fd)
                    if not stat.S_ISREG(info.st_mode) or info.st_nlink != 1:
                        raise ContractError("Cloud service log requires a single regular file")
                    return os.fdopen(fd, "ab")
                except BaseException:
                    os.close(fd)
                    raise
        except OSError:
            raise ContractError("Cannot safely open Cloud service log") from None

    def _start_service(self, services: ExitStack, condition: str, label: str, command: str, log_path: str) -> subprocess.Popen[bytes]:
        with self._service_log(log_path) as handle:
            # Never orphan a service if cancellation arrives after spawn but
            # before ExitStack has acquired its cleanup callback.
            self._launching = True
            try:
                process = subprocess.Popen(
                    command, cwd=self.project, env=self.environ, shell=True, executable="/bin/bash",
                    stdout=handle, stderr=subprocess.STDOUT, start_new_session=True,
                )
                # Register before recording evidence, which can itself fail.
                services.callback(self._reap_service, process)
            finally:
                self._launching = False
            if self._cancelled:
                raise ContractError("Cloud readiness terminated during startup")
        self._record(condition, label, canonical_bytes({"command_digest": _sha(command.encode()), "pid": process.pid}))
        return process

    def _finish(self, condition: str, passed: bool) -> None:
        self.conditions[condition]["outcome"] = "pass" if passed else "fail"

    def _guard(self, action: str, **fields: str) -> dict[str, Any]:
        """Pass reviewed bytes on stdin. Never retain provider output or diagnostics."""
        request = {"action": action, "run": self.run_id, "challenge": secrets.token_hex(32),
                   "readiness_id": self.readiness_id, "workspace_id": self.workspace, **fields}
        try:
            completed = subprocess.run(
                [sys.executable, "-I", "-"], input=read_guard(self.project, self.profile),
                env={**self.environ, "PLAYBOOK_GUARD_REQUEST": canonical_bytes(request).decode()},
                cwd=self.project, stdout=subprocess.PIPE, stderr=subprocess.DEVNULL,
                timeout=900 if action == "apply-data" else 30, check=True,
            )
            if len(completed.stdout) > 4096 or not completed.stdout.lstrip().startswith(b"{"):
                raise ValueError
            reply = load_strict(completed.stdout)
            for key in ("run", "workspace_id", "challenge"):
                if reply.pop(key, None) != request[key]:
                    raise ValueError
            return reply
        except (OSError, ValueError, subprocess.SubprocessError, RecursionError):
            raise ContractError("Missing, stale or invalid project guard result") from None

    def _data_steps(self, target: str) -> None:
        self.data_binding = {"readiness_id": self.readiness_id, "run": self.run_id,
                             "workspace_digest": digest(self.workspace), "target_digest": target,
                             "guard_digest": self.profile["guard_digest"]}
        for step in ("reset", "migrate", "seed"):
            try:
                for action in ("inspect-data", "apply-data"):
                    # Inspection learns the identity from the provider. Apply must
                    # verify it again on the very handle used for the mutation.
                    fields = {"step": step, "command": self.profile["data"][step]}
                    if action == "apply-data":
                        fields["expected_target_digest"] = target
                    result = self._guard(action, **fields)
                    expected = {"step": step, "action": action, "target_digest": target,
                                "isolated_qa": True, "production": False, "shared": False, "authorized": True}
                    if canonical_bytes(result) != canonical_bytes(expected):
                        raise ContractError("target or authority mismatch")
            except ContractError:
                self._finish("CR5", False)
                self._record("CR5", step, canonical_bytes({"step": step, "outcome": "blocked"}))
                raise ContractError(f"Cloud guarded {step} failed (CR5). Inspect target and authority before retry.") from None
            self._record("CR5", step, canonical_bytes({**self.data_binding, "step": step, "outcome": "pass"}))
        self._finish("CR5", True)

    def _recover_owned(self) -> None:
        """A detached service needs provider ownership evidence, never just a PID."""
        state = self._guard("inspect-owned")
        if state == {"status": "absent"}:
            return
        resource = state.get("resource_digest")
        if (state != {"status": "owned", "resource_digest": resource}
                or not isinstance(resource, str) or not SHA256.fullmatch(resource)):
            raise ContractError("Unproven resource ownership")
        if (self._guard("release-owned", resource_digest=resource) != {"status": "absent"}
                or self._guard("inspect-owned") != {"status": "absent"}):
            raise ContractError("Resource recovery incomplete")

    def run(self, facts: dict[str, Any]) -> dict[str, Any]:
        if self.readiness_id is not None:
            raise ContractError("Use a fresh runner for each readiness run")
        self.readiness_id = self._readiness_component(facts.get("readiness_id"))
        # The CLI owns the main thread. Library callers on workers retain
        # their host signal policy and must propagate cancellation themselves.
        def terminate(signum, frame):
            if self._cancelled:
                return
            self._cancelled = True
            if self._launching:
                return
            raise ContractError("Cloud readiness terminated")

        previous = {}
        try:
            if threading.current_thread() is threading.main_thread():
                previous[signal.SIGTERM] = signal.signal(signal.SIGTERM, terminate)
                if signal.getsignal(signal.SIGINT) == signal.default_int_handler:
                    previous[signal.SIGINT] = signal.signal(signal.SIGINT, terminate)
            with ExitStack() as services:
                return self._run(facts, services)
        except BaseException:
            if self.runtime_started:
                try:
                    self._recover_owned()
                except (ContractError, OSError):
                    raise ContractError("Interrupted Cloud run. Resource ownership or recovery unresolved. "
                                        "Inspect this run before retrying.") from None
            raise
        finally:
            for signum, handler in previous.items():
                signal.signal(signum, handler)

    def _run(self, facts: dict[str, Any], services: ExitStack) -> dict[str, Any]:
        self._prepare_evidence_dir(facts.get("readiness_id"))
        started = _now()
        profile_digest = validate_readiness_profile(self.profile, self.project, self.registry, facts.get("expected_profile_digest"))
        self._record("CR1", "profile", canonical_bytes({"profile_digest": profile_digest}))
        self._finish("CR1", True)

        cloud = self.profile["cloud"]
        epoch_ok = (
            self.environ.get(cloud["build_epoch_name"]) == cloud["expected_build_epoch"]
            and self.environ.get(cloud["setup_epoch_name"]) == cloud["expected_setup_epoch"]
        )
        if facts.get("data_environment") != "isolated-qa":
            raise ContractError("Cloud readiness requires an isolated-qa data target")
        presence = _environment_presence(self.environ, cloud["required_environment"])
        self._record("CR4", "presence", canonical_bytes(presence))
        self._finish("CR4", all(presence.values()))
        if not all(presence.values()):
            raise ContractError("Cloud readiness requires all declared environment variables")
        self.workspace = self.environ.get("CONDUCTOR_WORKSPACE_ID")
        target = facts.get("data_target_digest")
        if (not isinstance(self.workspace, str) or not self.workspace.strip()
                or self.workspace != facts.get("workspace_id")
                or not isinstance(target, str) or not SHA256.fullmatch(target)
                or facts.get("expected_profile_digest") != profile_digest):
            raise ContractError("Cloud readiness requires bound workspace, data target and profile digests")
        host_os = f"{platform.system()} {platform.platform()}".lower()
        release = Path("/etc/os-release")
        if release.is_file():
            host_os += " " + release.read_text(errors="replace").lower()
        os_ok = cloud["os_family"].lower().replace("-", " ") in host_os.replace("-", " ")
        tool_digests: dict[str, str] = {}
        tools_ok = True
        for probe in cloud["tool_probes"]:
            ok, evidence_digest = self._command("CR2", "tool-" + probe["name"], probe["command"])
            raw = self._evidence_path("CR2", "tool-" + probe["name"]).read_text(errors="replace")
            tools_ok = tools_ok and ok and _version_ok(raw, probe["version"])
            tool_digests[probe["name"]] = evidence_digest
        self._record("CR2", "epochs", canonical_bytes({"build": epoch_ok, "os": os_ok}))
        repository_present = subprocess.run(
            ["git", "rev-parse", "--is-inside-work-tree"], cwd=self.project,
            stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL, check=False,
        ).returncode == 0
        self._finish("CR2", epoch_ok and os_ok and tools_ok and repository_present)

        if self.conditions["CR2"]["outcome"] != "pass":
            raise ContractError("Cloud readiness prerequisites failed (CR2)")
        setup = cloud["repository_setup_ref"]
        state_paths = facts.get("dependency_state_paths")
        if not isinstance(state_paths, list) or not state_paths:
            raise ContractError("Cloud runner facts require dependency_state_paths")
        first, _ = self._command("CR3", "setup-1", setup)
        if not first:
            self._finish("CR3", False)
            raise ContractError("Cloud readiness setup failed (CR3)")
        first_state = self._fingerprint_paths(state_paths)
        second, _ = self._command("CR3", "setup-2", setup)
        second_state = self._fingerprint_paths(state_paths)
        self._record("CR3", "dependency-state", canonical_bytes({
            "after_first": first_state,
            "after_second": second_state,
            "identical": first_state == second_state,
        }))
        self._finish("CR3", second and first_state == second_state)
        if self.conditions["CR3"]["outcome"] != "pass":
            raise ContractError("Cloud readiness setup did not repeat cleanly (CR3)")

        self._data_steps(target)

        verify_ok = True
        verify_digests: dict[str, str] = {}
        for index, command in enumerate(self.profile["verification"]["commands"]):
            ok, evidence_digest = self._command("CR6", f"verify-{index + 1}", command)
            verify_ok = verify_ok and ok
            verify_digests[str(index + 1)] = evidence_digest
        self._finish("CR6", verify_ok)

        self.runtime_started = True
        service_ok = True
        for service in self.profile["services"]:
            process = self._start_service(services, "CR7", service["id"] + "-start", service["start"], service["log_paths"][0])
            healthy = self._healthy(service["healthcheck"])
            logs = all((self.project / path).is_file() and (self.project / path).stat().st_size > 0 for path in service["log_paths"])
            if not healthy or not logs:
                self._finish("CR7", False)
                raise ContractError("Cloud service startup failed (CR7)")
            stopped, _ = self._command("CR7", service["id"] + "-stop", service["stop"])
            try:
                process.wait(timeout=5)
            except subprocess.TimeoutExpired:
                self._reap_service(process)
            exited = process.poll() is not None
            self._record("CR7", service["id"] + "-observation", canonical_bytes({
                "healthy": healthy, "logs_ready": logs, "stopped": stopped, "process_exited": exited,
            }))
            service_ok = service_ok and healthy and logs and stopped and exited
        self._finish("CR7", service_ok)
        if not service_ok:
            raise ContractError("Cloud service stop failed (CR7)")

        review_ok = facts.get("review_principal") in {"qa", "checker"}
        restart_processes: list[subprocess.Popen[bytes]] = []
        for service in self.profile["services"]:
            restart_process = self._start_service(services, "CR8", service["id"] + "-restart", service["restart"], service["log_paths"][0])
            restart_processes.append(restart_process)
            service_healthy = self._healthy(service["healthcheck"])
            self._record("CR8", service["id"] + "-health", canonical_bytes({"healthy": service_healthy}))
            review_ok = review_ok and service_healthy
            # Foreground services stay live through browser review. CR10
            # owns termination and reaping after the recovery probe.
        preview_healthy = self._healthy(self.profile["preview"]["health_url"])
        self._record("CR8", "preview-health", canonical_bytes({"healthy": preview_healthy}))
        review_ok = review_ok and preview_healthy
        self._finish("CR8", review_ok)
        if not review_ok:
            raise ContractError("Cloud restart or preview failed (CR8)")

        journeys = load_strict((self.project / self.profile["browser_review"]["journeys_ref"]).read_bytes())
        journey_list = journeys.get("journeys") if isinstance(journeys, dict) else None
        browser_ok = isinstance(journey_list, list) and bool(journey_list)
        if browser_ok:
            for index, journey in enumerate(journey_list):
                if not isinstance(journey, dict) or set(journey) != {"id", "command", "evidence_paths"}:
                    browser_ok = False
                    break
                ok, _ = self._command("CR9", f"journey-{index + 1}", journey["command"])
                paths = journey["evidence_paths"]
                required_evidence = {"assertions", "screenshots", "console", "failed-network", "trace"}
                evidence_ok = isinstance(paths, dict) and set(paths) == required_evidence and all((self.project / path).is_file() for path in paths.values())
                if evidence_ok:
                    for evidence_type, path in paths.items():
                        self._record(
                            "CR9", f"journey-{index + 1}-browser-{evidence_type}",
                            (self.project / path).read_bytes(),
                        )
                browser_ok = browser_ok and ok and evidence_ok
        self._finish("CR9", browser_ok)
        if not browser_ok:
            raise ContractError("Cloud browser review failed (CR9)")

        loss_ok, _ = self._command("CR10", "process-loss", self.profile["recovery"]["process_loss_probe"])
        if not loss_ok:
            raise ContractError("Cloud process loss probe failed (CR10)")
        resume_ok, _ = self._command("CR10", "resume", self.profile["recovery"]["resume"])
        post_resume_health = {
            service["id"]: self._healthy(service["healthcheck"])
            for service in self.profile["services"]
        } if resume_ok else {service["id"]: False for service in self.profile["services"]}
        recovered = resume_ok and all(post_resume_health.values())
        if not loss_ok or not recovered:
            raise ContractError("Cloud recovery failed (CR10)")
        cleanup_ok, _ = self._command("CR10", "cleanup", self.profile["cleanup"])
        if not cleanup_ok:
            raise ContractError("Cloud cleanup failed (CR10)")
        for restart_process in restart_processes:
            if restart_process.poll() is None:
                try:
                    restart_process.wait(timeout=5)
                except subprocess.TimeoutExpired:
                    self._reap_service(restart_process)
        residue_paths = facts.get("cleanup_residue_paths", [])
        no_residue = isinstance(residue_paths, list) and all(not (self.project / path).exists() for path in residue_paths)
        self._record("CR10", "recovery-observation", canonical_bytes({
            "process_loss_exit_zero": loss_ok,
            "resume_exit_zero": resume_ok,
            "post_resume_health": post_resume_health,
            "cleanup_exit_zero": cleanup_ok,
            "residue_absent": no_residue,
        }))
        if self._guard("inspect-owned") != {"status": "absent"}:
            raise ContractError("Cloud runtime residue detected (CR10)")
        evidence_retained = self._evidence_inventory_retained()
        self._finish("CR10", loss_ok and recovered and cleanup_ok and no_residue and evidence_retained)

        ended = _now()
        receipt = {
            "schema_version": 1, "readiness_id": facts["readiness_id"], "mode": facts["mode"],
            "profile_id": self.profile["profile_id"], "profile_digest": profile_digest,
            "observed_build_epoch": self.environ.get(cloud["build_epoch_name"], ""),
            "observed_setup_epoch": self.environ.get(cloud["setup_epoch_name"], ""),
            "repository": facts["repository"], "base_sha": facts["base_sha"], "head_sha": facts["head_sha"], "tree_sha": facts["tree_sha"],
            "dependency_lock_digest": facts["dependency_lock_digest"],
            "bound_digests": {"setup": cloud["repository_setup_digest"], "journeys": self.profile["browser_review"]["journeys_digest"], "resume": self.profile["recovery"]["resume_digest"], "cleanup": self.profile["cleanup_digest"]},
            "environment_presence": presence,
            "fingerprints": {
                "data": self.data_binding,
                "tools": tool_digests,
                "verification": verify_digests,
                "evidence": dict(sorted(self.expected_evidence.items())),
            },
            "conditions": self.conditions, "raw_evidence_locators": self.locators,
            "review_route": self.profile["preview"]["review_route"], "started_at": _stamp(started), "ended_at": _stamp(ended),
            "expires_at": _stamp(ended + timedelta(days=30)), "issuer": facts["issuer"],
        }
        if facts["mode"] == "candidate":
            receipt["candidate"] = facts["candidate"]
        return receipt
