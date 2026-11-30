import pandas as pd

from opi.analytics import analyze_performance, discover_variants
from opi.discovery import discover_process

events = pd.DataFrame(
    {
        "case_id": ["1", "1", "1", "2", "2", "2"],
        "activity": [
            "Order Received",
            "Order Processed",
            "Order Delivered",
            "Order Received",
            "Order Processed",
            "Order Delivered",
        ],
        "event_timestamp": pd.to_datetime(
            [
                "2026-01-01 08:00",
                "2026-01-01 10:00",
                "2026-01-01 14:00",
                "2026-01-02 09:00",
                "2026-01-02 12:00",
                "2026-01-02 18:00",
            ],
            utc=True,
        ),
    }
)

print("=== Process Discovery ===")
print(discover_process(events))

print("\n=== Process Variants ===")
print(discover_variants(events))

print("\n=== Process Performance ===")
print(analyze_performance(events))
