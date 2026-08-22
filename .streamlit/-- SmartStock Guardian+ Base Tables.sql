-- SmartStock Guardian+ Base Tables
-- Production-ready inventory intelligence for NGOs, hospitals, and public distribution systems

-- Core inventory tracking table
CREATE OR REPLACE TABLE daily_inventory (
    location VARCHAR(100) NOT NULL,
    item VARCHAR(200) NOT NULL,
    date DATE NOT NULL,
    opening_stock INTEGER NOT NULL DEFAULT 0,
    received INTEGER NOT NULL DEFAULT 0,
    issued INTEGER NOT NULL DEFAULT 0,
    closing_stock INTEGER NOT NULL DEFAULT 0,
    lead_time_days INTEGER NOT NULL DEFAULT 7,
    created_at TIMESTAMP_NTZ DEFAULT CURRENT_TIMESTAMP(),
    PRIMARY KEY (location, item, date)
);

-- Transfer requests for collaborative inventory management
CREATE OR REPLACE TABLE transfer_requests (
    request_id VARCHAR(50) PRIMARY KEY DEFAULT CONCAT('TR_', TO_VARCHAR(CURRENT_TIMESTAMP(), 'YYYYMMDDHH24MISS'), '_', UNIFORM(1000, 9999, RANDOM())),
    from_location VARCHAR(100) NOT NULL,
    to_location VARCHAR(100) NOT NULL,
    item VARCHAR(200) NOT NULL,
    quantity INTEGER NOT NULL,
    status VARCHAR(20) DEFAULT 'PENDING' CHECK (status IN ('PENDING', 'APPROVED', 'REJECTED', 'COMPLETED')),
    created_at TIMESTAMP_NTZ DEFAULT CURRENT_TIMESTAMP(),
    updated_at TIMESTAMP_NTZ DEFAULT CURRENT_TIMESTAMP()
);

-- External risk factors affecting inventory planning
CREATE OR REPLACE TABLE external_risks (
    risk_id VARCHAR(50) PRIMARY KEY DEFAULT CONCAT('RISK_', TO_VARCHAR(CURRENT_TIMESTAMP(), 'YYYYMMDDHH24MISS'), '_', UNIFORM(100, 999, RANDOM())),
    location VARCHAR(100) NOT NULL,
    risk_type VARCHAR(50) NOT NULL CHECK (risk_type IN ('FLOOD', 'HEAT', 'OUTBREAK', 'SUPPLY_CHAIN', 'TRANSPORT')),
    risk_level VARCHAR(10) NOT NULL CHECK (risk_level IN ('LOW', 'MEDIUM', 'HIGH')),
    valid_until DATE NOT NULL,
    created_at TIMESTAMP_NTZ DEFAULT CURRENT_TIMESTAMP()
);

-- Alert events log for audit and analysis
CREATE OR REPLACE TABLE alert_events (
    alert_id VARCHAR(50) PRIMARY KEY DEFAULT CONCAT('ALERT_', TO_VARCHAR(CURRENT_TIMESTAMP(), 'YYYYMMDDHH24MISS'), '_', UNIFORM(1000, 9999, RANDOM())),
    location VARCHAR(100) NOT NULL,
    item VARCHAR(200) NOT NULL,
    alert_type VARCHAR(20) NOT NULL CHECK (alert_type IN ('CRITICAL', 'WARNING', 'REORDER')),
    days_left INTEGER,
    lead_time_days INTEGER,
    created_at TIMESTAMP_NTZ DEFAULT CURRENT_TIMESTAMP()
);

-- Sample data for demonstration
INSERT INTO daily_inventory (location, item, date, opening_stock, received, issued, closing_stock, lead_time_days) VALUES
-- Hospital A - Medical supplies
('Hospital_A', 'Surgical_Masks', '2024-01-01', 1000, 500, 200, 1300, 5),
('Hospital_A', 'Surgical_Masks', '2024-01-02', 1300, 0, 180, 1120, 5),
('Hospital_A', 'Surgical_Masks', '2024-01-03', 1120, 0, 220, 900, 5),
('Hospital_A', 'Gloves_Nitrile', '2024-01-01', 2000, 1000, 400, 2600, 7),
('Hospital_A', 'Gloves_Nitrile', '2024-01-02', 2600, 0, 350, 2250, 7),
('Hospital_A', 'Gloves_Nitrile', '2024-01-03', 2250, 0, 380, 1870, 7),
('Hospital_A', 'Antibiotics_Amoxicillin', '2024-01-01', 500, 200, 80, 620, 14),
('Hospital_A', 'Antibiotics_Amoxicillin', '2024-01-02', 620, 0, 75, 545, 14),
('Hospital_A', 'Antibiotics_Amoxicillin', '2024-01-03', 545, 0, 90, 455, 14),

-- NGO Distribution Center - Food supplies
('NGO_Center_B', 'Rice_50kg', '2024-01-01', 200, 100, 45, 255, 10),
('NGO_Center_B', 'Rice_50kg', '2024-01-02', 255, 0, 40, 215, 10),
('NGO_Center_B', 'Rice_50kg', '2024-01-03', 215, 0, 50, 165, 10),
('NGO_Center_B', 'Cooking_Oil_5L', '2024-01-01', 150, 80, 25, 205, 8),
('NGO_Center_B', 'Cooking_Oil_5L', '2024-01-02', 205, 0, 30, 175, 8),
('NGO_Center_B', 'Cooking_Oil_5L', '2024-01-03', 175, 0, 28, 147, 8),
('NGO_Center_B', 'Water_Purification_Tablets', '2024-01-01', 1000, 500, 120, 1380, 12),
('NGO_Center_B', 'Water_Purification_Tablets', '2024-01-02', 1380, 0, 110, 1270, 12),
('NGO_Center_B', 'Water_Purification_Tablets', '2024-01-03', 1270, 0, 130, 1140, 12),

-- Public Health Center - Emergency supplies
('Health_Center_C', 'Emergency_Blankets', '2024-01-01', 300, 150, 60, 390, 6),
('Health_Center_C', 'Emergency_Blankets', '2024-01-02', 390, 0, 45, 345, 6),
('Health_Center_C', 'Emergency_Blankets', '2024-01-03', 345, 0, 70, 275, 6),
('Health_Center_C', 'First_Aid_Kits', '2024-01-01', 100, 50, 15, 135, 9),
('Health_Center_C', 'First_Aid_Kits', '2024-01-02', 135, 0, 12, 123, 9),
('Health_Center_C', 'First_Aid_Kits', '2024-01-03', 123, 0, 18, 105, 9),
('Health_Center_C', 'Oral_Rehydration_Salts', '2024-01-01', 800, 400, 150, 1050, 11),
('Health_Center_C', 'Oral_Rehydration_Salts', '2024-01-02', 1050, 0, 140, 910, 11),
('Health_Center_C', 'Oral_Rehydration_Salts', '2024-01-03', 910, 0, 160, 750, 11);

-- Sample external risks
INSERT INTO external_risks (location, risk_type, risk_level, valid_until) VALUES
('Hospital_A', 'OUTBREAK', 'HIGH', '2024-01-15'),
('NGO_Center_B', 'FLOOD', 'MEDIUM', '2024-01-10'),
('Health_Center_C', 'SUPPLY_CHAIN', 'LOW', '2024-01-20');