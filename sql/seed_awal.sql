USE rental_ps_db;

-- 1. roles
INSERT INTO roles (name) VALUES
('admin'),
('staff');

-- 2. users
INSERT INTO users (role_id, username, password_hash, is_active) VALUES
(1, 'admin', 'hashed_admin_123', TRUE),
(2, 'kasir1', 'hashed_kasir_123', TRUE);

-- 3. customers
INSERT INTO customers (name, phone, is_active) VALUES
('Budi Santoso', '081234567890', TRUE),
('Siti Aminah', '082345678901', TRUE);

-- 4. ps_types
INSERT INTO ps_types (name, price_per_hour) VALUES
('PS4', 10000.00),
('PS5', 15000.00);

-- 5. stations
INSERT INTO stations (code, ps_type_id, status, tv_info, notes) VALUES
('PS4-01', 1, 'active', 'LG 43 inch', 'Kondisi baik'),
('PS5-01', 2, 'active', 'Samsung 55 inch 4K', 'Include 2 stik DualSense');

-- 6. reservations
INSERT INTO reservations (customer_id, status, estimated_total, dp_required, dp_deadline, created_by) VALUES
(1, 'confirmed', 30000.00, 10000.00, '2026-12-20 12:00:00', 2);

-- 7. reservation_details
INSERT INTO reservation_details (reservation_id, station_id, start_time, end_time, duration_hours) VALUES
(1, 2, '2026-12-20 14:00:00', '2026-12-20 16:00:00', 2);

-- 8. rentals
INSERT INTO rentals (reservation_id, customer_id, status, total_amount, created_by) VALUES
(NULL, 1, 'finished', 20000.00, 2),
(1, 1, 'ongoing', 30000.00, 2);

-- 9. rental_details
INSERT INTO rental_details (rental_id, station_id, planned_start, planned_end, actual_start, actual_end, duration_hours, price_per_hour, subtotal) VALUES
(1, 1, '2026-12-19 10:00:00', '2026-12-19 12:00:00', '2026-12-19 10:00:00', '2026-12-19 12:00:00', 2, 10000.00, 20000.00),
(2, 2, '2026-12-20 14:00:00', '2026-12-20 16:00:00', '2026-12-20 14:00:00', NULL, 2, 15000.00, 30000.00);

-- 10. products
INSERT INTO products (name, category, price, is_active) VALUES
('Indomie Goreng', 'makanan', 10000.00, TRUE),
('Es Teh Manis', 'minuman', 5000.00, TRUE);

-- 11. rental_charges
INSERT INTO rental_charges (rental_id, type, description, amount, product_id, quantity, unit_price, status, created_by) VALUES
(1, 'fnb', 'Indomie Goreng', 10000.00, 1, 1, 10000.00, 'valid', 2);

-- 12. payments
INSERT INTO payments (reservation_id, rental_id, type, method, amount, status, paid_at, received_by, reference_no) VALUES
(1, NULL, 'dp', 'qris', 10000.00, 'valid', '2026-12-20 11:00:00', 2, 'REF-DP-001'),
(NULL, 1, 'final', 'cash', 20000.00, 'valid', '2026-12-19 12:05:00', 2, 'REF-PAY-001');

-- 13. maintenance
INSERT INTO maintenance (station_id, component, description, status, handled_by) VALUES
(1, 'controller', 'Tombol R2 agak keras', 'reported', 1);

-- 14. status_history
INSERT INTO status_history (old_status, new_status, changed_by, reservation_id, rental_id, station_id) VALUES
(NULL, 'ongoing', 2, 1, 2, 2);
