"""Build the probes and run one offline PC SMP fixture at a time."""

import argparse
import hashlib
import json
import lzma
import os
from pathlib import Path
import shutil
import signal
import struct
import subprocess
import time

campaign = Path(__file__).resolve().parent
prior = campaign.parent / "2027-01-02-native-x86_64"
work = campaign.parents[2] / ".work/a2-native-x86_64-codex"
build = work / "build/bin/pc-x86_64-smp/AROS"
frozen = work / "r2/native-runtime"
stage = work / "r2" / os.environ.get("R2_SCATTER_STAGE", "scatter")
raw = campaign / "raw"
home = str(Path.home())


def command(*argv):
    argv = [str(a) for a in argv]
    print(json.dumps(argv).replace(home, "$HOME"), flush=True)
    subprocess.run(["rtk", "proxy", *argv], check=True)


def digest(path):
    with path.open("rb") as file:
        return hashlib.file_digest(file, "sha256").hexdigest()


def record(name, data):
    with (raw / name).open("x") as file:
        file.write(json.dumps(data, indent=2).replace(home, "$HOME") + "\n")


def prepare():
    stage.mkdir()
    raw.mkdir(exist_ok=True)
    command(work / "toolchain/x86_64-aros-gcc", f"--sysroot={build / 'Developer'}",
            "-O2", "-mcmodel=large", "-static", "-m64", "-mno-red-zone",
            "-mno-ms-bitfields", campaign / "probe.c", "-o", stage / "R2Probe")
    tools = Path.home() / "aros-sdk/amiga-m68k/current/bin"
    for source, name in ((campaign / "fragment.s", "R2Mem"), (prior / "availability.s", "R2Avail")):
        obj, binary = stage / (name + ".o"), stage / (name + ".bin")
        command(tools / "m68k-aros-as", "-m68000", "-o", obj, source)
        command(tools / "m68k-aros-objcopy", "-O", "binary", "-j", ".text", obj, binary)
        data = binary.read_bytes()
        data += bytes(-len(data) % 4)
        words = len(data) // 4
        (stage / name).write_bytes(struct.pack(">8I", 1011, 0, 1, 0, 0, words, 1001, words)
                                   + data + struct.pack(">I", 1010))
    (stage / "kernel").write_bytes(lzma.decompress((build / "boot/pc-smp/kernel.xz").read_bytes()))
    shutil.copyfile(build / "Libs/m68kemu.library", stage / "m68kemu.library")
    record(stage.name + "-prepared.json", {name: digest(stage / name) for name in
                                         ("kernel", "m68kemu.library", "R2Probe", "R2Mem", "R2Avail")})


def boot(arm, cpu, workload, name):
    if workload.startswith("make"):
        if arm not in ("original", "scatter"):
            raise ValueError("Make diagnostics use the original or scatter fixture")
    elif arm == "original":
        raise ValueError("Memory probes use the contiguous or scatter R2 kernel")
    run = stage / name
    run.mkdir()
    inputs = json.loads((prior / "raw/native-runtime-experimental-interpreter-1-manifest.json").read_text())
    argv = [value.replace("$HOME", home) for value in inputs["argv"]]
    paths = argv[argv.index("-initrd") + 1].split(",")
    assert digest(Path(argv[argv.index("-kernel") + 1])) == inputs["modules"]["bootstrap"]
    for value, expected in zip(paths, list(inputs["modules"].values())[1:], strict=True):
        assert digest(Path(value)) == expected
    manifest = {}
    if workload.startswith("make"):
        base = work / "r2/make-watchdog/original-interpreter.img"
        fixture = json.loads((prior / "raw/original-fixture-make-watchdog.json").read_text())
        assert digest(base) == fixture["original-interpreter"]
        startup = (work / "r2/make-watchdog/Startup-Sequence").read_text().splitlines()
        startup[-1] = f"C:R2Probe {cpu} {int(arm == 'scatter')} make-watchdog"
        startup.insert(-1, f"SetEnv R2_SUPPRESS_REQUESTER {int(workload == 'make-suppress')}")
        if workload == "make-assign":
            startup[-1:-1] = ["MakeDir RAM:R2Include", "Assign INCLUDE: RAM:R2Include"]
        args = "\n".join(startup) + "\n"
        overlay = {"m68kemu.library": stage / "m68kemu.library"}
        if arm == "scatter":
            paths[0] = str(stage / "kernel")
            overlay["m68kjit.library"] = work / "r2/scatter-controls/m68kjit.library"
    else:
        base = frozen / f"experimental-{cpu}.img"
        fixture = json.loads((prior / "raw/experimental-fixture-native-runtime.json").read_text())
        assert digest(base) == fixture[f"experimental-{cpu}"]
        args = ("FailAt 21\nStack 262144\nMakeDir RAM:T\nAssign T: RAM:T\n"
                f"MakeDir RAM:ENV\nAssign ENV: RAM:ENV\nC:R2Probe {cpu} {workload}\n")
        overlay = {item: stage / item for item in ("R2Probe", "R2Mem", "R2Avail")}
        if arm == "scatter":
            paths[0] = str(stage / "kernel")
            overlay["m68kemu.library"] = stage / "m68kemu.library"
    if arm == "original":
        orig = json.loads((prior / "raw/original-interpreter-1-manifest.json").read_text())
        paths[0] = orig["argv"][orig["argv"].index("-initrd") + 1].split(",")[0].replace("$HOME", home)
    base_hash = digest(base)
    image = run / "stage.img"
    command("cp", "--reflink=auto", "--sparse=always", base, image)
    image.chmod(0o644)
    startup = run / "Startup-Sequence"
    startup.write_text(args)
    overlay["Startup-Sequence"] = startup
    for target, source in overlay.items():
        drawer = "Libs" if target.endswith(".library") else ("S" if target == "Startup-Sequence" else "C")
        command("mcopy", "-oQ", "-i", f"{image}@@1M", source, f"::/{drawer}/{target}")
        manifest[target] = digest(source)
    image.chmod(0o444)
    disk, serial = run / "disk.qcow2", run / "serial.log"
    command("qemu-img", "create", "-f", "qcow2", "-F", "raw", "-b", image, disk)
    argv[argv.index("-initrd") + 1] = ",".join(paths)
    argv[argv.index("-drive") + 1] = f"file={disk},if=ide,format=qcow2"
    argv[argv.index("-serial") + 1] = f"file:{serial}"
    timeout = 45 if workload.startswith("make") else 120
    record(name + "-manifest.json", {"arm": arm, "engine": cpu, "workload": workload, "argv": argv,
                                    "base": base_hash, "staged": digest(image), "overlay": manifest,
                                    "modules": {Path(p).name: digest(Path(p)) for p in paths},
                                    "timeout_seconds": timeout})
    start, stop = time.monotonic(), "exit"
    with (run / "qemu.log").open("wb") as log:
        vm = subprocess.Popen(["rtk", "proxy", *argv], stdout=log, stderr=subprocess.STDOUT,
                              start_new_session=True)
        try:
            while vm.poll() is None:
                if serial.exists() and b"R2 DONE" in serial.read_bytes():
                    stop = "marker"
                    break
                if time.monotonic() - start >= timeout:
                    stop = "timeout"
                    break
                time.sleep(.2)
        finally:
            if vm.poll() is None:
                os.killpg(vm.pid, signal.SIGTERM)
                try:
                    vm.wait(timeout=3)
                except subprocess.TimeoutExpired:
                    os.killpg(vm.pid, signal.SIGKILL)
                    vm.wait()
    for source in (serial, run / "qemu.log"):
        if source.exists():
            shutil.copyfile(source, raw / (name + "-" + source.name + ".txt"))
    record(name + "-lifecycle.json", {"stop": stop, "seconds": time.monotonic() - start,
                                    "exit": vm.returncode, "base_unchanged": base_hash == digest(base)})
    print(name, stop, flush=True)


parser = argparse.ArgumentParser()
subcommands = parser.add_subparsers(dest="action", required=True)
subcommands.add_parser("prepare")
runner = subcommands.add_parser("boot")
runner.add_argument("arm", choices=("contiguous", "scatter", "original"))
runner.add_argument("cpu", choices=("interpreter", "jit"))
runner.add_argument("workload", choices=("fragment", "fine", "medium", "cold", "cold-preopen", "log-only",
                                        "make-watchdog", "make-suppress", "make-assign"))
runner.add_argument("name")
options = parser.parse_args()
command("bash", Path.home() / "aros-sdk/tools/disk-check.sh", work, 10)
if options.action == "prepare":
    prepare()
else:
    boot(options.arm, options.cpu, options.workload, options.name)
