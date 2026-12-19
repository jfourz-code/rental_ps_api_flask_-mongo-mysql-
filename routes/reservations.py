from flask import Blueprint, jsonify, request
from config.db import get_mysql_conn, get_mongo_db

mysql_reservations_bp = Blueprint("mysql_reservations", __name__, url_prefix="/api/mysql")
mongo_reservations_bp = Blueprint("mongo_reservations", __name__, url_prefix="/api/mongo")


# MYSQL - RESERVATIONS (4 Endpoint CRUD)
@mysql_reservations_bp.route("/reservations", methods=["GET"])
def mysql_get_reservations():
    conn = get_mysql_conn()
    try:
        with conn.cursor() as cur:
            cur.execute("SELECT * FROM reservations")
            data = cur.fetchall()
        return jsonify({"data": data}), 200
    finally:
        conn.close()


@mysql_reservations_bp.route("/reservations", methods=["POST"])
def mysql_create_reservation():
    body = request.get_json() or {}
    customer_id = body.get("customer_id")
    station_id = body.get("station_id")
    reservation_time = body.get("reservation_time")
    status = body.get("status") or "pending"

    if not customer_id or not station_id or not reservation_time:
        return jsonify({"error": "customer_id, station_id, dan reservation_time wajib diisi"}), 400

    conn = get_mysql_conn()
    try:
        with conn.cursor() as cur:
            cur.execute(
                """
                INSERT INTO reservations (customer_id, station_id, reservation_time, status)
                VALUES (%s, %s, %s, %s)
                """,
                (customer_id, station_id, reservation_time, status),
            )
            new_id = cur.lastrowid
        conn.commit()
        return jsonify({"message": "reservation berhasil ditambahkan", "id": new_id}), 201
    finally:
        conn.close()


@mysql_reservations_bp.route("/reservations/<int:reservation_id>", methods=["PATCH"])
def mysql_update_reservation(reservation_id):
    body = request.get_json() or {}
    fields = []
    values = []

    if "customer_id" in body:
        fields.append("customer_id = %s")
        values.append(body["customer_id"])
    if "station_id" in body:
        fields.append("station_id = %s")
        values.append(body["station_id"])
    if "reservation_time" in body:
        fields.append("reservation_time = %s")
        values.append(body["reservation_time"])
    if "status" in body:
        fields.append("status = %s")
        values.append(body["status"])

    if not fields:
        return jsonify({"error": "tidak ada field yang diubah"}), 400

    values.append(reservation_id)
    sql = f"UPDATE reservations SET {', '.join(fields)} WHERE id = %s"

    conn = get_mysql_conn()
    try:
        with conn.cursor() as cur:
            cur.execute(sql, values)
            if cur.rowcount == 0:
                return jsonify({"error": "reservation tidak ditemukan"}), 404
        conn.commit()
        return jsonify({"message": "reservation berhasil diperbarui"}), 200
    finally:
        conn.close()


@mysql_reservations_bp.route("/reservations/<int:reservation_id>", methods=["DELETE"])
def mysql_delete_reservation(reservation_id):
    conn = get_mysql_conn()
    try:
        with conn.cursor() as cur:
            # Hard delete karena tabel reservations tidak punya kolom is_active
            cur.execute("DELETE FROM reservations WHERE id = %s", (reservation_id,))
            if cur.rowcount == 0:
                return jsonify({"error": "reservation tidak ditemukan"}), 404
        conn.commit()
        return jsonify({"message": "reservation berhasil dihapus"}), 200
    finally:
        conn.close()


# MONGODB - RESERVATIONS (4 Endpoint CRUD)
@mongo_reservations_bp.route("/reservations", methods=["GET"])
def mongo_get_reservations():
    db = get_mongo_db()
    data = list(db.reservations.find({}, {"_id": 0}))
    return jsonify({"data": data}), 200


@mongo_reservations_bp.route("/reservations", methods=["POST"])
def mongo_create_reservation():
    body = request.get_json() or {}
    customer_id = body.get("customer_id")
    station_id = body.get("station_id")
    reservation_time = body.get("reservation_time")
    status = body.get("status") or "pending"

    if not customer_id or not station_id or not reservation_time:
        return jsonify({"error": "customer_id, station_id, dan reservation_time wajib diisi"}), 400

    db = get_mongo_db()
    last_doc = db.reservations.find_one(sort=[("id", -1)])
    new_id = (last_doc["id"] + 1) if last_doc else 1

    new_reservation = {
        "id": new_id,
        "customer_id": customer_id,
        "station_id": station_id,
        "reservation_time": reservation_time,
        "status": status,
    }
    db.reservations.insert_one(new_reservation)
    new_reservation.pop("_id", None)
    return jsonify({"message": "reservation berhasil ditambahkan", "data": new_reservation}), 201


@mongo_reservations_bp.route("/reservations/<int:reservation_id>", methods=["PATCH"])
def mongo_update_reservation(reservation_id):
    body = request.get_json() or {}
    update_data = {}

    if "customer_id" in body:
        update_data["customer_id"] = body["customer_id"]
    if "station_id" in body:
        update_data["station_id"] = body["station_id"]
    if "reservation_time" in body:
        update_data["reservation_time"] = body["reservation_time"]
    if "status" in body:
        update_data["status"] = body["status"]

    if not update_data:
        return jsonify({"error": "tidak ada field yang diubah"}), 400

    db = get_mongo_db()
    result = db.reservations.update_one({"id": reservation_id}, {"$set": update_data})
    if result.matched_count == 0:
        return jsonify({"error": "reservation tidak ditemukan"}), 404

    return jsonify({"message": "reservation berhasil diperbarui"}), 200


@mongo_reservations_bp.route("/reservations/<int:reservation_id>", methods=["DELETE"])
def mongo_delete_reservation(reservation_id):
    db = get_mongo_db()
    result = db.reservations.delete_one({"id": reservation_id})
    if result.deleted_count == 0:
        return jsonify({"error": "reservation tidak ditemukan"}), 404

    return jsonify({"message": "reservation berhasil dihapus"}), 200
