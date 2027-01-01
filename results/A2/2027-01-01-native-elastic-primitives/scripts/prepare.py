from common import *
import argparse,time,shutil,difflib
p=argparse.ArgumentParser(); p.add_argument('target',choices=WORKS); p.add_argument('phase',choices=['clients','jit','volume']); a=p.parse_args()
guard(a.target); work=WORKS[a.target]; phase=work/'elastic-primitives'; phase.mkdir(exist_ok=True)
clock=phase/'compile-start.json'
if a.phase!='volume' and not clock.exists(): clock.write_text(json.dumps(dict(utc=utc(),wall=time.time())))
def remaining():
    value=600-(time.time()-json.loads(clock.read_text())['wall']); assert value>0,'new phase compiler budget exhausted'; return value
if a.phase=='clients':
    clients=phase/'C'; clients.mkdir(exist_ok=True)
    if a.target=='x86_64': compiler=work/'toolchain/x86_64-aros-gcc'; sdk=work/'build/bin/pc-x86_64-smp/AROS/Developer'
    else: compiler=HOME/'aros-sdk/raspi-aarch64/2026-12-24-8ccf1f6826-gcc16.2/crosstools/aarch64-aros-gcc'; sdk=work/'sdk'
    flags=['--sysroot='+str(sdk),'-O2','-mcmodel=large','-static']
    if a.target=='x86_64': flags+=['-m64','-mno-red-zone','-mno-ms-bitfields']
    src=CAMPAIGN/'scripts/elastic_probe.c'; out=clients/'A2Elastic'
    assert not out.exists(); command(compiler,*flags,src,'-o',out,timeout=min(120,remaining()))
    original=SOURCE/'developer/debug/test/m68kjit/m68kjitprobe.c'
    text=original.read_text(); adapted=text.replace('Printf(', 'bug(').replace('Flush(Output());','/* serial output is immediate */')
    adapted=adapted.replace('mem = AllocMem(GUEST_SIZE, MEMF_ANY);','mem = AllocMem(GUEST_SIZE, MEMF_ANY);\n    bug("A2_JIT_SPAN base=%p end=%p size=65536\\n",mem,mem?mem+GUEST_SIZE:NULL);')
    fixture=phase/'jitprobe-serial.c'; fixture.write_text(adapted)
    diff=''.join(difflib.unified_diff(text.splitlines(True),adapted.splitlines(True),fromfile='upstream/m68kjitprobe.c',tofile='fixture/jitprobe-serial.c'))
    (CAMPAIGN/'patches').mkdir(exist_ok=True); (CAMPAIGN/'patches/jitprobe-serial.patch').write_text(diff)
    command(compiler,*flags,'-I'+str(SOURCE/'rom/m68kemu'),fixture,'-o',clients/'A2JitProbe',timeout=min(120,remaining()))
    record=dict(utc=utc(),target=a.target,compiler_sha256=sha(compiler),sdk=str(sdk),sdk_config_sha256=sha(sdk/'include/aros/config.h'),observer_sha256=sha(src),upstream_jitprobe_sha256=sha(original),jit_fixture_sha256=sha(fixture),jit_fixture_patch_sha256=sha(CAMPAIGN/'patches/jitprobe-serial.patch'),outputs={p.name:sha(p) for p in clients.iterdir()},elapsed_since_first_compile_seconds=600-remaining())
    (CAMPAIGN/'raw'/(a.target+'-clients.json')).write_text(public(json.dumps(record,indent=2))+'\n'); print(public(json.dumps(record,indent=2)))
elif a.phase=='jit':
    assert a.target=='x86_64'
    log=phase/'jit-build.log'; assert not log.exists()
    with log.open('wb') as stream:
        status=subprocess.run(['rtk','proxy','make','-j2','workbench-libs-m68kjit'],cwd=work/'build',stdout=stream,stderr=subprocess.STDOUT,timeout=min(300,remaining())).returncode
    (CAMPAIGN/'raw/x86_64-jit-build.txt').write_text(public(log.read_text(errors='replace')))
    print(public(log.read_text(errors='replace')[-3000:])); print('JIT_MODULE_BUILD_EXIT',status,'phase_elapsed_seconds',600-remaining()); raise SystemExit(status)
else:
    dest=phase/'prepared.img'; assert not dest.exists()
    base=work/('references/pc-k0-prepared.img' if a.target=='x86_64' else 'references/prepared.img')
    oldsha=sha(base); command('cp','--reflink=auto','--sparse=always',base,dest); assert sha(dest)==oldsha; dest.chmod(0o644)
    env=dict(os.environ,MTOOLS_SKIP_CHECK='1'); partition=str(dest)+'@@1M'
    for path in sorted((phase/'C').iterdir()): command('mcopy','-oQ','-i',partition,path,'::/C/',env=env)
    lib=work/'build/bin/pc-x86_64-smp/AROS/Libs/m68kjit.library' if a.target=='x86_64' else HOME/'aros-crt/.work/a64/control/Libs/m68kjit.library'
    if lib.is_file(): command('mcopy','-oQ','-i',partition,lib,'::/Libs/',env=env)
    startup=phase/'Startup-Sequence'; startup.write_text('FailAt 21\nStack 262144\nMakeDir RAM:T\nAssign T: RAM:T\nMakeDir RAM:ENV\nAssign ENV: RAM:ENV\nC:A2Elastic 5\nIf WARN\n C:A2Elastic done\n Quit 20\nEndIf\nC:A2Elastic 30\nIf WARN\n C:A2Elastic done\n Quit 20\nEndIf\nC:A2JitProbe\nC:A2Elastic done\n')
    command('mcopy','-oQ','-i',partition,startup,'::/S/Startup-Sequence',env=env); assert sha(base)==oldsha; dest.chmod(0o444)
    result=dict(utc=utc(),target=a.target,input_base_sha256=oldsha,prepared_sha256=sha(dest),startup_sha256=sha(startup),jit_library=str(lib),jit_library_sha256=sha(lib) if lib.is_file() else None,client_sha256={p.name:sha(p) for p in (phase/'C').iterdir()},startup=startup.read_text())
    (CAMPAIGN/'raw'/(a.target+'-volume.json')).write_text(public(json.dumps(result,indent=2))+'\n'); print(public(json.dumps(result,indent=2)))
