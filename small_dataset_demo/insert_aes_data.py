import mysql.connector
from aes_utils import encrypt_aes_cbc, generate_key_from_password

# Generate AES key from password
aes_key = generate_key_from_password("my_strong_password")

# Connect to MySQL
conn = mysql.connector.connect(
    host="localhost",
    user="root",
    password="12345678",
    database="encryption_demo"
)

cursor = conn.cursor()

# Sample data
name = "Bob"
notes = "Encrypted with AES-CBC."

# Encrypt
encrypted_name = encrypt_aes_cbc(name, aes_key)
encrypted_notes = encrypt_aes_cbc(notes, aes_key)

# Insert
cursor.execute("INSERT INTO secure_data (name, notes) VALUES (%s, %s)", (encrypted_name, encrypted_notes))
conn.commit()

print("AES-encrypted data inserted.")

cursor.close()
conn.close()
