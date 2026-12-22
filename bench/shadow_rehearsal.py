"""Opt-in local recorder. Only a sandboxed process may produce a rehearsal assessment."""
import argparse
from datetime import datetime, timezone
import hashlib
import json
import os
from pathlib import Path
import re
import secrets
import stat
import subprocess
import sys


def save(store, record):
    """Publish a complete private attempt once. A duplicate must never replace it."""
    store = store.absolute()
    if store.resolve(strict=True) != store or not re.fullmatch("[0-9a-f]{32}", record["attempt"]):
        raise ValueError("Unsafe store path or attempt identifier.")
    for ancestor in (store, *store.parents):
        if os.path.lexists(ancestor / ".git") or ((ancestor / "HEAD").exists() and (ancestor / "objects").is_dir()):
            raise ValueError("Keep rehearsal records outside Git repositories.")
    directory = os.open(store, os.O_DIRECTORY | os.O_NOFOLLOW)
    try:
        info = os.fstat(directory)
        if (info.st_uid != os.getuid() or info.st_mode & 0o777 != 0o700
                or not os.path.samestat(info, store.stat())):
            raise ValueError("Use a private, owner-only directory.")
        temp = "." + secrets.token_hex(16)
        fd = os.open(temp, os.O_CREAT | os.O_WRONLY | os.O_EXCL, 0o600, dir_fd=directory)
        try:
            with os.fdopen(fd, "w") as stream:
                json.dump(record, stream, sort_keys=True)
                stream.flush()
                os.fsync(stream.fileno())
            os.link(temp, record["attempt"] + ".json", src_dir_fd=directory, dst_dir_fd=directory)
            os.fsync(directory)
        finally:
            os.unlink(temp, dir_fd=directory)
    finally:
        os.close(directory)


def read_packet(path):
    fd = os.open(path, os.O_RDONLY | os.O_NOFOLLOW | os.O_NONBLOCK)
    with os.fdopen(fd, "rb") as stream:
        if not stat.S_ISREG(os.fstat(fd).st_mode):
            raise ValueError("Use a regular file for rehearsal evidence.")
        data = stream.read(1_048_577)
        if len(data) > 1_048_576:
            raise ValueError("Rehearsal file exceeds 1 MiB.")
        return data


def sandbox():
    """Only trusted system libraries, interpreter and two reviewer modules are mounted."""
    root = Path(__file__).resolve().parent
    command = [
        "/usr/bin/setpriv", "--bounding-set=-all", "--inh-caps=-all", "--ambient-caps=-all",
        "--no-new-privs", "/usr/bin/bwrap", "--unshare-all", "--die-with-parent",
        "--new-session", "--clearenv",
        "--ro-bind", "/usr/bin/python3.12", "/usr/bin/python3.12",
        "--ro-bind", "/usr/lib", "/usr/lib", "--ro-bind", "/usr/lib64", "/usr/lib64",
        "--symlink", "usr/lib", "/lib", "--symlink", "usr/lib64", "/lib64",
    ]
    for module in ("shadow_checks.py", "shadow_review.py"):
        command.extend(["--ro-bind", str(root / module), "/review/" + module])
    return command + ["--remount-ro", "/", "--", "/usr/bin/python3.12", "-ISB"]


def rehearse(args):
    if not (sys.flags.isolated and sys.flags.no_site and sys.dont_write_bytecode):
        raise ValueError("Launch with python3.12 -ISB.")
    paths = (args.snapshot, args.change)
    original = tuple(map(read_packet, paths))
    packet = json.dumps([data.decode("utf-8") for data in original]).encode()
    worker = subprocess.run(
        sandbox() + ["-c", "import sys; sys.path.insert(0, '/review'); import shadow_review; shadow_review.main()"],
        cwd="/", env={}, input=packet, capture_output=True, timeout=15,
    )
    if worker.returncode:
        raise ValueError("Isolated reviewer failed. Check Linux sandbox support.")
    record = json.loads(worker.stdout)
    if tuple(map(read_packet, paths)) != original:
        raise ValueError("Evidence changed during assessment. Reassess before handoff.")
    record.update(kind="shadow-rehearsal-record/v1", attempt=secrets.token_hex(16),
                  recorded_at=datetime.now(timezone.utc).isoformat(),
                  observation=hashlib.sha256(packet).hexdigest())
    save(args.store, record)
    print(json.dumps(record, sort_keys=True))


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--rehearse", required=True, action="store_true")
    parser.add_argument("--store", required=True, type=Path)
    parser.add_argument("--snapshot", required=True, type=Path)
    parser.add_argument("--change", required=True, type=Path)
    try:
        rehearse(parser.parse_args())
    except (OSError, ValueError, subprocess.TimeoutExpired) as exc:
        parser.error(f"Blocked. No usable assessment. {exc}")


if __name__ == "__main__":
    main()
