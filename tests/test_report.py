import json

import pandas as pd

from opi.analytics.report import generate_report


def sample_data():
    return pd.DataFrame({
        "case_id": ["C001", "C001", "C002", "C002"],
        "activity": ["Created", "Closed", "Created", "Closed"],
        "event_timestamp": [
            "2025-01-01 09:00:00",
            "2025-01-01 10:00:00",
            "2025-01-02 09:00:00",
            "2025-01-02 12:00:00",
        ],
    })


def test_report_overview():
    report = generate_report(sample_data())

    assert report["overview"]["case_count"] == 2
    assert report["overview"]["event_count"] == 4
    assert report["overview"]["activity_count"] == 2
    assert report["overview"]["variant_count"] == 1


def test_report_performance():
    report = generate_report(sample_data())

    assert report["performance"]["mean_seconds"] == 7200
    assert report["performance"]["total_seconds"] == 14400


def test_report_transitions():
    report = generate_report(sample_data())

    assert report["process_graph"]["transitions"] == [
        {
            "source": "Created",
            "target": "Closed",
            "frequency": 2,
        }
    ]


def test_report_json_serialization():
    report = generate_report(sample_data())

    encoded = json.dumps(report, allow_nan=False)
    decoded = json.loads(encoded)

    assert decoded["overview"]["case_count"] == 2
    assert decoded["metadata"]["duration_unit"] == "seconds"


def test_report_column_mapping():
    data = sample_data().rename(columns={
        "case_id": "order_id",
        "activity": "action",
        "event_timestamp": "date",
    })

    report = generate_report(
        data,
        case_id="order_id",
        activity="action",
        timestamp="date",
    )

    assert report["overview"]["case_count"] == 2
    assert report["overview"]["event_count"] == 4
