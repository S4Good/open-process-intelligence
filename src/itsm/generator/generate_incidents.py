import random
from datetime import UTC, datetime, timedelta
from pathlib import Path

import duckdb
import yaml

ROOT = Path(__file__).resolve().parents[3]
DATABASE = ROOT / "data" / "raw" / "itsm_source.duckdb"
CONFIG = ROOT / "config" / "simulation.yml"

CATEGORIES = [
    ("Network", "VPN connectivity issue", "AG02"),
    ("Infrastructure", "Server availability issue", "AG03"),
    ("Security", "Security alert investigation", "AG04"),
    ("Application", "Business application error", "AG05"),
    ("Identity", "Authentication failure", "AG06"),
    ("Endpoint", "Workstation malfunction", "AG07"),
]

RESOLUTION_RANGES = {
    "P1": (30, 360),
    "P2": (60, 720),
    "P3": (120, 2160),
    "P4": (240, 5760),
}


def generate_incidents() -> None:
    config = yaml.safe_load(
        CONFIG.read_text(encoding="utf-8")
    )

    simulation = config["simulation"]
    rng = random.Random(simulation["random_seed"])

    start = datetime.fromisoformat(
        simulation["start_date"]
    ).replace(tzinfo=UTC)

    end = datetime.fromisoformat(
        simulation["end_date"]
    ).replace(tzinfo=UTC) + timedelta(days=1)

    period_seconds = int((end - start).total_seconds())

    priorities = list(config["priorities"])
    weights = list(config["priorities"].values())

    incidents = []
    audit_records = []

    with duckdb.connect(str(DATABASE)) as con:
        existing = con.execute(
            "SELECT COUNT(*) FROM incidents"
        ).fetchone()[0]

        if existing:
            raise RuntimeError(
                "Incidents already exist. Generation stopped "
                "to prevent duplicate data."
            )

        agent_rows = con.execute(
            """
            SELECT agent_id, group_id
            FROM support_agents
            ORDER BY agent_id
            """
        ).fetchall()

        agents = {}

        for agent_id, group_id in agent_rows:
            agents.setdefault(group_id, []).append(agent_id)

        for i in range(1, simulation["incident_count"] + 1):
            incident_id = f"INC{i:07d}"

            category, description, group = rng.choice(CATEGORIES)

            priority = rng.choices(
                priorities,
                weights=weights,
                k=1,
            )[0]

            created = start + timedelta(
                seconds=rng.randrange(period_seconds)
            )

            assigned = created + timedelta(
                minutes=rng.randint(1, 15)
            )

            in_progress = assigned + timedelta(
                minutes=rng.randint(1, 20)
            )

            minimum, maximum = RESOLUTION_RANGES[priority]

            resolved = in_progress + timedelta(
                minutes=rng.randint(minimum, maximum)
            )

            closed = resolved + timedelta(
                minutes=rng.randint(5, 120)
            )

            agent = rng.choice(agents[group])

            incidents.append(
                (
                    incident_id,
                    description,
                    category,
                    None,
                    priority,
                    "Closed",
                    created,
                    resolved,
                    closed,
                    group,
                    agent,
                    False,
                    None,
                )
            )

            events = [
                ("state", None, "New", created, "SYSTEM"),
                (
                    "assignment_group",
                    None,
                    group,
                    assigned,
                    "SYSTEM",
                ),
                (
                    "assigned_to",
                    None,
                    agent,
                    assigned,
                    "SYSTEM",
                ),
                (
                    "state",
                    "New",
                    "Assigned",
                    assigned,
                    "SYSTEM",
                ),
                (
                    "state",
                    "Assigned",
                    "In Progress",
                    in_progress,
                    agent,
                ),
                (
                    "state",
                    "In Progress",
                    "Resolved",
                    resolved,
                    agent,
                ),
                (
                    "state",
                    "Resolved",
                    "Closed",
                    closed,
                    "SYSTEM",
                ),
            ]

            for sequence, event in enumerate(events, start=1):
                field, old, new, timestamp, actor = event
                record_id = len(audit_records) + 1

                audit_records.append(
                    (
                        record_id,
                        f"AUD{record_id:09d}",
                        incident_id,
                        field,
                        old,
                        new,
                        timestamp,
                        actor,
                        sequence,
                        timestamp + timedelta(seconds=5),
                    )
                )

        con.execute("BEGIN TRANSACTION")

        try:
            con.executemany(
                """
                INSERT INTO incidents
                VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
                """,
                incidents,
            )

            con.executemany(
                """
                INSERT INTO incident_audit_history
                VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
                """,
                audit_records,
            )

            con.execute("COMMIT")

        except Exception:
            con.execute("ROLLBACK")
            raise

    print("Incident generation completed.")
    print(f"Incidents: {len(incidents):,}")
    print(f"Audit records: {len(audit_records):,}")


if __name__ == "__main__":
    generate_incidents()
