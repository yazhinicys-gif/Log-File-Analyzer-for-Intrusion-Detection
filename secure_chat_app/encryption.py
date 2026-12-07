
import os
import json
import base64

from cryptography.hazmat.primitives.asymmetric import rsa, padding
from cryptography.hazmat.primitives import hashes, serialization
from cryptography.hazmat.primitives.ciphers.aead import AESGCM


def generate_key_pair():
    # Generate RSA private key
    private_key = rsa.generate_private_key(
        public_exponent=65537,
        key_size=2048
    )

    public_key = private_key.public_key()

    # Convert keys into PEM format
    private_pem = private_key.private_bytes(
        encoding=serialization.Encoding.PEM,
        format=serialization.PrivateFormat.PKCS8,
        encryption_algorithm=serialization.NoEncryption()
    )

    public_pem = public_key.public_bytes(
        encoding=serialization.Encoding.PEM,
        format=serialization.PublicFormat.SubjectPublicKeyInfo
    )

    return private_pem, public_pem


def encrypt_message(message, recipient_public_pem):
    public_key = serialization.load_pem_public_key(
        recipient_public_pem
    )

    # Generate a random AES key
    aes_key = AESGCM.generate_key(bit_length=256)
    nonce = os.urandom(12)

    # Encrypt the message using AES-GCM
    encrypted_message = AESGCM(aes_key).encrypt(
        nonce,
        message.encode("utf-8"),
        None
    )

    # Encrypt the AES key using recipient's RSA public key
    encrypted_key = public_key.encrypt(
        aes_key,
        padding.OAEP(
            mgf=padding.MGF1(algorithm=hashes.SHA256()),
            algorithm=hashes.SHA256(),
            label=None
        )
    )

    # Package encrypted data
    package = {
        "encrypted_key": base64.b64encode(encrypted_key).decode(),
        "nonce": base64.b64encode(nonce).decode(),
        "ciphertext": base64.b64encode(encrypted_message).decode()
    }

    return json.dumps(package)


def decrypt_message(encrypted_package, recipient_private_pem):
    private_key = serialization.load_pem_private_key(
        recipient_private_pem,
        password=None
    )

    package = json.loads(encrypted_package)

    encrypted_key = base64.b64decode(package["encrypted_key"])
    nonce = base64.b64decode(package["nonce"])
    ciphertext = base64.b64decode(package["ciphertext"])

    # Recover AES key using RSA private key
    aes_key = private_key.decrypt(
        encrypted_key,
        padding.OAEP(
            mgf=padding.MGF1(algorithm=hashes.SHA256()),
            algorithm=hashes.SHA256(),
            label=None
        )
    )

    # Decrypt the original message
    decrypted_message = AESGCM(aes_key).decrypt(
        nonce,
        ciphertext,
        None
    )

    return decrypted_message.decode("utf-8")
