#!/usr/bin/env python3
"""Real standalone direct-multiboot QEMU; bounded, no hosted-kernel fallback."""
from common import *
import argparse,time,signal,os,shutil,lzma,gzip,hashlib
p=argparse.ArgumentParser(); p.add_argument('run_id'); p.add_argument('--command',required=True); p.add_argument('--existing-volume',action='store_true'); a=p.parse_args()
guard(); runs=WORK/'runs'; runs.mkdir(exist_ok=True)
assert len(list((CAMPAIGN/'raw').glob('*-lifecycle.json')))<5,'Native five-boot limit'
run=runs/a.run_id; assert not run.exists(),'Never replace a native run'; run.mkdir()
aros=WORK/'build/bin/pc-x86_64-smp/AROS'
inputs_dir=WORK/'boot-inputs'; inputs_dir.mkdir(exist_ok=True)
derived=[]
def raw_module(name,choices):
    source=next((p for p in choices if p.exists()),None); assert source,name
    data=source.read_bytes()
    if source.suffix=='.xz': data=lzma.decompress(data)
    elif source.suffix=='.gz': data=gzip.decompress(data)
    key=hashlib.sha256(data).hexdigest(); path=inputs_dir/(name+'-'+key)
    if path.exists(): assert path.read_bytes()==data
    else: path.write_bytes(data)
    derived.append(dict(name=name,source=str(source),source_sha256=sha(source),uncompressed_sha256=key))
    return path
bootstrap=raw_module('bootstrap',list(aros.glob('boot/*/bootstrap'))+list(aros.glob('boot/*/bootstrap.xz'))+list(aros.glob('boot/*/bootstrap.gz')))
modules=[]
for name in ('kernel','aros-bsp.pkg','aros-legacy.pkg'):
    choices=list(aros.glob('boot/*/'+name+'.xz'))+list(aros.glob('boot/*/'+name+'.gz'))+list(aros.glob('boot/*/'+name)); modules.append(raw_module(name,choices))
for name in ('aros-base.pkg','aros-fs.pkg'):
    choices=[aros/'boot'/(name+'.xz'),aros/'boot'/(name+'.gz'),aros/'boot'/name]; modules.append(raw_module(name,choices))
for name in ('shell.resource','shellcommands.resource'):
    modules.append(raw_module(name,[aros/'Devs'/name]))
stage=run/'stage'; (stage/'S').mkdir(parents=True); (stage/'C').mkdir(); (stage/'L').mkdir(); (stage/'Libs').mkdir()
for path in (WORK/'clients/C').iterdir():
    if path.is_file(): shutil.copy2(path,stage/'C'/path.name)
# Native runtime libraries if produced; no hosted library is substituted.
for name in ('stdc.library','stdcio.library','posixc.library','pthread.library','m68kemu.library','m68kjit.library'):
    path=aros/'Libs'/name
    if path.exists(): shutil.copy2(path,stage/'Libs'/name)
(stage/'S/Startup-Sequence').write_text('FailAt 21\n'+a.command+'\nC:A2PowerOff\n')
inputs={str(path.relative_to(stage)):sha(path) for path in sorted(stage.rglob('*')) if path.is_file()}
iso=run/'volume.iso'; command('xorriso','-as','mkisofs','-quiet','-R','-J','-V','A2Native','-o',iso,stage)
machine='pc-i440fx-8.2' if a.existing_volume else 'pc-q35-8.2'
volume={}
if a.existing_volume:
    base=WORK/'references/pc-k0-prepared.img'
    expected=json.loads((CAMPAIGN/'raw/existing-volume-manifest.json').read_text())
    assert sha(base)==expected['prepared_sha256']
    disk=run/'disk.qcow2'; command('qemu-img','create','-f','qcow2','-F','raw','-b',base,disk)
    volume=dict(base=str(base),base_sha256=sha(base),format='qcow2',startup_sha256=expected['startup_sha256'])
argv=['qemu-system-x86_64','-machine',machine+',max-ram-below-4g=256M','-accel','tcg,thread=multi','-cpu','max','-smp','2','-m','768',
    '-display','none','-serial','file:'+str(run/'serial.log'),'-monitor','none','-nic','none','-no-reboot',
    '-kernel',str(bootstrap),'-initrd',','.join(map(str,modules))]
if a.existing_volume:
    argv+=['-append','vesa=640x480x8 ATA=32bit nomonitors debug=serial','-drive','file='+str(disk)+',if=ide,format=qcow2']
else:
    argv+=['-append','bootdevice=CD0 novesa ATA=32bit nomonitors serialdebug=1','-cdrom',str(iso)]
manifest=dict(schema='a2-native-qemu-v1',utc=utc(),run_id=a.run_id,source_revision=REVISION,accelerator='TCG',platform='AROS standalone pc-x86_64 SMP',
    command=a.command,qemu_argv=argv,bootstrap=dict(path=str(bootstrap),sha256=sha(bootstrap)),modules=[dict(path=str(p),sha256=sha(p)) for p in modules],
    stage_files=inputs,derived_boot_inputs=derived,iso_sha256=sha(iso),existing_volume=volume,provision_bytes=805306368,vcpus=2,timeout_seconds=300,runner_sha256=sha(Path(__file__)))
(CAMPAIGN/'raw'/(a.run_id+'-manifest.json')).write_text(public(json.dumps(manifest,indent=2))+'\n')
start=time.monotonic(); status=124
with (run/'qemu.log').open('wb') as out:
    proc=subprocess.Popen(['rtk','proxy',*argv],stdout=out,stderr=subprocess.STDOUT,start_new_session=True)
    try: status=proc.wait(timeout=300)
    except subprocess.TimeoutExpired:
        os.killpg(proc.pid,signal.SIGTERM)
        try: proc.wait(timeout=3)
        except subprocess.TimeoutExpired: os.killpg(proc.pid,signal.SIGKILL); proc.wait()
for name in ('serial','qemu'):
    path=run/(name+'.log')
    if path.exists(): (CAMPAIGN/'raw'/(a.run_id+'-'+name+'.txt')).write_text(public(path.read_text(errors='replace')))
text=(run/'serial.log').read_text(errors='replace') if (run/'serial.log').exists() else ''
result=dict(qemu_exit_code=status,elapsed_seconds=time.monotonic()-start,complete_native_marker='A2_NATIVE_COMPLETE' in text,
    native_cpp_marker='A2_NATIVE_CPP' in text,mapping_marker='[smpmmap] DONE:' in text,guest_transport='inspect independent markers; exit alone is not a memory verdict')
(CAMPAIGN/'raw'/(a.run_id+'-lifecycle.json')).write_text(json.dumps(result,indent=2)+'\n')
print(json.dumps(result)); print(public(text[-5000:]))
raise SystemExit(0 if result['complete_native_marker'] or result['mapping_marker'] else 1)
