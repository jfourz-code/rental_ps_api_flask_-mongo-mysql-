use("rental_ps_db");

// 1. roles
db.roles.insertMany([
  { id: 1, name: "admin" },
  { id: 2, name: "staff" },
]);

// 2. users
db.users.insertMany([
  {
    id: 1,
    role_id: 1,
    username: "admin",
    password_hash: "hashed_admin_123",
    is_active: true,
  },
  {
    id: 2,
    role_id: 2,
    username: "kasir1",
    password_hash: "hashed_kasir_123",
    is_active: true,
  },
]);

// 3. customers
db.customers.insertMany([
  {
    id: 1,
    name: "Budi Santoso",
    phone: "081234567890",
    is_active: true,
    created_at: new Date("2026-12-19T10:00:00Z"),
  },
  {
    id: 2,
    name: "Siti Aminah",
    phone: "082345678901",
    is_active: true,
    created_at: new Date("2026-12-19T10:05:00Z"),
  },
]);

// 4. ps_types
db.ps_types.insertMany([
  { id: 1, name: "PS4", price_per_hour: 10000.0 },
  { id: 2, name: "PS5", price_per_hour: 15000.0 },
]);

// 5. stations
db.stations.insertMany([
  {
    id: 1,
    code: "PS4-01",
    ps_type_id: 1,
    status: "active",
    tv_info: "LG 43 inch",
    notes: "Kondisi baik",
  },
  {
    id: 2,
    code: "PS5-01",
    ps_type_id: 2,
    status: "active",
    tv_info: "Samsung 55 inch 4K",
    notes: "Include 2 stik DualSense",
  },
]);

// 6. reservations
db.reservations.insertMany([
  {
    id: 1,
    customer_id: 1,
    status: "confirmed",
    estimated_total: 30000.0,
    dp_required: 10000.0,
    dp_deadline: new Date("2026-12-20T12:00:00Z"),
    created_by: 2,
    created_at: new Date("2026-12-19T11:00:00Z"),
    updated_at: new Date("2026-12-19T11:00:00Z"),
  },
]);

// 7. reservation_details
db.reservation_details.insertMany([
  {
    id: 1,
    reservation_id: 1,
    station_id: 2,
    start_time: new Date("2026-12-20T14:00:00Z"),
    end_time: new Date("2026-12-20T16:00:00Z"),
    duration_hours: 2,
  },
]);

// 8. rentals
db.rentals.insertMany([
  {
    id: 1,
    reservation_id: null,
    customer_id: 1,
    status: "finished",
    total_amount: 20000.0,
    created_by: 2,
    created_at: new Date("2026-12-19T10:00:00Z"),
    updated_at: new Date("2026-12-19T12:00:00Z"),
  },
  {
    id: 2,
    reservation_id: 1,
    customer_id: 1,
    status: "ongoing",
    total_amount: 30000.0,
    created_by: 2,
    created_at: new Date("2026-12-20T14:00:00Z"),
    updated_at: new Date("2026-12-20T14:00:00Z"),
  },
]);

// 9. rental_details
db.rental_details.insertMany([
  {
    id: 1,
    rental_id: 1,
    station_id: 1,
    planned_start: new Date("2026-12-19T10:00:00Z"),
    planned_end: new Date("2026-12-19T12:00:00Z"),
    actual_start: new Date("2026-12-19T10:00:00Z"),
    actual_end: new Date("2026-12-19T12:00:00Z"),
    duration_hours: 2,
    price_per_hour: 10000.0,
    subtotal: 20000.0,
  },
  {
    id: 2,
    rental_id: 2,
    station_id: 2,
    planned_start: new Date("2026-12-20T14:00:00Z"),
    planned_end: new Date("2026-12-20T16:00:00Z"),
    actual_start: new Date("2026-12-20T14:00:00Z"),
    actual_end: null,
    duration_hours: 2,
    price_per_hour: 15000.0,
    subtotal: 30000.0,
  },
]);

// 10. products
db.products.insertMany([
  {
    id: 1,
    name: "Indomie Goreng",
    category: "makanan",
    price: 10000.0,
    is_active: true,
  },
  {
    id: 2,
    name: "Es Teh Manis",
    category: "minuman",
    price: 5000.0,
    is_active: true,
  },
]);

// 11. rental_charges
db.rental_charges.insertMany([
  {
    id: 1,
    rental_id: 1,
    type: "fnb",
    description: "Indomie Goreng",
    amount: 10000.0,
    product_id: 1,
    quantity: 1,
    unit_price: 10000.0,
    status: "valid",
    void_reason: null,
    voided_by: null,
    voided_at: null,
    created_by: 2,
    created_at: new Date("2026-12-19T10:30:00Z"),
  },
]);

// 12. payments
db.payments.insertMany([
  {
    id: 1,
    reservation_id: 1,
    rental_id: null,
    type: "dp",
    method: "qris",
    amount: 10000.0,
    status: "valid",
    void_reason: null,
    paid_at: new Date("2026-12-20T11:00:00Z"),
    received_by: 2,
    reference_no: "REF-DP-001",
    voided_by: null,
    voided_at: null,
  },
  {
    id: 2,
    reservation_id: null,
    rental_id: 1,
    type: "final",
    method: "cash",
    amount: 20000.0,
    status: "valid",
    void_reason: null,
    paid_at: new Date("2026-12-19T12:05:00Z"),
    received_by: 2,
    reference_no: "REF-PAY-001",
    voided_by: null,
    voided_at: null,
  },
]);

// 13. maintenance
db.maintenance.insertMany([
  {
    id: 1,
    station_id: 1,
    component: "controller",
    description: "Tombol R2 agak keras",
    status: "reported",
    reported_at: new Date("2026-12-19T09:00:00Z"),
    resolved_at: null,
    cost: null,
    handled_by: 1,
  },
]);

// 14. status_history
db.status_history.insertMany([
  {
    id: 1,
    old_status: null,
    new_status: "ongoing",
    changed_by: 2,
    changed_at: new Date("2026-12-20T14:00:00Z"),
    reservation_id: 1,
    rental_id: 2,
    station_id: 2,
  },
]);

print("Seed MongoDB 14 collection selesai!");
