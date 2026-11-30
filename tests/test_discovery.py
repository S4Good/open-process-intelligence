import pandas as pd

from opi.discovery import ProcessGraph, discover_process


def test_basic_process_discovery():
    data = pd.DataFrame({
        "case_id": ["C001", "C001", "C001"],
        "activity": ["Created", "Processed", "Completed"],
        "event_timestamp": [
            "2025-01-01 09:00:00",
            "2025-01-01 10:00:00",
            "2025-01-01 11:00:00",
        ],
    })

    result = discover_process(data)

    assert isinstance(result, ProcessGraph)
    assert result.case_count == 1
    assert result.event_count == 3
    assert result.activity_count == 3
    assert result.transitions[("Created", "Processed")] == 1
    assert result.transitions[("Processed", "Completed")] == 1
    assert result.start_activities == {"Created": 1}
    assert result.end_activities == {"Completed": 1}


def test_multiple_process_variants():
    data = pd.DataFrame({
        "case_id": ["C001", "C001", "C002", "C002"],
        "activity": ["Created", "Completed", "Created", "Rejected"],
        "event_timestamp": pd.date_range(
            "2025-01-01", periods=4, freq="h"
        ),
    })

    result = discover_process(data)

    assert result.case_count == 2
    assert result.transitions[("Created", "Completed")] == 1
    assert result.transitions[("Created", "Rejected")] == 1
    assert result.start_activities == {"Created": 2}
    assert result.end_activities == {
        "Completed": 1,
        "Rejected": 1,
    }


def test_repeated_activity():
    data = pd.DataFrame({
        "case_id": ["C001"] * 4,
        "activity": ["Created", "Review", "Review", "Completed"],
        "event_timestamp": pd.date_range(
            "2025-01-01", periods=4, freq="h"
        ),
    })

    result = discover_process(data)

    assert result.transitions[("Review", "Review")] == 1


def test_retail_column_mapping():
    data = pd.DataFrame({
        "order_id": ["ORD001", "ORD001"],
        "action": ["Order Created", "Order Shipped"],
        "timestamp": [
            "2025-01-01 09:00:00",
            "2025-01-01 12:00:00",
        ],
    })

    result = discover_process(
        data,
        case_id="order_id",
        activity="action",
        timestamp="timestamp",
    )

    assert result.case_count == 1
    assert result.transitions[
        ("Order Created", "Order Shipped")
    ] == 1
