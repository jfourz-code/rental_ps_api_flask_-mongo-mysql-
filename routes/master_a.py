from flask import Blueprint, jsonify, request
from config.db import get_mysql_conn, get_mongo_db

mysql_master_a_bp = Blueprint("mysql_master_a", __name__, url_prefix="/api/mysql")
mongo_master_a_bp = Blueprint("mongo_master_a", __name__, url_prefix="/api/mongo")



# MYSQL - CUSTOMERS (4 Endpoint CRUD)
@mysql_master_a_bp.route("/customers", methods=["GET"])
def mysql_get_customers():
    conn = get_mysql_conn()
    try:
        with conn.cursor() as cur:
            cur.execute("SELECT * FROM customers")
            data = cur.fetchall()
        return jsonify({"data": data}), 200
    finally:
        conn.close()


@mysql_master_a_bp.route("/customers", methods=["POST"])
def mysql_create_customer():
    body = request.get_json() or {}
    name = body.get("name")
    phone = body.get("phone")

    if not name or not phone:
        return jsonify({"error": "name dan phone wajib diisi"}), 400

    conn = get_mysql_conn()
    try:
        with conn.cursor() as cur:
            cur.execute(
                "INSERT INTO customers (name, phone, is_active) VALUES (%s, %s, TRUE)",
                (name, phone),
            )
            new_id = cur.lastrowid
        conn.commit()
        return jsonify({"message": "customer berhasil ditambahkan", "id": new_id}), 201
    finally:
        conn.close()


@mysql_master_a_bp.route("/customers/<int:customer_id>", methods=["PATCH"])
def mysql_update_customer(customer_id):
    body = request.get_json() or {}
    fields = []
    values = []

    if "name" in body:
        fields.append("name = %s")
        values.append(body["name"])
    if "phone" in body:
        fields.append("phone = %s")
        values.append(body["phone"])
    if "is_active" in body:
        fields.append("is_active = %s")
        values.append(body["is_active"])

    if not fields:
        return jsonify({"error": "tidak ada field yang diubah"}), 400

    values.append(customer_id)
    sql = f"UPDATE customers SET {', '.join(fields)} WHERE id = %s"

    conn = get_mysql_conn()
    try:
        with conn.cursor() as cur:
            cur.execute(sql, values)
            if cur.rowcount == 0:
                return jsonify({"error": "customer tidak ditemukan"}), 404
        conn.commit()
        return jsonify({"message": "customer berhasil diperbarui"}), 200
    finally:
        conn.close()


@mysql_master_a_bp.route("/customers/<int:customer_id>", methods=["DELETE"])
def mysql_delete_customer(customer_id):
    conn = get_mysql_conn()
    try:
        with conn.cursor() as cur:
            # Soft delete: ubah is_active menjadi FALSE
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



# MONGODB - CUSTOMERS (4 Endpoint CRUD)
@mongo_master_a_bp.route("/customers", methods=["GET"])
def mongo_get_customers():
    db = get_mongo_db()
    data = list(db.customers.find({}, {"_id": 0}))
    return jsonify({"data": data}), 200


@mongo_master_a_bp.route("/customers", methods=["POST"])
def mongo_create_customer():
    body = request.get_json() or {}
    name = body.get("name")
    phone = body.get("phone")

    if not name or not phone:
        return jsonify({"error": "name dan phone wajib diisi"}), 400

    db = get_mongo_db()
    last_doc = db.customers.find_one(sort=[("id", -1)])
    new_id = (last_doc["id"] + 1) if last_doc else 1

    new_customer = {
        "id": new_id,
        "name": name,
        "phone": phone,
        "is_active": True,
    }
    db.customers.insert_one(new_customer)
    new_customer.pop("_id", None)
    return jsonify({"message": "customer berhasil ditambahkan", "data": new_customer}), 201


@mongo_master_a_bp.route("/customers/<int:customer_id>", methods=["PATCH"])
def mongo_update_customer(customer_id):
    body = request.get_json() or {}
    update_data = {}

    if "name" in body:
        update_data["name"] = body["name"]
    if "phone" in body:
        update_data["phone"] = body["phone"]
    if "is_active" in body:
        update_data["is_active"] = body["is_active"]

    if not update_data:
        return jsonify({"error": "tidak ada field yang diubah"}), 400

    db = get_mongo_db()
    result = db.customers.update_one({"id": customer_id}, {"$set": update_data})
    if result.matched_count == 0:
        return jsonify({"error": "customer tidak ditemukan"}), 404

    return jsonify({"message": "customer berhasil diperbarui"}), 200


@mongo_master_a_bp.route("/customers/<int:customer_id>", methods=["DELETE"])
def mongo_delete_customer(customer_id):
    db = get_mongo_db()
    # Soft delete: ubah is_active menjadi False
    result = db.customers.update_one(
        {"id": customer_id},
        {"$set": {"is_active": False}},
    )
    if result.matched_count == 0:
        return jsonify({"error": "customer tidak ditemukan"}), 404

    return jsonify({"message": "customer berhasil dinonaktifkan"}), 200
