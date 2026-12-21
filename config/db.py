import os
import pymysql
from pymysql.constants import CLIENT
from pymongo import MongoClient
from dotenv import load_dotenv

load_dotenv()


mongo_client = MongoClient(os.getenv("MONGO_URI"), tz_aware=True,
                        serverSelectionTimeoutMS=3000)


def get_mysql_conn():
    return pymysql.connect(
        host=os.getenv("MYSQL_HOST"),
        port=int(os.getenv("MYSQL_PORT")),
        user=os.getenv("MYSQL_USER"),
        password=os.getenv("MYSQL_PASSWORD"),
        database=os.getenv("MYSQL_DATABASE"),
        cursorclass=pymysql.cursors.DictCursor,
        init_command="SET time_zone = '+08:00'",  
        client_flag=CLIENT.FOUND_ROWS, 
    )


def get_mongo_db():
    return mongo_client[os.getenv("MONGO_DB")]


# Pengganti AUTO_INCREMENT di MongoDB
def get_next_id(db, nama_collection):
    counter = db.counters.find_one_and_update(
        {"_id": nama_collection},
        {"$inc": {"seq": 1}},
        upsert=True,
        return_document=True,  
    )
    return counter["seq"]