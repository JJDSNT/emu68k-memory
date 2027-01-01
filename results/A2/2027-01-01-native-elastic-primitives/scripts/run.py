from common import *
import argparse,time,signal
p=argparse.ArgumentParser(); p.add_argument('target',choices=WORKS); p.add_argument('run_id'); a=p.parse_args()
guard(a.target); work=WORKS[a.target]; phase=work/'elastic-primitives'
assert len(list((CAMPAIGN/'raw').glob(a.target+'-*-lifecycle.json')))<4,'four-boot target limit'
run=phase/'runs'/a.run_id; assert not run.exists(); run.mkdir(parents=True)
replacement=a.run_id=='replacement'
base=phase/('prepared-replacement.img' if replacement else 'prepared.img'); v=json.loads((CAMPAIGN/'raw'/(a.target+('-replacement-volume.json' if replacement else '-volume.json'))).read_text()); assert sha(base)==v['prepared_sha256']
disk=run/'disk.qcow2'; command('qemu-img','create','-f','qcow2','-F','raw','-b',base,disk)
if a.target=='x86_64':
    inputs=work/'boot-inputs'; names=['bootstrap','kernel','aros-bsp.pkg','aros-legacy.pkg','aros-base.pkg','aros-fs.pkg','shell.resource','shellcommands.resource']; selected={}
    for name in names:
        matches=list(inputs.glob(name+'-*')); assert len(matches)==1,(name,matches); selected[name]=matches[0]
    argv=['qemu-system-x86_64','-machine','pc-i440fx-8.2,max-ram-below-4g=256M','-accel','tcg,thread=multi','-cpu','max','-smp','2','-m','768','-kernel',str(selected['bootstrap']),'-initrd',','.join(str(selected[n]) for n in names[1:]),'-append','vesa=640x480x8 ATA=32bit nomonitors debug=serial','-drive','file='+str(disk)+',if=ide,format=qcow2','-serial','file:'+str(run/'serial.log')]
else:
    boot=work/'boot'; selected={n:boot/n for n in ['aros-aarch64-raspi.img','aros-aarch64-bsp.rom','bcm2710-rpi-3-b.dtb']}
    argv=['qemu-system-aarch64','-M','raspi3b','-accel','tcg,thread=multi','-m','1G','-kernel',str(selected['aros-aarch64-raspi.img']),'-dtb',str(selected['bcm2710-rpi-3-b.dtb']),'-initrd',str(selected['aros-aarch64-bsp.rom']),'-drive','file='+str(disk)+',if=sd,format=qcow2','-serial','null','-serial','file:'+str(run/'serial.log')]
argv+=['-display','none','-monitor','none','-nic','none','-no-reboot']
manifest=dict(utc=utc(),target=a.target,argv=argv,boot_inputs={n:dict(path=str(p),sha256=sha(p)) for n,p in selected.items()},base_sha256=sha(base),runner_sha256=sha(Path(__file__)),timeout_seconds=300,early_stop='pipeline marker, explicitly not a guest shutdown proof')
(CAMPAIGN/'raw'/(a.target+'-'+a.run_id+'-manifest.json')).write_text(public(json.dumps(manifest,indent=2))+'\n')
start=time.monotonic(); stop='process_exit'
with (run/'qemu.log').open('wb') as out:
    proc=subprocess.Popen(['rtk','proxy',*argv],stdout=out,stderr=subprocess.STDOUT,start_new_session=True)
    while proc.poll() is None:
        path=run/'serial.log'; serial=path.read_text(errors='replace') if path.exists() else ''
        if 'A2_ELASTIC_PIPELINE_COMPLETE' in serial: stop='pipeline_complete'; break
        if time.monotonic()-start>=300: stop='timeout'; break
        time.sleep(.2)
    if proc.poll() is None:
        os.killpg(proc.pid,signal.SIGTERM)
        try: proc.wait(timeout=3)
        except subprocess.TimeoutExpired: os.killpg(proc.pid,signal.SIGKILL); proc.wait()
for name in ['serial','qemu']:
    path=run/(name+'.log')
    if path.exists(): (CAMPAIGN/'raw'/(a.target+'-'+a.run_id+'-'+name+'.txt')).write_text(public(path.read_text(errors='replace')))
serial=(run/'serial.log').read_text(errors='replace') if (run/'serial.log').exists() else ''
result=dict(utc=utc(),target=a.target,stop_reason=stop,qemu_exit=proc.returncode,elapsed_seconds=time.monotonic()-start,
    observer_completions=serial.count('A2_ELASTIC_COMPLETE'),scientific_verdict='read independent rows; transport alone is not a PASS',base_unchanged=sha(base)==v['prepared_sha256'])
(CAMPAIGN/'raw'/(a.target+'-'+a.run_id+'-lifecycle.json')).write_text(json.dumps(result,indent=2)+'\n')
print(json.dumps(result)); print(public(serial[-3000:])); raise SystemExit(0 if stop=='pipeline_complete' else 1)
