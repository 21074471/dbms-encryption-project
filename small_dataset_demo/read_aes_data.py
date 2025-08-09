import mysql.connector
from aes_utils import decrypt_aes_cbc, generate_key_from_password

# Generate AES key
aes_key = generate_key_from_password("my_strong_password")

# Connect to MySQL
conn = mysql.connector.connect(
    host="localhost",
    user="root",
    password="12345678",
    database="encryption_demo"
)

cursor = conn.cursor()
cursor.execute("SELECT id, name, notes FROM secure_data")
rows = cursor.fetchall()

for row in rows:
    try:
        id = row[0]
        name = decrypt_aes_cbc(row[1], aes_key)
        notes = decrypt_aes_cbc(row[2], aes_key)
        print(f"ID: {id}, Name: {name}, Notes: {notes}")
    except Exception as e:
        print(f"ID: {row[0]} - Cannot decrypt (possibly other method): {e}")

cursor.close()
conn.close()
