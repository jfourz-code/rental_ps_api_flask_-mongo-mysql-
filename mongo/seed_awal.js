use("rental_ps_db");

db.customers.insertMany([
  { id: 1, name: "Budi Santoso", phone: "081234567890", is_active: true },
  { id: 2, name: "Siti Aminah", phone: "082345678901", is_active: true },
]);

db.stations.insertMany([
  {
    id: 1,
    name: "PS-01",
    ps_type: "PS4",
    price_per_hour: 10000,
    status: "available",
  },
  {
    id: 2,
    name: "PS-02",
    ps_type: "PS5",
    price_per_hour: 15000,
    status: "available",
  },
]);

db.reservations.insertMany([
  {
    id: 1,
    customer_id: 1,
    station_id: 1,
    reservation_time: "2026-12-20 14:00:00",
    status: "confirmed",
  },
  {
    id: 2,
    customer_id: 2,
    station_id: 2,
    reservation_time: "2026-12-20 16:00:00",
    status: "pending",
  },
]);

db.rentals.insertMany([
  {
    id: 1,
    customer_id: 1,
    station_id: 1,
    start_time: "2026-12-19 10:00:00",
    end_time: "2026-12-19 12:00:00",
    total_amount: 20000,
    status: "finished",
  },
  {
    id: 2,
    customer_id: 2,
    station_id: 2,
    start_time: "2026-12-19 13:00:00",
    end_time: null,
    total_amount: 0,
    status: "ongoing",
  },
]);

db.payments.insertMany([
  {
    id: 1,
    rental_id: 1,
    amount: 20000,
    method: "qris",
    status: "paid",
    paid_at: "2026-12-19 12:05:00",
  },
]);
