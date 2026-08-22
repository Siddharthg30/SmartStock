-- SmartStock Guardian+ Secure Views
-- Zero-trust data sharing with privacy preservation

-- Secure view for external collaboration - only stock status, no quantities
CREATE OR REPLACE SECURE VIEW shared_inventory_status AS
SELECT 
    location,
    item,
    stock_status,
    CASE 
        WHEN stock_status = 'CRITICAL' THEN 'URGENT'
        WHEN stock_status = 'WARNING' THEN 'MODERATE'
        ELSE 'STABLE'
    END as urgency_level,
    -- Masked lead time (rounded to weeks)
    CEIL(lead_time_days / 7.0) as lead_time_weeks,
    -- Risk indicator without specifics
    CASE 
        WHEN external_risk_level = 'HIGH' THEN 'HIGH_RISK_AREA'
        WHEN external_risk_level = 'MEDIUM' THEN 'MODERATE_RISK_AREA'
        ELSE 'NORMAL_AREA'
    END as area_risk_status,
    last_updated
FROM inventory_health;

-- Secure view for transfer coordination - aggregated data only
CREATE OR REPLACE SECURE VIEW transfer_coordination_view AS
SELECT 
    item,
    COUNT(CASE WHEN stock_status = 'CRITICAL' THEN 1 END) as critical_locations,
    COUNT(CASE WHEN stock_status = 'WARNING' THEN 1 END) as warning_locations,
    COUNT(CASE WHEN stock_status = 'SAFE' THEN 1 END) as safe_locations,
    -- Availability indicator without exact quantities
    CASE 
        WHEN SUM(CASE WHEN days_of_stock_left > 30 THEN 1 ELSE 0 END) > 0 
        THEN 'SURPLUS_AVAILABLE'
        ELSE 'NO_SURPLUS'
    END as surplus_status,
    MAX(last_updated) as last_updated
FROM inventory_health
GROUP BY item;

-- Row access policy for location-based access control
CREATE OR REPLACE ROW ACCESS POLICY location_access_policy AS (location_access VARCHAR) 
RETURNS BOOLEAN ->
    CASE 
        WHEN CURRENT_ROLE() = 'ADMIN' THEN TRUE
        WHEN CURRENT_ROLE() = 'REGIONAL_COORDINATOR' THEN TRUE
        WHEN location_access = CURRENT_USER() THEN TRUE
        ELSE FALSE
    END;

-- Apply row access policy to inventory_health (commented for demo)
-- ALTER TABLE inventory_health ADD ROW ACCESS POLICY location_access_policy ON (location);

-- Column masking policy for sensitive quantities
CREATE OR REPLACE MASKING POLICY quantity_mask AS (val INTEGER) 
RETURNS INTEGER ->
    CASE 
        WHEN CURRENT_ROLE() IN ('ADMIN', 'INVENTORY_MANAGER') THEN val
        WHEN CURRENT_ROLE() = 'EXTERNAL_PARTNER' THEN 
            CASE 
                WHEN val = 0 THEN 0
                WHEN val < 100 THEN -1  -- Indicates "LOW"
                WHEN val < 1000 THEN -2 -- Indicates "MEDIUM" 
                ELSE -3                 -- Indicates "HIGH"
            END
        ELSE NULL
    END;

-- Apply masking policy to sensitive columns (commented for demo)
-- ALTER TABLE daily_inventory MODIFY COLUMN closing_stock SET MASKING POLICY quantity_mask;
-- ALTER TABLE inventory_health MODIFY COLUMN current_stock SET MASKING POLICY quantity_mask;

-- Public dashboard view - completely anonymized
CREATE OR REPLACE VIEW public_dashboard_metrics AS
SELECT 
    'REGIONAL_SUMMARY' as scope,
    COUNT(DISTINCT location) as total_facilities,
    COUNT(DISTINCT item) as total_item_types,
    COUNT(CASE WHEN stock_status = 'CRITICAL' THEN 1 END) as critical_items,
    COUNT(CASE WHEN stock_status = 'WARNING' THEN 1 END) as warning_items,
    COUNT(CASE WHEN stock_status = 'SAFE' THEN 1 END) as safe_items,
    ROUND(AVG(CASE WHEN stock_status = 'CRITICAL' THEN 1 
                   WHEN stock_status = 'WARNING' THEN 0.5 
                   ELSE 0 END) * 100, 1) as risk_score_pct,
    MAX(last_updated) as last_updated
FROM inventory_health;

-- Emergency coordination view - for disaster response
CREATE OR REPLACE SECURE VIEW emergency_coordination AS
SELECT 
    location,
    COUNT(CASE WHEN stock_status = 'CRITICAL' THEN 1 END) as critical_items_count,
    COUNT(CASE WHEN stock_status = 'WARNING' THEN 1 END) as warning_items_count,
    -- Emergency priority score
    (COUNT(CASE WHEN stock_status = 'CRITICAL' THEN 1 END) * 3 + 
     COUNT(CASE WHEN stock_status = 'WARNING' THEN 1 END) * 1) as emergency_priority_score,
    MAX(CASE WHEN external_risk_level = 'HIGH' THEN external_risk_type END) as active_high_risk,
    MAX(last_updated) as last_updated
FROM inventory_health
GROUP BY location
HAVING emergency_priority_score > 0
ORDER BY emergency_priority_score DESC;

-- Grant appropriate access to secure views
-- GRANT SELECT ON shared_inventory_status TO ROLE EXTERNAL_PARTNER;
-- GRANT SELECT ON transfer_coordination_view TO ROLE REGIONAL_COORDINATOR;
-- GRANT SELECT ON public_dashboard_metrics TO ROLE PUBLIC_VIEWER;
-- GRANT SELECT ON emergency_coordination TO ROLE EMERGENCY_RESPONDER;