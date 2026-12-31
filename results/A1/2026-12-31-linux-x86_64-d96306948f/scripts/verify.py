#!/usr/bin/env python3
"""Check evidence integrity, derivations and bounded cross-arm contracts."""
from collections import Counter
import ast
import csv
import hashlib
import json
from pathlib import Path
import re

campaign=Path(__file__).resolve().parent.parent
raw=campaign/"raw"
for path in (campaign/"scripts").glob("*.py"): ast.parse(path.read_text(),filename=str(path))
for path in raw.glob("[0-9]*.json"):
    x=json.loads(path.read_text())
    assert x["schema"]=="a1-command-v1" and isinstance(x["exit_code"],int)
    assert x["timestamp_utc"] and x["command"][:2]==["rtk","proxy"]
summary=json.loads((raw/"summary.json").read_text())
assert summary["probe-v2-baseline-768"]["placements"]=={"below-2GiB":120}
assert summary["probe-v2-candidate-768"]["placements"]=={"above-4GiB":105,"below-2GiB":15}
for arm in ("baseline","candidate"):
    s=summary[f"probe-v2-{arm}-768"]
    assert s["result_counts"]=={"PASS":120} and len(s["guest_lifecycle"])==30
    assert all(v["native_delta_touch"]==0 and v["native_recovered_guest_free"]==0 and v["guest_free_restored"] for v in s["guest_lifecycle"])
    assert summary[f"reuse-{arm}-768"]["result_counts"]=={"PASS":5}
    assert summary[f"contracts-{arm}-768"]["contracts"]=={
        "related:PASS":5,"cpu-stack:PASS":5,"file-io:PASS":5,"clipboard:FAIL":5,"async-timer:PASS":5}
    lines=(raw/f"public-related-{arm}-768-guest.txt").read_text().splitlines()
    public=[dict(re.findall(r"(\w+)=([^ ]+)",l)) for l in lines if l.startswith("PUBLIC_RELATED ")]
    assert len(public)==5 and all(d["rc"]=="42" and (d["opens_before"],d["opens_after_root"],d["opens_final"])==("1","2","1") for d in public)

def selected(run,prefix): return [l for l in (raw/(run+"-guest.txt")).read_text().splitlines() if l.startswith(prefix)]
assert selected("probe-v2-baseline-768","CHECK ")==selected("probe-v2-candidate-768","CHECK ")
assert len(selected("probe-v2-baseline-768","CHECK "))==120
assert selected("contracts-baseline-768","DATA ")==selected("contracts-candidate-768","DATA ")
assert len(selected("contracts-baseline-768","DATA "))==5

with (raw/"runs.csv").open() as f: runs=list(csv.DictReader(f))
assert runs and all(row["source_revision"]=="d96306948f915be86de7628784408d8e57e6074c" for row in runs)
def guest_rows(arm):
    prefix=f"probe-v2-{arm}-768/"
    return {(r["run_id"].removeprefix(prefix),r["phase"],r["guest_mem_type"]):
            tuple(r[k] for k in ("guest_free_bytes","guest_largest_bytes","guest_total_bytes","live_requested_bytes","context_count"))
            for r in runs if r["run_id"].startswith(prefix) and r["guest_mem_type"]}
assert guest_rows("baseline")==guest_rows("candidate")
for arm in ("baseline","candidate"):
    prefix=f"probe-v2-{arm}-768/B02/"
    lifetimes={r["run_id"] for r in runs if r["run_id"].startswith(prefix)}
    assert len(lifetimes)==30
    for lifetime in lifetimes:
        values={r["phase"]:r["native_free_bytes"] for r in runs if r["run_id"]==lifetime}
        assert values["before_create"]==values["after_teardown"]
for row in runs:
    assert (campaign/row["evidence_path"]).is_file()
    if row["actual_arena_base"]:
        assert int(row["actual_arena_end"],16)-int(row["actual_arena_base"],16)==33554432
    if row["workload_id"]=="PROCESS": assert not row["elapsed_ns"] and "PID not recorded" in row["resident_scope"]
with (campaign/"verdicts.csv").open() as f: verdicts=list(csv.DictReader(f))
assert len(verdicts)==54
assert all(r["verdict"] in ("PASS","FAIL","INCONCLUSIVE","BLOCKED","NOT RUN") and (campaign/r["evidence_path"]).exists() for r in verdicts)
assert json.loads((raw/"031-host-retry-untraced.json").read_text())["exit_code"]==0
assert json.loads((raw/"030-host-core.json").read_text())["exit_code"]==0
assert json.loads((raw/"016-host-tests.json").read_text())["exit_code"]==2
patch=(campaign/"patches/p1-native-placement.patch").read_text()
changes=[l for l in patch.splitlines() if l.startswith(("+","-")) and not l.startswith(("+++","---"))]
assert len(changes)==2 and "MEMF_CLEAR | MEMF_31BIT" in changes[0] and "MEMF_CLEAR);" in changes[1]

digests=[]
for path in sorted(campaign.rglob("*")):
    if not path.is_file() or "__pycache__" in path.parts or path.name=="CHECKSUMS.sha256": continue
    data=path.read_bytes()
    assert not data.startswith(b"\x7fELF"),"binary accidentally published"
    text=data.decode("utf-8")
    home_pattern=re.escape("/"+"home"+"/")+r"[A-Za-z0-9_.-]+/"
    assert not re.search(home_pattern,text),f"unredacted personal path: {path}"
    if path.suffix==".md":
        for link in re.findall(r"\[[^\]]*\]\(([^)]+)\)",text):
            if link.startswith(("http:","https:","#")): continue
            target=link.split("#")[0]
            assert (path.parent/target).exists(),f"broken relative link: {path.name}: {link}"
    digests.append(hashlib.sha256(data).hexdigest()+"  "+str(path.relative_to(campaign)))
(campaign/"CHECKSUMS.sha256").write_text("\n".join(digests)+"\n")
print(f"PASS: {len(runs)} derived observations, {len(verdicts)} verdicts, {len(digests)} artifact digests; bounded cross-arm equality and release verified")
