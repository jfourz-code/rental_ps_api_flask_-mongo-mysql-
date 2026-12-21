from datetime import datetime, timedelta, timezone

import pymysql
from flask import Blueprint, jsonify, request
from pymongo.errors import DuplicateKeyError

from config.db import get_mysql_conn, get_mongo_db, get_next_id

mysql_master_a_bp = Blueprint("mysql_master_a", __name__, url_prefix="/api/mysql")
mongo_master_a_bp = Blueprint("mongo_master_a", __name__, url_prefix="/api/mongo")

WITA = timezone(timedelta(hours=8))


# ---------- FUNGSI BANTUAN ----------
def cek_input(body):
    """Balikin pesan error kalau ada yang salah, None kalau aman."""
    if "name" in body:
        name = body["name"]
        if not isinstance(name, str) or not name.strip() or len(name) > 100:
            return "name harus teks, 1-100 huruf"
    if "phone" in body:
        phone = body["phone"]
        if not isinstance(phone, str) or not phone.strip() or len(phone) > 20:
            return "phone harus teks, 1-20 karakter"
    if "is_active" in body and not isinstance(body["is_active"], bool):
        return "is_active harus true atau false"
    return None


def ambil_body():
    body = request.get_json(silent=True)
    return body if isinstance(body, dict) else {}


def ambil_perubahan(body):
    # Cuma kolom ini yang boleh diubah
    return {k: body[k] for k in ("name", "phone", "is_active") if k in body}


# ---------- MYSQL ----------
@mysql_master_a_bp.route("/customers", methods=["GET"])
def mysql_get_customers():
    conn = get_mysql_conn()
    try:
        with conn.cursor() as cur:
            cur.execute("SELECT * FROM customers ORDER BY id")
            data = cur.fetchall()
        for row in data:
            row["is_active"] = bool(row["is_active"])  # 1/0 jadi true/false
            row["created_at"] = row["created_at"].strftime("%Y-%m-%d %H:%M:%S")
        return jsonify({"data": data}), 200
    finally:
        conn.close()


@mysql_master_a_bp.route("/customers", methods=["POST"])
def mysql_create_customer():
    body = ambil_body()
    if "name" not in body or "phone" not in body:
        return jsonify({"error": "name dan phone wajib diisi"}), 400
    error = cek_input(body)
    if error:
        return jsonify({"error": error}), 400

    conn = get_mysql_conn()
    try:
        with conn.cursor() as cur:
            # is_active diisi TRUE, created_at diisi otomatis oleh MySQL
            cur.execute(
                "INSERT INTO customers (name, phone, is_active) VALUES (%s, %s, TRUE)",
                (body["name"], body["phone"]),
            )
            new_id = cur.lastrowid
        conn.commit()
        return jsonify({"message": "customer berhasil ditambahkan", "id": new_id}), 201
    except pymysql.err.IntegrityError:
        return jsonify({"error": "nomor HP sudah terdaftar"}), 409
    finally:
        conn.close()


@mysql_master_a_bp.route("/customers/<int:customer_id>", methods=["PATCH"])
def mysql_update_customer(customer_id):
    body = ambil_body()
    perubahan = ambil_perubahan(body)
    if not perubahan:
        return jsonify({"error": "tidak ada field yang diubah"}), 400
    error = cek_input(perubahan)
    if error:
        return jsonify({"error": error}), 400

    # contoh hasil: "name = %s, phone = %s"
    kolom = ", ".join(f"{k} = %s" for k in perubahan)
    nilai = list(perubahan.values()) + [customer_id]

    conn = get_mysql_conn()
    try:
        with conn.cursor() as cur:
            cur.execute(f"UPDATE customers SET {kolom} WHERE id = %s", nilai)
            if cur.rowcount == 0:
                return jsonify({"error": "customer tidak ditemukan"}), 404
        conn.commit()
        return jsonify({"message": "customer berhasil diperbarui"}), 200
    except pymysql.err.IntegrityError:
        return jsonify({"error": "nomor HP sudah terdaftar"}), 409
    finally:
        conn.close()


@mysql_master_a_bp.route("/customers/<int:customer_id>", methods=["DELETE"])
def mysql_delete_customer(customer_id):
    conn = get_mysql_conn()
    try:
        with conn.cursor() as cur:
            # Soft delete: datanya tetap ada, cuma dinonaktifkan
            cur.execute(
                "UPDATE customers SET is_active = FALSE WHERE id = %s",
                (customer_id,),
            )
            if cur.rowcount == 0:
                return jsonify({"error": "customer tidak ditemukan"}), 404
        conn.commit()
        return jsonify({"message": "customer berhasil dinonaktifkan"}), 200
    finally:
        conn.close()


# ---------- MONGODB ----------
def rapikan(doc):
    # Samakan bentuknya dengan hasil MySQL
    doc["id"] = doc.pop("_id")
    doc["created_at"] = doc["created_at"].astimezone(WITA).strftime("%Y-%m-%d %H:%M:%S")
    return doc


@mongo_master_a_bp.route("/customers", methods=["GET"])
def mongo_get_customers():
    db = get_mongo_db()
    data = [rapikan(doc) for doc in db.customers.find().sort("_id", 1)]
    return jsonify({"data": data}), 200


@mongo_master_a_bp.route("/customers", methods=["POST"])
def mongo_create_customer():
    body = ambil_body()
    if "name" not in body or "phone" not in body:
        return jsonify({"error": "name dan phone wajib diisi"}), 400
    error = cek_input(body)
    if error:
        return jsonify({"error": error}), 400

    db = get_mongo_db()
    new_customer = {
        "_id": get_next_id(db, "customers"),
        "name": body["name"],
        "phone": body["phone"],
        "is_active": True,
        "created_at": datetime.now(timezone.utc),
    }
    try:
        db.customers.insert_one(new_customer)
    except DuplicateKeyError:
        return jsonify({"error": "nomor HP sudah terdaftar"}), 409

    return jsonify({"message": "customer berhasil ditambahkan", "id": new_customer["_id"]}), 201


@mongo_master_a_bp.route("/customers/<int:customer_id>", methods=["PATCH"])
def mongo_update_customer(customer_id):
    body = ambil_body()
    perubahan = ambil_perubahan(body)
    if not perubahan:
        return jsonify({"error": "tidak ada field yang diubah"}), 400
    error = cek_input(perubahan)
    if error:
        return jsonify({"error": error}), 400

    db = get_mongo_db()
    try:
        result = db.customers.update_one({"_id": customer_id}, {"$set": perubahan})
    except DuplicateKeyError:
        return jsonify({"error": "nomor HP sudah terdaftar"}), 409

    if result.matched_count == 0:
        return jsonify({"error": "customer tidak ditemukan"}), 404
    return jsonify({"message": "customer berhasil diperbarui"}), 200


@mongo_master_a_bp.route("/customers/<int:customer_id>", methods=["DELETE"])
def mongo_delete_customer(customer_id):
    db = get_mongo_db()
    result = db.customers.update_one({"_id": customer_id}, {"$set": {"is_active": False}})
    if result.matched_count == 0:
        return jsonify({"error": "customer tidak ditemukan"}), 404
    return jsonify({"message": "customer berhasil dinonaktifkan"}), 200