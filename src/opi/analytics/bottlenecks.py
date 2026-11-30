from dataclasses import dataclass

import pandas as pd

from opi.core.event_log import prepare_event_log


@dataclass
class ProcessBottleneck:
    """Performance statistics for a process transition."""

    source_activity: str
    target_activity: str
    frequency: int
    mean_seconds: float
    median_seconds: float
    max_seconds: float
    p90_seconds: float
    total_seconds: float


def analyze_bottlenecks(
    data: pd.DataFrame,
    case_id: str = "case_id",
    activity: str = "activity",
    timestamp: str = "event_timestamp",
) -> list[ProcessBottleneck]:
    """Rank process transitions by average elapsed time."""

    events = prepare_event_log(
        data,
        case_id=case_id,
        activity=activity,
        timestamp=timestamp,
    )

    grouped = events.groupby("case_id", sort=False)

    events["next_activity"] = grouped["activity"].shift(-1)

    events["next_timestamp"] = grouped[
        "event_timestamp"
    ].shift(-1)

    transitions = events.dropna(
        subset=["next_activity", "next_timestamp"]
    ).copy()

    transitions["duration_seconds"] = (
        transitions["next_timestamp"]
        - transitions["event_timestamp"]
    ).dt.total_seconds()

    results = []

    for (source, target), group in transitions.groupby(
        ["activity", "next_activity"]
    ):
        durations = group["duration_seconds"]

        results.append(
            ProcessBottleneck(
                source_activity=source,
                target_activity=target,
                frequency=len(durations),
                mean_seconds=float(durations.mean()),
                median_seconds=float(durations.median()),
                max_seconds=float(durations.max()),
                p90_seconds=float(durations.quantile(0.90)),
                total_seconds=float(durations.sum()),
            )
        )

    return sorted(
        results,
        key=lambda item: (
            -item.mean_seconds,
            item.source_activity,
            item.target_activity,
        ),
    )
