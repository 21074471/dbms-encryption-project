import mysql.connector

# Connect to MySQL server
conn = mysql.connector.connect(
    host="localhost",
    user="root",
    password="12345678"
)

cursor = conn.cursor()

# Create the new database
cursor.execute("CREATE DATABASE IF NOT EXISTS customer_encryption_benchmark")
print("Database 'customer_encryption_benchmark' created or already exists.")

# Close this connection
cursor.close()
conn.close()

# Reconnect to the new database
conn = mysql.connector.connect(
    host="localhost",
    user="root",
    password="12345678",
    database="customer_encryption_benchmark"
)

cursor = conn.cursor()

# Create table to hold encrypted customer data
cursor.execute("""
    CREATE TABLE IF NOT EXISTS customers_encrypted (
        id INT AUTO_INCREMENT PRIMARY KEY,
        customer_id VARBINARY(255),
        first_name VARBINARY(255),
        last_name VARBINARY(255),
        company VARBINARY(255),
        city VARBINARY(255),
        country VARBINARY(255),
        phone1 VARBINARY(255),
        phone2 VARBINARY(255),
        email VARBINARY(255),
        subscription_date VARBINARY(255),
        website VARBINARY(255)
    )
""")

print("Table 'customers_encrypted' created in 'customer_encryption_benchmark' database.")

# Close connection
cursor.close()
conn.close()
