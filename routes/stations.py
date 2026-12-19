from flask import Blueprint, jsonify, request
from config.db import get_mysql_conn, get_mongo_db

mysql_stations_bp = Blueprint("mysql_stations", __name__, url_prefix="/api/mysql")
mongo_stations_bp = Blueprint("mongo_stations", __name__, url_prefix="/api/mongo")


# ==========================================
# MYSQL - STATIONS (4 Endpoint CRUD)
# ==========================================
@mysql_stations_bp.route("/stations", methods=["GET"])
def mysql_get_stations():
    conn = get_mysql_conn()
    try:
        with conn.cursor() as cur:
            cur.execute("SELECT * FROM stations")
            data = cur.fetchall()
        return jsonify({"data": data}), 200
    finally:
        conn.close()


@mysql_stations_bp.route("/stations", methods=["POST"])
def mysql_create_station():
    body = request.get_json() or {}
    name = body.get("name")
    ps_type = body.get("ps_type")
    price_per_hour = body.get("price_per_hour")
    status = body.get("status", "available")

    if not name or not ps_type or price_per_hour is None:
        return jsonify({"error": "name, ps_type, dan price_per_hour wajib diisi"}), 400

    conn = get_mysql_conn()
    try:
        with conn.cursor() as cur:
            cur.execute(
                "INSERT INTO stations (name, ps_type, price_per_hour, status) VALUES (%s, %s, %s, %s)",
                (name, ps_type, price_per_hour, status),
            )
            new_id = cur.lastrowid
        conn.commit()
        return jsonify({"message": "station berhasil ditambahkan", "id": new_id}), 201
    finally:
        conn.close()


@mysql_stations_bp.route("/stations/<int:station_id>", methods=["PATCH"])
def mysql_update_station(station_id):
    body = request.get_json() or {}
    fields = []
    values = []

    if "name" in body:
        fields.append("name = %s")
        values.append(body["name"])
    if "ps_type" in body:
        fields.append("ps_type = %s")
        values.append(body["ps_type"])
    if "price_per_hour" in body:
        fields.append("price_per_hour = %s")
        values.append(body["price_per_hour"])
    if "status" in body:
        fields.append("status = %s")
        values.append(body["status"])

    if not fields:
        return jsonify({"error": "tidak ada field yang diubah"}), 400

    values.append(station_id)
    sql = f"UPDATE stations SET {', '.join(fields)} WHERE id = %s"

    conn = get_mysql_conn()
    try:
        with conn.cursor() as cur:
            cur.execute(sql, values)
            if cur.rowcount == 0:
                return jsonify({"error": "station tidak ditemukan"}), 404
        conn.commit()
        return jsonify({"message": "station berhasil diperbarui"}), 200
    finally:
        conn.close()


@mysql_stations_bp.route("/stations/<int:station_id>", methods=["DELETE"])
def mysql_delete_station(station_id):
    conn = get_mysql_conn()
    try:
        with conn.cursor() as cur:
            cur.execute("DELETE FROM stations WHERE id = %s", (station_id,))
            if cur.rowcount == 0:
                return jsonify({"error": "station tidak ditemukan"}), 404
        conn.commit()
        return jsonify({"message": "station berhasil dihapus"}), 200
    finally:
        conn.close()


# ==========================================
# MONGODB - STATIONS (4 Endpoint CRUD)
# ==========================================
@mongo_stations_bp.route("/stations", methods=["GET"])
def mongo_get_stations():
    db = get_mongo_db()
    data = list(db.stations.find({}, {"_id": 0}))
    return jsonify({"data": data}), 200


@mongo_stations_bp.route("/stations", methods=["POST"])
def mongo_create_station():
    body = request.get_json() or {}
    name = body.get("name")
    ps_type = body.get("ps_type")
    price_per_hour = body.get("price_per_hour")
    status = body.get("status", "available")

    if not name or not ps_type or price_per_hour is None:
        return jsonify({"error": "name, ps_type, dan price_per_hour wajib diisi"}), 400

    db = get_mongo_db()
    last_doc = db.stations.find_one(sort=[("id", -1)])
    new_id = (last_doc["id"] + 1) if last_doc else 1

    new_station = {
        "id": new_id,
        "name": name,
        "ps_type": ps_type,
        "price_per_hour": price_per_hour,
        "status": status,
    }
    db.stations.insert_one(new_station)
    new_station.pop("_id", None)
    return jsonify({"message": "station berhasil ditambahkan", "data": new_station}), 201


@mongo_stations_bp.route("/stations/<int:station_id>", methods=["PATCH"])
def mongo_update_station(station_id):
    body = request.get_json() or {}
    update_data = {}

    if "name" in body:
        update_data["name"] = body["name"]
    if "ps_type" in body:
        update_data["ps_type"] = body["ps_type"]
    if "price_per_hour" in body:
        update_data["price_per_hour"] = body["price_per_hour"]
    if "status" in body:
        update_data["status"] = body["status"]

    if not update_data:
        return jsonify({"error": "tidak ada field yang diubah"}), 400

    db = get_mongo_db()
    result = db.stations.update_one({"id": station_id}, {"$set": update_data})
    if result.matched_count == 0:
        return jsonify({"error": "station tidak ditemukan"}), 404

    return jsonify({"message": "station berhasil diperbarui"}), 200


@mongo_stations_bp.route("/stations/<int:station_id>", methods=["DELETE"])
def mongo_delete_station(station_id):
    db = get_mongo_db()
    result = db.stations.delete_one({"id": station_id})
    if result.deleted_count == 0:
        return jsonify({"error": "station tidak ditemukan"}), 404

    return jsonify({"message": "station berhasil dihapus"}), 200
