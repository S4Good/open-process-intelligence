WITH mapped_events AS (
    SELECT
        incident_id AS case_id,
        CASE
            WHEN field_name = 'state' AND new_value = 'New'
                THEN 'Ticket Created'
            WHEN field_name = 'state' AND new_value = 'Assigned'
                THEN 'Ticket Assigned'
            WHEN field_name = 'state' AND new_value = 'In Progress'
                THEN 'Investigation Started'
            WHEN field_name = 'state' AND new_value = 'Resolved'
                THEN 'Ticket Resolved'
            WHEN field_name = 'state' AND new_value = 'Closed'
                THEN 'Ticket Closed'
            WHEN field_name = 'state' AND new_value = 'Pending Vendor'
                THEN 'Waiting for Vendor'
            WHEN field_name = 'state' AND new_value = 'Reopened'
                THEN 'Ticket Reopened'
            WHEN field_name = 'assignment_group'
                AND old_value IS NOT NULL
                AND old_value <> new_value
                THEN 'Ticket Reassigned'
        END AS activity,
        changed_at AS event_timestamp,
        source_sequence AS event_order
    FROM incident_audit_history
    WHERE changed_at IS NOT NULL
)
SELECT *
FROM mapped_events
WHERE activity IS NOT NULL
ORDER BY case_id, event_timestamp, event_order;
