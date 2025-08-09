import mysql.connector

# Connect to MySQL server (not a specific database yet)
conn = mysql.connector.connect(
    host="localhost",
    user="root",
    password="12345678"
)

cursor = conn.cursor()

# Create database
cursor.execute("CREATE DATABASE IF NOT EXISTS encryption_demo")
print("Database 'encryption_demo' created or already exists.")

# Close connection
cursor.close()
conn.close()
