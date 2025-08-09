from Crypto.Cipher import AES
from Crypto.Random import get_random_bytes
import base64
import hashlib

# Pad plaintext to AES block size (16 bytes)
def pad(s):
    pad_len = 16 - len(s) % 16
    return s + chr(pad_len) * pad_len

# Unpad plaintext
def unpad(s):
    return s[:-ord(s[-1])]

# Generate AES key from password (optional)
def generate_key_from_password(password):
    return hashlib.sha256(password.encode()).digest()

# Encrypt text with AES-CBC
def encrypt_aes_cbc(plaintext, key):
    iv = get_random_bytes(16)
    cipher = AES.new(key, AES.MODE_CBC, iv)
    padded_text = pad(plaintext)
    encrypted_bytes = cipher.encrypt(padded_text.encode())
    return base64.b64encode(iv + encrypted_bytes)

# Decrypt text with AES-CBC
def decrypt_aes_cbc(ciphertext_b64, key):
    raw = base64.b64decode(ciphertext_b64)
    iv = raw[:16]
    encrypted_bytes = raw[16:]
    cipher = AES.new(key, AES.MODE_CBC, iv)
    decrypted_padded = cipher.decrypt(encrypted_bytes).decode()
    return unpad(decrypted_padded)
