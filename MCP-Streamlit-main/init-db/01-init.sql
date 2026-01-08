-- Khởi tạo database và tạo bảng mẫu
-- File này sẽ được chạy tự động khi PostgreSQL container khởi động lần đầu

\c postgres;

-- Tạo schema nếu chưa có
CREATE SCHEMA IF NOT EXISTS public;

-- Tạo bảng mẫu wellinfo (nếu chưa có)
CREATE TABLE IF NOT EXISTS wellinfo (
    id SERIAL PRIMARY KEY,
    well_name VARCHAR(100) NOT NULL,
    location VARCHAR(200),
    depth DECIMAL(10,2),
    status VARCHAR(50),
    operator VARCHAR(100),
    spud_date DATE,
    completion_date DATE,
    production_rate DECIMAL(10,2),
    reservoir VARCHAR(100),
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

-- Thêm dữ liệu mẫu nếu bảng trống
INSERT INTO wellinfo (well_name, location, depth, status, operator, spud_date, completion_date, production_rate, reservoir)
SELECT 
    'WELL-001', 'Block A-1', 3500.00, 'Active', 'PetroVN', '2023-01-15', '2023-03-20', 1250.50, 'Miocene'
WHERE NOT EXISTS (SELECT 1 FROM wellinfo WHERE well_name = 'WELL-001');

INSERT INTO wellinfo (well_name, location, depth, status, operator, spud_date, completion_date, production_rate, reservoir)
SELECT 
    'WELL-002', 'Block A-2', 4200.75, 'Active', 'PetroVN', '2023-02-01', '2023-04-10', 980.25, 'Oligocene'
WHERE NOT EXISTS (SELECT 1 FROM wellinfo WHERE well_name = 'WELL-002');

INSERT INTO wellinfo (well_name, location, depth, status, operator, spud_date, completion_date, production_rate, reservoir)
SELECT 
    'WELL-003', 'Block B-1', 2800.30, 'Suspended', 'TotalEnergies', '2023-03-15', '2023-05-25', 0.00, 'Miocene'
WHERE NOT EXISTS (SELECT 1 FROM wellinfo WHERE well_name = 'WELL-003');

INSERT INTO wellinfo (well_name, location, depth, status, operator, spud_date, completion_date, production_rate, reservoir)
SELECT 
    'WELL-004', 'Block B-2', 3750.80, 'Active', 'Shell', '2023-04-01', '2023-06-15', 1450.75, 'Pliocene'
WHERE NOT EXISTS (SELECT 1 FROM wellinfo WHERE well_name = 'WELL-004');

INSERT INTO wellinfo (well_name, location, depth, status, operator, spud_date, completion_date, production_rate, reservoir)
SELECT 
    'WELL-005', 'Block C-1', 4500.25, 'Drilling', 'ConocoPhillips', '2023-05-10', NULL, 0.00, 'Eocene'
WHERE NOT EXISTS (SELECT 1 FROM wellinfo WHERE well_name = 'WELL-005');

INSERT INTO wellinfo (well_name, location, depth, status, operator, spud_date, completion_date, production_rate, reservoir)
SELECT 
    'WELL-006', 'Block C-1', 3300.25, 'Suspended', 'Shell', '2023-07-17', NULL, 0.00, 'Pliocene'
WHERE NOT EXISTS (SELECT 1 FROM wellinfo WHERE well_name = 'WELL-006');

-- Tạo index để cải thiện performance
CREATE INDEX IF NOT EXISTS idx_wellinfo_well_name ON wellinfo(well_name);
CREATE INDEX IF NOT EXISTS idx_wellinfo_status ON wellinfo(status);
CREATE INDEX IF NOT EXISTS idx_wellinfo_operator ON wellinfo(operator);

-- Hiển thị thông tin về dữ liệu đã tạo
SELECT 'Database initialized successfully. Wells created:' as message;
SELECT well_name, status, operator FROM wellinfo ORDER BY id;
