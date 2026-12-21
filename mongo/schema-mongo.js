// rental_ps_db versi MongoDB, padanan rental_ps_db_full.sql
// Jalankan: mongosh --file rental_ps_db_mongo.js
// PERINGATAN: database rental_ps_db di MongoDB DIHAPUS lalu dibuat ulang.
// Kolom "id" di MySQL = "_id" di sini. Kolom kosong tetap ditulis, isinya null.

const d = db.getSiblingDB('rental_ps_db');
d.dropDatabase();

// ---- tipe data ----
const int  = { bsonType: 'int' };
const bool = { bsonType: 'bool' };
const time = { bsonType: 'date' };
const money = { bsonType: 'decimal',
  minimum: NumberDecimal('-9999999999.99'), maximum: NumberDecimal('9999999999.99') };
const str  = (n) => ({ bsonType: 'string', maxLength: n });
const min0 = (t) => ({ ...t, minimum: t === money ? NumberDecimal('0') : 0 });
const min1 = { bsonType: 'int', minimum: 1 };
const pos  = { ...money, minimum: NumberDecimal('0.01') };
const pick = (...v) => ({ bsonType: 'string', enum: v });
const nul  = (t) => {
  const x = { ...t, bsonType: [t.bsonType, 'null'] };
  if (x.enum) x.enum = [...x.enum, null];
  return x;
};

// ---- aturan antar kolom (pengganti CHECK) ----
const isNull  = (f) => ({ $eq: ['$' + f, null] });
const notNull = (f) => ({ $ne: ['$' + f, null] });
const after = (a, b) => ({ $gt: ['$' + a, '$' + b] });
const filled = (f) => ({ $gt: [{ $strLenCP: { $trim: { input: { $ifNull: ['$' + f, ''] } } } }, 0] });
const voidRule = { $or: [ { $ne: ['$status', 'void'] },
  { $and: [ notNull('voided_by'), notNull('voided_at'), filled('void_reason') ] } ] };

// sama seperti collation ai_ci di MySQL: huruf besar/kecil dianggap sama
const ci = { locale: 'en', strength: 1 };

function table(name, fields, rules = []) {
  const props = { _id: min1, ...fields };
  // DECIMAL(12,2): maksimal 2 angka di belakang koma
  const dec = Object.keys(fields).filter(f => [].concat(fields[f].bsonType).includes('decimal'))
    .map(f => ({ $eq: ['$' + f, { $round: ['$' + f, 2] }] }));
  const all = [...dec, ...rules];
  const schema = { $jsonSchema: { bsonType: 'object', required: Object.keys(props),
    additionalProperties: false, properties: props } };
  d.createCollection(name, {
    validator: all.length ? { $and: [schema, { $expr: { $and: all } }] } : schema,
    validationLevel: 'strict', validationAction: 'error' });
}
const index = (c, key, opt = {}) => d.getCollection(c).createIndex(key, opt);
const unique = (c, f) => index(c, { [f]: 1 }, { unique: true, collation: ci, name: 'uq_' + c + '_' + f });
const fk = (c, ...fs) => fs.forEach(f => index(c, { [f]: 1 }, { name: 'fk_' + c + '_' + f }));

table('roles', { name: str(100) });
unique('roles', 'name');

table('users', { role_id: int, username: str(50), password_hash: str(255), is_active: bool });
unique('users', 'username'); fk('users', 'role_id');

table('customers', { name: str(100), phone: nul(str(20)), is_active: bool, created_at: time });
index('customers', { phone: 1 }, { unique: true, collation: ci, name: 'uq_customers_phone',
  partialFilterExpression: { phone: { $type: 'string' } } });

table('ps_types', { name: str(20), price_per_hour: min0(money) });
unique('ps_types', 'name');

table('stations', { code: str(20), ps_type_id: int,
  status: pick('active', 'maintenance', 'inactive'),
  tv_info: nul(str(100)), notes: nul(str(65535)) });
unique('stations', 'code'); fk('stations', 'ps_type_id');

table('reservations', { customer_id: int,
  status: pick('waiting_dp', 'confirmed', 'cancelled', 'completed'),
  estimated_total: min0(money), dp_required: min0(money), dp_deadline: time,
  created_by: int, created_at: time, updated_at: time });
fk('reservations', 'customer_id', 'created_by');
index('reservations', { status: 1, dp_deadline: 1 }, { name: 'idx_reservations_status_deadline' });

table('reservation_details', { reservation_id: int, station_id: int,
  start_time: time, end_time: time, duration_hours: min1 },
  [ after('end_time', 'start_time') ]);
fk('reservation_details', 'reservation_id', 'station_id');
index('reservation_details', { station_id: 1, start_time: 1, end_time: 1 },
  { name: 'idx_reservation_details_jadwal' });

table('rentals', { reservation_id: nul(int), customer_id: nul(int),
  status: pick('ongoing', 'completed', 'cancelled'), total_amount: min0(money),
  created_by: int, created_at: time, updated_at: time });
index('rentals', { reservation_id: 1 }, { unique: true, name: 'uq_rentals_reservation_id',
  partialFilterExpression: { reservation_id: { $type: 'int' } } });
fk('rentals', 'customer_id', 'created_by');

table('rental_details', { rental_id: int, station_id: int,
  planned_start: time, planned_end: time, actual_start: nul(time), actual_end: nul(time),
  duration_hours: min1, price_per_hour: min0(money), subtotal: min0(money) },
  [ after('planned_end', 'planned_start'),
    { $or: [ isNull('actual_end'),
      { $and: [ notNull('actual_start'), after('actual_end', 'actual_start') ] } ] } ]);
fk('rental_details', 'rental_id', 'station_id');
index('rental_details', { station_id: 1, planned_start: 1, planned_end: 1 },
  { name: 'idx_rental_details_jadwal' });

table('products', { name: str(100), category: str(50), price: min0(money), is_active: bool });
unique('products', 'name');

table('rental_charges', { rental_id: int, type: pick('product', 'damage', 'other'),
  description: nul(str(255)), amount: min0(money), product_id: nul(int), quantity: min1,
  unit_price: min0(money), status: pick('valid', 'void'), void_reason: nul(str(255)),
  voided_by: nul(int), voided_at: nul(time), created_by: int, created_at: time },
  [ { $or: [ { $ne: ['$type', 'product'] }, notNull('product_id') ] },
    { $or: [ { $ne: ['$type', 'other'] }, filled('description') ] },
    voidRule ]);
fk('rental_charges', 'rental_id', 'product_id', 'created_by', 'voided_by');

table('payments', { reservation_id: nul(int), rental_id: nul(int),
  type: pick('dp', 'pelunasan', 'refund'), method: pick('cash', 'qris', 'transfer'),
  amount: pos, status: pick('valid', 'void'), void_reason: nul(str(255)), paid_at: time,
  received_by: int, reference_no: nul(str(50)), voided_by: nul(int), voided_at: nul(time) },
  [ { $ne: [ isNull('reservation_id'), isNull('rental_id') ] }, voidRule ]);
fk('payments', 'reservation_id', 'rental_id', 'received_by', 'voided_by');

table('maintenance', { station_id: int, component: str(20), description: str(65535),
  status: pick('reported', 'in_progress', 'resolved'), reported_at: time,
  resolved_at: nul(time), cost: nul(min0(money)), handled_by: nul(int) },
  [ { $or: [ isNull('resolved_at'), { $gte: ['$resolved_at', '$reported_at'] } ] } ]);
fk('maintenance', 'station_id', 'handled_by');

table('status_history', { old_status: nul(str(20)), new_status: str(20), changed_by: int,
  changed_at: time, reservation_id: nul(int), rental_id: nul(int), station_id: nul(int) },
  [ { $eq: [ { $add: ['reservation_id', 'rental_id', 'station_id']
      .map(f => ({ $cond: [notNull(f), 1, 0] })) }, 1 ] } ]);
fk('status_history', 'changed_by', 'reservation_id', 'station_id', 'rental_id');

// Tambahan khusus Mongo: pengganti AUTO_INCREMENT (bukan tabel bisnis)
d.createCollection('counters');

print('Selesai. Collection: ' + d.getCollectionNames().length + ' (14 + counters)');
