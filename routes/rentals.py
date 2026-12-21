from datetime import datetime, timedelta, timezone
from decimal import Decimal

from bson.decimal128 import Decimal128
import pymysql
from flask import Blueprint, jsonify, request
from pymongo.errors import DuplicateKeyError, WriteError

from config.db import get_mysql_conn, get_mongo_db, get_next_id

mysql_rentals_bp = Blueprint("mysql_rentals", __name__, url_prefix="/api/mysql")
mongo_rentals_bp = Blueprint("mongo_rentals", __name__, url_prefix="/api/mongo")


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

STATUS = ["ongoing", "completed", "cancelled"]
WAJIB = ["created_by"]
BOLEH_DIUBAH = ["customer_id", "status", "total_amount"]


def cek_input(body, wajib=()):
    for kolom in wajib:
        if kolom not in body:
            return f"{kolom} wajib diisi"
    if "created_by" in body and not id_valid(body["created_by"]):
        return "created_by harus angka"
    # dua kolom ini boleh null (walk-in)
    for kolom in ["reservation_id", "customer_id"]:
        if body.get(kolom) is not None and not id_valid(body[kolom]):
            return f"{kolom} harus angka atau null"
    if "total_amount" in body and not uang_valid(body["total_amount"]):
        return "total_amount harus angka, tidak boleh minus"
    if "status" in body and body["status"] not in STATUS:
        return "status harus ongoing, completed, atau cancelled"
    return None


# ---------- MYSQL ----------
@mysql_rentals_bp.route("/rentals", methods=["GET"])
def mysql_get_rentals():
    conn = get_mysql_conn()
    try:
        with conn.cursor() as cur:
            cur.execute("SELECT * FROM rentals ORDER BY id")
            data = [rapikan(row) for row in cur.fetchall()]
        return jsonify({"data": data}), 200
    finally:
        conn.close()


@mysql_rentals_bp.route("/rentals", methods=["POST"])
def mysql_create_rentals():
    body = ambil_body()
    error = cek_input(body, wajib=WAJIB)
    if error:
        return salah(error)

    conn = get_mysql_conn()
    try:
        with conn.cursor() as cur:
            cur.execute(
                "INSERT INTO rentals (reservation_id, customer_id, status, total_amount, created_by) "
                "VALUES (%s, %s, %s, %s, %s)",
                (
                    body.get("reservation_id"), body.get("customer_id"),
                    body.get("status", "ongoing"), body.get("total_amount", 0),
                    body["created_by"],
                ),
            )
            new_id = cur.lastrowid
        conn.commit()
        return jsonify({"message": "rental berhasil ditambahkan", "id": new_id}), 201
    except pymysql.err.MySQLError as e:
        return error_mysql(e)
    finally:
        conn.close()


@mysql_rentals_bp.route("/rentals/<int:nomor>", methods=["PATCH"])
def mysql_update_rentals(nomor):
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
            cur.execute(f"UPDATE rentals SET {kolom} WHERE id = %s", nilai)
            if cur.rowcount == 0:
                return salah("rental tidak ditemukan", 404)
        conn.commit()
        return jsonify({"message": "rental berhasil diperbarui"}), 200
    except pymysql.err.MySQLError as e:
        return error_mysql(e)
    finally:
        conn.close()


@mysql_rentals_bp.route("/rentals/<int:nomor>", methods=["DELETE"])
def mysql_delete_rentals(nomor):
    conn = get_mysql_conn()
    try:
        with conn.cursor() as cur:
            cur.execute("DELETE FROM rentals WHERE id = %s", (nomor,))
            if cur.rowcount == 0:
                return salah("rental tidak ditemukan", 404)
        conn.commit()
        return jsonify({"message": "rental berhasil dihapus"}), 200
    except pymysql.err.MySQLError as e:
        return error_mysql(e)
    finally:
        conn.close()


# ---------- MONGODB ----------
@mongo_rentals_bp.route("/rentals", methods=["GET"])
def mongo_get_rentals():
    db = get_mongo_db()
    data = [rapikan(doc) for doc in db.rentals.find().sort("_id", 1)]
    return jsonify({"data": data}), 200


@mongo_rentals_bp.route("/rentals", methods=["POST"])
def mongo_create_rentals():
    body = ambil_body()
    error = cek_input(body, wajib=WAJIB)
    if error:
        return salah(error)

    db = get_mongo_db()
    reservation_id = body.get("reservation_id")
    customer_id = body.get("customer_id")
    if reservation_id is not None and not ada(db, "reservations", reservation_id):
        return salah("reservation_id tidak ada")
    if customer_id is not None and not ada(db, "customers", customer_id):
        return salah("customer_id tidak ada")
    if not ada(db, "users", body["created_by"]):
        return salah("created_by tidak ada")
    waktu = sekarang()

    data = {
        "_id": get_next_id(db, "rentals"),
        "reservation_id": reservation_id,
        "customer_id": customer_id,
        "status": body.get("status", "ongoing"),
        "total_amount": ke_uang_mongo(body.get("total_amount", 0)),
        "created_by": body["created_by"],
        "created_at": waktu,
        "updated_at": waktu,
    }
    try:
        db.rentals.insert_one(data)
    except DuplicateKeyError:
        return salah("data sudah ada (dobel)", 409)
    except WriteError:
        return salah("nilai tidak sesuai aturan database")

    return jsonify({"message": "rental berhasil ditambahkan", "id": data["_id"]}), 201


@mongo_rentals_bp.route("/rentals/<int:nomor>", methods=["PATCH"])
def mongo_update_rentals(nomor):
    body = ambil_body()
    perubahan = {k: body[k] for k in BOLEH_DIUBAH if k in body}
    if not perubahan:
        return salah("tidak ada field yang diubah")
    error = cek_input(perubahan)
    if error:
        return salah(error)

    db = get_mongo_db()
    customer_id = perubahan.get("customer_id")
    if customer_id is not None and not ada(db, "customers", customer_id):
        return salah("customer_id tidak ada")
    if "total_amount" in perubahan:
        perubahan["total_amount"] = ke_uang_mongo(perubahan["total_amount"])
    perubahan["updated_at"] = sekarang()  # di MySQL otomatis
    try:
        result = db.rentals.update_one({"_id": nomor}, {"$set": perubahan})
    except DuplicateKeyError:
        return salah("data sudah ada (dobel)", 409)
    except WriteError:
        return salah("nilai tidak sesuai aturan database")

    if result.matched_count == 0:
        return salah("rental tidak ditemukan", 404)
    return jsonify({"message": "rental berhasil diperbarui"}), 200


@mongo_rentals_bp.route("/rentals/<int:nomor>", methods=["DELETE"])
def mongo_delete_rentals(nomor):
    db = get_mongo_db()
    if not ada(db, "rentals", nomor):
        return salah("rental tidak ditemukan", 404)
    # Mongo tidak punya foreign key, jadi dicek sendiri
    if masih_dipakai(db, ["payments", "status_history"], "rental_id", nomor):
        return salah("tidak bisa dihapus, data masih dipakai", 409)
    # pengganti ON DELETE CASCADE
    db.rental_details.delete_many({"rental_id": nomor})
    db.rental_charges.delete_many({"rental_id": nomor})
    result = db.rentals.delete_one({"_id": nomor})
    if result.deleted_count == 0:
        return salah("rental tidak ditemukan", 404)
    return jsonify({"message": "rental berhasil dihapus"}), 200