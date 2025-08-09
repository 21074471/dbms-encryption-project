import mysql.connector
from rsa_utils import load_rsa_keys, rsa_encrypt

private_key, public_key = load_rsa_keys()

# Sample data
name = "Charlie"
notes = "Encrypted with RSA."

encrypted_name = rsa_encrypt(public_key, name)
encrypted_notes = rsa_encrypt(public_key, notes)

# Insert into DB
conn = mysql.connector.connect(
    host="localhost",
    user="root",
    password="12345678",
    database="encryption_demo"
)

cursor = conn.cursor()
cursor.execute("INSERT INTO secure_data (name, notes) VALUES (%s, %s)", (encrypted_name, encrypted_notes))
conn.commit()

print("RSA-encrypted data inserted.")

cursor.close()
conn.close()
