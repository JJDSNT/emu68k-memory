"""Summarize the native-runtime comparison and separate engine trace boots."""

import json
from pathlib import Path
import re
from statistics import median


raw = Path(__file__).with_name("raw")
arms = ("original-interpreter", "original-jit", "experimental-interpreter", "experimental-jit")
outcomes = re.compile(
    r"R2 RUN (\S+) exit=(-?\d+) wire=(\d+) ticks=(\d+)"
    r" free_before=(\d+) free_after=(\d+) largest_before=(\d+) largest_after=(\d+)"
)
engine = re.compile(r"the engine ran (\d+) instructions in \d+ runs "
                    r"\(translated: (\d+) blocks, (\d+) instructions;")
spans = re.compile(r"\[r2\] (START|GROW|TRIM) va=([\da-fA-F]+) "
                   r"(?:before=\d+ )?(?:bytes|after)=(\d+)")


def lifecycle_of(path):
    lifecycle = path.with_name(path.name.replace("-serial.log.txt", "-lifecycle.json"))
    result = json.loads(lifecycle.read_text())
    assert result["base_unchanged"], path
    return result


def read_boot(path, arm):
    serial = path.read_text()
    lifecycle = lifecycle_of(path)
    labels = ["cpu-stack", "memory-traced", "memory", "memory", "memory", "pressed", "file"]
    elastic = arm.startswith("experimental")
    hz = int(re.search(r"R2 BEGIN.* hz=(\d+)", serial)[1])
    samples = [(label, *map(int, values)) for label, *values in outcomes.findall(serial)]
    assert "R2 DONE complete" in serial and lifecycle["stop"] == "marker", path
    assert [sample[0] for sample in samples] == labels, path
    assert [sample[1] for sample in samples] == [2147450880] + [42 if elastic else 7] * 5 + [42], path
    assert [sample[2] for sample in samples] == [0] + [int(elastic)] * 5 + [0], path
    assert "R2 PRESS held=48 " in serial, path
    assert all(sample[6] == sample[7] for sample in samples), path
    expected_spans = [("START", 16842752), ("GROW", 58789888), ("GROW", 95494144),
                      ("TRIM", 58789888), ("TRIM", 16842752)]
    if elastic:
        contexts = serial.split("[r2] END space returned")
        assert len(contexts) == 8 and not spans.search(contexts[-1]), path
        for label, context in zip(labels, contexts):
            mappings = spans.findall(context)
            assert len({base for _, base, _ in mappings}) == 1, path
            expected = expected_spans if label not in ("cpu-stack", "file") else expected_spans[:1]
            assert [(operation, int(size)) for operation, _, size in mappings] == expected, path
    return {
        "log": path.name,
        "elapsed_ms": {
            "stack": samples[0][3] * 1000 / hz,
            "memory": median(row[3] for row in samples[2:5]) * 1000 / hz,
            "pressed": samples[5][3] * 1000 / hz,
            "file": samples[6][3] * 1000 / hz,
        },
        "free_byte_deficits": [sample[4] - sample[5] for sample in samples],
    }


def read_availability(path):
    serial = path.read_text()
    assert lifecycle_of(path)["stop"] == "marker" and "R2 DONE availability" in serial, path
    counters = {
        scope: dict(re.findall(r"(\w+)=(\w+)", fields))
        for scope, fields in re.findall(r"R2 AVAIL (BEGIN|NATIVE|GUEST) ([^\r\n]+)", serial)
    }
    assert counters["BEGIN"]["held"] == "48", path
    assert counters["NATIVE"]["exit"] == "42" and counters["NATIVE"]["report_bytes"] == "32", path
    guest = {key: int(value, 16 if key.endswith("addr") else 10) for key, value in counters["GUEST"].items()}
    assert guest["largest_after"] == guest["largest"], path
    assert counters["BEGIN"]["largest"] == counters["NATIVE"]["largest_after"], path
    return {"log": path.name, "guest": guest, "native_free_before": int(counters["BEGIN"]["free"]),
            "native_free_after": int(counters["NATIVE"]["free_after"]),
            "native_largest": int(counters["BEGIN"]["largest"])}


def read_application(path):
    serial = path.read_text()
    lifecycle = lifecycle_of(path)
    result = re.search(r"R2 APP (makeinfo|make) exit=(-?\d+) output_bytes=(-?\d+) matched=(\d+)", serial)
    report = {"log": path.name, "stop": lifecycle["stop"]}
    if result:
        report.update(application=result[1], exit=int(result[2]), output_bytes=int(result[3]),
                      matched=bool(int(result[4])))
        report["retired"] = [int(row[0]) for row in engine.findall(serial)]
    return report


summary = {}
for arm in arms:
    boots = [read_boot(path, arm) for path in sorted(raw.glob(f"native-runtime-{arm}-*-serial.log.txt"))]
    assert boots, arm
    arm_report = {"boots": boots}
    arm_report["median_ms"] = {key: median(boot["elapsed_ms"][key] for boot in boots)
                               for key in boots[0]["elapsed_ms"]}
    trace = raw / f"engine-log-{arm}-1-serial.log.txt"
    if trace.exists():
        serial = trace.read_text()
        assert "R2 DONE engine-diagnostic" in serial, trace
        assert "R2 ENGINE stack exit=2147450880" in serial, trace
        expected_memory = 42 if arm.startswith("experimental") else 7
        assert f"R2 ENGINE memory exit={expected_memory}" in serial, trace
        stats = [dict(zip(("retired", "blocks", "translated"), map(int, match)))
                 for match in engine.findall(serial)]
        assert len(stats) == (2 if arm.endswith("-jit") else 0), trace
        assert all(row["retired"] > 0 and row["blocks"] > 0 for row in stats), trace
        if arm.endswith("-interpreter"):
            assert serial.count("runs on the interpreter") == 2, trace
        arm_report["engine_trace"] = stats
    arm_report["availability"] = []
    for phase in ("availability", "availability-diagnostic", "availability-class-boundary"):
        path = raw / f"{phase}-{arm}-1-serial.log.txt"
        if path.exists():
            arm_report["availability"].append(read_availability(path))
    arm_report["applications"] = []
    for phase in ("applications", "dos-make", "dos-makeinfo", "relative-makeinfo", "make-ram", "makeinfo-ram"):
        path = raw / f"{phase}-{arm}-1-serial.log.txt"
        if path.exists():
            arm_report["applications"].append(read_application(path))
    summary[arm] = arm_report
print(json.dumps(summary, indent=2))
