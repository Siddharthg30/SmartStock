-- SmartStock Guardian+ Streams & Tasks
-- Real-time change tracking and automated processing

-- Stream to track inventory changes
CREATE OR REPLACE STREAM inventory_changes_stream 
ON TABLE daily_inventory
APPEND_ONLY = FALSE;

-- Stream to track transfer request changes
CREATE OR REPLACE STREAM transfer_requests_stream 
ON TABLE transfer_requests
APPEND_ONLY = FALSE;

-- Task to refresh dynamic tables daily at 6 AM
CREATE OR REPLACE TASK refresh_inventory_intelligence
WAREHOUSE = COMPUTE_WH
SCHEDULE = 'USING CRON 0 6 * * * UTC'
AS
BEGIN
    -- Force refresh of dynamic tables
    ALTER DYNAMIC TABLE inventory_health REFRESH;
    ALTER DYNAMIC TABLE overstock_opportunities REFRESH;
    ALTER DYNAMIC TABLE critical_alerts_summary REFRESH;
END;

-- Task to log critical alerts (runs every 4 hours)
CREATE OR REPLACE TASK log_critical_alerts
WAREHOUSE = COMPUTE_WH
SCHEDULE = 'USING CRON 0 */4 * * * UTC'
WHEN SYSTEM$STREAM_HAS_DATA('inventory_changes_stream')
AS
BEGIN
    -- Insert new critical and warning alerts
    INSERT INTO alert_events (location, item, alert_type, days_left, lead_time_days)
    SELECT 
        ih.location,
        ih.item,
        ih.stock_status as alert_type,
        ih.days_of_stock_left as days_left,
        ih.lead_time_days,
        CURRENT_TIMESTAMP()
    FROM inventory_health ih
    WHERE ih.stock_status IN ('CRITICAL', 'WARNING')
        AND NOT EXISTS (
            -- Avoid duplicate alerts within 24 hours
            SELECT 1 FROM alert_events ae 
            WHERE ae.location = ih.location 
                AND ae.item = ih.item 
                AND ae.alert_type = ih.stock_status
                AND ae.created_at >= DATEADD(hour, -24, CURRENT_TIMESTAMP())
        );
END;

-- Task to auto-suggest transfers for critical items
CREATE OR REPLACE TASK auto_suggest_transfers
WAREHOUSE = COMPUTE_WH
SCHEDULE = 'USING CRON 0 8 * * * UTC'
AS
BEGIN
    -- Create transfer suggestions from overstock to critical locations
    INSERT INTO transfer_requests (from_location, to_location, item, quantity, status)
    SELECT DISTINCT
        oo.location as from_location,
        ih.location as to_location,
        ih.item,
        LEAST(oo.excess_stock, ih.recommended_reorder_qty) as quantity,
        'PENDING' as status
    FROM inventory_health ih
    INNER JOIN overstock_opportunities oo 
        ON ih.item = oo.item 
        AND ih.location != oo.location
    WHERE ih.stock_status = 'CRITICAL'
        AND oo.excess_stock >= 10  -- Minimum transfer threshold
        AND ih.recommended_reorder_qty > 0
        AND NOT EXISTS (
            -- Avoid duplicate pending requests
            SELECT 1 FROM transfer_requests tr 
            WHERE tr.from_location = oo.location 
                AND tr.to_location = ih.location 
                AND tr.item = ih.item 
                AND tr.status = 'PENDING'
                AND tr.created_at >= DATEADD(day, -7, CURRENT_TIMESTAMP())
        )
    LIMIT 50;  -- Prevent overwhelming the system
END;

-- Task to clean up old completed transfers (monthly)
CREATE OR REPLACE TASK cleanup_old_transfers
WAREHOUSE = COMPUTE_WH
SCHEDULE = 'USING CRON 0 2 1 * * UTC'
AS
BEGIN
    -- Archive transfers older than 90 days
    DELETE FROM transfer_requests 
    WHERE status IN ('COMPLETED', 'REJECTED') 
        AND updated_at < DATEADD(day, -90, CURRENT_TIMESTAMP());
    
    -- Archive old alert events (keep 1 year)
    DELETE FROM alert_events 
    WHERE created_at < DATEADD(year, -1, CURRENT_TIMESTAMP());
END;

-- Enable all tasks
ALTER TASK refresh_inventory_intelligence RESUME;
ALTER TASK log_critical_alerts RESUME;
ALTER TASK auto_suggest_transfers RESUME;
ALTER TASK cleanup_old_transfers RESUME;

-- Grant necessary privileges (adjust role as needed)
-- GRANT USAGE ON WAREHOUSE COMPUTE_WH TO ROLE INVENTORY_MANAGER;
-- GRANT SELECT ON ALL TABLES IN SCHEMA PUBLIC TO ROLE INVENTORY_MANAGER;
-- GRANT SELECT ON ALL DYNAMIC TABLES IN SCHEMA PUBLIC TO ROLE INVENTORY_MANAGER;