#!/usr/bin/env python3
"""Isolated hosted AROS: immutable lowers, per-run upper, bounded subprocesses."""
import argparse
import hashlib
import json
import os
from pathlib import Path
import shutil
import signal
import subprocess
import sys
import time

root = Path(__file__).resolve().parents[4]
campaign = Path(__file__).resolve().parent.parent
work = root / ".work/a1-codex"
p = argparse.ArgumentParser()
p.add_argument("run_id")
p.add_argument("--arm", default="baseline")
p.add_argument("--command", default="C:A1Smoke")
p.add_argument("--worker", action="store_true")
a = p.parse_args()
def run(*args, **kwargs):
    return subprocess.run(["rtk", "proxy", *map(str, args)], check=True, **kwargs)
def digest(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()
pair = (Path.home() / "aros-sdk/hosted-x86_64/current").resolve()
output = work / "runs" / a.run_id
if not a.worker:
    run("bash", Path.home() / "aros-sdk/tools/disk-check.sh", work, "10")
    if output.exists():
        raise SystemExit("Refusing to overwrite run")
    output.mkdir(parents=True)
    layers = [work / "stage-clients", work / ("stage-" + a.arm), pair / "guest"]
    manifest = dict(run_id=a.run_id, arm=a.arm, command=a.command,
                    pair=str(pair), layers=list(map(str, layers)),
                    provision_bytes=512 * 1024 * 1024,
                    module_sha256=digest(layers[1] / "Libs/m68kemu.library"),
                    kernel_sha256=digest(pair / "guest/boot/linux/kernel"),
                    bootstrap_sha256=digest(pair / "guest/boot/linux/AROSBootstrap"),
                    runner_sha256=digest(Path(__file__).resolve()))
    (output / "manifest.json").write_text(json.dumps(manifest, indent=2) + "\n")
    try:
        result = subprocess.run(["rtk", "proxy", "setpriv", "--pdeathsig", "KILL", "unshare",
              "-Urmpf", "--kill-child", "--mount-proc", sys.executable, str(Path(__file__).resolve()),
              a.run_id, "--arm", a.arm, "--command", a.command, "--worker"], timeout=180)
        status = result.returncode
    except subprocess.TimeoutExpired:
        status = 124
    # Upper holds guest-written files; preserve public text with deterministic redaction.
    for name, path in (("manifest", output / "manifest.json"), ("boot", output / "boot.log"),
                       ("guest", output / "upper/a1.log")):
        if path.exists():
            text = path.read_text(errors="replace").replace(str(Path.home()), "$HOME")
            (campaign / "raw" / f"{a.run_id}-{name}.txt").write_text(text)
    print(f"{a.run_id}: hosted worker exit {status}; logs retained under raw/", flush=True)
    raise SystemExit(status)

manifest = json.loads((output / "manifest.json").read_text())
guest, upper, ovwork = (output / name for name in ("guest", "upper", "overlay-work"))
for path in (guest, upper, ovwork):
    path.mkdir()
run("mount", "-t", "overlay", "overlay", "-o",
    f"userxattr,lowerdir={':'.join(manifest['layers'])},upperdir={upper},workdir={ovwork}", guest)
try:
    (guest / "S/Startup-Sequence").write_text(
        "FailAt 21\nStack 1048576\nAssign ENV: RAM:\nAssign T: RAM:\n"
        "Set M68KEMU_CPU interpreter\n" + a.command + " >SYS:a1.log\nC:Shutdown\n")
    config = guest / "boot/linux/AROSBootstrap.conf"
    config.write_text(config.read_text() + "\nmemory 512\n")
    env = dict(os.environ)
    env.pop("DISPLAY", None)
    env.pop("WAYLAND_DISPLAY", None)
    with (output / "boot.log").open("wb") as log:
        process = subprocess.Popen(["rtk", "proxy", "xvfb-run", "-a", "-s", "-screen 0 1280x1024x24",
                                  str(guest / "boot/linux/AROSBootstrap")], cwd=guest,
                                  env=env, stdin=subprocess.PIPE, stdout=log, stderr=log,
                                  start_new_session=True)
        try:
            process.communicate(b"Execute S:Startup-Sequence\nEndCLI\n", timeout=150)
            status = process.returncode
        except subprocess.TimeoutExpired:
            status = 124
        finally:
            if process.poll() is None:
                os.killpg(process.pid, signal.SIGTERM)
                try:
                    process.wait(timeout=2)
                except subprocess.TimeoutExpired:
                    os.killpg(process.pid, signal.SIGKILL)
                    process.wait()
    print((upper / "a1.log").read_text() if (upper / "a1.log").exists() else "No guest a1.log")
finally:
    run("umount", guest)
raise SystemExit(status)
