from flask import Flask, jsonify
from config.db import get_mysql_conn, get_mongo_db
from routes.master_a import mysql_master_a_bp, mongo_master_a_bp
from routes.reservations import mysql_reservations_bp, mongo_reservations_bp

app = Flask(__name__)

app.register_blueprint(mysql_master_a_bp)
app.register_blueprint(mongo_master_a_bp)
app.register_blueprint(mysql_reservations_bp)
app.register_blueprint(mongo_reservations_bp)


@app.route("/api/health", methods=["GET"])
def health_check():
    # Cek koneksi MySQL
    try:
        conn = get_mysql_conn()
        conn.close()
        mysql_status = "connected"
    except Exception as e:
        mysql_status = str(e)

    # Cek koneksi MongoDB
    try:
        db = get_mongo_db()
        db.command("ping")
        mongo_status = "connected"
    except Exception as e:
        mongo_status = str(e)

    return jsonify({
        "mysql": mysql_status,
        "mongodb": mongo_status
    })


if __name__ == "__main__":
    app.run(debug=True)
