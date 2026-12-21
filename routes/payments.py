from datetime import datetime, timedelta, timezone
from decimal import Decimal

from bson.decimal128 import Decimal128
import pymysql
from flask import Blueprint, jsonify, request
from pymongo.errors import DuplicateKeyError, WriteError

from config.db import get_mysql_conn, get_mongo_db, get_next_id

mysql_payments_bp = Blueprint("mysql_payments", __name__, url_prefix="/api/mysql")
mongo_payments_bp = Blueprint("mongo_payments", __name__, url_prefix="/api/mongo")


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


def teks_valid(nilai, panjang):
    return isinstance(nilai, str) and 0 < len(nilai.strip()) and len(nilai) <= panjang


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

TIPE = ["dp", "pelunasan", "refund"]
METODE = ["cash", "qris", "transfer"]
WAJIB = ["type", "method", "amount", "received_by"]


def cek_input(body, wajib=()):
    for kolom in wajib:
        if kolom not in body:
            return f"{kolom} wajib diisi"
    # harus isi salah satu saja
    if (body.get("reservation_id") is None) == (body.get("rental_id") is None):
        return "isi salah satu: reservation_id atau rental_id"
    for kolom in ["reservation_id", "rental_id"]:
        if body.get(kolom) is not None and not id_valid(body[kolom]):
            return f"{kolom} harus angka"
    if body["type"] not in TIPE:
        return "type harus dp, pelunasan, atau refund"
    if body["method"] not in METODE:
        return "method harus cash, qris, atau transfer"
    if not uang_valid(body["amount"]) or body["amount"] <= 0:
        return "amount harus angka di atas 0"
    if not id_valid(body["received_by"]):
        return "received_by harus angka"
    if body.get("reference_no") is not None and not teks_valid(body["reference_no"], 50):
        return "reference_no maksimal 50 karakter"
    return None


def cek_void(body):
    if body.get("status") != "void":
        return "PATCH payment hanya untuk void: status harus 'void'"
    if not teks_valid(body.get("void_reason"), 255):
        return "void_reason wajib diisi"
    if not id_valid(body.get("voided_by")):
        return "voided_by wajib diisi"
    return None


# ---------- MYSQL ----------
@mysql_payments_bp.route("/payments", methods=["GET"])
def mysql_get_payments():
    conn = get_mysql_conn()
    try:
        with conn.cursor() as cur:
            cur.execute("SELECT * FROM payments ORDER BY id")
            data = [rapikan(row) for row in cur.fetchall()]
        return jsonify({"data": data}), 200
    finally:
        conn.close()


@mysql_payments_bp.route("/payments", methods=["POST"])
def mysql_create_payments():
    body = ambil_body()
    error = cek_input(body, wajib=WAJIB)
    if error:
        return salah(error)

    conn = get_mysql_conn()
    try:
        with conn.cursor() as cur:
            cur.execute(
                "INSERT INTO payments (reservation_id, rental_id, type, method, amount, received_by, reference_no) "
                "VALUES (%s, %s, %s, %s, %s, %s, %s)",
                (
                    body.get("reservation_id"), body.get("rental_id"), body["type"],
                    body["method"], body["amount"], body["received_by"],
                    body.get("reference_no"),
                ),
            )
            new_id = cur.lastrowid
        conn.commit()
        return jsonify({"message": "payment berhasil ditambahkan", "id": new_id}), 201
    except pymysql.err.MySQLError as e:
        return error_mysql(e)
    finally:
        conn.close()


@mysql_payments_bp.route("/payments/<int:nomor>", methods=["PATCH"])
def mysql_void_payments(nomor):
    body = ambil_body()
    error = cek_void(body)
    if error:
        return salah(error)

    conn = get_mysql_conn()
    try:
        with conn.cursor() as cur:
            cur.execute("SELECT status FROM payments WHERE id = %s FOR UPDATE", (nomor,))
            lama = cur.fetchone()
            if not lama:
                return salah("payment tidak ditemukan", 404)
            if lama["status"] == "void":
                return salah("payment sudah void", 409)
            # voided_at diisi otomatis pakai NOW()
            cur.execute(
                "UPDATE payments SET status = 'void', void_reason = %s, "
                "voided_by = %s, voided_at = NOW() WHERE id = %s",
                (body["void_reason"], body["voided_by"], nomor),
            )
        conn.commit()
        return jsonify({"message": "payment berhasil di-void"}), 200
    except pymysql.err.MySQLError as e:
        return error_mysql(e)
    finally:
        conn.close()


@mysql_payments_bp.route("/payments/<int:nomor>", methods=["DELETE"])
def mysql_delete_payments(nomor):
    conn = get_mysql_conn()
    try:
        with conn.cursor() as cur:
            cur.execute("DELETE FROM payments WHERE id = %s", (nomor,))
            if cur.rowcount == 0:
                return salah("payment tidak ditemukan", 404)
        conn.commit()
        return jsonify({"message": "payment berhasil dihapus"}), 200
    except pymysql.err.MySQLError as e:
        return error_mysql(e)
    finally:
        conn.close()


# ---------- MONGODB ----------
@mongo_payments_bp.route("/payments", methods=["GET"])
def mongo_get_payments():
    db = get_mongo_db()
    data = [rapikan(doc) for doc in db.payments.find().sort("_id", 1)]
    return jsonify({"data": data}), 200


@mongo_payments_bp.route("/payments", methods=["POST"])
def mongo_create_payments():
    body = ambil_body()
    error = cek_input(body, wajib=WAJIB)
    if error:
        return salah(error)

    db = get_mongo_db()
    reservation_id = body.get("reservation_id")
    rental_id = body.get("rental_id")
    if reservation_id is not None and not ada(db, "reservations", reservation_id):
        return salah("reservation_id tidak ada")
    if rental_id is not None and not ada(db, "rentals", rental_id):
        return salah("rental_id tidak ada")
    if not ada(db, "users", body["received_by"]):
        return salah("received_by tidak ada")

    data = {
        "_id": get_next_id(db, "payments"),
        "reservation_id": reservation_id,
        "rental_id": rental_id,
        "type": body["type"],
        "method": body["method"],
        "amount": ke_uang_mongo(body["amount"]),
        "status": "valid",
        "void_reason": None,
        "paid_at": sekarang(),
        "received_by": body["received_by"],
        "reference_no": body.get("reference_no"),
        "voided_by": None,
        "voided_at": None,
    }
    try:
        db.payments.insert_one(data)
    except DuplicateKeyError:
        return salah("data sudah ada (dobel)", 409)
    except WriteError:
        return salah("nilai tidak sesuai aturan database")

    return jsonify({"message": "payment berhasil ditambahkan", "id": data["_id"]}), 201


@mongo_payments_bp.route("/payments/<int:nomor>", methods=["PATCH"])
def mongo_void_payments(nomor):
    body = ambil_body()
    error = cek_void(body)
    if error:
        return salah(error)

    db = get_mongo_db()
    lama = db.payments.find_one({"_id": nomor})
    if not lama:
        return salah("payment tidak ditemukan", 404)
    if lama["status"] == "void":
        return salah("payment sudah void", 409)
    if not ada(db, "users", body["voided_by"]):
        return salah("voided_by tidak ada")

    db.payments.update_one({"_id": nomor}, {"$set": {
        "status": "void",
        "void_reason": body["void_reason"],
        "voided_by": body["voided_by"],
        "voided_at": sekarang(),
    }})
    return jsonify({"message": "payment berhasil di-void"}), 200


@mongo_payments_bp.route("/payments/<int:nomor>", methods=["DELETE"])
def mongo_delete_payments(nomor):
    db = get_mongo_db()
    result = db.payments.delete_one({"_id": nomor})
    if result.deleted_count == 0:
        return salah("payment tidak ditemukan", 404)
    return jsonify({"message": "payment berhasil dihapus"}), 200