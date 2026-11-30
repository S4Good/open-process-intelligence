import random
from datetime import date, timedelta
from pathlib import Path

import duckdb
import yaml

ROOT = Path(__file__).resolve().parents[3]
DATABASE = ROOT / "data" / "raw" / "itsm_source.duckdb"
CONFIG = ROOT / "config"

GROUPS = [
    ("AG01", "Service Desk", 1, False),
    ("AG02", "Network Operations", 2, False),
    ("AG03", "Infrastructure", 2, False),
    ("AG04", "Cybersecurity", 3, False),
    ("AG05", "Application Support", 2, False),
    ("AG06", "Identity and Access", 2, False),
    ("AG07", "Endpoint Support", 2, False),
    ("AG08", "External Vendor", 3, True),
]


def load_config(filename: str) -> dict:
    return yaml.safe_load(
        (CONFIG / filename).read_text(encoding="utf-8")
    )


def generate_master_data() -> None:
    config = load_config("simulation.yml")
    sla_config = load_config("sla_policies.yml")

    rng = random.Random(config["simulation"]["random_seed"])

    agent_count = config["company"]["support_agents"]

    agents = [
        (
            f"EMP{i:04d}",
            f"Support Agent {i:03d}",
            GROUPS[(i - 1) % len(GROUPS)][0],
            rng.randint(1, 15),
            True,
        )
        for i in range(1, agent_count + 1)
    ]

    policies = [
        (
            priority,
            policy["name"],
            policy["response_minutes"],
            policy["resolution_minutes"],
        )
        for priority, policy in sla_config["sla"].items()
    ]

    start = date.fromisoformat(
        config["simulation"]["start_date"]
    )
    end = date.fromisoformat(
        config["simulation"]["end_date"]
    )

    calendar = []
    current = start

    while current <= end:
        weekend = current.weekday() >= 5

        calendar.append(
            (
                current,
                current.isoweekday(),
                current.strftime("%A"),
                weekend,
                not weekend,
            )
        )

        current += timedelta(days=1)

    with duckdb.connect(str(DATABASE)) as con:
        con.execute("BEGIN TRANSACTION")

        try:
            con.executemany(
                "INSERT OR IGNORE INTO assignment_groups VALUES (?, ?, ?, ?)",
                GROUPS,
            )

            con.executemany(
                "INSERT OR IGNORE INTO support_agents VALUES (?, ?, ?, ?, ?)",
                agents,
            )

            con.executemany(
                "INSERT OR IGNORE INTO sla_policies VALUES (?, ?, ?, ?)",
                policies,
            )

            con.executemany(
                "INSERT OR IGNORE INTO business_calendar VALUES (?, ?, ?, ?, ?)",
                calendar,
            )

            con.execute("COMMIT")

        except Exception:
            con.execute("ROLLBACK")
            raise

        print("Master data generation completed.")

        for table in (
            "assignment_groups",
            "support_agents",
            "sla_policies",
            "business_calendar",
        ):
            count = con.execute(
                f"SELECT COUNT(*) FROM {table}"
            ).fetchone()[0]

            print(f"{table}: {count} records")


if __name__ == "__main__":
    generate_master_data()
