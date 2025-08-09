import mysql.connector

# Connect to the encryption_demo database
conn = mysql.connector.connect(
    host="localhost",
    user="root",
    password="12345678",
    database="encryption_demo"
)

cursor = conn.cursor()

# Create table
cursor.execute("""
    CREATE TABLE IF NOT EXISTS secure_data (
        id INT AUTO_INCREMENT PRIMARY KEY,
        name VARBINARY(255),
        notes VARBINARY(255)
    )
""")

print("Table 'secure_data' created.")

# Close connection
cursor.close()
conn.close()
