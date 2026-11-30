from collections import Counter
from dataclasses import dataclass

import pandas as pd

from opi.core.event_log import prepare_event_log


@dataclass
class ProcessVariant:
    """A distinct sequence of business activities."""

    activities: tuple[str, ...]
    case_count: int
    percentage: float


def discover_variants(
    data: pd.DataFrame,
    case_id: str = "case_id",
    activity: str = "activity",
    timestamp: str = "event_timestamp",
) -> list[ProcessVariant]:
    """Discover and rank process variants by frequency."""

    events = prepare_event_log(
        data,
        case_id=case_id,
        activity=activity,
        timestamp=timestamp,
    )

    sequences = events.groupby(
        "case_id", sort=False
    )["activity"].agg(tuple)

    counts = Counter(sequences)
    total_cases = len(sequences)

    return [
        ProcessVariant(
            activities=sequence,
            case_count=count,
            percentage=round(count / total_cases * 100, 4),
        )
        for sequence, count in sorted(
            counts.items(),
            key=lambda item: (-item[1], item[0]),
        )
    ]
