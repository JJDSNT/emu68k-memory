#!/usr/bin/env python3
"""Prespecified AB/BA independent boot series; stops on incomplete/failed run."""
from common import *
import sys

for pair in range(30):
    for arm in (("baseline","candidate") if pair%2==0 else ("candidate","baseline")):
        name=f"timing-pair-{pair:02d}-{arm}"
        run(sys.executable,CAMPAIGN/"scripts/capture.py",name,"--timeout","220","--",sys.executable,
            CAMPAIGN/"scripts/run_hosted.py",name,"--arm",arm,"--no-rss","--command",f"C:A2timing-{arm}")
        text=(CAMPAIGN/"raw"/(name+"-guest.txt")).read_text()
        rows=[l for l in text.splitlines() if l.startswith("TIMING ")]
        assert len(rows)==9 and all("verdict=PASS" in l for l in rows),name
        assert "A2_TIMING verdict=PASS" in text and "backward=0" in text and "clock_error=0" in text,name
        print("PAIR_PROGRESS",pair,arm,"PASS",flush=True)
print("A2_PAIRED_SERIES complete=1 pairs=30",flush=True)
