import mysql.connector
from cryptography.fernet import Fernet

# Load encryption key
with open("secret.key", "rb") as key_file:
    key = key_file.read()

fernet = Fernet(key)

# Connect to MySQL
conn = mysql.connector.connect(
    host="localhost",
    user="root",
    password="12345678",
    database="encryption_demo"
)

cursor = conn.cursor()

# Read encrypted data
cursor.execute("SELECT id, name, notes FROM secure_data")
rows = cursor.fetchall()

# Decrypt and print each row
for row in rows:
    id = row[0]
    decrypted_name = fernet.decrypt(row[1]).decode()
    decrypted_notes = fernet.decrypt(row[2]).decode()
    print(f"ID: {id}, Name: {decrypted_name}, Notes: {decrypted_notes}")

# Close connection
cursor.close()
conn.close()
