#!/usr/bin/env python3
"""Derive documented run tables from preserved logs; never replace raw evidence."""
from collections import Counter
import csv
import hashlib
import json
from pathlib import Path
import re
import statistics

campaign=Path(__file__).resolve().parent.parent
raw=campaign/"raw"
revision="d96306948f915be86de7628784408d8e57e6074c"
attempts=[]; times={}
for path in sorted(raw.glob("[0-9]*.json")):
    x=json.loads(path.read_text())
    attempts.append(dict(run_id=x["run_id"],timestamp_utc=x["timestamp_utc"],
        exit_code=x["exit_code"],command_elapsed_ns=x["elapsed_ns"],evidence_path="raw/"+path.name))
    command=x["command"]
    if any("run_hosted.py" in c for c in command):
        pos=next(i for i,c in enumerate(command) if "run_hosted.py" in c)
        times[command[pos+1]]=x["timestamp_utc"]
def write_csv(path, rows, fields=None):
    if fields is None: fields=list(rows[0])
    with path.open("w",newline="") as f:
        writer=csv.DictWriter(f,fieldnames=fields,lineterminator="\n"); writer.writeheader(); writer.writerows(rows)
write_csv(raw/"attempts.csv",attempts)
fields="run_id timestamp_utc source_revision build_identifier target backend chipset arm workload_id context_count phase actual_arena_base actual_arena_end arena_requested_bytes native_free_bytes native_low_free_bytes guest_mem_type guest_free_bytes guest_largest_bytes guest_total_bytes live_requested_bytes resident_bytes resident_scope elapsed_ns outcome evidence_path context_id planned_context_count arena_live placement_class provision_bytes sample_offset_ns payload_requested_bytes request_flags library_open_count".split()
rows=[]; summaries={}
def placement(base,end):
    if end<=2**31: return "below-2GiB"
    if base>=2**31 and end<=2**32: return "2-4GiB"
    if base>=2**32: return "above-4GiB"
    return "straddling"
for manifest_path in sorted(raw.glob("*-manifest.txt")):
    m=json.loads(manifest_path.read_text()); run=m["run_id"]
    guest=raw/(run+"-guest.txt")
    if not guest.exists(): continue
    text=guest.read_text(); lines=text.splitlines()
    frequency_match=re.search(r"(?:frequency|timer_frequency)=(\d+)",text)
    hz=int(frequency_match[1]) if frequency_match else None
    command=m["command"].split()[0].replace("C:","")
    client=m.get("clients_sha256",{}).get(command,"unrecorded-client")
    build=m["module_sha256"]+"/"+client
    defaults=dict(timestamp_utc=times.get(run,""),source_revision=revision,build_identifier=build,
        target="linux-x86_64",backend="Moira",chipset="no-external-chipset",arm=m["arm"],
        evidence_path="raw/"+guest.name,provision_bytes=m["provision_bytes"])
    def record(**values):
        row={f:"" for f in fields}; row.update(defaults); row.update(values); rows.append(row)
    identities={}; active=set(); context_results={}; context_inputs={}; placements=Counter(); results=Counter()
    for line in lines:
        if line.startswith("RESULT "):
            d=dict(re.findall(r"(\w+)=([^ ]+)",line))
            context_results[int(d["id"])]=("PASS" if d["rc"]==d["expected"] and d.get("observer_failed","0")=="0" else "FAIL")
            context_inputs[int(d["id"])]=(d.get("size",""),d.get("flags",""))
        if line.startswith("CONTRACT "):
            d=dict(re.findall(r"(\w+)=([^ ]+)",line)); context_results[int(d["id"])]=d["verdict"]
            results[d["name"]+":"+d["verdict"]]+=1
    native=[]
    for line in lines:
        if line.startswith("ROW "):
            v=line.split(); work,rep,planned,cid,phase=v[1:6]
            planned,cid=int(planned),int(cid)
            ctx,base,end=map(lambda n:int(n,16),v[6:9]); request,free,low,live,ticks=map(int,v[9:14])
            counts=list(map(int,v[14:])); assert len(counts)==9
            if phase=="after_create":
                assert cid not in active
                assert all(base>=old[1] or end<=old[0] for k,old in identities.items() if k in active)
                identities[cid]=(base,end,request); active.add(cid); placements[placement(base,end)]+=1
            if phase=="after_teardown": active.discard(cid)
            identity=identities.get(cid)
            historical=identity if identity else None
            timed=run.startswith("probe") and phase in ("after_create","after_teardown")
            timed=timed or (run.startswith("probe") and work=="B04" and phase=="after_execution")
            elapsed=ticks*1_000_000_000//hz if timed and hz else ""
            for i,kind in (enumerate(("ANY","CHIP","FAST")) if ctx else [(None,"")]):
                record(run_id=f"{run}/{work}/r{rep}/c{cid}/n{planned}",workload_id=work,
                    context_count=len(active),planned_context_count=planned,context_id=cid or "",phase=phase,
                    actual_arena_base=hex(historical[0]) if historical else "",
                    actual_arena_end=hex(historical[1]) if historical else "",
                    arena_requested_bytes=historical[2] if historical else "",arena_live=int(cid in active),
                    native_free_bytes=free,native_low_free_bytes=low,live_requested_bytes=live,
                    guest_mem_type=kind,guest_free_bytes=counts[i*3] if i is not None else "",
                    guest_largest_bytes=counts[i*3+1] if i is not None else "",
                    guest_total_bytes=counts[i*3+2] if i is not None else "",elapsed_ns=elapsed,
                    placement_class=placement(*historical[:2]) if historical else "",
                    payload_requested_bytes=context_inputs.get(cid,("",""))[0],
                    request_flags=context_inputs.get(cid,("",""))[1],
                    outcome=context_results.get(cid,"OBSERVED"))
            native.append(dict(work=work,rep=int(rep),planned=planned,cid=cid,phase=phase,
                               base=base,end=end,free=free,low=low,live=live,counts=counts))
        elif line.startswith("A1_B01 "):
            d=dict(re.findall(r"(\w+)=([^ ]+)",line))
            for phase in ("before_runfile","after_runfile"):
                before=phase.startswith("before")
                record(run_id=run+"/B01/r"+d["rep"],workload_id="B01",context_count="",
                    planned_context_count=1,phase=phase,native_free_bytes=int(d["before" if before else "after"]),
                    native_low_free_bytes=int(d["low_before" if before else "low_after"]),
                    elapsed_ns=int(d["ticks"])*1_000_000_000//hz if not before else "",
                    outcome="PASS" if d["rc"]==d["expected"] else "FAIL")
        elif line.startswith("PUBLIC_RELATED "):
            d=dict(re.findall(r"(\w+)=([^ ]+)",line))
            passed=d["rc"]==d["expected"] and int(d["opens_after_root"])>int(d["opens_before"]) and d["opens_final"]==d["opens_before"]
            for phase,counter,opens in (("before_runfile","before","opens_before"),
                 ("after_root_return","after_root","opens_after_root"),
                 ("after_child_exit","after_child","opens_final")):
                record(run_id=run+"/B05/r"+d["rep"],workload_id="B05-public",planned_context_count=1,
                    phase=phase,native_free_bytes=d[counter],native_low_free_bytes=d["low_"+counter],
                    library_open_count=d[opens],outcome="PASS" if passed else "FAIL")
        elif line.startswith("SKIP "):
            d=dict(re.findall(r"(\w+)=([^ ]+)",line))
            record(run_id=f"{run}/B04/r{d['rep']}/n{d['count']}",workload_id="B04",phase="safety_skip",
                   planned_context_count=d["count"],context_count=0,outcome="NOT RUN")
    # Fixed charge and release are per-context observations, not summed overlapping pools.
    charges=[]; low_charges=[]; previous=None
    for n in native:
        if n["phase"]=="after_create" and previous:
            charges.append(previous["free"]-n["free"]); low_charges.append(previous["low"]-n["low"])
        previous=n
    b02=[]
    for cid in identities:
        phases={n["phase"]:n for n in native if n["cid"]==cid and n["work"]=="B02"}
        if "after_free" in phases:
            b02.append(dict(id=cid,native_delta_allocate=phases["before_allocate"]["free"]-phases["after_allocate"]["free"],
                native_delta_touch=phases["after_allocate"]["free"]-phases["after_touch"]["free"],
                native_recovered_guest_free=phases["after_free"]["free"]-phases["after_touch"]["free"],
                guest_free_restored=phases["before_allocate"]["counts"]==phases["after_free"]["counts"]))
    rss_path=raw/(run+"-rss.txt"); rss=json.loads(rss_path.read_text()) if rss_path.exists() else []
    for sample in rss:
        record(run_id=run+"/process",workload_id="PROCESS",phase="resident_sample",
               resident_bytes=sample["resident_bytes"],resident_scope=sample["resident_scope"]+"; parent/child PID not recorded",
               sample_offset_ns=sample["elapsed_ns"],outcome="OBSERVED",evidence_path="raw/"+rss_path.name)
    summaries[run]=dict(placements=dict(placements),created_contexts=len(identities),
        result_counts=dict(Counter(context_results.values())),contracts=dict(results),
        native_create_charge_bytes=dict(Counter(charges)),native_low_create_charge_bytes=dict(Counter(low_charges)),
        guest_lifecycle=b02,rss_samples=len(rss),rss_peak_bytes=max((s["resident_bytes"] for s in rss),default=None),
        warm_native_free=[n["free"] for n in native if n["work"]=="CONTROL"])
write_csv(raw/"runs.csv",rows,fields)
(raw/"summary.json").write_text(json.dumps(summaries,indent=2)+"\n")
print("attempts",len(attempts),"observation rows",len(rows))
for name,data in summaries.items():
    print(name,{k:v for k,v in data.items() if k not in ("guest_lifecycle","warm_native_free")})
