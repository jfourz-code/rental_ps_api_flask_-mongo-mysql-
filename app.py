from flask import Flask, jsonify
from config.db import get_mysql_conn, get_mongo_db

# orang 1
from routes.master_a import mysql_master_a_bp, mongo_master_a_bp
# orang 2
from routes.stations import mysql_stations_bp, mongo_stations_bp
# orang 3
from routes.reservations import mysql_reservations_bp, mongo_reservations_bp
# orang 4
from routes.rentals import mysql_rentals_bp, mongo_rentals_bp
# orang 5
from routes.payments import mysql_payments_bp, mongo_payments_bp

app = Flask(__name__)

# orang 1
app.register_blueprint(mysql_master_a_bp)
app.register_blueprint(mongo_master_a_bp)
# orang 2
app.register_blueprint(mysql_stations_bp)
app.register_blueprint(mongo_stations_bp)
# orang 3
app.register_blueprint(mysql_reservations_bp)
app.register_blueprint(mongo_reservations_bp)
# orang 4
app.register_blueprint(mysql_rentals_bp)
app.register_blueprint(mongo_rentals_bp)
# orang 5
app.register_blueprint(mysql_payments_bp)
app.register_blueprint(mongo_payments_bp)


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
