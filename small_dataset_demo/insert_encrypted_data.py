import time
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

# Sample plain data
name = "Alice"
notes = "This is a secret note."

# Encrypt data (encode to bytes before encrypting)
encrypted_name = fernet.encrypt(name.encode())
encrypted_notes = fernet.encrypt(notes.encode())

# Insert Encrypted Data Function
def insert_encrypted_data(name, notes):
    encrypted_name = fernet.encrypt(name.encode())
    encrypted_notes = fernet.encrypt(notes.encode())
    cursor.execute("INSERT INTO secure_data (name, notes) VALUES (%s, %s)", (encrypted_name, encrypted_notes))
    conn.commit()

# Insert Unencrypted Data Function
def insert_unencrypted_data(name, notes):
    cursor.execute("INSERT INTO unencrypted_data (name, notes) VALUES (%s, %s)", (name, notes))
    conn.commit()

# Query Encrypted Data Function
def query_encrypted_data():
    cursor.execute("SELECT * FROM secure_data WHERE name = %s", (encrypted_name,))
    rows = cursor.fetchall()
    for row in rows:
        decrypted_name = fernet.decrypt(row[1]).decode()
        decrypted_notes = fernet.decrypt(row[2]).decode()
        print(f"Decrypted Name: {decrypted_name}, Decrypted Notes: {decrypted_notes}")

# Query Unencrypted Data Function
def query_unencrypted_data():
    cursor.execute("SELECT * FROM unencrypted_data WHERE name = %s", (name,))
    rows = cursor.fetchall()
    for row in rows:
        print(f"Unencrypted Name: {row[1]}, Unencrypted Notes: {row[2]}")

# Measure Insert Time for Encrypted Data
start_time = time.time()
insert_encrypted_data("Sensitive Data Name", "This is some sensitive data.")
end_time = time.time()
print(f"Insert Encrypted Data Time: {end_time - start_time} seconds")

# Measure Insert Time for Unencrypted Data
start_time = time.time()
insert_unencrypted_data("Sensitive Data Name", "This is some sensitive data.")
end_time = time.time()
print(f"Insert Unencrypted Data Time: {end_time - start_time} seconds")

# Measure Query Time for Encrypted Data
start_time = time.time()
query_encrypted_data()
end_time = time.time()
print(f"Query Encrypted Data Time: {end_time - start_time} seconds")

# Measure Query Time for Unencrypted Data
start_time = time.time()
query_unencrypted_data()
end_time = time.time()
print(f"Query Unencrypted Data Time: {end_time - start_time} seconds")

# Close connection
cursor.close()
conn.close()
