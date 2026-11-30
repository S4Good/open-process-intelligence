from dataclasses import dataclass

import pandas as pd
import pm4py

from opi.core.event_log import prepare_event_log


@dataclass
class ProcessGraph:
    """Result of directly-follows process discovery."""

    transitions: dict[tuple[str, str], int]
    start_activities: dict[str, int]
    end_activities: dict[str, int]
    case_count: int
    event_count: int
    activity_count: int


def discover_process(
    data: pd.DataFrame,
    case_id: str = "case_id",
    activity: str = "activity",
    timestamp: str = "event_timestamp",
) -> ProcessGraph:
    """Discover a directly-follows graph from an event log."""

    events = prepare_event_log(
        data,
        case_id=case_id,
        activity=activity,
        timestamp=timestamp,
    )

    formatted = pm4py.format_dataframe(
        events.copy(),
        case_id="case_id",
        activity_key="activity",
        timestamp_key="event_timestamp",
    )

    dfg, starts, ends = pm4py.discover_dfg(formatted)

    return ProcessGraph(
        transitions=dict(dfg),
        start_activities=dict(starts),
        end_activities=dict(ends),
        case_count=events["case_id"].nunique(),
        event_count=len(events),
        activity_count=events["activity"].nunique(),
    )
