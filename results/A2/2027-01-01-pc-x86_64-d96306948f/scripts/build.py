#!/usr/bin/env python3
"""Incremental bounded native build; full live log is persistent from launch."""
from common import *
import sys,time,os
name=sys.argv[1]; targets=sys.argv[2:]; assert name and targets
guard()
clock=WORK/'build-start.json'
if not clock.exists(): clock.write_text(json.dumps(dict(utc=utc(),wall=time.time())))
start=json.loads(clock.read_text())['wall']; remaining=3600-(time.time()-start)
if remaining<=0: raise SystemExit('Native build time budget exhausted')
log=WORK/(name+'.log'); assert not log.exists(),'Do not replace build log'
commandline=['rtk','proxy','make','-j2',*targets]
print('BUILD_COMMAND',public(json.dumps(commandline)),flush=True)
status=124
with log.open('wb') as stream:
    p=subprocess.Popen(commandline,cwd=WORK/'build',stdout=stream,stderr=subprocess.STDOUT)
    try:
        deadline=time.monotonic()+remaining; last=0
        while p.poll() is None:
            if time.monotonic()>deadline: p.terminate(); raise TimeoutError('Native build wall budget')
            if time.monotonic()-last>30:
                print('BUILD_PROGRESS',name,'bytes',log.stat().st_size,flush=True); last=time.monotonic()
                guard()
            time.sleep(1)
        status=p.returncode
    finally:
        if p.poll() is None: p.terminate(); p.wait(timeout=5)
        text=log.read_text(errors='replace')
        (CAMPAIGN/'raw'/(name+'-build-log.txt')).write_text(public(text))
        print(public(text[-6000:]),flush=True)
        print('BUILD_FINAL',name,'exit',status,'elapsed_wall_since_first_build',time.time()-start,'log_sha256',sha(log),flush=True)
raise SystemExit(status)
