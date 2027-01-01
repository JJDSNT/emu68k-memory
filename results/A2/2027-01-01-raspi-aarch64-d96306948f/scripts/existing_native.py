#!/usr/bin/env python3
"""Bounded existing native control; no writes to shared build, SDK or image."""
from common import *
import argparse,os,signal,time,shutil
p=argparse.ArgumentParser(); p.add_argument('phase',choices=['prepare','run']); p.add_argument('--run-id',default='native-control'); a=p.parse_args()
def command(*args,**kw):
    print('COMMAND',public(json.dumps(list(map(str,args)))),flush=True)
    return subprocess.run(['rtk','proxy',*map(str,args)],check=True,**kw)
command('bash',Path.home()/'aros-sdk/tools/disk-check.sh',WORK,10)
avail=int(next(l.split()[1] for l in Path('/proc/meminfo').read_text().splitlines() if l.startswith('MemAvailable:')))*1024
assert avail>=1073741824
control=Path.home()/'aros-crt/.work/a64'; tools=Path.home()/'aros-sdk/raspi-aarch64/2026-12-24-8ccf1f6826-gcc16.2/crosstools'
if a.phase=='prepare':
    assert not WORK.exists(),'Do not overwrite native preparation'; WORK.mkdir()
    start=time.monotonic(); refs=WORK/'references'; refs.mkdir(); sdk=WORK/'sdk'; sdk.mkdir()
    for name in ['include','lib']: (sdk/name).symlink_to(control/'control/Developer'/name)
    boot=WORK/'boot'; boot.mkdir()
    for name in ['aros-aarch64-raspi.img','aros-aarch64-bsp.rom','bcm2710-rpi-3-b.dtb']:
        shutil.copy2(control/'ctl'/name,boot/name); (boot/name).chmod(0o444)
    client=WORK/'A2Native'; source=CAMPAIGN/'scripts/native_capability.c'
    command(tools/'aarch64-aros-gcc','--sysroot='+str(sdk),'-O2','-mcmodel=large','-static',source,'-Wl,-Map='+str(WORK/'client.map'),'-o',client,timeout=120)
    original=control/'card.img'; before=sha(original); mtime=original.stat().st_mtime_ns
    volume=refs/'prepared.img'; command('cp','--reflink=auto','--sparse=always',original,volume)
    assert sha(volume)==before
    startup=refs/'Startup-Sequence'; startup.write_text('FailAt 21\nStack 262144\nMakeDir RAM:T\nAssign T: RAM:T\nMakeDir RAM:ENV\nAssign ENV: RAM:ENV\nC:A2Native 5\nIf WARN\n Quit 20\nEndIf\nC:A2Native 30\n')
    env=dict(os.environ,MTOOLS_SKIP_CHECK='1'); partition=str(volume)+'@@1M'
    command('mcopy','-oQ','-i',partition,client,'::/C/A2Native',env=env)
    command('mcopy','-oQ','-i',partition,startup,'::/S/Startup-Sequence',env=env)
    assert sha(original)==before and original.stat().st_mtime_ns==mtime; volume.chmod(0o444)
    selected={str(p):sha(p) for p in sorted(boot.iterdir())}
    for name in ['exec/memory.h','exec/execbase.h','aros/config.h','aros/system.h','aros/kernel.h','proto/kernel.h','devices/timer.h']:
        path=sdk/'include'/name
        if path.is_file(): selected[str(path.resolve())]=sha(path)
    for name in ['libexec.a','libstdc.static.a','libautoinit.a','libarossupport.a','startup.o','libdos.a','libdebug.a']:
        path=sdk/'lib'/name
        if path.is_file(): selected[str(path.resolve())]=sha(path)
    for path in [tools/'aarch64-aros-gcc',tools/'aarch64-aros-ld']: selected[str(path)]=sha(path)
    result=dict(utc=utc(),source_revision='UNQUALIFIED: reported control baseline 8ccf1f6826, exact source-to-binary correspondence unestablished',
        source_image=str(original),source_sha256=before,source_unchanged=True,prepared_sha256=sha(volume),startup_sha256=sha(startup),
        observer_sha256=sha(source),client_sha256=sha(client),selected_inputs=selected,preparation_seconds=time.monotonic()-start)
    (CAMPAIGN/'raw/existing-native-manifest.json').write_text(public(json.dumps(result,indent=2))+'\n')
    shutil.copy2(WORK/'client.map',CAMPAIGN/'raw/client-link-map.txt')
    (CAMPAIGN/'raw/client-link-map.txt').write_text(public((CAMPAIGN/'raw/client-link-map.txt').read_text()))
    print(public(json.dumps(result,indent=2))); raise SystemExit(0)
assert len(list((CAMPAIGN/'raw').glob('*-lifecycle.json')))<5
base=WORK/'references/prepared.img'; manifest=json.loads((CAMPAIGN/'raw/existing-native-manifest.json').read_text()); assert sha(base)==manifest['prepared_sha256']
run=WORK/'runs'/a.run_id; assert not run.exists(); run.mkdir(parents=True)
disk=run/'disk.qcow2'; command('qemu-img','create','-f','qcow2','-F','raw','-b',base,disk)
boot=WORK/'boot'; argv=['qemu-system-aarch64','-M','raspi3b','-accel','tcg,thread=multi','-m','1G','-kernel',str(boot/'aros-aarch64-raspi.img'),'-dtb',str(boot/'bcm2710-rpi-3-b.dtb'),'-initrd',str(boot/'aros-aarch64-bsp.rom'),'-drive','file='+str(disk)+',if=sd,format=qcow2','-serial','null','-serial','file:'+str(run/'serial.log'),'-display','none','-monitor','none','-nic','none','-no-reboot']
(CAMPAIGN/'raw'/(a.run_id+'-command.json')).write_text(public(json.dumps(dict(utc=utc(),argv=argv,base_sha256=sha(base),runner_sha256=sha(Path(__file__))),indent=2))+'\n')
start=time.monotonic(); status=124
with (run/'qemu.log').open('wb') as out:
    proc=subprocess.Popen(['rtk','proxy',*argv],stdout=out,stderr=subprocess.STDOUT,start_new_session=True)
    try: status=proc.wait(timeout=300)
    except subprocess.TimeoutExpired:
        os.killpg(proc.pid,signal.SIGTERM)
        try: proc.wait(timeout=3)
        except subprocess.TimeoutExpired: os.killpg(proc.pid,signal.SIGKILL); proc.wait()
for name in ['serial','qemu']:
    path=run/(name+'.log')
    if path.exists(): (CAMPAIGN/'raw'/(a.run_id+'-'+name+'.txt')).write_text(public(path.read_text(errors='replace')))
text=(run/'serial.log').read_text(errors='replace') if (run/'serial.log').exists() else ''
result=dict(qemu_exit_code=status,elapsed_seconds=time.monotonic()-start,completed_observers=text.count('A2_NATIVE_COMPLETE'),
    scope='exact experimental native control; source-to-binary provenance unqualified',base_unchanged=sha(base)==manifest['prepared_sha256'])
(CAMPAIGN/'raw'/(a.run_id+'-lifecycle.json')).write_text(json.dumps(result,indent=2)+'\n'); print(json.dumps(result)); print(text[-3000:])
raise SystemExit(0 if result['completed_observers']==2 else 1)
