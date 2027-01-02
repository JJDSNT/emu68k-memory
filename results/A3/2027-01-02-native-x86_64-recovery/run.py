"""Run isolated AROS standalone boots with immutable inputs and a disk COW."""
import hashlib
import json
import lzma
import os
from pathlib import Path
import shutil
import signal
import subprocess
import sys
import time

campaign = Path(__file__).resolve().parent
root = campaign.parents[2]
work = root / '.work/a2-native-x86_64-codex'
phase = work / 'a35'
raw = campaign / 'raw'
sdk = work / 'build/bin/pc-x86_64-smp/AROS/Developer'
sha = lambda p: hashlib.sha256(p.read_bytes()).hexdigest()
home = str(Path.home())

def call(*args, **kw):
    args = list(map(str, args))
    print('COMMAND', json.dumps(args).replace(home,'$HOME'), flush=True)
    return subprocess.run(['rtk','proxy',*args],check=True,**kw)

def dump(path, record):
    path.write_text(json.dumps(record,indent=2).replace(home,'$HOME')+'\n')

call('bash',Path.home()/'aros-sdk/tools/disk-check.sh',work,10)
phase.mkdir(exist_ok=True)
if sys.argv[1]=='prepare':
    arms = ('baseline','a34','a35')
    probe = campaign/'probe.c'
    tester = phase/'A35Probe'
    source = work/'references/pc-k0-prepared.img'
    baseline = sha(source)
    call(work/'toolchain/x86_64-aros-gcc','--sysroot='+str(sdk),'-O2','-mcmodel=large',
         '-static','-m64','-mno-red-zone','-mno-ms-bitfields',
         probe,'-o',tester)
    manifest={'native_base_sha256':baseline,'probe_sha256':sha(tester),'probe_source_sha256':sha(probe)}
    for arm in arms:
        image = phase/(arm+'.img')
        assert not image.exists()
        call('cp','--reflink=auto','--sparse=always',source,image)
        image.chmod(0o644)
        partition=str(image)+'@@1M'
        env=dict(os.environ,MTOOLS_SKIP_CHECK='1')
        start=phase/'Startup-Sequence'
        start.write_text('FailAt 21\nStack 262144\nC:A35Probe '+arm+'\n')
        call('mcopy','-oQ','-i',partition,tester,'::/C/',env=env)
        call('mcopy','-oQ','-i',partition,start,'::/S/Startup-Sequence',env=env)
        image.chmod(0o444)
        manifest[arm]=sha(image)
    assert sha(source)==baseline
    candidate=phase/'kernel-candidate'
    compressed=work/'build/bin/pc-x86_64-smp/AROS/boot/pc-smp/kernel.xz'
    candidate.write_bytes(lzma.decompress(compressed.read_bytes()))
    manifest['candidate_kernel_sha256']=sha(candidate)
    manifest['a34_kernel_sha256']=sha(work/'a34/kernel-candidate')
    controls=json.loads((campaign.parent/'2027-01-02-native-x86_64-robustness/raw/fixture.json').read_text())
    assert manifest['a34_kernel_sha256']==controls['candidate_kernel_sha256']
    assert baseline==controls['native_base_sha256']
    dump(raw/'fixture.json',manifest)
    sys.exit(0)

arm, name = sys.argv[1:]
assert arm in ('baseline','a34','a35')
assert len(list(raw.glob('*-manifest.json')))<9
run=phase/name
run.mkdir()
base=phase/(arm+'.img')
fixture=json.loads((raw/'fixture.json').read_text())
assert sha(base)==fixture[arm]
disk=run/'disk.qcow2'
call('qemu-img','create','-f','qcow2','-F','raw','-b',base,disk)
inputs=work/'boot-inputs'
modules=['bootstrap','kernel','aros-bsp.pkg','aros-legacy.pkg','aros-base.pkg','aros-fs.pkg','shell.resource','shellcommands.resource']
selected=[next(inputs.glob(module+'-*')) for module in modules]
if arm=='a34':
    selected[1]=work/'a34/kernel-candidate'
    assert sha(selected[1])==fixture['a34_kernel_sha256']
if arm=='a35':
    selected[1]=phase/'kernel-candidate'
    assert sha(selected[1])==fixture['candidate_kernel_sha256']
serial=run/'serial.log'
argv=['qemu-system-x86_64','-machine','pc-i440fx-8.2,max-ram-below-4g=256M',
      '-accel','tcg,thread=multi','-cpu','max','-smp','2','-m','768',
      '-kernel',str(selected[0]),'-initrd',','.join(map(str,selected[1:])),
      '-append','vesa=640x480x8 ATA=32bit nomonitors debug=serial',
      '-drive','file='+str(disk)+',if=ide,format=qcow2','-serial','file:'+str(serial),
      '-display','none','-monitor','none','-nic','none','-no-reboot']
dump(raw/(name+'-manifest.json'),{'arm':arm,'argv':argv,'modules':dict(zip(modules,[sha(p) for p in selected])),'base':sha(base)})
start=time.monotonic()
stop='exit'
with (run/'qemu.log').open('wb') as log:
    vm=subprocess.Popen(['rtk','proxy',*argv],stdout=log,stderr=subprocess.STDOUT,start_new_session=True)
    while vm.poll() is None:
        if serial.exists() and b'A35 DONE' in serial.read_bytes():
            stop='marker'
            break
        if time.monotonic()-start>=300:
            stop='timeout'
            break
        time.sleep(.2)
    if vm.poll() is None:
        os.killpg(vm.pid,signal.SIGTERM)
        try: vm.wait(timeout=3)
        except subprocess.TimeoutExpired:
            os.killpg(vm.pid,signal.SIGKILL)
            vm.wait()
for src in [serial,run/'qemu.log']:
    if src.exists(): shutil.copyfile(src,raw/(name+'-'+src.name+'.txt'))
dump(raw/(name+'-lifecycle.json'),{'stop':stop,'exit':vm.returncode,'seconds':time.monotonic()-start,'base_unchanged':sha(base)==fixture[arm]})
print(name, stop, flush=True)
