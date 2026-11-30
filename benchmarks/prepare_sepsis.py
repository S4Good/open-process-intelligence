import csv
import gzip
import xml.etree.ElementTree as ET
from pathlib import Path

source = Path("data/benchmarks/sepsis.xes.gz")
target = Path("data/benchmarks/sepsis_event_log.csv")

with gzip.open(source, "rb") as file:
    root = ET.parse(file).getroot()

for element in root.iter():
    element.tag = element.tag.split("}")[-1]

def get_attribute(element, key):
    for attribute in element:
        if attribute.get("key") == key:
            return attribute.get("value")
    return None

rows = []

for trace in root.findall("trace"):
    case_id = get_attribute(trace, "concept:name")

    for event in trace.findall("event"):
        rows.append({
            "case_id": case_id,
            "activity": get_attribute(event, "concept:name"),
            "event_timestamp": get_attribute(event, "time:timestamp"),
        })

invalid = sum(
    1 for row in rows
    if any(not value for value in row.values())
)

if invalid:
    raise ValueError(f"Found {invalid} incomplete events")

with target.open("w", newline="", encoding="utf-8") as file:
    writer = csv.DictWriter(
        file,
        fieldnames=["case_id", "activity", "event_timestamp"]
    )
    writer.writeheader()
    writer.writerows(rows)

print("=== CONVERSION RESULT ===")
print(f"Cases: {len({row['case_id'] for row in rows}):,}")
print(f"Events: {len(rows):,}")
print(f"Activities: {len({row['activity'] for row in rows}):,}")
print(f"Incomplete events: {invalid}")
print(f"Output: {target}")
print(f"File size: {target.stat().st_size:,} bytes")
