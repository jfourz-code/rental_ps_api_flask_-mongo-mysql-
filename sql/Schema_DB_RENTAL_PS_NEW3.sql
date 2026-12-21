-- rental_ps_db : schema lengkap (MySQL 8.0.16+), gabungan v2 + CHECK + index
-- PERINGATAN: database rental_ps_db yang sudah ada akan DIHAPUS lalu dibuat ulang.

DROP DATABASE IF EXISTS rental_ps_db;
CREATE DATABASE rental_ps_db CHARACTER SET utf8mb4 COLLATE utf8mb4_0900_ai_ci;
USE rental_ps_db;

CREATE TABLE `roles` (
  `id` INT NOT NULL AUTO_INCREMENT,
  `name` VARCHAR(100) NOT NULL UNIQUE,
  PRIMARY KEY (`id`)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_0900_ai_ci;

CREATE TABLE `users` (
  `id` INT NOT NULL AUTO_INCREMENT,
  `role_id` INT NOT NULL,
  `username` VARCHAR(50) NOT NULL UNIQUE,
  `password_hash` VARCHAR(255) NOT NULL,
  `is_active` BOOLEAN NOT NULL DEFAULT true,
  PRIMARY KEY (`id`),
  KEY `fk_users_role_id` (`role_id`),
  CONSTRAINT `fk_users_role_id` FOREIGN KEY (`role_id`) REFERENCES `roles` (`id`) ON DELETE RESTRICT
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_0900_ai_ci;

CREATE TABLE `customers` (
  `id` INT NOT NULL AUTO_INCREMENT,
  `name` VARCHAR(100) NOT NULL,
  `phone` VARCHAR(20) UNIQUE,
  `is_active` BOOLEAN NOT NULL DEFAULT true,
  `created_at` TIMESTAMP NOT NULL DEFAULT CURRENT_TIMESTAMP,
  PRIMARY KEY (`id`)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_0900_ai_ci;

CREATE TABLE `ps_types` (
  `id` INT NOT NULL AUTO_INCREMENT,
  `name` VARCHAR(20) NOT NULL UNIQUE,
  `price_per_hour` DECIMAL(12,2) NOT NULL,
  PRIMARY KEY (`id`),
  CONSTRAINT `chk_ps_types_price` CHECK (`price_per_hour` >= 0)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_0900_ai_ci;

CREATE TABLE `stations` (
  `id` INT NOT NULL AUTO_INCREMENT,
  `code` VARCHAR(20) NOT NULL UNIQUE,
  `ps_type_id` INT NOT NULL,
  `status` VARCHAR(20) NOT NULL DEFAULT 'active',
  `tv_info` VARCHAR(100),
  `notes` TEXT,
  PRIMARY KEY (`id`),
  KEY `fk_stations_ps_type_id` (`ps_type_id`),
  CONSTRAINT `fk_stations_ps_type_id` FOREIGN KEY (`ps_type_id`) REFERENCES `ps_types` (`id`) ON DELETE RESTRICT,
  CONSTRAINT `chk_stations_status` CHECK (`status` IN ('active','maintenance','inactive'))
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_0900_ai_ci;

CREATE TABLE `reservations` (
  `id` INT NOT NULL AUTO_INCREMENT,
  `customer_id` INT NOT NULL,
  `status` VARCHAR(20) NOT NULL DEFAULT 'waiting_dp',
  `estimated_total` DECIMAL(12,2) NOT NULL,
  `dp_required` DECIMAL(12,2) NOT NULL,
  `dp_deadline` TIMESTAMP NOT NULL,
  `created_by` INT NOT NULL,
  `created_at` TIMESTAMP NOT NULL DEFAULT CURRENT_TIMESTAMP,
  `updated_at` TIMESTAMP NOT NULL DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP,
  PRIMARY KEY (`id`),
  KEY `fk_reservations_customer_id` (`customer_id`),
  KEY `fk_reservations_created_by` (`created_by`),
  KEY `idx_reservations_status_deadline` (`status`, `dp_deadline`),
  CONSTRAINT `fk_reservations_customer_id` FOREIGN KEY (`customer_id`) REFERENCES `customers` (`id`) ON DELETE RESTRICT,
  CONSTRAINT `fk_reservations_created_by` FOREIGN KEY (`created_by`) REFERENCES `users` (`id`) ON DELETE RESTRICT,
  CONSTRAINT `chk_reservations_status` CHECK (`status` IN ('waiting_dp','confirmed','cancelled','completed')),
  CONSTRAINT `chk_reservations_amount` CHECK (`estimated_total` >= 0 AND `dp_required` >= 0)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_0900_ai_ci;

CREATE TABLE `reservation_details` (
  `id` INT NOT NULL AUTO_INCREMENT,
  `reservation_id` INT NOT NULL,
  `station_id` INT NOT NULL,
  `start_time` TIMESTAMP NOT NULL,
  `end_time` TIMESTAMP NOT NULL,
  `duration_hours` INT NOT NULL,
  PRIMARY KEY (`id`),
  KEY `fk_reservation_details_reservation_id` (`reservation_id`),
  KEY `fk_reservation_details_station_id` (`station_id`),
  KEY `idx_reservation_details_jadwal` (`station_id`, `start_time`, `end_time`),
  CONSTRAINT `fk_reservation_details_reservation_id` FOREIGN KEY (`reservation_id`) REFERENCES `reservations` (`id`) ON DELETE CASCADE,
  CONSTRAINT `fk_reservation_details_station_id` FOREIGN KEY (`station_id`) REFERENCES `stations` (`id`) ON DELETE RESTRICT,
  CONSTRAINT `chk_reservation_details_time` CHECK (`end_time` > `start_time`),
  CONSTRAINT `chk_reservation_details_duration` CHECK (`duration_hours` > 0)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_0900_ai_ci;

CREATE TABLE `rentals` (
  `id` INT NOT NULL AUTO_INCREMENT,
  `reservation_id` INT UNIQUE,
  `customer_id` INT,
  `status` VARCHAR(20) NOT NULL DEFAULT 'ongoing',
  `total_amount` DECIMAL(12,2) NOT NULL DEFAULT 0,
  `created_by` INT NOT NULL,
  `created_at` TIMESTAMP NOT NULL DEFAULT CURRENT_TIMESTAMP,
  `updated_at` TIMESTAMP NOT NULL DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP,
  PRIMARY KEY (`id`),
  KEY `fk_rentals_customer_id` (`customer_id`),
  KEY `fk_rentals_created_by` (`created_by`),
  CONSTRAINT `fk_rentals_reservation_id` FOREIGN KEY (`reservation_id`) REFERENCES `reservations` (`id`) ON DELETE RESTRICT,
  CONSTRAINT `fk_rentals_customer_id` FOREIGN KEY (`customer_id`) REFERENCES `customers` (`id`) ON DELETE RESTRICT,
  CONSTRAINT `fk_rentals_created_by` FOREIGN KEY (`created_by`) REFERENCES `users` (`id`) ON DELETE RESTRICT,
  CONSTRAINT `chk_rentals_status` CHECK (`status` IN ('ongoing','completed','cancelled')),
  CONSTRAINT `chk_rentals_total` CHECK (`total_amount` >= 0)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_0900_ai_ci;

CREATE TABLE `rental_details` (
  `id` INT NOT NULL AUTO_INCREMENT,
  `rental_id` INT NOT NULL,
  `station_id` INT NOT NULL,
  `planned_start` TIMESTAMP NOT NULL,
  `planned_end` TIMESTAMP NOT NULL,
  `actual_start` TIMESTAMP NULL,
  `actual_end` TIMESTAMP NULL,
  `duration_hours` INT NOT NULL,
  `price_per_hour` DECIMAL(12,2) NOT NULL,
  `subtotal` DECIMAL(12,2) NOT NULL,
  PRIMARY KEY (`id`),
  KEY `fk_rental_details_rental_id` (`rental_id`),
  KEY `fk_rental_details_station_id` (`station_id`),
  KEY `idx_rental_details_jadwal` (`station_id`, `planned_start`, `planned_end`),
  CONSTRAINT `fk_rental_details_rental_id` FOREIGN KEY (`rental_id`) REFERENCES `rentals` (`id`) ON DELETE CASCADE,
  CONSTRAINT `fk_rental_details_station_id` FOREIGN KEY (`station_id`) REFERENCES `stations` (`id`) ON DELETE RESTRICT,
  CONSTRAINT `chk_rental_details_planned` CHECK (`planned_end` > `planned_start`),
  CONSTRAINT `chk_rental_details_actual` CHECK (`actual_end` IS NULL OR (`actual_start` IS NOT NULL AND `actual_end` > `actual_start`)),
  CONSTRAINT `chk_rental_details_numbers` CHECK (`duration_hours` > 0 AND `price_per_hour` >= 0 AND `subtotal` >= 0)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_0900_ai_ci;

CREATE TABLE `products` (
  `id` INT NOT NULL AUTO_INCREMENT,
  `name` VARCHAR(100) NOT NULL UNIQUE,
  `category` VARCHAR(50) NOT NULL,
  `price` DECIMAL(12,2) NOT NULL,
  `is_active` BOOLEAN NOT NULL DEFAULT true,
  PRIMARY KEY (`id`),
  CONSTRAINT `chk_products_price` CHECK (`price` >= 0)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_0900_ai_ci;

CREATE TABLE `rental_charges` (
  `id` INT NOT NULL AUTO_INCREMENT,
  `rental_id` INT NOT NULL,
  `type` VARCHAR(30) NOT NULL,
  `description` VARCHAR(255),
  `amount` DECIMAL(12,2) NOT NULL,
  `product_id` INT,
  `quantity` INT NOT NULL DEFAULT 1,
  `unit_price` DECIMAL(12,2) NOT NULL,
  `status` VARCHAR(10) NOT NULL DEFAULT 'valid',
  `void_reason` VARCHAR(255),
  `voided_by` INT,
  `voided_at` TIMESTAMP NULL,
  `created_by` INT NOT NULL,
  `created_at` TIMESTAMP NOT NULL DEFAULT CURRENT_TIMESTAMP,
  PRIMARY KEY (`id`),
  KEY `fk_rental_charges_rental_id` (`rental_id`),
  KEY `fk_rental_charges_product_id` (`product_id`),
  KEY `fk_rental_charges_created_by` (`created_by`),
  KEY `fk_rental_charges_voided_by` (`voided_by`),
  CONSTRAINT `fk_rental_charges_rental_id` FOREIGN KEY (`rental_id`) REFERENCES `rentals` (`id`) ON DELETE CASCADE,
  CONSTRAINT `fk_rental_charges_product_id` FOREIGN KEY (`product_id`) REFERENCES `products` (`id`) ON DELETE RESTRICT,
  CONSTRAINT `fk_rental_charges_created_by` FOREIGN KEY (`created_by`) REFERENCES `users` (`id`) ON DELETE RESTRICT,
  CONSTRAINT `fk_rental_charges_voided_by` FOREIGN KEY (`voided_by`) REFERENCES `users` (`id`) ON DELETE RESTRICT,
  CONSTRAINT `chk_rental_charges_status` CHECK (`status` IN ('valid','void')),
  CONSTRAINT `chk_rental_charges_type` CHECK (`type` IN ('product','damage','other')),
  CONSTRAINT `chk_rental_charges_product` CHECK (`type` <> 'product' OR `product_id` IS NOT NULL),
  CONSTRAINT `chk_rental_charges_other` CHECK (`type` <> 'other' OR TRIM(COALESCE(`description`,'')) <> ''),
  CONSTRAINT `chk_rental_charges_numbers` CHECK (`quantity` > 0 AND `unit_price` >= 0 AND `amount` >= 0),
  CONSTRAINT `chk_rental_charges_void` CHECK (`status` <> 'void' OR (`voided_by` IS NOT NULL AND `voided_at` IS NOT NULL AND TRIM(COALESCE(`void_reason`,'')) <> ''))
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_0900_ai_ci;

CREATE TABLE `payments` (
  `id` INT NOT NULL AUTO_INCREMENT,
  `reservation_id` INT,
  `rental_id` INT,
  `type` VARCHAR(20) NOT NULL,
  `method` VARCHAR(20) NOT NULL,
  `amount` DECIMAL(12,2) NOT NULL,
  `status` VARCHAR(10) NOT NULL DEFAULT 'valid',
  `void_reason` VARCHAR(255),
  `paid_at` TIMESTAMP NOT NULL DEFAULT CURRENT_TIMESTAMP,
  `received_by` INT NOT NULL,
  `reference_no` VARCHAR(50),
  `voided_by` INT,
  `voided_at` TIMESTAMP NULL,
  PRIMARY KEY (`id`),
  KEY `fk_payments_reservation_id` (`reservation_id`),
  KEY `fk_payments_rental_id` (`rental_id`),
  KEY `fk_payments_received_by` (`received_by`),
  KEY `fk_payments_voided_by` (`voided_by`),
  CONSTRAINT `fk_payments_reservation_id` FOREIGN KEY (`reservation_id`) REFERENCES `reservations` (`id`) ON DELETE RESTRICT,
  CONSTRAINT `fk_payments_rental_id` FOREIGN KEY (`rental_id`) REFERENCES `rentals` (`id`) ON DELETE RESTRICT,
  CONSTRAINT `fk_payments_received_by` FOREIGN KEY (`received_by`) REFERENCES `users` (`id`) ON DELETE RESTRICT,
  CONSTRAINT `fk_payments_voided_by` FOREIGN KEY (`voided_by`) REFERENCES `users` (`id`) ON DELETE RESTRICT,
  CONSTRAINT `chk_payments_status` CHECK (`status` IN ('valid','void')),
  CONSTRAINT `chk_payments_amount` CHECK (`amount` > 0),
  CONSTRAINT `chk_payments_target` CHECK ((`reservation_id` IS NULL) <> (`rental_id` IS NULL)),
  CONSTRAINT `chk_payments_type` CHECK (`type` IN ('dp','pelunasan','refund')),
  CONSTRAINT `chk_payments_method` CHECK (`method` IN ('cash','qris','transfer')),
  CONSTRAINT `chk_payments_void` CHECK (`status` <> 'void' OR (`voided_by` IS NOT NULL AND `voided_at` IS NOT NULL AND TRIM(COALESCE(`void_reason`,'')) <> ''))
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_0900_ai_ci;

CREATE TABLE `maintenance` (
  `id` INT NOT NULL AUTO_INCREMENT,
  `station_id` INT NOT NULL,
  `component` VARCHAR(20) NOT NULL,
  `description` TEXT NOT NULL,
  `status` VARCHAR(20) NOT NULL DEFAULT 'reported',
  `reported_at` TIMESTAMP NOT NULL DEFAULT CURRENT_TIMESTAMP,
  `resolved_at` TIMESTAMP NULL,
  `cost` DECIMAL(12,2),
  `handled_by` INT,
  PRIMARY KEY (`id`),
  KEY `fk_maintenance_station_id` (`station_id`),
  KEY `fk_maintenance_handled_by` (`handled_by`),
  CONSTRAINT `fk_maintenance_station_id` FOREIGN KEY (`station_id`) REFERENCES `stations` (`id`) ON DELETE RESTRICT,
  CONSTRAINT `fk_maintenance_handled_by` FOREIGN KEY (`handled_by`) REFERENCES `users` (`id`) ON DELETE RESTRICT,
  CONSTRAINT `chk_maintenance_status` CHECK (`status` IN ('reported','in_progress','resolved')),
  CONSTRAINT `chk_maintenance_time` CHECK (`resolved_at` IS NULL OR `resolved_at` >= `reported_at`),
  CONSTRAINT `chk_maintenance_cost` CHECK (`cost` IS NULL OR `cost` >= 0)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_0900_ai_ci;

CREATE TABLE `status_history` (
  `id` INT NOT NULL AUTO_INCREMENT,
  `old_status` VARCHAR(20),
  `new_status` VARCHAR(20) NOT NULL,
  `changed_by` INT NOT NULL,
  `changed_at` TIMESTAMP NOT NULL DEFAULT CURRENT_TIMESTAMP,
  `reservation_id` INT,
  `rental_id` INT,
  `station_id` INT,
  PRIMARY KEY (`id`),
  KEY `fk_status_history_changed_by` (`changed_by`),
  KEY `fk_status_history_reservation_id` (`reservation_id`),
  KEY `fk_status_history_station_id` (`station_id`),
  KEY `fk_status_history_rental_id` (`rental_id`),
  CONSTRAINT `fk_status_history_changed_by` FOREIGN KEY (`changed_by`) REFERENCES `users` (`id`) ON DELETE RESTRICT,
  CONSTRAINT `fk_status_history_reservation_id` FOREIGN KEY (`reservation_id`) REFERENCES `reservations` (`id`) ON DELETE RESTRICT,
  CONSTRAINT `fk_status_history_station_id` FOREIGN KEY (`station_id`) REFERENCES `stations` (`id`) ON DELETE RESTRICT,
  CONSTRAINT `fk_status_history_rental_id` FOREIGN KEY (`rental_id`) REFERENCES `rentals` (`id`) ON DELETE RESTRICT,
  CONSTRAINT `chk_status_history_target` CHECK ((`reservation_id` IS NOT NULL) + (`rental_id` IS NOT NULL) + (`station_id` IS NOT NULL) = 1)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_0900_ai_ci;
