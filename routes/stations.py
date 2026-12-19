from flask import Blueprint, jsonify, request
import pymysql
from config.db import get_mysql_conn, get_mongo_db

mysql_stations_bp = Blueprint("mysql_stations", __name__, url_prefix="/api/mysql")
mongo_stations_bp = Blueprint("mongo_stations", __name__, url_prefix="/api/mongo")

# ==================== MYSQL ====================
@mysql_stations_bp.route("/stations", methods=["GET"])
def get_stations_mysql():
    conn = get_mysql_conn()
    try:
        with conn.cursor(pymysql.cursors.DictCursor) as cur:
            cur.execute("SELECT * FROM stations")
            data = cur.fetchall()
        return jsonify(data), 200
    finally:
        conn.close()

@mysql_stations_bp.route("/stations", methods=["POST"])
def create_station_mysql():
    body = request.get_json()
    conn = get_mysql_conn()
    try:
        with conn.cursor() as cur:
            sql = """
                INSERT INTO stations (code, ps_type_id, status, tv_info, notes)
                VALUES (%s, %s, %s, %s, %s)
            """
            cur.execute(sql, (
                body["code"],
                body["ps_type_id"],
                body.get("status", "active"),
                body.get("tv_info"),
                body.get("notes")
            ))
            conn.commit()
            new_id = cur.lastrowid
        return jsonify({"message": "Station created", "id": new_id}), 201
    except Exception as e:
        return jsonify({"error": str(e)}), 400
    finally:
        conn.close()

@mysql_stations_bp.route("/stations/<int:id>", methods=["PATCH"])
def update_station_mysql(id):
    body = request.get_json()
    allowed = ["code", "ps_type_id", "status", "tv_info", "notes"]
    fields = []
    values = []
    for key in allowed:
        if key in body:
            fields.append(f"{key} = %s")
            values.append(body[key])
    if not fields:
        return jsonify({"error": "No valid fields to update"}), 400
    values.append(id)

    conn = get_mysql_conn()
    try:
        with conn.cursor() as cur:
            sql = f"UPDATE stations SET {', '.join(fields)} WHERE id = %s"
            cur.execute(sql, values)
            conn.commit()
            if cur.rowcount == 0:
                return jsonify({"error": "Station not found"}), 404
        return jsonify({"message": "Station updated"}), 200
    except Exception as e:
        return jsonify({"error": str(e)}), 400
    finally:
        conn.close()

@mysql_stations_bp.route("/stations/<int:id>", methods=["DELETE"])
def delete_station_mysql(id):
    conn = get_mysql_conn()
    try:
        with conn.cursor() as cur:
            cur.execute("DELETE FROM stations WHERE id = %s", (id,))
            conn.commit()
            if cur.rowcount == 0:
                return jsonify({"error": "Station not found"}), 404
        return jsonify({"message": "Station deleted"}), 200
    finally:
        conn.close()

# ==================== MONGO ====================
@mongo_stations_bp.route("/stations", methods=["GET"])
def get_stations_mongo():
    db = get_mongo_db()
    data = list(db.stations.find({}, {"_id": 0}))
    return jsonify(data), 200

@mongo_stations_bp.route("/stations", methods=["POST"])
def create_station_mongo():
    body = request.get_json()
    db = get_mongo_db()
    last = db.stations.find_one(sort=[("id", -1)])
    new_id = (last["id"] + 1) if last else 1

    doc = {
        "id": new_id,
        "code": body["code"],
        "ps_type_id": body["ps_type_id"],
        "status": body.get("status", "active"),
        "tv_info": body.get("tv_info"),
        "notes": body.get("notes")
    }
    db.stations.insert_one(doc)
    doc.pop("_id", None)
    return jsonify({"message": "Station created", "data": doc}), 201

@mongo_stations_bp.route("/stations/<int:id>", methods=["PATCH"])
def update_station_mongo(id):
    body = request.get_json()
    db = get_mongo_db()
    allowed = ["code", "ps_type_id", "status", "tv_info", "notes"]
    update_data = {k: body[k] for k in allowed if k in body}
    if not update_data:
        return jsonify({"error": "No valid fields to update"}), 400

    res = db.stations.update_one({"id": id}, {"$set": update_data})
    if res.matched_count == 0:
        return jsonify({"error": "Station not found"}), 404
    return jsonify({"message": "Station updated"}), 200

@mongo_stations_bp.route("/stations/<int:id>", methods=["DELETE"])
def delete_station_mongo(id):
    db = get_mongo_db()
    res = db.stations.delete_one({"id": id})
    if res.deleted_count == 0:
        return jsonify({"error": "Station not found"}), 404
    return jsonify({"message": "Station deleted"}), 200
