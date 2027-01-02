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
r2 = work / 'r2'
attempt = os.environ.get('R2_ATTEMPT', '')
phase = r2 / attempt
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
phase.mkdir(parents=True,exist_ok=True)
if sys.argv[1]=='prepare':
    stage = sys.argv[2]
    assert stage in ('original','experimental')
    source = work/'references/pc-k0-prepared.img'
    baseline = sha(source)
    tester = phase/'R2Probe'
    probe_source = Path(os.environ.get('R2_PROBE_SOURCE', campaign/'probe.c'))
    memory_source = Path(os.environ.get('R2_MEMORY_SOURCE', campaign/'memory.s'))
    retry = os.environ.get('R2_RETRY_SIZE')
    if stage=='original':
        call(work/'toolchain/x86_64-aros-gcc','--sysroot='+str(sdk),'-O2','-mcmodel=large',
             '-static','-m64','-mno-red-zone','-mno-ms-bitfields',probe_source,'-o',tester)
        assembler=Path.home()/'aros-sdk/amiga-m68k/current/bin/m68k-aros-as'
        objcopy=assembler.with_name('m68k-aros-objcopy')
        obj, binary=phase/'memory.o',phase/'memory.bin'
        assembler_options = ['-m68000']
        if retry is not None:
            assembler_options.extend(['--defsym', f'R2_RETRY_SIZE={int(retry)}'])
        call(assembler,*assembler_options,'-o',obj,memory_source)
        call(objcopy,'-O','binary','-j','.text',obj,binary)
        import struct
        words=binary.read_bytes()
        words+=bytes((-len(words))%4)
        n=len(words)//4
        (phase/'R2Mem').write_bytes(struct.pack('>8I',1011,0,1,0,0,n,1001,n)+words+struct.pack('>I',1010))
        old=root/'.work/a1-codex/stage-clients/Fixtures'
        shutil.copyfile(old/'cpu-stack',phase/'R2Stack')
        shutil.copyfile(old/'file-io',phase/'R2File')
    manifest={'stage':stage,'native_base_sha256':baseline,'probe_sha256':sha(tester),
              'probe_source_sha256':sha(probe_source),'memory_source_sha256':sha(memory_source),
              'guest_sha256':sha(phase/'R2Mem'),
              'guest_fixtures': {name: sha(phase/name) for name in ('R2Stack','R2File')}}
    if retry is not None:
        manifest['retry_bytes'] = int(retry)
    if stage=='original':
        libs=[Path(os.environ.get('R2_ORIGINAL_MODULE', r2/'original/rebuilt-m68kemu.library')),
              r2/'original/m68kjit.library']
    else:
        build=work/'build/bin/pc-x86_64-smp/AROS'
        libs=[Path(os.environ.get('R2_CANDIDATE_MODULE', build/'Libs/m68kemu.library')),
              build/'Libs/m68kjit.library']
        candidate=phase/'kernel-candidate'
        kernel_source = os.environ.get('R2_CANDIDATE_KERNEL')
        if kernel_source:
            shutil.copyfile(kernel_source, candidate)
        else:
            candidate.write_bytes(lzma.decompress((build/'boot/pc-smp/kernel.xz').read_bytes()))
        manifest['candidate_kernel_sha256']=sha(candidate)
    manifest['libs']={name:sha(lib) for name,lib in zip(('m68kemu.library','m68kjit.library'),libs)}
    runtime_dir = os.environ.get('R2_RUNTIME_LIBS')
    runtime_libs = sorted(Path(runtime_dir).glob('*.library')) if runtime_dir else []
    if runtime_dir and not runtime_libs:
        raise ValueError(f'No runtime libraries found in {runtime_dir}')
    if any(lib.name in manifest['libs'] for lib in runtime_libs):
        raise ValueError('Runtime libraries must not replace the selected emulator modules')
    manifest['runtime_libs'] = {lib.name: sha(lib) for lib in runtime_libs}
    if stage == 'experimental':
        original = json.loads((raw/('original-fixture'+('-'+attempt if attempt else '')+'.json')).read_text())
        shared_inputs = ('native_base_sha256', 'probe_sha256', 'probe_source_sha256',
                         'memory_source_sha256', 'guest_sha256', 'guest_fixtures', 'runtime_libs')
        for key in shared_inputs:
            if key in original and original[key] != manifest[key]:
                raise ValueError(f'Original and candidate differ in {key}')
        if original.get('retry_bytes') != manifest.get('retry_bytes'):
            raise ValueError('Original and candidate must use the same fallback block size')
    applications = {}
    application = os.environ.get('R2_APPLICATION')
    if application not in (None, 'make', 'makeinfo', 'makeinfo-relative',
                            'makeinfo-trace', 'make-ram', 'makeinfo-ram', 'make-watchdog'):
        raise ValueError(f'Unknown application: {application}')
    if os.environ.get('R2_APPLICATIONS') == '1':
        applications = {
            'GNUMake': r2/'GNUMake',
            'MakeInfo': r2/'MakeInfo',
            'R2Makefile': campaign/'guest.make',
            'R2Manual': campaign/'guest.texi',
        }
        manifest['applications'] = {name: sha(path) for name, path in applications.items()}
        if application:
            manifest['application'] = application
    if stage == 'experimental' and (
        original.get('applications') != manifest.get('applications') or
        original.get('application') != application
    ):
        raise ValueError('Original and candidate must use identical applications and inputs')
    for cpu in ('interpreter','jit'):
        arm=stage+'-'+cpu
        image=phase/(arm+'.img')
        assert not image.exists()
        call('cp','--reflink=auto','--sparse=always',source,image)
        image.chmod(0o644)
        partition=str(image)+'@@1M'
        env=dict(os.environ,MTOOLS_SKIP_CHECK='1')
        start=phase/'Startup-Sequence'
        args = f"{cpu} {int(stage == 'experimental')}"
        if application:
            args += f" {application}"
        start.write_text('FailAt 21\nStack 262144\nMakeDir RAM:T\nAssign T: RAM:T\nMakeDir RAM:ENV\nAssign ENV: RAM:ENV\n'
                         f'C:R2Probe {args}\n')
        for name in ('R2Probe','R2Mem','R2Stack','R2File'):
            call('mcopy','-oQ','-i',partition,phase/name,'::/C/',env=env)
        for name,lib in zip(('m68kemu.library','m68kjit.library'),libs):
            call('mcopy','-oQ','-i',partition,lib,'::/Libs/'+name,env=env)
        for lib in runtime_libs:
            call('mcopy','-oQ','-i',partition,lib,'::/Libs/'+lib.name,env=env)
        for name, path in applications.items():
            call('mcopy','-oQ','-i',partition,path,'::/C/'+name,env=env)
        call('mcopy','-oQ','-i',partition,start,'::/S/Startup-Sequence',env=env)
        image.chmod(0o444)
        manifest[arm]=sha(image)
    assert sha(source)==baseline
    dump(raw/(stage+'-fixture'+('-'+attempt if attempt else '')+'.json'),manifest)
    sys.exit(0)

arm, name = sys.argv[1:]
stage,cpu=arm.split('-')
assert stage in ('original','experimental') and cpu in ('interpreter','jit')
run=phase/name
run.mkdir()
base=phase/(arm+'.img')
fixture=json.loads((raw/(stage+'-fixture'+('-'+attempt if attempt else '')+'.json')).read_text())
assert sha(base)==fixture[arm]
disk=run/'disk.qcow2'
call('qemu-img','create','-f','qcow2','-F','raw','-b',base,disk)
inputs=work/'boot-inputs'
modules=['bootstrap','kernel','aros-bsp.pkg','aros-legacy.pkg','aros-base.pkg','aros-fs.pkg','shell.resource','shellcommands.resource']
selected=[next(inputs.glob(module+'-*')) for module in modules]
if stage=='experimental':
    selected[1]=phase/'kernel-candidate'
    assert sha(selected[1])==fixture['candidate_kernel_sha256']
serial=run/'serial.log'
timeout = int(os.environ.get('R2_TIMEOUT', '90'))
if timeout <= 0:
    raise ValueError('R2_TIMEOUT must be positive')
argv=['qemu-system-x86_64','-machine','pc-i440fx-8.2,max-ram-below-4g=256M',
      '-accel','tcg,thread=multi','-cpu','max','-smp','2','-m','768',
      '-kernel',str(selected[0]),'-initrd',','.join(map(str,selected[1:])),
      '-append','vesa=640x480x8 ATA=32bit nomonitors debug=serial',
      '-drive','file='+str(disk)+',if=ide,format=qcow2','-serial','file:'+str(serial),
      '-display','none','-monitor','none','-nic','none','-no-reboot']
dump(raw/(name+'-manifest.json'),{'arm':arm,'argv':argv,'modules':dict(zip(modules,[sha(p) for p in selected])),'base':sha(base),'timeout_seconds':timeout})
start=time.monotonic()
stop='exit'
with (run/'qemu.log').open('wb') as log:
    vm=subprocess.Popen(['rtk','proxy',*argv],stdout=log,stderr=subprocess.STDOUT,start_new_session=True)
    while vm.poll() is None:
        if serial.exists() and b'R2 DONE' in serial.read_bytes():
            stop='marker'
            break
        if time.monotonic()-start>=timeout:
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
