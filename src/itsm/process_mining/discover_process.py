from pathlib import Path

import pandas as pd
import pm4py

ROOT = Path(__file__).resolve().parents[3]
EVENT_LOG = ROOT / "data" / "curated" / "event_log.parquet"
OUTPUT = ROOT / "reports" / "process_models"


def discover_process() -> None:
    OUTPUT.mkdir(parents=True, exist_ok=True)

    events = pd.read_parquet(EVENT_LOG)

    events = pm4py.format_dataframe(
        events,
        case_id="case_id",
        activity_key="activity",
        timestamp_key="event_timestamp",
    )

    dfg, start_activities, end_activities = pm4py.discover_dfg(events)

    for extension in ("png", "svg"):
        output_file = OUTPUT / f"process_discovery.{extension}"

        pm4py.save_vis_dfg(
            dfg,
            start_activities,
            end_activities,
            str(output_file),
        )

        print(f"Generated: {output_file}")

    print("Process discovery completed successfully.")


if __name__ == "__main__":
    discover_process()
