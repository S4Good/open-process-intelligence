import pandas as pd

from opi.analytics import analyze_bottlenecks


def test_basic_bottleneck():
    data = pd.DataFrame({
        "case_id": ["C001"] * 3,
        "activity": ["Created", "Approved", "Completed"],
        "event_timestamp": [
            "2025-01-01 09:00:00",
            "2025-01-01 10:00:00",
            "2025-01-01 15:00:00",
        ],
    })

    results = analyze_bottlenecks(data)

    assert len(results) == 2
    assert results[0].source_activity == "Approved"
    assert results[0].target_activity == "Completed"
    assert results[0].mean_seconds == 18000
    assert results[1].mean_seconds == 3600


def test_transition_frequency():
    data = pd.DataFrame({
        "case_id": ["C001", "C001", "C002", "C002"],
        "activity": ["Created", "Closed", "Created", "Closed"],
        "event_timestamp": [
            "2025-01-01 09:00:00",
            "2025-01-01 10:00:00",
            "2025-01-02 09:00:00",
            "2025-01-02 12:00:00",
        ],
    })

    results = analyze_bottlenecks(data)

    assert len(results) == 1
    assert results[0].frequency == 2
    assert results[0].mean_seconds == 7200
    assert results[0].total_seconds == 14400
    assert results[0].max_seconds == 10800


def test_single_event_case():
    data = pd.DataFrame({
        "case_id": ["C001"],
        "activity": ["Created"],
        "event_timestamp": ["2025-01-01 09:00:00"],
    })

    assert analyze_bottlenecks(data) == []


def test_repeated_activity():
    data = pd.DataFrame({
        "case_id": ["C001"] * 3,
        "activity": ["Review", "Review", "Completed"],
        "event_timestamp": [
            "2025-01-01 09:00:00",
            "2025-01-01 12:00:00",
            "2025-01-01 13:00:00",
        ],
    })

    results = analyze_bottlenecks(data)

    assert results[0].source_activity == "Review"
    assert results[0].target_activity == "Review"
    assert results[0].mean_seconds == 10800


def test_custom_column_mapping():
    data = pd.DataFrame({
        "order_id": ["ORD001", "ORD001"],
        "action": ["Ordered", "Delivered"],
        "date": [
            "2025-01-01 09:00:00",
            "2025-01-02 09:00:00",
        ],
    })

    results = analyze_bottlenecks(
        data,
        case_id="order_id",
        activity="action",
        timestamp="date",
    )

    assert results[0].mean_seconds == 86400
