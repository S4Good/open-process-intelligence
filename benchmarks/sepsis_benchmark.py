import gzip
import math
import xml.etree.ElementTree as ET
from collections import Counter, defaultdict
from datetime import datetime
from statistics import mean, median

import pandas as pd

from opi.analytics import (
    analyze_bottlenecks,
    analyze_performance,
    discover_variants,
)
from opi.discovery import discover_process

# Independent reference calculation
with gzip.open("data/benchmarks/sepsis.xes.gz", "rb") as file:
    root = ET.parse(file).getroot()

for element in root.iter():
    element.tag = element.tag.split("}")[-1]

def attr(element, key):
    return next(
        item.get("value")
        for item in element
        if item.get("key") == key
    )

reference_transitions = Counter()
reference_variants = Counter()
reference_starts = Counter()
reference_ends = Counter()
reference_durations = []
reference_bottlenecks = defaultdict(list)

for trace in root.findall("trace"):
    sequence = [
        (
            datetime.fromisoformat(attr(event, "time:timestamp")),
            attr(event, "concept:name")
        )
        for event in trace.findall("event")
    ]

    sequence.sort(key=lambda event: event[0])

    names = tuple(name for _, name in sequence)

    reference_variants[names] += 1
    reference_starts[names[0]] += 1
    reference_ends[names[-1]] += 1

    reference_durations.append(
        (sequence[-1][0] - sequence[0][0]).total_seconds()
    )

    for first, second in zip(sequence, sequence[1:], strict=False):
        edge = (first[1], second[1])

        reference_transitions[edge] += 1

        reference_bottlenecks[edge].append(
            (second[0] - first[0]).total_seconds()
        )

# Published OPI package
events = pd.read_csv(
    "data/benchmarks/sepsis_event_log.csv",
    dtype=str,
    keep_default_na=False
)

events["event_timestamp"] = pd.to_datetime(
    events["event_timestamp"],
    format="ISO8601",
    utc=True
)

graph = discover_process(events)
variants = discover_variants(events)
performance = analyze_performance(events)
bottlenecks = analyze_bottlenecks(events)

opi_variants = {
    tuple(item.activities): item.case_count
    for item in variants
}

opi_bottlenecks = {
    (item.source_activity, item.target_activity): item
    for item in bottlenecks
}

def close(a, b):
    return math.isclose(a, b, rel_tol=1e-9, abs_tol=1e-6)

def percentile(values, p):
    ordered = sorted(values)
    index = (len(ordered) - 1) * p
    low = math.floor(index)
    high = math.ceil(index)
    return ordered[low] + (
        ordered[high] - ordered[low]
    ) * (index - low)

checks = {
    "Case count": graph.case_count == 1050,
    "Event count": graph.event_count == 15214,
    "Activity count": graph.activity_count == 16,
    "All transition frequencies":
        graph.transitions == dict(reference_transitions),
    "All process variants":
        opi_variants == dict(reference_variants),
    "Start activities":
        graph.start_activities == dict(reference_starts),
    "End activities":
        graph.end_activities == dict(reference_ends),
    "Average duration":
        close(performance.mean_seconds, mean(reference_durations)),
    "Median duration":
        close(performance.median_seconds, median(reference_durations)),
    "Minimum duration":
        close(performance.min_seconds, min(reference_durations)),
    "Maximum duration":
        close(performance.max_seconds, max(reference_durations)),
    "P90 duration":
        close(performance.p90_seconds, percentile(reference_durations, 0.90)),
    "P95 duration":
        close(performance.p95_seconds, percentile(reference_durations, 0.95)),
    "Total duration":
        close(performance.total_seconds, sum(reference_durations)),
    "Bottleneck coverage":
        set(opi_bottlenecks) == set(reference_bottlenecks),
}

for metric, calculation in {
    "frequency": len,
    "mean_seconds": mean,
    "median_seconds": median,
    "max_seconds": max,
    "total_seconds": sum,
    "p90_seconds": lambda values: percentile(values, 0.90),
}.items():
    checks[f"Bottleneck {metric}"] = all(
        edge in opi_bottlenecks
        and close(
            getattr(opi_bottlenecks[edge], metric),
            calculation(values)
        )
        for edge, values in reference_bottlenecks.items()
    )

print("=== OPI INDEPENDENT BENCHMARK ===")
print()

for name, passed in checks.items():
    print(f"{name:<35} {'PASS' if passed else 'FAIL'}")

passed = sum(checks.values())

print()
print(f"Checks passed: {passed}/{len(checks)}")
print(f"Transitions verified: {len(reference_transitions)}")
print(f"Variants verified: {len(reference_variants)}")
print(f"Bottleneck groups verified: {len(reference_bottlenecks)}")

if not all(checks.values()):
    raise SystemExit(1)

print("BENCHMARK PASSED")
