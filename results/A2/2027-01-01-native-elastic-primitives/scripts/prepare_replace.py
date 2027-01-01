from common import *
import argparse,time
p=argparse.ArgumentParser(); p.add_argument('target',choices=WORKS); a=p.parse_args()
guard(a.target); work=WORKS[a.target]; phase=work/'elastic-primitives'
remaining=600-(time.time()-json.loads((phase/'compile-start.json').read_text())['wall']); assert remaining>0
compiler=work/'toolchain/x86_64-aros-gcc' if a.target=='x86_64' else HOME/'aros-sdk/raspi-aarch64/2026-12-24-8ccf1f6826-gcc16.2/crosstools/aarch64-aros-gcc'
sdk=work/'build/bin/pc-x86_64-smp/AROS/Developer' if a.target=='x86_64' else work/'sdk'
flags=['--sysroot='+str(sdk),'-O2','-mcmodel=large','-static']
if a.target=='x86_64': flags+=['-m64','-mno-red-zone','-mno-ms-bitfields']
client=phase/'C/A2ElasticReplace'; assert not client.exists()
command(compiler,*flags,CAMPAIGN/'scripts/elastic_replace_probe.c','-o',client,timeout=min(120,remaining))
base=phase/'prepared.img'; dest=phase/'prepared-replacement.img'; assert not dest.exists(); before=sha(base)
command('cp','--reflink=auto','--sparse=always',base,dest); assert sha(dest)==before; dest.chmod(0o644)
env=dict(os.environ,MTOOLS_SKIP_CHECK='1'); partition=str(dest)+'@@1M'
command('mcopy','-oQ','-i',partition,client,'::/C/',env=env)
startup=phase/'Startup-Replacement'; startup.write_text((phase/'Startup-Sequence').read_text().replace('C:A2Elastic 5','C:A2ElasticReplace 5').replace('C:A2Elastic 30','C:A2ElasticReplace 30'))
command('mcopy','-oQ','-i',partition,startup,'::/S/Startup-Sequence',env=env); assert sha(base)==before; dest.chmod(0o444)
result=dict(utc=utc(),target=a.target,input_base_sha256=before,prepared_sha256=sha(dest),startup_sha256=sha(startup),client_sha256=sha(client),source_sha256=sha(CAMPAIGN/'scripts/elastic_replace_probe.c'),elapsed_since_compile_start_seconds=time.time()-json.loads((phase/'compile-start.json').read_text())['wall'])
(CAMPAIGN/'raw'/(a.target+'-replacement-volume.json')).write_text(json.dumps(result,indent=2)+'\n'); print(json.dumps(result,indent=2))
