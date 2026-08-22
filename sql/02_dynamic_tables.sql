-- SmartStock Guardian+ Dynamic Tables
-- Auto-refreshing inventory intelligence - SINGLE SOURCE OF TRUTH

-- Core inventory health dynamic table (refreshes daily)
CREATE OR REPLACE DYNAMIC TABLE inventory_health
TARGET_LAG = '1 day'
WAREHOUSE = COMPUTE_WH
AS
WITH daily_usage AS (
    -- Calculate average daily usage over last 7 days
    SELECT 
        location,
        item,
        AVG(issued) as avg_daily_usage,
        MAX(date) as latest_date,
        MAX(closing_stock) as current_stock,
        MAX(lead_time_days) as lead_time_days
    FROM daily_inventory 
    WHERE date >= DATEADD(day, -7, CURRENT_DATE())
    GROUP BY location, item
),
stock_analysis AS (
    -- Calculate days of stock remaining
    SELECT 
        location,
        item,
        avg_daily_usage,
        current_stock,
        lead_time_days,
        latest_date,
        CASE 
            WHEN avg_daily_usage > 0 
            THEN ROUND(current_stock / avg_daily_usage, 1)
            ELSE 999 -- Infinite stock if no usage
        END as days_of_stock_left
    FROM daily_usage
),
risk_adjusted AS (
    -- Apply external risk escalation
    SELECT 
        sa.*,
        COALESCE(er.risk_level, 'NONE') as external_risk_level,
        COALESCE(er.risk_type, 'NONE') as external_risk_type
    FROM stock_analysis sa
    LEFT JOIN external_risks er ON sa.location = er.location 
        AND er.valid_until >= CURRENT_DATE()
        AND er.risk_level = 'HIGH'
)
SELECT 
    location,
    item,
    avg_daily_usage,
    current_stock,
    lead_time_days,
    days_of_stock_left,
    external_risk_level,
    external_risk_type,
    latest_date,
    -- Stock status logic with risk escalation
    CASE 
        WHEN external_risk_level = 'HIGH' AND days_of_stock_left < (lead_time_days + 3) THEN 'CRITICAL'
        WHEN days_of_stock_left < lead_time_days THEN 'CRITICAL'
        WHEN days_of_stock_left < (lead_time_days + 3) THEN 'WARNING'
        ELSE 'SAFE'
    END as stock_status,
    -- Reorder quantity calculation
    CASE 
        WHEN avg_daily_usage > 0 
        THEN GREATEST(0, (avg_daily_usage * (lead_time_days + 3)) - current_stock)
        ELSE 0
    END as recommended_reorder_qty,
    CURRENT_TIMESTAMP() as last_updated
FROM risk_adjusted;

-- Overstock identification for transfer opportunities
CREATE OR REPLACE DYNAMIC TABLE overstock_opportunities
TARGET_LAG = '1 day'
WAREHOUSE = COMPUTE_WH
AS
SELECT 
    location,
    item,
    current_stock,
    avg_daily_usage,
    days_of_stock_left,
    -- Calculate excess stock (beyond 30 days supply)
    CASE 
        WHEN days_of_stock_left > 30 AND avg_daily_usage > 0
        THEN ROUND(current_stock - (avg_daily_usage * 30), 0)
        ELSE 0
    END as excess_stock,
    last_updated
FROM inventory_health
WHERE days_of_stock_left > 30
    AND avg_daily_usage > 0
    AND current_stock > (avg_daily_usage * 30);

-- Critical alerts summary for dashboard
CREATE OR REPLACE DYNAMIC TABLE critical_alerts_summary
TARGET_LAG = '4 hours'
WAREHOUSE = COMPUTE_WH
AS
SELECT 
    stock_status,
    COUNT(*) as alert_count,
    COUNT(DISTINCT location) as affected_locations,
    COUNT(DISTINCT item) as affected_items,
    MIN(days_of_stock_left) as min_days_left,
    AVG(days_of_stock_left) as avg_days_left,
    last_updated
FROM inventory_health
WHERE stock_status IN ('CRITICAL', 'WARNING')
GROUP BY stock_status, last_updated;