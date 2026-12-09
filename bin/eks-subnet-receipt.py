import hashlib
import json
import os
import stat
import subprocess
import sys
import tempfile
import time
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
MODULE = "modules/eks-cluster"
SUITE = "tests/plan.tftest.hcl"
CHECK = "eks-subnets"
TARGET = "rejects_duplicate_subnets"
CASES = {"auto_mode_by_default","managed_size_l","rejects_single_subnet","rejects_duplicate_subnets",
         "rejects_empty_subnet","rejects_blank_subnet","rejects_padded_subnet","rejects_null_subnet","rejects_old_version"}
PINS = {"main.tf":"5fbf0af4b81ce75d478af814acb643c8bc66dd68","outputs.tf":"b32ff6b72af0867e8a69c6975a22318542455c36",
        "versions.tf":"6f6f54300d9a7194a6864372363c6331a70b4894",SUITE:"828fcda30a3eba169e49f3f0ca4089515cb3a436",
        "variables.tf":None}
PACKAGES = {"aws/terraform-provider-aws_6.75.0_linux_amd64.zip": (174492519,"165a8e11567121976a305d34aad552e5ee0a1f971b74f005e0afd0492b0062be")}


def git(*args):
    env = {"PATH": os.defpath, "LC_ALL": "C", "GIT_CONFIG_GLOBAL": os.devnull, "GIT_CONFIG_NOSYSTEM": "1",
           "GIT_NO_LAZY_FETCH": "1", "GIT_ALLOW_PROTOCOL": ""}
    return subprocess.run(["git", "--no-replace-objects", *args], cwd=ROOT, env=env, stdin=subprocess.DEVNULL,
                          capture_output=True, timeout=5, check=True).stdout


def project(revision, source):
    for name, pin in PINS.items():
        path = MODULE + "/" + name
        row = git("ls-tree", revision, "--", path).partition(b"\t")[0].decode().split()
        if len(row) != 3 or row[:2] != ["100644", "blob"] or (pin is not None and row[2] != pin):
            return False
        if int(git("cat-file", "-s", row[2])) > 262144:
            return False
        out = source / name
        out.parent.mkdir(parents=True, exist_ok=True)
        out.write_bytes(git("cat-file", "blob", row[2]))
    return True


def prepare_mirror(cache, dest):
    for name, (size, digest) in PACKAGES.items():
        relative = Path("registry.opentofu.org/hashicorp") / name
        source = cache / relative
        if not source.is_absolute() or source.resolve() != source:
            return False
        out = dest / relative
        out.parent.mkdir(parents=True, exist_ok=True)
        fd = os.open(source, os.O_RDONLY | os.O_NOFOLLOW | os.O_NONBLOCK)
        with os.fdopen(fd, "rb") as src, out.open("xb") as target:
            info = os.fstat(src.fileno())
            if not stat.S_ISREG(info.st_mode) or info.st_size != size:
                return False
            hasher = hashlib.sha256()
            left = size
            while left:
                chunk = src.read(min(1048576, left))
                if not chunk:
                    return False
                hasher.update(chunk)
                target.write(chunk)
                left -= len(chunk)
            if src.read(1) or hasher.hexdigest() != digest:
                return False
    return True


def classify(proc):
    if len(proc.stdout) > 1048576:
        return "unknown"
    events = [json.loads(line) for line in proc.stdout.splitlines()]
    results = [e["test_run"] for e in events if e.get("type") == "test_run"]
    if len(results) != len(CASES) or any(r["path"] != SUITE for r in results):
        return "unknown"
    states = {r["run"]: r["status"] for r in results}
    summaries = [e["test_summary"] for e in events if e.get("type") == "test_summary"]
    if states.keys() != CASES or len(summaries) != 1:
        return "unknown"
    if proc.returncode == 0 and set(states.values()) == {"pass"} and summaries[0]["passed"] == len(CASES):
        return "pass"
    errors = [e for e in events if e.get("type") == "diagnostic" and e["diagnostic"]["severity"] == "error"]
    if (proc.returncode == 1 and states[TARGET] == "error" and summaries[0]["errored"] == 1
            and summaries[0]["failed"] == 0 and len(errors) == 1 and errors[0].get("@testrun") == TARGET
            and errors[0].get("@testfile") == SUITE and errors[0]["diagnostic"]["summary"] == "Missing expected failure"):
        return "fail"
    return "unknown"


def observe(revision, cache, work):
    source = work / "module"
    mirror = work / "mirror"
    if not project(revision, source) or not prepare_mirror(cache, mirror):
        return "unknown"
    env = {"PATH": os.defpath, "HOME": str(work), "TMPDIR": str(work), "LC_ALL": "C",
           "TF_IN_AUTOMATION": "1", "CHECKPOINT_DISABLE": "1"}
    command = ["unshare", "--user", "--map-root-user", "--net", "--", "tofu"]
    options = {"cwd":source,"env":env,"stdin":subprocess.DEVNULL,"capture_output":True,"timeout":180}
    init = subprocess.run([*command, "init", "-backend=false", "-input=false", "-no-color",
                           "-plugin-dir=" + str(mirror)], **options)
    if init.returncode:
        return "unknown"
    return classify(subprocess.run([*command, "test", "-json", "-filter=" + SUITE], **options))


def main():
    if len(sys.argv) != 2:
        return 2
    revision = git("rev-parse", "--verify", "HEAD^{commit}").decode().strip()
    try:
        with tempfile.TemporaryDirectory() as scratch:
            status = observe(revision, Path(sys.argv[1]), Path(scratch))
        if git("rev-parse", "--verify", "HEAD^{commit}").decode().strip() != revision:
            status = "unknown"
    except (OSError, ValueError, KeyError, subprocess.SubprocessError):
        status = "unknown"
    observed = time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime())
    row = {"name": CHECK, "revision": revision, "observed_at": observed, "status": status}
    print(json.dumps({"schema": "gatekit/v1", "checks": [row]}, separators=(",", ":")))
    return {"pass": 0, "fail": 1, "unknown": 2}[status]


if __name__ == "__main__":
    sys.exit(main())

