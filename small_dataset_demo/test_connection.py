import mysql.connector

# Replace with your MySQL root password
db = mysql.connector.connect(
    host="localhost",
    user="root",
    password="12345678"
)

print("Connected to MySQL!")
