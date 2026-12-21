-- Data awal (contoh), 44 baris. Jalankan SEKALI setelah rental_ps_db_full.sql.
-- Waktu dalam WITA. Password semua user: rahasia123 (hanya untuk tes).
USE rental_ps_db;
SET time_zone = '+08:00';
START TRANSACTION;

INSERT INTO roles (id, name) VALUES
  (1, 'admin'),
  (2, 'kasir');

INSERT INTO users (id, role_id, username, password_hash, is_active) VALUES
  (1, 1, 'admin', '$2b$10$M3124di7J2HFWy8gChBEN.OF/R.UpGxORAEywBvQK6WDajQzkafFq', TRUE),
  (2, 2, 'kasir1', '$2b$10$M3124di7J2HFWy8gChBEN.OF/R.UpGxORAEywBvQK6WDajQzkafFq', TRUE),
  (3, 2, 'kasir2', '$2b$10$M3124di7J2HFWy8gChBEN.OF/R.UpGxORAEywBvQK6WDajQzkafFq', TRUE);

INSERT INTO customers (id, name, phone, is_active, created_at) VALUES
  (1, 'Budi', '081200000001', TRUE, '2026-12-15 10:00:00'),
  (2, 'Andi', '081200000002', TRUE, '2026-12-16 11:00:00'),
  (3, 'Sari', '081200000003', TRUE, '2026-12-18 15:00:00'),
  (4, 'Dimas', NULL, TRUE, '2026-12-20 09:50:00');

INSERT INTO ps_types (id, name, price_per_hour) VALUES
  (1, 'PS3', 5000),
  (2, 'PS4', 8000),
  (3, 'PS5', 12000);

INSERT INTO stations (id, code, ps_type_id, status, tv_info, notes) VALUES
  (1, 'PS3-01', 1, 'active', 'LED 32 inch', NULL),
  (2, 'PS4-01', 2, 'active', 'LED 43 inch', NULL),
  (3, 'PS5-01', 3, 'active', 'LED 50 inch', NULL),
  (4, 'PS5-02', 3, 'maintenance', 'LED 50 inch', 'Stik rusak');

INSERT INTO reservations (id, customer_id, status, estimated_total, dp_required, dp_deadline, created_by, created_at, updated_at) VALUES
  (1, 1, 'confirmed', 24000, 10000, '2026-12-22 18:00:00', 2, '2026-12-21 09:00:00', '2026-12-21 09:10:00'),
  (2, 2, 'completed', 16000, 5000, '2026-12-18 18:00:00', 2, '2026-12-18 10:00:00', '2026-12-19 14:00:00'),
  (3, 3, 'cancelled', 5000, 2000, '2026-12-19 18:00:00', 3, '2026-12-19 09:00:00', '2026-12-20 10:00:00');

INSERT INTO reservation_details (id, reservation_id, station_id, start_time, end_time, duration_hours) VALUES
  (1, 1, 3, '2026-12-26 13:00:00', '2026-12-26 15:00:00', 2),
  (2, 2, 2, '2026-12-19 14:00:00', '2026-12-19 16:00:00', 2),
  (3, 3, 1, '2026-12-20 19:00:00', '2026-12-20 20:00:00', 1);

INSERT INTO rentals (id, reservation_id, customer_id, status, total_amount, created_by, created_at, updated_at) VALUES
  (1, 2, 2, 'completed', 34000, 2, '2026-12-19 14:00:00', '2026-12-19 17:00:00'),
  (2, NULL, 4, 'completed', 49000, 3, '2026-12-20 10:00:00', '2026-12-20 12:00:00'),
  (3, NULL, NULL, 'ongoing', 10000, 2, '2026-12-21 16:00:00', '2026-12-21 16:00:00');

INSERT INTO rental_details (id, rental_id, station_id, planned_start, planned_end, actual_start, actual_end, duration_hours, price_per_hour, subtotal) VALUES
  (1, 1, 2, '2026-12-19 14:00:00', '2026-12-19 16:00:00', '2026-12-19 14:00:00', '2026-12-19 16:00:00', 2, 8000, 16000),
  (2, 1, 2, '2026-12-19 16:00:00', '2026-12-19 17:00:00', '2026-12-19 16:00:00', '2026-12-19 17:00:00', 1, 8000, 8000),
  (3, 2, 4, '2026-12-20 10:00:00', '2026-12-20 12:00:00', '2026-12-20 10:00:00', '2026-12-20 12:00:00', 2, 12000, 24000),
  (4, 3, 1, '2026-12-21 16:00:00', '2026-12-21 18:00:00', '2026-12-21 16:00:00', NULL, 2, 5000, 10000);

INSERT INTO products (id, name, category, price, is_active) VALUES
  (1, 'Es Teh', 'minuman', 5000, TRUE),
  (2, 'Kopi', 'minuman', 6000, TRUE),
  (3, 'Mie Goreng', 'makanan', 10000, TRUE);

INSERT INTO rental_charges (id, rental_id, type, description, amount, product_id, quantity, unit_price, status, void_reason, voided_by, voided_at, created_by, created_at) VALUES
  (1, 1, 'product', NULL, 10000, 1, 2, 5000, 'valid', NULL, NULL, NULL, 2, '2026-12-19 15:00:00'),
  (2, 2, 'damage', 'Analog stik patah', 25000, NULL, 1, 25000, 'valid', NULL, NULL, NULL, 3, '2026-12-20 12:00:00'),
  (3, 3, 'product', NULL, 10000, 3, 1, 10000, 'void', 'Salah input', 1, '2026-12-21 16:20:00', 2, '2026-12-21 16:15:00');

INSERT INTO payments (id, reservation_id, rental_id, type, method, amount, status, void_reason, paid_at, received_by, reference_no, voided_by, voided_at) VALUES
  (1, 1, NULL, 'dp', 'qris', 10000, 'valid', NULL, '2026-12-21 09:10:00', 2, NULL, NULL, NULL),
  (2, 2, NULL, 'dp', 'cash', 5000, 'valid', NULL, '2026-12-18 10:05:00', 2, NULL, NULL, NULL),
  (3, 3, NULL, 'dp', 'transfer', 2000, 'valid', NULL, '2026-12-19 09:05:00', 3, NULL, NULL, NULL),
  (4, 3, NULL, 'refund', 'cash', 2000, 'valid', NULL, '2026-12-20 10:00:00', 3, NULL, NULL, NULL),
  (5, NULL, 1, 'pelunasan', 'cash', 29000, 'valid', NULL, '2026-12-19 17:00:00', 2, NULL, NULL, NULL),
  (6, NULL, 2, 'pelunasan', 'qris', 49000, 'valid', NULL, '2026-12-20 12:05:00', 3, NULL, NULL, NULL);

INSERT INTO maintenance (id, station_id, component, description, status, reported_at, resolved_at, cost, handled_by) VALUES
  (1, 4, 'stik', 'Analog kiri patah', 'in_progress', '2026-12-20 12:10:00', NULL, NULL, 1);

INSERT INTO status_history (id, old_status, new_status, changed_by, changed_at, reservation_id, rental_id, station_id) VALUES
  (1, 'confirmed', 'cancelled', 3, '2026-12-20 10:00:00', 3, NULL, NULL),
  (2, 'active', 'maintenance', 1, '2026-12-20 12:10:00', NULL, NULL, 4);

COMMIT;
