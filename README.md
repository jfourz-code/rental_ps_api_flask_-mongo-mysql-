# 🎮 Rental PS API — Dual-Database (MySQL & MongoDB)

A REST API for managing a **PlayStation Rental (`rental_ps_db`)** system built with **Python Flask**, featuring **dual-database** support for both **MySQL** (relational) and **MongoDB** (NoSQL).

Developed by a 5-person team as a final project for the **Database Management** course.

---

## 🛠️ Tech Stack

- **Backend:** Python, Flask
- **Relational Database:** MySQL (`PyMySQL`)
- **NoSQL Database:** MongoDB (`PyMongo`)
- **Configuration:** `python-dotenv`
- **API Testing:** Bruno / Postman

---

## 📁 Project Structure

```text
rental-ps-api/
├── config/
│   └── db.py                # MySQL & MongoDB connection setup
├── routes/
│   ├── master_a.py          # Person 1: customers
│   ├── stations.py          # Person 2: stations
│   ├── reservations.py      # Person 3: reservations
│   ├── rentals.py           # Person 4: rentals
│   └── payments.py          # Person 5: payments
├── sql/
│   ├── schema_mysql.sql     # MySQL table schema
│   └── seed_awal.sql        # Initial MySQL seed data
├── mongo/
│   └── seed_awal.js         # Initial MongoDB seed data
├── bruno/                   # API testing collections (Postman/Bruno JSON)
├── .env.example             # Environment variable template
├── .gitignore
├── requirements.txt
└── app.py                   # Flask entry point & Blueprint registration
```
