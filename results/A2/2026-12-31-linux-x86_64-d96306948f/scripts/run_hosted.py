#!/usr/bin/env python3
"""Isolated, content-identified AROS boots; distinguishes Shutdown from tests."""
import argparse
import json
import os
from pathlib import Path
import shutil
import signal
import subprocess
import sys
import time
from common import *

p=argparse.ArgumentParser()
p.add_argument("run_id"); p.add_argument("--arm",choices=("baseline","candidate"),default="baseline")
p.add_argument("--command",required=True); p.add_argument("--worker",action="store_true")
p.add_argument("--no-rss",action="store_true"); p.add_argument("--timeout",type=int,default=180)
a=p.parse_args()
output=WORK/"runs"/a.run_id
def save_public(name,path):
    if path.is_file(): (CAMPAIGN/"raw"/(a.run_id+"-"+name+".txt")).write_text(public(path.read_text(errors="replace")))
if not a.worker:
    pair_check(); disk()
    if output.exists() or (CAMPAIGN/"raw"/(a.run_id+"-manifest.txt")).exists(): raise SystemExit("Refusing reused run ID")
    files={str(p.relative_to(WORK/"stage")):sha(p) for p in sorted((WORK/"stage").rglob("*")) if p.is_file()}
    key=__import__('hashlib').sha256(json.dumps(files,sort_keys=True).encode()).hexdigest()
    stage=WORK/"stages"/key
    if not stage.exists():
        stage.parent.mkdir(exist_ok=True); shutil.copytree(WORK/"stage",stage)
    assert all(sha(stage/name)==digest for name,digest in files.items())
    output.mkdir(parents=True)
    module=A1/("stage-"+a.arm)
    layers=[stage,module,PAIR/"guest"]
    manifest=dict(schema="a2-runtime-v1",run_id=a.run_id,timestamp_utc=utc(),source_revision=REVISION,image_revision=IMAGE_REVISION,
        arm=a.arm,command=a.command,pair=str(PAIR),layers=list(map(str,layers)),stage_key=key,stage_files=files,
        provision_bytes=805306368,backend="native" if "A2capability" in a.command else "Moira",chipset="no-external-chipset",
        module_sha256=sha(module/"Libs/m68kemu.library"),kernel_sha256=sha(PAIR/"guest/boot/linux/kernel"),
        bootstrap_sha256=sha(PAIR/"guest/boot/linux/AROSBootstrap"),runner_sha256=sha(Path(__file__)),rss_enabled=not a.no_rss)
    (output/"manifest.json").write_text(json.dumps(manifest,indent=2)+"\n")
    command=["rtk","proxy","setpriv","--pdeathsig","KILL","unshare","-Urmpf","--kill-child","--mount-proc",sys.executable,
             str(Path(__file__).resolve()),a.run_id,"--arm",a.arm,"--command",a.command,"--worker","--timeout",str(a.timeout)]
    if a.no_rss: command.append("--no-rss")
    try: status=subprocess.run(command,timeout=a.timeout+30).returncode
    except subprocess.TimeoutExpired: status=124
    for name,path in (("manifest",output/"manifest.json"),("boot",output/"boot.log"),("guest",output/"upper/probe.log"),
                      ("resident",output/"resident.json"),("lifecycle",output/"lifecycle.json")):
        save_public(name,path)
    print(a.run_id,"transport_exit",status,"(scientific verdicts remain in guest log)")
    raise SystemExit(status)

manifest=json.loads((output/"manifest.json").read_text())
guest,upper,ovwork=(output/n for n in ("guest","upper","overlay-work"))
for path in (guest,upper,ovwork): path.mkdir()
run("mount","-t","overlay","overlay","-o",f"userxattr,lowerdir={':'.join(manifest['layers'])},upperdir={upper},workdir={ovwork}",guest)
exitcode=124; resident=[]; pruned=[]
try:
    (guest/"S/Startup-Sequence").write_text("FailAt 21\nStack 1048576\nAssign ENV: RAM:\nAssign T: RAM:\nSet M68KEMU_CPU interpreter\n"+a.command+" >SYS:probe.log\nC:Shutdown\n")
    config=guest/"boot/linux/AROSBootstrap.conf"; config.write_text(config.read_text()+"\nmemory 768\n")
    environment=dict(os.environ); environment.pop("DISPLAY",None); environment.pop("WAYLAND_DISPLAY",None)
    with (output/"boot.log").open("wb") as log:
        process=subprocess.Popen(["rtk","proxy","xvfb-run","-a","-s","-screen 0 1280x1024x24",str(guest/"boot/linux/AROSBootstrap")],
            cwd=guest,env=environment,stdin=subprocess.PIPE,stdout=log,stderr=log,start_new_session=True)
        try:
            process.stdin.write(b"Execute S:Startup-Sequence\nEndCLI\n"); process.stdin.close()
            deadline=time.monotonic()+a.timeout
            while process.poll() is None and time.monotonic()<deadline:
                if not a.no_rss:
                    names={}
                    for path in Path("/proc").glob("[0-9]*/comm"):
                        try:
                            if path.read_text().strip()=="AROSBootstrap": names[int(path.parent.name)]=path.parent
                        except OSError: pass
                    for pid,path in names.items():
                        try:
                            status={line.split(':',1)[0]:line.split(':',1)[1].strip() for line in (path/"status").read_text().splitlines() if ':' in line}
                            ppid=int(status["PPid"]); role="aros-vm-child" if ppid in names else "bootstrap-parent"
                            rss=int(status["VmRSS"].split()[0])*1024
                            resident.append(dict(t_ns=time.monotonic_ns(),pid=pid,ppid=ppid,role=role,resident_bytes=rss,resident_scope="one host process, identified by PID and role"))
                        except (OSError,KeyError,ValueError): pass
                time.sleep(0.05)
            exitcode=process.returncode if process.poll() is not None else 124
        finally:
            if process.poll() is None:
                os.killpg(process.pid,signal.SIGTERM)
                try: process.wait(timeout=2)
                except subprocess.TimeoutExpired: os.killpg(process.pid,signal.SIGKILL); process.wait()
    (output/"resident.json").write_text(json.dumps(resident,separators=(',',':'))+"\n")
finally:
    # Xvfb's wrapper can exit before its server finishes releasing the cwd.
    # Bounded normal-unmount retries; namespace teardown still contains failure.
    unmount_codes=[]
    for attempt in range(20):
        code=subprocess.run(["rtk","proxy","umount",str(guest)],capture_output=True).returncode
        unmount_codes.append(code)
        if code==0: break
        time.sleep(0.1)
    for path in ovwork.iterdir(): path.chmod(0o700)
    # Discard only byte-identical copy-ups of hashed immutable inputs, never logs.
    for relative,digest in {**manifest["stage_files"],"Libs/m68kemu.library":manifest["module_sha256"]}.items():
        path=upper/relative
        if path.is_file() and sha(path)==digest:
            path.unlink(); pruned.append(dict(path=relative,sha256=digest))
    text=(upper/"probe.log").read_text(errors="replace") if (upper/"probe.log").exists() else ""
    transport=exitcode in (0,1) and "A2_" in text
    (output/"lifecycle.json").write_text(json.dumps(dict(bootstrap_exit_code=exitcode,normal_shutdown=exitcode in (0,1),
        transport_complete=transport,unmount_attempt_codes=unmount_codes,pruned_unchanged_input_copyups=pruned),indent=2)+"\n")
print(text[-6000:])
raise SystemExit(0 if transport else 1)
