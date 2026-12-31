#!/usr/bin/env python3
"""Read-only environment and input identity capture; no unrestricted env dump."""
import hashlib
import json
import os
from pathlib import Path
import platform
import shutil
import subprocess

research = Path(__file__).resolve().parents[4]
sdk = Path.home() / "aros-sdk"
pair = (sdk / "hosted-x86_64/current").resolve()
source = research / ".work/a1-codex/source"
def run(*command):
    p = subprocess.run(["rtk", "proxy", *map(str, command)], capture_output=True, text=True)
    return dict(command=list(map(str, command)), exit_code=p.returncode,
                stdout=p.stdout, stderr=p.stderr)
def digest(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()
data = dict(host=dict(system=platform.system(), release=platform.release(),
                      machine=platform.machine()), pair=str(pair),
            pair_manifest=json.loads((pair / "pair.json").read_text()),
            relevant_environment={k: os.environ.get(k) for k in (
                "LANG", "LC_ALL", "DISPLAY", "WAYLAND_DISPLAY", "XDG_RUNTIME_DIR",
                "AROS_DISK_MIN_GIB", "AROS_HOST_MIN_GIB")},
            meminfo=Path("/proc/meminfo").read_text(),
            cgroup=Path("/proc/self/cgroup").read_text(),
            commands=[run("lscpu"), run("df", "-B1", "/", "/mnt/c"),
                      run("git", "-C", source, "rev-parse", "HEAD"),
                      run("git", "-C", source, "status", "--porcelain"),
                      run(pair / "bin/x86_64-aros-gcc", "--version"),
                      run(pair / "bin/x86_64-aros-g++", "--version"),
                      run("gcc", "--version"), run("g++", "--version"),
                      run("python3", "--version")],
            hashes={name: digest(pair / name) for name in (
                "pair.json", "bin/x86_64-aros-gcc", "crosstools/x86_64-aros-gcc",
                "crosstools/x86_64-aros-g++", "guest/boot/linux/kernel",
                "guest/boot/linux/AROSBootstrap", "guest/Libs/m68kemu.library")},
            runtime_tools={name: shutil.which(name) for name in (
                "unshare", "mount", "xvfb-run", "timeout", "make", "cmake")})
print(json.dumps(data, indent=2))
