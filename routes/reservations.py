from datetime import datetime, timedelta, timezone
from decimal import Decimal

from bson.decimal128 import Decimal128
import pymysql
from flask import Blueprint, jsonify, request
from pymongo.errors import DuplicateKeyError, WriteError

from config.db import get_mysql_conn, get_mongo_db, get_next_id

mysql_reservations_bp = Blueprint("mysql_reservations", __name__, url_prefix="/api/mysql")
mongo_reservations_bp = Blueprint("mongo_reservations", __name__, url_prefix="/api/mongo")


# ---------- FUNGSI BANTUAN ----------
WITA = timezone(timedelta(hours=8))


FORMAT_WAKTU = "%Y-%m-%d %H:%M:%S"


def ambil_body():
    body = request.get_json(silent=True)
    return body if isinstance(body, dict) else {}


def salah(pesan, kode=400):
    return jsonify({"error": pesan}), kode


def id_valid(nilai):
    # angka bulat di atas 0 (True/False tidak dihitung)
    return type(nilai) is int and 0 < nilai <= 2147483647


def uang_valid(nilai):
    if type(nilai) not in (int, float) or not 0 <= nilai <= 9999999999.99:
        return False
    return round(nilai, 2) == nilai  # maksimal 2 angka di belakang koma


def waktu_valid(nilai):
    try:
        hasil = datetime.strptime(nilai, FORMAT_WAKTU)
    except (TypeError, ValueError):
        return False
    return 2000 <= hasil.year <= 2037  # batas aman TIMESTAMP


def ke_waktu_mongo(teks):
    return datetime.strptime(teks, FORMAT_WAKTU).replace(tzinfo=WITA)


def ke_uang_mongo(angka):
    return Decimal128(str(angka))


def sekarang():
    return datetime.now(timezone.utc)


def rapikan(data):
    """Bikin hasil MySQL dan MongoDB bentuknya sama."""
    hasil = {}
    for kolom, nilai in data.items():
        if kolom == "_id":
            kolom = "id"
        if isinstance(nilai, Decimal128):
            nilai = float(nilai.to_decimal())
        elif isinstance(nilai, Decimal):
            nilai = float(nilai)
        elif isinstance(nilai, datetime):
            if nilai.tzinfo:  # dari MongoDB
                nilai = nilai.astimezone(WITA)
            nilai = nilai.strftime(FORMAT_WAKTU)
        hasil[kolom] = nilai
    return hasil


def error_mysql(e):
    kode = e.args[0]
    if kode == 1062:
        return salah("data sudah ada (dobel)", 409)
    if kode == 1452:
        return salah("id yang dirujuk tidak ada")
    if kode == 1451:
        return salah("tidak bisa dihapus, data masih dipakai", 409)
    if kode == 3819:
        return salah("nilai tidak sesuai aturan database")
    raise e  # error lain, biar kelihatan di terminal


def ada(db, collection, nomor):
    return db[collection].find_one({"_id": nomor}) is not None


def masih_dipakai(db, daftar, kolom, nomor):
    for collection in daftar:
        if db[collection].find_one({kolom: nomor}):
            return True
    return False

STATUS = ["waiting_dp", "confirmed", "cancelled", "completed"]
WAJIB = ["customer_id", "estimated_total", "dp_required", "dp_deadline", "created_by"]
BOLEH_DIUBAH = ["status", "estimated_total", "dp_required", "dp_deadline"]


def cek_input(body, wajib=()):
    for kolom in wajib:
        if kolom not in body:
            return f"{kolom} wajib diisi"
    for kolom in ["customer_id", "created_by"]:
        if kolom in body and not id_valid(body[kolom]):
            return f"{kolom} harus angka"
    for kolom in ["estimated_total", "dp_required"]:
        if kolom in body and not uang_valid(body[kolom]):
            return f"{kolom} harus angka, tidak boleh minus"
    if "dp_deadline" in body and not waktu_valid(body["dp_deadline"]):
        return "dp_deadline formatnya YYYY-MM-DD HH:MM:SS"
    if "status" in body and body["status"] not in STATUS:
        return "status harus waiting_dp, confirmed, cancelled, atau completed"
    return None


# ---------- MYSQL ----------
@mysql_reservations_bp.route("/reservations", methods=["GET"])
def mysql_get_reservations():
    conn = get_mysql_conn()
    try:
        with conn.cursor() as cur:
            cur.execute("SELECT * FROM reservations ORDER BY id")
            data = [rapikan(row) for row in cur.fetchall()]
        return jsonify({"data": data}), 200
    finally:
        conn.close()


@mysql_reservations_bp.route("/reservations", methods=["POST"])
def mysql_create_reservations():
    body = ambil_body()
    error = cek_input(body, wajib=WAJIB)
    if error:
        return salah(error)

    conn = get_mysql_conn()
    try:
        with conn.cursor() as cur:
            cur.execute(
                "INSERT INTO reservations (customer_id, status, estimated_total, dp_required, dp_deadline, created_by) "
                "VALUES (%s, %s, %s, %s, %s, %s)",
                (
                    body["customer_id"], body.get("status", "waiting_dp"),
                    body["estimated_total"], body["dp_required"],
                    body["dp_deadline"], body["created_by"],
                ),
            )
            new_id = cur.lastrowid
        conn.commit()
        return jsonify({"message": "reservasi berhasil ditambahkan", "id": new_id}), 201
    except pymysql.err.MySQLError as e:
        return error_mysql(e)
    finally:
        conn.close()


@mysql_reservations_bp.route("/reservations/<int:nomor>", methods=["PATCH"])
def mysql_update_reservations(nomor):
    body = ambil_body()
    perubahan = {k: body[k] for k in BOLEH_DIUBAH if k in body}
    if not perubahan:
        return salah("tidak ada field yang diubah")
    error = cek_input(perubahan)
    if error:
        return salah(error)

    kolom = ", ".join(f"{k} = %s" for k in perubahan)
    nilai = list(perubahan.values()) + [nomor]

    conn = get_mysql_conn()
    try:
        with conn.cursor() as cur:
            cur.execute(f"UPDATE reservations SET {kolom} WHERE id = %s", nilai)
            if cur.rowcount == 0:
                return salah("reservasi tidak ditemukan", 404)
        conn.commit()
        return jsonify({"message": "reservasi berhasil diperbarui"}), 200
    except pymysql.err.MySQLError as e:
        return error_mysql(e)
    finally:
        conn.close()


@mysql_reservations_bp.route("/reservations/<int:nomor>", methods=["DELETE"])
def mysql_delete_reservations(nomor):
    conn = get_mysql_conn()
    try:
        with conn.cursor() as cur:
            cur.execute("DELETE FROM reservations WHERE id = %s", (nomor,))
            if cur.rowcount == 0:
                return salah("reservasi tidak ditemukan", 404)
        conn.commit()
        return jsonify({"message": "reservasi berhasil dihapus"}), 200
    except pymysql.err.MySQLError as e:
        return error_mysql(e)
    finally:
        conn.close()


# ---------- MONGODB ----------
@mongo_reservations_bp.route("/reservations", methods=["GET"])
def mongo_get_reservations():
    db = get_mongo_db()
    data = [rapikan(doc) for doc in db.reservations.find().sort("_id", 1)]
    return jsonify({"data": data}), 200


@mongo_reservations_bp.route("/reservations", methods=["POST"])
def mongo_create_reservations():
    body = ambil_body()
    error = cek_input(body, wajib=WAJIB)
    if error:
        return salah(error)

    db = get_mongo_db()
    if not ada(db, "customers", body["customer_id"]):
        return salah("customer_id tidak ada")
    if not ada(db, "users", body["created_by"]):
        return salah("created_by tidak ada")
    waktu = sekarang()

    data = {
        "_id": get_next_id(db, "reservations"),
        "customer_id": body["customer_id"],
        "status": body.get("status", "waiting_dp"),
        "estimated_total": ke_uang_mongo(body["estimated_total"]),
        "dp_required": ke_uang_mongo(body["dp_required"]),
        "dp_deadline": ke_waktu_mongo(body["dp_deadline"]),
        "created_by": body["created_by"],
        "created_at": waktu,
        "updated_at": waktu,
    }
    try:
        db.reservations.insert_one(data)
    except DuplicateKeyError:
        return salah("data sudah ada (dobel)", 409)
    except WriteError:
        return salah("nilai tidak sesuai aturan database")

    return jsonify({"message": "reservasi berhasil ditambahkan", "id": data["_id"]}), 201


@mongo_reservations_bp.route("/reservations/<int:nomor>", methods=["PATCH"])
def mongo_update_reservations(nomor):
    body = ambil_body()
    perubahan = {k: body[k] for k in BOLEH_DIUBAH if k in body}
    if not perubahan:
        return salah("tidak ada field yang diubah")
    error = cek_input(perubahan)
    if error:
        return salah(error)

    db = get_mongo_db()
    for kolom in ["estimated_total", "dp_required"]:
        if kolom in perubahan:
            perubahan[kolom] = ke_uang_mongo(perubahan[kolom])
    if "dp_deadline" in perubahan:
        perubahan["dp_deadline"] = ke_waktu_mongo(perubahan["dp_deadline"])
    perubahan["updated_at"] = sekarang()  # di MySQL otomatis
    try:
        result = db.reservations.update_one({"_id": nomor}, {"$set": perubahan})
    except DuplicateKeyError:
        return salah("data sudah ada (dobel)", 409)
    except WriteError:
        return salah("nilai tidak sesuai aturan database")

    if result.matched_count == 0:
        return salah("reservasi tidak ditemukan", 404)
    return jsonify({"message": "reservasi berhasil diperbarui"}), 200


@mongo_reservations_bp.route("/reservations/<int:nomor>", methods=["DELETE"])
def mongo_delete_reservations(nomor):
    db = get_mongo_db()
    if not ada(db, "reservations", nomor):
        return salah("reservasi tidak ditemukan", 404)
    # Mongo tidak punya foreign key, jadi dicek sendiri
    if masih_dipakai(db, ["rentals", "payments", "status_history"], "reservation_id", nomor):
        return salah("tidak bisa dihapus, data masih dipakai", 409)
    # pengganti ON DELETE CASCADE
    db.reservation_details.delete_many({"reservation_id": nomor})
    result = db.reservations.delete_one({"_id": nomor})
    if result.deleted_count == 0:
        return salah("reservasi tidak ditemukan", 404)
    return jsonify({"message": "reservasi berhasil dihapus"}), 200