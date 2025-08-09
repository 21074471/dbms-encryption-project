from Crypto.Cipher import AES
from Crypto.Random import get_random_bytes
from Crypto.PublicKey import RSA
from Crypto.Cipher import PKCS1_OAEP
import base64
import hashlib

# Padding for AES block size
def pad(s):
    pad_len = 16 - len(s) % 16
    return s + chr(pad_len) * pad_len

def unpad(s):
    return s[:-ord(s[-1])]

# AES functions
def aes_encrypt(plaintext, key):
    iv = get_random_bytes(16)
    cipher = AES.new(key, AES.MODE_CBC, iv)
    encrypted = cipher.encrypt(pad(plaintext).encode())
    return iv + encrypted

def aes_decrypt(ciphertext, key):
    iv = ciphertext[:16]
    cipher = AES.new(key, AES.MODE_CBC, iv)
    decrypted = cipher.decrypt(ciphertext[16:]).decode()
    return unpad(decrypted)

# RSA encrypt/decrypt for AES key
def rsa_encrypt_key(public_key, key):
    cipher_rsa = PKCS1_OAEP.new(public_key)
    return cipher_rsa.encrypt(key)

def rsa_decrypt_key(private_key, encrypted_key):
    cipher_rsa = PKCS1_OAEP.new(private_key)
    return cipher_rsa.decrypt(encrypted_key)

# Combine both for hybrid encryption
def hybrid_encrypt(public_key, plaintext):
    aes_key = get_random_bytes(32)
    encrypted_data = aes_encrypt(plaintext, aes_key)
    encrypted_key = rsa_encrypt_key(public_key, aes_key)
    return base64.b64encode(encrypted_key + encrypted_data)

def hybrid_decrypt(private_key, cipher_b64):
    combined = base64.b64decode(cipher_b64)
    encrypted_key = combined[:256]  # 2048-bit RSA key = 256 bytes
    encrypted_data = combined[256:]
    aes_key = rsa_decrypt_key(private_key, encrypted_key)
    return aes_decrypt(encrypted_data, aes_key)
