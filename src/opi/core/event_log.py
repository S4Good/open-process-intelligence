import pandas as pd


def prepare_event_log(
    data: pd.DataFrame,
    case_id: str = "case_id",
    activity: str = "activity",
    timestamp: str = "event_timestamp",
) -> pd.DataFrame:
    """Validate and normalize a process event log."""

    required = [case_id, activity, timestamp]

    if len(set(required)) != 3:
        raise ValueError("Event log columns must be distinct.")

    missing = [column for column in required if column not in data.columns]

    if missing:
        raise ValueError(f"Missing required columns: {missing}")

    events = data[required].copy()

    events.columns = ["case_id", "activity", "event_timestamp"]

    if events.empty:
        raise ValueError("Event log is empty.")

    if events.isna().any().any():
        raise ValueError("Event log contains missing values.")

    events["case_id"] = events["case_id"].astype(str)
    events["activity"] = events["activity"].astype(str)

    events["event_timestamp"] = pd.to_datetime(
        events["event_timestamp"],
        errors="raise",
        utc=True,
    )

    if events["event_timestamp"].isna().any():
        raise ValueError("Event log contains invalid timestamps.")

    return events.sort_values(
        ["case_id", "event_timestamp"],
        kind="stable",
    ).reset_index(drop=True)
