from flask import Blueprint, jsonify, request
import pymysql
from datetime import datetime
from config.db import get_mysql_conn, get_mongo_db

mysql_rentals_bp = Blueprint("mysql_rentals", __name__, url_prefix="/api/mysql")
mongo_rentals_bp = Blueprint("mongo_rentals", __name__, url_prefix="/api/mongo")

# ==================== MYSQL ====================
@mysql_rentals_bp.route("/rentals", methods=["GET"])
def get_rentals_mysql():
    conn = get_mysql_conn()
    try:
        with conn.cursor(pymysql.cursors.DictCursor) as cur:
            cur.execute("SELECT * FROM rentals")
            data = cur.fetchall()
        return jsonify(data), 200
    finally:
        conn.close()

@mysql_rentals_bp.route("/rentals", methods=["POST"])
def create_rental_mysql():
    body = request.get_json()
    conn = get_mysql_conn()
    try:
        with conn.cursor() as cur:
            sql = """
                INSERT INTO rentals (reservation_id, customer_id, status, total_amount, created_by)
                VALUES (%s, %s, %s, %s, %s)
            """
            cur.execute(sql, (
                body.get("reservation_id"),
                body.get("customer_id"),
                body.get("status", "ongoing"),
                body.get("total_amount", 0),
                body["created_by"]
            ))
            conn.commit()
            new_id = cur.lastrowid
        return jsonify({"message": "Rental created", "id": new_id}), 201
    except Exception as e:
        return jsonify({"error": str(e)}), 400
    finally:
        conn.close()

@mysql_rentals_bp.route("/rentals/<int:id>", methods=["PATCH"])
def update_rental_mysql(id):
    body = request.get_json()
    allowed = ["reservation_id", "customer_id", "status", "total_amount", "created_by"]
    fields = []
    values = []
    for key in allowed:
        if key in body:
            fields.append(f"{key} = %s")
            values.append(body[key])
    if not fields:
        return jsonify({"error": "No valid fields to update"}), 400
    fields.append("updated_at = CURRENT_TIMESTAMP")
    values.append(id)

    conn = get_mysql_conn()
    try:
        with conn.cursor() as cur:
            sql = f"UPDATE rentals SET {', '.join(fields)} WHERE id = %s"
            cur.execute(sql, values)
            conn.commit()
            if cur.rowcount == 0:
                return jsonify({"error": "Rental not found"}), 404
        return jsonify({"message": "Rental updated"}), 200
    except Exception as e:
        return jsonify({"error": str(e)}), 400
    finally:
        conn.close()

@mysql_rentals_bp.route("/rentals/<int:id>", methods=["DELETE"])
def delete_rental_mysql(id):
    conn = get_mysql_conn()
    try:
        with conn.cursor() as cur:
            cur.execute("DELETE FROM rentals WHERE id = %s", (id,))
            conn.commit()
            if cur.rowcount == 0:
                return jsonify({"error": "Rental not found"}), 404
        return jsonify({"message": "Rental deleted"}), 200
    finally:
        conn.close()

# ==================== MONGO ====================
@mongo_rentals_bp.route("/rentals", methods=["GET"])
def get_rentals_mongo():
    db = get_mongo_db()
    data = list(db.rentals.find({}, {"_id": 0}))
    return jsonify(data), 200

@mongo_rentals_bp.route("/rentals", methods=["POST"])
def create_rental_mongo():
    body = request.get_json()
    db = get_mongo_db()
    last = db.rentals.find_one(sort=[("id", -1)])
    new_id = (last["id"] + 1) if last else 1
    now = datetime.utcnow()

    doc = {
        "id": new_id,
        "reservation_id": body.get("reservation_id"),
        "customer_id": body.get("customer_id"),
        "status": body.get("status", "ongoing"),
        "total_amount": body.get("total_amount", 0),
        "created_by": body["created_by"],
        "created_at": now,
        "updated_at": now
    }
    db.rentals.insert_one(doc)
    doc.pop("_id", None)
    return jsonify({"message": "Rental created", "data": doc}), 201

@mongo_rentals_bp.route("/rentals/<int:id>", methods=["PATCH"])
def update_rental_mongo(id):
    body = request.get_json()
    db = get_mongo_db()
    allowed = ["reservation_id", "customer_id", "status", "total_amount", "created_by"]
    update_data = {k: body[k] for k in allowed if k in body}
    if not update_data:
        return jsonify({"error": "No valid fields to update"}), 400
    update_data["updated_at"] = datetime.utcnow()

    res = db.rentals.update_one({"id": id}, {"$set": update_data})
    if res.matched_count == 0:
        return jsonify({"error": "Rental not found"}), 404
    return jsonify({"message": "Rental updated"}), 200

@mongo_rentals_bp.route("/rentals/<int:id>", methods=["DELETE"])
def delete_rental_mongo(id):
    db = get_mongo_db()
    res = db.rentals.delete_one({"id": id})
    if res.deleted_count == 0:
        return jsonify({"error": "Rental not found"}), 404
    return jsonify({"message": "Rental deleted"}), 200
