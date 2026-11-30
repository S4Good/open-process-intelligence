import pandas as pd
import pytest

from opi.analytics import analyze_performance


def test_single_case_duration():
    data = pd.DataFrame({
        "case_id": ["C001", "C001"],
        "activity": ["Created", "Completed"],
        "event_timestamp": [
            "2025-01-01 09:00:00",
            "2025-01-01 10:00:00",
        ],
    })

    result = analyze_performance(data)

    assert result.case_count == 1
    assert result.mean_seconds == 3600
    assert result.median_seconds == 3600
    assert result.total_seconds == 3600


def test_multiple_case_durations():
    data = pd.DataFrame({
        "case_id": ["C001", "C001", "C002", "C002"],
        "activity": ["Created", "Closed", "Created", "Closed"],
        "event_timestamp": [
            "2025-01-01 09:00:00",
            "2025-01-01 10:00:00",
            "2025-01-01 09:00:00",
            "2025-01-01 12:00:00",
        ],
    })

    result = analyze_performance(data)

    assert result.case_count == 2
    assert result.min_seconds == 3600
    assert result.max_seconds == 10800
    assert result.mean_seconds == 7200
    assert result.median_seconds == 7200
    assert result.total_seconds == 14400
    assert result.p90_seconds == pytest.approx(10080)
    assert result.p95_seconds == pytest.approx(10440)


def test_single_event_case():
    data = pd.DataFrame({
        "case_id": ["C001"],
        "activity": ["Created"],
        "event_timestamp": ["2025-01-01 09:00:00"],
    })

    result = analyze_performance(data)

    assert result.case_count == 1
    assert result.mean_seconds == 0


def test_custom_column_mapping():
    data = pd.DataFrame({
        "order_id": ["ORD001", "ORD001"],
        "action": ["Ordered", "Delivered"],
        "date": [
            "2025-01-01 09:00:00",
            "2025-01-02 09:00:00",
        ],
    })

    result = analyze_performance(
        data,
        case_id="order_id",
        activity="action",
        timestamp="date",
    )

    assert result.mean_seconds == 86400
