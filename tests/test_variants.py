import pandas as pd
import pytest

from opi.analytics import discover_variants


def test_single_variant():
    data = pd.DataFrame({
        "case_id": ["C001", "C001", "C002", "C002"],
        "activity": ["Created", "Closed", "Created", "Closed"],
        "event_timestamp": pd.date_range(
            "2025-01-01", periods=4, freq="h"
        ),
    })

    variants = discover_variants(data)

    assert len(variants) == 1
    assert variants[0].activities == ("Created", "Closed")
    assert variants[0].case_count == 2
    assert variants[0].percentage == 100.0


def test_multiple_variants():
    data = pd.DataFrame({
        "case_id": ["C001", "C001", "C002", "C002", "C003", "C003"],
        "activity": [
            "Created", "Closed",
            "Created", "Closed",
            "Created", "Rejected",
        ],
        "event_timestamp": pd.date_range(
            "2025-01-01", periods=6, freq="h"
        ),
    })

    variants = discover_variants(data)

    assert len(variants) == 2
    assert variants[0].case_count == 2
    assert variants[0].percentage == pytest.approx(66.6667)
    assert variants[1].case_count == 1
    assert variants[1].percentage == pytest.approx(33.3333)


def test_rework_variant():
    data = pd.DataFrame({
        "case_id": ["C001"] * 4,
        "activity": ["Created", "Review", "Review", "Closed"],
        "event_timestamp": pd.date_range(
            "2025-01-01", periods=4, freq="h"
        ),
    })

    variants = discover_variants(data)

    assert variants[0].activities == (
        "Created", "Review", "Review", "Closed"
    )


def test_custom_column_mapping():
    data = pd.DataFrame({
        "order_id": ["ORD001", "ORD001"],
        "action": ["Ordered", "Delivered"],
        "date": pd.date_range(
            "2025-01-01", periods=2, freq="h"
        ),
    })

    variants = discover_variants(
        data,
        case_id="order_id",
        activity="action",
        timestamp="date",
    )

    assert variants[0].activities == ("Ordered", "Delivered")
    assert variants[0].percentage == 100.0
