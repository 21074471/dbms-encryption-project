import mysql.connector
from rsa_utils import load_rsa_keys, rsa_decrypt

private_key, public_key = load_rsa_keys()

# Fetch encrypted records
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
    id = row[0]
    try:
        name = rsa_decrypt(private_key, row[1])
        notes = rsa_decrypt(private_key, row[2])
        print(f"ID: {id}, Name: {name}, Notes: {notes}")
    except Exception as e:
        print(f"ID: {id}, Unable to decrypt using RSA: {e}")

cursor.close()
conn.close()
