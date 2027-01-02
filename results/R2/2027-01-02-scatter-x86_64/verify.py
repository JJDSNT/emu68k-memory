"""Verify the observations claimed by this campaign using the serial evidence."""

from collections import Counter
import json
from pathlib import Path
import re

raw = Path(__file__).with_name("raw")


def log(name, stop="marker"):
    lifecycle = json.loads((raw / f"{name}-lifecycle.json").read_text())
    assert lifecycle["stop"] == stop and lifecycle["base_unchanged"], name
    return (raw / f"{name}-serial.log.txt").read_text(errors="replace")


for cpu in ("interpreter", "jit"):
    assert "R2 FRAGMENT exit=-1 wire=0" in log(f"contiguous-{cpu}-fragment")
    assert "R2 FRAGMENT exit=7 wire=0" in log(f"contiguous-{cpu}-bootstrap")
    for profile, donors in (("fragment", 21), ("bootstrap", 21), ("medium", 41)):
        name = f"scatter-{cpu}-{profile}"
        serial = log(name)
        assert "R2 FRAGMENT exit=42 wire=1 damaged_native=0" in serial, name
        assert "backing-refused bytes=734007296" in serial, name
        first = re.search(r"\[r2-scatter\].* bytes=41947136 runs=(\d+) breaks=(\d+) "
                          r"first_end=(\w+) next=(\w+)", serial)
        assert first and int(first[1]) == donors and int(first[2]) > 0 and first[3] != first[4], name
        trace = re.findall(r"\[r2\] (GROW|TRIM) va=(\w+) before=(\d+) after=(\d+)", serial)
        assert len(trace) == 4 and len({entry[1] for entry in trace}) == 1, name
        assert [int(entry[3]) for entry in trace] == [58789888, 95494144, 58789888, 16842752], name
        assert "largest=10448088 declared=2144784384" in serial and "after_largest=10448088 wrote=1" in serial, name
        if cpu == "jit":
            assert "the engine ran 71768 instructions" in serial, name
    for arm in ("original", "scatter"):
        serial = log(f"{arm}-{cpu}-make-assign")
        assert 'path="include:" mode=-2' in serial and "R2 APP make exit=0 output_bytes=2 matched=1" in serial
        if cpu == "jit":
            assert "the engine ran 559762 instructions" in serial

assert "Trying to exit without proper initialization" in log("scatter-interpreter-fine", "exit")
assert "the engine has no memory for the program" in log("scatter-jit-fine")
assert 'path="include:" mode=-2 window=0000000000000000 suppress=0' in log("make-watchdog", "timeout")
suppressed = log("make-suppress")
assert 'path="include:" mode=-2 window=0000000000000000 suppress=1' in suppressed
assert "R2 APP make exit=0 output_bytes=2 matched=1" in suppressed

for name, expected in (
    ("interpreter-cold", [11203920, 28944, 208, 208]),
    ("jit-cold", [11203904, 174192, 576, 592]),
    ("jit-cold-preopen", [11203920, 144912, 29280, 592, 576]),
    ("interpreter-log-only", [28720, 160, 160, 160]),
):
    samples = [int(n) for n in re.findall(r"R2 SAMPLE \S+ free=(\d+)", log(name))]
    assert [a - b for a, b in zip(samples, samples[1:])][:len(expected)] == expected, name

counts = Counter(json.loads(file.read_text())["stop"] for file in raw.glob("*-lifecycle.json"))
print(f"Verified scatter, availability, GNU Make and cold-cost evidence ({dict(counts)}).")
