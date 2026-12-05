import mysql.connector

def get_db():
    return mysql.connector.connect(
        host="localhost",
        user="placement_user",
        password="PlacePortal@123",
        database="placement_portal"
    )