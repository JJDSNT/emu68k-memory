#!/usr/bin/env python3
"""Functional contract verdicts from recorded observations; retain failed arms."""
import csv
import json
from pathlib import Path
import re

campaign=Path(__file__).resolve().parent.parent
raw=campaign/"raw"
rows=[]
def add(contract,config,expected,actual,verdict,run,evidence,samples="",limits=""):
    rows.append(dict(contract_id=contract,configuration=config,expected=expected,actual=actual,
        verdict=verdict,run_ids=run,evidence_path=evidence,samples=samples,limitations=limits))
for arm in ("baseline","candidate"):
    run=f"probe-v2-{arm}-768"
    text=(raw/(run+"-guest.txt")).read_text()
    for size,flags in ((4096,2),(4096,4),(262144,2),(262144,4),(1048576,2),(4194304,4)):
        results=[]
        for line in text.splitlines():
            if line.startswith("RESULT B02 "):
                d=dict(re.findall(r"(\w+)=([^ ]+)",line))
                if int(d["size"])==size and int(d["flags"])==flags: results.append(d)
        passed=len(results)==5 and all(d["rc"]=="42" and d["observer_failed"]=="0" for d in results)
        ids=";".join(run+"/B02/r"+d["rep"]+"/c"+d["id"]+"/n1" for d in results)
        add(f"B02-B03/{size}/MEMF_{'CHIP' if flags==2 else 'FAST'}",f"Moira;RAM768;{arm};"+("below-2GiB" if arm=="baseline" else "above-4GiB"),
            "return42; verified stride/last bytes; guest queries; pointer roundtrip; release",
            f"{len(results)} contexts; all expected checks={passed}","PASS" if passed else "FAIL",ids,"raw/"+run+"-guest.txt",5,
            "one allocation per context; observer pauses; no performance claim")
    for n in (1,2,5,10):
        result_lines=[l for l in text.splitlines() if l.startswith("RESULT B04 ") and f"count={n} " in l]
        passed=len(result_lines)==5*n and all("rc=42 " in l for l in result_lines)
        add(f"B04/live-{n}",f"Moira;RAM768;{arm}","distinct live contexts; return42; teardown",
            f"{len(result_lines)} executions; expected count={5*n}","PASS" if passed else "FAIL",run,"raw/"+run+"-guest.txt",5,
            "candidate n10 contains 35 high and 15 low executions across five repetitions" if arm=="candidate" and n==10 else "five groups in one boot; not five independent boots")
    for run_prefix in ("contracts","reuse"):
        run=f"{run_prefix}-{arm}-768"; text=(raw/(run+"-guest.txt")).read_text()
        names=("related","cpu-stack","file-io","clipboard","async-timer") if run_prefix=="contracts" else ("heap-reuse",)
        for name in names:
            outcomes=[dict(re.findall(r"(\w+)=([^ ]+)",l)) for l in text.splitlines() if l.startswith("CONTRACT name="+name+" ")]
            passed=len(outcomes)==5 and all(d["verdict"]=="PASS" for d in outcomes)
            add(name,f"Moira;RAM768;{arm};"+("below-2GiB" if arm=="baseline" else "above-4GiB"),
                "original deterministic contract and correct lifetime",json.dumps([d["rc"] for d in outcomes]),
                "PASS" if passed else "FAIL",run,"raw/"+run+"-guest.txt",len(outcomes),
                "clipboard bytes not verified; fail branch omits cleanup; origin undetermined" if name=="clipboard" else "limited original fixture; exact DATA bytes for file-io")
    for prefix,contract in (("smoke","B01-public"),("public-related","B05-public-root-release")):
        run=f"{prefix}-{arm}-768"; text=(raw/(run+"-guest.txt")).read_text()
        passed=("A1_SMOKE PASS" if prefix=="smoke" else "A1_PUBLIC_RELATED PASS") in text
        add(contract,f"Moira;RAM768;{arm};placement-unobserved","five expected public API outcomes",
            "5 expected returns/lifecycles" if passed else "see raw","PASS" if passed else "FAIL",run,"raw/"+run+"-guest.txt",5,
            "public API does not expose actual arena span; no placement inference")
add("pilot-512","Moira;RAM512;baseline","B01 plus 1/2/5 contexts; six allocation cases","all completed guest cases pass","PASS","smoke-baseline;probe-v2-baseline","raw/probe-v2-baseline-guest.txt",5,"same interpreter, different native provision from matched comparison")
add("B04/live-10","Moira;RAM512;baseline","stop above half native free","five safety skips","NOT RUN","probe-v2-baseline","raw/probe-v2-baseline-guest.txt",0,"safe resource exclusion; not allocation exhaustion")
add("initial-observer","Moira;RAM512;fixture-v1","observe B02 phases","native signal16 unavailable","FAIL","probe-baseline","raw/probe-baseline-guest.txt",1,"fixture failure; eight prior B04 contexts passed; v1 retained in c103297")
add("public-smoke-pilot","Moira;RAM512;baseline","five returns42","5/5 returns42","PASS","smoke-baseline","raw/smoke-baseline-guest.txt",5,"arena identity unavailable")
for span in ("2-4GiB","straddling"):
    add("P1-placement",f"Moira;RAM768;{span}","actual whole-span observations","no arena observed in this class","NOT RUN","probe-v2-candidate-768","raw/probe-v2-candidate-768-guest.txt",0,"no forced/unaccounted host allocation")
add("P1-performance","Moira;RAM768","preregistered noninferiority with phase timers","coarse combined timings; no numerical gate","NOT RUN","PLAN/amendment3","PLAN.md",0,"no 30 independent paired repetitions or fitted CI")
add("P1-JIT","standalone pinned JIT","suitable translated-execution runtime","hosted flavour gated from native execution","BLOCKED","source-audit","SOURCE-AUDIT.md",0,"no appropriate standalone qualification environment used")
add("P1-chipset","Kaffeine 15e74446d80d7adb51dac079f53a82dde0ae94dd","matched development configuration","configuration not adopted","NOT RUN","source-audit","SOURCE-AUDIT.md",0,"distinct source; other agents' trees read-only")
add("P1-AArch64","hosted/native AArch64","qualified owned runtime","no suitable qualified environment used","BLOCKED","environment","ENVIRONMENT.md",0,"no portability inference")
add("R1-runtime","reserve/map/unmap/release/accounting","separate native API qualification","source inventory only","NOT RUN","source-audit","SOURCE-AUDIT.md",0,"no Linux analogue substituted")
add("host-suite-initial","Linux;GCC13;traced sandbox","all make test prerequisites and core recipes","39 failed prerequisites; core recipes skipped","FAIL","016-host-tests","raw/016-host-tests.json",1,"34 LSAN ptrace and five relative-path failures")
add("host-targeted-retry","Linux;GCC13;untraced","39 unchanged failed targets pass","exit0 for all 39 targets","PASS","031-host-retry-untraced","raw/031-host-retry-untraced.json",39,"split rerun; initial suite still failed")
for name in ("test_m68kemu","test_moira_exec","test_hello_thunks","test_engine"):
    add(name,"Linux;host-stubs;GCC13","exit0","exit0","PASS","030-host-core","raw/030-host-core.json",1,"not AROS runtime or actual JIT qualification")
add("P1-overall","Moira;RAM768;baseline-vs-candidate","complete functional/accounting/performance gate","passing selected high contracts; clipboard fails; performance unqualified","INCONCLUSIVE","matched-runtime-arms","RESULTS.md","","no production/universal qualification")
with (campaign/"verdicts.csv").open("w",newline="") as f:
    w=csv.DictWriter(f,fieldnames=list(rows[0]),lineterminator="\n"); w.writeheader(); w.writerows(rows)
print("verdict rows",len(rows))
