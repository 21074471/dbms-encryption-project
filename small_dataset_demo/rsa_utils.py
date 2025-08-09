from Crypto.PublicKey import RSA
from Crypto.Cipher import PKCS1_OAEP
from cryptography.hazmat.primitives import serialization
import base64

# Generate RSA key pair and save to files using PyCryptodome
def generate_rsa_keys():
    private_key = RSA.generate(2048)
    public_key = private_key.publickey()

    # Save private key
    with open("rsa_private.pem", "wb") as f:
        f.write(private_key.export_key())

    # Save public key
    with open("rsa_public.pem", "wb") as f:
        f.write(public_key.export_key())

# Load RSA keys using PyCryptodome
def load_rsa_keys():
    with open("rsa_private.pem", "rb") as f:
        private_key = RSA.import_key(f.read())

    with open("rsa_public.pem", "rb") as f:
        public_key = RSA.import_key(f.read())
    
    return private_key, public_key

# Encrypt with RSA
def rsa_encrypt(public_key, plaintext):
    cipher_rsa = PKCS1_OAEP.new(public_key)
    encrypted = cipher_rsa.encrypt(plaintext.encode())
    return base64.b64encode(encrypted)

# Decrypt with RSA
def rsa_decrypt(private_key, ciphertext_b64):
    ciphertext = base64.b64decode(ciphertext_b64)
    cipher_rsa = PKCS1_OAEP.new(private_key)
    decrypted = cipher_rsa.decrypt(ciphertext)
    return decrypted.decode()
