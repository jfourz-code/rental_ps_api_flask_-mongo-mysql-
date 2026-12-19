USE rental_ps_db;

INSERT INTO customers (name, phone, is_active) VALUES
('Budi Santoso', '081234567890', TRUE),
('Siti Aminah', '082345678901', TRUE);

INSERT INTO stations (name, ps_type, price_per_hour, status) VALUES
('PS-01', 'PS4', 10000, 'available'),
('PS-02', 'PS5', 15000, 'available');

INSERT INTO reservations (customer_id, station_id, reservation_time, status) VALUES
(1, 1, '2026-12-20 14:00:00', 'confirmed'),
(2, 2, '2026-12-20 16:00:00', 'pending');

INSERT INTO rentals (customer_id, station_id, start_time, end_time, total_amount, status) VALUES
(1, 1, '2026-12-19 10:00:00', '2026-12-19 12:00:00', 20000, 'finished'),
(2, 2, '2026-12-19 13:00:00', NULL, 0, 'ongoing');

INSERT INTO payments (rental_id, amount, method, status, paid_at) VALUES
(1, 20000, 'qris', 'paid', '2026-12-19 12:05:00');
