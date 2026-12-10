import mysql.connector

mydb = mysql.connector.connect(
    host="localhost",
    user="root",
    password="Son@shaji123"
)

if mydb.is_connected():
    print("Connected to MySQL successfully!")

mydb.close()