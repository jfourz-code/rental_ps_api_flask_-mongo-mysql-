from datetime import datetime, timedelta, timezone
from decimal import Decimal

from bson.decimal128 import Decimal128
import pymysql
from flask import Blueprint, jsonify, request
from pymongo.errors import DuplicateKeyError, WriteError

from config.db import get_mysql_conn, get_mongo_db, get_next_id

mysql_stations_bp = Blueprint("mysql_stations", __name__, url_prefix="/api/mysql")
mongo_stations_bp = Blueprint("mongo_stations", __name__, url_prefix="/api/mongo")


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


def teks_valid(nilai, panjang):
    return isinstance(nilai, str) and 0 < len(nilai.strip()) and len(nilai) <= panjang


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

STATUS = ["active", "maintenance", "inactive"]
WAJIB = ["code", "ps_type_id"]
BOLEH_DIUBAH = ["code", "ps_type_id", "status", "tv_info", "notes"]


def cek_input(body, wajib=()):
    for kolom in wajib:
        if kolom not in body:
            return f"{kolom} wajib diisi"
    if "code" in body and not teks_valid(body["code"], 20):
        return "code harus teks, 1-20 karakter"
    if "ps_type_id" in body and not id_valid(body["ps_type_id"]):
        return "ps_type_id harus angka"
    if "status" in body and body["status"] not in STATUS:
        return "status harus active, maintenance, atau inactive"
    if body.get("tv_info") is not None:
        if not isinstance(body["tv_info"], str) or len(body["tv_info"]) > 100:
            return "tv_info harus teks, maksimal 100 huruf"
    if body.get("notes") is not None and not isinstance(body["notes"], str):
        return "notes harus teks"
    return None


# ---------- MYSQL ----------
@mysql_stations_bp.route("/stations", methods=["GET"])
def mysql_get_stations():
    conn = get_mysql_conn()
    try:
        with conn.cursor() as cur:
            cur.execute("SELECT * FROM stations ORDER BY id")
            data = [rapikan(row) for row in cur.fetchall()]
        return jsonify({"data": data}), 200
    finally:
        conn.close()


@mysql_stations_bp.route("/stations", methods=["POST"])
def mysql_create_stations():
    body = ambil_body()
    error = cek_input(body, wajib=WAJIB)
    if error:
        return salah(error)

    conn = get_mysql_conn()
    try:
        with conn.cursor() as cur:
            cur.execute(
                "INSERT INTO stations (code, ps_type_id, status, tv_info, notes) "
                "VALUES (%s, %s, %s, %s, %s)",
                (
                    body["code"], body["ps_type_id"], body.get("status", "active"),
                    body.get("tv_info"), body.get("notes"),
                ),
            )
            new_id = cur.lastrowid
        conn.commit()
        return jsonify({"message": "station berhasil ditambahkan", "id": new_id}), 201
    except pymysql.err.MySQLError as e:
        return error_mysql(e)
    finally:
        conn.close()


@mysql_stations_bp.route("/stations/<int:nomor>", methods=["PATCH"])
def mysql_update_stations(nomor):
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
            cur.execute(f"UPDATE stations SET {kolom} WHERE id = %s", nilai)
            if cur.rowcount == 0:
                return salah("station tidak ditemukan", 404)
        conn.commit()
        return jsonify({"message": "station berhasil diperbarui"}), 200
    except pymysql.err.MySQLError as e:
        return error_mysql(e)
    finally:
        conn.close()


@mysql_stations_bp.route("/stations/<int:nomor>", methods=["DELETE"])
def mysql_delete_stations(nomor):
    conn = get_mysql_conn()
    try:
        with conn.cursor() as cur:
            cur.execute("DELETE FROM stations WHERE id = %s", (nomor,))
            if cur.rowcount == 0:
                return salah("station tidak ditemukan", 404)
        conn.commit()
        return jsonify({"message": "station berhasil dihapus"}), 200
    except pymysql.err.MySQLError as e:
        return error_mysql(e)
    finally:
        conn.close()


# ---------- MONGODB ----------
@mongo_stations_bp.route("/stations", methods=["GET"])
def mongo_get_stations():
    db = get_mongo_db()
    data = [rapikan(doc) for doc in db.stations.find().sort("_id", 1)]
    return jsonify({"data": data}), 200


@mongo_stations_bp.route("/stations", methods=["POST"])
def mongo_create_stations():
    body = ambil_body()
    error = cek_input(body, wajib=WAJIB)
    if error:
        return salah(error)

    db = get_mongo_db()
    if not ada(db, "ps_types", body["ps_type_id"]):
        return salah("ps_type_id tidak ada")

    data = {
        "_id": get_next_id(db, "stations"),
        "code": body["code"],
        "ps_type_id": body["ps_type_id"],
        "status": body.get("status", "active"),
        "tv_info": body.get("tv_info"),
        "notes": body.get("notes"),
    }
    try:
        db.stations.insert_one(data)
    except DuplicateKeyError:
        return salah("data sudah ada (dobel)", 409)
    except WriteError:
        return salah("nilai tidak sesuai aturan database")

    return jsonify({"message": "station berhasil ditambahkan", "id": data["_id"]}), 201


@mongo_stations_bp.route("/stations/<int:nomor>", methods=["PATCH"])
def mongo_update_stations(nomor):
    body = ambil_body()
    perubahan = {k: body[k] for k in BOLEH_DIUBAH if k in body}
    if not perubahan:
        return salah("tidak ada field yang diubah")
    error = cek_input(perubahan)
    if error:
        return salah(error)

    db = get_mongo_db()
    if "ps_type_id" in perubahan and not ada(db, "ps_types", perubahan["ps_type_id"]):
        return salah("ps_type_id tidak ada")
    try:
        result = db.stations.update_one({"_id": nomor}, {"$set": perubahan})
    except DuplicateKeyError:
        return salah("data sudah ada (dobel)", 409)
    except WriteError:
        return salah("nilai tidak sesuai aturan database")

    if result.matched_count == 0:
        return salah("station tidak ditemukan", 404)
    return jsonify({"message": "station berhasil diperbarui"}), 200


@mongo_stations_bp.route("/stations/<int:nomor>", methods=["DELETE"])
def mongo_delete_stations(nomor):
    db = get_mongo_db()
    if not ada(db, "stations", nomor):
        return salah("station tidak ditemukan", 404)
    # Mongo tidak punya foreign key, jadi dicek sendiri
    if masih_dipakai(db, ["reservation_details", "rental_details", "maintenance", "status_history"], "station_id", nomor):
        return salah("tidak bisa dihapus, data masih dipakai", 409)
    result = db.stations.delete_one({"_id": nomor})
    if result.deleted_count == 0:
        return salah("station tidak ditemukan", 404)
    return jsonify({"message": "station berhasil dihapus"}), 200