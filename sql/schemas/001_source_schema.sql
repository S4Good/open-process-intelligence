CREATE TABLE IF NOT EXISTS assignment_groups (
    group_id VARCHAR PRIMARY KEY,
    group_name VARCHAR NOT NULL,
    support_tier INTEGER NOT NULL,
    is_external BOOLEAN NOT NULL DEFAULT FALSE
);

CREATE TABLE IF NOT EXISTS support_agents (
    agent_id VARCHAR PRIMARY KEY,
    agent_name VARCHAR NOT NULL,
    group_id VARCHAR NOT NULL,
    experience_years INTEGER,
    is_active BOOLEAN DEFAULT TRUE,
    FOREIGN KEY (group_id) REFERENCES assignment_groups(group_id)
);

CREATE TABLE IF NOT EXISTS sla_policies (
    priority VARCHAR PRIMARY KEY,
    priority_name VARCHAR NOT NULL,
    response_minutes INTEGER NOT NULL,
    resolution_minutes INTEGER NOT NULL
);

CREATE TABLE IF NOT EXISTS incidents (
    incident_id VARCHAR PRIMARY KEY,
    short_description VARCHAR NOT NULL,
    category VARCHAR NOT NULL,
    subcategory VARCHAR,
    priority VARCHAR NOT NULL,
    state VARCHAR NOT NULL,
    created_at TIMESTAMPTZ NOT NULL,
    resolved_at TIMESTAMPTZ,
    closed_at TIMESTAMPTZ,
    assignment_group_id VARCHAR,
    assigned_to VARCHAR,
    is_vip BOOLEAN DEFAULT FALSE,
    parent_incident_id VARCHAR,
    FOREIGN KEY (priority) REFERENCES sla_policies(priority),
    FOREIGN KEY (assignment_group_id)
        REFERENCES assignment_groups(group_id),
    FOREIGN KEY (assigned_to)
        REFERENCES support_agents(agent_id)
);

CREATE TABLE IF NOT EXISTS incident_audit_history (
    raw_record_id BIGINT PRIMARY KEY,
    source_audit_id VARCHAR NOT NULL,
    incident_id VARCHAR NOT NULL,
    field_name VARCHAR NOT NULL,
    old_value VARCHAR,
    new_value VARCHAR,
    changed_at TIMESTAMPTZ,
    changed_by VARCHAR,
    source_sequence INTEGER,
    ingested_at TIMESTAMPTZ NOT NULL,
    FOREIGN KEY (incident_id) REFERENCES incidents(incident_id)
);

CREATE TABLE IF NOT EXISTS business_calendar (
    calendar_date DATE PRIMARY KEY,
    day_of_week INTEGER NOT NULL,
    day_name VARCHAR NOT NULL,
    is_weekend BOOLEAN NOT NULL,
    is_working_day BOOLEAN NOT NULL
);
