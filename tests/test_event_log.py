import pandas as pd
import pytest

from opi.core.event_log import prepare_event_log


def test_valid_event_log():
    data = pd.DataFrame({
        "case_id": ["INC001", "INC001"],
        "activity": ["Created", "Resolved"],
        "event_timestamp": [
            "2025-01-01 09:00:00",
            "2025-01-01 10:00:00",
        ],
    })

    result = prepare_event_log(data)

    assert len(result) == 2
    assert result["case_id"].nunique() == 1


def test_custom_column_mapping():
    data = pd.DataFrame({
        "order_id": ["ORD001"],
        "action": ["Order Created"],
        "date": ["2025-01-01"],
    })

    result = prepare_event_log(
        data,
        case_id="order_id",
        activity="action",
        timestamp="date",
    )

    assert list(result.columns) == [
        "case_id",
        "activity",
        "event_timestamp",
    ]


def test_missing_columns():
    data = pd.DataFrame({
        "case_id": ["INC001"],
    })

    with pytest.raises(ValueError, match="Missing required columns"):
        prepare_event_log(data)


def test_empty_event_log():
    data = pd.DataFrame(
        columns=["case_id", "activity", "event_timestamp"]
    )

    with pytest.raises(ValueError, match="Event log is empty"):
        prepare_event_log(data)


def test_invalid_timestamp():
    data = pd.DataFrame({
        "case_id": ["INC001"],
        "activity": ["Created"],
        "event_timestamp": ["invalid-date"],
    })

    with pytest.raises(ValueError):
        prepare_event_log(data)


def test_chronological_sorting():
    data = pd.DataFrame({
        "case_id": ["INC001", "INC001"],
        "activity": ["Resolved", "Created"],
        "event_timestamp": [
            "2025-01-01 10:00:00",
            "2025-01-01 09:00:00",
        ],
    })

    result = prepare_event_log(data)

    assert result["activity"].tolist() == ["Created", "Resolved"]
