// Data awal (contoh), 44 data. Jalankan SEKALI setelah rental_ps_db_mongo.js
// Waktu WITA. Password semua user: rahasia123 (hanya untuk tes).
const d = db.getSiblingDB('rental_ps_db');

d.roles.insertMany([
  { _id: 1, name: 'admin' },
  { _id: 2, name: 'kasir' }
]);
d.counters.insertOne({ _id: 'roles', seq: 2 });

d.users.insertMany([
  { _id: 1, role_id: 1, username: 'admin', password_hash: '$2b$10$M3124di7J2HFWy8gChBEN.OF/R.UpGxORAEywBvQK6WDajQzkafFq', is_active: true },
  { _id: 2, role_id: 2, username: 'kasir1', password_hash: '$2b$10$M3124di7J2HFWy8gChBEN.OF/R.UpGxORAEywBvQK6WDajQzkafFq', is_active: true },
  { _id: 3, role_id: 2, username: 'kasir2', password_hash: '$2b$10$M3124di7J2HFWy8gChBEN.OF/R.UpGxORAEywBvQK6WDajQzkafFq', is_active: true }
]);
d.counters.insertOne({ _id: 'users', seq: 3 });

d.customers.insertMany([
  { _id: 1, name: 'Budi', phone: '081200000001', is_active: true, created_at: ISODate('2026-12-15T10:00:00+08:00') },
  { _id: 2, name: 'Andi', phone: '081200000002', is_active: true, created_at: ISODate('2026-12-16T11:00:00+08:00') },
  { _id: 3, name: 'Sari', phone: '081200000003', is_active: true, created_at: ISODate('2026-12-18T15:00:00+08:00') },
  { _id: 4, name: 'Dimas', phone: null, is_active: true, created_at: ISODate('2026-12-20T09:50:00+08:00') }
]);
d.counters.insertOne({ _id: 'customers', seq: 4 });

d.ps_types.insertMany([
  { _id: 1, name: 'PS3', price_per_hour: NumberDecimal('5000') },
  { _id: 2, name: 'PS4', price_per_hour: NumberDecimal('8000') },
  { _id: 3, name: 'PS5', price_per_hour: NumberDecimal('12000') }
]);
d.counters.insertOne({ _id: 'ps_types', seq: 3 });

d.stations.insertMany([
  { _id: 1, code: 'PS3-01', ps_type_id: 1, status: 'active', tv_info: 'LED 32 inch', notes: null },
  { _id: 2, code: 'PS4-01', ps_type_id: 2, status: 'active', tv_info: 'LED 43 inch', notes: null },
  { _id: 3, code: 'PS5-01', ps_type_id: 3, status: 'active', tv_info: 'LED 50 inch', notes: null },
  { _id: 4, code: 'PS5-02', ps_type_id: 3, status: 'maintenance', tv_info: 'LED 50 inch', notes: 'Stik rusak' }
]);
d.counters.insertOne({ _id: 'stations', seq: 4 });

d.reservations.insertMany([
  { _id: 1, customer_id: 1, status: 'confirmed', estimated_total: NumberDecimal('24000'), dp_required: NumberDecimal('10000'), dp_deadline: ISODate('2026-12-22T18:00:00+08:00'), created_by: 2, created_at: ISODate('2026-12-21T09:00:00+08:00'), updated_at: ISODate('2026-12-21T09:10:00+08:00') },
  { _id: 2, customer_id: 2, status: 'completed', estimated_total: NumberDecimal('16000'), dp_required: NumberDecimal('5000'), dp_deadline: ISODate('2026-12-18T18:00:00+08:00'), created_by: 2, created_at: ISODate('2026-12-18T10:00:00+08:00'), updated_at: ISODate('2026-12-19T14:00:00+08:00') },
  { _id: 3, customer_id: 3, status: 'cancelled', estimated_total: NumberDecimal('5000'), dp_required: NumberDecimal('2000'), dp_deadline: ISODate('2026-12-19T18:00:00+08:00'), created_by: 3, created_at: ISODate('2026-12-19T09:00:00+08:00'), updated_at: ISODate('2026-12-20T10:00:00+08:00') }
]);
d.counters.insertOne({ _id: 'reservations', seq: 3 });

d.reservation_details.insertMany([
  { _id: 1, reservation_id: 1, station_id: 3, start_time: ISODate('2026-12-26T13:00:00+08:00'), end_time: ISODate('2026-12-26T15:00:00+08:00'), duration_hours: 2 },
  { _id: 2, reservation_id: 2, station_id: 2, start_time: ISODate('2026-12-19T14:00:00+08:00'), end_time: ISODate('2026-12-19T16:00:00+08:00'), duration_hours: 2 },
  { _id: 3, reservation_id: 3, station_id: 1, start_time: ISODate('2026-12-20T19:00:00+08:00'), end_time: ISODate('2026-12-20T20:00:00+08:00'), duration_hours: 1 }
]);
d.counters.insertOne({ _id: 'reservation_details', seq: 3 });

d.rentals.insertMany([
  { _id: 1, reservation_id: 2, customer_id: 2, status: 'completed', total_amount: NumberDecimal('34000'), created_by: 2, created_at: ISODate('2026-12-19T14:00:00+08:00'), updated_at: ISODate('2026-12-19T17:00:00+08:00') },
  { _id: 2, reservation_id: null, customer_id: 4, status: 'completed', total_amount: NumberDecimal('49000'), created_by: 3, created_at: ISODate('2026-12-20T10:00:00+08:00'), updated_at: ISODate('2026-12-20T12:00:00+08:00') },
  { _id: 3, reservation_id: null, customer_id: null, status: 'ongoing', total_amount: NumberDecimal('10000'), created_by: 2, created_at: ISODate('2026-12-21T16:00:00+08:00'), updated_at: ISODate('2026-12-21T16:00:00+08:00') }
]);
d.counters.insertOne({ _id: 'rentals', seq: 3 });

d.rental_details.insertMany([
  { _id: 1, rental_id: 1, station_id: 2, planned_start: ISODate('2026-12-19T14:00:00+08:00'), planned_end: ISODate('2026-12-19T16:00:00+08:00'), actual_start: ISODate('2026-12-19T14:00:00+08:00'), actual_end: ISODate('2026-12-19T16:00:00+08:00'), duration_hours: 2, price_per_hour: NumberDecimal('8000'), subtotal: NumberDecimal('16000') },
  { _id: 2, rental_id: 1, station_id: 2, planned_start: ISODate('2026-12-19T16:00:00+08:00'), planned_end: ISODate('2026-12-19T17:00:00+08:00'), actual_start: ISODate('2026-12-19T16:00:00+08:00'), actual_end: ISODate('2026-12-19T17:00:00+08:00'), duration_hours: 1, price_per_hour: NumberDecimal('8000'), subtotal: NumberDecimal('8000') },
  { _id: 3, rental_id: 2, station_id: 4, planned_start: ISODate('2026-12-20T10:00:00+08:00'), planned_end: ISODate('2026-12-20T12:00:00+08:00'), actual_start: ISODate('2026-12-20T10:00:00+08:00'), actual_end: ISODate('2026-12-20T12:00:00+08:00'), duration_hours: 2, price_per_hour: NumberDecimal('12000'), subtotal: NumberDecimal('24000') },
  { _id: 4, rental_id: 3, station_id: 1, planned_start: ISODate('2026-12-21T16:00:00+08:00'), planned_end: ISODate('2026-12-21T18:00:00+08:00'), actual_start: ISODate('2026-12-21T16:00:00+08:00'), actual_end: null, duration_hours: 2, price_per_hour: NumberDecimal('5000'), subtotal: NumberDecimal('10000') }
]);
d.counters.insertOne({ _id: 'rental_details', seq: 4 });

d.products.insertMany([
  { _id: 1, name: 'Es Teh', category: 'minuman', price: NumberDecimal('5000'), is_active: true },
  { _id: 2, name: 'Kopi', category: 'minuman', price: NumberDecimal('6000'), is_active: true },
  { _id: 3, name: 'Mie Goreng', category: 'makanan', price: NumberDecimal('10000'), is_active: true }
]);
d.counters.insertOne({ _id: 'products', seq: 3 });

d.rental_charges.insertMany([
  { _id: 1, rental_id: 1, type: 'product', description: null, amount: NumberDecimal('10000'), product_id: 1, quantity: 2, unit_price: NumberDecimal('5000'), status: 'valid', void_reason: null, voided_by: null, voided_at: null, created_by: 2, created_at: ISODate('2026-12-19T15:00:00+08:00') },
  { _id: 2, rental_id: 2, type: 'damage', description: 'Analog stik patah', amount: NumberDecimal('25000'), product_id: null, quantity: 1, unit_price: NumberDecimal('25000'), status: 'valid', void_reason: null, voided_by: null, voided_at: null, created_by: 3, created_at: ISODate('2026-12-20T12:00:00+08:00') },
  { _id: 3, rental_id: 3, type: 'product', description: null, amount: NumberDecimal('10000'), product_id: 3, quantity: 1, unit_price: NumberDecimal('10000'), status: 'void', void_reason: 'Salah input', voided_by: 1, voided_at: ISODate('2026-12-21T16:20:00+08:00'), created_by: 2, created_at: ISODate('2026-12-21T16:15:00+08:00') }
]);
d.counters.insertOne({ _id: 'rental_charges', seq: 3 });

d.payments.insertMany([
  { _id: 1, reservation_id: 1, rental_id: null, type: 'dp', method: 'qris', amount: NumberDecimal('10000'), status: 'valid', void_reason: null, paid_at: ISODate('2026-12-21T09:10:00+08:00'), received_by: 2, reference_no: null, voided_by: null, voided_at: null },
  { _id: 2, reservation_id: 2, rental_id: null, type: 'dp', method: 'cash', amount: NumberDecimal('5000'), status: 'valid', void_reason: null, paid_at: ISODate('2026-12-18T10:05:00+08:00'), received_by: 2, reference_no: null, voided_by: null, voided_at: null },
  { _id: 3, reservation_id: 3, rental_id: null, type: 'dp', method: 'transfer', amount: NumberDecimal('2000'), status: 'valid', void_reason: null, paid_at: ISODate('2026-12-19T09:05:00+08:00'), received_by: 3, reference_no: null, voided_by: null, voided_at: null },
  { _id: 4, reservation_id: 3, rental_id: null, type: 'refund', method: 'cash', amount: NumberDecimal('2000'), status: 'valid', void_reason: null, paid_at: ISODate('2026-12-20T10:00:00+08:00'), received_by: 3, reference_no: null, voided_by: null, voided_at: null },
  { _id: 5, reservation_id: null, rental_id: 1, type: 'pelunasan', method: 'cash', amount: NumberDecimal('29000'), status: 'valid', void_reason: null, paid_at: ISODate('2026-12-19T17:00:00+08:00'), received_by: 2, reference_no: null, voided_by: null, voided_at: null },
  { _id: 6, reservation_id: null, rental_id: 2, type: 'pelunasan', method: 'qris', amount: NumberDecimal('49000'), status: 'valid', void_reason: null, paid_at: ISODate('2026-12-20T12:05:00+08:00'), received_by: 3, reference_no: null, voided_by: null, voided_at: null }
]);
d.counters.insertOne({ _id: 'payments', seq: 6 });

d.maintenance.insertMany([
  { _id: 1, station_id: 4, component: 'stik', description: 'Analog kiri patah', status: 'in_progress', reported_at: ISODate('2026-12-20T12:10:00+08:00'), resolved_at: null, cost: null, handled_by: 1 }
]);
d.counters.insertOne({ _id: 'maintenance', seq: 1 });

d.status_history.insertMany([
  { _id: 1, old_status: 'confirmed', new_status: 'cancelled', changed_by: 3, changed_at: ISODate('2026-12-20T10:00:00+08:00'), reservation_id: 3, rental_id: null, station_id: null },
  { _id: 2, old_status: 'active', new_status: 'maintenance', changed_by: 1, changed_at: ISODate('2026-12-20T12:10:00+08:00'), reservation_id: null, rental_id: null, station_id: 4 }
]);
d.counters.insertOne({ _id: 'status_history', seq: 2 });

print('Data awal masuk.');
